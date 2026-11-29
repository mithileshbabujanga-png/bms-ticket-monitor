New Chat
do you have access to my project
https://github.com/mithileshbabujanga-png/bms-ticket-monitor/blob/main/main.py

I have recently implemented a fix from then alerts are getting more even though there is no new show added or no changes

couple of alerts for your reference which im getting in my telegram bot
[29-11-2026 17:05] Avengers Doomsday Notifier: 🚨 BOOK NOW! Avengers Avengers: Doomsday (English  •  MS-Infinity Vsn 3d)
2× 📅 New date

📅 NEW DATE OPENED: 18 Dec 2026
   📍 Prasads Multiplex: Hyderabad (1 showtime(s))
      08:00 AM · Infinity Vision 3D/PCX Screen
      👉 https://in.bookmyshow.com/cinemas/hyderabad/prasads-multiplex-hyderabad/buytickets/PRHN/20261218
   📍 ALLU Cinemas: Kokapet (2 showtime(s))
      10:00 AM · LASER 4K ATMOS
      11:00 PM · LASER 4K ATMOS
      👉 https://in.bookmyshow.com/cinemas/hyderabad/allu-cinemas-kokapet/buytickets/ALUC/20261218

📅 NEW DATE OPENED: 21 Dec 2026
   📍 Prasads Multiplex: Hyderabad (1 showtime(s))
      08:00 AM · Infinity Vision 3D/PCX Screen
      👉 https://in.bookmyshow.com/cinemas/hyderabad/prasads-multiplex-hyderabad/buytickets/PRHN/20261221
   📍 ALLU Cinemas: Kokapet (1 showtime(s))
      10:00 AM · LASER 4K ATMOS
      👉 https://in.bookmyshow.com/cinemas/hyderabad/allu-cinemas-kokapet/buytickets/ALUC/20261221

🎟️ All theatres (master link):
https://in.bookmyshow.com/movies/hyderabad/avengers-doomsday/buytickets/ET00526306

🕒 Checked: 29 Nov 2026, 11:35 AM
[29-11-2026 17:06] Avengers Doomsday Notifier: 🚨 BOOK NOW! Avengers Avengers: Doomsday (English  •  MS-Infinity Vsn 3d)
3× 📅 New date

📅 NEW DATE OPENED: 19 Dec 2026
   📍 Prasads Multiplex: Hyderabad (1 showtime(s))
      08:00 AM · Infinity Vision 3D/PCX Screen
      👉 https://in.bookmyshow.com/cinemas/hyderabad/prasads-multiplex-hyderabad/buytickets/PRHN/20261219
   📍 ALLU Cinemas: Kokapet (2 showtime(s))
      10:00 AM · LASER 4K ATMOS
      11:00 PM · LASER 4K ATMOS
      👉 https://in.bookmyshow.com/cinemas/hyderabad/allu-cinemas-kokapet/buytickets/ALUC/20261219

📅 NEW DATE OPENED: 20 Dec 2026
   📍 Prasads Multiplex: Hyderabad (1 showtime(s))
      08:00 AM · Infinity Vision 3D/PCX Screen
      👉 https://in.bookmyshow.com/cinemas/hyderabad/prasads-multiplex-hyderabad/buytickets/PRHN/20261220
   📍 ALLU Cinemas: Kokapet (2 showtime(s))
      10:00 AM · LASER 4K ATMOS
      11:00 PM · LASER 4K ATMOS
      👉 https://in.bookmyshow.com/cinemas/hyderabad/allu-cinemas-kokapet/buytickets/ALUC/20261220

📅 NEW DATE OPENED: 22 Dec 2026
   📍 Prasads Multiplex: Hyderabad (1 showtime(s))
      08:00 AM · Infinity Vision 3D/PCX Screen
      👉 https://in.bookmyshow.com/cinemas/hyderabad/prasads-multiplex-hyderabad/buytickets/PRHN/20261222
   📍 ALLU Cinemas: Kokapet (1 showtime(s))
      10:00 AM · LASER 4K ATMOS
      👉 https://in.bookmyshow.com/cinemas/hyderabad/allu-cinemas-kokapet/buytickets/ALUC/20261222

🎟️ All theatres (master link):
https://in.bookmyshow.com/movies/hyderabad/avengers-doomsday/buytickets/ET00526306

🕒 Checked: 29 Nov 2026, 11:36 AM Show full message

Thought Process
I'll take a look at your project. Let me fetch the code from GitHub and analyze why you're getting duplicate/increased alerts after your recent fix.

The WebFetch didn't return the code. Let me download it directly.

Found the recent fix (commit 760ce6d, committed at 17:05 — same moment as your first alert). Now let me confirm the root cause by checking how the state file's dates evolved across recent runs.

Confirmed the root cause. Let me show you the smoking gun before I patch it.

What's happening
I traced your bms_state_avengers.json across the last few runs. The dates dict is flickering wildly run-to-run, even though BMS hasn't actually changed anything:

Commit (UTC)
shows
dates tracked
709b4ca 11:24	34	17,18,19,20,21,22,23
23b2c8a 11:31	16	17,22,23 ← 18,19,20,21 vanished
a151095 11:35	18	17,18,21 ← 19,20,22,23 vanished
38801cf 11:36	28	17,18,19,20,22 ← 21,23 vanished
c4a7039 11:40	23	17,18,19,21 ← 20,22,23 vanished

Now map that to your two alerts (11:35 AM IST = 17:05 UTC, 11:36 AM IST = 17:06 UTC):

17:05 alert ran at the a151095 commit. Previous state (23b2c8a) had dropped dates 18 and 21. When they reappeared, detect_changes saw old_status is None → fired NEW DATE OPENED: 18 Dec and 21 Dec. Exactly your alert.
17:06 alert ran at 38801cf. Previous state (a151095) was missing 19, 20, 22. They reappeared → fired 19, 20, 22 Dec. Exactly your alert.
Why the state flickers
BookMyShow's API is flaky under anti-bot throttling — your two-step fetch (warmup + API) sometimes returns None for individual dates or returns a 200 with partial showtimeWidgets (note the show count bouncing 34→16→18→28→23). Your code only bails out when everything fails:

python
if fetch_failed and not all_shows and not all_dates:   # main.py:1165
    return
So a partial failure still calls save_state(new_state) with the missing dates/shows. Next run they reappear → set(new_shows) - set(old_shows) and old_status is None treat them as brand new → false alerts.

Why your recent fix (commit 760ce6d, 17:05) made it feel worse
The fix itself is fine, but it amplified the visibility of this pre-existing flakiness:

NEW DATE alerts now list every venue + every showtime + direct links (much bigger/noisier per false alert).
It added the 🎟️ NEW SHOW + SEATS AVAILABLE high-urgency category, so reappearing shows with non-sold-out status now blast a 🚨 BOOK NOW! banner.
The suppression you added (newly_opened_dates) only silences show alerts on dates that fire as new — it doesn't stop the false date alert itself.

The fix
Stop letting the state shrink on flaky fetches: carry forward last-known-good entries for anything missing this run. Let me patch it.

Now wire the merge into main() so it runs before detect_changes:

Let me prove the fix works by simulating your exact flicker scenario with the real detect_changes / merge_preserved_state functions:

The replay reproduces your exact alert pattern (run 2 → 2 false alerts for 18 & 21; run 3 → 3 false alerts for 19, 20 & 22 — matching your 17:05 and 17:06 Telegram alerts), and the merge fix drives all of them to 0 while still alerting correctly when a genuinely new date (25 Dec) opens.

Yes — I cloned your repo and found the bug
Root cause: BookMyShow's API is flaky under anti-bot throttling, so each run fetches a partial snapshot (your show count bounces 34→16→18→28→23 across runs). Your code only bails when everything fails (main.py:1165), so a partial failure still calls save_state() with the missing dates/shows. Next run they reappear → detect_changes sees old_status is None → fires NEW DATE OPENED for dates that were already known.

I proved this by replaying your actual bms_state_avengers.json flicker through the real detect_changes: it reproduced your exact alert pattern (2 false alerts for 18 & 21, then 3 for 19, 20 & 22).

Why your recent fix (commit 760ce6d) made it feel worse: the fix itself is sound, but it (a) made each NEW DATE alert list every venue + showtime + direct link, and (b) added the 🎟️ NEW SHOW + SEATS AVAILABLE high-urgency category with a 🚨 BOOK NOW! banner. So the pre-existing flakiness got much louder and more visible. Your newly_opened_dates suppression only silences show alerts on falsely-"new" dates — it can't stop the false date alert itself.

The fix
I added one function, merge_preserved_state(), and one call before detect_changes. It carries forward last-known-good entries for anything the current (flaky) fetch missed, so the state becomes a stable union over time and only genuinely new dates/shows trigger alerts.

