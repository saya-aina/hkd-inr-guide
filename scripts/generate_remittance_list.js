#!/usr/bin/env node
/*
 * Pre-renders the interactive comparison on remittance.html (the snapshot box,
 * the provider cards and the hero "They receive" widget) into the served HTML,
 * so the page is not blank until JavaScript runs.
 *
 * Parity by construction: instead of re-implementing the card/ranking logic,
 * this loads the page's OWN scripts (midrate.js, providers.js, the inline
 * render()) in jsdom against the local rates.json, lets them render exactly as a
 * visitor's browser would, and copies the result back into the file. Whatever
 * the page's JS does, the server-sent HTML matches it. When the visitor's JS
 * runs it simply re-renders over the same content.
 *
 * Needs jsdom (CI: `npm install --no-save jsdom@24`). Run after the scraper has
 * written rates.json. Usage: node scripts/generate_remittance_list.js [--check]
 *   --check  exit 1 if remittance.html would change (no write)
 */
"use strict";

const fs = require("fs");
const path = require("path");
const vm = require("vm");

let JSDOM, VirtualConsole;
try { ({ JSDOM, VirtualConsole } = require("jsdom")); }
catch (e) { console.error("jsdom not installed: run `npm install --no-save jsdom@24`"); process.exit(2); }

const ROOT = path.join(__dirname, "..");
const TARGET = path.join(ROOT, "remittance.html");
const CHECK = process.argv.includes("--check");

function between(html, id, startTag, endTag, inner) {
  const a = html.indexOf(startTag), b = html.indexOf(endTag);
  if (a < 0 || b < 0 || b < a) throw new Error("markers for " + id + " missing in remittance.html");
  return html.slice(0, a + startTag.length) + inner + html.slice(b);
}

// Replace the text/HTML content of a simple single-line element: <tag ... id="ID" ...>CONTENT</tag>
function setElement(html, id, tag, inner) {
  const re = new RegExp("(<" + tag + "\\b[^>]*\\bid=\"" + id + "\"[^>]*>)([\\s\\S]*?)(</" + tag + ">)");
  if (!re.test(html)) throw new Error("element #" + id + " not found");
  return html.replace(re, (_, o, _old, c) => o + inner + c);
}

async function main() {
  const html = fs.readFileSync(TARGET, "utf8");
  const vc = new VirtualConsole();
  vc.on("jsdomError", (e) => console.error("jsdom:", String(e.message).slice(0, 200)));
  // Start the page from an EMPTY pre-render region, so we capture what the page's JS renders
  // itself rather than echoing the previous run's output (and the wait below is for a real render).
  const blank = html
    .replace(/(<!-- PRERENDER_SNAPSHOT_START -->)[\s\S]*?(<!-- PRERENDER_SNAPSHOT_END -->)/, "$1$2")
    .replace(/(<!-- PRERENDER_PROVIDERS_START -->)[\s\S]*?(<!-- PRERENDER_PROVIDERS_END -->)/, "$1$2");
  const dom = new JSDOM(blank, { url: "https://nriremit.com/remittance.html", runScripts: "outside-only", pretendToBeVisual: true, virtualConsole: vc });
  const w = dom.window;
  const ctx = dom.getInternalVMContext();
  w.__PRERENDER = true; // page must not bake relative quote ages into the static HTML

  // Same-origin fetch of rates.json only; anything else (jsdelivr fallback etc.) fails closed.
  w.fetch = async (u) => {
    const clean = String(u).split("?")[0];
    const f = path.join(ROOT, clean);
    if (clean !== "rates.json" || !fs.existsSync(f)) return { ok: false, status: 404, json: async () => ({}) };
    const data = JSON.parse(fs.readFileSync(f, "utf8"));
    return { ok: true, status: 200, json: async () => data };
  };
  // counters.js / analytics.js are network side effects; stub the one function render() calls.
  new vm.Script("function recordComparison(){}").runInContext(ctx);

  for (const s of w.document.querySelectorAll("script")) {
    const src = s.getAttribute("src");
    if (s.type && s.type !== "text/javascript") continue; // JSON-LD
    if (src && /analytics\.js|counters\.js/.test(src)) continue;
    const code = src ? fs.readFileSync(path.join(ROOT, src), "utf8") : s.textContent;
    new vm.Script(code, { filename: src || "inline" }).runInContext(ctx);
  }

  const d = w.document;
  for (let i = 0; i < 100 && !d.querySelector("#providers .provider-card"); i++) await new Promise((r) => setTimeout(r, 50));
  const cards = d.querySelectorAll("#providers .provider-card").length;
  if (!cards) throw new Error("page JS rendered no provider cards; refusing to write an empty pre-render");
  if (!/updated \d/.test(d.getElementById("midRateLabel").textContent)) {
    // Fallback/approximate mid rate means rates.json was stale or unreadable: do not bake a guess into the page.
    throw new Error("mid-market rate not loaded from fresh rates.json (" + d.getElementById("midRateLabel").textContent + "); refusing to pre-render");
  }

  let out = html;
  out = between(out, "snapshot", "<!-- PRERENDER_SNAPSHOT_START -->", "<!-- PRERENDER_SNAPSHOT_END -->", d.getElementById("snapshot").innerHTML);
  out = between(out, "providers", "<!-- PRERENDER_PROVIDERS_START -->", "<!-- PRERENDER_PROVIDERS_END -->", d.getElementById("providers").innerHTML);
  out = setElement(out, "providerMeta", "p", d.getElementById("providerMeta").innerHTML);
  out = setElement(out, "midRateLabel", "span", d.getElementById("midRateLabel").innerHTML);
  out = setElement(out, "widgetRateChip", "div", d.getElementById("widgetRateChip").innerHTML);
  out = setElement(out, "widgetReceiveDisplay", "div", d.getElementById("widgetReceiveDisplay").innerHTML);
  out = setElement(out, "widgetBestVia", "span", d.getElementById("widgetBestVia").innerHTML);

  // The static fallback table duplicates what is now in the cards; the page JS already hides it, so
  // hide it from the first paint too (still in the HTML for crawlers, same as before).
  out = out.replace(/<div id="static-rates-fallback"(?![^>]*display:none)/, '<div id="static-rates-fallback" style="display:none"');

  if (out === html) { console.log("remittance.html pre-render unchanged (" + cards + " cards)"); return; }
  if (CHECK) { console.log("remittance.html pre-render is out of date"); process.exit(1); }
  fs.writeFileSync(TARGET, out);
  console.log("remittance.html pre-rendered: " + cards + " provider cards, " + d.getElementById("midRateLabel").textContent);
}

main().catch((e) => { console.error("generate_remittance_list:", e.message); process.exit(1); });
