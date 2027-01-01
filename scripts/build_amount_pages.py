#!/usr/bin/env python3
"""Write real, dated ranking content into the amount / "best today" pages.

These pages were JavaScript-only ("Loading live rates…"), so Google and AI features saw
almost nothing. This fills the same container with a static ranking table and a short
computed summary from api/v1/rates.json. The page's own JS still replaces it for visitors.

Run after scripts/generate_public_api.js:  python3 scripts/build_amount_pages.py
Sets the sitemap lastmod for a page only when its content changed.
"""
import datetime, html, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://nriremit.com/"
d = json.loads((ROOT / "api/v1/rates.json").read_text(encoding="utf-8"))
facts = {k: v for k, v in json.loads((ROOT / "data/provider-facts.json").read_text(encoding="utf-8")).items() if not k.startswith("_")}
AS_OF = d["generated_at"][:10]
MID = d["mid_market_rate"]
AMOUNTS = d["reference_amounts_hkd"]
e = html.escape
PROV = d["providers"]
def inr(x): return "₹" + f"{x:,.0f}"
def hk(x): return f"HK${x:,.0f}"
def when(iso):
    t = datetime.date.fromisoformat(iso); return f"{t.day} {t.strftime('%B %Y')}"
def status(p):
    if p.get("service_notice"): return "Service outage reported"
    if not p["checked"]: return "Indicative"
    if p["live_source"] == "api_promo": return "Live · new customers"
    return "Live" if p["live_source"] == "api" else "Checked by hand"
def pname(p):
    f = facts.get(p["id"]); return f'<a href="{f["slug"]}">{e(p["name"])}</a>' if f else e(p["name"])

def eligible(a, flag=None):
    out = []
    for p in PROV:
        q = p["quotes"].get(str(a))
        if not q or p.get("service_notice") or p["max_single_transfer_hkd"] < a: continue
        if flag and not p["flags"][flag]: continue
        out.append((p, q))
    return out

def table(rows, a, extra_col=None):
    th = "<th>Provider</th><th>Recipient gets</th><th>Fee</th><th>FX margin</th><th>Speed</th><th>Status</th>"
    body = ""
    for p, q in rows:
        body += (f"<tr><td>{pname(p)}</td><td>{inr(q['net_inr'])}</td><td>HK${q['fee_hkd']:g}</td>"
                 f"<td>{q['fx_margin_pct']:g}%</td><td>{e(p['delivery_label'])}</td><td>{status(p)}</td></tr>\n")
    return f"<table><tr>{th}</tr>\n{body}</table>"

def notes(a):
    cap = [p for p in PROV if not p.get("service_notice") and p["max_single_transfer_hkd"] < a]
    out = [p for p in PROV if p.get("service_notice")]
    s = ""
    if cap: s += f"<p>Cannot carry {hk(a)} in one transfer (cap too low): " + ", ".join(f"{e(p['name'])} ({hk(p['max_single_transfer_hkd'])})" for p in cap) + ".</p>"
    if out: s += "<p>Not usable right now: " + ", ".join(e(p["name"]) for p in out) + " (service outage reported; see the comparison page).</p>"
    return s

def checked_best(a, flag=None):
    # `ranked`, not `checked`: hand-typed quotes are listed but never crowned
    # (same rule as remittance.html, the hero, the API and the alert email).
    r = [(p, q) for p, q in eligible(a, flag) if p.get("ranked")]
    return sorted(r, key=lambda x: -x[1]["net_inr"])

def summary(a, flag=None, label=""):
    cb = checked_best(a, flag)
    if not cb: return ""
    best, bq = cb[0]; worst, wq = cb[-1]
    gap = bq["net_inr"] - wq["net_inr"]
    promo = " on its new-customer rate (a first transfer only; returning customers normally pay more)" if best["live_source"] == "api_promo" else ""
    s = (f"<p><strong>{when(AS_OF)}:</strong> among the providers we rank — those on a live feed or a dated hand check{label} — sending {hk(a)} gets the most rupees with "
         f"{e(best['name'])}{promo}: about {inr(bq['net_inr'])} after a fee of HK${bq['fee_hkd']:g} and a {bq['fx_margin_pct']:g}% margin below the mid-market rate of {MID} INR per HKD.")
    if len(cb) > 1:
        s += f" The lowest of the {len(cb)} we rank at this amount is {e(worst['name'])} at {inr(wq['net_inr'])}, a gap of {inr(gap)} ({gap / wq['net_inr'] * 100:.1f}%)."
    s += f" The best-ranked provider's fee is {bq['fee_hkd'] / a * 100:.2f}% of the amount.</p>"
    return s

def winners_line():
    parts = []
    for a in AMOUNTS:
        cb = checked_best(a)
        if cb: parts.append(f"{hk(a)}: {e(cb[0][0]['name'])}" + (" (new customers)" if cb[0][0]["live_source"] == "api_promo" else ""))
    return ("<p><strong>Best ranked provider by amount today:</strong> " + "; ".join(parts) + ". "
            "Entries marked <em>new customers</em> are a first-transfer offer, not the standard price.</p>")

