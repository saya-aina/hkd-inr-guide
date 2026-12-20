// Run: node cloudflare/watchdog/test.mjs   (no dependencies)
import assert from "node:assert/strict";
import { decide } from "./worker.js";

const H = 3600000;
const base = Date.parse("2026-12-20T07:10:00Z");          // 07:10 UTC: not a six-hourly slot
const doc = (hAgo, extra = {}) => ({ ok: true, doc: { updated_at: new Date(base - hAgo * H).toISOString(), mid_source: "wise", providers: [{ id: "wise", fetched_at: new Date(base - hAgo * H).toISOString() }], ...extra } });

// fresh data: silent
assert.equal(decide(base, doc(0.5), doc(0.5)).alerts.length, 0);
// just under 3 h: silent; 3.1 h: one WARN; 3.7 h (next run): silent again
assert.equal(decide(base, doc(2.9), doc(2.9)).alerts.length, 0);
assert.deepEqual(decide(base, doc(3.1), doc(3.1)).alerts.map((a) => a.key), ["stale-3"]);
assert.equal(decide(base, doc(3.7), doc(3.7)).alerts.length, 0);
// 6.2 h: CRITICAL, says the job is not committing
let r = decide(base, doc(6.2), doc(6.2));
assert.equal(r.alerts[0].level, "CRITICAL"); assert.match(r.alerts[0].text, /not committing/);
// repo fresh, site old: says deploy problem
r = decide(base, doc(6.2), doc(0.4));
assert.match(r.alerts[0].text, /not deploying/);
// site unreachable alerts only in a six-hourly slot
assert.equal(decide(base, { ok: false, error: "HTTP 522" }, doc(0.5)).alerts.length, 0);
const slot = Date.parse("2026-12-20T06:10:00Z");
assert.deepEqual(decide(slot, { ok: false, error: "HTTP 522" }, { ok: true, doc: { updated_at: new Date(slot - 0.5 * H).toISOString() } }).alerts.map((a) => a.key), ["site-unreachable"]);
// mid_source fallback is reported in a six-hourly slot only
const fresh = (t) => ({ ok: true, doc: { updated_at: new Date(t - 0.5 * H).toISOString(), mid_source: "currency-api", providers: [] } });
assert.equal(decide(base, fresh(base), fresh(base)).alerts.length, 0);
assert.deepEqual(decide(slot, fresh(slot), fresh(slot)).alerts.map((a) => a.key), ["mid-source"]);
// garbage timestamp never throws
assert.doesNotThrow(() => decide(base, { ok: true, doc: { updated_at: "nonsense" } }, { ok: false, error: "x" }));
console.log("watchdog decide(): all tests passed");
