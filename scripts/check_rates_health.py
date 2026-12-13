"""Fail loudly when the live rate feeds have silently degraded.

Run after the rates commit step. A failing job makes GitHub email the repo owner.
Checks: Wise supplied the mid-market rate, and every live provider has a fresh
(under 6 hours old) quote from its own source.

Two severities, so a provider-side outage stops emailing once an hour for days:

  * BROKEN  - wrong mid_source, a source field that isn't what we expect, or a
              timestamp we can't parse. That means our code or the feed's shape
              changed, which only we can fix -> fail every run, as before.
  * STALE   - the entry looks right, it's just old. That almost always means the
              PROVIDER is down, and no amount of emailing makes them come back
              faster -> fail once a day (ALERT_HOUR_UTC) and warn on every other
              run, so it stays visible in the log without filling the inbox.

Staleness is still worth knowing about: the site keeps using a live quote for up
to 36 h (see assets/providers.js), so anything older than that has already
dropped back to the curated figure.
"""
import json, sys, datetime as dt

PAUSED = ["instarem"]  # feed switched off on purpose (platform offline since 8 Dec 2026); re-add to LIVE to resume
LIVE = ["wise", "ofx", "wu", "currencyfair"]
LIVE_WARN = ["panda"]  # promo-only; warn if missing
BOARD = ["icici", "axisremit", "hdfc", "kotak", "hsbc", "dbs"]  # daily bank board rates
BOARD_WARN = ["federalbank", "bochk"]  # warn only: its site sometimes serves a bot-challenge page
MAX_AGE_H = 6
# HSBC and DBS are estimated from the HKAB reference rate, which is only published on banking days,
# so allow a long weekend before calling it stale (the 5-day published_at check below still applies).
MAX_AGE_H_BY_ID = {"hsbc": 72, "dbs": 72}
MAX_QUOTE_AGE_H = 48  # for wise-comparison fallback providers: the underlying quote, not just our fetch
ALERT_HOUR_UTC = 9  # the one run a day where staleness alone may fail the job

d = json.load(open("rates.json"))
now = dt.datetime.now(dt.timezone.utc)
broken, stale = [], []


def age_h(ts):
    # Handles both our own "%Y-%m-%dT%H:%M:%SZ" stamps and third-party
    # timestamps with fractional seconds (e.g. Wise's quote_collected_at).
    t = dt.datetime.fromisoformat(ts.replace("Z", "+00:00"))
    if t.tzinfo is None:
        t = t.replace(tzinfo=dt.timezone.utc)
    return (now - t).total_seconds() / 3600


if d.get("mid_source") != "wise":
    broken.append("mid_source is %r (expected 'wise'): Wise feed fell back" % d.get("mid_source"))

by_id = {p.get("id"): p for p in d.get("providers", [])}

for pid in LIVE:
    p = by_id.get(pid, {})
    if p.get("source") != "api":
        broken.append("%s source is %r (expected 'api')" % (pid, p.get("source")))
        continue
    try:
        age = age_h(p["fetched_at"])
    except Exception:
        broken.append("%s has no valid fetched_at" % pid)
        continue
    if age > MAX_AGE_H:
        stale.append("%s live quote is %.1f h old (limit %d h)" % (pid, age, MAX_AGE_H))
    # A provider sourced via Wise's comparison endpoint (not its own API) can have
    # a fresh fetched_at every hour while the underlying quote itself is frozen —
    # that's exactly what let Instarem's 2 Dec quote pass as "live" for 6+ days
    # (caught 8 Dec, see scraper.py MAX_QUOTE_AGE_H). Check the quote's own age too.
    if p.get("via") == "wise-comparison" and p.get("quote_collected_at"):
        try:
            quote_age = age_h(p["quote_collected_at"])
        except Exception:
            broken.append("%s has an unparseable quote_collected_at" % pid)
            continue
        if quote_age > MAX_QUOTE_AGE_H:
            stale.append("%s fallback quote itself is %.1f h old (limit %d h), even though fetched_at looks fresh" % (pid, quote_age, MAX_QUOTE_AGE_H))

for pid in BOARD:
    p = by_id.get(pid, {})
    if p.get("source") != "board":
        broken.append("%s board rate is %r (expected 'board')" % (pid, p.get("source")))
        continue
    try:
        age = age_h(p["fetched_at"])
        pub_days = age_h(p["published_at"]) / 24
    except Exception:
        broken.append("%s has no valid fetched_at/published_at" % pid)
        continue
    limit = MAX_AGE_H_BY_ID.get(pid, MAX_AGE_H)
    if age > limit:
        stale.append("%s board rate last fetched %.1f h ago (limit %d h)" % (pid, age, limit))
    elif pub_days > 5:
        stale.append("%s published board rate is %.1f days old" % (pid, pub_days))

for pid in LIVE_WARN:
    if by_id.get(pid, {}).get("source") not in ("api", "api_promo"):
        print("WARNING: %s promo rate unavailable (source=%r); site falls back to indicative" % (pid, by_id.get(pid, {}).get("source")))
for pid in BOARD_WARN:
    if by_id.get(pid, {}).get("source") != "board":
        print("WARNING: %s board rate unavailable (source=%r); site falls back to its checked figure" % (pid, by_id.get(pid, {}).get("source")))

if stale:
    print("STALE FEEDS (provider side):\n- " + "\n- ".join(stale))
if broken:
    print("RATE FEED DEGRADED:\n- " + "\n- ".join(broken))

if broken or (stale and now.hour == ALERT_HOUR_UTC):
    sys.exit(1)
if stale:
    print("Stale only - not failing this run; next staleness alert at %02d:00 UTC." % ALERT_HOUR_UTC)
    sys.exit(0)
print("Rate feeds healthy: mid_source=wise, live = " + ", ".join(LIVE) + "; board = " + ", ".join(BOARD))
