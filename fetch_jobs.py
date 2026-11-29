"""Download current IT job postings from free public job APIs into data/raw_jobs.csv (not committed).

Sources: Remotive, RemoteOK, Arbeitnow, Jobicy, Himalayas (public APIs) and company boards on Greenhouse.
Please credit the sources (RemoteOK and Jobicy ask for it) if you publish results.
"""
import csv
import html
import json
import re
import time
import urllib.request
from pathlib import Path

OUT = Path(__file__).parent / "data" / "raw_jobs.csv"
UA = {"User-Agent": "it-job-market-insights/1.0 (research)"}
GREENHOUSE = ["gitlab", "canonical", "vercel", "elastic", "mongodb", "datadog", "cloudflare", "stripe", "gomotive", "careem"]


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return json.loads(r.read().decode("utf-8", "replace"))


def strip(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()[:6000]


def rows():
    for j in get("https://remotive.com/api/remote-jobs").get("jobs", []):
        yield j["title"], j["company_name"], j.get("candidate_required_location", ""), "remotive", strip(j.get("description"))
    for j in get("https://remoteok.com/api")[1:]:
        yield j.get("position"), j.get("company"), j.get("location", ""), "remoteok", strip(j.get("description"))
    for j in get("https://www.arbeitnow.com/api/job-board-api").get("data", []):
        yield j["title"], j["company_name"], j.get("location", ""), "arbeitnow", strip(j.get("description"))
    for j in get("https://jobicy.com/api/jobs?count=100").get("jobs", []):
        yield j["jobTitle"], j["companyName"], j.get("jobGeo", ""), "jobicy", strip(j.get("jobDescription"))
    for j in get("https://himalayas.app/jobs/api?limit=20").get("jobs", []):
        yield j["title"], j["companyName"], ", ".join(j.get("locationRestrictions") or []) or "Worldwide", "himalayas", strip(j.get("description"))
    for slug in GREENHOUSE:
        for j in get(f"https://boards-api.greenhouse.io/v1/boards/{slug}/jobs?content=true").get("jobs", []):
            yield j["title"], j.get("company_name") or slug, (j.get("location") or {}).get("name", ""), "greenhouse", strip(html.unescape(j.get("content", "")))
        time.sleep(0.5)


def main():
    OUT.parent.mkdir(exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["title", "company", "location", "source", "description"])
        n = 0
        for r in rows():
            w.writerow(r)
            n += 1
    print(f"saved {n} postings to {OUT}")


if __name__ == "__main__":
    main()
