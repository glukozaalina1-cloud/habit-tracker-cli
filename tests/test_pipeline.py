"""Tests for processing pipeline, decorators and CLI."""

import json
import tempfile
import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from argparse import Namespace
from pathlib import Path
from unittest.mock import Mock

from habit_tracker.decorators import count_calls, measure_time, retry
from habit_tracker.pipeline import HabitPipeline
from habit_tracker.logger import setup_logging
from main import build_parser, run


class TestPipelineAndDecorators(unittest.TestCase):
    def setUp(self):
        self.items = [
            {
                "name": "zebra", "category": "x",
                "goal_per_week": 1, "dates": [],
            },
            {
                "name": "Alpha", "category": "x",
                "goal_per_week": 1, "dates": [],
            },
        ]

    def test_pipeline_sorts_by_name(self):
        result = HabitPipeline().process(self.items)
        self.assertEqual([item["name"] for item in result], ["Alpha", "zebra"])

    def test_pipeline_is_callable(self):
        self.assertEqual(len(HabitPipeline()(self.items)), 2)

    def test_count_calls_decorator(self):
        @count_calls
        def add(a, b):
            return a + b
        self.assertEqual(add(2, 3), 5)
        self.assertEqual(add.call_count, 1)

    def test_measure_time_preserves_result(self):
        @measure_time
        def answer():
            return 42
        self.assertEqual(answer(), 42)

    def test_retry_retries_then_succeeds(self):
        attempts = {"count": 0}
        @retry(max_attempts=3, exceptions=(ValueError,))
        def unstable():
            attempts["count"] += 1
            if attempts["count"] < 2:
                raise ValueError("temporary")
            return "ok"
        self.assertEqual(unstable(), "ok")
        self.assertEqual(attempts["count"], 2)

    def test_retry_rejects_zero_attempts(self):
        with self.assertRaises(ValueError):
            retry(0)

    def test_cli_rejects_weekly_frequency_above_seven(self):
        parser = build_parser()
        with self.assertRaises(SystemExit):
            parser.parse_args([
                "-i", "in.json", "-o", "out.json", "-m", "process",
                "--min-per-week", "8",
            ])

    def test_cli_accepts_strict_iso_date(self):
        args = build_parser().parse_args([
            "-i", "in.json", "-o", "out.json", "-m", "stats",
            "--as-of", "2026-12-20",
        ])
        self.assertEqual(args.as_of, date(2026, 12, 20))

    def test_cli_rejects_noncanonical_iso_date(self):
        for value in ("2026-1-02", "2026-12-2", "20261220", "2026/12/20"):
            with self.subTest(value=value):
                with self.assertRaises(SystemExit):
                    build_parser().parse_args([
                        "-i", "in.json", "-o", "out.json", "-m", "stats",
                        "--as-of", value,
                    ])

    def test_cli_rejects_impossible_calendar_date(self):
        with self.assertRaises(SystemExit):
            build_parser().parse_args([
                "-i", "in.json", "-o", "out.json", "-m", "stats",
                "--as-of", "2026-02-30",
            ])

    def test_cli_accepts_weekly_frequency_seven(self):
        parser = build_parser()
        args = parser.parse_args([
            "-i", "in.json", "-o", "out.json", "-m", "process",
            "--min-per-week", "7",
        ])
        self.assertEqual(args.min_per_week, 7)

    def test_cli_returns_one_for_missing_input(self):
        args = Namespace(
            input="missing.json", output="out.json", mode="stats",
            as_of=None, min_streak=None, min_per_week=None, category=None,
        )
        self.assertEqual(run(args, Mock()), 1)

    def test_logger_configures_console_and_file_handlers(self):
        import logging

        from habit_tracker.logger import setup_logging

        with tempfile.TemporaryDirectory() as folder:
            log_path = Path(folder) / "app.log"
            logger = setup_logging(verbose=True, log_path=log_path)

            try:
                self.assertTrue(
                    any(isinstance(handler, logging.FileHandler)
                        for handler in logger.handlers)
                )
                self.assertTrue(
                    any(isinstance(handler, logging.StreamHandler)
                        and not isinstance(handler, logging.FileHandler)
                        for handler in logger.handlers)
                )

                logger.info("тестовая запись")
                for handler in logger.handlers:
                    handler.flush()

                self.assertTrue(log_path.exists())
                self.assertIn(
                    "тестовая запись",
                    log_path.read_text(encoding="utf-8"),
                )
            finally:
                for handler in logger.handlers[:]:
                    logger.removeHandler(handler)
                    handler.close()


    def test_cli_returns_two_when_output_path_is_directory(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "in.json"
            source.write_text(json.dumps(self.items), encoding="utf-8")
            args = Namespace(
                input=str(source), output=folder, mode="stats",
                as_of="2026-12-19", min_streak=None,
                min_per_week=None, category=None,
            )
            self.assertEqual(run(args, Mock()), 2)

    def test_cli_returns_three_for_invalid_input(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "bad.json"
            source.write_text("{broken", encoding="utf-8")
            args = Namespace(
                input=str(source), output=str(Path(folder) / "out.json"),
                mode="stats", as_of=None, min_streak=None,
                min_per_week=None, category=None,
            )
            self.assertEqual(run(args, Mock()), 3)

    def test_cli_process_writes_filtered_result(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "in.json"
            output = Path(folder) / "out.json"
            source.write_text(json.dumps(self.items), encoding="utf-8")
            args = Namespace(
                input=str(source), output=str(output), mode="process",
                as_of="2026-12-19", min_streak=None,
                min_per_week=None, category="x",
            )
            self.assertEqual(run(args, Mock()), 0)
            saved = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(len(saved), 2)
            self.assertIn("current_streak", saved[0])
            self.assertIn("completion_percentage", saved[0])


if __name__ == "__main__":
    unittest.main()
