#!/usr/bin/env python3
"""Build provider pages and the Providers / Compare hubs from data/provider-facts.json
and api/v1/rates.json. Output is plain static HTML (no JS needed for the answer), so
crawlers and Google's AI features read the same numbers a visitor sees.

Run hourly after scripts/generate_public_api.js:  python3 scripts/build_provider_pages.py
Rewrites a page, and bumps its sitemap lastmod, only when the content changed.
"""
import datetime, html, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://nriremit.com/"
rates = json.loads((ROOT / "api/v1/rates.json").read_text(encoding="utf-8"))
facts = json.loads((ROOT / "data/provider-facts.json").read_text(encoding="utf-8"))
facts = {k: v for k, v in facts.items() if not k.startswith("_")}
banks = {k: v for k, v in json.loads((ROOT / "data/bank-facts.json").read_text(encoding="utf-8")).items() if not k.startswith("_")}
P = {p["id"]: p for p in rates["providers"]}
AS_OF = rates["generated_at"][:10]
MID = rates["mid_market_rate"]
e = html.escape

def fmt_date(iso):
    d = datetime.date.fromisoformat(iso)
    return f"{d.day} {d.strftime('%B %Y')}"

def inr(x): return "₹" + f"{x:,.0f}"
def hk(x): return f"HK${x:,.0f}"

# ---- shared chrome, taken from index.html so nav/footer never drift ----
idx = (ROOT / "index.html").read_text(encoding="utf-8")
NAV = re.search(r'<div class="nav-wrap">.*?</nav>(?:\s*<script[^>]*></script>)*\s*</div>', idx, re.S).group(0).replace(' class="active"', "")
FOOT = re.search(r"<footer class=\"site\">.*?</footer>", idx, re.S).group(0)
HEAD_ASSETS = '''<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&family=Caveat:wght@500;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/site.css">
  <link rel="icon" href="/favicon.ico" sizes="any">
  <link rel="icon" type="image/png" sizes="32x32" href="/assets/favicon-32.png">
  <link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<script src="assets/analytics.js" defer></script>'''

def ld(obj): return '<script type="application/ld+json">\n' + json.dumps(obj, indent=2, ensure_ascii=False) + "\n</script>"

def page(slug, title, desc, eyebrow, h1, sub, body, faqs, crumbs, published, modified, extra_schema=None):
    url = SITE + slug
    nav = NAV.replace('<a href="providers.html" class="nav-prov">', '<a href="providers.html" class="nav-prov active">') if slug != "compare.html" else NAV
    schema = [ld({"@context": "https://schema.org", "@type": "Article", "headline": h1, "description": desc,
                  "datePublished": published, "dateModified": modified, "mainEntityOfPage": url,
                  "author": {"@type": "Organization", "name": "nriremit"},
                  "publisher": {"@type": "Organization", "name": "nriremit", "logo": {"@type": "ImageObject", "url": SITE + "logo.png"}}})]
    if faqs:
        schema.append(ld({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a)}} for q, a in faqs]}))
    schema.append(ld({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u} for i, (n, u) in enumerate(crumbs)]}))
    if extra_schema:
        schema.append(ld(extra_schema))
    faq_html = ""
    if faqs:
        faq_html = '<h2 id="faq">Frequently asked questions</h2>\n' + "\n".join(f"<p><strong>{e(q)}</strong><br>{a}</p>" for q, a in faqs)
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="nriremit">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}assets/og-default.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="@nriremit">
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(desc)}">
<meta name="twitter:image" content="{SITE}assets/og-default.png">
{HEAD_ASSETS}
<link rel="canonical" href="{url}">
{chr(10).join(schema)}
</head>
<body>

{nav}
<main id="main">
<div class="wrap">

<div class="page-head">
  <div class="eyebrow">{e(eyebrow)}</div>
  <h1>{h1}</h1>
  <p class="sub">{sub}</p>
</div>

<div class="legal">
{body}
{faq_html}
</div>
</div>

</main>
{FOOT}

