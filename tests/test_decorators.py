"""Tests for project decorators."""

import logging

from financecli.decorators import count_calls, log_calls, measure_time


def test_count_calls_tracks_invocations():
    @count_calls
    def add(left, right):
        return left + right

    assert add(2, 3) == 5
    assert add(1, 1) == 2
    assert add.calls == 2


def test_log_calls_preserves_metadata_and_logs(caplog):
    @log_calls
    def sample_function():
        """A test function."""
        return "ok"

    with caplog.at_level(logging.DEBUG):
        assert sample_function() == "ok"
    assert sample_function.__name__ == "sample_function"
    assert "sample_function" in caplog.text


def test_measure_time_records_non_negative_duration():
    @measure_time
    def sample_function():
        return 42

    assert sample_function() == 42
    assert sample_function.last_elapsed >= 0
