#!/usr/bin/env node
/*
 * Writes a plain-HTML rates table into remittance.html, between the
 * STATIC_RATES_TABLE_START/END markers, so the page has real comparison
 * content in the server-sent HTML for crawlers, no-JS visitors and slow
 * connections — not just a "Loading…" placeholder that only JS fills in.
 *
 * Reads api/v1/rates.json (built by generate_public_api.js, which must run
 * first) rather than recomputing anything, so this table can't drift from
 * the public API or the live interactive version — same source, same numbers.
 *
 * remittance.html's own render() hides #static-rates-fallback as soon as the
 * live JS version has something to show (see the "fallback" lookup in
 * render()), so a JS-enabled visitor never sees both at once.
 *
 * Run after scripts/generate_public_api.js. Usage: node scripts/generate_static_rates_table.js
 */

"use strict";

const fs = require("fs");
const path = require("path");

const ROOT = path.join(__dirname, "..");
const API_PATH = path.join(ROOT, "api", "v1", "rates.json");
const TARGET = path.join(ROOT, "remittance.html");
const START = "<!-- STATIC_RATES_TABLE_START -->";
const LD_START = "<!-- ITEMLIST_JSONLD_START -->";
const LD_END = "<!-- ITEMLIST_JSONLD_END -->";
const END = "<!-- STATIC_RATES_TABLE_END -->";
const REFERENCE_HKD = 10000;
const PROVIDER_PAGES = {wise:"rates-wise-hkd-inr-today.html",wu:"western-union-hkd-to-inr.html",ofx:"ofx-hkd-to-inr.html",mg:"moneygram-hkd-to-inr.html",wirebarley:"wirebarley-hkd-to-inr.html",currencyfair:"currencyfair-hkd-to-inr.html",panda:"panda-remit-review.html",hsbc:"hsbc-hk-to-india-remittance.html",hdfc:"hdfc-remitnow-hong-kong.html",federalbank:"federal-bank-nri-remittance-hong-kong.html"};

function esc(s) {
  return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}

function statusLabel(p) {
  if (p.service_notice) return '<span class="status-pill indicative" style="background:#fee2e2;color:#991b1b">⚠ Service outage reported</span>';
  const live = p.live_source === "api" || p.live_source === "api_promo";
  if (live) return '<span class="status-pill live">' + (p.ranked ? "Live" : "Live \u00b7 not ranked") + "</span>";
  if (!p.checked) return '<span class="status-pill indicative">Indicative</span>';
  return '<span class="status-pill checked">' + (p.ranked ? "Checked" : "Hand-checked \u00b7 not ranked") + "</span>";
}

