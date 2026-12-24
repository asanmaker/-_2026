"""Учебный Telegram-бот: три подсказки для сборки фикса."""
import json
import os
import sys
import time
from urllib.error import URLError
from urllib.request import Request, urlopen

MENU = [["Чек-лист", "Совместимость", "Передача"]]


def answer(text):
    if text.split(maxsplit=1)[:1] == ["/start"]:
        return "Привет! Я подскажу, с чего начать сборку фикса. Выбери кнопку."
    if text == "Чек-лист":
        return ("1. Подбери раму и вилку по размеру.\n"
                "2. Подбери колёса, фикс-втулку, заднюю звезду и локринг.\n"
                "3. Подбери каретку, шатуны, переднюю звезду и цепь.\n"
                "4. Добавь руль, педали и два исправных тормоза для улицы.")
    if text == "Совместимость":
        return ("Сверь ширину между задними дропаутами рамы и установочную ширину втулки. "
                "Например, 120 мм и 130 мм не совпадают. "
                "Ещё проверь линию цепи, ширину цепи и стандарт локринга.")
    if text == "Передача":
        front, rear = 46, 17
        return (f"{front}/{rear} = {front / rear:.2f} оборота колеса за один оборот педалей. "
                "С большей задней звездой стартовать легче, но педали на той же скорости крутятся быстрее.")
    return "Выбери один из трёх вариантов на клавиатуре."


def telegram(token, method, data):
    request = Request(
        f"https://api.telegram.org/bot{token}/{method}",
        data=json.dumps(data, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urlopen(request, timeout=35) as response:
        result = json.load(response)
    if not result["ok"]:
        raise RuntimeError("Telegram API вернул ошибку.")
    return result["result"]


def poll(token, offset):
    updates = telegram(token, "getUpdates", {"offset": offset, "timeout": 25})
    for update in updates:
        message = update.get("message", {})
        text = message.get("text")
        if isinstance(text, str):
            telegram(token, "sendMessage", {
                "chat_id": message["chat"]["id"],
                "text": answer(text.strip()),
                "reply_markup": {"keyboard": MENU, "resize_keyboard": True},
            })
        offset = update["update_id"] + 1
    return offset


def main():
    if "--demo" in sys.argv:
        for text in ["/start"] + MENU[0]:
            print(f">>> {text}\n{answer(text)}\n")
        return
    token = os.environ.get("BOT_TOKEN")
    if not token:
        sys.exit("Задай BOT_TOKEN или запусти python bot.py --demo.")
    offset = 0
    while True:
        try:
            offset = poll(token, offset)
        except (URLError, TimeoutError, RuntimeError):
            print("Нет ответа от Telegram API, повтор через 3 секунды.", file=sys.stderr)
            time.sleep(3)


if __name__ == "__main__":
    main()
