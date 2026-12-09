#!/usr/bin/env python3
"""Set the sitemap <lastmod> for pages the hourly job regenerates to today's UTC date.

Only remittance.html is rewritten by the hourly rates job (its static rates table), so
only its lastmod is kept current here. Other pages keep their hand-set dates: Google
only trusts lastmod when it is accurate, so we don't bump pages that didn't change.

Run after scripts/generate_static_rates_table.js. Usage: python3 scripts/update_sitemap_lastmod.py
"""
import datetime
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITEMAP = ROOT / "sitemap.xml"
PAGES = ["remittance.html"]  # pages rewritten by the hourly job

today = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")
text = SITEMAP.read_text(encoding="utf-8")
new = text
for page in PAGES:
    pat = re.compile(r"(<loc>https://nriremit\.com/" + re.escape(page) + r"</loc><lastmod>)[0-9-]+(</lastmod>)")
    new, n = pat.subn(r"\g<1>" + today + r"\g<2>", new)
    if n != 1:
        raise SystemExit(f"sitemap.xml: expected exactly one entry for {page}, found {n}")
if new != text:
    SITEMAP.write_text(new, encoding="utf-8")
    print("sitemap lastmod updated to", today)
else:
    print("sitemap lastmod already", today)
