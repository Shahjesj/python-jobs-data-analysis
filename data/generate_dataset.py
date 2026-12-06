"""
Generate a realistic, reproducible dataset of Python job postings.

The dataset is SYNTHETIC — generated with a fixed random seed (42) from
realistic distributions modelled on real Python job listings (titles,
companies, Indian + remote locations, salaries in INR LPA, skills).
It is NOT scraped from any job board.

Run:
    python data/generate_dataset.py
    python data/generate_dataset.py --n 600 --seed 42 --out data/jobs.csv
"""
import argparse
import random
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42

TITLES = [
    ("Python Developer", 2.0),
    ("Backend Engineer (Python)", 3.0),
    ("Django Developer", 2.5),
    ("FastAPI Developer", 3.0),
    ("Data Analyst (Python)", 2.0),
    ("Data Scientist", 3.5),
    ("Machine Learning Engineer", 4.0),
    ("AI Engineer", 4.0),
    ("Automation Engineer (Python)", 2.5),
    ("DevOps Engineer (Python)", 3.5),
    ("Full Stack Developer (Python + React)", 3.0),
    ("Data Engineer", 3.5),
    ("Python SDET / Test Engineer", 2.0),
    ("Flask Developer", 2.0),
    ("Junior Python Developer", 0.5),
    ("Senior Python Engineer", 6.0),
]

COMPANIES = [
    "TechMahindra", "Infosys", "TCS", "Wipro", "HCLTech", "Accenture",
    "Freshworks", "Zoho", "Razorpay", "Flipkart", "Swiggy", "Zomato",
    "Paytm", "CRED", "Groww", "PhonePe", "Meesho", "Nykaa", "Dream11",
    "InMobi", "ShareChat", "Lenskart", "Urban Company", "Zeta",
    "Innovaccer", "Postman", "BrowserStack", "Chargebee", "Hasura",
    "SaaS Labs", "DataWeave", "Fractal Analytics", "Tiger Analytics",
    "Mu Sigma", "LatentView", "Gramener", "Tredence", "Affine",
    "Nagarro", "Globant", "EPAM", "Thoughtworks", "Deloitte Digital",
    "PwC India", "KPMG India", "EY India", "Capgemini", "Cognizant",
    "LTIMindtree", "Persistent Systems", "Mphasis", "Cyient",
]

LOCATIONS = [
    ("Bengaluru", 0.22), ("Hyderabad", 0.15), ("Pune", 0.12),
    ("Mumbai", 0.10), ("Delhi NCR", 0.11), ("Chennai", 0.09),
    ("Kolkata", 0.05), ("Ahmedabad", 0.03), ("Jaipur", 0.02),
    ("Remote (India)", 0.11),
]

SKILL_POOL = [
    "Python", "Django", "Flask", "FastAPI", "REST APIs", "PostgreSQL",
    "MySQL", "MongoDB", "Redis", "Docker", "AWS", "Git", "Pandas",
    "NumPy", "SQL", "Linux", "JavaScript", "React", "Machine Learning",
    "TensorFlow", "PyTorch", "OpenCV", "NLP", "Airflow", "Kafka",
    "Kubernetes", "CI/CD", "pytest", "Selenium", "BeautifulSoup",
    "Power BI", "Tableau", "Excel", "Statistics", "Scikit-learn",
    "LangChain", "LLMs", "Generative AI", "Celery", "GraphQL",
]

# Skills that command a salary premium (LPA added on top of base)
SKILL_PREMIUM = {
    "AWS": 2.0, "Kubernetes": 2.5, "Machine Learning": 3.0,
    "PyTorch": 2.5, "TensorFlow": 2.0, "LLMs": 3.5,
    "Generative AI": 3.5, "LangChain": 2.0, "Docker": 1.5,
    "Airflow": 1.5, "Kafka": 2.0, "FastAPI": 1.0, "Django": 1.0,
}

