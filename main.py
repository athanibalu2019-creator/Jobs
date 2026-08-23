"""
main.py — Runs all job sources, scores them, dedupes, and notifies.

Usage:
  python main.py --sources api          # Greenhouse + Lever + career pages
                                          # (safe for GitHub Actions)
  python main.py --sources scrape        # LinkedIn + Naukri
                                          # (run locally only, see README)
  python main.py --sources all           # everything (run locally only)
"""
import argparse
from config import MIN_FIT_SCORE_TO_NOTIFY
from db import init_db, is_new, save_job
from scorer import score_job, title_excluded
from notifier import send_telegram_message, format_shortlist

from sources.greenhouse import fetch_greenhouse_jobs
from sources.lever import fetch_lever_jobs
from sources.generic_career_page import fetch_career_page_jobs


def gather_api_sources():
    jobs = []
    jobs += fetch_greenhouse_jobs()
    jobs += fetch_lever_jobs()
    jobs += fetch_career_page_jobs()
    return jobs


def gather_scrape_sources():
    # Imported lazily so `--sources api` never even touches these modules.
    from sources.linkedin import fetch_linkedin_jobs
    from sources.naukri import fetch_naukri_jobs
    jobs = []
    jobs += fetch_linkedin_jobs()
    jobs += fetch_naukri_jobs()
    return jobs


def run(source_mode: str):
    init_db()
    all_jobs = []

    if source_mode in ("api", "all"):
        all_jobs += gather_api_sources()
    if source_mode in ("scrape", "all"):
        all_jobs += gather_scrape_sources()

    print(f"Fetched {len(all_jobs)} raw postings.")

    new_matches = []
    for job in all_jobs:
        if title_excluded(job.get("title", "")):
            continue
        if not is_new(job):
            continue
        scored = score_job(job)
        save_job(scored)
        if scored["fit_score"] >= MIN_FIT_SCORE_TO_NOTIFY:
            new_matches.append(scored)

    print(f"{len(new_matches)} new jobs cleared the fit-score bar.")
    message = format_shortlist(new_matches)
    send_telegram_message(message)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--sources", choices=["api", "scrape", "all"], default="api")
    args = parser.parse_args()
    run(args.sources)
