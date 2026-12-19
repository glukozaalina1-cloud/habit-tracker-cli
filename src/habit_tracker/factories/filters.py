"""Closure factories for filtering and transforming habit records."""

from __future__ import annotations

from datetime import date, timedelta
from typing import Callable, Iterable, TypeVar

T = TypeVar("T")
Habit = dict[str, object]


def create_streak_filter(
    min_streak: int,
    as_of: date | None = None,
) -> Callable[[Habit], bool]:
    """Keep habits with a sufficient current streak."""
    if isinstance(min_streak, bool) or not isinstance(min_streak, int) or min_streak < 0:
        raise ValueError("min_streak must be a non-negative integer")

    def predicate(habit: Habit) -> bool:
        dates = _valid_dates(habit)
        return _current_streak(dates, as_of or date.today()) >= min_streak

    return predicate


def create_frequency_filter(
    min_per_week: int, as_of: date | None = None
) -> Callable[[Habit], bool]:
    """Return a predicate based on completions in the trailing seven days."""
    if (
        isinstance(min_per_week, bool)
        or not isinstance(min_per_week, int)
        or not 0 <= min_per_week <= 7
    ):
        raise ValueError("min_per_week must be an integer between 0 and 7")
    end = as_of or date.today()
    start = end - timedelta(days=6)

    def predicate(habit: Habit) -> bool:
        count = sum(start <= item <= end for item in _valid_dates(habit))
        return count >= min_per_week

    return predicate


def create_category_filter(category: str) -> Callable[[Habit], bool]:
    """Return a case-insensitive category predicate."""
    normalized = category.strip().casefold()

    def predicate(habit: Habit) -> bool:
        return str(habit.get("category", "")).casefold() == normalized

    return predicate


def create_pipeline(
    transforms: Iterable[Callable[[T], bool]],
) -> Callable[[Iterable[T]], list[T]]:
    """Compose predicates into a reusable filtering pipeline."""
    predicates = tuple(transforms)

    def process(items: Iterable[T]) -> list[T]:
        result = list(items)
        for predicate in predicates:
            result = [item for item in result if predicate(item)]
        return result

    return process


def _valid_dates(habit: Habit) -> list[date]:
    raw_dates = habit.get("dates", [])
    parsed: list[date] = []
    if not isinstance(raw_dates, list):
        return parsed
    for value in raw_dates:
        try:
            parsed.append(date.fromisoformat(str(value)))
        except ValueError:
            continue
    return sorted(set(parsed))


def _current_streak(completed: list[date], as_of: date) -> int:
    """Count consecutive days ending today or yesterday."""
    if not completed:
        return 0
    completed_set = set(completed)
    cursor = as_of if as_of in completed_set else as_of - timedelta(days=1)
    streak = 0
    while cursor in completed_set:
        streak += 1
        cursor -= timedelta(days=1)
    return streak
