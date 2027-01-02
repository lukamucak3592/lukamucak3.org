import pytest
from gl0001 import json_report, validate_csv

@pytest.mark.parametrize('content', ['a,b\n1,2\n\n3,4\n', 'a,b\n1,2\n  \n3,4\n', 'a,b\n1,2\n , \n3,4\n'])
def test_strict_blank_rejected(tmp_path, content):
    p=tmp_path/'a.csv'; p.write_text(content, encoding='utf-8')
    report=json_report(p)
    assert not report['valid'] and 'Blank CSV row at line 3' in report['errors'][0]

@pytest.mark.parametrize('content', ['a,b\n1,2\n\n3,4\n', 'a,b\n1,2\n  \n3,4\n'])
def test_lint_warns(tmp_path, content):
    p=tmp_path/'a.csv'; p.write_text(content, encoding='utf-8')
    report=json_report(p, lint=True)
    assert report['valid'] and report['rows']==2 and len(report['warnings'])==1

def test_final_newline_ok(tmp_path):
    p=tmp_path/'a.csv'; p.write_text('a,b\n1,2\n', encoding='utf-8')
    assert validate_csv(p)['valid']

def test_no_data_even_lint(tmp_path):
    p=tmp_path/'a.csv'; p.write_text('a,b\n\n', encoding='utf-8')
    assert not json_report(p, lint=True)['valid']

def test_missing(tmp_path):
    assert not json_report(tmp_path/'missing.csv')['valid']
