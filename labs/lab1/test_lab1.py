"""Каждый случай запускается во всех трёх отдельных процессах Python."""
import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).parent
FILES = ("procedural.py", "object_oriented.py", "pattern.py")
CASES = (
    (("1", "-5", "4"), "", "Корни: -2, -1, 1, 2"),
    (("1", "-4", "4"), "", "Корни: -1.41421356237, 1.41421356237"),
    (("1", "2", "1"), "", "Действительных корней нет."),
    (("1", "0", "1"), "", "Действительных корней нет."),
    (("1", "0", "0"), "", "Корни: 0"),
    (("1", "-1", "0"), "", "Корни: -1, 0, 1"),
    (("0", "1", "-4"), "", "Корни: -2, 2"),
    (("0", "0", "0"), "", "Ответ: любое действительное x."),
    (("0", "0", "1"), "", "Действительных корней нет."),
    (("?", "-5", "4"), "NaN\n1\n", "Корни: -2, -1, 1, 2"),
    (("1",), "-5\n4\n", "Корни: -2, -1, 1, 2"),
    ((), "0,5\n-2,5\n2\n", "Корни: -2, -1, 1, 2"),
)


class Lab1(unittest.TestCase):
    pass


def make_test(file, args, stdin, expected):
    def run(self):
        p = subprocess.run([sys.executable, str(HERE / file), *args],
                           input=stdin, text=True, capture_output=True,
                           encoding="utf-8", timeout=5, check=True)
        self.assertTrue(p.stdout.rstrip().endswith(expected), p.stdout)
        if args and args[0] == "?":
            self.assertEqual(p.stdout.count("Ошибка:"), 2)
        if args == ("1", "-5", "4"):
            self.assertIn("D = 9", p.stdout)
    return run


for file in FILES:
    for i, case in enumerate(CASES, 1):
        setattr(Lab1, f"test_{file[:-3]}_{i:02}", make_test(file, *case))

if __name__ == "__main__":
    unittest.main()