Verified with the simulation above:

Without the fix: 6 false NEW DATE alerts over 4 flaky runs (matches your storm).
With the fix: 0 false alerts over the same 4 flaky runs.
A genuinely new date (25 Dec) still alerts correctly. ✓
Patched file (drop-in replacement, compiles clean): main.py

Two things to know after you deploy it
One residual burst is possible. Your currently committed state (c4a7039) is already missing dates 20, 22, 23. The first run after deploying may emit one alert for those as they reappear — then the merge kicks in and it's stable forever after. To skip even that one burst, reseed the baseline once: delete bms_state_avengers.json (and bms_state_dune.json) and let the next run store a fresh full baseline (it just sends the silent "✅ LIVE" confirmation, no alerts).
Optional hardening if the flakiness itself bothers you: the per-date fetch loop has no retry. Adding 1–2 retries with a short backoff on fetch_bms returning None would reduce how often the merge has to fall back to preserved state. The merge fix is sufficient on its own, though — false alerts stop regardless of how flaky BMS gets.
Test script (so you can re-run the proof yourself): test_merge_fix.py

Generated files
2
File
main.cpython-312
· pyc
Python
main
· py
thanks for identifying the bug,
what should i do now..? with your newly generated files

some samples each and every run im getting alert
🚨 BOOK NOW! Dune Dune: Part Three (English  •  2D)
1× 🔓 Theatre unblocked · 6× 📅 New date

🔓 THEATRE UNBLOCKED: Prasads Multiplex: Hyderabad — now selling tickets (8 show(s))
   05:45 PM · PCX Screen · 16 Dec 2026
   08:20 PM · PCX Screen · 17 Dec 2026
   11:05 AM · PCX Screen · 18 Dec 2026
   ...and 5 more

   👉 https://in.bookmyshow.com/cinemas/hyderabad/prasads-multiplex-hyderabad/buytickets/PRHN/20261216

📅 NEW DATE OPENED: 17 Dec 2026
   📍 Prasads Multiplex: Hyderabad (1 showtime(s))
      08:20 PM · PCX Screen
      👉 https://in.bookmyshow.com/cinemas/hyderabad/prasads-multiplex-hyderabad/buytickets/PRHN/20261217

📅 NEW DATE OPENED: 18 Dec 2026
   📍 Prasads Multiplex: Hyderabad (2 showtime(s))
      11:05 AM · PCX Screen
      05:20 PM · PCX Screen
      👉 https://in.bookmyshow.com/cinemas/hyderabad/prasads-multiplex-hyderabad/buytickets/PRHN/20261218

📅 NEW DATE OPENED: 19 Dec 2026
   📍 Prasads Multiplex: Hyderabad (1 showtime(s))
      11:05 AM · PCX Screen
      👉 https://in.bookmyshow.com/cinemas/hyderabad/prasads-multiplex-hyderabad/buytickets/PRHN/20261219

📅 NEW DATE OPENED: 20 Dec 2026
   📍 Prasads Multiplex: Hyderabad (1 showtime(s))
      11:05 AM · PCX Screen
      👉 https://in.bookmyshow.com/cinemas/hyderabad/prasads-multiplex-hyderabad/buytickets/PRHN/20261220

📅 NEW DATE OPENED: 21 Dec 2026
   📍 Prasads Multiplex: Hyderabad (1 showtime(s))
      11:05 AM · PCX Screen
      👉 https://in.bookmyshow.com/cinemas/hyderabad/prasads-multiplex-hyderabad/buytickets/PRHN/20261221

📅 NEW DATE OPENED: 23 Dec 2026
   📍 Prasads Multiplex: Hyderabad (1 showtime(s))
      11:05 AM · PCX Screen
      👉 https://in.bookmyshow.com/cinemas/hyderabad/prasads-multiplex-hyderabad/buytickets/PRHN/20261223

🎟️ All theatres (master link):
https://in.bookmyshow.com/movies/hyderabad/dune-part-three/buytickets/ET00491771

🕒 Checked: 29 Nov 2026, 11:42 AM

