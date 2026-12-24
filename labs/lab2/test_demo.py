import asyncio
import unittest
from demo import collect, partial_sums


class AsyncTest(unittest.TestCase):
    def test_requests(self):
        self.assertEqual(asyncio.run(collect("ABC")), [1, 2, 3])

    def test_order_and_repeat(self):
        self.assertEqual(asyncio.run(collect("CABA")), [3, 1, 2, 1])

    def test_unknown(self):
        with self.assertRaisesRegex(ValueError, "Неизвестный канал"):
            asyncio.run(collect("Z"))

    def test_no_requests(self):
        self.assertEqual(asyncio.run(collect("")), [])


class ProcessTest(unittest.TestCase):
    def test_large(self):
        n = 100_000
        self.assertEqual(sum(partial_sums(n)), n*(n+1)*(2*n+1)//6)

    def test_uneven(self):
        self.assertEqual(partial_sums(10, parts=3), [14, 77, 294])

    def test_more_blocks_than_numbers(self):
        self.assertEqual(partial_sums(2, parts=4), [0, 1, 0, 4])

    def test_empty(self):
        self.assertEqual(partial_sums(0, parts=2), [0, 0])

    def test_invalid(self):
        for args in ((-1, 2, 1), (10, 0, 1), (10, 1, 0)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                partial_sums(*args)


if __name__ == "__main__":
    unittest.main()