</body>
</html>
'''

def ranked():
    r = [p for p in rates["providers"] if p.get("checked") and not p.get("service_notice") and "10000" in p["quotes"]]
    return sorted(r, key=lambda p: -p["quotes"]["10000"]["net_inr"])

def product_schema(f, p, q10):
    """FinancialProduct JSON-LD. No offers, ratings or links: the page carries no affiliate link."""
    return {"@context": "https://schema.org", "@type": "FinancialProduct",
            "name": f"{f['name']} money transfer, Hong Kong to India",
            "description": f"{f['name']} HKD to INR transfer. HK$10,000 sends about {inr(q10['net_inr'])} on {fmt_date(AS_OF)} (indicative).",
            "url": SITE + f["slug"],
            "category": "International money transfer",
            "provider": {"@type": "Organization", "name": f["name"]},
            "areaServed": [{"@type": "Country", "name": "Hong Kong"}, {"@type": "Country", "name": "India"}],
            "feesAndCommissionsSpecification": f"Fee HK${q10['fee_hkd']:g} plus exchange-rate margin {q10['fx_margin_pct']:g}% at HK$10,000 (indicative, not a quote). {f['fee_model']}"}

def provider_page(pid):
    f, p = facts[pid], P[pid]
    q10, q50 = p["quotes"]["10000"], p["quotes"].get("50000")
    rk = ranked(); ids = [x["id"] for x in rk]
    live = p.get("live_source") == "api"
    verified = p.get("last_verified")
    if pid in ids:
        pos = ids.index(pid) + 1
        rank_line = f"That ranks {f['name']} number {pos} of {len(rk)} checked providers on rupees received at HK$10,000 (best: {e(rk[0]['name'])} at {inr(rk[0]['quotes']['10000']['net_inr'])})."
    else:
        rank_line = f"{e(f['name'])} is not yet hand-verified by nriremit, so it is not ranked against the {len(rk)} checked providers."
    src = "rates feed, refreshed every 30 minutes" if live else f"checked by hand against {e(f['name'])}'s own quote page; last verified {fmt_date(verified)}" if verified else "indicative"
    cap = p["max_single_transfer_hkd"]
    yn = lambda b: "Yes" if b else "No / not confirmed"
    flags = p["flags"]
    lic = p.get("hk_license")
    lic_cell = f"{e(lic['entity'])}, {e(lic['regulator'])} licence {e(lic['licence_no'])}" if lic and lic.get("licence_no") else e(f["licence"])
    q50row = f"<tr><td>HK$50,000 transfer</td><td>{inr(q50['net_inr'])} received, fee HK${q50['fee_hkd']:g}, margin {q50['fx_margin_pct']:g}%</td></tr>" if q50 else ""
    others = [k for k in facts if k != pid]
    other_links = "".join(f'<li><a href="{facts[k]["slug"]}">{e(facts[k]["name"])}: HKD to INR</a></li>' for k in others)
    rel = "".join(f'<li><a href="{s}">{e(re.sub(r"-hkd-inr.html","",s).replace("-"," ").title())}: HKD to INR</a></li>' for s in f["related"])
    body = f'''<div class="in-brief">
  <p style="margin:0 0 10px;font-weight:700;color:var(--dark)">{e(f['name'])} HKD to INR today ({fmt_date(AS_OF)})</p>
  <ul>
    <li>Sending HK$10,000 with {e(f['name'])}, the recipient gets about <strong>{inr(q10['net_inr'])}</strong>, after a fee of HK${q10['fee_hkd']:g} and an exchange-rate margin of {q10['fx_margin_pct']:g}% below the mid-market rate of {MID} INR per HKD.</li>
    <li>{rank_line}</li>
    <li>Per-transfer cap: HK${cap:,}. Delivery: {e(p['delivery_label'])}.</li>
    <li>Source: {src}. These are indicative comparison figures, not a quote.</li>
  </ul>
</div>

<h2 id="at-a-glance">{e(f['name'])} at a glance</h2>
<table>
  <tr><th>Item</th><th>What we found</th></tr>
  <tr><td>What it is</td><td>{e(f['kind'])}</td></tr>
  <tr><td>HK$10,000 transfer</td><td>{inr(q10['net_inr'])} received, fee HK${q10['fee_hkd']:g}, margin {q10['fx_margin_pct']:g}%</td></tr>
  {q50row}
  <tr><td>How the fee is charged</td><td>{e(f['fee_model'])}</td></tr>
  <tr><td>Per-transfer cap</td><td>HK${cap:,}</td></tr>
  <tr><td>Speed</td><td>{e(p['delivery_label'])}</td></tr>
  <tr><td>Routes to an NRE account</td><td>{yn(flags['nre'])}</td></tr>
  <tr><td>Issues an eFIRC</td><td>{yn(flags['firc'])}</td></tr>
  <tr><td>Processes at weekends</td><td>{yn(flags['weekend_processing'])}</td></tr>
  <tr><td>UPI payout</td><td>{yn(flags['upi'])}</td></tr>
  <tr><td>Hong Kong licence</td><td>{lic_cell}</td></tr>
  <tr><td>Data status</td><td>{e(f['data_note'])}</td></tr>
</table>
<p style="font-size:.92em;color:var(--muted)">Want a different amount? <a href="remittance.html?amount=10000&provider={pid}">See {e(f['name'])} against all 16 providers</a>.</p>

<h2 id="who-for">Who {e(f['name'])} suits</h2>
<p>{e(f['suits'])}</p>
<h2 id="who-not">Who should look elsewhere</h2>
<p>{e(f['not_suits'])}</p>

<h2 id="how-to">How to send money to India with {e(f['name'])}</h2>
<ol>
  <li>Check today's figure for your amount on our <a href="remittance.html">comparison page</a>, then open {e(f['name'])}'s own quote page and confirm it matches.</li>
  <li>Create an account and verify your identity with your Hong Kong ID.</li>
  <li>Add the recipient's Indian bank account (for an NRE account, see our <a href="nre-from-hk.html">NRE guide</a>) and choose the amount.</li>
  <li>Pay from your Hong Kong bank account and keep the confirmation. If you need an eFIRC for tax or a property purchase, read our <a href="firc-hong-kong.html">FIRC guide</a> before you send.</li>
</ol>

<h2 id="licence">Licence and what we have not verified</h2>
<p>{e(f['licence'])} Our full checking method is on the <a href="methodology.html">methodology page</a>.</p>

<div class="callout"><strong>Disclosure:</strong> nriremit is independent and does not accept payment to change a ranking. This page contains no {e(f['name'])} affiliate or tracking link. Figures are indicative and not legal, tax or financial advice. <a href="methodology.html#money">How we make money</a>.</div>