BookMyShow (https://in.bookmyshow.com/cinemas/hyderabad/prasads-multiplex-hyderabad/buytickets/PRHN/20261216)
Prasads Multiplex: Hyderabad | Movie Showtimes & Ticket Booking Near You in Hyderabad - BookMyShow
Check out movie ticket rates and show timings at Prasads Multiplex: Hyderabad. Book tickets online for latest movies near you in Hyderabad on BookMyShow. Show full message

Thought Process
Good — the Dune alerts confirm the same root cause (every run re-firing "NEW DATE" for 17/18/19/20/21/23 Dec). Here's exactly what to do, in order.

Step 1 — Replace main.py in your repo
You have the patched file at main.py. Pick whichever is easiest:

Option A: locally with git (recommended)

bash
git clone https://github.com/mithileshbabujanga-png/bms-ticket-monitor.git
cd bms-ticket-monitor
# overwrite main.py with the patched version you downloaded
# (save the downloaded file over main.py)
git add main.py
git commit -m "fix: preserve state across flaky BMS fetches to stop false NEW DATE / THEATRE UNBLOCKED alerts"
git push
Option B: GitHub web UI

Open https://github.com/mithileshbabujanga-png/bms-ticket-monitor/blob/main/main.py
Click the pencil icon (Edit).
Select all (Ctrl/Cmd-A), delete.
Open my patched main.py, copy its full contents, paste into the editor.
Commit directly to main.
GitHub Actions runs every 5 minutes on */5 cron, so the next run after your push will use the patched code automatically — no workflow change needed.

Step 2 — Clear the stale baseline (important)
Your currently committed state files are already in the bad shrunk state from the flicker (Dune's bms_state_dune.json is missing dates that will reappear next run, and Avengers' is too). If you skip this, you'll get one final burst on the first patched run before the merge kicks in.

Clear both state files in one commit:

bash
# in your repo root, after pushing the main.py fix
echo '{"shows":{},"dates":{},"venues":{}}' > bms_state_avengers.json
echo '{"shows":{},"dates":{},"venues":{}}' > bms_state_dune.json
git add bms_state_avengers.json bms_state_dune.json
git commit -m "chore(state): reset baseline after merge fix"
git push
Or do it via the GitHub web UI: open each file, edit, replace contents with {"shows":{},"dates":{},"venues":{}}, commit.

The next GitHub Actions run will treat this empty state as a fresh baseline — main.py prints First run — baseline stored, no changes to report yet. and sends one silent ✅ BMS Notifier is LIVE message per movie (no sound). From then on, only genuinely new dates / shows / status changes will alert you.

Step 3 — Verify
Open the Actions tab: https://github.com/mithileshbabujanga-png/bms-ticket-monitor/actions
Wait for the next scheduled run (within 5 minutes) or click "Run workflow" manually.
In the run logs you should see, for each movie:
First run — baseline stored, no changes to report yet.
Telegram sent to chat ... (silent) — that's the LIVE confirmation, not an alert.
The state files will get auto-committed back with the full date list. Subsequent runs should print No changes since last check.
If a run still prints NEW DATE OPENED for dates that were already open, the merge didn't take effect — check that your pushed main.py contains the merge_preserved_state function (search the file for it). If the LIVE message arrives but you then get a real-looking alert a few runs later for dates that didn't actually just open on BMS, send me that alert and I'll dig deeper — but the simulation already shows this scenario produces zero false alerts.

Summary
The patched main.py is the only code change. Drop it in, push.
Reset both bms_state_*.json to {"shows":{},"dates":{},"venues":{}} once, so the first patched run starts from a clean baseline instead of the corrupted shrunk state.
Nothing else (workflow, secrets, env vars) needs to change.
The test script test_merge_fix.py is just for your reference — you don't need to deploy it. It proves the fix reproduces and resolves your exact alert pattern if you ever want to re-verify.
Send a Message


Connect IM

GLM-5.2
Max

"""
BMS Ticket Checker — Telegram + Email notifier for Avengers: Doomsday.
Cloud mode for GitHub Actions. Runs once, checks configured movie, alerts on changes.
State is persisted via commit-back to the repo (no artifact expiry).

Configure via environment variables:
  BMS_URL              - BookMyShow buytickets URL (required)
  BMS_DATES            - comma-separated YYYYMMDD (optional, auto-detect if empty)
  BMS_THEATRE          - substring filter, comma-separated (optional)
  BMS_TIME             - morning,afternoon,evening,night (optional)
  TELEGRAM_BOT_TOKEN   - from @BotFather (required for Telegram)
  TELEGRAM_CHAT_ID     - your chat id (required for Telegram)
  RESEND_API_KEY       - optional, for email
  RESEND_FROM_EMAIL    - optional
  RESEND_TO_EMAIL      - optional
"""
import os
import re
import sys
import json
from html import escape
from datetime import datetime
from dataclasses import dataclass, field
from urllib.parse import urlparse
import requests

# ──────────────────────────────────────────────────────────────────────
# CONFIGURATION
# ──────────────────────────────────────────────────────────────────────
CONFIG = {
    "url": os.getenv(
        "BMS_URL",
        "https://in.bookmyshow.com/movies/hyderabad/avengers-doomsday/buytickets/ET00526306",
    ),
    "dates": os.getenv("BMS_DATES", ""),
    "theatre": os.getenv("BMS_THEATRE", ""),
    "time_period": os.getenv("BMS_TIME", ""),
    "format": os.getenv("BMS_FORMAT", ""),  # e.g. "DOLBY CINEMA,IMAX"
    # Per-theatre format rules: "theatre_substr:format_substr,theatre_substr:format_substr"
    # e.g. "Prasads:PCX,AMB:*,Allu:*"
    # A show passes if it matches ANY group. "*" means any format.
    # When set, takes precedence over BMS_THEATRE + BMS_FORMAT.
    "filter_groups": os.getenv("BMS_FILTER_GROUPS", ""),
    "movie_label": os.getenv("BMS_MOVIE_LABEL", ""),  # optional display label
}

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")

# Pushover (https://pushover.net) — dedicated push notifications with
# EMERGENCY priority that repeats every N seconds until acknowledged.
# Great for smartwatch vibration + bypassing Do Not Disturb.
PUSHOVER_TOKEN = os.getenv("PUSHOVER_TOKEN", "")    # Application API token
PUSHOVER_USER = os.getenv("PUSHOVER_USER", "")      # Your user key (or group key)
# Optional: customize the emergency retry/expire values. Defaults follow
# Pushover's min/max recommendations.
PUSHOVER_EMERGENCY_RETRY = int(os.getenv("PUSHOVER_EMERGENCY_RETRY", "120"))   # seconds between retries
PUSHOVER_EMERGENCY_EXPIRE = int(os.getenv("PUSHOVER_EMERGENCY_EXPIRE", "3600"))  # seconds until stop retrying

RESEND_API_KEY = os.getenv("RESEND_API_KEY", "")
RESEND_TO_EMAIL = os.getenv("RESEND_TO_EMAIL", "")
RESEND_FROM_EMAIL = os.getenv("RESEND_FROM_EMAIL", "onboarding@resend.dev")

# Allow per-movie state files (needed for matrix workflow).
STATE_FILE = os.getenv("BMS_STATE_FILE", "bms_state.json")

# ──────────────────────────────────────────────────────────────────────
# CONSTANTS
# ──────────────────────────────────────────────────────────────────────
AVAIL_STATUS_MAP = {
    "0": ("SOLD OUT",     "🔴"),
    "1": ("ALMOST FULL",  "🟡"),
    "2": ("FILLING FAST", "🟠"),
    "3": ("AVAILABLE",    "🟢"),
}
DATE_STYLE_MAP = {
    "date-selected": "BOOKABLE",
    "date-disabled": "NOT_OPEN",
    "date-default":  "AVAILABLE",
}
TIME_PERIODS = {
    "morning":   (600, 1200),
    "afternoon": (1200, 1600),
    "evening":   (1600, 1900),
    "night":     (1900, 2400),
}
REGION_MAP = {
    "chennai":    ("CHEN",   "chennai",    "13.056", "80.206", "tf3"),
    "mumbai":     ("MUMBAI", "mumbai",     "19.076", "72.878", "te7"),
    "delhi-ncr":  ("NCR",    "delhi-ncr",  "28.613", "77.209", "ttn"),
    "delhi":      ("NCR",    "delhi-ncr",  "28.613", "77.209", "ttn"),
    "bengaluru":  ("BANG",   "bengaluru",  "12.972", "77.594", "tdr"),
    "bangalore":  ("BANG",   "bengaluru",  "12.972", "77.594", "tdr"),
    "hyderabad":  ("HYD",    "hyderabad",  "17.385", "78.487", "tep"),
    "kolkata":    ("KOLK",   "kolkata",    "22.573", "88.364", "tun"),
    "pune":       ("PUNE",   "pune",       "18.520", "73.856", "te2"),
    "kochi":      ("KOCH",   "kochi",      "9.932",  "76.267", "t9z"),
}

# ──────────────────────────────────────────────────────────────────────
# DATA
# ──────────────────────────────────────────────────────────────────────
@dataclass
class CatInfo:
    name: str
    price: str
    status: str

@dataclass
class ShowInfo:
    venue_code: str
    venue_name: str
    session_id: str
    date_code: str
    time: str
    time_code: str
    screen_attr: str
    categories: list = field(default_factory=list)

@dataclass
class DateInfo:
    date_code: str
    status: str

# ──────────────────────────────────────────────────────────────────────
# URL PARSER + REGION RESOLVER
# ──────────────────────────────────────────────────────────────────────
def parse_bms_url(url):
    path = urlparse(url).path.strip("/")
    parts = path.split("/")
    result = {"event_code": None, "date_code": None, "region_slug": None}
    for p in parts:
        if re.match(r"^ET\d{8,}$", p):
            result["event_code"] = p
        elif re.match(r"^\d{8}$", p):
            result["date_code"] = p
    if "movies" in parts:
        idx = parts.index("movies")
        if idx + 1 < len(parts):
            result["region_slug"] = parts[idx + 1]
    return result

def resolve_region(slug):
    key = (slug or "").lower().strip()
    if key in REGION_MAP:
        return REGION_MAP[key]
    return (key.upper()[:6], key, "0", "0", "")

def booking_deep_link(url):
    """Strip query string and any date path segment so the link lands
    on the movie's main booking page (where dates auto-load)."""
    parsed = urlparse(url)
    return f"{parsed.scheme}://{parsed.netloc}{parsed.path.split('/buytickets')[0] + '/buytickets/' + parse_bms_url(url)['event_code']}"

def slugify(name):
    """Convert a venue name to a URL-safe slug.
    e.g. 'AMB Cinemas: Gachibowli' → 'amb-cinemas-gachibowli'
         'Prasads Multiplex: Hyderabad' → 'prasads-multiplex-hyderabad'
    """
    slug = (name or "").lower()
    slug = re.sub(r'[^a-z0-9]+', '-', slug)
    slug = slug.strip('-')
    return slug or "cinema"

def format_date(date_code):
    """Convert YYYYMMDD to '21 Dec 2026' format for human-readable display."""
    if not date_code or len(date_code) != 8:
        return date_code or "Unknown date"
    try:
        dt = datetime.strptime(date_code, "%Y%m%d")
        return dt.strftime("%d %b %Y")
    except ValueError:
        return date_code

def cinema_url(venue_code, venue_name, date_code, region_slug):
    """Generate a direct BMS cinema booking URL for a specific venue + date.
    Format: https://in.bookmyshow.com/cinemas/<region_slug>/<cinema_slug>/buytickets/<venue_code>/<date_code>

    Example: https://in.bookmyshow.com/cinemas/hyderabad/amb-cinemas-gachibowli/buytickets/AMBH/20261221

    This takes the user directly to the seat-selection page for that
    specific cinema on that specific date — saves several taps vs the
    master movie URL.
    """
    if not venue_code or not date_code:
        return None
    cinema_slug = slugify(venue_name)
    return f"https://in.bookmyshow.com/cinemas/{region_slug}/{cinema_slug}/buytickets/{venue_code}/{date_code}"

# ──────────────────────────────────────────────────────────────────────
# BMS API
# ──────────────────────────────────────────────────────────────────────
API_URL = (
    "https://in.bookmyshow.com/api/movies-data/v4/"
    "showtimes-by-event/primary-dynamic"
)

# A pool of recent Chrome User-Agents. Rotating helps avoid trivial
# fingerprint blocks. All are realistic desktop Chrome on common OSes.
USER_AGENTS = [
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/131.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/131.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/131.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/130.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/130.0.0.0 Safari/537.36",
]

def _pick_user_agent():
    """Pick a deterministic-ish UA per run (based on minute of day)."""
    idx = datetime.now().minute % len(USER_AGENTS)
    return USER_AGENTS[idx]

def fetch_bms(event_code, date_code, region_code, region_slug,
              lat, lon, geohash):
    """Two-step fetch:
    1. GET the movie page HTML to warm up session cookies (BMS sets
       several anti-bot cookies on first page load).
    2. Call the showtimes API with the same session + cookies.
    Also sends more complete browser headers (sec-fetch-*, etc.).
    """
    ua = _pick_user_agent()
    page_url = (
        f"https://in.bookmyshow.com/movies/"
        f"{region_slug}/buytickets/{event_code}/"
    )

    session = requests.Session()

    # Step 1: warm-up GET to acquire cookies
    warmup_headers = {
        "User-Agent": ua,
        "Accept": (
            "text/html,application/xhtml+xml,application/xml;q=0.9,"
            "image/avif,image/webp,image/apng,*/*;q=0.8,"
            "application/signed-exchange;v=b3;q=0.7"
        ),
        "Accept-Language": "en-US,en;q=0.9",
        "Accept-Encoding": "gzip, deflate, br, zstd",
        "Cache-Control": "no-cache",
        "Pragma": "no-cache",
        "sec-ch-ua": '"Chromium";v="131", "Not_A Brand";v="24", "Google Chrome";v="131"',
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": '"macOS"',
        "sec-fetch-dest": "document",
        "sec-fetch-mode": "navigate",
        "sec-fetch-site": "none",
        "sec-fetch-user": "?1",
        "upgrade-insecure-requests": "1",
    }
    try:
        warmup = session.get(page_url, headers=warmup_headers, timeout=15)
        print(f"  warmup: HTTP {warmup.status_code} "
              f"({len(session.cookies)} cookies)")
    except requests.RequestException as e:
        print(f"  warmup failed: {e}")
        # Continue anyway — sometimes API works without warmup

    # Step 2: API call with warmed session
    api_headers = {
        "User-Agent": ua,
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "en-US,en;q=0.9",
        "Accept-Encoding": "gzip, deflate, br, zstd",
        "Referer": page_url,
        "sec-ch-ua": '"Chromium";v="131", "Not_A Brand";v="24", "Google Chrome";v="131"',
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": '"macOS"',
        "sec-fetch-dest": "empty",
        "sec-fetch-mode": "cors",
        "sec-fetch-site": "same-origin",
        "x-app-code": "WEB",
        "x-region-code": region_code,
        "x-region-slug": region_slug,
        "x-geohash": geohash,
        "x-latitude": lat,
        "x-longitude": lon,
        "x-location-selection": "manual",
        "x-lsid": "",
        "origin": "https://in.bookmyshow.com",
    }
    params = {
        "eventCode": event_code,
        "dateCode": date_code or "",
        "isDesktop": "true",
        "regionCode": region_code,
        "xLocationShared": "false",
        "memberId": "", "lsId": "", "subCode": "",
        "lat": lat, "lon": lon,
    }
    try:
        resp = session.get(API_URL, headers=api_headers,
                           params=params, timeout=15)
        if resp.status_code == 200:
            return resp.json()
        body_preview = resp.text[:200] if resp.text else "(empty)"
        print(f"  HTTP {resp.status_code}: {body_preview}")
    except requests.RequestException as e:
        print(f"  Request failed: {e}")
    return None

# ──────────────────────────────────────────────────────────────────────
# PARSERS
# ──────────────────────────────────────────────────────────────────────
def parse_movie_info(data):
    info = {"name": "Unknown Movie", "language": ""}
    for w in data.get("data", {}).get("topStickyWidgets", []):
        if w.get("type") == "horizontal-text-list":
            for item in w.get("data", []):
                for row in item.get("leftText", {}).get("data", []):
                    for c in row.get("components", []):
                        if "•" in c.get("text", ""):
                            info["language"] = c["text"].strip()
    bs = data.get("data", {}).get("bottomSheetData", {})
    for w in bs.get("format-selector", {}).get("widgets", []):
        if w.get("type") == "vertical-text-list":
            for d in w.get("data", []):
                if d.get("styleId") == "bottomsheet-subtitle":
                    info["name"] = d.get("text", info["name"])
    return info

def parse_dates(data):
    dates = []
    for w in data.get("data", {}).get("topStickyWidgets", []):
        if w.get("type") != "horizontal-block-list":
            continue
        for item in w.get("data", []):
            texts = item.get("data", [])
            if len(texts) >= 3:
                style = item.get("styleId", "")
                dates.append(DateInfo(
                    date_code=item.get("id", ""),
                    status=DATE_STYLE_MAP.get(style, "UNKNOWN"),
                ))
    return dates

def parse_shows(data):
    shows = []
    for w in data.get("data", {}).get("showtimeWidgets", []):
        if w.get("type") != "groupList":
            continue
        for g in w.get("data", []):
            if g.get("type") != "venueGroup":
                continue
            for card in g.get("data", []):
                if card.get("type") != "venue-card":
                    continue
                addl = card.get("additionalData", {})
                vname = addl.get("venueName", "Unknown")
                vcode = addl.get("venueCode", "")
                for st in card.get("showtimes", []):
                    sa = st.get("additionalData", {})
                    date_code = str(
                        sa.get("showDateCode", "")
                        or sa.get("dateCode", "")
                    ).strip()
                    if not date_code and re.match(
                        r"^\d{8}", sa.get("cutOffDateTime", "")):
                        date_code = sa["cutOffDateTime"][:8]
                    show = ShowInfo(
                        venue_code=vcode,
                        venue_name=vname,
                        session_id=sa.get("sessionId", ""),
                        date_code=date_code,
                        time=st.get("title", ""),
                        time_code=sa.get("showTimeCode", ""),
                        screen_attr=(st.get("screenAttr", "")
                                     or sa.get("attributes", "")),
                    )
                    for cat in sa.get("categories", []):
                        ca = str(cat.get("availStatus", ""))
                        show.categories.append(CatInfo(
                            name=cat.get("priceDesc", ""),
                            price=cat.get("curPrice", "0"),
                            status=ca,
                        ))
                    shows.append(show)
    return shows

# ──────────────────────────────────────────────────────────────────────
# FILTERING
# ──────────────────────────────────────────────────────────────────────
def parse_filter_groups(spec):
    """Parse 'theatre:format,theatre:format,...' into a list of
    (theatre_substr, format_substr) tuples. Returns empty list if spec
    is empty or invalid. '*' as format means any format.
    """
    if not spec or not spec.strip():
        return []
    groups = []
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if ":" in part:
            t, f = part.split(":", 1)
            t = t.strip()
            f = f.strip()
            if t:
                groups.append((t.lower(), f.lower() if f else "*"))
        else:
            # No colon — treat as theatre-only filter, any format
            groups.append((part.lower(), "*"))
    return groups

def show_matches_group(show, theatre_substr, format_substr):
    """Returns True if show's venue_name contains theatre_substr AND
    (format_substr is '*' OR show's screen_attr/categories contain it)."""
    if theatre_substr not in show.venue_name.lower():
        return False
    if format_substr == "*":
        return True
    haystack_parts = [show.screen_attr.lower()]
    for c in show.categories:
        haystack_parts.append(c.name.lower())
    haystack = " | ".join(haystack_parts)
    return format_substr in haystack

def filter_shows(shows, theatre_filter, time_periods, date_codes, format_filter="", filter_groups=None):
    """Apply filters. If filter_groups is non-empty, it takes precedence
    over theatre_filter + format_filter (per-theatre format rules).
    Time and date filters are always applied regardless.
    """
    result = []
    periods = [p.strip().lower() for p in time_periods.split(",")
               if p.strip()] if time_periods else []
    dates_set = set(d.strip() for d in date_codes.split(",")
                    if d.strip()) if date_codes else set()
    groups = filter_groups or []
    # Legacy single-filter fallback (only used when no filter_groups)
    kws = [k.strip().lower() for k in theatre_filter.split(",")
           if k.strip()] if theatre_filter else []
    fmts = [f.strip().lower() for f in format_filter.split(",")
            if f.strip()] if format_filter else []

    for s in shows:
        # Date filter (always applies)
        if dates_set and s.date_code and s.date_code not in dates_set:
            continue
        # Time period filter (always applies)
        if periods:
            try:
                tc = int(s.time_code)
            except ValueError:
                tc = 0
            matched = False
            for p in periods:
                if p in TIME_PERIODS:
                    lo, hi = TIME_PERIODS[p]
                    if lo <= tc < hi:
                        matched = True
                        break
            if not matched:
                continue
        # Theatre + format filter — two modes
        if groups:
            # Per-theatre format rules: must match ANY group
            if not any(show_matches_group(s, t, f) for t, f in groups):
                continue
        else:
            # Legacy AND-logic: theatre substring OR (if no theatre set, any), then format substring
            if kws:
                name_lower = s.venue_name.lower()
                if not any(k in name_lower for k in kws):
                    continue
            if fmts:
                haystack_parts = [s.screen_attr.lower()]
                for c in s.categories:
                    haystack_parts.append(c.name.lower())
                haystack = " | ".join(haystack_parts)
                if not any(f in haystack for f in fmts):
                    continue
        result.append(s)
    return result

# ──────────────────────────────────────────────────────────────────────
# STATE (for change detection between runs)
# ──────────────────────────────────────────────────────────────────────
def load_state():
    try:
        with open(STATE_FILE) as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}

