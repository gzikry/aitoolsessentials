#!/usr/bin/env python3
"""2026-12-12 ad-hoc reachability + route probe for the two candidate rows and Immortal Monkey."""
import re
import subprocess

UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/128.0 Safari/537.36")


def curl(url, timeout=30):
    r = subprocess.run(["curl", "-sL", "-m", str(timeout), "-A", UA,
                        "-w", "\n__HTTP__%{http_code}__", url], capture_output=True, text=True)
    raw = r.stdout
    m = re.search(r"__HTTP__(\d+)__\s*$", raw)
    return (m.group(1) if m else "000"), (raw[:raw.rfind("__HTTP__")] if m else raw)


def visible(raw):
    body = re.sub(r"<script.*?</script>", " ", raw, flags=re.S | re.I)
    txt = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", body)).strip()
    m = re.search(r"Start free trial (.*?)Brought to you by Sourcee", txt, re.S)
    return m.group(1).strip() if m else ""


targets = [
    ("HR Leaders / Immortal Monkey",
     "https://www.sourcee.app/journo-request/hr-leaders-and-workplace-psychologists-future-of-work-2027-trust-and-ai"),
    ("Brts / Telegraph", "https://www.sourcee.app/journo-request/brits-using-ai-subscription-spend-vs-annual-savings-and-earnings"),
    ("HR Professionals / Personnel Today",
     "https://www.sourcee.app/journo-request/hr-professionals-ai-hiring-economics-and-workforce-planning"),
    ("MITechNews", "https://www.sourcee.app/journo-request/business-execs-educators-and-hr-ai-impact-on-entrylevel-hiring"),
]
for name, url in targets:
    code, raw = curl(url)
    core = visible(raw)
    print(f"== {name} :: HTTP {code} bytes={len(raw)}")
    print(core[:2200].replace("&amp;", "&"))
    print()

for u in ("https://immortalmonkey.com/", "https://www.immortalmonkey.com/",
          "https://immortalmonkey.com/contact", "https://www.immortalmonkey.com/contact"):
    code, raw = curl(u, 25)
    t = re.search(r"<title[^>]*>(.*?)</title>", raw, re.S | re.I)
    emails = sorted(set(re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", raw)))
    print(f"{code} {len(raw):>7} {u}  title={t.group(1).strip()[:70] if t else None} emails={emails[:6]}")
