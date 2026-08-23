"""
sources/naukri.py — Scrapes Naukri's public job search results pages.

SAME CAUTIONS AS linkedin.py apply here:
- Naukri's ToS also prohibits automated scraping. Personal, low-frequency
  use only, run from your own PC, not from GitHub Actions.
- Selectors will break when Naukri updates its site; treat as best-effort.
- Do not use your logged-in Naukri session/cookies with this script.
"""
import time
import requests
from bs4 import BeautifulSoup
from config import TARGET_ROLES

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
DELAY_SECONDS = 5


def fetch_naukri_jobs():
    results = []
    for role in TARGET_ROLES:
        slug = role.lower().replace(" ", "-")
        url = f"https://www.naukri.com/{slug}-jobs-in-bangalore"
        try:
            resp = requests.get(url, headers=HEADERS, timeout=15)
            resp.raise_for_status()
        except Exception as e:
            print(f"[naukri] failed for '{role}': {e}")
            time.sleep(DELAY_SECONDS)
            continue

        soup = BeautifulSoup(resp.text, "html.parser")
        # Naukri renders listings via JS in many cases; this catches what's
        # present in server-rendered HTML. If you consistently get 0 results,
        # you likely need a headless browser (Selenium/Playwright) instead —
        # see README for that upgrade path.
        cards = soup.find_all("a", class_="title")
        for card in cards:
            results.append({
                "source": "naukri",
                "title": card.get_text(strip=True),
                "company": "",
                "location": "Bangalore",
                "url": card.get("href", ""),
                "description": card.get_text(strip=True),
            })
        time.sleep(DELAY_SECONDS)
    return results
