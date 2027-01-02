import csv
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))
from build import dashboard_data, load, questions, report  # noqa: E402
from charts import bar_chart, draw_all  # noqa: E402
from skills import find_skills, minimum_years  # noqa: E402


@pytest.mark.parametrize("notes, expected", [
    ("JavaScript", ["JavaScript or TypeScript"]),             # not Java
    ("Python or Java", ["Python", "Java"]),
    ("PostgreSQL; SQL", ["SQL"]),                             # counted once
    ("Excel pivots and lookups; Power Query", ["Excel"]),
    ("Monitoring dashboards", []),                            # IT monitoring, not reporting
    ("Google", []),                                           # not Go
    ("LLM APIs", ["APIs", "AI agents and LLMs"]),
    ("NestJS", ["Node.js"]),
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
    head = "ad_id,title,category,emirate,posted_date,experience_asked,skills_noted,work_type,pay_stated,degree,added_on\n"
    small.write_text(head + "".join(
        f"{n},Job,Data,Dubai,2026-12-0{n},{years},{notes},Full time,Not stated,Not recorded,2026-12-31\n"
        for n, years, notes in [(1, "2 years", "SQL; Excel"), (2, "Entry level", "SQL; PostgreSQL"),
                                (3, "Not stated", "Desktop support")]), encoding="utf-8")
    db = load(small)
    assert db.execute("SELECT skill, COUNT(*) FROM ad_skills GROUP BY 1 ORDER BY 1").fetchall() == [
        ("Excel", 1), ("SQL", 2)]
    years = db.execute(dict(questions())["Fewest years of experience accepted"]).fetchall()
    assert years == [("None", 1), ("2 or more", 1), ("Not clear from the ad", 1)]


def test_degree_question_ignores_the_older_ads():
    # The first 62 ads include some marked "Asked for". They must not be counted.
    db = load()
    query = dict(questions())["Do they ask for a bachelor's degree?"]
    counted = sum(ads for _, ads in db.execute(query))
    recorded = db.execute("""SELECT COUNT(*) FROM ads
                             WHERE ad_id > 62 AND degree <> 'Not recorded'""").fetchone()[0]
    assert counted == recorded > 0


def test_values_in_the_data_are_spelled_the_same_way():
    db = load()
    degrees = {row[0] for row in db.execute("SELECT DISTINCT degree FROM ads")}
    assert degrees <= {"Asked for", "Asked for, or equivalent", "Preferred", "Diploma accepted",
                       "Not mentioned", "Not recorded"}
    categories = {row[0] for row in db.execute("SELECT DISTINCT category FROM ads")}
    assert categories == {"AI", "Data", "Software", "IT support", "Teaching"}


def test_no_contact_details_or_links_in_the_data():
    text = (ROOT / "data" / "ads.csv").read_text(encoding="utf-8").lower()
    assert "@" not in text and "http" not in text


def test_findings_file_is_up_to_date():
    saved = (ROOT / "docs" / "findings.md").read_text(encoding="utf-8")
    assert saved == report(load()), "Run python build.py and commit docs/findings.md"


def test_bar_lengths_match_the_numbers():
    svg = bar_chart("Title", "Subtitle", [("A & B", 10), ("C", 5)], "light")
    ends = [float(end) + 4 for end in re.findall(r"M220 \d+H([\d.]+)", svg)]
    assert (ends[0] - 220) == 2 * (ends[1] - 220)
    assert "A &amp; B" in svg


def test_charts_are_up_to_date():
    for name, svg in draw_all(load(), dict(questions())).items():
        saved = (ROOT / "docs" / "charts" / name).read_text(encoding="utf-8")
        assert saved == svg, f"{name} is old. Run python build.py and commit docs/charts"


def test_dashboard_data_matches_the_database():
    db = load()
    saved = (ROOT / "docs" / "data.js").read_text(encoding="utf-8")
    assert saved == dashboard_data(db), "Run python build.py and commit docs/data.js"
    ads = json.loads(saved[saved.index("["):saved.rindex("]") + 1])
    assert len(ads) == db.execute("SELECT COUNT(*) FROM ads").fetchone()[0]
    assert sum(len(ad["skills"]) for ad in ads) == db.execute(
        "SELECT COUNT(*) FROM ad_skills").fetchone()[0]
