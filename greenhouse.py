"""
sources/greenhouse.py — Free, official public API. No auth needed, no ToS risk.
Add company board tokens (from their Greenhouse careers URL, e.g.
https://boards.greenhouse.io/COMPANY -> token is "COMPANY") to BOARD_TOKENS.
"""
import requests

BOARD_TOKENS = [
    # "okta", "cyberark", "sailpoint", ...  add real board tokens you find
]

KEYWORDS = ["iam", "identity", "access management", "pam", "cloud security", "cyber"]


def fetch_greenhouse_jobs():
    results = []
    for token in BOARD_TOKENS:
        url = f"https://boards-api.greenhouse.io/v1/boards/{token}/jobs?content=true"
        try:
            resp = requests.get(url, timeout=15)
            resp.raise_for_status()
            data = resp.json()
        except Exception as e:
            print(f"[greenhouse] failed for {token}: {e}")
            continue

        for job in data.get("jobs", []):
            title = job.get("title", "")
            if not any(k in title.lower() for k in KEYWORDS):
                continue
            results.append({
                "source": "greenhouse",
                "title": title,
                "company": token,
                "location": job.get("location", {}).get("name", ""),
                "url": job.get("absolute_url", ""),
                "description": job.get("content", ""),
            })
    return results
