# Python Jobs Market — Insights Report

Based on **602 cleaned Python job postings** (from 606 raw rows, 4 duplicates/unusable removed), posted Jan–Dec 2026. Salaries in ₹ LPA (lakhs per annum). Dataset is synthetic, modelled on real Python job listings — see README for details.

## Key findings

1. **Overall pay:** median salary is **₹14.1 LPA** (mean ₹14.5 LPA). Half of all Python postings pay above ₹14.1 LPA.
2. **Experience pays:** median salary rises from **₹5.8 LPA** for freshers to **₹23.1 LPA** for seniors (5-8 yr) — a **4.0x** jump (the 8+ yr bucket is higher still at ₹32.2 LPA, but only n=2). The correlation between experience and salary is **r = 0.77**.
3. **Each year of experience is worth about ₹3.02 LPA** on the trend line — the single strongest predictor of pay in this dataset.
4. **Most in-demand skill after Python itself:** **PostgreSQL** appears in **289 postings (48% of all jobs)**. Python is in 100% of postings by definition; Django, AWS, Docker and Git round out the top 5 — the basics are still non-negotiable.
5. **Highest-paying skill:** postings mentioning **LLMs** have a median of **₹23.6 LPA**, **₹9.6 LPA above the overall median**. AI/LLM and cloud skills (AWS, Kubernetes, PyTorch) dominate the top of the premium list.
6. **Best-paying location:** **Kolkata** leads with a median of **₹18.1 LPA** (n=26, small sample — treat with caution). Among the big hubs, Pune leads (₹14.9 LPA, n=76); Bengaluru is the biggest hiring hub by volume (n=130).
7. **Remote pays more:** remote postings have a median of **₹14.2 LPA** vs **₹13.8 LPA** onsite — a **₹0.4 LPA** gap — but remote is only **25%** of postings.
8. **Most common skill combo:** **PostgreSQL + Python** appear together in **289 postings**. Backend pairs (Django + PostgreSQL, FastAPI + Docker) and data pairs (Pandas + SQL) dominate — learn skills in pairs, not in isolation.
9. **Hiring is growing through the year:** postings rise from **32 in January** to **71 in December 2026** — a **122%** increase, with the strongest months in Q4.
10. **For a Python job seeker:** learn Python + SQL + one web framework (Django/FastAPI) + Docker/AWS, then add one AI skill (LLMs / Machine Learning) — that combination covers the most postings *and* the highest salaries.

## Top skill combinations

- PostgreSQL + Python: 289 postings
- Django + Python: 233 postings
- Django + PostgreSQL: 221 postings
- AWS + Python: 212 postings
- Docker + Python: 207 postings
- Git + Python: 191 postings
- AWS + Docker: 173 postings
- Python + REST APIs: 171 postings
- FastAPI + Python: 163 postings
- Python + SQL: 154 postings

## How this was produced

- Dataset: `data/generate_dataset.py` (seed 42, reproducible, synthetic).
- Cleaning: `src/cleaning.py` — deduplication, location normalisation, skill parsing, salary midpoint.
- Analysis: `src/analyze.py` (this script) and `analysis.ipynb` — same numbers, both runnable.
- Charts: `visuals/` — regenerate with `python src/analyze.py`.
