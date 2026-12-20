#!/usr/bin/env python3
"""Build the Singapore test pages (singapore/*.html) from singapore/rates.json.

Three pages: SGD to INR comparison, complete guide, PayNow-UPI explainer. All links are root-absolute.
Rates from Wise's comparison data or a provider's public calculator feed; none is hand-checked,
so nothing is crowned "best". Promotional figures are listed separately and never ranked.
"""
import datetime as dt
import html
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "singapore"
SITE = "https://nriremit.com/"
DATA = json.loads((OUT / "rates.json").read_text(encoding="utf-8"))
PANDA = "https://pandaremit.sjv.io/yZ1YQB"
PANDA += ("&" if "?" in PANDA else "?") + "subId1=sg"  # Impact corridor tag; casing matters
ABS = "https://abs.org.sg/docs/library/paynow-upi-faq-updated---24-nov-2026-v1.pdf?sfvrsn=558bd86f_1"
DBS = "https://www.dbs.com.sg/personal/digital-banking/paynow/upi"
MAS = "https://www.mas.gov.sg/regulation/payments/licensing-for-payment-service-providers/types-of-payment-services"
DTAA = "https://www.incometaxindia.gov.in/w/singapore-comprehensive-agreements-1"
PAGES = {"rates": ("index.html", "/singapore/", "SGD to INR rates"),
         "guide": ("send-money-singapore-to-india.html", "/singapore/send-money-singapore-to-india.html", "Singapore to India guide"),
         "upi": ("upi-paynow.html", "/singapore/upi-paynow.html", "PayNow to UPI")}
PROMO = {"panda": "New-customer price",
         "western-union": "Rate is above mid-market, so likely a new-customer offer"}

updated = dt.datetime.fromisoformat(DATA["updated_at"].replace("Z", "+00:00"))
sgt = updated.astimezone(dt.timezone(dt.timedelta(hours=8)))
STAMP = "%d %s, %s Singapore time" % (sgt.day, sgt.strftime("%B %Y"), sgt.strftime("%H:%M"))
STALE = (dt.datetime.now(dt.timezone.utc) - updated).total_seconds() > 48 * 3600


def shell_parts():
    src = (ROOT / "iam-smart.html").read_text(encoding="utf-8")
    nav = src[src.index('<div class="nav-wrap">'):src.index('<div class="wrap">')]
    foot = src[src.index('<footer class="site">'):src.index("</footer>") + 9]

    def absolute(s):
        s = s.replace(' class="active"', "")
        return re.sub(r'(href|src)="(?!https?:|mailto:|/|#)', r'\1="/', s)

    foot = foot.replace("Your one-stop HKD → INR money-transfer guide for Hong Kong NRIs.",
                        "Money-transfer guides for NRIs sending money to India.")
    return absolute(nav), absolute(foot)


NAV, FOOT = shell_parts()


def page(key, title, desc, eyebrow, h1, sub, body):
    fname, path, crumb = PAGES[key]
    url = SITE + path.lstrip("/")
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": u}
        for i, (n, u) in enumerate([("Home", SITE), ("Singapore", SITE + "singapore/")] + ([(crumb, url)] if key != "rates" else []))]}
    others = " · ".join('<a href="%s">%s</a>' % (p, c) for k, (_, p, c) in PAGES.items() if k != key)
    t, d = html.escape(title), html.escape(desc)
    out = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t}</title>
<meta name="description" content="{d}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="nriremit">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{d}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}assets/og-default.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="canonical" href="{url}">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&family=Caveat:wght@500;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/site.css">
<link rel="icon" href="/favicon.ico" sizes="any">
<script src="/assets/analytics.js" defer></script>
<script type="application/ld+json">{json.dumps(crumbs)}</script>
</head>
<body>

{NAV}<div class="wrap">

<div class="page-head">
  <div class="eyebrow">{eyebrow}</div>
  <h1>{h1}</h1>
  <p class="sub">{sub}</p>
</div>

<div class="legal">
{body}
<p class="cluster-nav">More for Singapore: {others}</p>
</div>

<div class="disclaimer"><strong>Disclaimer.</strong> General information only, not financial or tax advice. Rates, fees and limits change; confirm them with the provider before you send.</div>

</div>

{FOOT}

