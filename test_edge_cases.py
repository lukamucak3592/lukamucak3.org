"""Regression tests for GL-0001 strict and lint CSV validation."""
import json
import subprocess
import sys
from pathlib import Path

import pytest
from gl0001 import json_report, validate_csv


def csv_file(tmp_path, content, encoding='utf-8'):
    path = tmp_path / 'input.csv'
    path.write_text(content, encoding=encoding)
    return path


@pytest.mark.parametrize('content,line', [
    ('a,b\n\n1,2\n', 2),
    ('a,b\n1,2\n\n', 3),
    ('a,b\n1,2\n  \n3,4\n', 3),
    ('a,b\n1,2\n , \n3,4\n', 3),
    ('a,b\n1,2\n\n\n3,4\n', 3),
])
def test_strict_rejects_blank_rows(tmp_path, content, line):
    report = json_report(csv_file(tmp_path, content))
    assert report['valid'] is False
    assert f'Blank CSV row at line {line}' in report['errors'][0]


def test_lint_collects_multiple_warnings(tmp_path):
    report = json_report(csv_file(tmp_path, 'a,b\n1,2\n\n  \n3,4\n'), lint=True)
    assert report == {'valid': True, 'rows': 2, 'columns': 2,
                      'warnings': ['Blank CSV row at line 3', 'Blank CSV row at line 4'], 'errors': []}


@pytest.mark.parametrize('content,error', [
    ('', 'Missing CSV header'),
    ('a,,c\n1,2,3\n', 'Empty CSV header'),
    ('a, a\n1,2\n', 'Duplicate CSV headers'),
    ('a,b\n', 'CSV contains no data rows'),
    ('a,b\n1\n', 'Invalid column count'),
    ('a,b\n1,2,3\n', 'Invalid column count'),
    ('a,b\n1,\n', 'Empty value'),
    ('a,b\n"unterminated,2\n', 'Malformed CSV'),
])
@pytest.mark.parametrize('lint', [False, True])
def test_other_invalid_input_in_both_modes(tmp_path, content, error, lint):
    report = json_report(csv_file(tmp_path, content), lint=lint)
    assert not report['valid']
    assert error in report['errors'][0]


@pytest.mark.parametrize('content', [
    'a,b\n1,2\n',
    'a,b\r\n1,2\r\n',
    'a,b\n"hello, world",2\n',
    'a,b\n"hello\nworld",2\n',
])
def test_valid_csv_variations(tmp_path, content):
    assert validate_csv(csv_file(tmp_path, content))['valid']


def test_utf8_bom(tmp_path):
    assert json_report(csv_file(tmp_path, 'a,b\n1,2\n', 'utf-8-sig'))['valid']


def test_invalid_utf8(tmp_path):
    path = tmp_path / 'bad.csv'
    path.write_bytes(b'\xff\xfe\xff')
    assert not json_report(path)['valid']


def test_missing_file(tmp_path):
    assert not json_report(tmp_path / 'missing.csv')['valid']


def test_cli_lint_json_output(tmp_path):
    path = csv_file(tmp_path, 'a,b\n1,2\n\n3,4\n')
    output = tmp_path / 'report.json'
    script = Path(__file__).with_name('gl0001.py')
    result = subprocess.run([sys.executable, str(script), str(path), '--lint', '--output', str(output)], capture_output=True, text=True)
    assert result.returncode == 0
    assert json.loads(output.read_text(encoding='utf-8'))['warnings'] == ['Blank CSV row at line 3']


def test_cli_strict_exit_code(tmp_path):
    path = csv_file(tmp_path, 'a,b\n1,2\n\n')
    script = Path(__file__).with_name('gl0001.py')
    result = subprocess.run([sys.executable, str(script), str(path)], capture_output=True, text=True)
    assert result.returncode == 1
    assert json.loads(result.stdout)['valid'] is False


def test_cli_unwritable_report(tmp_path):
    path = csv_file(tmp_path, 'a,b\n1,2\n')
    script = Path(__file__).with_name('gl0001.py')
    result = subprocess.run([sys.executable, str(script), str(path), '--output', str(tmp_path)], capture_output=True, text=True)
    assert result.returncode == 2
    assert 'Cannot write JSON report' in result.stderr


def test_only_blank_data_row(tmp_path):
    path = csv_file(tmp_path, 'a,b\n\n')
    assert 'Blank CSV row' in json_report(path)['errors'][0]
    assert 'CSV contains no data rows' in json_report(path, lint=True)['errors'][0]
