from pathlib import Path
import subprocess
import sys
import textwrap

from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).parent
FONT = Path(r"C:\Windows\Fonts")
REGULAR = FONT / "arial.ttf"
BOLD = FONT / "arialbd.ttf"
MONO = FONT / "consola.ttf"
A4 = (1240, 1754)
MARGIN = 115


def font(path, size):
    return ImageFont.truetype(str(path), size)


def capture(args, name, input_text=None):
    command = [sys.executable, "-B", *args]
    p = subprocess.run(command, cwd=BASE, input=input_text, capture_output=True,
                       encoding="utf-8", check=True)
    transcript = (p.stdout + p.stderr).strip()
    (BASE / f"{name}.txt").write_text(transcript + "\n", encoding="utf-8")
    return transcript


def terminal(text, name, command, max_lines=None, line_width=82):
    rows = []
    for line in text.splitlines():
        rows.extend(textwrap.wrap(line, width=line_width, replace_whitespace=False) or [""])
    if max_lines is not None:
        rows = rows[:max_lines]
    im = Image.new("RGB", (1010, 105 + len(rows) * 25), "#101922")
    draw = ImageDraw.Draw(im)
    draw.rectangle((0, 0, 1010, 50), fill="#263544")
    draw.text((20, 12), "Локальный вывод · " + command, fill="white", font=font(MONO, 21))
    for i, line in enumerate(rows):
        color = "#8df1c4" if line.startswith(("СОСТОЯНИЕ", "OK")) else "#ecf2f7"
        draw.text((21, 64 + i * 25), line, fill=color, font=font(MONO, 21))
    im.save(BASE / f"{name}.png")
    return im


pages = []


def page(title=None):
    im = Image.new("RGB", A4, "white")
    d = ImageDraw.Draw(im)
    if title:
        d.text((MARGIN, 78), title, font=font(BOLD, 37), fill="#152937")
        d.line((MARGIN, 136, A4[0] - MARGIN, 136), fill="#738995", width=2)
    d.text((MARGIN, 1675), "ПиКЯП / ЛР №6", font=font(REGULAR, 23), fill="#667480")
    d.text((A4[0] - MARGIN, 1675), str(len(pages) + 1), font=font(REGULAR, 23),
           fill="#667480", anchor="ra")
    pages.append(im)
    return im, d


def para(d, text, y, size=32, width=65):
    f = font(REGULAR, size)
    for line in textwrap.wrap(text, width=width):
        d.text((MARGIN, y), line, font=f, fill="#192832")
        y += size + 12
    return y + 24


im, d = page()
for i, line in enumerate((
        "Московский государственный технический университет",
        "имени Н. Э. Баумана", "Кафедра ИУ5")):
    d.text((620, 160 + i * 54), line, font=font(REGULAR, 35), fill="#172430", anchor="ma")
for y, size, line in (
    (615, 45, "ОТЧЁТ ПО ЛАБОРАТОРНОЙ РАБОТЕ № 6"),
    (700, 36, "По дисциплине «Парадигмы и конструкции"),
    (748, 36, "языков программирования»"),
    (865, 38, "Разработка Telegram-бота с тремя состояниями"),
    (927, 33, "FIXED GEAR"),
):
    d.text((620, y), line, font=font(BOLD if y in (615, 865) else REGULAR, size),
           fill="#172430", anchor="ma")
d.text((1110, 1220), "Выполнил: Жакыпбаев Асан", font=font(REGULAR, 32),
       fill="#172430", anchor="ra")
d.text((1110, 1270), "Группа ИУ5-34Б", font=font(REGULAR, 32), fill="#172430", anchor="ra")
d.text((620, 1520), "Москва, 2026", font=font(REGULAR, 30), fill="#172430", anchor="ma")

