"""Habit data model, validation, loading and statistics."""

from __future__ import annotations

import json
from functools import lru_cache
from collections import Counter
from datetime import date, timedelta
from pathlib import Path
from typing import Any, Iterator

from habit_tracker.decorators.tools import count_calls, log_calls, measure_time


@lru_cache(maxsize=512)
def _parse_date_values(values: tuple[str, ...]) -> frozenset[date]:
    """Parse an immutable date sequence once and reuse it across statistics."""
    return frozenset(date.fromisoformat(value) for value in values)


class HabitTracker:
    """Store and analyze a collection of habit dictionaries."""

    def __init__(self, habits: list[dict[str, Any]]) -> None:
        self._habits = [self._validate_habit(item) for item in habits]
        names = [item["name"].casefold() for item in self._habits]
        if len(names) != len(set(names)):
            raise ValueError("Habit names must be unique (case-insensitive)")

    @classmethod
    def from_json(cls, path: str | Path) -> "HabitTracker":
        """Build a tracker from a JSON file."""
        source = Path(path)
        with source.open("r", encoding="utf-8") as file:
            payload = json.load(file)
        if not isinstance(payload, list):
            raise ValueError("The JSON root must be a list")
        return cls(payload)

    @classmethod
    def from_habits_list(cls, habits: list[dict[str, Any]]) -> "HabitTracker":
        """Build a tracker directly from a list of habit records."""
        return cls(habits)

    def save_json(self, path: str | Path) -> None:
        """Save all habits as UTF-8 JSON."""
        destination = Path(path)
        destination.parent.mkdir(parents=True, exist_ok=True)
        with destination.open("w", encoding="utf-8") as file:
            json.dump(self._habits, file, ensure_ascii=False, indent=2)
            file.write("\n")

    def __len__(self) -> int:
        """Return the number of tracked habits."""
        return len(self._habits)

    def __str__(self) -> str:
        """Return a short human-readable summary."""
        return f"HabitTracker: {len(self)} habits"

    def __call__(self, name: str) -> dict[str, Any] | None:
        """Find a habit by name and return an independent copy."""
        habit = next(
            (item for item in self._habits
             if item["name"].casefold() == name.casefold()),
            None,
        )
        return self._copy_habit(habit) if habit is not None else None

    def __iter__(self) -> Iterator[dict[str, Any]]:
        """Iterate over independent copies of stored habits."""
        return iter(self.habits)

    @staticmethod
    def _copy_habit(habit: dict[str, Any]) -> dict[str, Any]:
        """Return a copy that does not expose mutable internal values."""
        return {**habit, "dates": list(habit["dates"])}

    @property
    def habits(self) -> list[dict[str, Any]]:
        """Return independent copies of all stored records."""
        return [self._copy_habit(item) for item in self._habits]

    @log_calls
    @count_calls
    @measure_time
    def calculate_current_streak(
        self,
        habit: dict[str, Any],
        as_of: date | None = None,
    ) -> int:
        """Calculate consecutive completion days ending today or yesterday."""
        completed = _parse_date_values(tuple(habit["dates"]))
        if not completed:
            return 0
        reference = as_of or date.today()
        cursor = (
            reference if reference in completed
            else reference - timedelta(days=1)
        )
        streak = 0
        while cursor in completed:
            streak += 1
            cursor -= timedelta(days=1)
        return streak

    def longest_streak(self, habit: dict[str, Any]) -> int:
        """Return the longest consecutive run in a habit's full history."""
        dates = sorted(_parse_date_values(tuple(habit["dates"])))
        longest = current = 0
        previous: date | None = None
        for item in dates:
            is_consecutive = previous and item == previous + timedelta(days=1)
            current = current + 1 if is_consecutive else 1
            longest = max(longest, current)
            previous = item
        return longest

    def completion_percentage(
        self,
        habit: dict[str, Any],
        as_of: date | None = None,
    ) -> float:
        """Calculate completions against the weekly goal for seven days."""
        reference = as_of or date.today()
        start = reference - timedelta(days=6)
        completed = {
            item for item in _parse_date_values(tuple(habit["dates"]))
            if start <= item <= reference
        }
        goal = int(habit["goal_per_week"])
        if goal == 0:
            return 0.0
        return round(min(len(completed) / goal * 100.0, 100.0), 2)

    def statistics(self, as_of: date | None = None) -> dict[str, Any]:
        """Return aggregate counts and category statistics."""
        reference = as_of or date.today()
        categories = Counter(str(item["category"]) for item in self._habits)
        return {
            "total_habits": len(self),
            "categories": dict(sorted(categories.items())),
            "longest_streaks": {
                str(item["name"]): self.longest_streak(item)
                for item in self._habits
            },
            "current_streaks": {
                str(item["name"]): self.calculate_current_streak(
                    item, reference
                )
                for item in self._habits
            },
            "completion_percentages": {
                str(item["name"]): self.completion_percentage(item, reference)
                for item in self._habits
            },
        }

    @staticmethod
    def _validate_habit(habit: dict[str, Any]) -> dict[str, Any]:
        """Validate and normalize one habit record."""
        if not isinstance(habit, dict):
            raise ValueError("Each habit must be a JSON object")
        required = {"name", "dates", "goal_per_week", "category"}
        missing = required - habit.keys()
        if missing:
            missing_fields = ", ".join(sorted(missing))
            raise ValueError(f"Missing habit fields: {missing_fields}")
        if not isinstance(habit["name"], str) or not habit["name"].strip():
            raise ValueError("Habit name must be a non-empty string")
        if (
            not isinstance(habit["category"], str)
            or not habit["category"].strip()
        ):
            raise ValueError("Habit category must be a non-empty string")
        if not isinstance(habit["dates"], list):
            raise ValueError("Habit dates must be a list")
        dates: list[str] = []
        for value in habit["dates"]:
            if not isinstance(value, str):
                raise ValueError(f"Completion date must be a string: {value!r}")
            try:
                parsed = date.fromisoformat(value)
            except ValueError as error:
                message = f"Invalid completion date: {value}"
                raise ValueError(message) from error
            if parsed.isoformat() != value:
                raise ValueError(
                    f"Completion date must use YYYY-MM-DD format: {value}"
                )
            dates.append(value)
        goal = habit["goal_per_week"]
        if (
            isinstance(goal, bool)
            or not isinstance(goal, int)
            or not 0 <= goal <= 7
        ):
            raise ValueError("goal_per_week must be an integer from 0 to 7")
        return {
            "name": habit["name"].strip(),
            "category": habit["category"].strip(),
            "goal_per_week": goal,
            "dates": sorted(set(dates)),
        }
