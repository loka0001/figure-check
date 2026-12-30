import pytest

from examples.demo import REPORT, SOURCES
from figure_check import check, figures


def values(text, **kw):
    return [(f.value, f.percent) for f in figures(text, **kw)]


@pytest.mark.parametrize(("text", "expected"), [
    ("Revenue was SAR 48,260,000.", [(48_260_000, False)]),
    ("It grew 12.5% to 3.6 million", [(12.5, True), (3_600_000, False)]),
    ("بلغ ٣٬٤٥٠ عيادة و٢١٪ و١٫٨ مليار", [(3450, False), (21, True), (1_800_000_000, False)]),
    ("In 2026 we asked 412 people", [(412, False)]),
    ("Version 1.2.3, page 4/5, 2026-10-07 and SKU-300", []),
    ("5 km, 5 k and 7bn", [(5, False), (5000, False), (7e9, False)]),
])
def test_figures(text, expected):
    assert values(text) == expected


def test_year_with_a_separator_or_unit_is_a_figure():
    assert values("2,026 clinics and 2026%") == [(2026, False), (2026, True)]
    assert values("in 2026", years=True) == [(2026, False)]


def one(report, source):
    return check(report, {"s": source})[0]


def test_rounding_goes_one_way_only():
    assert one("about 57.9 million", "57,912,000").status == "found"
    assert one("exactly 57,912,000", "57.9 million").status == "not found"
    assert one("58 million", "57,912,000").status == "found" and one("57.8 million", "57,912,000").status == "not found"


def test_percent_is_not_confused_with_a_count():
    assert one("20% of clinics", "20 clinics").status == "not found"


def test_calculated_figures_say_how():
    up = one("a rise of 20%", "48,260,000 then 57,912,000")
    assert up.status == "calculated" and up.how == "change from 48,260,000 to 57,912,000"
    assert one("30 in total", "10 here and 20 there").how in ("10 plus 20", "20 plus 10")


def test_figures_from_two_sources_are_not_combined():
    assert check("30 in total", {"a": "10", "b": "20"})[0].status == "not found"


def test_demo_finds_the_three_planted_mistakes():
    findings = check(REPORT, SOURCES)
    assert len(findings) == 11
    assert [f.figure.text for f in findings if f.status == "not found"] == ["٤٣٪", "34.1 million", "87%"]
    assert sum(f.status == "calculated" for f in findings) == 3
