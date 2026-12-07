#!/usr/bin/env python3
"""2026-12-07 maintenance: record the missed HR-in-2027 deadline in the ledger, purge bogus cache rows.

Also refreshes the ledger's notes with today's run line, matching how every prior run appends.
"""
import json
from pathlib import Path

D = Path("/Users/georgezikry/aitoolessentials/site/marketing/haro-outreach")
TODAY = "2026-12-07"

led = json.loads((D / "pitch-ledger.json").read_text())
sk = led.setdefault("skipped", {})
url = ("https://www.sourcee.app/journo-request/"
       "hr-leaders-and-workplace-psychologists-future-of-work-2027-trust-and-ai")
sk[url] = (
    f"{TODAY} - EXPIRED UNSENT (poster's own deadline). The request says 'Deadline: Monday 7 December "
    "at 12pm' with subject 'HR in 2027'; today is that Monday and the 12pm cutoff had passed at the "
    "09:00 PST run (17:00 GMT). The publishing domain immortalmonkey.com does not resolve from this "
    "host (HTTP 000 on / and /contact on 2026-12-07), so the redacted body address could not be "
    "re-resolved off the publication's site either. Not drafted; the page still serves HTTP 200 so it "
    "is recorded here rather than left to drift in the live queue."
)

note = (
    f" {TODAY} run: 449 tracked (446 carried, all 446 re-fetched today: 402 still serving, 44 answering "
    "404 unchanged, 0 NEWLY dead; + 3 new rows from a 30-slug window), 48 live unpitched, 392 cold, "
    "0 sendable by the queue's own definition; 5 rows crossed the 10-day line since the previous digest. "
    "ZERO pitches sent; sends remain George's lane at 6 (5 delivered, 1 bounced at "
    "simon.chandler@raconteur.net - dead mailbox, do not retry). WINDOW: 30 slugs "
    "(2026-12-06T01:13Z -> 2026-12-07T04:05Z), 3 AI-token, 1 slug-level AI+spend ('seat' in a residents "
    "street-interview post, a false positive), 0 AI+real-spend, all 30 bodies fetched (30/30 HTTP 200) "
    "and read. The three AI rows are off-beat and route-less: a marketing-agency street-interview "
    "recruitment in Vancouver/Seattle/SF, a newsletter call for ONE trades business owner, and a "
    "hiring-testimony series (MITechNews) with no published address. NEW DEADLINE CLOSED: "
    "hr-leaders-and-workplace-psychologists-future-of-work-2027-trust-and-ai carried 'Monday 7 December "
    "at 12pm'; that cutoff passed before this run and immortalmonkey.com does not resolve, so it is "
    "recorded skipped-expired, not drafted. THE TWO SENDS ARE UNCHANGED AND STILL UNSENT, re-drafted at "
    "today's figures in pitch-drafts-2026-12-07.md and staged as Gmail drafts 112 (Telegraph Money / "
    "Katie Strick, 13d, katiestrickwrites@gmail.com) and 113 (Personnel Today / Jo Faragher, 14d, "
    "jo.faragher@personneltoday.com); both routes re-probed HTTP 200 today with the address present in "
    "page text. Both pages live, both outside today's 50-slot feed. Figures re-derived: 147 tools, 58 "
    "monthly-priced, 46 at or under $25, median $15.00 (snapshot 2026-12-07); pairs 1.11x-2.53x median "
    "1.25x over 19 tiers, asserted 2026-10-16. Mailbox re-checked 2026-12-07 with jansuski.com as a "
    "POSITIVE CONTROL (uids 368, 369 from [Gmail]/Trash), every other recipient domain 0 across 4 "
    "folders: no reply to any pitch since 2026-10-11."
)
led["notes"] = (led.get("notes") or "").rstrip() + note
led["reply_status_checked"] = TODAY
led["reply_status"] = "0 replies since 2026-10-11 (jansuski.com positive control 2 messages)"
(D / "pitch-ledger.json").write_text(json.dumps(led, indent=1))

# Purge cache rows that were checked today, are dead, and appear in no digest — these are probe
# typos (wrong slugs I passed by hand), not real requests.
digest_slugs = set()
for p in D.glob("digest-*.json"):
    try:
        d = json.loads(p.read_text())
    except json.JSONDecodeError:
        continue
    for o in d.get("opportunities") or []:
        digest_slugs.add(o.get("slug") or o["url"].rstrip("/").split("/journo-request/")[-1])
cache = json.loads((D / "verified-requests.json").read_text())
drop = [k for k, v in cache.items()
        if v.get("checked") == TODAY and not v.get("live") and (v.get("slug") or k) not in digest_slugs]
for k in drop:
    cache.pop(k)
(D / "verified-requests.json").write_text(json.dumps(cache, indent=1))
print("ledger skipped updated; notes appended; purged", len(drop), "bogus cache rows:", drop)
print("skipped entries now:", len(sk))
