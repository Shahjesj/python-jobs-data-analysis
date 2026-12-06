"""Data-cleaning helpers for the Python Jobs Market dataset.

Pure functions — easy to test, no I/O here.
"""
import re

import numpy as np
import pandas as pd

KNOWN_SKILLS = [
    "Python", "Django", "Flask", "FastAPI", "REST APIs", "PostgreSQL",
    "MySQL", "MongoDB", "Redis", "Docker", "AWS", "Git", "Pandas",
    "NumPy", "SQL", "Linux", "JavaScript", "React", "Machine Learning",
    "TensorFlow", "PyTorch", "OpenCV", "NLP", "Airflow", "Kafka",
    "Kubernetes", "CI/CD", "pytest", "Selenium", "BeautifulSoup",
    "Power BI", "Tableau", "Excel", "Statistics", "Scikit-learn",
    "LangChain", "LLMs", "Generative AI", "Celery", "GraphQL",
]


def parse_skills(value) -> list:
    """'Python; Django; SQL' -> ['Python', 'Django', 'SQL'].

    Handles None / NaN / empty strings and both ';' and ',' separators.
    Drops empty tokens and de-duplicates while keeping order.
    """
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return []
    text = str(value).strip()
    if not text:
        return []
    parts = re.split(r"[;,]", text)
    seen, out = set(), []
    for p in parts:
        skill = p.strip()
        if skill and skill not in seen:
            seen.add(skill)
            out.append(skill)
    return out


def salary_mid(salary_min, salary_max) -> float:
    """Midpoint salary in LPA. If max is missing, fall back to min."""
    if pd.isna(salary_max):
        return float(salary_min)
    if pd.isna(salary_min):
        return float(salary_max)
    return float((float(salary_min) + float(salary_max)) / 2)


def experience_bucket(years: float) -> str:
    """0-1 Fresher, 1-3 Junior, 3-5 Mid, 5-8 Senior, 8+ Lead/Principal."""
    if pd.isna(years):
        return "Unknown"
    y = float(years)
    if y < 1:
        return "Fresher (0-1 yr)"
    if y < 3:
        return "Junior (1-3 yr)"
    if y < 5:
        return "Mid (3-5 yr)"
    if y < 8:
        return "Senior (5-8 yr)"
    return "Lead (8+ yr)"


def clean_location(value) -> str:
    """Normalise location: strip whitespace, title-case city names."""
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return "Unknown"
    loc = str(value).strip()
    if not loc:
        return "Unknown"
    if loc.lower().startswith("remote"):
        return "Remote (India)"
    return loc.title() if loc.islower() or loc.isupper() else loc


def clean_jobs(df: pd.DataFrame) -> pd.DataFrame:
    """Clean a raw jobs DataFrame and add derived columns.

    Steps: drop exact duplicates, fix locations, parse skills,
    fill a missing salary_max with salary_min, add salary_mid_lpa
    and experience_bucket, parse posted_date, drop rows with no
    usable salary or no skills.
    """
    df = df.copy()
    df = df.drop_duplicates()
    df["location"] = df["location"].apply(clean_location)
    df["skills_list"] = df["skills"].apply(parse_skills)
    df["salary_max_lpa"] = df["salary_max_lpa"].fillna(df["salary_min_lpa"])
    df["salary_mid_lpa"] = [
        salary_mid(a, b) for a, b in zip(df["salary_min_lpa"], df["salary_max_lpa"])
    ]
    df["experience_bucket"] = df["experience_years"].apply(experience_bucket)
    df["posted_date"] = pd.to_datetime(df["posted_date"], errors="coerce")
    df = df[df["salary_mid_lpa"].notna() & (df["skills_list"].str.len() > 0)]
    df = df.reset_index(drop=True)
    return df


def skill_counts(df: pd.DataFrame) -> pd.Series:
    """How many postings mention each skill, most common first."""
    from collections import Counter

    counter = Counter()
    for skills in df["skills_list"]:
        counter.update(skills)
    return pd.Series(dict(counter)).sort_values(ascending=False)


def skill_salary_premium(df: pd.DataFrame) -> pd.DataFrame:
    """Median salary for postings with vs without each skill."""
    overall = df["salary_mid_lpa"].median()
    rows = []
    for skill in skill_counts(df).index:
        has = df[df["skills_list"].apply(lambda s: skill in s)]["salary_mid_lpa"]
        rows.append({
            "skill": skill,
            "postings": int(len(has)),
            "median_salary_with_skill_lpa": round(float(has.median()), 2),
            "premium_vs_overall_lpa": round(float(has.median() - overall), 2),
        })
    return pd.DataFrame(rows).sort_values("median_salary_with_skill_lpa", ascending=False)