def save_state(state):
    with open(STATE_FILE, "w") as f:
        json.dump(state, f, indent=2)

def build_state(shows, dates):
    show_state = {}
    venue_state = {}  # Per-venue aggregate, used for "theatre unblocked" alerts
    for s in shows:
        # Show-level state (existing) — now includes venue_code + screen_attr
        # so we can generate per-venue cinema URLs in detect_changes().
        for c in s.categories:
            key = f"{s.venue_code}|{s.session_id}|{s.date_code}|{c.name}"
            show_state[key] = {
                "venue": s.venue_name,
                "venue_code": s.venue_code,
                "time": s.time,
                "date": s.date_code,
                "cat": c.name,
                "price": c.price,
                "status": c.status,
                "screen_attr": s.screen_attr,
            }
        # Venue-level aggregate (new)
        if s.venue_code not in venue_state:
            venue_state[s.venue_code] = {
                "name": s.venue_name,
                "show_count": 0,
                "has_available": False,  # True if at least one cat is not SOLD OUT
            }
        venue_state[s.venue_code]["show_count"] += 1
        for c in s.categories:
            if c.status != "0":
                venue_state[s.venue_code]["has_available"] = True
    date_state = {d.date_code: d.status for d in dates}
    return {"shows": show_state, "dates": date_state, "venues": venue_state}

