"""FinanceTracker: validation, loading, saving, and financial statistics."""

from __future__ import annotations

import csv
import json
import math
from datetime import date
from collections import defaultdict
from pathlib import Path
from typing import Callable, Iterable, Iterator

from financecli.decorators import count_calls, log_calls, measure_time

_ALLOWED_TYPES = {"income", "expense"}
_REQUIRED_FIELDS = {"amount", "category", "date", "type"}


def _validate_transaction(raw: dict[str, object]) -> dict[str, object]:
    """Validate and normalize one transaction dictionary."""
    if not isinstance(raw, dict):
        raise ValueError("Каждая операция должна быть объектом JSON")
    missing = _REQUIRED_FIELDS.difference(raw)
    if missing:
        raise ValueError(f"В операции отсутствуют поля: {', '.join(sorted(missing))}")

    amount = raw["amount"]
    if isinstance(amount, bool):
        raise ValueError("Сумма должна быть положительным числом")
    try:
        normalized_amount = float(amount)  # type: ignore[arg-type]
    except (TypeError, ValueError) as exc:
        raise ValueError("Сумма должна быть числом") from exc
    if not math.isfinite(normalized_amount) or normalized_amount <= 0:
        raise ValueError("Сумма должна быть конечным положительным числом")

    category = raw["category"]
    if not isinstance(category, str) or not category.strip():
        raise ValueError("Категория не должна быть пустой")

    date_value = raw["date"]
    if not isinstance(date_value, str):
        raise ValueError("Дата должна быть строкой в формате ГГГГ-ММ-ДД")
    try:
        date.fromisoformat(date_value)
    except ValueError as exc:
        raise ValueError("Дата должна иметь формат ГГГГ-ММ-ДД") from exc

    transaction_type = raw["type"]
    if (
        not isinstance(transaction_type, str)
        or transaction_type.casefold() not in _ALLOWED_TYPES
    ):
        raise ValueError("Тип операции должен быть income или expense")

    result = dict(raw)
    result["amount"] = round(normalized_amount, 2)
    result["category"] = category.strip()
    result["type"] = transaction_type.casefold()
    result.setdefault("description", "")
    return result


class FinanceTracker:
    """Store and analyze a collection of income and expense transactions."""

    def __init__(self, transactions: Iterable[dict[str, object]] | None = None) -> None:
        self._transactions = [
            _validate_transaction(item)
            for item in (transactions if transactions is not None else [])
        ]

    @classmethod
    def from_json(cls, path: str | Path) -> "FinanceTracker":
        """Create a tracker from a JSON file containing a list of transactions."""
        source = Path(path)
        with source.open("r", encoding="utf-8") as file:
            data = json.load(file)
        if not isinstance(data, list):
            raise ValueError("Входной JSON должен содержать список операций")
        return cls(data)

    @classmethod
    def from_csv(cls, path: str | Path) -> "FinanceTracker":
        """Create a tracker from a CSV file with amount/category/date/type columns."""
        source = Path(path)
        with source.open("r", encoding="utf-8-sig", newline="") as file:
            reader = csv.DictReader(file)
            if (
                not reader.fieldnames
                or not _REQUIRED_FIELDS.issubset(reader.fieldnames)
            ):
                raise ValueError(
                    "CSV должен содержать столбцы amount, category, date, type"
                )
            return cls(list(reader))

    @property
    def transactions(self) -> list[dict[str, object]]:
        """Return a copy of the stored transactions."""
        return [dict(item) for item in self._transactions]

    def to_json(self, path: str | Path) -> Path:
        """Save all transactions as UTF-8 JSON and return the output path."""
        destination = Path(path)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(
            json.dumps(self._transactions, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        return destination

    def to_csv(self, path: str | Path) -> Path:
        """Save transactions as CSV."""
        destination = Path(path)
        destination.parent.mkdir(parents=True, exist_ok=True)
        fieldnames = ["amount", "category", "date", "type", "description"]
        with destination.open("w", encoding="utf-8", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(self._transactions)
        return destination

    @log_calls
    @count_calls
    @measure_time
    def total_income(self) -> float:
        """Return the sum of all income transactions."""
        total = sum(
            float(item["amount"])
            for item in self._transactions
            if item["type"] == "income"
        )
        return round(total, 2)

    @log_calls
    @count_calls
    @measure_time
    def total_expenses(self) -> float:
        """Return the sum of all expense transactions."""
        total = sum(
            float(item["amount"])
            for item in self._transactions
            if item["type"] == "expense"
        )
        return round(total, 2)

    def balance(self) -> float:
        """Return income minus expenses."""
        return round(self.total_income() - self.total_expenses(), 2)

    def expenses_by_category(self) -> dict[str, float]:
        """Return expense totals grouped by category."""
        totals: dict[str, float] = defaultdict(float)
        for item in self._transactions:
            if item["type"] == "expense":
                totals[str(item["category"])] += float(item["amount"])
        return {key: round(value, 2) for key, value in sorted(totals.items())}

    def average_expense(self) -> float:
        """Return the average expense, or zero when there are no expenses."""
        expenses = [
            float(item["amount"])
            for item in self._transactions
            if item["type"] == "expense"
        ]
        return round(sum(expenses) / len(expenses), 2) if expenses else 0.0

    def stats(self) -> dict[str, object]:
        """Build all financial indicators in a single pass."""
        total_income = 0.0
        total_expenses = 0.0
        expense_count = 0
        category_totals: dict[str, float] = defaultdict(float)

        for item in self._transactions:
            amount = float(item["amount"])

            if item["type"] == "income":
                total_income += amount
            else:
                total_expenses += amount
                expense_count += 1
                category_totals[str(item["category"])] += amount

        average_expense = (
            round(total_expenses / expense_count, 2)
            if expense_count else 0.0
        )
        total_income = round(total_income, 2)
        total_expenses = round(total_expenses, 2)

        return {
            "transaction_count": len(self._transactions),
            "total_income": total_income,
            "total_expenses": total_expenses,
            "balance": round(total_income - total_expenses, 2),
            "expenses_by_category": {
                key: round(value, 2)
                for key, value in sorted(category_totals.items())
            },
            "average_expense": average_expense,
        }

    def filter(
        self, predicate: Callable[[dict[str, object]], bool]
    ) -> "FinanceTracker":
        """Return a new tracker containing transactions matching predicate."""
        if not callable(predicate):
            raise TypeError("predicate должен быть вызываемым объектом")
        return type(self)(item for item in self._transactions if predicate(dict(item)))

    def __len__(self) -> int:
        """Return the number of stored transactions."""
        return len(self._transactions)

    def __str__(self) -> str:
        """Return a human-readable tracker summary."""
        return (
            f"FinanceTracker(операций: {len(self)}, доход: {self.total_income():.2f}, "
            f"расход: {self.total_expenses():.2f}, баланс: {self.balance():.2f})"
        )

    def __call__(
        self,
        predicate: Callable[[dict[str, object]], bool] | None = None,
    ) -> list[dict[str, object]]:
        """Return all transactions or only those matching a predicate."""
        if predicate is None:
            return self.transactions
        return [dict(item) for item in self._transactions if predicate(dict(item))]

    def __iter__(self) -> Iterator[dict[str, object]]:
        """Iterate over a safe copy of the stored transactions."""
        return iter(self.transactions)
