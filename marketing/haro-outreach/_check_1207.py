#!/usr/bin/env python3
"""Confirm today's two reply routes still publish their addresses, and read the figures."""
import json
import re
import statistics
import subprocess

UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/128.0 Safari/537.36")
SITE = "/Users/georgezikry/aitoolessentials/site"


def get(url):
    r = subprocess.run(["curl", "-sL", "-m", "30", "-A", UA, url], capture_output=True, text=True)
    return r.stdout


for url, addr in (("https://katiestrick.co.uk/contact/", "katiestrickwrites@gmail.com"),
                  ("https://www.personneltoday.com/contact-us/", "jo.faragher@personneltoday.com")):
    raw = get(url)
    print(f"{url} bytes={len(raw)} has_{addr}={addr in raw}")

snaps = json.load(open(f"{SITE}/data/pricing_snapshots.json"))
tools = json.load(open(f"{SITE}/data/tools.json"))
print("snapshot updated:", snaps.get("updated"))
month = re.compile(r"\$\s?(\d+(?:\.\d+)?)\s*/\s*(?:user|seat|member|person)?\s*/?\s*month", re.I)
paid = {}
for k, v in (snaps.get("snapshots") or {}).items():
    vals = [float(x) for x in month.findall(v.get("digest") or "") if float(x) > 0]
    if vals:
        paid[k] = min(vals)
print("tools", len(tools), "monthly", len(paid), "<=25", sum(1 for x in paid.values() if x <= 25),
      "median", f"{statistics.median(paid.values()):.2f}")
# pair range
pairs = json.load(open(f"{SITE}/data/monthly_annual_pairs.json"))
print("pairs", pairs.get("range_low"), pairs.get("range_high"), pairs.get("median"), pairs.get("n"))
