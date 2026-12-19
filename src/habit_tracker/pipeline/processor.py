"""Pipeline class for sequential habit filtering and sorting."""

from __future__ import annotations

from collections.abc import Callable, Iterable
from typing import Any


class HabitPipeline:
    """Apply configured predicates, then sort habits by name."""

    def __init__(
        self,
        filters: Iterable[Callable[[dict[str, Any]], bool]] = (),
    ) -> None:
        self._filters = tuple(filters)

    def process(
        self,
        habits: Iterable[dict[str, Any]],
    ) -> list[dict[str, Any]]:
        """Filter the input records and return them sorted by name."""
        result = list(habits)
        for predicate in self._filters:
            result = [habit for habit in result if predicate(habit)]
        return sorted(result, key=lambda item: str(item["name"]).casefold())

    def __call__(
        self,
        habits: Iterable[dict[str, Any]],
    ) -> list[dict[str, Any]]:
        """Allow the pipeline instance to be called like a function."""
        return self.process(habits)

    def __iter__(self):
        """Iterate over the configured predicates."""
        return iter(self._filters)