def merge_preserved_state(old_state, new_state):
    """Carry forward dates, shows, and venue info from old_state that are
    MISSING in new_state.

    BookMyShow's API is flaky under anti-bot throttling: a single run often
    returns partial data — some date fetches come back as None, and some
    otherwise-200 responses omit entire venues' showtimes. Without this
    merge, those missing dates/shows vanish from the saved state, then
    reappear on the next successful run and re-fire as 'NEW DATE OPENED' /
    'NEW SHOW' / 'THEATRE UNBLOCKED' — even though nothing actually changed
    on BMS.

    By carrying forward the last-known-good entry for anything not refreshed
    this run, the state becomes a stable union over time and only genuinely
    new dates/shows trigger alerts. A carried-forward show keeps its
    last-known status, so status-change diffs (e.g. SOLD OUT -> AVAILABLE)
    are not falsely triggered either.

    Trade-off: a date/show that BMS genuinely removes will linger in state.
    For a ticket monitor watching a fixed booking window this is acceptable
    (shows don't get deleted once listed, they only sell out), and it is far
    less bad than re-alerting on stable data every 5 minutes.
    """
    if not old_state:
        return new_state

    old_shows = old_state.get("shows", {})
    new_shows = new_state.get("shows", {})
    old_dates = old_state.get("dates", {})
    new_dates = new_state.get("dates", {})

    # Carry forward shows not seen this run (preserves last-known status)
    for key, show in old_shows.items():
        if key not in new_shows:
            new_shows[key] = show

    # Carry forward dates not seen this run
    for dc, status in old_dates.items():
        if dc not in new_dates:
            new_dates[dc] = status

    # Rebuild the per-venue aggregate from the MERGED show set so
    # show_count / has_available reflect the union, not just this run's
    # (possibly partial) data. Prevents false 'THEATRE UNBLOCKED' alerts
    # when a venue's shows momentarily drop out of a flaky response.
    venue_state = {}
    for s in new_shows.values():
        vcode = s.get("venue_code", "")
        if not vcode:
            continue
        if vcode not in venue_state:
            venue_state[vcode] = {
                "name": s.get("venue", ""),
                "show_count": 0,
                "has_available": False,
            }
        venue_state[vcode]["show_count"] += 1
        if s.get("status") != "0":
            venue_state[vcode]["has_available"] = True
    new_state["shows"] = new_shows
    new_state["dates"] = new_dates
    new_state["venues"] = venue_state
    return new_state

def detect_changes(old_state, new_state, region_slug=""):
    """Detect changes between old and new state.

    Returns a list of change strings. Each change string may be multi-line
    (with venue details + direct cinema booking URLs) for richer alerts.

    region_slug is used to generate per-venue cinema URLs like:
    https://in.bookmyshow.com/cinemas/hyderabad/amb-cinemas-gachibowli/buytickets/AMBH/20261221
    """
    changes = []
    new_shows = new_state.get("shows", {})
    deep_link = booking_deep_link(CONFIG["url"])  # for fallback messages

    # ── Date-level changes ──
    # When a new date opens, look up which venues have shows on that date
    # and include their names + showtimes + direct booking links.
    old_dates = old_state.get("dates", {})
    new_dates = new_state.get("dates", {})
    for dc, status in new_dates.items():
        old_status = old_dates.get(dc)
        is_newly_open = (
            (old_status == "NOT_OPEN" and status in ("BOOKABLE", "AVAILABLE"))
            or (old_status is None and status in ("BOOKABLE", "AVAILABLE"))
        )
        if not is_newly_open:
            continue

        # Look up venues with shows on this date
        venues_on_date = {}
        for show in new_shows.values():
            if show["date"] == dc:
                vcode = show["venue_code"]
                if vcode not in venues_on_date:
                    venues_on_date[vcode] = {
                        "name": show["venue"],
                        "shows": [],
                    }
                venues_on_date[vcode]["shows"].append(show)

        if venues_on_date:
            lines = [f"📅 NEW DATE OPENED: {format_date(dc)}"]
            for vcode, vinfo in venues_on_date.items():
                url = cinema_url(vcode, vinfo["name"], dc, region_slug)
                # Deduplicate showtimes by (time, screen_attr) — BMS returns
                # one entry per category (3D PLATINUM, 3D GOLD, etc.) but
                # they're all the same showtime. Show each unique showtime once.
                seen_slots = set()
                unique_shows = []
                for show in vinfo["shows"]:
                    slot_key = (show["time"], show.get("screen_attr", ""))
                    if slot_key not in seen_slots:
                        seen_slots.add(slot_key)
                        unique_shows.append(show)
                lines.append(f"   📍 {vinfo['name']} ({len(unique_shows)} showtime(s))")
                # List up to 4 unique showtimes per venue
                for show in unique_shows[:4]:
                    screen = f" · {show['screen_attr']}" if show.get("screen_attr") else ""
                    lines.append(f"      {show['time']}{screen}")
                if len(unique_shows) > 4:
                    lines.append(f"      ...and {len(unique_shows) - 4} more")
                if url:
                    lines.append(f"      👉 {url}")
            changes.append("\n".join(lines))
        else:
            # This shouldn't happen with the filtered-date tracking fix,
            # but as a fallback, include the master link so the user can
            # check the movie page directly.
            changes.append(
                f"📅 NEW DATE OPENED: {format_date(dc)}\n"
                f"   👉 {deep_link}"
            )

    # Track which dates were just opened — we'll suppress NEW SHOW alerts
    # for shows on these dates (they're already covered by NEW DATE alerts)
    newly_opened_dates = set()
    old_dates = old_state.get("dates", {})
    new_dates = new_state.get("dates", {})
    for dc, status in new_dates.items():
        old_status = old_dates.get(dc)
        is_newly_open = (
            (old_status == "NOT_OPEN" and status in ("BOOKABLE", "AVAILABLE"))
            or (old_status is None and status in ("BOOKABLE", "AVAILABLE"))
        )
        if is_newly_open:
            newly_opened_dates.add(dc)

    # ── Venue-level changes (theatre unblocked) ──
    if "venues" in old_state:
        old_venues = old_state.get("venues", {})
        new_venues = new_state.get("venues", {})
        for vcode, vinfo in new_venues.items():
            old_v = old_venues.get(vcode)
            is_unblocked = (
                (old_v is None and vinfo["has_available"])
                or (old_v and not old_v["has_available"] and vinfo["has_available"])
            )
            if not is_unblocked:
                continue
            # Find a date_code for this venue to use in the URL
            venue_shows = [s for s in new_shows.values() if s["venue_code"] == vcode]
            date_for_url = venue_shows[0]["date"] if venue_shows else None
            url = cinema_url(vcode, vinfo["name"], date_for_url, region_slug) if date_for_url else None
            # List up to 3 showtimes
            show_lines = []
            for show in venue_shows[:3]:
                screen = f" · {show['screen_attr']}" if show.get("screen_attr") else ""
                show_lines.append(f"   {show['time']}{screen} · {format_date(show['date'])}")
            if len(venue_shows) > 3:
                show_lines.append(f"   ...and {len(venue_shows) - 3} more")
            url_line = f"\n   👉 {url}" if url else ""
            shows_block = "\n".join(show_lines) + "\n" if show_lines else ""
            changes.append(
                f"🔓 THEATRE UNBLOCKED: {vinfo['name']} — "
                f"now selling tickets ({vinfo['show_count']} show(s))\n"
                f"{shows_block}{url_line}".rstrip()
            )

    # ── Show-level changes ──
    # IMPORTANT: Skip NEW SHOW alerts for shows on newly-opened dates —
    # those shows are already listed in the NEW DATE OPENED alert above,
    # so alerting on them again would be redundant noise.
    old_shows = old_state.get("shows", {})
    for key in set(new_shows) - set(old_shows):
        s = new_shows[key]
        # Skip if this show is on a newly-opened date (already covered by
        # the NEW DATE OPENED alert)
        if s["date"] in newly_opened_dates:
            continue
        url = cinema_url(s.get("venue_code", ""), s["venue"], s["date"], region_slug)
        screen = f" · {s['screen_attr']}" if s.get("screen_attr") else ""
        url_line = f"\n   👉 {url}" if url else ""
        # If the new show is AVAILABLE (not SOLD OUT), treat as high-urgency
        # "seats unblocked" alert instead of plain "new show" alert.
        if s["status"] != "0":
            lbl, ico = AVAIL_STATUS_MAP.get(
                s["status"], ("UNKNOWN", "⚪"))
            changes.append(
                f"🎟️ NEW SHOW + SEATS AVAILABLE: {s['venue']} · {format_date(s['date'])}, "
                f"{s['time']}{screen} — {s['cat']} Rs.{s['price']} ({lbl}){url_line}".rstrip()
            )
        else:
            changes.append(
                f"🆕 NEW SHOW: {s['venue']} · {format_date(s['date'])}, {s['time']}{screen} "
                f"— {s['cat']} Rs.{s['price']}{url_line}".rstrip()
            )
    # Detect status changes on existing shows — particularly SOLD OUT → available
    for key, new_s in new_shows.items():
        old_s = old_shows.get(key)
        if old_s and old_s["status"] == "0" and new_s["status"] != "0":
            lbl, ico = AVAIL_STATUS_MAP.get(
                new_s["status"], ("UNKNOWN", "⚪"))
            url = cinema_url(new_s.get("venue_code", ""), new_s["venue"], new_s["date"], region_slug)
            screen = f" · {new_s['screen_attr']}" if new_s.get("screen_attr") else ""
            url_line = f"\n   👉 {url}" if url else ""
            changes.append(
                f"{ico} BACK IN STOCK: {new_s['venue']} · {format_date(new_s['date'])}, "
                f"{new_s['time']}{screen} — {new_s['cat']} → {lbl}{url_line}".rstrip()
            )
    return changes

