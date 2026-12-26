"""Decorators for logging, counting, and measuring function calls."""

from __future__ import annotations

import functools
import logging
from time import perf_counter
from typing import Any, Callable, TypeVar

F = TypeVar("F", bound=Callable[..., Any])


def log_calls(func: F) -> F:
    """Log each function call at DEBUG level."""
    logger = logging.getLogger(func.__module__)

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        logger.debug("Вызов %s", func.__qualname__)
        return func(*args, **kwargs)

    return wrapper  # type: ignore[return-value]


def count_calls(func: F) -> F:
    """Count how many times a function has been called."""
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        wrapper.calls += 1  # type: ignore[attr-defined]
        return func(*args, **kwargs)

    wrapper.calls = 0  # type: ignore[attr-defined]
    return wrapper  # type: ignore[return-value]


def measure_time(func: F) -> F:
    """Measure execution time and log it at DEBUG level."""
    logger = logging.getLogger(func.__module__)

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        started = perf_counter()
        try:
            return func(*args, **kwargs)
        finally:
            wrapper.last_elapsed = (
                perf_counter() - started
            )  # type: ignore[attr-defined]
            logger.debug(
                "%s выполнена за %.6f сек.",
                func.__qualname__,
                wrapper.last_elapsed,
            )  # type: ignore[attr-defined]

    wrapper.last_elapsed = 0.0  # type: ignore[attr-defined]
    return wrapper  # type: ignore[return-value]
