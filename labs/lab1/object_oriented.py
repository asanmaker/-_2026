"""Объектно-ориентированный вариант."""
from dataclasses import dataclass
from decimal import Decimal
from common import show


@dataclass
class Equation:
    a: Decimal
    b: Decimal
    c: Decimal

    @property
    def discriminant(self):
        return self.b ** 2 - 4 * self.a * self.c

    def roots_y(self):
        if not self.a:
            if self.b:
                return [-self.c / self.b]
            return None if not self.c else []
        d = self.discriminant
        if d < 0:
            return []
        den = 2 * self.a
        if d == 0:
            return [-self.b / den]
        return [(-self.b + t * d.sqrt()) / den for t in (-1, 1)]


if __name__ == "__main__":
    show(lambda a, b, c: Equation(a, b, c).roots_y())
