from typing import TypeVar


T = TypeVar("T")


def chunk_items(items: list[T], size: int = 10) -> list[list[T]]:
    step = max(1, int(size))
    return [items[i : i + step] for i in range(0, len(items), step)]
