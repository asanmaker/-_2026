"""Fixed Gear Bot: пошаговый подбор деталей и три базовые проверки."""
import argparse
import json
import math
import os
import re
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

MENU = [["Собрать фикс", "Передача"], ["Совместимость", "Чек-лист"], ["Источники"]]
USES = ["Город", "Подъёмы", "Трек"]
DROPS = ["Горизонтальные", "Вертикальные", "Не знаю"]
BB_TYPES = ["BSA 68", "Другой стандарт", "Не знаю"]
BRAKES = ["Перед + зад", "Только перед", "Нет креплений", "Не знаю"]

CHECKLIST = (
    "Чек-лист сборки\n"
    "1. Рама по размеру, подходящая вилка, рулевая и подседельный штырь нужного диаметра. "
    "Для б/у рамы проверь состояние и геометрию в мастерской.\n"
    "2. Колёса под раму и вилку: диаметр, тип/размер осей, OLD задней втулки, зазоры покрышек.\n"
    "3. Фикс-втулка, совместимые ког (задняя звезда) и контргайка (локринг). "
    "У резьбовой втулки проверь стандарт резьбы локринга. Фривил не заменяет ког.\n"
    "4. Каретка под раму и шатуны; передняя звезда под крепление шатунов (BCD или direct mount). "
    "Ширину цепи сверь с обеими звёздами. Проверь чейнлайн (линию цепи) и способ натяжения.\n"
    "5. Руль, вынос и педали; для улицы — два исправных независимых тормоза "
    "и совместимые крепления, ручки и тормозные поверхности.\n"
    "Перед первым выездом покажи сборку механику: тормоза, оси, фиксация кóга и натяжение цепи."
)

SOURCES = (
    "Откуда взяты идеи и ориентиры:\n"
    "• VESNA FIXED GEAR: пример разбора рамы и сборки. https://t.me/s/vesna_fixed_gear?before=110\n"
    "• Fixed Gear Moscow: примеры опубликованных сборок, не рекомендации по передаче. "
    "https://t.me/s/fixedgearmoscow/149\n"
    "• Bike Forums: обсуждение взаимосвязи каретки, втулки и чейнлайна. "
    "https://www.bikeforums.net/bicycle-mechanics/801604-question-regarding-bottom-bracket-fixed-gear-chain-line.html\n"
    "• VeloSolo: FAQ, OLD и чейнлайн. https://velosolo.co.uk/faq.html\n"
    "• Sheldon Brown: фикс-втулка, локринг, рамы и натяжение цепи. "
    "https://www.sheldonbrown.com/fixed-conversion.html"
)


def buttons(items):
    return [items[:2], items[2:], ["Отмена"]] if len(items) > 2 else [items, ["Отмена"]]


def parse_spacing(text):
    if len(text) != 3 or not text.isdecimal():
        return None
    value = int(text)
    if 100 <= value <= 160:
        return value
    return None


def gear_ratio(text):
    match = re.fullmatch(r"([0-9]{1,2})\s*[/xх× ]\s*([0-9]{1,2})", text)
    if match is None:
        return "Нужны два числа: зубья спереди и сзади. Например: 46/17."
    front, rear = map(int, match.groups())
    if not (20 <= front <= 75 and 10 <= rear <= 35):
        return "Для этого калькулятора: передняя звезда 20–75 зубьев, задняя 10–35."
    ratio = front / rear
    return (
        f"{front}/{rear} = {ratio:.2f} оборота заднего колеса за оборот педалей.\n"
        "На одном и том же колесе при меньшем числе легче стартовать и ехать в подъём, "
        "но на той же скорости педали придётся крутить быстрее."
    )


