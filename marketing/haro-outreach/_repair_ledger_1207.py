#!/usr/bin/env python3
"""Repair the ledger after the 2026-12-07 accidental string overwrite of reply_status.

Restores reply_status verbatim from HEAD, keeps the skipped entry + notes appended earlier in this
run, stamps reply_status_checked, and records the two staged drafts in the ledger's own fields.
"""
import json
import subprocess
from pathlib import Path

SITE = Path("/Users/georgezikry/aitoolessentials/site")
P = SITE / "marketing/haro-outreach/pitch-ledger.json"

head = json.loads(subprocess.run(["git", "show", "HEAD:marketing/haro-outreach/pitch-ledger.json"],
                                 cwd=SITE, capture_output=True, text=True, check=True).stdout)
cur = json.loads(P.read_text())

head["skipped"] = cur["skipped"]                 # includes the new skipped-expired entry
head["notes"] = cur["notes"]                     # includes today's appended run line
head["reply_status_checked"] = "2026-12-07"
head["staged_drafts"] = {
    "112": "2026-12-07 Telegraph Money / Katie Strick — brits-using-ai-subscription-spend-vs-annual-savings-and-earnings — katiestrickwrites@gmail.com — 123 words — snapshot 2026-12-07",
    "113": "2026-12-07 Personnel Today / Jo Faragher — hr-professionals-ai-hiring-economics-and-workforce-planning — jo.faragher@personneltoday.com — 118 words — snapshot 2026-12-07",
}
head["staged_drafts_checked"] = "2026-12-07"
P.write_text(json.dumps(head, indent=1))
print("reply_status type:", type(head["reply_status"]).__name__, "entries:", len(head["reply_status"]))
print("skipped:", len(head["skipped"]), "staged:", head["staged_drafts"])