function main() {
  const api = JSON.parse(fs.readFileSync(API_PATH, "utf8"));
  const rows = api.providers
    .filter((p) => p.quotes[String(REFERENCE_HKD)])
    .map((p) => ({ p, q: p.quotes[String(REFERENCE_HKD)] }))
    // Checked, non-outage providers first (ranked by what the recipient gets), then
    // indicative/unverified ones — same ordering rule as remittance.html's own
    // isRankable()-based sort, so the static table and the JS one never disagree.
    .sort((a, b) => {
      const aRank = a.p.ranked ? 0 : 1;
      const bRank = b.p.ranked ? 0 : 1;
      if (aRank !== bRank) return aRank - bRank;
      return b.q.net_inr_equal_spend - a.q.net_inr_equal_spend;
    });

  const genDate = new Date(api.generated_at);
  const genLabel = genDate.toISOString().slice(0, 16).replace("T", " ") + " UTC";

  let html = "";
  // Text version of the JS "HKD to INR snapshot today" box, so the best-rate summary is
  // in the server-sent HTML too (the JS box is filled in client-side).
  const ranked = rows.filter(({ p }) => p.ranked);
  if (ranked.length) {
    const bestNet = ranked[0];
    const bestRate = ranked.slice().sort((x, y) => y.q.effective_rate_inr_per_hkd - x.q.effective_rate_inr_per_hkd)[0];
    html += '<p class="static-summary"><strong>HKD to INR remittance rates today:</strong> sending HK$' + REFERENCE_HKD.toLocaleString("en-IN") +
      ", the best value for the total paid is " + esc(bestNet.p.name) + ": ₹" + Math.round(bestNet.q.net_inr).toLocaleString("en-IN") + " received for HK$" + bestNet.q.total_paid_hkd.toLocaleString("en-HK") + " paid" +
      ". The best effective exchange rate is " + bestRate.q.effective_rate_inr_per_hkd.toFixed(4) + " INR per HKD, from " + esc(bestRate.p.name) +
      ". " + rows.length + " providers compared below.</p>\n";
  }
  html += '<p class="status-legend">Static snapshot of all ' + rows.length + ' providers at HK$' + REFERENCE_HKD.toLocaleString("en-IN") + ', generated ' + genLabel + ' — enable JavaScript above for the interactive, filterable, any-amount comparison.</p>\n';
  html += '<table class="static-rates-table">\n';
  html += "  <tr><th>Provider</th><th>Status</th><th>You receive</th><th>Effective rate</th><th>Fee</th><th>Score</th></tr>\n";
  for (const { p, q } of rows) {
    html += "  <tr>\n";
    html += "    <td>" + (PROVIDER_PAGES[p.id] ? '<a href="' + PROVIDER_PAGES[p.id] + '">' + esc(p.name) + "</a>" : esc(p.name)) + (p.type === "bank" ? ' <span class="type-tag">bank</span>' : "") + "</td>\n";
    html += "    <td>" + statusLabel(p) + "</td>\n";
    html += "    <td>₹" + Math.round(q.net_inr).toLocaleString("en-IN") + "</td>\n";
    html += "    <td>" + q.effective_rate_inr_per_hkd.toFixed(4) + "</td>\n";
    html += "    <td>HK$" + q.fee_hkd.toFixed(2) + (q.total_paid_hkd > REFERENCE_HKD ? " on top" : "") + "</td>\n";
    html += "    <td>" + (p.nriremit_score != null ? p.nriremit_score.toFixed(1) : "—") + "</td>\n";
    html += "  </tr>\n";
  }
  html += "</table>\n";
  html += '<p class="status-legend">Mid-market rate used above: ' + api.mid_market_rate.toFixed(4) + '. Full methodology: <a href="methodology.html">how we check and rank these</a>. Free API of this same data: <a href="developers.html">developers.html</a>.</p>\n';

  // Machine-readable version of the same ranking (schema.org ItemList), from the same
  // api/v1/rates.json rows, so a crawler or an assistant reading the page gets the order
  // and the figures without parsing the table. Ranked providers only — the ones we rank
  // are the only ones the order is meaningful for.
  const ld = {
    "@context": "https://schema.org",
    "@type": "ItemList",
    name: "HKD to INR money transfer providers, ranked by rupees per HK$ paid on an order of HK$" + REFERENCE_HKD.toLocaleString("en-IN"),
    description:
      "Providers on a live rate feed or a dated hand check, ranked by rupees received per Hong Kong dollar paid, fees included. " +
      "Figures generated " + genLabel + ". Hand-typed and indicative figures are listed on the page but not ranked.",
    itemListOrder: "https://schema.org/ItemListOrderDescending",
    numberOfItems: ranked.length,
    itemListElement: ranked.map(({ p, q }, i) => ({
      "@type": "ListItem",
      position: i + 1,
      name: p.name,
      url: "https://nriremit.com/" + (PROVIDER_PAGES[p.id] || "remittance.html?provider=" + encodeURIComponent(p.id)),
      description:
        "₹" + Math.round(q.net_inr).toLocaleString("en-IN") + " received on HK$" + REFERENCE_HKD.toLocaleString("en-IN") +
        ", effective rate " + q.effective_rate_inr_per_hkd.toFixed(4) + " INR per HKD, fee HK$" + q.fee_hkd.toFixed(2) +
        (p.promo_label ? " (new-customer rate)" : ""),
    })),
  };
  // "<" can't appear raw inside a script element; JSON has no other way to close it either.
  const ldBlock = '<script type="application/ld+json">\n' +
    JSON.stringify(ld, null, 2).replace(/</g, "\\u003c") + "\n<\/script>";

  const full = fs.readFileSync(TARGET, "utf8");
  const startIdx = full.indexOf(START);
  const endIdx = full.indexOf(END);
  if (startIdx === -1 || endIdx === -1 || endIdx < startIdx) {
    throw new Error("Could not find STATIC_RATES_TABLE markers in " + TARGET);
  }
  const ldStartIdx = full.indexOf(LD_START);
  const ldEndIdx = full.indexOf(LD_END);
  if (ldStartIdx === -1 || ldEndIdx === -1 || ldEndIdx < ldStartIdx) {
    throw new Error("Could not find ITEMLIST_JSONLD markers in " + TARGET);
  }
  const before = full.slice(0, startIdx + START.length);
  const after = full.slice(endIdx);
  const next =
    before +
    "\n    <!-- Generated hourly by scripts/generate_static_rates_table.js from api/v1/rates.json.\n" +
    "         This is a plain-HTML snapshot for crawlers, no-JS visitors and slow connections.\n" +
    '         render() in the script below hides it as soon as the live, interactive version\n' +
    '         (#providers) has something to show — see the "static-rates-fallback" id. -->\n' +
    '    <div id="static-rates-fallback">\n' +
    html.replace(/^/gm, "      ").replace(/\n+$/, "\n") +
    "    </div>\n    " +
    after;

  const withLd =
    next.slice(0, next.indexOf(LD_START) + LD_START.length) +
    (ranked.length ? "\n" + ldBlock + "\n" : "") +
    next.slice(next.indexOf(LD_END));

  fs.writeFileSync(TARGET, withLd);
  console.error("Updated static rates table in " + TARGET + " (" + rows.length + " providers, " + ranked.length + " in ItemList)");
}

main();
