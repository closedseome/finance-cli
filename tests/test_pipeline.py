"""Tests for the FinancePipeline class."""

import pytest

from financecli.factories import create_category_filter, create_type_filter
from financecli.pipeline import FinancePipeline


def test_pipeline_filters_tracker(tracker):
    pipeline = FinancePipeline(
        [create_type_filter("expense"), create_category_filter("продукты")]
    )
    result = pipeline.process(tracker)
    assert len(result) == 2
    assert all(item["category"] == "продукты" for item in result)


def test_pipeline_supports_call_len_and_iteration(sample_transactions):
    first = create_type_filter("income")
    second = create_category_filter("зарплата")
    pipeline = FinancePipeline([first, second])
    assert len(pipeline) == 2
    assert len(list(iter(pipeline))) == 2
    assert len(pipeline(sample_transactions)) == 1


def test_pipeline_rejects_invalid_filter():
    with pytest.raises(TypeError):
        FinancePipeline([123])


def test_pipeline_accepts_plain_list(sample_transactions):
    pipeline = FinancePipeline([create_type_filter("income")])
    assert len(pipeline.process(sample_transactions)) == 1
