from abc import ABC, abstractmethod
from collections.abc import Iterator
from typing import TypeVar, Generic

from paddle_billing.Entities.Collections.Paginator import Paginator as Paginator

T = TypeVar("T")


class Collection(ABC, Generic[T], Iterator[T]):
    def __init__(self, items, paginator: Paginator | None = None):
        self.items = items
        self.paginator = paginator
        self._pointer = 0

    @abstractmethod
    def from_list(self, data, paginator: Paginator | None = None):
        pass

    def __iter__(self) -> Iterator[T]:
        self._pointer = 0

        return self._iterate()

    def _iterate(self) -> Iterator[T]:
        # Each loop keeps its own position, so a nested loop or an `in` check does not move an outer loop
        position = 0
        while position < len(self.items) or self._load_next_page():
            if position < len(self.items):
                self._pointer = position + 1
                yield self.items[position]
                position += 1

    def _load_next_page(self) -> bool:
        if not (self.paginator and self.paginator.has_more):
            return False

        new_collection = self.paginator.next_page()
        self.items.extend(new_collection.items)  # Append new items
        self.paginator = new_collection.paginator

        return True

    def __next__(self) -> T:
        while self._pointer >= len(self.items):
            if not self._load_next_page():
                raise StopIteration

        result = self.items[self._pointer]
        self._pointer += 1

        return result

    def current(self) -> T:
        return self.items[self._pointer]

    def key(self) -> str | int:
        return getattr(self.items[self._pointer], "id", self._pointer)
