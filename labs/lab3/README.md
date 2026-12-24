# ЛР 3. Функциональные возможности Python

Семь самостоятельных заданий. Последнее объединяет решения предыдущих: из записей о вакансиях берутся названия, убираются повторы, отбираются программисты, добавляются подпись «с опытом Python» и случайная зарплата.

## Запуск

Из этой папки (Python 3, стандартная библиотека):

```sh
python lab_python_fp/field.py
python lab_python_fp/gen_random.py
python lab_python_fp/unique.py
python lab_python_fp/sort.py
python lab_python_fp/print_result.py
python lab_python_fp/cm_timer.py
python lab_python_fp/process_data.py demo.json
python lab_python_fp/process_data.py
```

В коротком примере остаются три названия. Запуск без аргумента обрабатывает 4 635 записей: 2 266 уникальных названий, из них восемь начинаются со слова «программист». Зарплата и время меняются от запуска к запуску.

## Файлы

| Файл | Назначение |
|---|---|
| [field.py](lab_python_fp/field.py) | Генератор выбирает одно поле или поднабор полей словарей; отсутствующие значения и `None` пропускает. |
| [gen_random.py](lab_python_fp/gen_random.py) | Генерирует заданное число целых в указанном диапазоне, включая обе границы. |
| [unique.py](lab_python_fp/unique.py) | Итератор `Unique` возвращает первое вхождение; для строк умеет не учитывать регистр. |
| [sort.py](lab_python_fp/sort.py) | Два способа отсортировать числа по убыванию модуля: `abs` и лямбда-функция. |
| [print_result.py](lab_python_fp/print_result.py) | Декоратор печатает имя функции и её результат (число, строку, список или словарь), затем возвращает результат. |
| [cm_timer.py](lab_python_fp/cm_timer.py) | Два контекстных менеджера для замера времени блока: класс и функция с `@contextmanager`. |
| [process_data.py](lab_python_fp/process_data.py) | Читает JSON и выполняет конвейер `f1 → f2 → f3 → f4` с сортировкой, фильтрацией и назначением случайных зарплат. |
| [__init__.py](lab_python_fp/__init__.py) | Маркер Python-пакета, исполняемого кода нет. |
| [data_light.json](lab_python_fp/data_light.json) | Поле `job-name` всех 4 635 записей в исходном порядке. Это единственный столбец, который читает программа. Описания, адреса и контактные поля работодателей не публикуются. [Исходный учебный набор](https://github.com/ugapanyuk/BKIT_2021/blob/main/notebooks/fp/files/data_light.json). |
| [demo.json](demo.json) | Пять записей, на которых удобно показать конвейер и удаление дублей. |
| [REPORT.md](REPORT.md) | Пояснения к семи заданиям, контрольные примеры и вывод. |
| [Отчёт DOCX](PIKYaP_LR3_Zhakypbaev.docx) · [PDF](PIKYaP_LR3_Zhakypbaev.pdf) | Редактируемый и печатный варианты отчёта. |
| [logs/01.txt](logs/01.txt) · [02.txt](logs/02.txt) · [03.txt](logs/03.txt) | Вывод примеров для выбора полей, случайных чисел и итератора `Unique` соответственно. |
| [logs/04.txt](logs/04.txt) · [05.txt](logs/05.txt) · [06.txt](logs/06.txt) | Вывод сортировки, декоратора и таймеров соответственно. |
| [logs/07.txt](logs/07.txt) · [07_demo.txt](logs/07_demo.txt) | Полный и короткий контрольные запуски конвейера. |
| [README.md](README.md) | Карта файлов и порядок запуска. |

[Условия семи заданий](https://github.com/ugapanyuk/BKIT_2022/wiki/lab_python_fp).
