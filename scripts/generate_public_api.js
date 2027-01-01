#!/usr/bin/env node
/*
 * Generates the public rate API payload (api/v1/rates.json) from the same
 * provider model and live-rate logic the site itself uses, so the API never
 * drifts from what a visitor sees on nriremit.com.
 *
 * Why this exists rather than just publishing rates.json directly: rates.json
 * is an internal scraper-output file (raw fee/margin components, provider
 * IDs with no names, Instarem's amount-based "points" array, etc.) — a third
 * party would have to reimplement effectiveINR()/nriremitScore() themselves
 * to get a usable number. This script runs that same logic once, server-side,
 * at generation time, and writes a flat, documented, ready-to-use result.
 *
 * Run after scraper.py has refreshed rates.json (see .github/workflows/update-rates.yml).
 * Usage: node scripts/generate_public_api.js
 */

"use strict";

const vm = require("vm");
const fs = require("fs");
const path = require("path");

const ROOT = path.join(__dirname, "..");
const PROVIDERS_JS = path.join(ROOT, "assets", "providers.js");
const RATES_JSON = path.join(ROOT, "rates.json");
const OUT_DIR = path.join(ROOT, "api", "v1");
const OUT_PATH = path.join(OUT_DIR, "rates.json");

const REFERENCE_AMOUNTS_HKD = [1000, 5000, 10000, 25000, 50000, 100000];

function loadSandbox(ratesData) {
  const providersSrc = fs.readFileSync(PROVIDERS_JS, "utf8");
  const sandbox = {
    console,
    Date,
    Math,
    JSON,
    window: { __midRate: ratesData.mid_market_rate },
    // effectiveINR() falls back to reading a DOM input only when called with
    // no explicit amount; every call below passes one explicitly, so this
    // stub is never exercised but keeps the script from throwing if it were.
    document: { getElementById: () => ({ value: "0" }) },
  };
  vm.createContext(sandbox);
  vm.runInContext(providersSrc, sandbox);
  vm.runInContext(
    "liveOverrides = " +
      JSON.stringify(ratesData.providers) +
      ".reduce((a,p)=>{a[p.id]=p;return a;},{});",
    sandbox
  );
  return sandbox;
}

function buildProviderRecord(sandbox, id, ratesByAmount, ratesData) {
  const call = (expr) => vm.runInContext(expr, sandbox);
  const p = call(`PROVIDERS.find(x => x.id === ${JSON.stringify(id)})`);
  if (!p) return null;

  const quotes = {};
  for (const hkd of REFERENCE_AMOUNTS_HKD) {
    if (p.max_single_transfer_hkd && hkd > p.max_single_transfer_hkd) continue;
    const eff = call(
      `(function(){ const p = PROVIDERS.find(x => x.id === ${JSON.stringify(id)}); return effectiveINR(p, ${hkd}); })()`
    );
    if (!eff) continue;
    quotes[hkd] = {
      net_inr: round2(eff.net_inr),
      total_paid_hkd: round2(eff.paid),
      net_inr_equal_spend: round2(eff.value),
      effective_rate_inr_per_hkd: round4(eff.rate),
      fee_hkd: round2(eff.flat),
      fx_margin_pct: eff.margin == null ? null : round2(eff.margin),
    };
  }
  if (Object.keys(quotes).length === 0) return null;

  const score = call(
    `(function(){ const p = PROVIDERS.find(x => x.id === ${JSON.stringify(id)}); return nriremitScore(p); })()`
  );

  return {
    id: p.id,
    name: p.name,
    type: p.group === "bank" ? "bank" : "fintech",
    quotes,
    delivery_label: p.delivery_label || null,
    delivery_minutes: p.delivery_minutes != null ? p.delivery_minutes : null,
    max_single_transfer_hkd: p.max_single_transfer_hkd != null ? p.max_single_transfer_hkd : null,
    flags: {
      nre: !!p.nre,
      firc: !!p.firc,
      weekend_processing: !!p.weekend_processing,
      instant_imps: !!p.instant_imps,
      iam_smart: !!p.iam_smart,
      upi: !!p.upi,
      high_value_friendly: !!p.high_value_friendly,
    },
    hk_license: p.hk_license ? { entity: p.hk_license.entity, licence_no: p.hk_license.licence_no, regulator: p.hk_license.regulator } : null,
    nriremit_score: score ? score.total : null,
    checked: !!p.last_verified,
    ranked: !!p.last_verified && !p.manual_quote && !p.service_notice,
    last_verified: p.last_verified || null,
    service_notice: p.service_notice || null,
    live_source: ratesData_liveSourceFor(ratesByAmount, p.id),
    // A promo feed is a first-transfer price. Anyone republishing these figures
    // needs to know that, so it travels with the record (see developers.html).
    promo_label: (ratesData.providers.find((r) => r.id === id) || {}).promo_label || null,
    // Where the figure came from: the provider's own public quote feed, or a
    // third-party rate-comparison feed standing in for it (methodology.html).
    rate_source: (ratesData.providers.find((r) => r.id === id) || {}).via === "wise-comparison"
      ? "third_party_comparison_feed"
      : null,
    profile_url: `https://nriremit.com/remittance.html?provider=${encodeURIComponent(p.id)}`,
  };
}