<h2>Compare {e(f['name'])} with other providers</h2>
<ul>
{rel}
{other_links}
<li><a href="providers.html">All provider reviews</a></li>
<li><a href="compare.html">All head-to-head comparisons</a></li>
<li><a href="remittance.html">Compare all 16 providers</a></li>
</ul>'''
    name = f["name"]
    faqs = [
        (f"How much will my recipient get if I send HK$10,000 to India with {name}?",
         f"About {inr(q10['net_inr'])} on {fmt_date(AS_OF)}, after a fee of HK${q10['fee_hkd']:g} and an exchange-rate margin of {q10['fx_margin_pct']:g}% below the mid-market rate. This is an indicative figure from our comparison, not a quote."),
        (f"What is the maximum I can send from Hong Kong to India with {name}?",
         f"HK${cap:,} per transfer on the data we hold."),
        (f"Can I send to an NRE account with {name}?",
         f"{'Yes, NRE routing is confirmed.' if flags['nre'] else 'We have not confirmed NRE routing for ' + name + '.'} Check the NRE guide before you send."),
        (f"Does {name} issue an eFIRC?",
         f"{'Yes, it issues an eFIRC.' if flags['firc'] else 'We have not confirmed that ' + name + ' issues an eFIRC.'} If you need one for tax or a property purchase, confirm with the provider first."),
    ]
    title = f"{name} HKD to INR: Rate, Fee & Limit Today"
    desc = f"{name} Hong Kong to India: HK$10,000 sends about {inr(q10['net_inr'])} today. Fee, margin, limit, NRE and eFIRC support, checked by nriremit."
    return page(f["slug"], title, desc, "Provider review", f"{e(name)} HKD to INR: what your recipient gets today",
                f"Dated rate, fee and limit for sending money from Hong Kong to India with {e(name)}, and who it actually suits.",
                body, faqs, [("Home", ""), ("Provider reviews", "providers.html"), (f"{name}: HKD to INR", f["slug"])],
                "2026-12-13", AS_OF, extra_schema=product_schema(f, p, q10))

VS = [
    ("wise-vs-ofx-hkd-inr.html", "Wise vs OFX"), ("wise-vs-western-union-hkd-inr.html", "Wise vs Western Union"),
    ("wise-vs-hsbc-hk-hkd-inr.html", "Wise vs HSBC Hong Kong"),
    ("wise-vs-hdfc-bank-hkd-inr.html", "Wise vs HDFC Bank"),
    ("wirebarley-vs-moneygram-hkd-inr.html", "WireBarley vs MoneyGram"),
    ("panda-remit-vs-western-union-hkd-inr.html", "Panda Remit vs Western Union"),
    ("wise-vs-moneygram-hkd-inr.html", "Wise vs MoneyGram"), ("wise-vs-wirebarley-hkd-inr.html", "Wise vs WireBarley"),
    ("wise-vs-currencyfair-hkd-inr.html", "Wise vs CurrencyFair"), ("moneygram-vs-western-union-hkd-inr.html", "MoneyGram vs Western Union"),
    ("banks-vs-fintechs-hkd-inr.html", "Banks vs fintechs"),
]
OTHER_REVIEWS = [
    ("rates-wise-hkd-inr-today.html", "Wise: HKD to INR today"),
    ("panda-remit-review.html", "Panda Remit review"), ("idfc-first-remitfirst2india.html", "IDFC FIRST RemitFirst2India (bank route)"),
]

def providers_hub():
    rows = ""
    for p in ranked():
        q = p["quotes"]["10000"]; f = facts.get(p["id"])
        name = f'<a href="{f["slug"]}">{e(p["name"])}</a>' if f else e(p["name"])
        rows += f"<tr><td>{name}</td><td>{inr(q['net_inr'])}</td><td>HK${q['fee_hkd']:g}</td><td>{q['fx_margin_pct']:g}%</td><td>HK${p['max_single_transfer_hkd']:,}</td></tr>\n"
    rev = "".join(f'<li><a href="{s}">{e(t)}</a></li>' for s, t in OTHER_REVIEWS)
    prov = "".join(f'<li><a href="{v["slug"]}"><strong>{e(v["name"])}</strong></a>: {e(v["kind"])}. {e(v["suits"])}</li>' for v in facts.values())
    body = f'''<div class="in-brief"><p style="margin:0 0 10px;font-weight:700;color:var(--dark)">Provider reviews, {fmt_date(AS_OF)}</p>
