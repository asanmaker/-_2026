from contextlib import contextmanager
from time import perf_counter, sleep


class cm_timer_1:
    def __enter__(self):
        self.start = perf_counter()
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        print('time:', round(perf_counter() - self.start, 6))


@contextmanager
def cm_timer_2():
    start = perf_counter()
    try:
        yield
    finally:
        print('time:', round(perf_counter() - start, 6))


if __name__ == '__main__':
    with cm_timer_1():
        sleep(0.1)
    with cm_timer_2():
        sleep(0.2)
