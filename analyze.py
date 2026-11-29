"""Analyze IT job postings: which skills are in demand, how many roles suit fresh graduates, where they hire from.

    python fetch_jobs.py            # -> data/raw_jobs.csv  (public job APIs, not committed)
    python analyze.py               # -> results/*.csv and charts/*.png

Input CSV columns: title, company, location, source, description.
"""
import re
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from skills import find_skills  # noqa: E402

ROOT = Path(__file__).parent
RAW = ROOT / "data" / "raw_jobs.csv"
RES, CHARTS = ROOT / "results", ROOT / "charts"

IT_TITLE = re.compile(r"software|developer|engineer|devops|data|analyst|\bqa\b|tester|\bweb\b|network|cloud|"
                      r"\bai\b|machine learning|full.?stack|backend|frontend|security|database|python|java|"
                      r"mobile|android|ios|embedded|sre|platform|it support", re.I)
NON_IT = re.compile(r"sales|marketing|account executive|recruiter|hr |finance|legal|customer success|"
                    r"designer(?!.*engineer)|copywriter|content", re.I)


def seniority(title: str) -> str:
    t = title.lower()
    if re.search(r"\b(intern|internship|trainee|graduate|new grad|junior|jr\.?|entry|associate)\b", t):
        return "Entry / Junior"
    if re.search(r"\b(senior|sr\.?|staff|principal|lead|head|director|manager|architect|vp)\b", t):
        return "Senior / Lead"
    return "Mid / Unspecified"


def region(loc: str) -> str:
    l = (loc or "").lower()
    if re.search(r"pakistan|lahore|karachi|islamabad|rawalpindi", l):
        return "Pakistan"
    if re.search(r"worldwide|anywhere|global|\bworld\b", l):
        return "Remote - worldwide"
    if re.search(r"\bus\b|usa|united states|america|canada", l):
        return "North America"
    if re.search(r"europe|\beu\b|emea|germany|uk|united kingdom|france|spain|netherlands|poland|ireland", l):
        return "Europe / EMEA"
    if re.search(r"asia|apac|india|singapore|japan|china|uae|dubai|saudi", l):
        return "Asia / Middle East"
    if not l or l in ("remote",):
        return "Remote - region not stated"
    return "Other / on-site elsewhere"


def bar(series: pd.Series, title: str, path: Path, color="#1f6feb"):
    fig, ax = plt.subplots(figsize=(9, max(3.2, 0.32 * len(series) + 1)))
    series.sort_values().plot.barh(ax=ax, color=color)
    ax.set_title(title, fontsize=13, loc="left")
    ax.spines[["top", "right"]].set_visible(False)
    for i, v in enumerate(series.sort_values()):
        ax.text(v, i, f" {v}", va="center", fontsize=9)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main(path: Path = RAW) -> int:
    df = pd.read_csv(path)
    df = df[df["title"].fillna("").str.contains(IT_TITLE) & ~df["title"].fillna("").str.contains(NON_IT)].copy()
    df["seniority"] = df["title"].map(seniority)
    df["region"] = df["location"].fillna("").map(region)
    df["skills"] = (df["title"].fillna("") + "\n" + df["description"].fillna("")).map(find_skills)
    RES.mkdir(exist_ok=True)
    CHARTS.mkdir(exist_ok=True)

    skills = df.explode("skills").dropna(subset=["skills"])
    top = skills["skills"].value_counts().head(25)
    top.rename_axis("skill").reset_index(name="postings").to_csv(RES / "top_skills.csv", index=False)
    bar(top, f"Most requested skills in {len(df):,} IT job postings", CHARTS / "top_skills.png")

    entry = skills[skills["seniority"] == "Entry / Junior"]["skills"].value_counts().head(15)
    entry.rename_axis("skill").reset_index(name="postings").to_csv(RES / "entry_level_skills.csv", index=False)
    bar(entry, "Skills asked for in entry-level / junior postings", CHARTS / "entry_level_skills.png", "#16a34a")

    sen = df["seniority"].value_counts()
    sen.rename_axis("seniority").reset_index(name="postings").to_csv(RES / "seniority.csv", index=False)
    bar(sen, "Postings by seniority (from job titles)", CHARTS / "seniority.png", "#9333ea")

    reg = df["region"].value_counts()
    reg.rename_axis("region").reset_index(name="postings").to_csv(RES / "regions.csv", index=False)
    bar(reg, "Where the jobs are (location field)", CHARTS / "regions.png", "#ea580c")

    summary = {
        "it_postings": len(df), "companies": df["company"].nunique(), "sources": df["source"].nunique(),
        "entry_level_share_pct": round(100 * (df["seniority"] == "Entry / Junior").mean(), 1),
        "senior_share_pct": round(100 * (df["seniority"] == "Senior / Lead").mean(), 1),
        "worldwide_remote_pct": round(100 * (df["region"] == "Remote - worldwide").mean(), 1),
        "pakistan_pct": round(100 * (df["region"] == "Pakistan").mean(), 1),
        "top_5_skills": ", ".join(top.index[:5]),
    }
    pd.Series(summary).to_csv(RES / "summary.csv", header=["value"])
    for k, v in summary.items():
        print(f"{k:24} {v}")
    return 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1]) if len(sys.argv) > 1 else RAW))
