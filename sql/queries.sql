-- Example SQL queries on data/jobs.db (table: jobs)
-- Run: sqlite3 data/jobs.db < sql/queries.sql
-- or: python -c "import sqlite3; ..."

-- 1. Average / median-ish salary by experience bucket (SQLite has no
--    MEDIAN, so we use AVG here; see the Python analysis for medians)
SELECT experience_bucket,
       COUNT(*) AS postings,
       ROUND(AVG(salary_mid_lpa), 2) AS avg_salary_lpa,
       ROUND(MIN(salary_mid_lpa), 1) AS min_salary_lpa,
       ROUND(MAX(salary_mid_lpa), 1) AS max_salary_lpa
FROM jobs
GROUP BY experience_bucket
ORDER BY avg_salary_lpa;

-- 2. Top 5 most common skills, counted by exact skill token.
--    Spaces are stripped first (REPLACE(skills, ' ', '')), then each
--    skill is matched as ';Skill;' — so plain 'SQL' never matches
--    'PostgreSQL'/'MySQL', and a skill counts whether it is first
--    in the list or in the middle.
SELECT 'Python' AS skill, COUNT(*) AS postings FROM jobs WHERE (';' || REPLACE(skills, ' ', '') || ';') LIKE '%;Python;%'
UNION ALL SELECT 'PostgreSQL', COUNT(*) FROM jobs WHERE (';' || REPLACE(skills, ' ', '') || ';') LIKE '%;PostgreSQL;%'
UNION ALL SELECT 'Django', COUNT(*) FROM jobs WHERE (';' || REPLACE(skills, ' ', '') || ';') LIKE '%;Django;%'
UNION ALL SELECT 'AWS', COUNT(*) FROM jobs WHERE (';' || REPLACE(skills, ' ', '') || ';') LIKE '%;AWS;%'
UNION ALL SELECT 'SQL', COUNT(*) FROM jobs WHERE (';' || REPLACE(skills, ' ', '') || ';') LIKE '%;SQL;%'
ORDER BY postings DESC;

-- 3. Remote vs onsite pay
SELECT CASE WHEN remote = 1 THEN 'Remote' ELSE 'Onsite / Hybrid' END AS work_mode,
       COUNT(*) AS postings,
       ROUND(AVG(salary_mid_lpa), 2) AS avg_salary_lpa
FROM jobs
GROUP BY remote;

-- 4. (Bonus) Highest-paying locations with at least 20 postings
SELECT location,
       COUNT(*) AS postings,
       ROUND(AVG(salary_mid_lpa), 2) AS avg_salary_lpa
FROM jobs
GROUP BY location
HAVING COUNT(*) >= 20
ORDER BY avg_salary_lpa DESC;
