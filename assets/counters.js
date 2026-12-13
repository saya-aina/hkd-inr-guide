// Public usage counters: "comparisons run this month" and "INR saved vs a bank" on the homepage
// hero, backed by the Cloudflare Worker in cloudflare/counters/. Set COUNTER_API to the Worker's
// URL (see cloudflare/counters/README.md). Left blank, every function here is a silent no-op —
// nothing on the page depends on this loading or succeeding.
var COUNTER_API = "https://nriremit-counters.bangera-vinod.workers.dev";

// Called once per page view from remittance.html, after the comparison table has rendered with
// a real amount and at least one checked provider and one bank board-rate provider to compare
// against. savedInr is the recipient-side INR difference between the best checked provider and
// a representative bank board rate, for the amount currently entered — i.e. "what you'd have
// gotten with a bank instead, for this same transfer, today."
function recordComparison(savedInr) {
  if (!COUNTER_API) return;
  try {
    const body = JSON.stringify({ type: "comparison", saved_inr: Math.round(savedInr) || 0 });
    // Not sendBeacon: it always sends credentials, so a cross-origin JSON beacon is blocked unless
    // the Worker returns Access-Control-Allow-Credentials. fetch with keepalive sends none.
    fetch(COUNTER_API.replace(/\/$/, "") + "/event", { method: "POST", headers: { "Content-Type": "application/json" }, body, keepalive: true }).catch(function () {});
  } catch (e) { /* best-effort only */ }
}

// Called from index.html to populate the hero stats strip. Fails silently (leaves the strip
// hidden) if the Worker isn't configured, unreachable, or returns nothing useful.
function loadCounterStats(onStats) {
  if (!COUNTER_API) return;
  try {
    fetch(COUNTER_API.replace(/\/$/, "") + "/stats")
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (d) { if (d) onStats(d); })
      .catch(function () {});
  } catch (e) { /* best-effort only */ }
}