def block(inner):
    return f"<!-- STATIC_RANK_START -->\n{inner}\n<!-- STATIC_RANK_END -->"

AMT_PAGES = [10000, 50000, 100000]
PAGE_LABEL = {10000: "HK$5,000–10,000", 50000: "HK$25,000–50,000", 100000: "HK$100,000"}
WIN_PAGE = {"wise": "rates-wise-hkd-inr-today.html", "mg": "moneygram-hkd-to-inr.html", "ofx": "ofx-hkd-to-inr.html", "wirebarley": "wirebarley-hkd-to-inr.html"}

def pn_links(a):
    if a not in AMT_PAGES: return ""
    i = AMT_PAGES.index(a); parts = []
    if i > 0: parts.append(f'<a href="rates-hkd-to-inr-{AMT_PAGES[i-1]}.html">Previous: {PAGE_LABEL[AMT_PAGES[i-1]]} to INR</a>')
    if i < len(AMT_PAGES) - 1: parts.append(f'<a href="rates-hkd-to-inr-{AMT_PAGES[i+1]}.html">Next: {PAGE_LABEL[AMT_PAGES[i+1]]} to INR</a>')
    cb = checked_best(a)
    if cb and cb[0][0]["id"] in WIN_PAGE:
        parts.append(f'<a href="{WIN_PAGE[cb[0][0]["id"]]}">Winner today: {e(cb[0][0]["name"])}</a>')
    return "<p>" + " · ".join(parts) + "</p>"

PERSONA_PAGE = {"cheapest": "best-cheapest-hkd-to-inr-today.html",
                "fastest": "best-fastest-hkd-to-inr-today.html",
                "audit": "best-for-nre-today.html"}

def persona_row(a, self_slug=None):
    """Winner for each way of choosing, from the providers we rank at this amount.
    Cheapest = most rupees received. Fastest = shortest stated delivery, ties to most rupees.
    Best audit trail = NRE routing and an eFIRC, then most rupees."""
    ranked = checked_best(a)
    if not ranked: return ""
    audit = [r for r in ranked if r[0]["flags"]["nre"] and r[0]["flags"]["firc"]]
    picks = [
        ("cheapest", "Cheapest", ranked[0], inr(ranked[0][1]["net_inr"]) + " received"),
        ("fastest", "Fastest", sorted(ranked, key=lambda x: (x[0]["delivery_minutes"], -x[1]["net_inr"]))[0], None),
        ("audit", "Best audit trail", audit[0] if audit else None, "NRE and eFIRC"),
    ]
    cells = []
    for key, label, pick, detail in picks:
        if not pick:
            cells.append(f'<li><span class="persona-label">{label}</span><span class="persona-pick">'
                         f'No ranked provider qualifies at {hk(a)} today</span></li>')
            continue
        prov, q = pick
        name = e(prov["name"]) + (" (new customers)" if prov["live_source"] == "api_promo" else "")
        text = detail or e(prov["delivery_label"])
        href = PERSONA_PAGE[key]
        inner = (f'<span class="persona-pick">{name}</span><span class="persona-detail">{text}</span>')
        cells.append(f'<li><span class="persona-label">{label}</span>'
                     + (inner if href == self_slug else f'<a href="{href}">{inner}</a>') + "</li>")
    return (f'<ul class="persona-row">{"".join(cells)}</ul>\n'
            f'<p class="persona-foot">Winners at {hk(a)} among the providers we rank, '
            f'recalculated every 30 minutes. Speed is each provider\'s own stated time, not a measured one.</p>')

def amount_inner(a, flag=None, order=None, label="", self_slug=None):
    rows = sorted(eligible(a, flag), key=order or (lambda x: -x[1]["net_inr"]))
    return summary(a, flag, label) + "\n" + table(rows, a) + "\n" + notes(a) + ("\n" + winners_line() if not flag else "") + "\n" + (pn_links(a) if not flag and order is None else "")

def range_inner(amts):
    out = ""
    for a in amts:
        out += f"<h2>{hk(a)}</h2>\n" + summary(a) + "\n" + table(sorted(eligible(a), key=lambda x: -x[1]["net_inr"]), a) + "\n" + notes(a) + "\n"
    return out + winners_line() + "\n" + pn_links(amts[-1])

