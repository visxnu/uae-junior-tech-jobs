# UAE junior tech jobs: what do the ads ask for?

**Answer so far, from 82 job ads posted in December 2026:** Python (22 ads), APIs (18) and SQL (15) are named most often. Of the 17 newest ads where I checked, only 6 insist on a bachelor's degree. Only 10 of the 82 ads state the pay.

This is a small sample chosen by hand, so it describes these 82 ads and not the whole UAE market.

**[Try the interactive page](https://visxnu.github.io/uae-junior-tech-jobs/)**: tick the skills you know and see which ads name them.

## Findings so far

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/charts/skills-dark.svg">
  <img src="docs/charts/skills-light.svg" alt="Bar chart of the ten skills named most often in the ads">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/charts/degree-dark.svg">
  <img src="docs/charts/degree-light.svg" alt="Bar chart of what the ads say about a bachelor's degree">
</picture>

- **Degree:** of 17 ads checked, 6 ask for a bachelor's degree. The other 11 accept something equivalent (3) or a diploma (2), only prefer a degree (1), or don't mention one (5).
- **Software jobs:** APIs are named in 10 of 22 ads, Python in 9, and JavaScript or TypeScript in 8.
- **Data jobs:** Excel and dashboards such as Power BI are each named in 9 of 18 ads, ahead of SQL (6).
- **AI jobs:** AI agents and language models are named in 8 of 13 ads, and Python in 7.
- **Experience:** about half of the ads (43 of 82) don't make the number of years clear. 14 accept people with none.
- **Pay:** 72 of 82 ads don't state it.

All tables: [`docs/findings.md`](docs/findings.md)

## Question
What do employers in the UAE ask for in junior AI, software, data and IT support jobs? Which skills are worth learning first?

## How it works
1. `data/ads.csv` has one row per ad, with short notes instead of the ad's own text.
2. `skills.py` turns notes such as "Python or Java; SQL" into separate skills, and "2 to 4 years" into a number.
3. `build.py` loads the ads into SQLite, runs the queries in `sql/questions.sql` and writes the findings.
4. `charts.py` draws the charts from the same answers, so they always match the tables.
5. `index.html` is an interactive page: tick the skills you know and see which ads name them. It also works offline: open the file in a browser.

## Limits
- **The sample is not random.** The ads were picked during a job search because they looked suitable for someone who knows Python, SQL and AI. That makes those skills look more common than they are across the market.
- **The notes name the main skills, not every skill in the ad.** Real counts could be higher.
- **The degree result uses only 17 ads.** For the first 62 ads, a degree was noted only when it looked like a problem, so counting them would give a wrong picture. Ads added since 31 December have it recorded each time it could be read.
- **Some posting dates are approximate**, because job sites often show "3 days ago" instead of a date.
- Ads that ask for 4 or more years, or are only for UAE nationals, are left out.
- Only 21 ads name an emirate other than Dubai, which is too few to compare places.
- Company names, recruiters, contact details and links are left out on purpose.

## How to run
You need Python 3.10 or newer, and nothing else:

```
python build.py
```

To run the tests: `pip install pytest`, then `python -m pytest`.

## Next steps
- [x] Record the degree requirement for every new ad
- [ ] Add newer ads each week
- [x] Add charts
- [x] Make a one-page dashboard

I built this with help from an AI assistant.
