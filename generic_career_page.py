"""
sources/generic_career_page.py — Scrapes plain company career pages listed
in config.CAREER_PAGES. Reliable and low-risk since these are public pages
meant to be browsed, but every site's HTML differs, so this does a best-effort
generic extraction (all links containing job-title-like text). You'll likely
need to tune the CSS selector per company for good results — that's normal.
"""
import requests
from bs4 import BeautifulSoup
from config import CAREER_PAGES

HEADERS = {"User-Agent": "Mozilla/5.0 (job-search-bot; personal use)"}
KEYWORDS = ["iam", "identity", "access management", "pam", "cloud security", "security engineer"]


def fetch_career_page_jobs():
    results = []
    for entry in CAREER_PAGES:
        try:
            resp = requests.get(entry["url"], headers=HEADERS, timeout=15)
            resp.raise_for_status()
        except Exception as e:
            print(f"[career_page] failed for {entry['company']}: {e}")
            continue

        soup = BeautifulSoup(resp.text, "html.parser")
        for link in soup.find_all("a", href=True):
            text = link.get_text(strip=True)
            if not text or not any(k in text.lower() for k in KEYWORDS):
                continue
            href = link["href"]
            if href.startswith("/"):
                base = entry["url"].split("/")[0] + "//" + entry["url"].split("/")[2]
                href = base + href
            results.append({
                "source": "career_page",
                "title": text,
                "company": entry["company"],
                "location": "",
                "url": href,
                "description": text,
            })
    return results
