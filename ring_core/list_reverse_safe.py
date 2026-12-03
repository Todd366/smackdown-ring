from typing import TypeVar


T = TypeVar("T")


def reversed_copy(items: list[T]) -> list[T]:
    return list(reversed(items))
