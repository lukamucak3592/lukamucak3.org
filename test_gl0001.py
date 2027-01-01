"""GL-0001 integration tests."""

import csv
import tempfile
from pathlib import Path

import pytest

from gl0001 import validate_csv
from qritiq import Qritiq


def make_csv(rows):
    temp = tempfile.TemporaryDirectory()
    path = Path(temp.name) / "sample.csv"

    with path.open("w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(rows)

    return temp, path


def test_valid_csv():
    temp, path = make_csv([
        ["id", "value"],
        ["1", "ok"],
        ["2", "ready"],
    ])

    try:
        result = validate_csv(path)

        assert result["valid"] is True
        assert result["rows"] == 2
        assert result["columns"] == 2

    finally:
        temp.cleanup()


def test_duplicate_headers():
    temp, path = make_csv([
        ["id", "id"],
        ["1", "2"],
    ])

    try:
        with pytest.raises(ValueError):
            validate_csv(path)

    finally:
        temp.cleanup()


def test_missing_values():
    temp, path = make_csv([
        ["id", "value"],
        ["1", ""],
    ])

    try:
        with pytest.raises(ValueError):
            validate_csv(path)

    finally:
        temp.cleanup()


def test_qritiq_integration():
    temp, path = make_csv([
        ["id", "value"],
        ["1", "verified"],
    ])

    try:
        csv_result = validate_csv(path)

        q = Qritiq()

        result = q.step(
            level=3,
            qe="101",
            financial_ok=False,
            security_ok=True,
            audit_ok=csv_result["valid"],
        )

        assert result["status"] == "HOLD_VERIFICATION"
        assert len(q.audit) == 1

    finally:
        temp.cleanup()
