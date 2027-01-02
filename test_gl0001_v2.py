import pytest

from gl0001 import validate_csv, json_report


@pytest.mark.parametrize(
    "content, expected_error",
    [
        ("", "Missing CSV header"),
        ("a,,c\n1,2,3\n", "Empty CSV header"),
        ("a,a\n1,2\n", "Duplicate CSV headers"),
        ("a,b\n1\n", "Invalid column count"),
        ("a,b\n1,2,3\n", "Invalid column count"),
        ("a,b\n1,\n", "Empty value"),
        ("a,b\n1,   \n", "Empty value"),
        ("a,b\n", "CSV contains no data rows"),
        ('a,b\n"unclosed,2\n', "Malformed CSV"),
    ],
)
def test_invalid_csv(tmp_path, content, expected_error):

    file = tmp_path / "input.csv"
    file.write_text(content, encoding="utf-8")

    with pytest.raises(
        ValueError,
        match=expected_error
    ):
        validate_csv(file)


def test_valid_csv(tmp_path):

    file = tmp_path / "valid.csv"

    file.write_text(
        "name,age\nAna,25\nLuka,30\n",
        encoding="utf-8"
    )

    report = json_report(file)

    assert report == {
        "valid": True,
        "rows": 2,
        "columns": 2,
"warnings": [],
"errors": []

    }


def test_missing_file(tmp_path):

    file = tmp_path / "missing.csv"

    report = json_report(file)

    assert report["valid"] is False
    assert report["errors"]


def test_invalid_encoding(tmp_path):

    file = tmp_path / "invalid.csv"

    file.write_bytes(b"\xff\xfe\xff")

    report = json_report(file)

    assert report["valid"] is False
    assert report["errors"]


def test_utf8_bom(tmp_path):

    file = tmp_path / "bom.csv"

    file.write_text(
        "name,age\nAna,25\n",
        encoding="utf-8-sig"
    )

    report = json_report(file)

    assert report["valid"] is True
    assert report["rows"] == 1


def test_whitespace_duplicate_headers(tmp_path):

    file = tmp_path / "duplicate.csv"

    file.write_text(
        "name, name\nAna,Luka\n",
        encoding="utf-8"
    )

    report = json_report(file)

    assert report["valid"] is False
    assert "Duplicate CSV headers" in report["errors"][0]
