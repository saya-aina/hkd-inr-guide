# Cloudflare staleness watchdog

An independent alarm for the hourly rates job. It does not use GitHub Actions, so it still works when Actions is failing, disabled or silent. See worker.js for the logic and test.mjs for the tests (`node cloudflare/watchdog/test.mjs`).

**What it does.** Every 30 minutes it reads `rates.json` from the live site and from the repo's main branch. It emails you when `updated_at` is older than 3, 6, 12, 24, 48 or 72 hours (one email per threshold, not one every 30 minutes). The message says whether the job is not committing (repo also old) or the website is not deploying (repo fresh, site old). It also warns, at most four times a day, if the site cannot be read, the mid-market source has fallen back from Wise, or the Wise quote inside a fresh file is more than 6 hours old.

## Setup (Cloudflare dashboard, about 5 minutes)
1. Workers & Pages, Create, Create Worker, name it `nriremit-watchdog`, Deploy, then Edit code and paste worker.js.
2. Settings, Variables and Secrets, add these as secrets:
   - `BREVO_API_KEY` (the same key the daily alerts use)
   - `ALERT_SENDER_EMAIL` (the verified Brevo sender the daily alerts use)
   - `ALERT_TO` (your own email address)
   - optional `NTFY_TOPIC`: a long random topic name; install the ntfy app on your phone and subscribe to it for an instant push
   - optional `TEST_TOKEN`: any long random string, used only for the test below
3. Settings, Triggers, Cron Triggers: add `*/30 * * * *`.
4. Test the email path: `curl -H "Authorization: Bearer <TEST_TOKEN>" https://nriremit-watchdog.<your-subdomain>.workers.dev/test-alert` should return `{"sent":["email:201", ...]}` and an email should arrive.
5. Open the Worker URL in a browser (no token needed): it shows the current ages and whether it would alert right now.

## Notes
- Use a different Cloudflare account or a second alert address than the scheduler's if you want protection against a Cloudflare-side problem as well.
- The thresholds and the 30-minute interval are constants at the top of worker.js. If you change the cron interval, change `RUN_EVERY_H` to match.
