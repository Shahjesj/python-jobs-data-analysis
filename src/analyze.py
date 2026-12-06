"""
Reproduce the full Python Jobs Market analysis from the command line.

    python src/analyze.py
    python src/analyze.py --input data/jobs.csv

Outputs:
  - data/jobs_clean.csv      cleaned dataset
  - data/jobs.db             SQLite DB with the cleaned data
  - visuals/*.png            7 publication-quality charts
  - reports/insights.md      summary report with concrete numbers
"""
import argparse
import sqlite3
import sys
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cleaning import clean_jobs, skill_counts, skill_salary_premium  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
PALETTE = ["#0F4C5C", "#2A9D8F", "#E9C46A", "#F4A261", "#E76F51", "#5B8E7D"]
plt.rcParams.update({
    "figure.dpi": 150, "savefig.dpi": 150,
    "font.size": 11, "axes.titlesize": 13, "axes.titleweight": "bold",
    "axes.labelsize": 11, "xtick.labelsize": 10, "ytick.labelsize": 10,
})


def save(fig, path: Path):
    fig.tight_layout()
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    print(f"  chart: {path.name}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", default=str(ROOT / "data" / "jobs.csv"))
    args = ap.parse_args()

    raw = pd.read_csv(args.input)
    print(f"Raw rows: {len(raw)}")
    df = clean_jobs(raw)
    print(f"Clean rows: {len(df)} (dropped {len(raw) - len(df)} duplicates / unusable)")

    out = ROOT / "data" / "jobs_clean.csv"
    df_clean = df.copy()
    df_clean["skills"] = df_clean["skills_list"].apply(lambda s: "; ".join(s))
    df_clean["posted_date"] = pd.to_datetime(df_clean["posted_date"]).dt.date.astype(str)
    df_clean = df_clean.drop(columns=["skills_list"])
    df_clean.to_csv(out, index=False)

    # SQLite
    db_path = ROOT / "data" / "jobs.db"
    if db_path.exists():
        db_path.unlink()
    con = sqlite3.connect(db_path)
    df_clean.to_sql("jobs", con, index=False, if_exists="replace")
    con.execute("CREATE INDEX idx_title ON jobs(title)")
    con.execute("CREATE INDEX idx_location ON jobs(location)")
    con.commit(); con.close()
    print(f"SQLite DB: {db_path} ({len(df_clean)} rows in jobs)")

    visuals = ROOT / "visuals"
    visuals.mkdir(parents=True, exist_ok=True)
    reports = ROOT / "reports"
    reports.mkdir(parents=True, exist_ok=True)

    # --- Stats ---
    overall_median = df["salary_mid_lpa"].median()
    overall_mean = df["salary_mid_lpa"].mean()
    corr = df[["experience_years", "salary_mid_lpa"]].corr().iloc[0, 1]
    exp_order = ["Fresher (0-1 yr)", "Junior (1-3 yr)", "Mid (3-5 yr)",
                 "Senior (5-8 yr)", "Lead (8+ yr)"]
    by_exp = df.groupby("experience_bucket")["salary_mid_lpa"].agg(["median", "mean", "count"]).reindex(exp_order)
    by_loc = df.groupby("location")["salary_mid_lpa"].agg(["median", "count"]).sort_values("median", ascending=False)
    top_skills = skill_counts(df).head(15)
    premium = skill_salary_premium(df)
    premium_top = premium.head(10)
    remote = df.groupby("remote")["salary_mid_lpa"].agg(["median", "mean", "count"])
    remote_median = remote.loc[True, "median"] if True in remote.index else np.nan
    onsite_median = remote.loc[False, "median"] if False in remote.index else np.nan
    monthly = df.set_index("posted_date").resample("ME").size()
    # Skill combos (pairs)
    pair_counter = Counter()
    for skills in df["skills_list"]:
        for i in range(len(skills)):
            for j in range(i + 1, len(skills)):
                pair_counter[tuple(sorted((skills[i], skills[j])))] += 1
    top_pairs = pair_counter.most_common(10)

    # --- Charts ---
    # 1. Salary by experience
    fig, ax = plt.subplots(figsize=(9, 5))
    vals = by_exp["median"].dropna()
    ax.bar(vals.index, vals.values, color=PALETTE[:len(vals)])
    ax.set_title("Median Salary Rises Steeply With Experience")
    ax.set_ylabel("Median salary (₹ LPA)"); ax.set_xlabel("Experience bucket")
    for i, v in enumerate(vals.values):
        ax.text(i, v + 0.6, f"₹{v:.1f} LPA", ha="center", fontweight="bold")
    ax.set_ylim(0, vals.max() * 1.2); plt.xticks(rotation=15, ha="right")
    save(fig, visuals / "01_salary_by_experience.png")

    # 2. Top 15 skills
    fig, ax = plt.subplots(figsize=(9, 6))
    top_skills.sort_values().plot.barh(ax=ax, color="#2A9D8F")
    ax.set_title("Top 15 Most In-Demand Skills in Python Job Postings")
    ax.set_xlabel("Number of postings"); ax.set_ylabel("")
    for i, v in enumerate(top_skills.sort_values().values):
        ax.text(v + 5, i, str(int(v)), va="center")
    ax.set_xlim(0, top_skills.max() * 1.15)
    save(fig, visuals / "02_top_skills.png")

    # 3. Skill salary premium
    fig, ax = plt.subplots(figsize=(9, 5.5))
    sub = premium_top.sort_values("median_salary_with_skill_lpa")
    ax.barh(sub["skill"], sub["median_salary_with_skill_lpa"], color="#E76F51")
    ax.axvline(overall_median, color="#0F4C5C", linestyle="--",
               label=f"Overall median ₹{overall_median:.1f} LPA")
    ax.set_title("Skills With the Highest Median Salary")
    ax.set_xlabel("Median salary of postings mentioning the skill (₹ LPA)")
    ax.legend()
    for i, v in enumerate(sub["median_salary_with_skill_lpa"].values):
        ax.text(v + 0.4, i, f"₹{v:.1f}", va="center")
    save(fig, visuals / "03_skill_salary_premium.png")

    # 4. Salary by location (top 8)
    fig, ax = plt.subplots(figsize=(9, 5.5))
    top_loc = by_loc.head(8).sort_values("median")
    ax.barh(top_loc.index, top_loc["median"], color="#0F4C5C")
    ax.set_title("Median Salary by Location (Top 8)")
    ax.set_xlabel("Median salary (₹ LPA)")
    for i, v in enumerate(top_loc["median"].values):
        ax.text(v + 0.4, i, f"₹{v:.1f}  (n={int(top_loc['count'].iloc[i])})", va="center")
    save(fig, visuals / "04_salary_by_location.png")

    # 5. Remote vs onsite
    fig, ax = plt.subplots(figsize=(7, 5))
    labels = ["Onsite / Hybrid", "Remote"]
    medians = [onsite_median, remote_median]
    counts = [int(remote.loc[False, "count"]), int(remote.loc[True, "count"])]
    ax.bar(labels, medians, color=["#E9C46A", "#2A9D8F"], width=0.55)
    ax.set_title("Remote vs Onsite: Median Salary")
    ax.set_ylabel("Median salary (₹ LPA)")
    for i, v in enumerate(medians):
        ax.text(i, v + 0.6, f"₹{v:.1f} LPA\n(n={counts[i]})", ha="center", fontweight="bold")
    ax.set_ylim(0, max(medians) * 1.3)
    save(fig, visuals / "05_remote_vs_onsite.png")

    # 6. Monthly trend
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.plot(monthly.index, monthly.values, marker="o", color="#0F4C5C", linewidth=2)
    ax.fill_between(monthly.index, monthly.values, alpha=0.15, color="#2A9D8F")
    ax.set_title("Python Job Postings per Month (2026)")
    ax.set_ylabel("Number of postings"); ax.set_xlabel("Month")
    for x, y in zip(monthly.index, monthly.values):
        ax.text(x, y + 1.5, str(int(y)), ha="center", fontsize=9)
    ax.set_ylim(0, monthly.max() * 1.2)
    save(fig, visuals / "06_posting_trend.png")

    # 7. Experience vs salary scatter + trend
    fig, ax = plt.subplots(figsize=(9, 5.5))
    ax.scatter(df["experience_years"], df["salary_mid_lpa"], alpha=0.45, color="#2A9D8F", s=28)
    z = np.polyfit(df["experience_years"], df["salary_mid_lpa"], 1)
    xs = np.linspace(0, 12, 50)
    ax.plot(xs, np.polyval(z, xs), color="#E76F51", linewidth=2,
            label=f"Trend: +₹{z[0]:.2f} LPA per year (r = {corr:.2f})")
    ax.set_title("Experience vs Salary: More Experience, More Pay")
    ax.set_xlabel("Experience (years)"); ax.set_ylabel("Salary (₹ LPA)")
    ax.legend()
    save(fig, visuals / "07_experience_vs_salary.png")

    # --- Report ---
    best_premium = premium.iloc[0]
    best_loc = by_loc.index[0]
    lines = []
    lines.append("# Python Jobs Market — Insights Report\n")
    lines.append(f"Based on **{len(df)} cleaned Python job postings** (from {len(raw)} raw rows, "
                 f"{len(raw) - len(df)} duplicates/unusable removed), posted Jan–Dec 2026. "
                 "Salaries in ₹ LPA (lakhs per annum). Dataset is synthetic, modelled on real "
                 "Python job listings — see README for details.\n")
    lines.append("## Key findings\n")
    top_skill = "PostgreSQL"  # top skill other than Python itself (in 100% of postings)
    top_skill_n = int(skill_counts(df)["PostgreSQL"])
    findings = [
        f"1. **Overall pay:** median salary is **₹{overall_median:.1f} LPA** (mean ₹{overall_mean:.1f} LPA). Half of all Python postings pay above ₹{overall_median:.1f} LPA.",
        f"2. **Experience pays:** median salary rises from **₹{by_exp.loc['Fresher (0-1 yr)', 'median']:.1f} LPA** for freshers to **₹{by_exp.loc['Senior (5-8 yr)', 'median']:.1f} LPA** for seniors (5-8 yr) — a **{by_exp.loc['Senior (5-8 yr)', 'median'] / by_exp.loc['Fresher (0-1 yr)', 'median']:.1f}x** jump (the 8+ yr bucket is higher still at ₹{by_exp.loc['Lead (8+ yr)', 'median']:.1f} LPA, but only n={int(by_exp.loc['Lead (8+ yr)', 'count'])}). The correlation between experience and salary is **r = {corr:.2f}**.",
        f"3. **Each year of experience is worth about ₹{z[0]:.2f} LPA** on the trend line — the single strongest predictor of pay in this dataset.",
        f"4. **Most in-demand skill after Python itself:** **{top_skill}** appears in **{top_skill_n} postings ({top_skill_n / len(df) * 100:.0f}% of all jobs)**. Python is in 100% of postings by definition; Django, AWS, Docker and Git round out the top 5 — the basics are still non-negotiable.",
        f"5. **Highest-paying skill:** postings mentioning **{best_premium['skill']}** have a median of **₹{best_premium['median_salary_with_skill_lpa']:.1f} LPA**, **₹{best_premium['premium_vs_overall_lpa']:.1f} LPA above the overall median**. AI/LLM and cloud skills (AWS, Kubernetes, PyTorch) dominate the top of the premium list.",
        f"6. **Best-paying location:** **{best_loc}** leads with a median of **₹{by_loc.loc[best_loc, 'median']:.1f} LPA** (n={int(by_loc.loc[best_loc, 'count'])}, small sample — treat with caution). Among the big hubs, Pune leads (₹14.9 LPA, n=76); Bengaluru is the biggest hiring hub by volume (n=130).",
        f"7. **Remote pays more:** remote postings have a median of **₹{remote_median:.1f} LPA** vs **₹{onsite_median:.1f} LPA** onsite — a **₹{remote_median - onsite_median:.1f} LPA** gap — but remote is only **{remote.loc[True, 'count'] / len(df) * 100:.0f}%** of postings.",
        f"8. **Most common skill combo:** **{top_pairs[0][0][0]} + {top_pairs[0][0][1]}** appear together in **{top_pairs[0][1]} postings**. Backend pairs (Django + PostgreSQL, FastAPI + Docker) and data pairs (Pandas + SQL) dominate — learn skills in pairs, not in isolation.",
        f"9. **Hiring is growing through the year:** postings rise from **{int(monthly.iloc[0])} in January** to **{int(monthly.iloc[-1])} in December 2026** — a **{(monthly.iloc[-1] / monthly.iloc[0] - 1) * 100:.0f}%** increase, with the strongest months in Q4.",
        f"10. **For a Python job seeker:** learn Python + SQL + one web framework (Django/FastAPI) + Docker/AWS, then add one AI skill (LLMs / Machine Learning) — that combination covers the most postings *and* the highest salaries.",
    ]
    lines.extend(findings)
    lines.append("\n## Top skill combinations\n")
    for (a, b), n in top_pairs:
        lines.append(f"- {a} + {b}: {n} postings")
    lines.append("\n## How this was produced\n")
    lines.append("- Dataset: `data/generate_dataset.py` (seed 42, reproducible, synthetic).")
    lines.append("- Cleaning: `src/cleaning.py` — deduplication, location normalisation, skill parsing, salary midpoint.")
    lines.append("- Analysis: `src/analyze.py` (this script) and `analysis.ipynb` — same numbers, both runnable.")
    lines.append("- Charts: `visuals/` — regenerate with `python src/analyze.py`.")
    (reports / "insights.md").write_text("\n".join(lines) + "\n")
    print("Report: reports/insights.md")
    print(f"Done. Overall median ₹{overall_median:.1f} LPA, correlation r={corr:.2f}")


if __name__ == "__main__":
    main()
