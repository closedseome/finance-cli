"""Tests for FinanceTracker and financial statistics."""

import csv
import json

import pytest

from financecli import FinanceTracker


def test_tracker_loads_json(tmp_path, sample_transactions):
    path = tmp_path / "transactions.json"
    path.write_text(json.dumps(sample_transactions), encoding="utf-8")
    tracker = FinanceTracker.from_json(path)
    assert len(tracker) == 4


def test_tracker_loads_csv(tmp_path):
    path = tmp_path / "transactions.csv"
    path.write_text(
        "amount,category,date,type\n100,продукты,2026-11-01,expense\n",
        encoding="utf-8",
    )
    tracker = FinanceTracker.from_csv(path)
    assert tracker.transactions[0]["amount"] == 100.0


def test_tracker_calculates_statistics(tracker):
    result = tracker.stats()
    assert result["transaction_count"] == 4
    assert result["total_income"] == 3000.0
    assert result["total_expenses"] == 1750.0
    assert result["balance"] == 1250.0
    assert result["expenses_by_category"] == {"продукты": 1250.0, "транспорт": 500.0}
    assert result["average_expense"] == pytest.approx(583.33, abs=0.01)


def test_empty_tracker_returns_zero_statistics():
    tracker = FinanceTracker()
    assert tracker.total_income() == 0
    assert tracker.total_expenses() == 0
    assert tracker.balance() == 0
    assert tracker.average_expense() == 0
    assert tracker.expenses_by_category() == {}


def test_magic_methods_work(tracker):
    assert len(tracker) == 4
    assert "FinanceTracker" in str(tracker)
    assert len(list(iter(tracker))) == 4
    assert len(tracker()) == 4


def test_tracker_call_can_filter(tracker):
    result = tracker(lambda item: item["type"] == "income")
    assert len(result) == 1
    assert result[0]["category"] == "зарплата"


def test_filter_returns_new_tracker(tracker):
    filtered = tracker.filter(lambda item: item["category"] == "продукты")
    assert len(filtered) == 2
    assert len(tracker) == 4


def test_tracker_rejects_non_callable_predicate(tracker):
    with pytest.raises(TypeError):
        tracker.filter(None)


def test_tracker_rejects_negative_amount():
    with pytest.raises(ValueError, match="положительным"):
        FinanceTracker([
            {"amount": -5, "category": "x", "date": "2026-01-01", "type": "expense"}
        ])


def test_tracker_rejects_missing_fields():
    with pytest.raises(ValueError, match="отсутствуют поля"):
        FinanceTracker([{"amount": 10}])


def test_tracker_rejects_invalid_date_and_type():
    base = {"amount": 10, "category": "x", "date": "not-a-date", "type": "expense"}
    with pytest.raises(ValueError, match="Дата"):
        FinanceTracker([base])
    base["date"] = "2026-01-01"
    base["type"] = "transfer"
    with pytest.raises(ValueError, match="Тип операции"):
        FinanceTracker([base])


def test_tracker_rejects_nan_amount():
    with pytest.raises(ValueError):
        FinanceTracker([
            {
                "amount": float("nan"), "category": "x",
                "date": "2026-01-01", "type": "expense",
            }
        ])


def test_tracker_saves_json_and_csv(tmp_path, tracker):
    json_path = tracker.to_json(tmp_path / "nested" / "out.json")
    csv_path = tracker.to_csv(tmp_path / "out.csv")
    assert len(json.loads(json_path.read_text(encoding="utf-8"))) == 4
    with csv_path.open(encoding="utf-8", newline="") as file:
        assert len(list(csv.DictReader(file))) == 4


def test_tracker_rejects_json_object_instead_of_list(tmp_path):
    path = tmp_path / "bad.json"
    path.write_text('{"amount": 5}', encoding="utf-8")
    with pytest.raises(ValueError, match="список"):
        FinanceTracker.from_json(path)


def test_csv_requires_expected_columns(tmp_path):
    path = tmp_path / "bad.csv"
    path.write_text("amount,category\n10,x\n", encoding="utf-8")
    with pytest.raises(ValueError, match="столбцы"):
        FinanceTracker.from_csv(path)