<ul><li>The table ranks every provider we have hand-checked by the rupees a recipient gets from HK$10,000. Mid-market rate used: {MID} INR per HKD.</li>
<li>Each name that links has its own page with the fee model, cap, NRE and eFIRC support, and who it suits.</li>
<li>Figures are indicative and not a quote. <a href="methodology.html">How we check them</a>.</li></ul></div>
<h2 id="table">Checked providers ranked by rupees received (HK$10,000)</h2>
<table><tr><th>Provider</th><th>Recipient gets</th><th>Fee</th><th>FX margin</th><th>Per-transfer cap</th></tr>
{rows}</table>
<h2 id="pages">Provider pages</h2>
<ul>{prov}</ul>
<h2 id="banks">Bank routes</h2>
<ul>{"".join(f'<li><a href="{b["slug"]}">{e(b["name"])}</a>: {e(b["kind"])}</li>' for b in banks.values())}<li><a href="banks-vs-fintechs-hkd-inr.html">All bank routes vs fintechs</a></li></ul>
<h2 id="more">More provider reviews and routes</h2>
<ul>{rev}
<li><a href="remittance.html">Compare all 16 providers</a></li>
<li><a href="compare.html">Head-to-head comparisons</a></li>
<li><a href="nre-from-hk.html">Sending to an NRE account from Hong Kong</a></li></ul>'''
    return page("providers.html", "HKD to INR Provider Reviews: Fees, Limits & Rates", f"Independent reviews of money-transfer providers for Hong Kong to India: dated rates, fees, limits, NRE and eFIRC support, ranked on {fmt_date(AS_OF)}.",
                "Provider reviews", "Money-transfer providers for Hong Kong to India, ranked on today's rates",
                "Every provider we track on the HKD to INR corridor, with a dated figure and the checks behind it.", body, [],
                [("Home", ""), ("Provider reviews", "providers.html")], "2026-12-13", AS_OF)

def compare_hub():
    vs = "".join(f'<li><a href="{s}">{e(t)}: Hong Kong to India</a></li>' for s, t in VS)
    rev = "".join(f'<li><a href="{s}">{e(t)}</a></li>' for s, t in OTHER_REVIEWS)
    prov = "".join(f'<li><a href="{v["slug"]}">{e(v["name"])}: HKD to INR</a></li>' for v in facts.values())
    body = f'''<div class="in-brief"><p style="margin:0 0 10px;font-weight:700;color:var(--dark)">How to use these comparisons</p>
<ul><li>Each page puts two providers side by side on the same dated numbers and says which suits which amount.</li>
<li>For every provider at once, use the <a href="remittance.html">live comparison table</a>.</li></ul></div>
<h2 id="vs">Head-to-head comparisons</h2><ul>{vs}</ul>
<h2 id="providers">Single-provider pages</h2><ul>{prov}{"".join(f'<li><a href="{b["slug"]}">{e(b["name"])}: HKD to INR</a></li>' for b in banks.values())}<li><a href="providers.html">All provider reviews, ranked</a></li></ul>
<h2 id="more">Other reviews</h2><ul>{rev}</ul>
<h2 id="amounts">By amount</h2><ul>
<li><a href="rates-hkd-to-inr-10000.html">HK$5,000–10,000 to INR</a></li>
<li><a href="rates-hkd-to-inr-50000.html">HK$25,000–50,000 to INR</a></li>
<li><a href="rates-hkd-to-inr-100000.html">HK$100,000 to INR</a></li></ul>'''
    return page("compare.html", "Compare HKD to INR Providers Head to Head", "Side-by-side comparisons of money-transfer providers for Hong Kong to India: Wise, OFX, Western Union, MoneyGram, WireBarley and more.",
                "Compare", "Head-to-head HKD to INR provider comparisons",
                "Pick two providers and see fee, margin, limit and speed side by side, dated.", body, [],
                [("Home", ""), ("Compare", "compare.html")], "2026-12-13", AS_OF)


def gap_text(a_id, b_id, amt):
    a, b = P[a_id]["quotes"][str(amt)]["net_inr"], P[b_id]["quotes"][str(amt)]["net_inr"]
    hi, lo = (a_id, b_id) if a >= b else (b_id, a_id)
    return hi, abs(a - b), abs(a - b) / min(a, b) * 100

def bank_page(pid):
    f, p = banks[pid], P[pid]
    q = p["quotes"]["10000"]; q100 = p["quotes"]["100000"]; w = P["wise"]["quotes"]["10000"]; w100 = P["wise"]["quotes"]["100000"]
    flags = p["flags"]; yn = lambda b: "Yes" if b else "No / not confirmed"
    others = [k for k in banks if k != pid]
    body = f'''<div class="in-brief">
  <p style="margin:0 0 10px;font-weight:700;color:var(--dark)">{e(f['name'])} HKD to INR, {fmt_date(AS_OF)}</p>
  <ul>
    <li>Sending HK$10,000, the recipient gets about <strong>{inr(q['net_inr'])}</strong> (fee HK${q['fee_hkd']:g}, margin {q['fx_margin_pct']:g}% below the mid-market rate of {MID} INR per HKD). That is {inr(w['net_inr'] - q['net_inr'])} less than Wise ({inr(w['net_inr'])}) today.</li>
    <li>At HK$100,000 the gap to Wise is {inr(w100['net_inr'] - q100['net_inr'])} ({(w100['net_inr'] - q100['net_inr']) / q100['net_inr'] * 100:.1f}%).</li>
    <li>This is an <strong>indicative board-rate figure, not a quote</strong>. {e(f['rate_basis'])}</li>
  </ul>
</div>

<h2 id="at-a-glance">{e(f['name'])} at a glance</h2>
<table>
  <tr><th>Item</th><th>What we found</th></tr>
  <tr><td>What it is</td><td>{e(f['kind'])}</td></tr>
  <tr><td>HK$10,000 transfer</td><td>{inr(q['net_inr'])} received, fee HK${q['fee_hkd']:g}, margin {q['fx_margin_pct']:g}%</td></tr>
  <tr><td>HK$100,000 transfer</td><td>{inr(q100['net_inr'])} received, fee HK${q100['fee_hkd']:g}, margin {q100['fx_margin_pct']:g}%</td></tr>
  <tr><td>Per-transfer cap</td><td>HK${p['max_single_transfer_hkd']:,}</td></tr>
  <tr><td>Speed</td><td>{e(p['delivery_label'])}</td></tr>
  <tr><td>Routes to an NRE account</td><td>{yn(flags['nre'])}</td></tr>
  <tr><td>Issues an eFIRC</td><td>{yn(flags['firc'])}</td></tr>
  <tr><td>Processes at weekends</td><td>{yn(flags['weekend_processing'])}</td></tr>
  <tr><td>iAM Smart onboarding</td><td>{yn(flags['iam_smart'])}</td></tr>
  <tr><td>Data status</td><td>Indicative. Not hand-verified as a quote; bank rates change and can be negotiated.</td></tr>
