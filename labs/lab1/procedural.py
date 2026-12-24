"""Процедурный вариант."""
from common import show


def solve(a, b, c):
    if a == 0:
        if b != 0:
            return [-c / b]
        return None if c == 0 else []
    d = b * b - 4 * a * c
    if d < 0:
        return []
    if d == 0:
        return [-b / (2 * a)]
    s = d.sqrt()
    return [(-b - s) / (2 * a), (-b + s) / (2 * a)]


if __name__ == "__main__":
    show(solve)
