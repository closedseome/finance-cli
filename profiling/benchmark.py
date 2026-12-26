"""Run small timeit comparisons for the three application modes."""

from __future__ import annotations

import sys
import timeit
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from financecli import FinanceTracker  # noqa: E402
from financecli.factories import (
    create_amount_filter,
    create_category_filter,
    create_type_filter,
)  # noqa: E402
from financecli.pipeline import FinancePipeline  # noqa: E402

DATA = ROOT / "data" / "transactions.json"
TRACKER = FinanceTracker.from_json(DATA)


def category_filter_mode() -> int:
    """Apply the category predicate to the complete transaction collection."""
    predicate = create_category_filter("продукты")
    return len([item for item in TRACKER if predicate(item)])


def process_mode() -> int:
    """Simulate process: filter transactions and count the output."""
    pipeline = FinancePipeline(
        [create_type_filter("expense"), create_amount_filter(1000)]
    )
    return len(pipeline.process(TRACKER))


def analyze_mode() -> float:
    """Simulate analyze: build a report for one category."""
    filtered = TRACKER.filter(create_category_filter("продукты"))
    return float(filtered.stats()["total_expenses"])


def stats_mode() -> float:
    """Simulate stats: calculate totals and category distribution."""
    summary = TRACKER.stats()
    return float(summary["balance"])


def stats_before_optimization() -> dict[str, object]:
    """Reproduce the original multi-pass statistics implementation."""
    return {
        "transaction_count": len(TRACKER),
        "total_income": TRACKER.total_income(),
        "total_expenses": TRACKER.total_expenses(),
        "balance": TRACKER.balance(),
        "expenses_by_category": TRACKER.expenses_by_category(),
        "average_expense": TRACKER.average_expense(),
    }


def compare_stats_implementations() -> None:
    """Compare the original and optimized statistics implementations."""
    number = 1000
    repeat = 7

    old_time = min(timeit.repeat(
        stats_before_optimization,
        number=number,
        repeat=repeat,
    ))
    new_time = min(timeit.repeat(
        TRACKER.stats,
        number=number,
        repeat=repeat,
    ))

    old_result = stats_before_optimization()
    new_result = TRACKER.stats()

    print("СРАВНЕНИЕ ОПТИМИЗАЦИИ stats()")
    print(f"Старый алгоритм: {old_time:.6f} сек. / {number} вызовов")
    print(f"Новый алгоритм:  {new_time:.6f} сек. / {number} вызовов")
    print(f"Ускорение:       {old_time / new_time:.2f}x")
    print(f"Результаты совпадают: {old_result == new_result}")


def main() -> None:
    """Measure functions, compare implementations, and compare modes."""
    compare_stats_implementations()

    operations = [
        ("category_filter", "category_filter_mode()"),
        ("stats", "TRACKER.stats()"),
    ]
    print("TIMEIT — 1000 выполнений (лучшее время из 5 повторов)")
    for label, statement in operations:
        elapsed = min(
            timeit.repeat(statement, globals=globals(), number=1000, repeat=5)
        )
        print(f"{label:24} {elapsed:.6f} сек. | {elapsed / 1000 * 1000:.6f} мс/вызов")

    modes = [
        ("process", process_mode),
        ("analyze", analyze_mode),
        ("stats", stats_mode),
    ]
    print("\nСРАВНЕНИЕ РЕЖИМОВ — 1000 выполнений")
    for label, function in modes:
        elapsed = min(timeit.repeat(function, number=1000, repeat=5))
        print(f"{label:24} {elapsed:.6f} сек.")


if __name__ == "__main__":
    main()
