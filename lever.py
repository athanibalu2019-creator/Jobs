"""
sources/lever.py — Free, official public API. No auth needed, no ToS risk.
Add company slugs (from https://jobs.lever.co/COMPANY) to COMPANY_SLUGS.
"""
import requests

COMPANY_SLUGS = [
    # "companyslug1", "companyslug2", ...
]

KEYWORDS = ["iam", "identity", "access management", "pam", "cloud security", "cyber"]


def fetch_lever_jobs():
    results = []
    for slug in COMPANY_SLUGS:
        url = f"https://api.lever.co/v0/postings/{slug}?mode=json"
        try:
            resp = requests.get(url, timeout=15)
            resp.raise_for_status()
            postings = resp.json()
        except Exception as e:
            print(f"[lever] failed for {slug}: {e}")
            continue

        for job in postings:
            title = job.get("text", "")
            if not any(k in title.lower() for k in KEYWORDS):
                continue
            results.append({
                "source": "lever",
                "title": title,
                "company": slug,
                "location": job.get("categories", {}).get("location", ""),
                "url": job.get("hostedUrl", ""),
                "description": job.get("descriptionPlain", ""),
            })
    return results