</body>
</html>
"""
    (OUT / fname).write_text(out, encoding="utf-8")


def panda_box():
    return ('<div class="callout"><p><strong>Trying Panda Remit for the first time?</strong> Check that the price you are shown is the one you will pay next time too.</p>'
            '<p><a class="go-btn" style="color:#fff;text-decoration:none" href="%s" rel="nofollow sponsored noopener" target="_blank">Open Panda Remit &#8599;</a></p>'
            '<p style="font-size:13px">Affiliate link: we may earn a commission if you become a customer, at no extra cost to you. '
            '<a href="/methodology.html#money" style="text-decoration:underline">How we make money</a>.</p></div>') % PANDA


def table(amount, promo):
    rows = [p for p in DATA["providers"] if (p["id"] in PROMO) == promo and str(amount) in p["quotes"]]
    rows.sort(key=lambda p: -p["quotes"][str(amount)]["received_inr"])
    out = ["<table><tr><th>Provider</th><th>You receive</th><th>Fee</th></tr>"]
    for p in rows:
        q = p["quotes"][str(amount)]
        note = PROMO.get(p["id"]) or ("Via Wise's comparison" if p["via"] == "wise-comparison" else "Provider's public feed")
        out.append('<tr><td><strong>%s</strong><br><span style="font-size:12px">%s</span></td><td>₹%s<br><span style="font-size:12px">rate %.2f</span></td><td>S$%.2f</td></tr>'
                   % (html.escape(p["name"]), note, format(q["received_inr"], ","), q["rate"], q["fee_sgd"]))
    out.append("</table>")
    return "".join(out) if rows else "<p>No figures available right now.</p>"


def rates_page():
    stale = '<div class="callout"><strong>These figures are more than 48 hours old.</strong> Do not rely on them.</div>' if STALE else ""
    body = f"""{stale}<p>Rates updated hourly. Last updated: <strong>{STAMP}</strong>. Mid-market rate: <strong>1 SGD = ₹{DATA['mid_market_rate']:.2f}</strong>. Each row assumes you pay the stated amount in total, fee included.</p>
<h2>If you send S$1,000</h2>
{table(1000, False)}
<h2>If you send S$5,000</h2>
{table(5000, False)}
<h2>Offers that may apply only once</h2>
<p>These are not ranked against the others.</p>
<p><strong>S$1,000</strong></p>{table(1000, True)}
<p><strong>S$5,000</strong></p>{table(5000, True)}
{panda_box()}
<h2>What is not here yet</h2>
<ul>
  <li>This is a new page. We have not hand-checked these figures, so we do not name a winner.</li>
  <li>Not every provider is listed. DBS, Remitly and MoneyGram are among those missing.</li>
  <li>We have not confirmed that each provider listed accepts every Singapore resident.</li>
  <li>Instarem is left out while its <a href="/rates-instarem-hkd-inr-today.html">service is down</a>.</li>
  <li>Payment method can change the price. Card payments usually cost more than bank transfer or PayNow.</li>
</ul>
<p>Sending S$1,000 or less? Read about <a href="/singapore/upi-paynow.html">sending directly to a UPI ID with PayNow</a>.</p>"""
    page("rates", "SGD to INR Today: Compare Singapore to India Transfers | nriremit",
         "Compare SGD to INR transfer rates and fees from Singapore to India, with the collection time shown.",
         "Singapore → India", 'SGD to INR: <span class="accent">what arrives in India today.</span>',
         "Rates and fees side by side, with the time they were collected.", body)


def guide_page():
    body = f"""<h2>1. Your options</h2>
<table>
  <tr><th>Route</th><th>Suits</th><th>Check</th></tr>
  <tr><td>Online transfer apps</td><td>Regular transfers</td><td>New-customer pricing that does not repeat</td></tr>
  <tr><td>Your Singapore bank</td><td>Convenience, larger amounts</td><td>The exchange rate, not just the fee</td></tr>
  <tr><td><a href="/singapore/upi-paynow.html">PayNow to UPI</a></td><td>Small, fast transfers</td><td>S$1,000 daily cap</td></tr>
