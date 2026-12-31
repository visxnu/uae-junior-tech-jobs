-- The questions behind docs/findings.md. build.py runs each one and writes the answer.
-- Tables: ads (one row per ad) and ad_skills (one row per ad and skill).

-- name: Ads by type of job
SELECT category AS "Type", COUNT(*) AS "Ads"
FROM   ads
GROUP  BY category
ORDER  BY COUNT(*) DESC, category;

-- name: Most requested skills
SELECT skill AS "Skill",
       COUNT(*) AS "Ads",
       CAST(ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM ads)) AS INTEGER) || '%' AS "Share of all ads"
FROM   ad_skills
GROUP  BY skill
HAVING COUNT(*) >= 4
ORDER  BY COUNT(*) DESC, skill;

-- name: Top three skills for each type of job
WITH counted AS (
    SELECT category, skill, COUNT(*) AS ads
    FROM   ads JOIN ad_skills USING (ad_id)
    GROUP  BY category, skill
),
ranked AS (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY category ORDER BY ads DESC, skill) AS place
    FROM   counted
)
SELECT category AS "Type", skill AS "Skill", ads AS "Ads",
       (SELECT COUNT(*) FROM ads WHERE ads.category = ranked.category) AS "Out of"
FROM   ranked
WHERE  place <= 3 AND category <> 'Teaching'
ORDER  BY category, place;

-- name: Fewest years of experience accepted
SELECT CASE WHEN min_years IS NULL THEN 'Not clear from the ad'
            WHEN min_years = 0     THEN 'None'
            ELSE min_years || ' or more' END AS "Years",
       COUNT(*) AS "Ads"
FROM   ads
GROUP  BY min_years
ORDER  BY min_years IS NULL, min_years;

-- name: How many ads state the pay
SELECT CASE WHEN pay_stated = 'Not stated' THEN 'No' ELSE 'Yes' END AS "Pay stated",
       COUNT(*) AS "Ads"
FROM   ads
GROUP  BY 1
ORDER  BY 2 DESC;

-- name: Do they ask for a bachelor's degree?
-- Only ads added since 31 December 2026. Before that, a degree was noted only when it looked
-- like a problem, so counting the older ads would give a wrong picture.
SELECT degree AS "Bachelor's degree", COUNT(*) AS "Ads"
FROM   ads
WHERE  added_on >= '2026-12-31' AND degree <> 'Not recorded'
GROUP  BY degree
ORDER  BY COUNT(*) DESC, degree;
