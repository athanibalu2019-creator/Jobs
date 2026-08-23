# Job Hunter — Free, Open-Source Job Search Automation

Built for: IAM Analyst -> Cloud Identity/Security Engineer job search
(edit `config.py` for anyone else's profile).

## What it does
- Pulls job postings from Greenhouse & Lever public APIs, company career
  pages, LinkedIn, and Naukri.
- Scores each posting 0–100 using a free, rule-based scorer (skills,
  years of experience, location, hard blockers, bridgeable gaps) — no
  paid AI API required.
- Dedupes against a local SQLite database so you only get NEW matches.
- Sends you a daily shortlist via Telegram.

## Architecture: why it's split into two run modes
| Source | Run where | Why |
|---|---|---|
| Greenhouse, Lever, career pages | GitHub Actions (cloud) | Official/public APIs, no blocking risk |
| LinkedIn, Naukri | Your own PC | Scraping violates their ToS; cloud/datacenter IPs get blocked fast, and running from your home connection at low frequency is lower-risk (still not risk-free) |

## Setup

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Set up Telegram notifications (free, 5 min)
1. Message `@BotFather` on Telegram -> `/newbot` -> follow prompts -> copy the bot token.
2. Send your new bot any message so it can reply to you.
3. Visit `https://api.telegram.org/bot<YOUR_TOKEN>/getUpdates` and find `"chat":{"id": <NUMBER>}`.
4. Set environment variables locally:
   ```bash
   export TELEGRAM_BOT_TOKEN="123456:ABC-your-token"
   export TELEGRAM_CHAT_ID="your-chat-id"
   ```
   (On Windows: `setx TELEGRAM_BOT_TOKEN "..."` etc., then open a new terminal.)

### 3. Add real company board tokens / slugs
Edit `sources/greenhouse.py` (`BOARD_TOKENS`) and `sources/lever.py`
(`COMPANY_SLUGS`) with real company identifiers. Find these by visiting
`boards.greenhouse.io/<company>` or `jobs.lever.co/<company>` for companies
you're targeting (Saviynt, SailPoint, CyberArk, etc. — check if they use
these ATS platforms first).

Add company career page URLs to `config.py` -> `CAREER_PAGES`.

### 4. Test locally
```bash
python main.py --sources api      # test Greenhouse/Lever/career pages
python main.py --sources scrape   # test LinkedIn/Naukri (run from your PC)
```
You should get a Telegram message (or console printout if Telegram isn't
configured yet).

### 5. Automate the API sources with GitHub Actions (free, cloud, always-on)
1. Push this folder to a new **private** GitHub repo.
2. Repo Settings -> Secrets and variables -> Actions -> add:
   - `TELEGRAM_BOT_TOKEN`
   - `TELEGRAM_CHAT_ID`
3. The workflow in `.github/workflows/daily-job-search.yml` runs daily at
   8:30 AM IST automatically. You can also trigger it manually from the
   Actions tab ("Run workflow").

### 6. Automate the scraping sources locally (LinkedIn + Naukri)
These need to run from your own machine/IP, on a schedule:

**Windows (Task Scheduler):**
1. Open Task Scheduler -> Create Basic Task.
2. Trigger: Daily, pick a time.
3. Action: Start a program -> `python.exe`, arguments:
   `C:\path\to\job-hunter\main.py --sources scrape`

**Linux/Mac (cron):**
```bash
crontab -e
# Add this line (runs daily at 9 AM):
0 9 * * * cd /path/to/job-hunter && /usr/bin/python3 main.py --sources scrape >> log.txt 2>&1
```

Your PC needs to be on and connected at that time for this to fire.

## Tuning fit scores
Edit `config.py`:
- `SKILLS` — your keyword list, weighted 50% of the score
- `HARD_BLOCKER_KEYWORDS` — auto-flag postings you shouldn't waste time on
- `EXCLUDE_TITLE_KEYWORDS` — filter out irrelevant titles entirely
- `MIN_FIT_SCORE_TO_NOTIFY` — raise this if you're getting too many low-quality alerts

## Known limitations (be realistic about this)
- LinkedIn/Naukri scrapers WILL break when those sites change their HTML —
  that's expected maintenance, not a bug in the code.
- Naukri renders many listings via JavaScript; the current scraper only
  catches what's in the initial HTML. If results are consistently empty,
  the upgrade path is Selenium or Playwright (headless browser) instead
  of plain `requests` — more setup, more reliable.
- This is rule-based scoring, not LLM-based — it won't catch nuance the
  way Claude would (e.g. "governance-heavy IAM role dressed up with a
  cloud buzzword in the title"). You can layer Claude API scoring on top
  of the top 10-15 daily matches cheaply if you want that extra judgment.
- Respect each platform's Terms of Service and use reasonable request
  frequency — this is meant for personal job search, not resale or
  high-volume use.
