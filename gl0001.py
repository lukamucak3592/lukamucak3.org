"""GL-0001 CSV validation: strict (default) and lint (warnings) modes."""
import argparse
import csv
import json
from pathlib import Path


def validate_csv(path, lint=False):
    """Validate CSV; lint mode tolerates blank rows and reports warnings."""
    warnings = []
    with open(path, newline='', encoding='utf-8-sig') as stream:
        reader = csv.reader(stream, strict=True)
        try:
            header = next(reader, None)
            if not header:
                raise ValueError('Missing CSV header')
            if any(not name.strip() for name in header):
                raise ValueError('Empty CSV header')
            normalized = [name.strip() for name in header]
            if len(set(normalized)) != len(normalized):
                raise ValueError('Duplicate CSV headers')
            count = 0
            for row in reader:
                line = reader.line_num
                # csv.reader returns [] for a physically blank line.
                # A whitespace-only row also counts as blank.
                if not row or all(not cell.strip() for cell in row):
                    message = f'Blank CSV row at line {line}'
                    if lint:
                        warnings.append(message)
                        continue
                    raise ValueError(message)
                if len(row) != len(header):
                    raise ValueError(f'Invalid column count at line {line}')
                if any(not cell.strip() for cell in row):
                    raise ValueError(f'Empty value at line {line}')
                count += 1
            if count == 0:
                raise ValueError('CSV contains no data rows')
        except csv.Error as exc:
            raise ValueError(f'Malformed CSV: {exc}') from exc
    return {'valid': True, 'rows': count, 'columns': len(header), 'warnings': warnings}


def json_report(path, lint=False):
    try:
        result = validate_csv(path, lint=lint)
        return {**result, 'errors': []}
    except (ValueError, OSError, UnicodeError) as exc:
        return {'valid': False, 'rows': 0, 'columns': 0,
                'warnings': [], 'errors': [str(exc)]}


def main():
    parser = argparse.ArgumentParser(description='GL-0001 CSV Validator')
    parser.add_argument('csv_file', help='CSV file to validate')
    parser.add_argument('--output', help='Optional JSON report file')
    parser.add_argument('--lint', action='store_true',
                        help='Report blank rows as warnings instead of errors')
    args = parser.parse_args()
    report = json_report(args.csv_file, lint=args.lint)
    text = json.dumps(report, ensure_ascii=False, indent=2)
    if args.output:
        try:
            Path(args.output).write_text(text + '\n', encoding='utf-8')
        except OSError as exc:
            parser.exit(2, f'Cannot write JSON report: {exc}\n')
    else:
        print(text)
    return 0 if report['valid'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
