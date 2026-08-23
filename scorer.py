"""
scorer.py — Free, deterministic fit scoring (no paid API required).
Ports your 0-100 fit-scoring framework: skill overlap, years match,
hard blockers vs. bridgeable gaps.
"""
import re
from config import SKILLS, HARD_BLOCKER_KEYWORDS, EXCLUDE_TITLE_KEYWORDS, PRIORITY_COMPANIES, PROFILE


def _extract_years_required(text: str):
    """Find patterns like '3+ years', '5-7 years', 'minimum 2 years'."""
    text = text.lower()
    matches = re.findall(r"(\d+)\s*\+?\s*(?:-\s*\d+\s*)?years?", text)
    return [int(m) for m in matches] if matches else []


def title_excluded(title: str) -> bool:
    t = title.lower()
    return any(kw in t for kw in EXCLUDE_TITLE_KEYWORDS)


def score_job(job: dict) -> dict:
    """
    job: dict with at least 'title', 'company', 'description', 'location'
    Returns job dict enriched with fit_score, blockers, gaps.
    """
    text = f"{job.get('title','')} {job.get('description','')}".lower()

    # --- Skill overlap (0-50 points) ---
    matched_skills = [s for s in SKILLS if s in text]
    skill_score = min(50, round(50 * len(matched_skills) / max(1, len(SKILLS) * 0.4)))

    # --- Years of experience match (0-25 points) ---
    years_found = _extract_years_required(text)
    years_score = 15  # neutral default if not specified
    blockers = []
    if years_found:
        min_required = min(years_found)
        if min_required > PROFILE["max_years_ok"]:
            years_score = 0
            blockers.append(f"Requires {min_required}+ years (you have {PROFILE['years_experience']})")
        elif min_required <= PROFILE["max_years_ok"]:
            years_score = 25

    # --- Hard blocker keywords (0 points if found, flagged) ---
    for kw in HARD_BLOCKER_KEYWORDS:
        if kw in text:
            blockers.append(f"Mentions: '{kw}'")

    # --- Location match (0-15 points) ---
    location = job.get("location", "").lower()
    loc_score = 15 if any(p.lower() in location for p in PROFILE["location_preference"]) else 5

    # --- Priority company bonus (0-10 points) ---
    company_score = 10 if any(pc in job.get("company", "").lower() for pc in PRIORITY_COMPANIES) else 0

    total = skill_score + years_score + loc_score + company_score
    if blockers:
        total = min(total, 40)  # hard cap when blockers present

    # --- Bridgeable gaps: skills mentioned in posting but NOT in your list ---
    common_adjacent = ["okta", "sailpoint", "ping identity", "beyondtrust", "cissp", "ccsp", "cyberark epm"]
    gaps = [s for s in common_adjacent if s in text and s not in SKILLS]

    job["fit_score"] = total
    job["blockers"] = blockers
    job["gaps"] = gaps
    job["matched_skills"] = matched_skills
    return job
