"""Load data/ads.csv into SQLite, run sql/questions.sql, and write docs/findings.md
and the charts in docs/charts.

Usage:
    python build.py

It needs only Python 3.10 or newer.
"""
import csv
import re
import sqlite3
from pathlib import Path

from charts import draw_all
from skills import find_skills, minimum_years

ROOT = Path(__file__).parent


def load(csv_path=ROOT / "data" / "ads.csv", database=":memory:"):
    db = sqlite3.connect(database)
    db.executescript("""
        CREATE TABLE ads (
            ad_id INTEGER PRIMARY KEY, title TEXT, category TEXT, emirate TEXT,
            posted_date TEXT, min_years INTEGER, work_type TEXT, pay_stated TEXT, degree TEXT,
            added_on TEXT);
        CREATE TABLE ad_skills (
            ad_id INTEGER REFERENCES ads, skill TEXT, PRIMARY KEY (ad_id, skill));
    """)
    with open(csv_path, encoding="utf-8", newline="") as f:
        for ad in csv.DictReader(f):
            db.execute("INSERT INTO ads VALUES (?,?,?,?,?,?,?,?,?,?)", (
                ad["ad_id"], ad["title"], ad["category"], ad["emirate"], ad["posted_date"],
                minimum_years(ad["experience_asked"]), ad["work_type"], ad["pay_stated"],
                ad["degree"], ad["added_on"]))
            db.executemany("INSERT INTO ad_skills VALUES (?,?)",
                           [(ad["ad_id"], skill) for skill in find_skills(ad["skills_noted"])])
    return db


def questions(path=ROOT / "sql" / "questions.sql"):
    """Split the SQL file into (name, query) pairs."""
    parts = re.split(r"^-- name: (.+)$", path.read_text(encoding="utf-8"), flags=re.M)[1:]
    return list(zip((name.strip() for name in parts[::2]), parts[1::2]))


def markdown_table(cursor):
    head = [column[0] for column in cursor.description]
    lines = [head, ["---"] * len(head), *cursor.fetchall()]
    return "\n".join("| " + " | ".join(str(value) for value in line) + " |" for line in lines)


def report(db):
    total, first, last = db.execute(
        "SELECT COUNT(*), MIN(posted_date), MAX(posted_date) FROM ads").fetchone()
    text = [f"# Findings\n\nFrom {total} job ads posted between {first} and {last}. "
            "This is a small sample chosen by hand, not the whole UAE market. "
            "See the limits in the [README](../README.md).\n\n"
            "This file is written by `build.py`. Change the data or the SQL, not this file."]
    text += [f"## {name}\n\n{markdown_table(db.execute(query))}" for name, query in questions()]
    return "\n\n".join(text) + "\n"


if __name__ == "__main__":
    db = load()
    (ROOT / "docs" / "findings.md").write_text(report(db), encoding="utf-8")
    charts = draw_all(db, dict(questions()))
    (ROOT / "docs" / "charts").mkdir(exist_ok=True)
    for name, svg in charts.items():
        (ROOT / "docs" / "charts" / name).write_text(svg, encoding="utf-8")
    print(f"Wrote docs/findings.md and {len(charts)} charts")
