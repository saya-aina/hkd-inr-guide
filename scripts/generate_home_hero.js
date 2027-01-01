#!/usr/bin/env node
/*
 * Writes the homepage hero's "top 3 providers" panel into index.html, between the
 * HERO_QUOTES_START/END markers, so the first thing a visitor (or crawler, or
 * no-JS reader) sees is three real INR figures — never a blank "—" waiting on JS.
 *
 * Reads api/v1/rates.json (built by generate_public_api.js, which must run first)
 * and recomputes nothing, so the hero can't drift from the public API or from the
 * interactive comparison on remittance.html.
 *
 * Ranking rule — deliberately the same as the rest of the site:
 *   - only providers marked `ranked` (verified, dated, and not a hand-typed quote) are ranked;
 *   - providers with a service_notice (reported outage) are never ranked;
 *   - banks are excluded from the top 3, matching the homepage widget's old
 *     `!p.group` rule and the API's best_value_provider_id rule.
 * Indicative / unverified providers are never promoted to the hero, however good
 * their raw number looks.
 *
 * Savings badge — "+₹X more than HSBC HK": the best ranked provider's net INR minus
 * HSBC's net INR for the same amount. HSBC is a published board rate (not a quote),
 * and the copy says so. The badge is omitted entirely if HSBC is missing, unchecked,
 * has a service notice, or the saving is not positive — it never claims a saving
 * that isn't there.
 *
 * The inline script in index.html re-renders the same markup client-side when the
 * visitor changes the amount; keep the class names and structure here in step with
 * renderHero() there.
 *
 * Run after scripts/generate_public_api.js. Usage: node scripts/generate_home_hero.js
 */

"use strict";

const fs = require("fs");
const path = require("path");

const ROOT = path.join(__dirname, "..");
const API_PATH = path.join(ROOT, "api", "v1", "rates.json");
const TARGET = path.join(ROOT, "index.html");
const START = "<!-- HERO_QUOTES_START -->";
const END = "<!-- HERO_QUOTES_END -->";
const REFERENCE_HKD = 10000;
const TOP_N = 3;
const BASELINE_ID = "hsbc";
const BASELINE_LABEL = "HSBC HK";
const PROVIDER_PAGES = {
  wise: "rates-wise-hkd-inr-today.html",
  wu: "western-union-hkd-to-inr.html",
  ofx: "ofx-hkd-to-inr.html",
  mg: "moneygram-hkd-to-inr.html",
  wirebarley: "wirebarley-hkd-to-inr.html",
  currencyfair: "currencyfair-hkd-to-inr.html",
  panda: "panda-remit-review.html",
};

function esc(s) {
  return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}
const inr = (n) => "₹" + Math.round(n).toLocaleString("en-IN");

function isRankable(p) {
  return p.ranked && !p.service_notice;
}

function pill(p) {
  // A promo feed is a first-transfer price, not the standard one: never let it
  // render as a plain "Live" rate here (keep in step with renderHero() in index.html).
  if (p.live_source === "api_promo") return '<span class="status-pill promo">New customers</span>';
  return p.live_source === "api"
    ? '<span class="status-pill live">Live</span>'
    : '<span class="status-pill checked">Checked</span>';
}

function main() {
  const api = JSON.parse(fs.readFileSync(API_PATH, "utf8"));
  const key = String(REFERENCE_HKD);

  const ranked = api.providers
    .filter((p) => p.type !== "bank" && isRankable(p) && p.quotes[key])
    .map((p) => ({ p, q: p.quotes[key] }))
    .sort((a, b) => b.q.net_inr_equal_spend - a.q.net_inr_equal_spend)
    .slice(0, TOP_N);
  if (!ranked.length) throw new Error("No checked providers to show in the hero — refusing to write an empty panel");

  const base = api.providers.find((p) => p.id === BASELINE_ID);
  const baseQ = base && isRankable(base) ? base.quotes[key] : null;
  const saving = baseQ ? ranked[0].q.net_inr_equal_spend - baseQ.net_inr_equal_spend : 0;

  let html = '<div id="heroQuotes" data-amount="' + REFERENCE_HKD + '">\n';
  if (saving > 0) {
    const promoTop = ranked[0].p.live_source === "api_promo";
    html += '  <p class="hq-save"><strong>+' + inr(saving) + "</strong> more than " + BASELINE_LABEL +
      '\'s board rate today <span class="hq-save-sub">(' + esc(ranked[0].p.name) +
      (promoTop ? "'s new-customer rate" : "") + " vs " + BASELINE_LABEL + ", fees included)</span></p>\n";
  }
  html += '  <ol class="hq-list">\n';
  ranked.forEach(({ p, q }, i) => {
    const name = PROVIDER_PAGES[p.id] ? '<a href="' + PROVIDER_PAGES[p.id] + '">' + esc(p.name) + "</a>" : esc(p.name);
    html += '    <li class="hq-row' + (i === 0 ? " hq-best" : "") + '">\n';
    html += '      <span class="hq-rank">' + (i + 1) + "</span>\n";
    html += '      <div class="hq-main"><span class="hq-name">' + name + "</span>" + pill(p) +
      '<span class="hq-meta">Fee HK$' + q.fee_hkd.toFixed(2) + (q.total_paid_hkd > REFERENCE_HKD ? " on top · " : " included · ") + esc(p.delivery_label) + "</span></div>\n";
    html += '      <div class="hq-amt"><span class="hq-inr">' + inr(q.net_inr) + '</span><span class="hq-rate">' +
      q.effective_rate_inr_per_hkd.toFixed(4) + " per HK$</span></div>\n";
    html += "    </li>\n";
  });
  html += "  </ol>\n";
  const gen = new Date(api.generated_at).toISOString().slice(0, 16).replace("T", " ") + " UTC";
  if (ranked.some((r) => r.p.live_source === "api_promo")) {
    html += '  <p class="hq-promo-note">Rates marked <strong>New customers</strong> are a first-transfer offer. Returning customers normally pay more.</p>\n';
  }
  html += '  <p class="hq-foot">Rates generated ' + gen + " · mid-market " + api.mid_market_rate.toFixed(4) +
    " · indicative, not a quote</p>\n";
  html += "</div>";

  const full = fs.readFileSync(TARGET, "utf8");
  const s = full.indexOf(START);
  const e = full.indexOf(END);
  if (s === -1 || e === -1 || e < s) throw new Error("Could not find HERO_QUOTES markers in " + TARGET);
  const next =
    full.slice(0, s + START.length) +
    "\n<!-- Generated hourly by scripts/generate_home_hero.js from api/v1/rates.json. The inline script\n" +
    "     below re-renders this panel when the visitor changes the amount (keep markup in step). -->\n" +
    html + "\n" +
    full.slice(e);
  fs.writeFileSync(TARGET, next);
  console.error("Updated homepage hero in " + TARGET + " (top " + ranked.length + ": " + ranked.map((r) => r.p.id).join(", ") +
    (saving > 0 ? "; saving vs " + BASELINE_ID + " = " + Math.round(saving) : "; no saving badge") + ")");
}

main();