</table>

<h2 id="who-for">Who it suits</h2><p>{e(f['suits'])}</p>
<h2 id="who-not">Who should look elsewhere</h2><p>{e(f['not_suits'])}</p>
<h2 id="why">Why the number looks the way it does</h2><p>{e(f['extra'])} Read the full side-by-side: <a href="{f['vs']}">comparison with this route</a>. For NRE and eFIRC requirements see the <a href="nre-from-hk.html">NRE guide</a> and the <a href="firc-hong-kong.html">FIRC guide</a>.</p>

<div class="callout"><strong>Disclosure:</strong> nriremit is independent and does not accept payment to change a ranking. This page has no bank affiliate or tracking link. Figures are indicative and not legal, tax or financial advice. <a href="methodology.html">How we check</a>.</div>

<h2>Related</h2>
<ul>
{"".join(f'<li><a href="{banks[k]["slug"]}">{e(banks[k]["name"])}</a></li>' for k in others)}
<li><a href="banks-vs-fintechs-hkd-inr.html">Banks vs fintechs: HKD to INR</a></li>
<li><a href="providers.html">All provider reviews</a></li><li><a href="compare.html">Head-to-head comparisons</a></li>
<li><a href="remittance.html">Compare all 16 providers</a></li>
</ul>'''
    n = f["name"]
    faqs = [
        (f"How much does my recipient get if I send HK$10,000 with {n}?", f"About {inr(q['net_inr'])} on {fmt_date(AS_OF)} on our indicative figure, against {inr(w['net_inr'])} with Wise. It is not a quote; ask the bank for its actual rate."),
        (f"Does {n} charge a fee?", f"We show a fee of HK${q['fee_hkd']:g}, but the cost is mostly inside the exchange rate, which is {q['fx_margin_pct']:g}% below mid-market on our indicative figure."),
        (f"Can I send to an NRE account with {n}?", "Yes, NRE routing and an eFIRC are both supported on the data we hold. Confirm with the bank before a large transfer."),
    ]
    return page(f["slug"], f"{n} HKD to INR: Rate, Limit & Who It Suits"[:60], f"{n} Hong Kong to India: HK$10,000 sends about {inr(q['net_inr'])} on an indicative rate. Limit, NRE, eFIRC and who it suits.",
                "Bank route", f"{e(n)}: sending HKD to India, what your recipient gets", "An indicative, dated figure for the bank route, and when it is worth it.",
                body, faqs, [("Home", ""), ("Provider reviews", "providers.html"), (n, f["slug"])], "2026-12-13", AS_OF)

# slug: (left, right). Extra keys override the generated title, h1, sub and description lead.
VS_NEW = {
    "wise-vs-ofx-hkd-inr.html": ("wise", "ofx"), "wise-vs-western-union-hkd-inr.html": ("wise", "wu"),
    "wise-vs-hdfc-bank-hkd-inr.html": ("wise", "hdfc"), "wirebarley-vs-moneygram-hkd-inr.html": ("wirebarley", "mg"),
    "panda-remit-vs-western-union-hkd-inr.html": ("panda", "wu"),
    "wise-vs-moneygram-hkd-inr.html": ("wise", "mg"), "wise-vs-wirebarley-hkd-inr.html": ("wise", "wirebarley"),
    "wise-vs-currencyfair-hkd-inr.html": ("wise", "currencyfair"), "moneygram-vs-western-union-hkd-inr.html": ("mg", "wu"),
}
# Titles these URLs already had, kept so that search results do not churn.
VS_HEAD = {
    "wise-vs-ofx-hkd-inr.html": ("Wise vs OFX for Hong Kong to India: Which Has the Better Rate?",
                                 "Wise vs OFX: which gives you more rupees for your Hong Kong dollars?"),
    "wise-vs-western-union-hkd-inr.html": ("Wise vs Western Union for Hong Kong to India: Rate, Fee & Limit Compared",
                                           "Wise vs Western Union: which is cheaper for Hong Kong to India?"),
    "wise-vs-hdfc-bank-hkd-inr.html": ("Wise vs HDFC Bank: Is a Fintech Really Cheaper Than Your Own Bank?",
                                       "Wise vs your own bank: is HDFC Bank's remittance rate actually worse?"),
    "wirebarley-vs-moneygram-hkd-inr.html": ("WireBarley vs MoneyGram for Hong Kong to India: Cheaper vs Higher Limit",
                                             "WireBarley vs MoneyGram: rate against transfer limit"),
    "panda-remit-vs-western-union-hkd-inr.html": ("Panda Remit vs Western Union for Hong Kong to India: Which Is Cheaper?",
                                                  "Panda Remit vs Western Union: a new-customer price against a live price"),
}
# Providers without an entry in provider-facts.json (that file also generates review pages).
SIDE = {
    "wise": {"slug": "rates-wise-hkd-inr-today.html", "link": "Wise: HKD to INR today",
             "suits": "Anyone who wants the mid-market rate with one visible fee, an eFIRC, weekend processing and UPI payout.",
             "watch": "The fee grows with the amount, and paying by debit card costs far more than bank transfer or FPS."},
    "panda": {"slug": "panda-remit-review.html", "link": "Panda Remit review",
              "suits": "A first transfer under its HK$100,000 cap where no eFIRC is needed.",
              "watch": "The price shown here is a new-customer offer. Returning customers normally pay more, and Panda does not issue an eFIRC."},
}

def side(pid):
    if pid in SIDE: return SIDE[pid]
    if pid in banks:
        b = banks[pid]
        return {"slug": b["slug"], "link": b["name"] + " review", "suits": b["suits"], "watch": b["not_suits"] + " " + b["rate_basis"]}
    f = facts[pid]
    return {"slug": f["slug"], "link": f["name"] + ": HKD to INR review", "suits": f["suits"],
            "watch": f["not_suits"] + " " + f["data_note"]}

def paid(q, amt):
    """What the sender actually pays. A provider that adds its fee on top converts the whole
    amount (received / rate = amount), so the sender pays amount + fee."""
    on_top = q["fee_hkd"] and abs(q["net_inr"] / q["effective_rate_inr_per_hkd"] - amt) < q["fee_hkd"] / 2
    return amt + q["fee_hkd"] if on_top else amt

def same_spend(a_id, b_id, amt):
    """Rupee gap when both senders spend the same total, fee included."""
    def val(i):
        q = P[i]["quotes"][str(amt)]
        return q["net_inr"] / paid(q, amt) * amt
    a, b = val(a_id), val(b_id)
    return (a_id if a >= b else b_id), abs(a - b)

def data_status(p):
    if p["type"] == "bank": return "Indicative bank board rate, not a quote"
    if p.get("live_source") == "api_promo": return "New-customer promo price"
    if not p.get("ranked"):
        d = p.get("last_verified")
        return (f"Checked by hand {fmt_date(d)}, not ranked" if d and p.get("checked") else "Not hand-verified, not ranked")
    if p.get("rate_source") == "third_party_comparison_feed": return "Third-party comparison feed"
    return "Live rate feed"

def vs_page(slug):
    a_id, b_id = VS_NEW[slug]; A, B = P[a_id], P[b_id]; sa, sb = side(a_id), side(b_id)
    na, nb = A["name"], B["name"]
    label = lambda i: P[i]["name"] + (" (new customers)" if P[i].get("live_source") == "api_promo" else "")
    def row(lab, fn): return f"<tr><td>{lab}</td><td>{fn(A)}</td><td>{fn(B)}</td></tr>"
    def has(p, amt): return str(amt) in p["quotes"] and p["max_single_transfer_hkd"] >= amt
    def qv(p, amt):
        if not has(p, amt): return "Over the cap"
        q = p["quotes"][str(amt)]
        return f"{inr(q['net_inr'])}<br><span style=\"font-size:.9em\">you pay HK${paid(q, amt):,.2f}".replace(".00", "") + "</span>"
    yn = lambda k: (lambda p: "Yes" if p["flags"][k] else "No / not confirmed")
    shared = min(A["max_single_transfer_hkd"], B["max_single_transfer_hkd"])
    small = na if A["max_single_transfer_hkd"] < B["max_single_transfer_hkd"] else nb
    big = nb if small == na else na
    lines = []
    for amt in (1000, 10000, 50000, 100000):
        if amt > shared:
            lines.append(f"Above HK${shared:,}, {e(small)} cannot carry a single transfer, so only {e(big)} of these two can.")
            break
        hi, diff = same_spend(a_id, b_id, amt)
        lines.append(f"At {hk(amt)}, <strong>{e(label(hi))}</strong> is ahead by about {inr(diff)} for the same total spend.")
    qa, qb = A["quotes"]["10000"], B["quotes"]["10000"]
    pa, pb = paid(qa, 10000), paid(qb, 10000)
    if abs(pa - pb) >= 0.01:
        lines.append(f"On a HK$10,000 order, {e(na)} delivers {inr(qa['net_inr'])} for HK${pa:,.2f} paid, and {e(nb)} delivers {inr(qb['net_inr'])} for HK${pb:,.2f} paid. "
                     "Our main table ranks on rupees received, so its order can differ.")
    for pid in (a_id, b_id):
        p = P[pid]
        if p.get("live_source") == "api_promo":
            lines.append(f"{e(p['name'])}'s figure is a new-customer offer. Returning customers normally pay more.")
        elif p["type"] == "bank":
            lines.append(f"{e(p['name'])}'s figure is an indicative board rate. Ask the bank for its actual rate.")
        elif not p.get("ranked") and p.get("checked") and p.get("last_verified"):
            lines.append(f"{e(p['name'])}'s figure was typed in by hand on {fmt_date(p['last_verified'])} and is not ranked.")
    diffs = []
    for key, what in (("nre", "routes to an NRE account"), ("firc", "issues an eFIRC"), ("weekend_processing", "processes at weekends"), ("upi", "pays out to UPI")):
        if A["flags"][key] != B["flags"][key]:
            yes, no = (na, nb) if A["flags"][key] else (nb, na)
            diffs.append(f"<li>{e(yes)} {what}; we have not confirmed that {e(no)} does.</li>")
    if A["max_single_transfer_hkd"] != B["max_single_transfer_hkd"]:
        diffs.append(f"<li>Per-transfer cap: HK${A['max_single_transfer_hkd']:,} with {e(na)}, HK${B['max_single_transfer_hkd']:,} with {e(nb)}.</li>")
    if A["delivery_minutes"] != B["delivery_minutes"]:
        diffs.append(f"<li>Stated speed: {e(A['delivery_label'])} with {e(na)}, {e(B['delivery_label'])} with {e(nb)}.</li>")
    diff_html = f'<h2 id="differences">Differences that do not move with the rate</h2>\n<ul>{"".join(diffs)}</ul>' if diffs else ""
    lic = lambda p: (f"{e(p['hk_license']['entity'])}" + (f", {e(p['hk_license']['licence_no'])}" if p['hk_license'].get('licence_no') else ", number not published")) if p.get("hk_license") else "Not listed by us"
    more = "".join(f'<li><a href="{sl}">{e(t)}</a></li>' for sl, t in VS if sl != slug)
    body = f'''<div class="in-brief">
  <p style="margin:0 0 10px;font-weight:700;color:var(--dark)">{e(na)} vs {e(nb)}, {fmt_date(AS_OF)}</p>
  <ul>{"".join(f"<li>{l}</li>" for l in lines)}
  <li>Mid-market rate: {MID} INR per HKD. Figures are indicative comparison numbers, not quotes.</li></ul>
