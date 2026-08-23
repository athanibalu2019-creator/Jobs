"""
notifier.py — Sends the daily shortlist to you via Telegram (free).

SETUP (one-time, ~5 minutes):
1. In Telegram, message @BotFather -> /newbot -> follow prompts.
   You'll get a BOT TOKEN like "123456:ABC-DEF...".
2. Message your new bot anything (e.g. "hi") so it can message you back.
3. Visit: https://api.telegram.org/bot<YOUR_TOKEN>/getUpdates
   Find "chat":{"id": <NUMBER>} in the JSON — that's your CHAT_ID.
4. Set these as environment variables (or GitHub Secrets):
   TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID
"""
import os
import requests

BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID")


def send_telegram_message(text: str):
    if not BOT_TOKEN or not CHAT_ID:
        print("[notifier] TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID not set — skipping send.")
        print(text)
        return
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    # Telegram messages cap at 4096 chars — chunk if needed.
    for i in range(0, len(text), 4000):
        chunk = text[i:i + 4000]
        try:
            requests.post(url, data={"chat_id": CHAT_ID, "text": chunk, "parse_mode": "HTML"}, timeout=10)
        except Exception as e:
            print(f"[notifier] failed to send: {e}")


def format_shortlist(jobs: list) -> str:
    if not jobs:
        return "No new matching jobs today."
    jobs_sorted = sorted(jobs, key=lambda j: j["fit_score"], reverse=True)
    lines = [f"<b>Daily Job Shortlist — {len(jobs_sorted)} new matches</b>\n"]
    for j in jobs_sorted:
        lines.append(f"\n<b>{j['title']}</b> — {j['company']}")
        lines.append(f"Score: {j['fit_score']}/100 | {j.get('location','')}")
        if j.get("blockers"):
            lines.append(f"⚠️ Blockers: {', '.join(j['blockers'])}")
        if j.get("gaps"):
            lines.append(f"Gaps: {', '.join(j['gaps'])}")
        lines.append(j["url"])
    return "\n".join(lines)
