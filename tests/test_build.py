import csv
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))
from build import load, questions, report  # noqa: E402
from skills import find_skills, minimum_years  # noqa: E402


@pytest.mark.parametrize("notes, expected", [
    ("JavaScript", ["JavaScript or TypeScript"]),             # not Java
    ("Python or Java", ["Python", "Java"]),
    ("PostgreSQL; SQL", ["SQL"]),                             # counted once
    ("Excel pivots and lookups; Power Query", ["Excel"]),
    ("Monitoring dashboards", []),                            # IT monitoring, not reporting
    ("Google", []),                                           # not Go
    ("Hotel IT support", []),
])
def test_find_skills(notes, expected):
    assert find_skills(notes) == expected


@pytest.mark.parametrize("text, expected", [
    ("0 to 2 years", 0), ("2 to 4 years", 2), ("1 year", 1), ("Entry level", 0),
    ("Student or recent graduate", 0), ("Not stated, entry level", 0),
    ("Not stated", None), ("Relevant experience", None), ("Internships not counted", None),
])
def test_minimum_years(text, expected):
    assert minimum_years(text) == expected


def test_every_ad_is_loaded():
    with open(ROOT / "data" / "ads.csv", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    assert load().execute("SELECT COUNT(*) FROM ads").fetchone()[0] == len(rows)


def test_skill_counts_on_a_small_file(tmp_path):
    small = tmp_path / "ads.csv"
    head = "ad_id,title,category,emirate,posted_date,experience_asked,skills_noted,work_type,pay_stated,degree\n"
    small.write_text(head + "".join(
        f"{n},Job,Data,Dubai,2026-12-0{n},{years},{notes},Full time,Not stated,Not recorded\n"
        for n, years, notes in [(1, "2 years", "SQL; Excel"), (2, "Entry level", "SQL; PostgreSQL"),
                                (3, "Not stated", "Desktop support")]), encoding="utf-8")
    db = load(small)
    assert db.execute("SELECT skill, COUNT(*) FROM ad_skills GROUP BY 1 ORDER BY 1").fetchall() == [
        ("Excel", 1), ("SQL", 2)]
    years = db.execute(dict(questions())["Fewest years of experience accepted"]).fetchall()
    assert years == [("None", 1), ("2 or more", 1), ("Not clear from the ad", 1)]


def test_no_contact_details_or_links_in_the_data():
    text = (ROOT / "data" / "ads.csv").read_text(encoding="utf-8").lower()
    assert "@" not in text and "http" not in text


def test_findings_file_is_up_to_date():
    saved = (ROOT / "docs" / "findings.md").read_text(encoding="utf-8")
    assert saved == report(load()), "Run python build.py and commit docs/findings.md"
