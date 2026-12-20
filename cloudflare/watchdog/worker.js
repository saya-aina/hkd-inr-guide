// Cloudflare Worker: independent staleness watchdog for the hourly rates job.
//
// Why it exists: the repo's own health check only emails when the hourly job RUNS and FAILS. If the job
// stops running, or fails early so rates.json is never committed (19-20 Dec 2026), nothing fires. This Worker
// does not depend on GitHub Actions at all. It reads the public rates.json twice (the live site and the
// repo's main branch), and emails you when the data is older than it should be.
//
// Stateless on purpose: each alert fires only when the age crosses a threshold during this 30-minute run, so
// a stalled job gives about one email per threshold (3, 6, 12, 24, 48, 72 hours), not one every 30 minutes.
//
// Secrets (Worker settings, never in this file):
//   BREVO_API_KEY       same Brevo account the daily alerts use
//   ALERT_SENDER_EMAIL  the verified Brevo sender already used for alerts
//   ALERT_TO            where the alert goes (the owner's address)
// Optional:
//   NTFY_TOPIC          ntfy.sh topic for an instant phone push (pick a long random name)
//   TEST_TOKEN          lets you call /test-alert with "Authorization: Bearer <token>" to prove email works
// Cron trigger (UTC): "*/30 * * * *"

const SITE_URL = "https://nriremit.com/rates.json";
const REPO_URL = "https://raw.githubusercontent.com/saya-aina/hkd-inr-guide/main/rates.json";
const ACTIONS_URL = "https://github.com/saya-aina/hkd-inr-guide/actions/workflows/update-rates.yml";
const THRESHOLDS_H = [3, 6, 12, 24, 48, 72];
const RUN_EVERY_H = 0.5;
const WINDOW_H = RUN_EVERY_H + 0.05;      // small overlap so a late cron never skips a threshold
const WISE_MAX_AGE_H = 6;                 // same limit as scripts/check_rates_health.py

function ageHours(ts, nowMs) {
  const t = Date.parse(ts);
  return Number.isFinite(t) ? (nowMs - t) / 3600000 : null;
}

function crossed(age) {
  if (age == null) return null;
  for (const t of THRESHOLDS_H) if (age >= t && age < t + WINDOW_H) return t;
  return null;
}

function wiseAge(doc, nowMs) {
  const w = doc && Array.isArray(doc.providers) ? doc.providers.find((p) => p.id === "wise") : null;
  return w && w.fetched_at ? ageHours(w.fetched_at, nowMs) : null;
}

// Pure decision function (tested in test.mjs). site and repo are { ok, doc, error } objects.
export function decide(nowMs, site, repo) {
  const alerts = [];
  const hour = new Date(nowMs).getUTCHours();
  const minute = new Date(nowMs).getUTCMinutes();
  const sixHourly = hour % 6 === 0 && minute < 30;   // at most 4 reminders a day for conditions with no age

  const siteAge = site.ok ? ageHours(site.doc.updated_at, nowMs) : null;
  const repoAge = repo.ok ? ageHours(repo.doc.updated_at, nowMs) : null;

  if (!site.ok && sixHourly) {
    alerts.push({ key: "site-unreachable", level: "CRITICAL", text: "Could not read https://nriremit.com/rates.json (" + site.error + "). The site may be down or blocked." });
  }
  const sc = crossed(siteAge);
  if (sc != null) {
    const where = repoAge != null && repoAge < siteAge - 1
      ? "The repo's rates.json is newer (" + repoAge.toFixed(1) + " h old), so the data is being committed but the website is not deploying it. Check GitHub Pages (pages-build-deployment runs) and Cloudflare caching."
      : "The repo's rates.json is also old" + (repoAge != null ? " (" + repoAge.toFixed(1) + " h)" : "") + ", so the hourly job is not committing. Open the workflow run list, look for red runs or no runs, and read the failing step.";
    alerts.push({ key: "stale-" + sc, level: sc >= 6 ? "CRITICAL" : "WARN", text: "Live rates are " + siteAge.toFixed(1) + " hours old (updated_at " + site.doc.updated_at + "). " + where });
  }
  if (site.ok && sixHourly) {
    if (site.doc.mid_source && site.doc.mid_source !== "wise") {
      alerts.push({ key: "mid-source", level: "WARN", text: "Mid-market source is '" + site.doc.mid_source + "', not 'wise': the Wise feed has fallen back." });
    }
    const wa = wiseAge(site.doc, nowMs);
    if (wa != null && wa > WISE_MAX_AGE_H && (siteAge == null || siteAge < THRESHOLDS_H[0])) {
      alerts.push({ key: "wise-stale", level: "WARN", text: "The Wise quote inside rates.json is " + wa.toFixed(1) + " hours old although the file itself is fresh." });
    }
  }
  return { siteAge, repoAge, alerts };
}