</table>
<p>See today's <a href="/singapore/">SGD to INR figures</a>.</p>
<h2>2. Compare what arrives, not the fee</h2>
<p>A transfer costs you the fee plus any margin hidden in the exchange rate. The fair test is the rupee amount your recipient gets for the same total Singapore dollars.</p>
<h2>3. Check the licence</h2>
<p>In Singapore, a business providing remittance needs a licence from the Monetary Authority of Singapore under the <a href="{MAS}">Payment Services Act</a>. Look your provider up in the MAS Financial Institutions Directory before sending.</p>
<h2>4. NRE or NRO account?</h2>
<table>
  <tr><th></th><th>NRE</th><th>NRO</th></tr>
  <tr><td>Use for</td><td>Money earned abroad</td><td>Money earned in India</td></tr>
  <tr><td>Interest tax in India</td><td>Exempt for a non-resident</td><td>Taxable, with tax deducted at source</td></tr>
  <tr><td>Sending money back out</td><td>No limit</td><td>Up to US$1 million per financial year, after tax</td></tr>
</table>
<p>Salary and savings earned in Singapore normally go to NRE. If you have moved abroad and still hold a resident savings account, ask your bank to convert it to NRO.</p>
<h2>5. Documents and FIRC</h2>
<p>A Foreign Inward Remittance Certificate (often electronic, eFIRC) is the receiving bank's proof that money came from abroad. You may need it for a property purchase or a tax query. Ask before you send whether your chosen route provides one, and keep both bank statements.</p>
<h2>6. Tax</h2>
<p>Sending your own money to India is not a taxable event in itself; tax depends on what the money earns there. India and Singapore have a <a href="{DTAA}">tax treaty</a> that can reduce tax on some Indian income. Read the text or ask a chartered accountant before relying on a rate.</p>
<h2>7. Common mistakes</h2>
<ul>
  <li>Choosing on the fee alone.</li>
  <li>Assuming a first-transfer offer is the normal price.</li>
  <li>Paying by card when bank transfer or PayNow is cheaper.</li>
  <li>Sending to a resident savings account after becoming an NRI.</li>
</ul>
{panda_box()}"""
    page("guide", "Send Money from Singapore to India: NRI Guide | nriremit",
         "How to send money from Singapore to India: options, costs, MAS licensing, NRE and NRO accounts, FIRC and tax.",
         "Singapore → Guide", 'Sending money from Singapore to India: <span class="accent">the NRI guide.</span>',
         "Options, real costs, licensing and the India-side rules.", body)


def upi_page():
    body = f"""<p>PayNow–UPI lets you send from Singapore straight to a UPI ID in India, at any hour, usually in near real time.</p>
<h2>Limits</h2>
<ul>
  <li>Up to <strong>S$1,000 a day</strong> (or the rupee equivalent). There is no cap on the number of transfers (<a href="{ABS}">bank association FAQ, updated 24 November 2026</a>).</li>
  <li>DBS states a <strong>minimum of S$10</strong> (<a href="{DBS}">DBS PayNow–UPI page</a>).</li>
</ul>
<h2>Who can send from Singapore</h2>
<p>The same FAQ names <strong>DBS Bank</strong> and <strong>Liquid Group</strong> (LiquidPay). Other banks' customers need another route.</p>
<h2>Who can receive in India</h2>
<p>Your recipient needs an account and a UPI ID at the same participating bank. The 19 banks listed are: Axis, Bank of Baroda, Bank of India, Canara, Central Bank of India, DBS India, Federal, HDFC, ICICI, IDFC FIRST, Indian Bank, Indian Overseas Bank, IndusInd, Karur Vysya, Kotak Mahindra, Punjab National, South Indian, State Bank of India and UCO Bank.</p>
<h2>What it costs</h2>
<p>The sending institution sets the exchange rate and any remittance fee, and shows the rate before you confirm. Compare the rupee amount with our <a href="/singapore/">SGD to INR figures</a>.</p>
<h2>When to use something else</h2>
<ul>
  <li>You are sending more than S$1,000 in a day.</li>
  <li>Your recipient's bank is not on the list, or they have no UPI ID.</li>
  <li>You need a FIRC: confirm with the receiving bank first that it will issue one.</li>
</ul>
<p>See the <a href="/singapore/send-money-singapore-to-india.html">full Singapore to India guide</a>.</p>"""
    page("upi", "PayNow to UPI: Send Money from Singapore to India | nriremit",
         "How PayNow to UPI works from Singapore to India: the S$1,000 daily limit, who can send, and which Indian banks receive.",
         "Singapore → PayNow", 'PayNow to UPI: <span class="accent">limits, banks and when to use it.</span>',
         "Sending straight from Singapore to a UPI ID in India.", body)


rates_page()
guide_page()
upi_page()