</div>
<h2 id="table">{e(na)} vs {e(nb)}: side by side</h2>
<div style="overflow-x:auto"><table><tr><th></th><th>{e(na)}</th><th>{e(nb)}</th></tr>
{row("HK$1,000 order", lambda p: qv(p, 1000))}
{row("HK$10,000 order", lambda p: qv(p, 10000))}
{row("HK$50,000 order", lambda p: qv(p, 50000))}
{row("HK$100,000 order", lambda p: qv(p, 100000))}
{row("Rate margin at HK$10,000", lambda p: f"{p['quotes']['10000']['fx_margin_pct']:g}% below mid-market")}
{row("Per-transfer cap", lambda p: "HK$" + format(p["max_single_transfer_hkd"], ","))}
{row("Speed", lambda p: e(p["delivery_label"]))}
{row("NRE account", yn("nre"))}{row("eFIRC", yn("firc"))}{row("Weekend processing", yn("weekend_processing"))}{row("UPI payout", yn("upi"))}
{row("HK licence", lic)}
{row("Data status", data_status)}
</table></div>
{diff_html}
<h2 id="suits">Which one suits you</h2>
<p><strong>{e(na)}:</strong> {e(sa['suits'])}</p>
<p><strong>{e(nb)}:</strong> {e(sb['suits'])}</p>
<h2 id="watch">What to watch</h2>
<p><strong>{e(na)}:</strong> {e(sa['watch'])}</p>
<p><strong>{e(nb)}:</strong> {e(sb['watch'])}</p>
<div class="callout"><strong>Disclosure:</strong> nriremit is independent and does not accept payment to change a ranking. Neither provider here carries an affiliate or tracking link on this page. Not legal, tax or financial advice. <a href="methodology.html">How we check</a>.</div>
<h2>More comparisons</h2>
<ul><li><a href="{sa['slug']}">{e(sa['link'])}</a></li><li><a href="{sb['slug']}">{e(sb['link'])}</a></li>
{more}
<li><a href="compare.html">All head-to-head comparisons</a></li><li><a href="providers.html">All provider reviews</a></li><li><a href="remittance.html">Compare all 16 providers</a></li></ul>'''
    hi10, d10 = same_spend(a_id, b_id, 10000)
    faqs = [
        (f"Is {na} or {nb} cheaper for HK$10,000 to India?", f"On {fmt_date(AS_OF)}, {label(hi10)} is ahead by about {inr(d10)} for the same total spend, fees included, on our indicative figures. Confirm on each provider's own quote page."),
        (f"What is the maximum transfer with {na} and {nb}?", f"{na}: HK${A['max_single_transfer_hkd']:,}. {nb}: HK${B['max_single_transfer_hkd']:,} per transfer."),
        (f"Which one supports an eFIRC and NRE accounts?", f"{na}: NRE {'yes' if A['flags']['nre'] else 'not confirmed'}, eFIRC {'yes' if A['flags']['firc'] else 'not confirmed'}. {nb}: NRE {'yes' if B['flags']['nre'] else 'not confirmed'}, eFIRC {'yes' if B['flags']['firc'] else 'not confirmed'}."),
    ]
    title, h1 = VS_HEAD.get(slug, (f"{na} vs {nb}: HKD to INR Compared", f"{na} vs {nb}: which gives more rupees from Hong Kong?"))
    return page(slug, title, f"{na} vs {nb} for Hong Kong to India: what you pay and what arrives, limits, NRE and eFIRC, dated {fmt_date(AS_OF)}.",
                "Provider vs provider", h1, "What you pay, what arrives, and who each one suits.",
                body, faqs, [("Home", ""), ("Compare", "compare.html"), (f"{na} vs {nb}", slug)],
                "2026-12-08" if slug in VS_HEAD else "2026-12-13", AS_OF)

def banks_vs_fintechs():
    bank_ids = [p["id"] for p in rates["providers"] if p["type"] == "bank"]
    fin = ranked()
    wq = P["wise"]["quotes"]["10000"]["net_inr"]
    rows = ""
    for pid in sorted(bank_ids, key=lambda i: -P[i]["quotes"]["10000"]["net_inr"]):
        p = P[pid]; q = p["quotes"]["10000"]
        nm = f'<a href="{banks[pid]["slug"]}">{e(p["name"])}</a>' if pid in banks else e(p["name"])
        rows += f"<tr><td>{nm}</td><td>{inr(q['net_inr'])}</td><td>{inr(wq - q['net_inr'])}</td><td>{q['fx_margin_pct']:g}%</td><td>HK${p['max_single_transfer_hkd']:,}</td></tr>\n"
    avg = sum(P[i]["quotes"]["10000"]["net_inr"] for i in bank_ids) / len(bank_ids)
    body = f'''<div class="in-brief"><p style="margin:0 0 10px;font-weight:700;color:var(--dark)">Banks vs fintechs, HK$10,000, {fmt_date(AS_OF)}</p>