# ──────────────────────────────────────────────────────────────────────
# TELEGRAM NOTIFICATION
# ──────────────────────────────────────────────────────────────────────
def send_telegram(text, silent=False):
    """Send a Telegram message.
    silent=True sends without sound (low-priority alerts).
    silent=False (default) sends with sound (high-priority alerts).
    """
    token = TELEGRAM_BOT_TOKEN.strip()
    chat_id = TELEGRAM_CHAT_ID.strip()
    if not token or not chat_id:
        print("  Telegram skipped — TELEGRAM_BOT_TOKEN or TELEGRAM_CHAT_ID not set.")
        return False
    try:
        resp = requests.post(
            f"https://api.telegram.org/bot{token}/sendMessage",
            json={
                "chat_id": chat_id,
                "text": text,
                "parse_mode": "Markdown",
                "disable_web_page_preview": False,
                "disable_notification": silent,
            },
            timeout=15,
        )
        if resp.status_code == 200:
            mode = "silent" if silent else "with sound"
            print(f"  Telegram sent to chat {chat_id} ({mode})")
            return True
        print(f"  Telegram error {resp.status_code}: {resp.text}")
        return False
    except requests.RequestException as e:
        print(f"  Telegram failed: {e}")
        return False

# ──────────────────────────────────────────────────────────────────────
# PUSHOVER NOTIFICATION — for smartwatch vibration + emergency priority
# ──────────────────────────────────────────────────────────────────────
# Pushover supports 5 priority levels:
#   -2 = lowest (no notification, just in-app)
#   -1 = low (quiet notification, no sound)
#    0 = normal (default notification + sound)
#    1 = high (bypasses quiet hours, plays sound)
#    2 = EMERGENCY (bypasses quiet hours, repeats every `retry` seconds
#         until acknowledged, until `expire` seconds elapse)
#
# We use:
#   Priority 2 (EMERGENCY) for HIGH urgency alerts (theatre unblock, new date)
#     → Watch vibrates every 2 min until you tap "Acknowledge"
#     → Bypasses DND, breaks through silent mode
#   Priority 0 (normal) for LOW urgency alerts (new show, back in stock)
#     → Single notification, normal sound, doesn't repeat
#   Skip sending for baseline LIVE message (Telegram handles it silently)
def send_pushover(text, priority=0, title="BMS Ticket Monitor"):
    """Send a Pushover notification.
    priority: -2 (lowest) to 2 (EMERGENCY).
    For priority 2, message repeats every PUSHOVER_EMERGENCY_RETRY seconds
    until acknowledged, up to PUSHOVER_EMERGENCY_EXPIRE seconds.
    """
    token = PUSHOVER_TOKEN.strip()
    user = PUSHOVER_USER.strip()
    if not token or not user:
        print("  Pushover skipped — PUSHOVER_TOKEN or PUSHOVER_USER not set.")
        return False
    try:
        payload = {
            "token": token,
            "user": user,
            "message": text,
            "title": title,
            "priority": priority,
        }
        if priority == 2:
            # EMERGENCY priority requires retry + expire
            payload["retry"] = PUSHOVER_EMERGENCY_RETRY    # repeat every N sec
            payload["expire"] = PUSHOVER_EMERGENCY_EXPIRE  # until N sec elapsed
            payload["sound"] = "persistent"  # Loud repeating sound
        elif priority == 1:
            payload["sound"] = "high_priority"  # Distinct sound, no repeat
        # priority 0 and below: use default sound
        resp = requests.post(
            "https://api.pushover.net/1/messages.json",
            data=payload,
            timeout=15,
        )
        if resp.status_code == 200:
            prio_label = {2: "EMERGENCY", 1: "high", 0: "normal",
                          -1: "low", -2: "lowest"}.get(priority, str(priority))
            print(f"  Pushover sent ({prio_label} priority)")
            return True
        print(f"  Pushover error {resp.status_code}: {resp.text}")
        return False
    except requests.RequestException as e:
        print(f"  Pushover failed: {e}")
        return False

# ──────────────────────────────────────────────────────────────────────
# EMAIL NOTIFICATION (Resend) — optional
# ──────────────────────────────────────────────────────────────────────
def _cat_status_label(status):
    return AVAIL_STATUS_MAP.get(status, ("UNKNOWN", ""))[0]

def send_email(subject, changes, shows, movie_info):
    api_key = RESEND_API_KEY.strip()
    to = RESEND_TO_EMAIL.strip()
    frm = RESEND_FROM_EMAIL.strip() or "onboarding@resend.dev"
    if not api_key or not to:
        return
    now_str = datetime.now().strftime("%d %b %Y, %I:%M %p")
    movie_name = movie_info.get("name", "Movie")
    changes_html = ""
    if changes:
        rows = "".join(f"- {escape(c)}\n" for c in changes)
        changes_html = f"<h3>Changes Detected</h3><ul>{rows}</ul>"
    venue_groups = {}
    for s in shows:
        venue_groups.setdefault(s.venue_name, []).append(s)
    shows_html = ""
    for vname, vshows in venue_groups.items():
        show_rows = ""
        for s in vshows:
            cats = " | ".join(
                f"{escape(c.name)} Rs.{escape(c.price)} "
                f"({_cat_status_label(c.status)})"
                for c in s.categories
            )
            fmt = f" [{escape(s.screen_attr)}]" if s.screen_attr else ""
            show_rows += f"<tr><td>{escape(s.time)}{fmt}</td><td>{cats}</td></tr>"
        shows_html += (
            f"<h4>{escape(vname)}</h4>"
            f"<table border='1' cellpadding='4'>"
            f"<tr><th>Time</th><th>Categories</th></tr>"
            f"{show_rows}</table>"
        )
    html = f"""
    <h2>BMS Alert: {escape(movie_name)}</h2>
    <p>{escape(now_str)}</p>
    <hr/>
    {changes_html}
    <h3>Current Showtimes</h3>
    {shows_html}
    <p><a href="{escape(CONFIG['url'])}">Book now on BookMyShow</a></p>
    <p><i>Automated alert from BMS Ticket Notifier.</i></p>
    """
    plain_lines = [subject, "", f"Checked at: {now_str}", ""]
    if changes:
        plain_lines.append("Changes Detected:")
        plain_lines.extend(f"  - {c}" for c in changes)
    plain_lines.append("")
    plain_lines.append("Current Showtimes:")
    for vname, vshows in venue_groups.items():
        plain_lines.append(f"\n{vname}")
        for s in vshows:
            cats = " | ".join(
                f"{c.name} Rs.{c.price} ({_cat_status_label(c.status)})"
                for c in s.categories
            )
            fmt = f" [{s.screen_attr}]" if s.screen_attr else ""
            plain_lines.append(f"  {s.time}{fmt} - {cats}")
    plain_lines.extend(["", f"Book now: {CONFIG['url']}",
                        "", "Automated alert from BMS Ticket Notifier."])
    plain = "\n".join(plain_lines)
    try:
        resp = requests.post(
            "https://api.resend.com/emails",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "from": frm, "to": [to],
                "subject": subject,
                "text": plain, "html": html,
            },
            timeout=15,
        )
        if resp.status_code in (200, 201):
            print(f"  Email sent to {to}")
        else:
            print(f"  Resend {resp.status_code}: {resp.text}")
    except requests.RequestException as e:
        print(f"  Email failed: {e}")

