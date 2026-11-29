# IT Job Market Insights

Data analysis of **2,081 IT job postings from 411 companies** (collected November 2026 from public job APIs and
company career boards) to answer the questions a fresh graduate actually has: which skills are in demand, how many
roles are open to juniors, and where the jobs are.

## Key findings
| | |
|---|---|
| Most requested skills | **Python** (737 postings), AWS (434), Kubernetes (397), Linux (351), TypeScript (343), Java (341) |
| Entry-level / junior roles | only **5.0%** of postings; 51.9% are senior or lead roles |
| Skills in junior postings | Python, JavaScript, Java, C++, TypeScript, Data Structures |
| Location | 13.8% fully remote worldwide; 6.9% in Pakistan; most others are tied to North America or Europe |

![Top skills](charts/top_skills.png)

![Entry-level skills](charts/entry_level_skills.png)

![Seniority](charts/seniority.png)

![Regions](charts/regions.png)

**Takeaways for a junior applicant:** Python plus solid fundamentals (data structures, one compiled language) are
the common denominator of junior postings; cloud and containers (AWS, Kubernetes, Docker, CI/CD) are what separates
mid-level postings. Junior roles are scarce on global boards, so local and company-direct applications matter.

## Method
1. `fetch_jobs.py` downloads postings from Remotive, RemoteOK, Arbeitnow, Jobicy, Himalayas and Greenhouse company boards.
2. `analyze.py` keeps IT roles (title filter), derives seniority from the title, maps the location field to a region,
   and detects ~70 skills with word-boundary matching (with care for ambiguous words such as "Go").
3. Results are written to `results/*.csv` and charts to `charts/*.png`.

Limitations: a posting's location field is free text; seniority comes only from the title; skill detection is
keyword-based, so it measures how often a skill is *mentioned*, not how essential it is.

## Run it
```bash
pip install -r requirements.txt
python fetch_jobs.py     # data/raw_jobs.csv (not committed)
python analyze.py        # results/ and charts/
pytest -q
```

## Tech
Python · pandas · Matplotlib · REST APIs · regular expressions · pytest

Data sources: Remotive, RemoteOK, Arbeitnow, Jobicy, Himalayas, Greenhouse job boards. Only aggregated statistics are
published here; the raw postings belong to their publishers.
