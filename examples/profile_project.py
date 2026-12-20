"""Run repeatable timeit and cProfile measurements for the project."""

from __future__ import annotations

import cProfile
import os
import pstats
import shutil
import subprocess
import sys
import timeit
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from habit_tracker import (  # noqa: E402
    HabitTracker,
    create_category_filter,
    create_frequency_filter,
)


def _run_cli(command: list[str]) -> None:
    """Run the CLI, retrying via the Windows launcher after a Windows process failure."""
    try:
        subprocess.run(
            command, cwd=ROOT, capture_output=True, check=True
        )
        return
    except PermissionError:
        if os.name != "nt":
            raise
    except subprocess.CalledProcessError as error:
        # 0xC0000005 (access violation), as reported signed or unsigned.
        if os.name != "nt" or error.returncode not in (
            3221225477, -1073741819
        ):
            raise

    launcher = shutil.which("py")
    if launcher is None:
        raise RuntimeError(
            "Не удалось запустить Python напрямую, а команда py не найдена."
        )
    subprocess.run(
        [launcher, "-3.11", *command[1:]],
        cwd=ROOT,
        capture_output=True,
        check=True,
    )


def main() -> None:
    """Measure representative tracker operations and save the report."""
    tracker = HabitTracker.from_json(ROOT / "data" / "habits.json")
    habits = tracker.habits
    reference = date(2026, 12, 19)
    category = create_category_filter("здоровье")
    frequency = create_frequency_filter(2, reference)

    statements = {
        "category_filter": "[item for item in habits if category(item)]",
        "frequency_filter": "[item for item in habits if frequency(item)]",
        "statistics": "tracker.statistics(reference)",
        "longest_streak": "tracker.longest_streak(habits[0])",
    }
    lines = ["timeit results (1000 repetitions):"]
    namespace = {
        "habits": habits,
        "category": category,
        "frequency": frequency,
        "tracker": tracker,
        "reference": reference,
    }
    for name, statement in statements.items():
        elapsed = timeit.timeit(statement, number=1000, globals=namespace)
        lines.append(
            f"{name}: {elapsed:.6f} sec / 1000 calls "
            f"({elapsed / 1000:.9f} sec/call)"
        )

    profiler = cProfile.Profile()
    profiler.enable()
    for _ in range(1000):
        tracker.statistics(reference)
    profiler.disable()
    profile_path = ROOT / "profiling" / "cprofile.txt"
    profile_path.parent.mkdir(exist_ok=True)
    with profile_path.open("w", encoding="utf-8") as output:
        stats = pstats.Stats(profiler, stream=output).sort_stats("cumulative")
        stats.print_stats(5)

    lines.append("\\nCLI mode comparison (5 complete launches):")
    for mode in ("process", "analyze", "stats"):
        command = [
            sys.executable, "main.py", "-i", "data/habits.json", "-o",
            f"data/profile_{mode}.json", "--mode", mode,
            "--as-of", "2026-12-19",
        ]
        elapsed = timeit.timeit(
            lambda: _run_cli(command),
            number=5,
        )
        lines.append(
            f"{mode}: {elapsed:.6f} sec / 5 launches "
            f"({elapsed / 5:.6f} sec/launch)"
        )

    output_path = ROOT / "profiling" / "timeit.txt"
    output_path.write_text("\\n".join(lines) + "\\n", encoding="utf-8")
    print("\\n".join(lines))
    print(f"cProfile top-5 saved to: {profile_path}")
    print(f"timeit results saved to: {output_path}")


if __name__ == "__main__":
    main()
