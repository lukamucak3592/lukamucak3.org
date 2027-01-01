"""
GOODLUX ROSETTA SQL77
GL-0001 V2 CSV VALIDATOR

Simple CSV validation with JSON reporting.
No financial operations.
"""

import argparse
import csv
import json
from pathlib import Path


def validate_csv(path):
    """
    Validate a CSV file.

    Returns:
        dict: valid, rows, columns

    Raises:
        ValueError: Invalid CSV content.
    """

    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.reader(f, strict=True)

        try:
            header = next(reader, None)

            # Edge case 1: Missing header
            if not header:
                raise ValueError("Missing CSV header")

            # Edge case 2: Empty header names
            if any(not h.strip() for h in header):
                raise ValueError("Empty CSV header")

            normalized = [h.strip() for h in header]

            # Edge case 3: Duplicate headers
            if len(set(normalized)) != len(normalized):
                raise ValueError("Duplicate CSV headers")

            count = 0

            for row in reader:
                count += 1

                # Edge case 4: Wrong column count
                if len(row) != len(header):
                    raise ValueError(
                        f"Invalid column count at row {count + 1}"
                    )

                # Edge case 5: Empty cell
                if any(not cell.strip() for cell in row):
                    raise ValueError(
                        f"Empty value at row {count + 1}"
                    )

            # Edge case 6: Header without data
            if count == 0:
                raise ValueError(
                    "CSV contains no data rows"
                )

        # Edge case 7: Malformed CSV
        except csv.Error as exc:
            raise ValueError(
                f"Malformed CSV: {exc}"
            ) from exc

    return {
        "valid": True,
        "rows": count,
        "columns": len(header),
    }


def json_report(path):
    """
    Return a JSON-compatible validation report.
    """

    try:
        result = validate_csv(path)

        return {
            **result,
            "errors": []
        }

    # Edge cases 8-10:
    # Invalid CSV, missing file, encoding errors
    except (ValueError, OSError, UnicodeError) as exc:

        return {
            "valid": False,
            "rows": 0,
            "columns": 0,
            "errors": [str(exc)]
        }


def main():

    parser = argparse.ArgumentParser(
        description="GL-0001 CSV Validator"
    )

    parser.add_argument(
        "csv_file",
        help="CSV file to validate"
    )

    parser.add_argument(
        "--output",
        help="Optional JSON report file"
    )

    args = parser.parse_args()

    report = json_report(args.csv_file)

    text = json.dumps(
        report,
        ensure_ascii=False,
        indent=2
    )

    if args.output:
        Path(args.output).write_text(
            text + "\n",
            encoding="utf-8"
        )
    else:
        print(text)

    return 0 if report["valid"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