// Pulls the live_source for the 10,000 HKD reference amount, the same amount
// the hourly feed itself tracks, for a simple top-level "is this a live
// number or a checked-by-hand one" signal.
function ratesData_liveSourceFor(ratesByAmount, id) {
  const q = ratesByAmount[id] && ratesByAmount[id][10000];
  return q ? q.live_source : null;
}

function round2(n) { return n == null ? null : Math.round(n * 100) / 100; }
function round4(n) { return n == null ? null : Math.round(n * 10000) / 10000; }

function main() {
  const ratesData = JSON.parse(fs.readFileSync(RATES_JSON, "utf8"));
  const sandbox = loadSandbox(ratesData);
  const ids = vm.runInContext("PROVIDERS.map(p => p.id)", sandbox);

  // Collect raw live_source per id/amount first (for ratesData_liveSourceFor),
  // by calling effectiveINR up front so buildProviderRecord can look it up.
  const ratesByAmount = {};
  for (const id of ids) {
    ratesByAmount[id] = {};
    for (const hkd of REFERENCE_AMOUNTS_HKD) {
      const eff = vm.runInContext(
        `(function(){ const p = PROVIDERS.find(x => x.id === ${JSON.stringify(id)}); return effectiveINR(p, ${hkd}); })()`,
        sandbox
      );
      if (eff) ratesByAmount[id][hkd] = { live_source: eff.live_source };
    }
  }

  const providers = [];
  for (const id of ids) {
    const rec = buildProviderRecord(sandbox, id, ratesByAmount, ratesData);
    if (rec) providers.push(rec);
  }

  // Best Value: same rule as remittance.html's isRankable() — checked
  // (last_verified) AND not reporting a service outage — among fintechs
  // (not bank board rates), highest net_inr_equal_spend at the 10,000 HKD reference
  // amount. Never crown an outage-flagged provider even if its last-known
  // figure would otherwise rank first (see remittance.html's isRankable()).
  const bestValue = providers
    .filter((p) => p.ranked && p.type === "fintech" && p.quotes[10000])
    .sort((a, b) => b.quotes[10000].net_inr_equal_spend - a.quotes[10000].net_inr_equal_spend)[0];

  const out = {
    schema_version: "v1",
    generated_at: new Date().toISOString().replace(/\.\d+Z$/, "Z"),
    source_updated_at: ratesData.updated_at,
    mid_market_rate: ratesData.mid_market_rate,
    mid_source: ratesData.mid_source,
    reference_amounts_hkd: REFERENCE_AMOUNTS_HKD,
    best_value_provider_id: bestValue ? bestValue.id : null,
    // Set when best_value_provider_id is ranked on a new-customer promo price.
    best_value_is_promo: !!(bestValue && bestValue.promo_label),
    providers,
    methodology_url: "https://nriremit.com/methodology.html",
    documentation_url: "https://nriremit.com/developers.html",
    attribution: "Data by nriremit.com. If you display these figures publicly, please link back to https://nriremit.com.",
    license: "Free to use for non-commercial and commercial display with attribution. No warranty of accuracy — always confirm with the provider before sending money. See methodology_url.",
  };

  fs.mkdirSync(OUT_DIR, { recursive: true });
  fs.writeFileSync(OUT_PATH, JSON.stringify(out, null, 2) + "\n");
  console.error(`Wrote ${OUT_PATH} (${providers.length} providers, best value: ${out.best_value_provider_id})`);
}

main();
