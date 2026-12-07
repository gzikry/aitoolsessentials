#!/usr/bin/env python3
"""Summarise today's verification cache: how many carried URLs were re-checked, live, gone."""
import json
import re
from collections import Counter
from datetime import date

D = "/Users/georgezikry/aitoolessentials/site/marketing/haro-outreach"
TODAY = date.today().isoformat()
c = json.load(open(f"{D}/verified-requests.json"))
today = {k: v for k, v in c.items() if v.get("checked") == TODAY}
print("cache", len(c), "checked today", len(today))
print("live today", sum(1 for v in today.values() if v.get("live")),
      "gone today", sum(1 for v in today.values() if not v.get("live")))
print("feed members today", sum(1 for v in today.values() if v.get("in_ai_topic_feed")))
gone = [v["slug"] for v in today.values() if not v.get("live")]
print("gone slugs:", len(gone))
missing = [v["slug"] for v in today.values() if v.get("live") and v.get("days_old") is None]
print("live with no age:", missing[:5])

prev = json.load(open(f"{D}/digest-2026-12-06.json"))
pslugs = {o["slug"]: o for o in prev["opportunities"]}
print("prev digest rows", len(pslugs))
not_today = [s for s in pslugs if (c.get(s) or {}).get("checked") != TODAY]
print("prev rows not re-checked today", len(not_today), not_today[:5])
newly_dead = [s for s in pslugs if s in c and c[s].get("checked") == TODAY and not c[s].get("live")
              and pslugs[s].get("deadline", "").find("404") == -1]
print("rows dead today (count incl. known 44):", len(newly_dead))
# buckets
b = Counter()
for s, r in pslugs.items():
    v = c.get(s) or {}
    if v.get("checked") != TODAY:
        b["unchecked"] += 1
    elif not v.get("live"):
        b["dead"] += 1
    elif (v.get("days_old") or 0) > 10:
        b["live>10d"] += 1
    else:
        b["live<=10d"] += 1
print(b)
