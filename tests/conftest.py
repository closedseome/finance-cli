"""Shared fixtures for the finance-cli tests."""

import pytest

from financecli import FinanceTracker


@pytest.fixture

def sample_transactions():
    return [
        {
            "amount": 1000, "category": "продукты",
            "date": "2026-11-01", "type": "expense",
        },
        {
            "amount": 500, "category": "транспорт",
            "date": "2026-11-02", "type": "expense",
        },
        {
            "amount": 3000, "category": "зарплата",
            "date": "2026-11-03", "type": "income",
        },
        {
            "amount": 250, "category": "продукты",
            "date": "2026-12-01", "type": "expense",
        },
    ]


@pytest.fixture

def tracker(sample_transactions):
    return FinanceTracker(sample_transactions)
