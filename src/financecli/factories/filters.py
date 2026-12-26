"""Closure-based filters used by the finance tracker."""

from __future__ import annotations

from datetime import date
import math
from typing import Callable, Iterable

Transaction = dict[str, object]
TransactionFilter = Callable[[Transaction], bool]


def create_category_filter(category: str) -> TransactionFilter:
    """Return a filter matching a category, ignoring letter case."""
    if not isinstance(category, str) or not category.strip():
        raise ValueError("Категория не должна быть пустой")
    expected = category.strip().casefold()

    def category_filter(transaction: Transaction) -> bool:
        value = transaction.get("category", "")
        return isinstance(value, str) and value.strip().casefold() == expected

    return category_filter


def create_amount_filter(min_amount: float) -> TransactionFilter:
    """Return a filter for transactions with amount >= min_amount."""
    if isinstance(min_amount, bool) or not isinstance(min_amount, (int, float)):
        raise ValueError("Минимальная сумма должна быть числом")
    if not math.isfinite(float(min_amount)) or min_amount < 0:
        raise ValueError("Минимальная сумма должна быть конечным числом не меньше нуля")

    def amount_filter(transaction: Transaction) -> bool:
        try:
            return float(transaction.get("amount", 0)) >= float(min_amount)
        except (TypeError, ValueError):
            return False

    return amount_filter


def create_date_range_filter(start: str, end: str) -> TransactionFilter:
    """Return a filter selecting transactions in an inclusive ISO date range."""
    try:
        start_date = date.fromisoformat(start)
        end_date = date.fromisoformat(end)
    except (TypeError, ValueError) as exc:
        raise ValueError("Даты должны иметь формат ГГГГ-ММ-ДД") from exc
    if start_date > end_date:
        raise ValueError("Начальная дата не может быть позже конечной")

    def date_range_filter(transaction: Transaction) -> bool:
        try:
            transaction_date = date.fromisoformat(str(transaction.get("date", "")))
        except ValueError:
            return False
        return start_date <= transaction_date <= end_date

    return date_range_filter


def create_type_filter(transaction_type: str) -> TransactionFilter:
    """Return a filter for income or expense transactions."""
    expected = str(transaction_type).strip().casefold()
    if expected not in {"income", "expense"}:
        raise ValueError("Тип операции должен быть income или expense")

    def type_filter(transaction: Transaction) -> bool:
        return str(transaction.get("type", "")).casefold() == expected

    return type_filter


def create_pipeline(
    filters: Iterable[TransactionFilter],
) -> Callable[[Iterable[Transaction]], list[Transaction]]:
    """Compose filters into a function that returns matching transactions."""
    filter_list = tuple(filters)
    if not all(callable(item) for item in filter_list):
        raise TypeError("Все элементы конвейера должны быть функциями")

    def apply_filters(transactions: Iterable[Transaction]) -> list[Transaction]:
        result = list(transactions)
        for transaction_filter in filter_list:
            result = [item for item in result if transaction_filter(item)]
        return result

    return apply_filters
