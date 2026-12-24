# Fixed Gear: лабораторная работа №5
Упрощённая самостоятельная версия. Три обычные кнопки, словари для сообщений и if: нет мастера сборки, классов, внешних библиотек и хранения состояния.

- Чек-лист: порядок подбора деталей.
- Совместимость: что сверить у рамы, втулки и трансмиссии.
- Передача: пример расчёта 46/17 ≈ 2.71.

## Проверка
- `python bot.py --demo` — без Telegram и токена.
- `python -m unittest -v` — проверка ответов, точки входа и запросов (сетевой вызов подменён).

## Запуск в Telegram
В PowerShell, из папки проекта:
```powershell
$env:BOT_TOKEN = Read-Host "Токен нового тестового бота"
python bot.py
```
Открой этого бота и отправь /start. Используй отдельного тестового бота, не запускай два процесса на одном токене и не сохраняй токен в файлах проекта.

## Источники
- [Задание](https://github.com/ugapanyuk/BKIT_2021/wiki/lab_bot1)
- [Sheldon Brown: Fixed Gear Conversions](https://www.sheldonbrown.com/fixed-conversion.html)
- [VeloSolo: FAQ](https://velosolo.co.uk/faq.html)

## Файлы лабораторной

| Файл | Назначение |
|---|---|
| [bot.py](bot.py) | Текст ответов и клавиатура трёх действий; `poll` принимает обновления, `answer` выбирает ответ. Опция `--demo` работает без сети. |
| [test_bot.py](test_bot.py) | Четыре теста: ответы, параметры запросов Telegram с подменой сети, деморежим, запуск без токена. |
| [demo_output.txt](demo_output.txt) · [test_output.txt](test_output.txt) | Сохранённые выводы демонстрации и тестов соответственно. |
| [make_report.py](make_report.py) | Запускает демо и тесты, оформляет вывод в PNG и собирает HTML-исходник отчёта. Для генерации нужны Pillow и шрифт Consolas из Windows. |
| [demo_screen.png](demo_screen.png) | Иллюстрация консольного деморежима для отчёта. |
| [report.html](report.html) | Редактируемый HTML-исходник отчёта, использует соседний PNG. |
| [Lab5_Fixed_Gear_Zhakypbaev.pdf](Lab5_Fixed_Gear_Zhakypbaev.pdf) | Печатная версия отчёта. |
| [README.md](README.md) | Команды, устройство и описание файлов. |
