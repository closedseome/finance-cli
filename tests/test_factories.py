"""Tests for closure-based transaction filters."""

import pytest

from financecli.factories import (
    create_amount_filter,
    create_category_filter,
    create_date_range_filter,
    create_pipeline,
    create_type_filter,
)


def test_category_filter_matches_case_insensitively(sample_transactions):
    predicate = create_category_filter("ПРОДУКТЫ")
    amounts = [item["amount"] for item in sample_transactions if predicate(item)]
    assert amounts == [1000, 250]


def test_category_filter_rejects_other_category(sample_transactions):
    predicate = create_category_filter("аренда")
    assert not any(predicate(item) for item in sample_transactions)


def test_category_filter_rejects_empty_category():
    with pytest.raises(ValueError):
        create_category_filter("  ")


def test_amount_filter_keeps_amounts_from_threshold(sample_transactions):
    predicate = create_amount_filter(500)
    amounts = [item["amount"] for item in sample_transactions if predicate(item)]
    assert amounts == [1000, 500, 3000]


def test_amount_filter_rejects_negative_threshold():
    with pytest.raises(ValueError):
        create_amount_filter(-1)


def test_amount_filter_rejects_infinite_threshold():
    with pytest.raises(ValueError):
        create_amount_filter(float("inf"))


def test_date_range_filter_is_inclusive(sample_transactions):
    predicate = create_date_range_filter("2026-11-01", "2026-11-02")
    assert len([item for item in sample_transactions if predicate(item)]) == 2


def test_date_range_filter_rejects_reversed_dates():
    with pytest.raises(ValueError):
        create_date_range_filter("2026-12-01", "2026-11-01")


def test_type_filter_selects_income(sample_transactions):
    predicate = create_type_filter("income")
    categories = [
        item["category"] for item in sample_transactions if predicate(item)
    ]
    assert categories == ["зарплата"]


def test_type_filter_rejects_unknown_value():
    with pytest.raises(ValueError):
        create_type_filter("transfer")


def test_pipeline_composes_filters(sample_transactions):
    pipeline = create_pipeline(
        [create_type_filter("expense"), create_amount_filter(500)]
    )
    result = pipeline(sample_transactions)
    assert [item["amount"] for item in result] == [1000, 500]


def test_pipeline_rejects_non_callable_filter():
    with pytest.raises(TypeError):
        create_pipeline(["not a filter"])
