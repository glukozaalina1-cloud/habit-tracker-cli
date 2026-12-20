"""Command-line entry point for Habit Tracker CLI."""

from __future__ import annotations

import argparse
import json
import logging
import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from habit_tracker import (  # noqa: E402
    HabitPipeline,
    HabitTracker,
    create_category_filter,
    create_frequency_filter,
    create_streak_filter,
    __version__,
)
from habit_tracker.logger import setup_logging  # noqa: E402


def non_negative_int(value: str) -> int:
    """Parse a non-negative integer CLI argument."""
    try:
        number = int(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError("ожидается целое число") from error
    if number < 0:
        message = "значение должно быть неотрицательным"
        raise argparse.ArgumentTypeError(message)
    return number


def iso_date(value: str) -> date:
    """Parse a calendar date written exactly as YYYY-MM-DD."""
    if not re.fullmatch(r"\\d{4}-\\d{2}-\\d{2}", value):
        raise argparse.ArgumentTypeError(
            "дата должна иметь строгий формат YYYY-MM-DD"
        )
    try:
        return date.fromisoformat(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError(
            "указана несуществующая календарная дата"
        ) from error


def weekly_frequency(value: str) -> int:
    """Parse a weekly frequency threshold in the inclusive range 0..7."""
    number = non_negative_int(value)
    if number > 7:
        raise argparse.ArgumentTypeError("значение должно быть от 0 до 7")
    return number


def build_parser() -> argparse.ArgumentParser:
    """Create the CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="habit-tracker",
        description=(
            "Консольный трекер привычек: фильтрация, серии и статистика."
        ),
    )
    parser.add_argument(
        "--input", "-i", required=True,
        help="путь к JSON-файлу с привычками",
    )
    parser.add_argument(
        "--output", "-o", required=True,
        help="путь для JSON-результата",
    )
    parser.add_argument(
        "--mode", "-m", required=True,
        choices=("process", "analyze", "stats"), help="режим работы",
    )
    parser.add_argument(
        "--verbose", "-v", action="store_true",
        help="включить подробное логирование DEBUG",
    )
    parser.add_argument(
        "--min-streak", type=non_negative_int,
        help="минимальная текущая серия в днях",
    )
    parser.add_argument(
        "--min-per-week", type=weekly_frequency,
        help="минимум выполнений за последние 7 дней",
    )
    parser.add_argument(
        "--category", help="оставить привычки указанной категории"
    )
    parser.add_argument(
        "--as-of", type=iso_date,
        help="дата расчёта в формате YYYY-MM-DD (по умолчанию сегодня)",
    )
    parser.add_argument(
        "--version", action="version", version=f"%(prog)s {__version__}"
    )
    return parser


def run(args: argparse.Namespace, logger: logging.Logger) -> int:
    """Execute a selected command and return the documented exit code."""
    input_path = Path(args.input)
    if not input_path.is_file():
        logger.error("Входной файл не найден: %s", input_path)
        return 1

    try:
        as_of = (
            args.as_of if isinstance(args.as_of, date)
            else iso_date(args.as_of) if args.as_of
            else date.today()
        )
        tracker = HabitTracker.from_json(input_path)
    except (OSError, json.JSONDecodeError, ValueError) as error:
        logger.error("Ошибка входных данных: %s", error)
        return 3

    habits = tracker.habits
    if args.mode == "process":
        filters = []
        if args.min_streak is not None:
            filters.append(create_streak_filter(args.min_streak, as_of))
        if args.min_per_week is not None:
            filters.append(create_frequency_filter(args.min_per_week, as_of))
        if args.category:
            filters.append(create_category_filter(args.category))
        selected = HabitPipeline(filters).process(habits)
        result: object = [
            {
                **habit,
                "current_streak": tracker.calculate_current_streak(
                    habit, as_of
                ),
                "longest_streak": tracker.longest_streak(habit),
                "completion_percentage": tracker.completion_percentage(
                    habit, as_of
                ),
            }
            for habit in selected
        ]
    elif args.mode == "analyze":
        result = {
            "habits": habits,
            "statistics": tracker.statistics(as_of),
        }
    else:
        result = tracker.statistics(as_of)

    try:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with output_path.open("w", encoding="utf-8") as file:
            json.dump(result, file, ensure_ascii=False, indent=2)
            file.write("\n")
    except OSError as error:
        logger.error("Не удалось записать результат: %s", error)
        return 2

    logger.info(
        "Режим %s завершён. Результат сохранён: %s",
        args.mode, output_path,
    )
    logger.info("Обработано привычек: %s", len(habits))
    logger.debug(
        "Результат:\n%s",
        json.dumps(result, ensure_ascii=False, indent=2),
    )
    return 0


def main(argv: list[str] | None = None) -> int:
    """Parse arguments, configure logging and run the application."""
    parser = build_parser()
    args = parser.parse_args(argv)
    logger = setup_logging(args.verbose, ROOT / "data" / "app.log")
    return run(args, logger)


if __name__ == "__main__":
    raise SystemExit(main())
