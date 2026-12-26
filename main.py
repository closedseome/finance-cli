#!/usr/bin/env python3
"""Command-line entry point for finance-cli."""

from __future__ import annotations

import argparse
import csv
import json
import logging
import sys
from pathlib import Path
from typing import Sequence

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from financecli import FinanceTracker, __version__  # noqa: E402
from financecli.factories import (  # noqa: E402
    create_amount_filter,
    create_category_filter,
    create_date_range_filter,
    create_type_filter,
)
from financecli.logger import setup_logging  # noqa: E402
from financecli.pipeline import FinancePipeline  # noqa: E402


def build_parser() -> argparse.ArgumentParser:
    """Create and return the CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="finance-cli",
        description="Консольный трекер личных финансов: доходы, расходы и статистика.",
    )
    parser.add_argument(
        "-i", "--input", required=True, help="путь к входному JSON или CSV"
    )
    parser.add_argument(
        "-o", "--output", required=True, help="путь к выходному JSON-файлу"
    )
    parser.add_argument(
        "-m", "--mode", required=True, choices=("process", "analyze", "stats"),
        help="режим: process (фильтрация), analyze (анализ), stats (статистика)",
    )
    parser.add_argument("--category", help="оставить операции указанной категории")
    parser.add_argument("--min-amount", type=float, help="минимальная сумма операции")
    parser.add_argument("--start", help="начальная дата периода (ГГГГ-ММ-ДД)")
    parser.add_argument("--end", help="конечная дата периода (ГГГГ-ММ-ДД)")
    parser.add_argument("--type", choices=("income", "expense"), help="тип операции")
    parser.add_argument(
        "-v", "--verbose", action="store_true",
        help="включить подробный вывод DEBUG",
    )
    parser.add_argument(
        "--version", action="version", version=f"%(prog)s {__version__}"
    )
    return parser


def _build_filters(args: argparse.Namespace) -> list:
    """Build domain-specific filters from CLI arguments."""
    filters = []
    if args.category:
        filters.append(create_category_filter(args.category))
    if args.min_amount is not None:
        filters.append(create_amount_filter(args.min_amount))
    if bool(args.start) != bool(args.end):
        raise ValueError("Для фильтра по датам необходимо указать и --start, и --end")
    if args.start and args.end:
        filters.append(create_date_range_filter(args.start, args.end))
    if args.type:
        filters.append(create_type_filter(args.type))
    return filters


def _write_json(data: object, output_path: Path) -> None:
    """Write JSON output, creating parent directories when required."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def run(args: argparse.Namespace, logger: logging.Logger) -> int:
    """Execute the selected mode and return a process exit code."""
    input_path = Path(args.input)
    output_path = Path(args.output)
    if input_path.resolve() == output_path.resolve():
        raise ValueError("Входной и выходной файлы не должны совпадать")

    logger.info("Запуск finance-cli v%s", __version__)
    logger.debug("Аргументы: %s", vars(args))

    suffix = input_path.suffix.casefold()
    if suffix == ".json":
        tracker = FinanceTracker.from_json(input_path)
    elif suffix == ".csv":
        tracker = FinanceTracker.from_csv(input_path)
    else:
        raise ValueError("Поддерживаются только входные файлы .json и .csv")

    filters = _build_filters(args)
    pipeline = FinancePipeline(filters)
    filtered = FinanceTracker(pipeline.process(tracker))
    logger.info(
        "Загружено операций: %d; после фильтрации: %d",
        len(tracker), len(filtered),
    )

    if not filtered:
        logger.warning("После применения фильтров не осталось операций")

    if args.mode == "process":
        result: object = filtered.transactions
    elif args.mode == "analyze":
        result = {
            "summary": filtered.stats(),
            "transactions": filtered.transactions,
        }
    else:
        result = filtered.stats()

    _write_json(result, output_path)
    logger.info("Результат сохранён: %s", output_path)
    if args.mode in {"analyze", "stats"}:
        logger.info(
            "Доход: %.2f | Расход: %.2f | Баланс: %.2f",
            filtered.total_income(), filtered.total_expenses(), filtered.balance(),
        )
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    """Parse arguments, configure logging, and run the application."""
    parser = build_parser()
    args = parser.parse_args(argv)
    logger = setup_logging(ROOT / "data" / "app.log", args.verbose)
    try:
        return run(args, logger)
    except FileNotFoundError as exc:
        logger.error("Входной файл не найден: %s", exc)
        return 1
    except PermissionError as exc:
        logger.error("Недостаточно прав для доступа к файлу: %s", exc)
        return 2
    except OSError as exc:
        logger.error("Ошибка ввода-вывода: %s", exc)
        return 2
    except (ValueError, csv.Error) as exc:
        logger.error("Ошибка данных или параметров: %s", exc)
        return 3


if __name__ == "__main__":
    raise SystemExit(main())
