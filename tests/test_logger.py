"""Tests for console and file logging configuration."""

import logging

from financecli.logger import setup_logging


def test_setup_logging_writes_to_file_and_uses_debug_in_verbose(tmp_path):
    log_path = tmp_path / "logs" / "app.log"
    logger = setup_logging(log_path, verbose=True)
    logger.debug("debug message")
    logger.info("info message")
    for handler in logger.handlers:
        handler.flush()

    contents = log_path.read_text(encoding="utf-8")
    assert "debug message" in contents
    assert "info message" in contents
    assert logger.level == logging.DEBUG
    assert any(isinstance(handler, logging.FileHandler) for handler in logger.handlers)
    assert any(
        not isinstance(handler, logging.FileHandler)
        for handler in logger.handlers
    )


def test_setup_logging_appends_existing_log(tmp_path):
    log_path = tmp_path / "app.log"
    log_path.write_text("previous line\n", encoding="utf-8")
    logger = setup_logging(log_path)
    logger.info("new line")
    for handler in logger.handlers:
        handler.flush()
    assert "previous line" in log_path.read_text(encoding="utf-8")
