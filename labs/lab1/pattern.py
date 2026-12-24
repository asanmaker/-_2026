"""Функциональный вариант: сопоставление с образцом."""
from common import show


def solve(a, b, c):
    match (a, b, c):
        case (0, 0, 0):
            return None
        case (0, 0, _):
            return []
        case (0, _, _):
            return [-c / b]
        case _:
            d = b * b - 4 * a * c
            match d:
                case x if x < 0:
                    return []
                case 0:
                    return [-b / (2 * a)]
                case _:
                    return [(-b + s * d.sqrt()) / (2 * a)
                            for s in (-1, 1)]


if __name__ == "__main__":
    show(solve)
