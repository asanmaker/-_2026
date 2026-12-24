"""Учебный пример: локальный ввод-вывод и вычисления в процессах."""
import asyncio
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context

SIGNALS = {"A": 1, "B": 2, "C": 3}


async def handle(reader, writer):
    try:
        key = (await reader.readline()).decode().strip()
        value = SIGNALS.get(key)
        reply = str(value) if value is not None else "UNKNOWN"
        writer.write((reply + "\n").encode())
        await writer.drain()
    finally:
        writer.close()
        await writer.wait_closed()


async def request(port, key):
    reader, writer = await asyncio.open_connection("127.0.0.1", port)
    try:
        writer.write((key + "\n").encode())
        await writer.drain()
        reply = (await reader.readline()).decode().strip()
        if reply == "UNKNOWN":
            raise ValueError(f"Неизвестный канал: {key}")
        return int(reply)
    finally:
        writer.close()
        await writer.wait_closed()


async def collect(keys):
    server = await asyncio.start_server(handle, "127.0.0.1", 0)
    async with server:
        port = server.sockets[0].getsockname()[1]
        return await asyncio.gather(*(request(port, k) for k in keys))


def squares(bounds):
    lo, hi = bounds
    return sum(i * i for i in range(lo, hi))


def partial_sums(n, parts=4, workers=2):
    if n < 0 or parts < 1 or workers < 1:
        raise ValueError("Недопустимые параметры")
    ranges = [(1 + n * i // parts, 1 + n * (i + 1) // parts)
              for i in range(parts)]
    with ProcessPoolExecutor(max_workers=workers,
                             mp_context=get_context("spawn")) as pool:
        return list(pool.map(squares, ranges))


if __name__ == "__main__":
    print("Каналы A, B, C:", asyncio.run(collect("ABC")))
    n = 100_000
    blocks = partial_sums(n)
    print("Суммы по блокам:", blocks)
    actual = sum(blocks)
    expected = n * (n + 1) * (2 * n + 1) // 6
    print("Итого:", actual)
    print("Совпадение с формулой:", actual == expected)