# ──────────────────────────────────────────────────────────────────────
# ALERT DISPATCHER
# ──────────────────────────────────────────────────────────────────────
def send_alert(movie_info, changes, shows, is_baseline=False):
    """Send alert via Telegram (and email if configured).
    is_baseline=True means this is the first-ever run; we send a
    confirmation message instead of a 'changes detected' alert.

    Alert urgency determines Telegram notification behavior:
    - HIGH urgency (theatre unblock, new date opened): sends WITH sound
    - LOW urgency (new show, back in stock): sends SILENTLY (no sound)
    - Baseline LIVE message: sends SILENTLY (setup confirmation)
    """
    movie_name = movie_info.get("name", "Movie")
    now_str = datetime.now().strftime("%d %b %Y, %I:%M %p")
    deep_link = booking_deep_link(CONFIG["url"])

    if is_baseline:
        # Build active-filters summary so you can verify setup at a glance
        filter_lines = []
        # Show movie label if set (helps distinguish Avengers vs Dune in matrix setup)
        label = CONFIG.get("movie_label", "").strip()
        if label:
            filter_lines.append(f"🏷️ Movie label: `{label}`")
        if CONFIG["filter_groups"]:
            filter_lines.append(f"🎯 Filter groups: `{CONFIG['filter_groups']}`")
        else:
            if CONFIG["theatre"]:
                filter_lines.append(f"🎭 Theatre filter: `{CONFIG['theatre']}`")
            if CONFIG["format"]:
                filter_lines.append(f"🎬 Format filter: `{CONFIG['format']}`")
        if CONFIG["time_period"]:
            filter_lines.append(f"🕒 Time filter: `{CONFIG['time_period']}`")
        if CONFIG["dates"]:
            filter_lines.append(f"📅 Date filter: `{CONFIG['dates']}`")
        filter_block = ("\n".join(filter_lines) + "\n\n") if filter_lines else "(monitoring all theatres / formats / times)\n\n"
        tg_text = (
            f"✅ *BMS Notifier is LIVE*\n\n"
            f"🎬 Monitoring: *{movie_name}*\n"
            f"📍 URL: {CONFIG['url']}\n"
            f"🕒 Baseline stored at: {now_str}\n\n"
            f"*Active filters:*\n{filter_block}"
            f"You'll get a push the moment booking opens, "
            f"a new show is added, a sold-out show comes back, "
            f"or a theatre unblocks tickets.\n\n"
            f"👉 Current booking page: {deep_link}"
        )
        # Baseline is a setup confirmation — send silently so it doesn't
        # wake you up if you re-trigger at 3am. You'll still see it in the
        # chat list when you check your phone.
        send_telegram(tg_text, silent=True)
        return

    # Normal alert with changes — sort so THEATRE UNBLOCKED and NEW DATE
    # appear first (most urgent for "ASAP book it"), then seat-related
    # alerts (BACK IN STOCK, NEW SHOW + SEATS), then plain NEW SHOW.
    priority_order = [
        "🔓 THEATRE UNBLOCKED",
        "📅 NEW DATE OPENED",
        "🎟️ NEW SHOW + SEATS AVAILABLE",
        "🟢 BACK IN STOCK",
        "🟠 BACK IN STOCK",
        "🟡 BACK IN STOCK",
        "🆕 NEW SHOW",
    ]
    def change_priority(c):
        for i, prefix in enumerate(priority_order):
            if c.startswith(prefix):
                return i
        return len(priority_order)
    sorted_changes = sorted(changes, key=change_priority)

    # Detect if this is a high-urgency alert. These get a LOUD notification
    # sound on your phone + Pushover EMERGENCY priority (repeats every 2 min
    # until acknowledged, bypasses DND).
    # High urgency = any seat-unblock event:
    #   - Theatre unblocked (tickets back in stock for a venue)
    #   - New date opened (booking opened for a date)
    #   - New show + seats available (brand new show with seats)
    #   - Back in stock (sold-out show became available)
    high_urgency = any(
        c.startswith(("🔓 THEATRE UNBLOCKED",
                     "📅 NEW DATE OPENED",
                     "🎟️ NEW SHOW + SEATS AVAILABLE",
                     "🟢 BACK IN STOCK",
                     "🟠 BACK IN STOCK",
                     "🟡 BACK IN STOCK"))
        for c in changes
    )
    urgency_banner = "🚨 *BOOK NOW!*" if high_urgency else "⚡"

    # Add movie label prefix if set (helps distinguish Avengers vs Dune)
    label = CONFIG.get("movie_label", "").strip()
    label_prefix = f"[{label}] " if label else ""

    # Include movie language in the header if available
    lang = movie_info.get("language", "").strip()
    lang_suffix = f" ({lang})" if lang else ""

    # Build a 1-line summary of what triggered this alert — counts each
    # change type so you can immediately see what happened.
    summary_parts = []
    counts = {
        "🔓 Theatre unblocked": sum(1 for c in changes if c.startswith("🔓 THEATRE UNBLOCKED")),
        "📅 New date": sum(1 for c in changes if c.startswith("📅 NEW DATE OPENED")),
        "🎟️ New show + seats": sum(1 for c in changes if c.startswith("🎟️ NEW SHOW + SEATS")),
        "🟢 Back in stock": sum(1 for c in changes if c.startswith(("🟢 BACK", "🟠 BACK", "🟡 BACK"))),
        "🆕 New show": sum(1 for c in changes if c.startswith("🆕 NEW SHOW")),
    }
    for label_text, count in counts.items():
        if count > 0:
            summary_parts.append(f"{count}× {label_text}")
    summary_line = " · ".join(summary_parts) if summary_parts else f"{len(changes)} change(s)"

    # Format changes — each change is now a multi-line block with venue
    # details + direct cinema booking URLs. Join with blank line separator.
    change_block = "\n\n".join(sorted_changes)

    # Telegram message (supports Markdown, up to 4096 chars)
    tg_text = (
        f"{urgency_banner} {label_prefix}*{movie_name}*{lang_suffix}\n"
        f"{summary_line}\n\n"
        f"{change_block}\n\n"
        f"🎟️ *All theatres (master link):*\n{deep_link}\n\n"
        f"🕒 Checked: {now_str}"
    )
    # Truncate if exceeds Telegram's 4096 char limit
    if len(tg_text) > 4000:
        tg_text = tg_text[:3950] + "\n\n...[truncated]...\n\n" + f"🕒 Checked: {now_str}"
    # HIGH urgency → with sound (wake you up, get your attention)
    # LOW urgency → silent (you'll see it when you check your phone)
    send_telegram(tg_text, silent=not high_urgency)

    # Pushover: dedicated push to phone + smartwatch
    # Pushover has a 1024 char limit per message, so we create a shorter
    # version that lists just the change headlines + first URL per change.
    pushover_title = f"{label_prefix}{movie_name} — {summary_line}"
    # Extract just the first line of each change (the headline) + any URL
    short_lines = []
    for c in sorted_changes:
        first_line = c.split("\n")[0]
        # Also grab the first URL from the change (if any)
        url_match = re.search(r'(https://in\.bookmyshow\.com/cinemas/\S+)', c)
        if url_match:
            short_lines.append(f"{first_line}\n  {url_match.group(1)}")
        else:
            short_lines.append(first_line)
    pushover_short = "\n\n".join(short_lines)
    pushover_text = (
        f"{urgency_banner} {label_prefix}{movie_name}{lang_suffix}\n"
        f"{summary_line}\n\n"
        f"{pushover_short}\n\n"
        f"All theatres: {deep_link}\n\n"
        f"Checked: {now_str}"
    )
    # Truncate to Pushover's 1024 char limit
    if len(pushover_text) > 1000:
        pushover_text = pushover_text[:950] + "\n\n...[truncated]...\n\nChecked: " + now_str
    if high_urgency:
        send_pushover(pushover_text, priority=2, title=pushover_title)
    else:
        send_pushover(pushover_text, priority=0, title=pushover_title)

    # Also send email if configured
    subject = f"BMS Alert: {movie_name} - {len(changes)} change(s)"
    send_email(subject, changes, shows, movie_info)

