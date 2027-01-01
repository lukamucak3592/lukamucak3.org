"""GL-0001 CSV validator. No financial operations."""

import csv


def validate_csv(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.reader(f, strict=True)
        header = next(reader, None)

        if not header:
            raise ValueError("Missing CSV header")

        if any(not h.strip() for h in header):
            raise ValueError("Empty CSV header")

        normalized = [h.strip() for h in header]

        if len(set(normalized)) != len(normalized):
            raise ValueError("Duplicate CSV headers")

        count = 0

        for row in reader:
            count += 1

            if len(row) != len(header):
                raise ValueError(
                    f"Invalid column count at row {count + 1}"
                )

            if any(not cell.strip() for cell in row):
                raise ValueError(
                    f"Empty value at row {count + 1}"
                )

        if count == 0:
            raise ValueError("CSV contains no data rows")

    return {
        "valid": True,
        "rows": count,
        "columns": len(header),
    }
