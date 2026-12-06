import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from cleaning import (  # noqa: E402
    clean_jobs,
    clean_location,
    experience_bucket,
    parse_skills,
    salary_mid,
    skill_counts,
)


def test_parse_skills_semicolon_and_comma():
    assert parse_skills("Python; Django; SQL") == ["Python", "Django", "SQL"]
    assert parse_skills("Python, Django") == ["Python", "Django"]


def test_parse_skills_empty_and_none():
    assert parse_skills("") == []
    assert parse_skills(None) == []
    assert parse_skills(float("nan")) == []


def test_parse_skills_dedupes_and_strips():
    assert parse_skills("Python; Python ;  Django ") == ["Python", "Django"]


def test_salary_mid_and_missing_max():
    assert salary_mid(10, 20) == 15.0
    assert salary_mid(12, float("nan")) == 12.0
    assert salary_mid(12, None) == 12.0


def test_experience_bucket_boundaries():
    assert experience_bucket(0.5) == "Fresher (0-1 yr)"
    assert experience_bucket(1.0) == "Junior (1-3 yr)"
    assert experience_bucket(3.0) == "Mid (3-5 yr)"
    assert experience_bucket(5.0) == "Senior (5-8 yr)"
    assert experience_bucket(9.0) == "Lead (8+ yr)"


def test_clean_location():
    assert clean_location("  bengaluru ") == "Bengaluru"
    assert clean_location("Remote (India)") == "Remote (India)"
    assert clean_location("remote") == "Remote (India)"
    assert clean_location("") == "Unknown"


def test_clean_jobs_drops_duplicates_and_adds_columns():
    raw = pd.DataFrame([
        {"job_id": "PY1", "title": "Python Developer", "company": "Acme",
         "location": "  bengaluru ", "salary_min_lpa": 8, "salary_max_lpa": 12,
         "experience_years": 2, "skills": "Python; Django", "remote": False,
         "posted_date": "2026-03-01", "job_type": "Full-time"},
        {"job_id": "PY1", "title": "Python Developer", "company": "Acme",
         "location": "  bengaluru ", "salary_min_lpa": 8, "salary_max_lpa": 12,
         "experience_years": 2, "skills": "Python; Django", "remote": False,
         "posted_date": "2026-03-01", "job_type": "Full-time"},
    ])
    clean = clean_jobs(raw)
    assert len(clean) == 1
    assert clean.loc[0, "salary_mid_lpa"] == 10.0
    assert clean.loc[0, "location"] == "Bengaluru"
    assert clean.loc[0, "experience_bucket"] == "Junior (1-3 yr)"
    assert clean.loc[0, "skills_list"] == ["Python", "Django"]


def test_skill_counts():
    df = pd.DataFrame({"skills_list": [["Python", "SQL"], ["Python", "Django"], ["SQL"]]})
    counts = skill_counts(df)
    assert counts["Python"] == 2
    assert counts["SQL"] == 2
    assert counts.index[0] in ("Python", "SQL")
