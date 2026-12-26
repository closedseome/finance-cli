"""End-to-end tests for the command-line interface."""

import json

from main import main


def test_cli_process_mode_writes_filtered_transactions(tmp_path):
    source = tmp_path / "transactions.json"
    output = tmp_path / "result.json"
    source.write_text(
        json.dumps([
            {
                "amount": 100, "category": "продукты",
                "date": "2026-01-01", "type": "expense",
            },
            {
                "amount": 200, "category": "транспорт",
                "date": "2026-01-02", "type": "expense",
            },
        ]),
        encoding="utf-8",
    )

    code = main([
        "-i", str(source), "-o", str(output), "-m", "process",
        "--category", "продукты",
    ])

    assert code == 0
    saved = json.loads(output.read_text(encoding="utf-8"))
    assert len(saved) == 1
    assert saved[0]["category"] == "продукты"


def test_cli_analyze_mode_writes_summary(tmp_path):
    source = tmp_path / "transactions.json"
    output = tmp_path / "analysis.json"
    source.write_text(
        json.dumps([
            {
                "amount": 100, "category": "зарплата",
                "date": "2026-01-01", "type": "income",
            },
            {"amount": 25, "category": "еда", "date": "2026-01-02", "type": "expense"},
        ]),
        encoding="utf-8",
    )

    code = main([
        "-i", str(source), "-o", str(output), "-m", "analyze",
    ])

    data = json.loads(output.read_text(encoding="utf-8"))
    assert code == 0
    assert data["summary"]["balance"] == 75.0


def test_cli_returns_one_for_missing_input(tmp_path):
    output = tmp_path / "result.json"
    code = main([
        "-i", str(tmp_path / "missing.json"), "-o", str(output), "-m", "stats",
    ])
    assert code == 1
    assert not output.exists()


def test_cli_returns_three_for_broken_json(tmp_path):
    source = tmp_path / "broken.json"
    source.write_text("{broken", encoding="utf-8")
    code = main([
        "-i", str(source), "-o", str(tmp_path / "result.json"), "-m", "stats",
    ])
    assert code == 3


def test_cli_returns_three_when_only_one_date_bound_is_given(tmp_path):
    source = tmp_path / "transactions.json"
    source.write_text("[]", encoding="utf-8")
    code = main([
        "-i", str(source), "-o", str(tmp_path / "result.json"), "-m", "stats",
        "--start", "2026-01-01",
    ])
    assert code == 3


def test_cli_returns_two_for_output_io_error(tmp_path):
    source = tmp_path / "transactions.json"
    source.write_text("[]", encoding="utf-8")
    non_directory = tmp_path / "not-a-directory"
    non_directory.write_text("file", encoding="utf-8")
    output = non_directory / "result.json"

    code = main([
        "-i", str(source), "-o", str(output), "-m", "stats",
    ])
    assert code == 2
