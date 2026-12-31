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

FEE CONFIRMATION AGE (added 27 Dec 2026): everything above tracks the FX *rate*
feed. It says nothing about whether a provider's *fee* (fee_flat_hkd, fee_curve,
fee_steps, margin_curve) is still correct — for the 5 live-API providers the fee
comes from the same quote as the rate, so it's covered, but the 8 bank/board
providers hardcode an assumed fee in assets/providers.js that nothing re-checks,
and the 2 curated-only providers (MoneyGram, WireBarley) only get their fee
re-confirmed when the weekly manual-rate-check task runs and the site owner replies. This
section reads every provider's `last_verified` date straight out of
assets/providers.js (never recomputes it) and warns — it never fails the job —
when a fee has gone unconfirmed for FEE_STALE_DAYS or has no confirmation date
at all. This is advisory, not a hard SLA: a provider can sit in the warning list
for a long time while it waits for its turn in the weekly/monthly review.
"""
import json, os, re, sys, datetime as dt

PAUSED = []  # feeds switched off on purpose
LIVE = ["wise", "ofx", "wu", "currencyfair"]
LIVE_WARN = ["panda"]  # promo-only; warn if missing
BOARD = ["icici", "axisremit", "hdfc", "kotak", "hsbc", "dbs"]  # daily bank board rates
BOARD_WARN = ["federalbank", "bochk"]  # warn only: its site sometimes serves a bot-challenge page
MAX_AGE_H = 6
# HSBC and DBS are estimated from the HKAB reference rate, which is only published on banking days,
# so allow a long weekend before calling it stale (the 5-day published_at check below still applies).
MAX_AGE_H_BY_ID = {"hsbc": 72, "dbs": 72}
MAX_QUOTE_AGE_H = 48  # for wise-comparison fallback providers: the underlying quote, not just our fetch
ALERT_HOUR_UTC = 9  # the one run a day (first of the hour) where staleness alone may fail the job

# Bank board rates do not update on weekends or bank holidays, so stale board rates on those days are expected
# and must not fail the job. Weekends are automatic. Holidays are listed by hand (UTC dates when HK and/or India
# banks are closed); extend this list each year. The relaxation lasts until BOARD_GRACE_UNTIL_UTC_HOUR on the first
# working day afterwards, so the banks have time to publish. It only relaxes the board providers: the hourly job
# (updated_at), mid_source and the live API providers keep their normal limits every day.
BANK_HOLIDAYS_UTC = {
    "2026-12-25",  # Christmas Day (HK and India)
    "2026-12-26",  # Boxing Day (HK)
    "2027-01-01",  # New Year's Day (HK)
    "2027-01-26",  # Republic Day (India)
    "2027-03-26",  # Good Friday (HK and India)
    "2027-03-29",  # Easter Monday (HK)
}
BOARD_GRACE_UNTIL_UTC_HOUR = 8

d = json.load(open("rates.json"))
# HEALTH_NOW (ISO, e.g. 2026-12-28T09:00:00Z) lets tests pretend it is another time; never set in CI.
_now_override = os.environ.get("HEALTH_NOW")
now = dt.datetime.fromisoformat(_now_override.replace("Z", "+00:00")) if _now_override else dt.datetime.now(dt.timezone.utc)
broken, stale = [], []


def age_h(ts):
    # Handles both our own "%Y-%m-%dT%H:%M:%SZ" stamps and third-party
    # timestamps with fractional seconds (e.g. Wise's quote_collected_at).
    t = dt.datetime.fromisoformat(ts.replace("Z", "+00:00"))
    if t.tzinfo is None:
        t = t.replace(tzinfo=dt.timezone.utc)
    return (now - t).total_seconds() / 3600


def is_off_day(day):
    return day.weekday() >= 5 or day.isoformat() in BANK_HOLIDAYS_UTC


def board_rates_expected_quiet(t):
    """True while bank board rates are not expected to refresh (weekend or bank holiday, plus the grace window)."""
    today = t.date()
    if is_off_day(today):
        return True
    return is_off_day(today - dt.timedelta(days=1)) and t.hour < BOARD_GRACE_UNTIL_UTC_HOUR


board_quiet = board_rates_expected_quiet(now)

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
    # that's exactly what let a provider's stale 2 Dec quote pass as "live" for 6+ days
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
    if age > limit and board_quiet:
        print("NOTE: %s board rate is %.1f h old; not counted as stale (weekend, bank holiday or its grace window)" % (pid, age))
    elif age > limit:
        stale.append("%s board rate last fetched %.1f h ago (limit %d h)" % (pid, age, limit))
    elif pub_days > 5:
        stale.append("%s published board rate is %.1f days old" % (pid, pub_days))

for pid in LIVE_WARN:
    if by_id.get(pid, {}).get("source") not in ("api", "api_promo"):
        print("WARNING: %s promo rate unavailable (source=%r); site falls back to indicative" % (pid, by_id.get(pid, {}).get("source")))
for pid in BOARD_WARN:
    if by_id.get(pid, {}).get("source") != "board":
        print("WARNING: %s board rate unavailable (source=%r); site falls back to its checked figure" % (pid, by_id.get(pid, {}).get("source")))

# ---------------------------------------------------------------------------
# Fee confirmation age (advisory only — never fails the job)
# ---------------------------------------------------------------------------
FEE_STALE_DAYS = 45
# Providers whose fee is re-confirmed every hour as part of their own live
# quote (see LIVE above) don't need a separate fee-age check; a rate-feed
# problem for these already shows up in `stale`/`broken`.
FEE_LIVE_COVERED = set(LIVE)

try:
    providers_src = open("assets/providers.js", encoding="utf-8").read()
except OSError:
    providers_src = None

fee_never_confirmed, fee_stale = [], []
if providers_src is None:
    print("WARNING: could not read assets/providers.js; skipping fee-confirmation-age check")
else:
    # providers.js is one PROVIDERS array of flat object literals, one per line, each
    # with exactly one `id: "..."` and one `last_verified: ...` — but a few entries
    # (wise, wu, panda, ofx) also nest an `hk_license: {...}` object before those
    # fields, which breaks a brace-balanced "one object per match" regex. Instead,
    # pull every `id:` and every `last_verified:` from the whole file in the order
    # they appear and zip them positionally — valid as long as every provider has
    # exactly one of each (checked below) and the array has no other `id:`/
    # `last_verified:` keys, true today for assets/providers.js.
    ids = re.findall(r'id:\s*"([^"]+)"', providers_src)
    lvs = re.findall(r'last_verified:\s*(?:null|"([^"]+)")', providers_src)
    if len(ids) != len(lvs):
        print("WARNING: found %d provider ids but %d last_verified fields in assets/providers.js; "
              "skipping fee-confirmation-age check (regex assumption broke — a provider entry's shape changed)"
              % (len(ids), len(lvs)))
    else:
        for pid, date_str in zip(ids, lvs):
            if pid in FEE_LIVE_COVERED:
                continue
            if not date_str:
                fee_never_confirmed.append(pid)
                continue
            try:
                age_days = (now.date() - dt.date.fromisoformat(date_str)).days
            except ValueError:
                print("WARNING: %s has an unparseable last_verified %r" % (pid, date_str))
                continue
            if age_days > FEE_STALE_DAYS:
                fee_stale.append("%s fee last confirmed %d days ago (%s, limit %d days)" % (pid, age_days, date_str, FEE_STALE_DAYS))

if fee_never_confirmed:
    print("FEE NEVER CONFIRMED (no last_verified date; indicative only): " + ", ".join(sorted(fee_never_confirmed)))
if fee_stale:
    print("FEE CONFIRMATION OVERDUE (advisory, does not fail the job):\n- " + "\n- ".join(fee_stale))

if stale:
    print("STALE FEEDS (provider side):\n- " + "\n- ".join(stale))
if broken:
    print("RATE FEED DEGRADED:\n- " + "\n- ".join(broken))

if broken or (stale and now.hour == ALERT_HOUR_UTC and now.minute < 30):  # first run of the hour only, now that runs are every 30 min
    sys.exit(1)
if stale:
    print("Stale only - not failing this run; next staleness alert at %02d:00 UTC." % ALERT_HOUR_UTC)
    sys.exit(0)
print("Rate feeds healthy: mid_source=wise, live = " + ", ".join(LIVE) + "; board = " + ", ".join(BOARD))
