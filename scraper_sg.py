#!/usr/bin/env python3
"""SGD to INR rate collector for the Singapore test pages. Writes singapore/rates.json.

Same public endpoints as scraper.py, asked for SGD. Every figure is put on one basis:
the sender pays S$X in total, so received = (X - fee) * rate.
Instarem (closing its consumer business on 31 Jan 2027) and MoneyGram (affiliate content approval pending) are left out.
"""
import datetime as dt
import json
import pathlib
import sys

import requests

OUT = pathlib.Path(__file__).resolve().parent / "singapore" / "rates.json"
AMOUNTS = (1000, 5000)
UA = {"User-Agent": "hkd-inr-comparison/1.0 (informational directory)"}
EXCLUDE = {"instarem", "moneygram"}
MAX_AGE_H = 48
TIMEOUT = 20


def now():
    return dt.datetime.now(dt.timezone.utc)


def quote(amount, fee, rate, mid):
    margin = (1 - rate / mid) * 100
    if not (0 <= fee <= amount * 0.1) or not (-0.5 <= margin <= 8):
        raise ValueError("implausible fee %s / margin %.2f%% at %s" % (fee, margin, amount))
    return {"fee_sgd": round(fee, 2), "rate": round(rate, 4), "received_inr": round((amount - fee) * rate)}


def wise_rows(amount):
    r = requests.get("https://api.wise.com/v4/comparisons/", headers=UA, timeout=TIMEOUT,
                     params={"sourceCurrency": "SGD", "targetCurrency": "INR", "sendAmount": amount})
    r.raise_for_status()
    d = r.json()
    return d.get("providers") or d.get("comparisons") or []


def comparison(out):
    """Wise itself plus whatever else Wise's public comparison lists for SGD."""
    mid = None
    for amt in AMOUNTS:
        rows = wise_rows(amt)
        print("[compare]", amt, [(p.get("alias"), p.get("type")) for p in rows], file=sys.stderr)
        wise = next(p for p in rows if (p.get("alias") or "").lower() == "wise")
        m = float(wise["quotes"][0]["rate"])
        mid = m
        for p in rows:
            alias = (p.get("alias") or p.get("name") or "").lower()
            if alias in EXCLUDE or not p.get("quotes"):
                continue
            q = p["quotes"][0]
            if q.get("rate") is None or q.get("fee") is None:
                continue
            collected = q.get("dateCollected")
            if collected and alias != "wise":
                age = (now() - dt.datetime.fromisoformat(collected.replace("Z", "+00:00"))).total_seconds() / 3600
                if age > MAX_AGE_H:
                    print("[compare] %s stale %.0fh" % (alias, age), file=sys.stderr)
                    continue
            try:
                qq = quote(amt, float(q["fee"]), float(q["rate"]), m)
            except ValueError as e:
                print("[compare]", alias, e, file=sys.stderr)
                continue
            e = out.setdefault(alias, {"id": alias, "name": p.get("name") or alias, "type": p.get("type"),
                                       "via": "provider" if alias == "wise" else "wise-comparison", "quotes": {}})
            e["quotes"][str(amt)] = qq
            if collected and alias != "wise":
                e["collected_at"] = collected
    return mid


def western_union(out, mid):
    quotes = {}
    for amt in AMOUNTS:
        body = {"header_request": {"version": "0.5", "request_type": "PRICECATALOG"},
                "sender": {"client": "WUCOM", "channel": "WWEB", "funds_in": "*", "curr_iso3": "SGD",
                           "cty_iso2_ext": "SG", "send_amount": amt},
                "receiver": {"curr_iso3": "INR", "cty_iso2_ext": "IN", "cty_iso2": "IN"}}
        r = requests.post("https://www.westernunion.com/wuconnect/prices/catalog", json=body, timeout=TIMEOUT,
                          headers={**UA, "Accept": "application/json"})
        r.raise_for_status()
        groups = r.json().get("services_groups", [])
        print("[wu]", amt, [(g.get("service"), [(p.get("fund_in"), p.get("gross_fee"), p.get("fx_rate")) for p in g.get("pay_groups", [])]) for g in groups], file=sys.stderr)
        grp = next(g for g in groups if g.get("service") == "500")
        # Cheapest bank-transfer style funding option offered for Direct to Bank.
        rows = [p for p in grp["pay_groups"] if p.get("fund_in") in ("TG", "EB", "BA", "AC")]
        best = max(rows, key=lambda p: (amt - float(p["gross_fee"])) * float(p["fx_rate"]))
        quotes[str(amt)] = quote(amt, float(best["gross_fee"]), float(best["fx_rate"]), mid)
    out["western-union"] = {"id": "western-union", "name": "Western Union", "via": "provider", "quotes": quotes}


def currencyfair(out, mid):
    quotes = {}
    for amt in AMOUNTS:
        r = requests.post("https://api.currencyfair.com/comparisonQuotes", timeout=TIMEOUT,
                          headers={**UA, "Accept": "application/hal+json", "Content-Type": "application/json",
                                   "Origin": "https://www.currencyfair.com",
                                   "Referer": "https://www.currencyfair.com/send-money-online/india"},
                          json={"currencyFrom": "SGD", "currencyTo": "INR", "amountInfo": {"amount": amt, "scale": 0}, "type": "SELL"})
        r.raise_for_status()
        d = r.json()["currencyFair"]
        rate = float(d["rateInfo"]["rate"])
        quotes[str(amt)] = quote(amt, float(d.get("transferFee", 0)) / rate, rate, mid)
    out["currencyfair"] = {"id": "currencyfair", "name": "CurrencyFair", "via": "provider", "quotes": quotes}


def panda(out, mid):
    r = requests.get("https://p.pandaremit.com/pricing/rate/all/SGD/INR", timeout=TIMEOUT,
                     headers={**UA, "Origin": "https://www.pandaremit.com", "Referer": "https://www.pandaremit.com/"})
    r.raise_for_status()
    rows = (r.json().get("model") or {}).get("rates") or []
    print("[panda]", rows, file=sys.stderr)
    row = next(x for x in rows if x.get("platform") == "panda")
    rate, fee = float(row["rate"]), float(row.get("fee") or 0)
    out["panda"] = {"id": "panda", "name": "Panda Remit", "via": "provider", "promo": "new customers only",
                    "quotes": {str(a): quote(a, fee, rate, mid) for a in AMOUNTS}}


def main():
    out = {}
    mid = comparison(out)  # without this there is no mid rate: fail and keep the old file
    for fn in (western_union, currencyfair, panda):
        try:
            fn(out, mid)
        except Exception as e:
            print("[%s] failed: %s: %s" % (fn.__name__, type(e).__name__, e), file=sys.stderr)
    OUT.write_text(json.dumps({"updated_at": now().strftime("%Y-%m-%dT%H:%M:%SZ"), "mid_market_rate": mid,
                               "providers": list(out.values())}, indent=1) + "\n")


if __name__ == "__main__":
    main()
