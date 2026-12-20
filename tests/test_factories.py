"""Tests for closure factories."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from datetime import date

from habit_tracker.factories import (
    create_category_filter,
    create_frequency_filter,
    create_pipeline,
    create_streak_filter,
)


class TestFactories(unittest.TestCase):
    def setUp(self):
        self.habit = {
            "name": "Run",
            "category": "Health",
            "goal_per_week": 4,
            "dates": [
                "2026-12-15", "2026-12-16", "2026-12-17",
                "2026-12-18", "2026-12-19",
            ],
        }

    def test_category_filter_matches_case_insensitively(self):
        self.assertTrue(create_category_filter("health")(self.habit))

    def test_category_filter_rejects_other_category(self):
        self.assertFalse(create_category_filter("study")(self.habit))

    def test_streak_filter_counts_current_streak(self):
        predicate = create_streak_filter(5, date(2026, 12, 19))
        self.assertTrue(predicate(self.habit))

    def test_streak_filter_rejects_too_short_streak(self):
        predicate = create_streak_filter(6, date(2026, 12, 19))
        self.assertFalse(predicate(self.habit))

    def test_streak_filter_accepts_yesterday_as_last_completion(self):
        predicate = create_streak_filter(5, date(2026, 12, 20))
        self.assertTrue(predicate(self.habit))

    def test_frequency_filter_counts_seven_day_window(self):
        predicate = create_frequency_filter(5, date(2026, 12, 19))
        self.assertTrue(predicate(self.habit))

    def test_frequency_filter_rejects_insufficient_frequency(self):
        predicate = create_frequency_filter(6, date(2026, 12, 19))
        self.assertFalse(predicate(self.habit))

    def test_pipeline_applies_all_predicates(self):
        pipeline = create_pipeline([
            create_category_filter("health"),
            create_streak_filter(5, date(2026, 12, 19)),
        ])
        self.assertEqual(pipeline([self.habit]), [self.habit])

    def test_negative_streak_is_invalid(self):
        with self.assertRaises(ValueError):
            create_streak_filter(-1)

    def test_negative_frequency_is_invalid(self):
        with self.assertRaises(ValueError):
            create_frequency_filter(-1)

    def test_frequency_above_seven_is_invalid(self):
        with self.assertRaises(ValueError):
            create_frequency_filter(8)

    def test_non_integer_frequency_is_invalid(self):
        with self.assertRaises(ValueError):
            create_frequency_filter(2.5)

    def test_streak_filter_ignores_invalid_date_values(self):
        habit = dict(self.habit, dates=["2026-12-19", "not-a-date"])
        self.assertTrue(create_streak_filter(1, date(2026, 12, 19))(habit))

    def test_streak_filter_handles_non_list_dates(self):
        habit = dict(self.habit, dates="2026-12-19")
        self.assertFalse(create_streak_filter(1, date(2026, 12, 19))(habit))


if __name__ == "__main__":
    unittest.main()