def compare_parts(text):
    values = text.split()
    if len(values) != 7:
        return "Пример: 120 120 42 42 1/8 1/8 1/8. Нужно ровно семь значений."
    frame, hub = parse_spacing(values[0]), parse_spacing(values[1])
    try:
        ring_line = float(values[2].replace(",", "."))
        cog_line = float(values[3].replace(",", "."))
    except ValueError:
        return "Чейнлайн вводи в миллиметрах, например 42 или 41,5."
    if frame is None or hub is None or not all(
        math.isfinite(x) and 20 <= x <= 80 for x in (ring_line, cog_line)
    ):
        return "Проверь ввод: OLD 100–160 мм, чейнлайн 20–80 мм (диапазоны этой проверки)."
    chain, ring, cog = values[4:]
    if any(x not in ("1/8", "3/32") for x in (chain, ring, cog)):
        return "Ширину цепи, передней звезды и кóга введи как 1/8 или 3/32."
    lines = []
    if frame == hub:
        lines.append(f"OLD: размеры совпали ({frame} мм). Тип и размер оси проверь отдельно.")
    else:
        lines.append(f"OLD: не совпало ({frame} и {hub} мм). Не подбирай втулку силой под раму.")
    delta = abs(ring_line - cog_line)
    if delta < 1e-8:
        lines.append("Чейнлайн: введённые размеры совпали. Перепроверь по собранным деталям.")
    else:
        lines.append(f"Чейнлайн: разница {delta:g} мм. Проверь, как выровнять цепь под свои детали.")
    if chain == ring == cog:
        lines.append(f"Ширина: все три размера одинаковые ({chain}″).")
    elif chain == "3/32" and "1/8" in (ring, cog):
        lines.append("Ширина: цепь 3/32″ слишком узкая для звезды 1/8″.")
    else:
        lines.append("Ширина: размеры смешаны. Сверь совместимость по документации деталей.")
    lines.append("Это проверка трёх размеров, а не допуск велосипеда к поездке.")
    return "\n".join(lines)


def build_summary(build):
    use = build["use"]
    lines = [f"План сборки: {use}."]
    if use == "Город":
        lines.append("Пример передачи для сравнения: 46/18 ≈ 2,56. Это не обязательный размер.")
    elif use == "Подъёмы":
        lines.append("Сравни более лёгкий пример 44/18 ≈ 2,44 с 46/17 ≈ 2,71.")
    else:
        lines.append("Передачу выбирай под трек, дисциплину и требования тренера или велодрома.")
    if build["drop"] == "Горизонтальные":
        lines.append("Проверь, что хода оси хватает для натяжения цепи с выбранной передачей.")
    elif build["drop"] == "Вертикальные":
        lines.append("СТОП: для таких дропаутов нужна рассчитанная система натяжения "
                     "или другая рама. Не ставь пружинный натяжитель для синглспида на фикс.")
    else:
        lines.append("До покупки деталей выясни тип задних дропаутов и способ натяжения цепи.")
    if build["old"] == "Не знаю":
        lines.append("Заднее колесо пока не выбирай: измерь OLD рамы между внутренними сторонами дропаутов.")
    else:
        lines.append(f"У рамы OLD {build['old']} мм: ищи заднюю фикс-втулку с таким OLD "
                     "и совместимым типом оси.")
        if build["old"] == 120:
            lines.append("Для многих трековых втулок чейнлайн около 42 мм; проверь конкретную модель.")
    if build["bb"] == "BSA 68":
        lines.append("Кареточный стакан BSA 68 мм: подбери каретку и шатуны вместе. "
                     "BSA 68 не задаёт длину вала и чейнлайн.")
    else:
        lines.append("Уточни тип и размер кареточного стакана по паспорту рамы перед выбором шатунов.")
    if use != "Трек" and build["brakes"] != "Перед + зад":
        lines.append("Для улицы такой комплект пока не подходит: нужна совместимость "
                     "с двумя независимыми тормозами. Не заменяй тормоза сопротивлением педалям.")
    else:
        lines.append("Сверь совместимость вилки, рамы, колёс и тормозов; для трека уточни правила площадки.")
    lines.append("Дальше: открой «Чек-лист» и «Совместимость». Бот не заменяет осмотр механика.")
    return "\n\n".join(lines)