# ──────────────────────────────────────────────────────────────────────
# MAIN
# ──────────────────────────────────────────────────────────────────────
def _notify_bms_unreachable(movie_info):
    """Sent on first run when BMS API is unreachable (e.g. 403 from
    datacenter IP). Tells the user the bot itself is working but BMS
    is blocking, so they know it's not a setup problem.

    Sent silently (no sound) — this is informational, not actionable
    at 3am. You'll see it when you check your phone.

    Sends via Telegram (silent) AND Pushover (low priority, no repeat)
    so you get the warning on all configured channels."""
    now_str = datetime.now().strftime("%d %b %Y, %I:%M %p")
    deep_link = booking_deep_link(CONFIG["url"])
    tg_text = (
        f"⚠️ *BMS Notifier is live but can't reach BookMyShow*\n\n"
        f"🎬 Tried to monitor: *{movie_info.get('name', 'Avengers: Doomsday')}*\n"
        f"📍 URL: {CONFIG['url']}\n"
        f"🕒 Attempted at: {now_str}\n\n"
        f"Your Telegram bot works (you're seeing this message). "
        f"But BookMyShow's API returned an error — likely an HTTP 403 "
        f"blocking GitHub's datacenter IP.\n\n"
        f"The script will keep retrying every 5 minutes. If this persists "
        f"for more than an hour, see the 'What if BMS blocks GitHub IPs?' "
        f"section of the setup guide.\n\n"
        f"👉 Movie page: {deep_link}"
    )
    send_telegram(tg_text, silent=True)

    # Also notify via Pushover (low priority — no repeat, no DND bypass)
    # so you get the warning on your smartwatch too.
    pushover_text = (
        f"⚠️ BMS Notifier can't reach BookMyShow\n\n"
        f"Tried to monitor: {movie_info.get('name', 'Avengers: Doomsday')}\n"
        f"Attempted at: {now_str}\n\n"
        f"Bot is alive but BMS API returned an error (likely HTTP 403). "
        f"Will retry every 5 min.\n\n"
        f"Movie page: {deep_link}"
    )
    label = CONFIG.get("movie_label", "").strip()
    title = f"[{label}] BMS unreachable" if label else "BMS unreachable"
    send_pushover(pushover_text, priority=-1, title=title)  # -1 = low priority (quiet)

def main():
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{now_str}] BMS Ticket Checker — Avengers: Doomsday mode")

    parsed = parse_bms_url(CONFIG["url"])
    event_code = parsed["event_code"]
    region_slug = parsed["region_slug"]
    if not event_code or not region_slug:
        print("  Invalid BMS_URL. Could not extract event/region.")
        sys.exit(1)
    region_code, region_slug_r, lat, lon, geohash = resolve_region(region_slug)

    raw_dates = CONFIG["dates"].strip()
    explicit_dates = ([d.strip() for d in raw_dates.split(",") if d.strip()]
                      if raw_dates else [])
    print(f"  Event: {event_code}  Region: {region_code}  "
          f"Explicit dates: {explicit_dates or '(auto)'}")

    all_shows = []
    all_dates = []
    movie_info = {"name": "Unknown", "language": ""}
    fetch_failed = False

    # ── Two-phase fetch ──
    # BMS API only returns shows for ONE date per call. To see shows on
    # all dates, we need to:
    #   Phase 1: Fetch with dateCode="" to get the list of all available dates
    #   Phase 2: Fetch again for EACH date to get that date's shows
    #
    # If BMS_DATES is explicitly set, we skip Phase 1 and just fetch those
    # specific dates.

    if explicit_dates:
        # User specified exact dates — fetch each one
        date_list = explicit_dates
    else:
        # Phase 1: fetch with dateCode="" to discover all available dates
        print("  Phase 1: Discovering available dates...")
        data = fetch_bms(event_code, "", region_code,
                         region_slug_r, lat, lon, geohash)
        if not data:
            print("  Phase 1 fetch failed.")
            fetch_failed = True
            date_list = []
        else:
            if movie_info["name"] == "Unknown":
                movie_info = parse_movie_info(data)
            discovered_dates = parse_dates(data)
            all_dates.extend(discovered_dates)
            # Also grab shows from this first fetch (they're for the default date)
            first_shows = parse_shows(data)
            all_shows.extend(first_shows)
            # Build date_list from discovered dates, excluding the one we
            # already fetched (the default date, which is typically the
            # first bookable date)
            already_fetched_dates = set(s.date_code for s in first_shows)
            date_list = [d.date_code for d in discovered_dates
                         if d.date_code and d.date_code not in already_fetched_dates]
            print(f"  Discovered {len(discovered_dates)} dates, "
                  f"fetching shows for {len(date_list)} remaining date(s)...")

    # Phase 2: fetch shows for each date
    for dc in date_list:
        data = fetch_bms(event_code, dc, region_code,
                         region_slug_r, lat, lon, geohash)
        if not data:
            print(f"  No data for date {dc or '(default)'}")
            fetch_failed = True
            continue
        if movie_info["name"] == "Unknown":
            movie_info = parse_movie_info(data)
        # parse_dates() may return dates we've already seen — deduplicate
        new_dates = parse_dates(data)
        existing_date_codes = set(d.date_code for d in all_dates)
        for d in new_dates:
            if d.date_code not in existing_date_codes:
                all_dates.append(d)
                existing_date_codes.add(d.date_code)
        all_shows.extend(parse_shows(data))

    if fetch_failed and not all_shows and not all_dates:
        # All fetches failed on this run. Don't update state (preserves last
        # known good state for change detection), but DO notify the user
        # so they know the monitor is alive but BMS is unreachable.
        print("  All fetches failed. State not updated.")
        old_state = load_state()
        if not old_state:
            # First-ever run + BMS unreachable — tell user the bot is live
            # but couldn't seed a baseline.
            _notify_bms_unreachable(movie_info)
        return

    if not all_shows and not all_dates:
        print("  No showtimes or dates found.")
        return

    print(f"  Movie: {movie_info['name']}  {movie_info['language']}")

    filter_groups = parse_filter_groups(CONFIG["filter_groups"])
    filtered = filter_shows(
        all_shows,
        CONFIG["theatre"],
        CONFIG["time_period"],
        CONFIG["dates"],
        CONFIG["format"],
        filter_groups=filter_groups,
    )
    if filter_groups:
        print(f"  Filter groups active: {filter_groups}")
    print(f"  {len(filtered)} showtime(s) after filters")

    # Only track dates that have at least one filtered show.
    # This ensures "NEW DATE OPENED" alerts only fire when there are
    # actual shows at your monitored theatres on that date — and the
    # alert will always include venue info + showtimes + direct links.
    # Dates with shows only at non-monitored theatres are ignored.
    filtered_date_codes = set(s.date_code for s in filtered)
    tracked_dates = [d for d in all_dates if d.date_code in filtered_date_codes]
    print(f"  {len(tracked_dates)} date(s) with monitored shows (out of {len(all_dates)} total dates)")

    new_state = build_state(filtered, tracked_dates)
    old_state = load_state()
    is_baseline = not old_state
    # Merge last-known-good state for anything this run's (possibly flaky)
    # fetch missed, so dates/shows never vanish from state and re-fire as
    # 'NEW' on the next successful run. Must happen BEFORE detect_changes
    # so the diff sees the stable union, not the partial snapshot.
    if not is_baseline:
        new_state = merge_preserved_state(old_state, new_state)
    changes = [] if is_baseline else detect_changes(old_state, new_state, region_slug)
    save_state(new_state)

    if is_baseline:
        print("  First run — baseline stored, no changes to report yet.")
        send_alert(movie_info, [], filtered, is_baseline=True)
    elif changes:
        print(f"\n  {len(changes)} change(s) detected:")
        for c in changes:
            print(f"     {c}")
        send_alert(movie_info, changes, filtered)
    else:
        print("  No changes since last check.")

    print(f"\n  Current status ({len(filtered)} shows):")
    for s in filtered:
        cats = ", ".join(
            f"{c.name}=Rs.{c.price}"
            f"({AVAIL_STATUS_MAP.get(c.status, ('?',''))[0]})"
            for c in s.categories
        )
        fmt = f"|{s.screen_attr}" if s.screen_attr else ""
        print(f"    {s.venue_name} - {s.time}{fmt} [{s.date_code}] - {cats}")
    print("\n  Done.")

if __name__ == "__main__":
    main()