async function readJson(url, nowMs) {
  try {
    const r = await fetch(url + "?cb=" + nowMs, { headers: { "cache-control": "no-cache" }, cf: { cacheTtl: 0 } });
    if (!r.ok) return { ok: false, error: "HTTP " + r.status };
    const doc = await r.json();
    if (!doc || !doc.updated_at) return { ok: false, error: "no updated_at in JSON" };
    return { ok: true, doc };
  } catch (e) {
    return { ok: false, error: String(e && e.message || e) };
  }
}

function render(result) {
  const top = result.alerts.reduce((a, x) => (x.level === "CRITICAL" ? "CRITICAL" : a), "WARN");
  const subject = "[nriremit " + top + "] " + result.alerts.map((a) => a.key).join(", ");
  const lines = result.alerts.map((a) => "- " + a.level + ": " + a.text);
  const text = lines.join("\n") + "\n\nFirst steps:\n1. Open " + ACTIONS_URL + " and read the newest run.\n2. If the runs are green but old, run the workflow by hand (Run workflow).\n3. If there are no runs, check the Cloudflare Worker nriremit-scheduler logs and that its GITHUB_TOKEN has not expired.\n\nSent by the nriremit-watchdog Worker, independent of GitHub Actions.";
  return { subject, text };
}

async function notify(env, subject, text) {
  const sent = [];
  if (env.BREVO_API_KEY && env.ALERT_SENDER_EMAIL && env.ALERT_TO) {
    const r = await fetch("https://api.brevo.com/v3/smtp/email", {
      method: "POST",
      headers: { "api-key": env.BREVO_API_KEY, accept: "application/json", "content-type": "application/json" },
      body: JSON.stringify({ sender: { email: env.ALERT_SENDER_EMAIL, name: "nriremit watchdog" }, to: [{ email: env.ALERT_TO }], subject, textContent: text }),
    });
    sent.push("email:" + r.status);
  }
  if (env.NTFY_TOPIC) {
    const r = await fetch("https://ntfy.sh/" + encodeURIComponent(env.NTFY_TOPIC), { method: "POST", headers: { Title: subject, Priority: "high" }, body: text });
    sent.push("ntfy:" + r.status);
  }
  return sent;
}

async function run(env) {
  const now = Date.now();
  const [site, repo] = await Promise.all([readJson(SITE_URL, now), readJson(REPO_URL, now)]);
  const result = decide(now, site, repo);
  let sent = [];
  if (result.alerts.length) { const m = render(result); sent = await notify(env, m.subject, m.text); }
  return { at: new Date(now).toISOString(), siteAgeH: result.siteAge, repoAgeH: result.repoAge, alerts: result.alerts.map((a) => a.key), sent };
}

export default {
  async scheduled(event, env, ctx) { ctx.waitUntil(run(env).then((r) => console.log(JSON.stringify(r)))); },
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === "/test-alert") {
      if (!env.TEST_TOKEN || request.headers.get("authorization") !== "Bearer " + env.TEST_TOKEN) return new Response("forbidden", { status: 403 });
      const sent = await notify(env, "[nriremit TEST] watchdog email check", "If you can read this, the watchdog can reach you.");
      return Response.json({ sent });
    }
    const now = Date.now();
    const [site, repo] = await Promise.all([readJson(SITE_URL, now), readJson(REPO_URL, now)]);
    const r = decide(now, site, repo);
    return Response.json({ siteAgeH: r.siteAge, repoAgeH: r.repoAge, wouldAlertNow: r.alerts.map((a) => a.key) });
  },
};
