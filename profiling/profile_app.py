"""Profile the application logic (rather than the timeit measurement harness)."""

from __future__ import annotations

import cProfile
import pstats
import sys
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


def run_workload() -> None:
    """Repeat representative process, analyze, and stats operations."""
    tracker = FinanceTracker.from_json(ROOT / "data" / "transactions.json")
    for _ in range(500):
        process_pipeline = FinancePipeline(
            [create_type_filter("expense"), create_amount_filter(1000)]
        )
        process_pipeline.process(tracker)

        category_tracker = tracker.filter(create_category_filter("продукты"))
        category_tracker.stats()
        tracker.stats()


def main() -> None:
    """Profile the workload and print the five most expensive functions."""
    profiler = cProfile.Profile()
    profiler.runcall(run_workload)
    stats = pstats.Stats(profiler).strip_dirs().sort_stats("cumulative")
    stats.print_stats(5)


if __name__ == "__main__":
    main()