<ul><li>The average of the {len(bank_ids)} bank routes we track gives about {inr(avg)}; Wise gives {inr(wq)}, a gap of {inr(wq - avg)} ({(wq - avg) / avg * 100:.1f}%).</li>
<li>All bank figures are indicative board rates, not quotes. Banks do not itemise this cost as a fee; it sits in the exchange rate.</li>
<li>What banks offer instead: HK$2.5 million to HK$5 million caps, NRE routing and eFIRC, and for some, iAM Smart onboarding.</li></ul></div>
<h2 id="table">Bank routes ranked by rupees received</h2>
<table><tr><th>Bank route</th><th>Recipient gets</th><th>Gap to Wise</th><th>FX margin</th><th>Cap</th></tr>
{rows}</table>
<p>HSBC and DBS are estimated from the Hong Kong Association of Banks reference rate, so they share one figure. Treat them as a ballpark.</p>
<h2 id="when">When a bank still makes sense</h2>
<p>A very large single transfer, an existing relationship where you can ask a relationship manager for a better rate, or iAM Smart onboarding with a bank you already use. For a routine transfer the fintech route usually leaves more rupees in the account. See the <a href="corridor-cost-report.html">corridor cost report</a> for the measured gap.</p>
<h2>Related</h2><ul><li><a href="providers.html">All provider reviews</a></li><li><a href="compare.html">Head-to-head comparisons</a></li><li><a href="remittance.html">Compare all 16 providers</a></li><li><a href="nre-from-hk.html">NRE account from Hong Kong</a></li><li><a href="firc-hong-kong.html">FIRC guide</a></li></ul>
<div class="callout"><strong>Disclosure:</strong> nriremit is independent and does not accept payment to change a ranking. Figures are indicative and not financial advice.</div>'''
    return page("banks-vs-fintechs-hkd-inr.html", "Banks vs Fintechs: HKD to INR Remittance Compared", f"Bank routes vs Wise and other fintechs for Hong Kong to India: HK$10,000 gap about {inr(wq - avg)} on {fmt_date(AS_OF)}.",
                "Banks vs fintechs", "Banks vs fintechs: who gives more rupees from Hong Kong?", "Every bank route we track against Wise, on one dated table.",
                body, [("Are banks more expensive than fintechs for HKD to INR?", f"On our indicative figures, the average bank route gives about {inr(wq - avg)} fewer rupees than Wise on HK$10,000 ({fmt_date(AS_OF)}). Bank rates can be negotiated and are not quotes.")],
                [("Home", ""), ("Compare", "compare.html"), ("Banks vs fintechs", "banks-vs-fintechs-hkd-inr.html")], "2026-12-13", AS_OF)

pages = {f["slug"]: provider_page(k) for k, f in facts.items()}
pages.update({f["slug"]: bank_page(k) for k, f in banks.items()})
pages.update({sl: vs_page(sl) for sl in VS_NEW})
pages["banks-vs-fintechs-hkd-inr.html"] = banks_vs_fintechs()
import sys; sys.path.insert(0, str(ROOT / "scripts"))
import topics
for t in topics.build(dict(inr=inr, hk=hk, P=P, AS_OF=AS_OF, MID=MID, fmt_date=fmt_date)):
    pages[t["slug"]] = page(t["slug"], t["title"], t["desc"], t["eyebrow"], t["h1"], t["sub"], t["body"], t["faqs"], t["crumbs"], "2026-12-13", AS_OF)
pages["providers.html"] = providers_hub()
pages["compare.html"] = compare_hub()

sm_path = ROOT / "sitemap.xml"; sm = sm_path.read_text(encoding="utf-8")
for slug, content in pages.items():
    path = ROOT / slug
    old = path.read_text(encoding="utf-8") if path.exists() else None
    if old == content: continue
    path.write_text(content, encoding="utf-8")
    entry = f"<url><loc>{SITE}{slug}</loc><lastmod>{AS_OF}</lastmod></url>"
    pat = re.compile(r"<url><loc>" + re.escape(SITE + slug) + r"</loc><lastmod>[0-9-]+</lastmod></url>")
    sm = pat.sub(entry, sm) if pat.search(sm) else sm.replace("</urlset>", "  " + entry + "\n</urlset>")
    print("wrote", slug)
sm_path.write_text(sm, encoding="utf-8")
