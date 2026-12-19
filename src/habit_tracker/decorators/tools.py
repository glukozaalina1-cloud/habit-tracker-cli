"""Reusable decorators used by the habit tracker."""

from __future__ import annotations

import functools
import logging
import time
from collections.abc import Callable
from typing import Any, TypeVar

F = TypeVar("F", bound=Callable[..., Any])
LOGGER = logging.getLogger("habit_tracker")


def log_calls(func: F) -> F:
    """Log each call and its completion."""
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        LOGGER.debug("Calling %s", func.__qualname__)
        result = func(*args, **kwargs)
        LOGGER.debug("Finished %s", func.__qualname__)
        return result
    return wrapper  # type: ignore[return-value]


def count_calls(func: F) -> F:
    """Count how many times a decorated function is called."""
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        wrapper.call_count += 1  # type: ignore[attr-defined]
        return func(*args, **kwargs)
    wrapper.call_count = 0  # type: ignore[attr-defined]
    return wrapper  # type: ignore[return-value]


def retry(
    max_attempts: int = 3,
    exceptions: tuple[type[Exception], ...] = (Exception,),
) -> Callable[[F], F]:
    """Retry a function after selected exceptions."""
    if max_attempts < 1:
        raise ValueError("max_attempts must be at least 1")

    def decorate(func: F) -> F:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            for attempt in range(max_attempts):
                try:
                    return func(*args, **kwargs)
                except exceptions:
                    if attempt == max_attempts - 1:
                        raise
                    LOGGER.warning(
                        "Retrying %s (%s/%s)",
                        func.__qualname__, attempt + 2, max_attempts,
                    )
            raise RuntimeError("unreachable retry state")
        return wrapper  # type: ignore[return-value]
    return decorate


def measure_time(func: F) -> F:
    """Log execution time; this is the project's additional decorator."""
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        started = time.perf_counter()
        try:
            return func(*args, **kwargs)
        finally:
            elapsed = time.perf_counter() - started
            LOGGER.debug("%s took %.6f sec", func.__qualname__, elapsed)
    return wrapper  # type: ignore[return-value]
