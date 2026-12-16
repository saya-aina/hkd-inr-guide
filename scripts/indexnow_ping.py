#!/usr/bin/env python3
"""Tell IndexNow engines (Bing, Yandex, Seznam, Naver) which pages changed.

Reads sitemap.xml and submits URLs whose <lastmod> is within the last --days days
(default 2), or every URL with --all. Google does not use IndexNow.
Use --dry-run to print the payload without sending it.
"""
import argparse, datetime as dt, glob, json, re, sys, urllib.request, urllib.error

HOST = "nriremit.com"
ENDPOINT = "https://api.indexnow.org/IndexNow"

ap = argparse.ArgumentParser()
ap.add_argument("--all", action="store_true")
ap.add_argument("--days", type=int, default=2)
ap.add_argument("--dry-run", action="store_true")
a = ap.parse_args()

keys = [f[:-4] for f in glob.glob("*.txt") if re.fullmatch(r"[0-9a-f]{32}\.txt", f)]
if len(keys) != 1:
    sys.exit(f"expected exactly one IndexNow key file in the repo root, found {len(keys)}")
key = keys[0]

xml = open("sitemap.xml", encoding="utf-8").read()
cutoff = dt.date.today() - dt.timedelta(days=a.days)
urls = []
for loc, body in re.findall(r"<url>\s*<loc>(.*?)</loc>(.*?)</url>", xml, re.S):
    m = re.search(r"<lastmod>(\d{4}-\d{2}-\d{2})", body)
    if a.all or (m and dt.date.fromisoformat(m.group(1)) >= cutoff):
        urls.append(loc.strip())

if not urls:
    print("No recently changed URLs; nothing to submit.")
    sys.exit(0)

payload = {"host": HOST, "key": key, "keyLocation": f"https://{HOST}/{key}.txt", "urlList": urls[:10000]}
print(f"Submitting {len(payload['urlList'])} URLs")
if a.dry_run:
    print(json.dumps(payload, indent=1)[:1500]); sys.exit(0)

req = urllib.request.Request(ENDPOINT, data=json.dumps(payload).encode(), method="POST",
                             headers={"Content-Type": "application/json; charset=utf-8"})
try:
    with urllib.request.urlopen(req, timeout=30) as r:
        print("IndexNow response:", r.status)
except urllib.error.HTTPError as e:
    print("IndexNow HTTP error:", e.code, e.read()[:300])
    sys.exit(1 if e.code in (400, 403, 422) else 0)  # 429/5xx: try again next run
except Exception as e:
    print("IndexNow network error (will retry next run):", e)