MENU_STATE, BUILD_STATE, TOOLS_STATE = "MENU", "BUILD", "TOOLS"

BUILD_FORM = (
    "Введи пять значений через точку с запятой:\n"
    "1. Цель: Город / Подъёмы / Трек.\n"
    "2. Дропауты: Горизонтальные / Вертикальные / Не знаю.\n"
    "3. OLD рамы: 100–160 мм (число) / Не знаю.\n"
    "4. Каретка: BSA 68 / Другой стандарт / Не знаю.\n"
    "5. Тормоза: Перед + зад / Только перед / Нет креплений / Не знаю.\n"
    "Пример: Город; Горизонтальные; 120; BSA 68; Перед + зад"
)
RATIO_FORM = "Зубья передней и задней звёзд: например 46/17."
CHECK_FORM = (
    "Введи через пробел: OLD рамы и втулки, чейнлайн передней и задней звезды, "
    "ширину цепи и обеих звёзд. Пример: 120 120 42 42 1/8 1/8 1/8."
)
TOOLS_KEYS = [["Передача", "Совместимость"], ["Отмена"]]

def state(chats, key):
    return chats.get(key, MENU_STATE)


def keyboard_for(current):
    if current == BUILD_STATE:
        return [["Отмена"]]
    if current == TOOLS_STATE:
        return TOOLS_KEYS
    return MENU


def parse_build(text):
    values = [value.strip() for value in text.split(";")]
    if len(values) != 5:
        return None
    use, drop, old_text, bb, brakes = values
    old = "Не знаю" if old_text == "Не знаю" else parse_spacing(old_text)
    if use not in USES or drop not in DROPS or old is None or bb not in BB_TYPES or brakes not in BRAKES:
        return None
    return {"use": use, "drop": drop, "old": old, "bb": bb, "brakes": brakes}


def answer(chats, key, text):
    text = text.replace("\u200b", "").strip()
    words = text.split(maxsplit=1)
    command = words[0].split("@", 1)[0].lower() if text.startswith("/") else ""
    current = state(chats, key)

    if command in ("/start", "/help", "/cancel") or text == "Отмена":
        chats.pop(key, None)
        return "FIXED GEAR: собери фикс с нуля. Выбери пункт ниже.", MENU
    if text in ("Источники", "Чек-лист"):
        reply = SOURCES if text == "Источники" else CHECKLIST
        return reply, keyboard_for(current)
    if text == "Собрать фикс" or command == "/build":
        chats[key] = BUILD_STATE
        return BUILD_FORM, keyboard_for(BUILD_STATE)
    if text in ("Передача", "Совместимость") or command in ("/ratio", "/check"):
        ratio = text == "Передача" or command == "/ratio"
        if command and len(words) == 2:
            reply = gear_ratio(words[1]) if ratio else compare_parts(words[1])
            return reply, keyboard_for(current)
        chats[key] = TOOLS_STATE
        return RATIO_FORM if ratio else CHECK_FORM, TOOLS_KEYS

    if current == BUILD_STATE:
        build = parse_build(text)
        if build is None:
            return "Проверь пять значений.\n" + BUILD_FORM, keyboard_for(current)
        chats.pop(key, None)
        return build_summary(build), MENU
    if current == TOOLS_STATE:
        if len(text.split()) == 7:
            reply = compare_parts(text)
            valid = reply.startswith("OLD:")
        else:
            reply = gear_ratio(text)
            valid = "оборота заднего колеса" in reply
        if valid:
            chats.pop(key, None)
            return reply, MENU
        return reply + "\n\n" + CHECK_FORM, TOOLS_KEYS
    return "Выбери пункт меню.", MENU