def wise_inner():
    w = next(p for p in PROV if p["id"] == "wise")
    rows = "".join(f"<tr><td>{hk(a)}</td><td>{inr(w['quotes'][str(a)]['net_inr'])}</td><td>HK${w['quotes'][str(a)]['fee_hkd']:g}</td><td>{w['quotes'][str(a)]['fx_margin_pct']:g}%</td></tr>\n" for a in AMOUNTS)
    return (f"<p><strong>{when(AS_OF)}:</strong> Wise uses the mid-market rate ({MID} INR per HKD) and charges a fee that scales with the amount. "
            f"Sending HK$10,000, the recipient gets about {inr(w['quotes']['10000']['net_inr'])}. Cap: {hk(w['max_single_transfer_hkd'])} per transfer. "
            f"Wise issues an eFIRC, processes at weekends and pays UPI. Last hand-checked {when(w['last_verified'])}.</p>"
            f"<table><tr><th>You send</th><th>Recipient gets</th><th>Fee</th><th>FX margin</th></tr>\n{rows}</table>"
            f'<p><a href="providers.html">All provider reviews</a> · <a href="compare.html">Head-to-head comparisons</a></p>')

PAGES = {
    "rates-hkd-to-inr-10000.html": lambda: range_inner([5000, 10000]),
    "rates-hkd-to-inr-50000.html": lambda: range_inner([25000, 50000]),
    "rates-hkd-to-inr-100000.html": lambda: amount_inner(100000),
    "best-cheapest-hkd-to-inr-today.html": lambda: amount_inner(10000, self_slug="best-cheapest-hkd-to-inr-today.html"),
    "best-fastest-hkd-to-inr-today.html": lambda: amount_inner(10000, order=lambda x: (x[0]["delivery_minutes"], -x[1]["net_inr"]), self_slug="best-fastest-hkd-to-inr-today.html"),
    "best-for-nre-today.html": lambda: amount_inner(10000, flag="nre", label=" that route to an NRE account", self_slug="best-for-nre-today.html"),
    "rates-wise-hkd-inr-today.html": wise_inner,
}
PERSONA = re.compile(r"(<!-- PERSONA_START -->).*?(<!-- PERSONA_END -->)", re.S)
# The amount the persona row is about, per page, and the page itself so it does not link to itself.
PERSONA_FOR = {"rates-hkd-to-inr-10000.html": 10000, "rates-hkd-to-inr-50000.html": 50000,
               "rates-hkd-to-inr-100000.html": 100000, "best-cheapest-hkd-to-inr-today.html": 10000,
               "best-fastest-hkd-to-inr-today.html": 10000, "best-for-nre-today.html": 10000}

CONT = re.compile(r'(<div id="(?:rankTable|provTable)">)(?:Loading live rates…|<!-- STATIC_RANK_START -->.*?<!-- STATIC_RANK_END -->)(</div>)', re.S)
MONTH = datetime.date.fromisoformat(AS_OF).strftime("%b %Y")
# Month stamp in the title. These pages are rebuilt every 30 minutes, so the month is
# always the current one; the stamp is replaced, never appended twice.
STAMP = re.compile(r",? \((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec) \d{4}\)|, (?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec) \d{4}")
TITLE = re.compile(r'(<title>|<meta property="og:title" content="|<meta name="twitter:title" content=")([^<"]+)')

def stamp_title(m):
    """Swap the vague "Today" for the actual month. Rebuilt every 30 minutes, so it stays
    current; an existing stamp is replaced rather than appended to. The brand suffix is
    dropped when the result would run past roughly what Google shows."""
    head, sep, brand = STAMP.sub("", m.group(2)).partition(" | ")
    head = head.replace(" Today:", ":").replace(" Today", "") + f", {MONTH}"
    if len(head + sep + brand) > 65: sep = brand = ""
    return m.group(1) + head + sep + brand

TS = re.compile(r'(<p class="updated" id="tsLine">)[^<]*(</p>)')

sm_path = ROOT / "sitemap.xml"; sm = sm_path.read_text(encoding="utf-8")
for slug, fn in PAGES.items():
    path = ROOT / slug; old = path.read_text(encoding="utf-8")
    new, n = CONT.subn(lambda m: m.group(1) + block(fn()) + m.group(2), old)
    if n != 1: raise SystemExit(f"{slug}: container not found ({n})")
    if slug in PERSONA_FOR:
        row = persona_row(PERSONA_FOR[slug], slug)
        new, k = PERSONA.subn(lambda m: m.group(1) + "\n" + row + "\n" + m.group(2), new)
        if k != 1: raise SystemExit(f"{slug}: persona markers not found ({k})")
    new = TITLE.sub(stamp_title, new)
    new = TS.sub(lambda m: m.group(1) + f"Updated {when(AS_OF)}. Live rates refresh every 30 minutes; figures are indicative, not a quote." + m.group(2), new)
    if new == old: continue
    path.write_text(new, encoding="utf-8")
    pat = re.compile(r"(<loc>" + re.escape(SITE + slug) + r"</loc><lastmod>)[0-9-]+(</lastmod>)")
    sm = pat.sub(lambda m: m.group(1) + AS_OF + m.group(2), sm)
    print("wrote", slug)
sm_path.write_text(sm, encoding="utf-8")
