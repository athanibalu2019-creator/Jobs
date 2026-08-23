"""
config.py — Your profile & search criteria.
Edit this file whenever your target roles or skills change.
No API keys go here — those live in environment variables / GitHub Secrets.
"""

PROFILE = {
    "years_experience": 2.4,
    "min_years_ok": 1,      # don't reject postings that say "1-3 years"
    "max_years_ok": 4,      # flag postings that require 5+ years as hard blockers
    "location_preference": ["Bengaluru", "Bangalore", "Remote", "Karnataka"],
}

# Core skills — used for keyword match scoring. Keep lowercase.
SKILLS = [
    "saviynt", "iga", "identity governance",
    "azure entra id", "azure ad", "entra id",
    "active directory", "adfs", "kerberos",
    "certificate management", "domain controller",
    "aws iam", "aws",
    "cyberark", "pam", "privileged access",
    "saml", "oauth", "oidc", "scim", "sso",
    "servicenow", "bmc helix",
    "python",
]

# Roles you're targeting, in priority order. Used to build search queries.
TARGET_ROLES = [
    "Cloud Identity Engineer",
    "Associate Cloud Security Engineer",
    "PAM Analyst",
    "PAM Engineer",
    "IAM Engineer",
    "Identity and Access Management Engineer",
]

# Hard blocker keywords — if these appear as REQUIREMENTS, flag and downrank hard.
HARD_BLOCKER_KEYWORDS = [
    "5+ years", "6+ years", "7+ years", "8+ years", "minimum 5 years",
    "cissp required", "ccie", "java developer", "groovy scripting required",
]

# Roles/keywords to exclude entirely (title-level filter)
EXCLUDE_TITLE_KEYWORDS = [
    "soc analyst", "helpdesk", "service desk", "grc analyst",
    "isms", "compliance officer", "network engineer", "manual tester",
]

# Companies you'd prioritize if seen (IAM product cos, security-forward orgs)
PRIORITY_COMPANIES = [
    "saviynt", "sailpoint", "cyberark", "okta", "microsoft", "aws",
    "google", "zscaler", "crowdstrike", "palo alto networks",
]

# Direct company career pages to scrape (generic scraper).
# Add "careers_url" for each company you want covered — these are reliable,
# no ToS risk, and won't get blocked like LinkedIn/Naukri scraping can.
CAREER_PAGES = [
    # {"company": "Example Co", "url": "https://example.com/careers"},
]

MIN_FIT_SCORE_TO_NOTIFY = 55
