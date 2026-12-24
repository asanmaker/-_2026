"""Общий ввод и вывод для трёх консольных программ."""
import sys
from decimal import Decimal, InvalidOperation


def read_value(name, value=None):
    while True:
        if value is None:
            value = input(f"Введите {name}: ")
        try:
            number = Decimal(value.strip().replace(",", "."))
            if number.is_finite():
                return number
        except InvalidOperation:
            pass
        print(f"Ошибка: {name} должен быть действительным числом.")
        value = None


def show(solve):
    args = sys.argv[1:4]
    a, b, c = [read_value(n, args[i] if i < len(args) else None)
               for i, n in enumerate("ABC")]
    if a:
        print(f"D = {b * b - 4 * a * c}")
    else:
        print("A = 0: уравнение вырожденное.")
    ys = solve(a, b, c)
    if ys is None:
        print("Ответ: любое действительное x.")
        return
    xs = set()
    for y in ys:
        if y >= 0:
            s = y.sqrt() if y else Decimal(0)
            xs.update((s, -s))
    if xs:
        print("Корни:", ", ".join(f"{x:.12g}" for x in sorted(xs)))
    else:
        print("Действительных корней нет.")
