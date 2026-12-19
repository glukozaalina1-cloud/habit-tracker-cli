"""Configure console and append-only file logging."""

from __future__ import annotations

import logging
from pathlib import Path


def setup_logging(
    verbose: bool = False,
    log_path: str | Path = "data/app.log",
) -> logging.Logger:
    """Configure DEBUG/INFO console output and a persistent UTF-8 log file."""
    logger = logging.getLogger("habit_tracker")
    logger.setLevel(logging.DEBUG)
    logger.propagate = False
    for handler in list(logger.handlers):
        logger.removeHandler(handler)
        handler.close()

    destination = Path(log_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    formatter = logging.Formatter("[%(asctime)s] [%(levelname)s] %(message)s")

    console = logging.StreamHandler()
    console.setLevel(logging.DEBUG if verbose else logging.INFO)
    console.setFormatter(formatter)
    file_handler = logging.FileHandler(destination, mode="a", encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)

    logger.addHandler(console)
    logger.addHandler(file_handler)
    return logger