BASE_SKILLS = {
    "Python Developer": ["Python", "Django", "Flask", "REST APIs", "PostgreSQL", "Git"],
    "Backend Engineer (Python)": ["Python", "FastAPI", "Django", "PostgreSQL", "Redis", "Docker", "AWS"],
    "Django Developer": ["Python", "Django", "PostgreSQL", "REST APIs", "Celery", "Git"],
    "FastAPI Developer": ["Python", "FastAPI", "PostgreSQL", "Docker", "Redis", "pytest"],
    "Data Analyst (Python)": ["Python", "Pandas", "NumPy", "SQL", "Excel", "Power BI", "Tableau"],
    "Data Scientist": ["Python", "Pandas", "NumPy", "Scikit-learn", "Statistics", "SQL", "Machine Learning"],
    "Machine Learning Engineer": ["Python", "Machine Learning", "PyTorch", "TensorFlow", "Scikit-learn", "AWS", "Docker"],
    "AI Engineer": ["Python", "LLMs", "Generative AI", "LangChain", "FastAPI", "NLP", "PyTorch"],
    "Automation Engineer (Python)": ["Python", "Selenium", "pytest", "Linux", "CI/CD", "Git"],
    "DevOps Engineer (Python)": ["Python", "Docker", "Kubernetes", "AWS", "Linux", "CI/CD"],
    "Full Stack Developer (Python + React)": ["Python", "Django", "JavaScript", "React", "PostgreSQL", "REST APIs"],
    "Data Engineer": ["Python", "SQL", "Airflow", "Kafka", "AWS", "Pandas", "PostgreSQL"],
    "Python SDET / Test Engineer": ["Python", "pytest", "Selenium", "CI/CD", "Linux"],
    "Flask Developer": ["Python", "Flask", "MySQL", "REST APIs", "Git"],
    "Junior Python Developer": ["Python", "SQL", "Git", "Flask", "Linux"],
    "Senior Python Engineer": ["Python", "Django", "FastAPI", "AWS", "Docker", "Kubernetes", "PostgreSQL"],
}

JOB_TYPES = ["Full-time", "Full-time", "Full-time", "Full-time", "Contract", "Internship"]


def generate(n: int = 600, seed: int = SEED) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    random.seed(seed)
    rows = []
    titles, weights = zip(*[(t, w) for t, w in TITLES])
    # normalise title weights (they are base experience, not probabilities)
    title_probs = np.array([1.0] * len(titles))
    title_probs[[0, 1, 4, 5]] = 1.6  # common roles a bit more frequent
    title_probs /= title_probs.sum()
    loc_names, loc_probs = zip(*LOCATIONS)
    loc_probs = np.array(loc_probs) / sum(loc_probs)

    for i in range(n):
        title = str(rng.choice(titles, p=title_probs))
        base_exp = dict(TITLES)[title]
        exp = float(np.clip(rng.normal(base_exp, 1.4), 0, 12))
        exp = round(exp, 1)
        # Base salary (LPA): ~4 + 2.2 per year of experience, with noise
        salary_mid = 4.0 + 2.2 * exp + rng.normal(0, 2.0)
        # Skill premium
        base_skills = list(BASE_SKILLS[title])
        extra = [s for s in rng.choice(SKILL_POOL, size=rng.integers(0, 3), replace=False)
                 if s not in base_skills]
        skills = sorted(set(base_skills + extra))
        for s in skills:
            salary_mid += SKILL_PREMIUM.get(s, 0)
        salary_mid = float(np.clip(salary_mid, 3.0, 55.0))
        spread = float(rng.uniform(1.5, 4.5))
        salary_min = round(max(2.5, salary_mid - spread), 1)
        salary_max = round(salary_mid + spread, 1)
        location = str(rng.choice(loc_names, p=loc_probs))
        remote = location == "Remote (India)" or bool(rng.random() < 0.18)
        if remote and location != "Remote (India)":
            # hybrid / remote-friendly listing in a city
            pass
        # Posting trend: more postings later in the year (growth)
        month_weights = np.array([5, 5, 6, 6, 7, 8, 8, 9, 9, 10, 11, 12], dtype=float)
        month = int(rng.choice(range(1, 13), p=month_weights / month_weights.sum()))
        day = int(rng.integers(1, 29))
        posted = f"2026-{month:02d}-{day:02d}"
        job_type = str(rng.choice(["Full-time", "Contract", "Internship"], p=[0.87, 0.08, 0.05]))
        rows.append({
            "job_id": f"PY{i+1:04d}",
            "title": title,
            "company": str(rng.choice(COMPANIES)),
            "location": location,
            "salary_min_lpa": salary_min,
            "salary_max_lpa": salary_max,
            "experience_years": exp,
            "skills": "; ".join(skills),
            "remote": bool(remote),
            "posted_date": posted,
            "job_type": job_type,
        })
    df = pd.DataFrame(rows)
    # A few realistic messy rows (to exercise cleaning): duplicates + blanks
    dup = df.iloc[:6].copy()
    df = pd.concat([df, dup], ignore_index=True)
    df.loc[df.index[-3], "salary_max_lpa"] = np.nan  # missing max
    df.loc[df.index[-2], "skills"] = ""              # missing skills
    df.loc[df.index[-1], "location"] = "  bengaluru "  # messy case/space
    return df.sample(frac=1, random_state=seed).reset_index(drop=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=600)
    ap.add_argument("--seed", type=int, default=SEED)
    ap.add_argument("--out", default="data/jobs.csv")
    args = ap.parse_args()
    df = generate(n=args.n, seed=args.seed)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out, index=False)
    print(f"Wrote {len(df)} rows to {out}")
    print(df.head(3).to_string(index=False))


if __name__ == "__main__":
    main()
