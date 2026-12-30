# UAE junior tech jobs: what do the ads ask for?

**First answer, from 62 job ads posted in December 2026:** Python (18 ads) and SQL (13 ads) are the skills named most often. Only 6 ads state the pay.

This is a small sample chosen by hand, so it describes these 62 ads and not the whole UAE market.

## Findings so far
- **Software jobs:** Python is named in 9 of 18 ads, and APIs and SQL in 7 each.
- **Data jobs:** Excel comes first, in 6 of 13 ads, ahead of SQL and Power BI or other dashboards at 5 each.
- **AI jobs:** AI agents and language models are named in 5 of 10 ads, more than Python (4).
- **Experience:** more than half of the ads (35 of 62) don't make the number of years clear. 11 accept people with none.
- **Pay:** 56 of 62 ads don't state it.

All tables: [`docs/findings.md`](docs/findings.md)

## Question
What do employers in the UAE ask for in junior AI, software, data and IT support jobs? Which skills are worth learning first?

## How it works
1. `data/ads.csv` has one row per ad, with short notes instead of the ad's own text.
2. `skills.py` turns notes such as "Python or Java; SQL" into separate skills, and "2 to 4 years" into a number.
3. `build.py` loads the ads into SQLite, runs the queries in `sql/questions.sql` and writes the findings.

## Limits
- **The sample is not random.** The ads were picked during a job search because they looked suitable for someone who knows Python, SQL and AI. That makes those skills look more common than they are across the market.
- **The notes name the main skills, not every skill in the ad.** Real counts could be higher.
- **The degree column is incomplete.** "Not recorded" doesn't mean that no degree is needed, so there is no finding about degrees yet.
- Only 17 ads name an emirate other than Dubai, which is too few to compare places.
- Company names, recruiters, contact details and links are left out on purpose.

## How to run
You need Python 3.10 or newer, and nothing else:

```
python build.py
```

To run the tests: `pip install pytest`, then `python -m pytest`.

## Next steps
- [ ] Record the degree requirement for every new ad
- [ ] Add newer ads each week
- [ ] Add charts

I built this with help from an AI assistant.
