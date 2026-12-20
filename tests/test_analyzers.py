"""Tests for HabitTracker data model and statistics."""

import json
import tempfile
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from datetime import date
from pathlib import Path

from habit_tracker.analyzers import HabitTracker


class TestHabitTracker(unittest.TestCase):
    def setUp(self):
        self.items = [{
            "name": "Run",
            "category": "health",
            "goal_per_week": 5,
            "dates": [
                "2026-12-15", "2026-12-16", "2026-12-17",
                "2026-12-18", "2026-12-19",
            ],
        }]
        self.tracker = HabitTracker.from_habits_list(self.items)

    def test_from_habits_list_constructor(self):
        self.assertEqual(len(self.tracker), 1)

    def test_from_json_constructor(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "habits.json"
            path.write_text(json.dumps(self.items), encoding="utf-8")
            self.assertEqual(len(HabitTracker.from_json(path)), 1)

    def test_missing_file_raises_os_error(self):
        with self.assertRaises(OSError):
            HabitTracker.from_json("missing-habits.json")

    def test_invalid_json_root_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "root.json"
            path.write_text("{}", encoding="utf-8")
            with self.assertRaises(ValueError):
                HabitTracker.from_json(path)

    def test_empty_habit_list_is_supported(self):
        tracker = HabitTracker.from_habits_list([])
        self.assertEqual(len(tracker), 0)
        result = tracker.statistics(date(2026, 12, 19))
        self.assertEqual(result["categories"], {})

    def test_invalid_date_is_rejected(self):
        bad = [dict(self.items[0], dates=["not-a-date"])]
        with self.assertRaises(ValueError):
            HabitTracker(bad)

    def test_invalid_goal_is_rejected(self):
        bad = [dict(self.items[0], goal_per_week=8)]
        with self.assertRaises(ValueError):
            HabitTracker(bad)

    def test_magic_str_and_len(self):
        self.assertEqual(str(self.tracker), "HabitTracker: 1 habits")
        self.assertEqual(len(self.tracker), 1)

    def test_call_finds_habit(self):
        self.assertEqual(self.tracker("run")["name"], "Run")

    def test_call_returns_none_for_unknown_habit(self):
        self.assertIsNone(self.tracker("Swim"))

    def test_iteration(self):
        self.assertEqual([item["name"] for item in self.tracker], ["Run"])

    def test_current_streak(self):
        result = self.tracker.calculate_current_streak(
            self.tracker.habits[0], date(2026, 12, 19)
        )
        self.assertEqual(result, 5)

    def test_longest_streak(self):
        result = self.tracker.longest_streak(self.tracker.habits[0])
        self.assertEqual(result, 5)

    def test_completion_percentage(self):
        result = self.tracker.completion_percentage(
            self.tracker.habits[0], date(2026, 12, 19)
        )
        self.assertEqual(result, 100.0)

    def test_zero_weekly_goal_does_not_divide_by_zero(self):
        habit = dict(self.items[0], goal_per_week=0)
        tracker = HabitTracker([habit])
        result = tracker.completion_percentage(
            tracker.habits[0], date(2026, 12, 19)
        )
        self.assertEqual(result, 0.0)

    def test_save_json_round_trip(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "nested" / "out.json"
            self.tracker.save_json(path)
            loaded = HabitTracker.from_json(path)
            self.assertEqual(loaded.habits, self.tracker.habits)


    def test_call_returns_a_copy_not_internal_record(self):
        found = self.tracker("Run")
        found["name"] = "Changed"
        found["dates"].append("2026-12-20")
        self.assertEqual(self.tracker("Run")["name"], "Run")
        self.assertNotIn("2026-12-20", self.tracker("Run")["dates"])

    def test_iteration_returns_copies_not_internal_records(self):
        habit = next(iter(self.tracker))
        habit["category"] = "changed"
        self.assertEqual(self.tracker("Run")["category"], "health")

    def test_duplicate_names_are_rejected_case_insensitively(self):
        duplicate = dict(self.items[0], name="run")
        with self.assertRaises(ValueError):
            HabitTracker(self.items + [duplicate])

    def test_non_string_date_is_rejected(self):
        bad = [dict(self.items[0], dates=[20261219])]
        with self.assertRaises(ValueError):
            HabitTracker(bad)

    def test_noncanonical_iso_date_is_rejected(self):
        bad = [dict(self.items[0], dates=["20261219"])]
        with self.assertRaises(ValueError):
            HabitTracker(bad)

    def test_statistics_contains_expected_sections(self):
        stats = self.tracker.statistics(date(2026, 12, 19))
        self.assertEqual(stats["total_habits"], 1)
        self.assertIn("current_streaks", stats)
        self.assertIn("categories", stats)

    def test_current_streak_uses_yesterday_if_not_completed_today(self):
        result = self.tracker.calculate_current_streak(
            self.tracker.habits[0], date(2026, 12, 20)
        )
        self.assertEqual(result, 5)

    def test_longest_streak_resets_after_missing_day(self):
        habit = dict(
            self.items[0],
            dates=[
                "2026-12-15",
                "2026-12-16",
                "2026-12-18",
                "2026-12-19",
            ],
        )
        tracker = HabitTracker([habit])

        self.assertEqual(
            tracker.longest_streak(tracker.habits[0]),
            2,
        )


if __name__ == "__main__":
    unittest.main()
