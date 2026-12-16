#!/usr/bin/env python3
"""Internal-link and indexability checker for nriremit.com.

Fails (exit 1) if an indexable page has: no canonical / more than one, a canonical
pointing to a missing file, fewer than MIN_INBOUND inbound links from other pages,
a broken internal link, or is missing from sitemap.xml. noindex pages are exempt
from the inbound/sitemap rules but must not be in the sitemap.
"""
import re, sys, pathlib
from html.parser import HTMLParser

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://nriremit.com/"
MIN_INBOUND = int(sys.argv[1]) if len(sys.argv) > 1 else 5

class P(HTMLParser):
    def __init__(self):
        super().__init__(); self.links=[]; self.canon=[]; self.noindex=False
    def handle_starttag(self, tag, a):
        a = dict(a)
        if tag == "a" and a.get("href"): self.links.append(a["href"])
        if tag == "link" and a.get("rel") == "canonical": self.canon.append(a.get("href"))
        if tag == "meta" and a.get("name","").lower() == "robots" and "noindex" in a.get("content","").lower():
            self.noindex = True

pages = {}
for f in sorted(ROOT.glob("*.html")) + sorted(ROOT.glob("singapore/*.html")):
    p = P(); p.feed(f.read_text(encoding="utf-8")); pages[f.relative_to(ROOT).as_posix()] = p

sitemap = set(re.findall(r"<loc>https://nriremit\.com/?([^<]*)</loc>", (ROOT/"sitemap.xml").read_text()))
sitemap = {s + "index.html" if not s or s.endswith("/") else s for s in sitemap}

def target(href):
    href = href.split("#")[0].split("?")[0]
    if not href or href.startswith(("mailto:", "tel:", "javascript:", "data:")): return None
    if href.startswith(SITE): href = href[len(SITE):]
    elif re.match(r"^[a-z]+://", href) or href.startswith("//"): return None
    href = href.lstrip("/")
    return href + "index.html" if not href or href.endswith("/") else href

errors, inbound = [], {n: set() for n in pages}
for name, p in pages.items():
    for h in p.links:
        t = target(h)
        if t is None: continue
        if t.endswith(".html"):
            if t not in pages: errors.append(f"{name}: broken link -> {t}")
            elif t != name: inbound[t].add(name)
        elif t and not (ROOT/t).exists() and not t.endswith("/"):
            errors.append(f"{name}: missing file -> {t}")

def moved(n):
    p = pages[n]
    return len(p.canon) == 1 and (target(p.canon[0] or "") not in (n, None))
indexable = [n for n,p in pages.items() if not p.noindex and not moved(n)]
for n in indexable:
    p = pages[n]
    if len(p.canon) != 1: errors.append(f"{n}: {len(p.canon)} canonical tags")
    else:
        c = p.canon[0] or ""
        t = target(c) if c.startswith(SITE) else None
        if t is None or t not in pages: errors.append(f"{n}: canonical target missing -> {c}")
    if n not in sitemap and pages[n].canon and target(pages[n].canon[0] or "") == n:
        errors.append(f"{n}: indexable but not in sitemap.xml")
    if len(inbound[n]) < MIN_INBOUND and n != "index.html":
        errors.append(f"{n}: only {len(inbound[n])} inbound links (min {MIN_INBOUND})")
for s in sitemap:
    if s not in pages: errors.append(f"sitemap: {s} has no file")
    elif pages[s].noindex: errors.append(f"sitemap: {s} is noindex")
    elif moved(s): errors.append(f"sitemap: {s} is canonicalised to another page")

print(f"{len(pages)} pages, {len(indexable)} indexable, min inbound {MIN_INBOUND}")
for e in errors: print("FAIL", e)
sys.exit(1 if errors else 0)
