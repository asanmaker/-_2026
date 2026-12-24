import html
import os
from pathlib import Path
import subprocess
import sys
import textwrap

from PIL import Image, ImageDraw, ImageFont

root = Path(__file__).parent
env = dict(os.environ, PYTHONIOENCODING="utf8", PYTHONDONTWRITEBYTECODE="1")
demo = subprocess.check_output([sys.executable, "bot.py", "--demo"], cwd=root,
                               text=True, encoding="utf-8", env=env)
(root / "demo_output.txt").write_text(demo, encoding="utf-8")
tests = subprocess.run([sys.executable, "-m", "unittest", "-v"], cwd=root,
                       text=True, encoding="utf-8", capture_output=True, check=True, env=env)
(root / "test_output.txt").write_text(tests.stderr, encoding="utf-8")
font = ImageFont.truetype(r"C:\Windows\Fonts\consola.ttf", 22)
rows = ["$ python bot.py --demo", ""]
for row in demo.strip().splitlines():
    rows.extend(textwrap.wrap(row, width=82, replace_whitespace=False) or [""])
image = Image.new("RGB", (1100, 60 + 31 * len(rows)), "#20242b")
draw = ImageDraw.Draw(image)
for i, line in enumerate(rows):
    color = "#7de3c7" if line.startswith((">>>", "$")) else "#f0f3f8"
    draw.text((28, 27 + i * 31), line, font=font, fill=color)
image.save(root / "demo_screen.png")

lines = (root / "bot.py").read_text(encoding="utf-8").splitlines()
sections = []
for number in range(0, len(lines), 43):
    snippet = "\n".join(f"{i:02}  {value}" for i, value in enumerate(lines[number:number+43], number+1))
    sections.append('<section class="page"><h2>Исходный код bot.py</h2>'
                    + f'<p>Строки {number+1}–{min(number+43, len(lines))}</p>'
                    + '<pre>' + html.escape(snippet) + '</pre></section>')
test_text = html.escape(tests.stderr.strip())
template = """<!doctype html>
<html lang="ru"><meta charset="utf-8"><title>ПиКЯП · Лабораторная работа №5</title>
<style>
@page {size:A4; margin:21mm 21mm 20mm 25mm}
body {font:13pt/1.42 "Times New Roman",serif;color:#111}
h1 {font-size:21pt;line-height:1.32} h2 {font-size:17pt}
.cover {height:247mm;position:relative;text-align:center}
.cover-title {margin-top:57mm}
.student {margin-top:39mm;margin-left:88mm;text-align:left}
.city {position:absolute;bottom:2mm;width:100%}
.page {break-before:page}
pre {font:8.6pt/1.35 Consolas,monospace;white-space:pre-wrap;overflow-wrap:anywhere}
img {width:100%;height:auto;max-height:160mm;object-fit:contain}
a {color:inherit}
figcaption {font-size:11pt;text-align:center}
figure {margin:0}
</style>
<section class="cover">
<div>Московский государственный технический университет<br>имени Н. Э. Баумана</div>
<p>Кафедра ИУ5</p>
<div class="cover-title">
<h1>Лабораторная работа № 5</h1>
<p>по дисциплине «Парадигмы и конструкции языков программирования»</p>
<p>Telegram-бот «Fixed Gear»</p></div>
<p class="student">Выполнил: Жакыпбаев Асан<br>Группа: ИУ5-34Б</p>
<p class="city">Москва, 2026</p>
</section>
<section class="page">
<h2>Задание</h2><p>Разработать Telegram-бота на Python, который отвечает пользователю по нажатию кнопок.</p>
<h2>Что делает бот</h2><p>Бот помогает составить список деталей для велосипеда с фиксированной передачей. После команды <code>/start</code> он выводит три кнопки:</p>
<ol><li><b>Чек-лист.</b> Перечисляет, что нужно купить для сборки.</li>
<li><b>Совместимость.</b> Подсказывает, какие размеры и стандарты сверить.</li>
<li><b>Передача.</b> Показывает пример 46/17 ≈ 2,71 оборота колеса за один оборот педалей.</li></ol>
<p>В цикле бот получает сообщения через <code>getUpdates</code>. Ветка <code>if</code> выбирает ответ по тексту кнопки. Затем бот отправляет ответ и клавиатуру через <code>sendMessage</code>. Здесь нет цепочки вопросов, базы данных и сохранения этапов диалога.</p>
<h2>Источники</h2>
<ul><li><a href="https://github.com/ugapanyuk/BKIT_2021/wiki/lab_bot1">Условие лабораторной работы</a></li>
<li><a href="https://www.sheldonbrown.com/fixed-conversion.html">Sheldon Brown, Fixed Gear Conversions</a></li>
<li><a href="https://velosolo.co.uk/faq.html">VeloSolo, FAQ</a></li></ul>
</section>
{{CODE}}
<section class="page">
<h2>Проверка работы</h2>
<p>Команда <code>python bot.py --demo</code> выводит ответы на команду <code>/start</code> и все три кнопки без подключения к Telegram.</p>
<figure><img src="demo_screen.png" alt="Реальный вывод локальной команды python bot.py --demo"><figcaption>Рисунок 1. Фактический вывод деморежима, оформленный как изображение. Это не скриншот Telegram.</figcaption></figure>
<p>Четыре автоматических теста прошли: проверены ответы, деморежим, запуск без токена и данные запросов с подменой Telegram API. Новая версия в реальном Telegram не запускалась.</p>
</section>
</html>
"""
(root / "report.html").write_text(template.replace("{{CODE}}", "\n".join(sections)), encoding="utf-8")
print("report.html and demo_screen.png ready")