im, d = page("Задание и реализация")
y = para(d, "Задание: разработать Telegram-бота на Python, который может находиться в одном из трёх состояний. Привести исходный код и экраны работы.", 180)
y = para(d, "Источник задания: github.com/ugapanyuk/BKIT_2021/wiki/lab_bot2", y, width=79)
y = para(d, "За основу взят бот FIXED GEAR из лабораторной №5. Сохранены рекомендации по сборке, расчёт передачи, проверка совместимости размеров, чек-лист и источники.", y)
y = para(d, "MENU: начальное состояние. Бот показывает кнопки. «Собрать фикс» переводит в BUILD; «Передача» или «Совместимость» переводят в TOOLS.", y)
y = para(d, "BUILD: бот ждёт пять параметров в одном сообщении. Верный ввод строит рекомендации и возвращает в MENU, неверный оставляет в BUILD.", y)
y = para(d, "TOOLS: бот различает передачу и проверку по формату ввода. Корректный расчёт возвращает в MENU, неверный ввод оставляет в TOOLS.", y)
y = para(d, "Из любого состояния /start, /help и /cancel возвращают в MENU. Чек-лист и источники не меняют состояние. Состояние хранится в памяти по паре (чат, пользователь).", y)
para(d, "Проверка: локальный запуск и 7 автоматических тестов. Обмен с Telegram в тестах подменён; работа через живого бота не проверялась.", y)

demo = capture(["bot.py", "--demo"], "demo_output")
tests = capture(["-m", "unittest", "-v"], "test_output")
console = capture(["bot.py", "--console"], "console_output",
                  "Совместимость\n120 120 42 42 1/8 1/8 1/8\nexit\n")

idx = demo.find("ТЫ: Передача")
idx_end = demo.find("ТЫ: Совместимость")
for title, description, transcript, name, command, limit in (
    ("Экран 1. Сборка", "Фрагмент реального вывода деморежима. Ошибка ввода оставляет бота в BUILD.", demo[:idx].rstrip(), "screen1_build", "python bot.py --demo", None),
    ("Экран 2. Расчёт передачи", "Реальный вывод деморежима: ошибка 46/0, затем успешный расчёт 46/17.", demo[idx:idx_end].rstrip(), "screen2_ratio", "python bot.py --demo", None),
    ("Экран 3. Проверка размеров", "Реальный вывод интерактивного консольного режима. Это не скриншоты Telegram.", console, "screen3_compatibility", "python bot.py --console", None),
    ("Экран 4. Автоматические тесты", "Запуск семи тестов с подменой сети. Реальные сообщения не отправлялись.", tests, "screen4_tests", "python -m unittest -v", None),
):
    im, d = page(title)
    y = para(d, description, 168)
    shot = terminal(transcript, name, command, limit)
    if shot.height > 1635 - y:
        ratio = (1635 - y) / shot.height
        shot = shot.resize((int(shot.width * ratio), int(shot.height * ratio)))
    im.paste(shot, (MARGIN, y))

lines = (BASE / "bot.py").read_text(encoding="utf-8").splitlines()
rows = [(str(i), chunk) for i, line in enumerate(lines, start=1)
        for chunk in (textwrap.wrap(line, 88, subsequent_indent="    ",
                                     replace_whitespace=False, drop_whitespace=False) or [""])]
per_page = 57
total = (len(rows) + per_page - 1) // per_page
previous = None
for offset in range(0, len(rows), per_page):
    _, d = page(f"Приложение. Исходный код ({offset // per_page + 1} из {total})")
    for j, (number, chunk) in enumerate(rows[offset:offset + per_page]):
        label = " " * 4 if previous == number else f"{number:>4}"
        d.text((MARGIN, 155 + j * 25), f"{label}  {chunk}", font=font(MONO, 19), fill="#172430")
        previous = number

pages[0].save(BASE / "Report_Lab6.pdf", "PDF", resolution=150, save_all=True,
              append_images=pages[1:], title="ПиКЯП. ЛР №6. Telegram-бот FIXED GEAR",
              author="Жакыпбаев Асан, ИУ5-34Б")
print(f"Report: {len(pages)} pages.")