def api_request(token, method, data):
    url = f"https://api.telegram.org/bot{token}/{method}"
    request = Request(url, data=json.dumps(data, ensure_ascii=False).encode("utf-8"),
                      headers={"Content-Type": "application/json"}, method="POST")
    with urlopen(request, timeout=40) as response:
        payload = json.load(response)
    if not payload.get("ok"):
        raise ValueError("Telegram API error")
    return payload["result"]


def handle_update(token, chats, update):
    message = update.get("message", {})
    chat = message.get("chat", {})
    text = message.get("text")
    if chat.get("type") != "private" or not isinstance(text, str):
        return
    chat_id = chat.get("id")
    user_id = message.get("from", {}).get("id")
    if type(chat_id) is not int or type(user_id) is not int:
        return
    key = (chat_id, user_id)
    draft = {key: chats[key]} if key in chats else {}
    reply, keyboard = answer(draft, key, text)
    api_request(token, "sendMessage", {
        "chat_id": chat_id,
        "text": reply,
        "link_preview_options": {"is_disabled": True},
        "reply_markup": {"keyboard": keyboard, "resize_keyboard": True},
    })
    if key in draft:
        chats[key] = draft[key]
    else:
        chats.pop(key, None)


def telegram_loop(token):
    chats = {}
    offset = 0
    print("Опрос Telegram запущен. Для выхода: Ctrl+C.")
    while True:
        try:
            updates = api_request(token, "getUpdates", {
                "offset": offset, "timeout": 25, "allowed_updates": ["message"]
            })
            for update in updates:
                handle_update(token, chats, update)
                offset = update["update_id"] + 1
        except HTTPError as error:
            if error.code in (400, 401, 403, 404, 409):
                print(f"Telegram вернул HTTP {error.code}. Проверь токен, webhook и второй экземпляр бота.")
                return 1
            if error.code == 429:
                try:
                    wait = int(json.load(error).get("parameters", {}).get("retry_after", 5))
                except (ValueError, TypeError):
                    wait = 5
                print("Telegram попросил снизить частоту запросов. Жду.")
                time.sleep(max(1, wait))
            else:
                print(f"Временная ошибка Telegram (HTTP {error.code}).")
                time.sleep(3)
        except (URLError, TimeoutError, ValueError):
            print("Временная ошибка соединения с Telegram. Повтор через 3 секунды.")
            time.sleep(3)
        except KeyboardInterrupt:
            print("\nБот остановлен.")
            return 0


def show_reply(chats, text):
    print(f"\nТЫ: {text}")
    before = state(chats, 1)
    reply, keyboard = answer(chats, 1, text)
    print(f"СОСТОЯНИЕ: {before} -> {state(chats, 1)}")
    print(f"БОТ: {reply}")
    print("КНОПКИ:", " | ".join(" / ".join(row) for row in keyboard))


def main():
    parser = argparse.ArgumentParser(description="FIXED GEAR Telegram Bot")
    parser.add_argument("--demo", action="store_true", help="показать пример без Telegram")
    parser.add_argument("--console", action="store_true", help="попробовать бота в терминале")
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if args.demo:
        chats = {}
        for text in ("/start", "Собрать фикс", "Город",
                     "Город; Горизонтальные; 120; BSA 68; Перед + зад",
                     "Передача", "46/0", "46/17", "Совместимость",
                     "120 130 42 45 3/32 1/8 1/8", "Собрать фикс", "/cancel"):
            show_reply(chats, text)
        return 0
    if args.console:
        chats = {}
        show_reply(chats, "/start")
        try:
            while True:
                text = input("\nВвод (или exit): ")
                if text == "exit":
                    break
                show_reply(chats, text)
        except (EOFError, KeyboardInterrupt):
            pass
        return 0
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    if not re.fullmatch(r"[0-9]+:[A-Za-z0-9_-]+", token):
        print("Укажи TELEGRAM_BOT_TOKEN в окружении или запусти python bot.py --demo.")
        return 2
    return telegram_loop(token)


if __name__ == "__main__":
    sys.exit(main())
