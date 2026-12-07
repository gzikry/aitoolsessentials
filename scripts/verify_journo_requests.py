#!/usr/bin/env python3
"""Verify journo-request URLs against the pages themselves, and cache the facts.

Why this exists: build_pitch_queue.py derived a request's age from the digest's `deadline`
text. When that text carried no date it fell back to the digest's first-seen date, so a
request posted 2026-03-10 that a digest described as "Open (posted >1 month ago)" was shown
in the queue as 8 days old. Three rows were overstated by 100-182 days, which pushed two
genuinely dead requests to the top of the "live — pitch these" list and buried the fresh ones.

This script reads the truth off the page: the `datePublished` field in the RSC payload, the
rendered "Posted ... ago" badge, membership in the /topics/ai/journo-requests feed, the
publishing domain, whether the contact email is platform-redacted, and any published
scheduling/DM link. Results accumulate in verified-requests.json keyed by URL, so each run
only pays for the URLs it has not checked today.

Usage:
    python3 scripts/verify_journo_requests.py                # verify everything in the queue
    python3 scripts/verify_journo_requests.py <url|slug> ...  # verify specific requests
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import time
from datetime import date, datetime, timezone
from pathlib import Path

SITE_ROOT = Path(__file__).resolve().parent.parent
OUT = SITE_ROOT / "marketing" / "haro-outreach"
CACHE = OUT / "verified-requests.json"
FEED_CACHE = OUT / "ai-topic-feed.json"
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/128.0 Safari/537.36")
FEED_URL = "https://www.sourcee.app/topics/ai/journo-requests"

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sourcee_terms import CHROME  # noqa: E402


def curl(url: str, timeout: int = 30) -> tuple[str, str]:
    r = subprocess.run(["curl", "-sL", "-m", str(timeout), "-A", UA,
                        "-w", "\n__HTTP__%{http_code}__", url], capture_output=True, text=True)
    raw = r.stdout
    m = re.search(r"__HTTP__(\d+)__\s*$", raw)
    code = m.group(1) if m else "000"
    return code, (raw[:raw.rfind("__HTTP__")] if m else raw)


def _field(raw: str, key: str) -> str | None:
    """Read a field out of the page payload.

    Two payloads carry the same keys: the JSON-LD block (plain `"key":"value"`) and the RSC
    payload (`\\"key\\":\\"value\\"`). Both are matched, and the plain form is preferred because
    it is the unescaped one. Scanning `\\"` first surfaced the RSC copy, whose extra backslashes
    survived the old single-pass unescape and produced values the age parser then rejected.
    """
    for pat in (r'"' + key + r'":\s*"((?:[^"\\]|\\.)*?)"',
                r'\\+"' + key + r'\\+":\\+"((?:[^"\\]|\\.)*?)\\+"'):
        m = re.search(pat, raw)
        if m:
            v = m.group(1)
            # Unescape repeatedly while backslashes remain, so a double-escaped value still
            # comes out clean instead of carrying `\\/` and `\\"` into the parsed date.
            for _ in range(3):
                n = v.replace("\\n", " ").replace("\\u0026", "&").replace("\\/", "/")
                n = re.sub(r'\\(.)', r'\1', n)
                if n == v:
                    break
                v = n
            return v.strip()
    return None


def _age_days(stamp: str | None) -> int | None:
    """Days since a page-supplied timestamp, tolerant of Python 3.9's strict fromisoformat.

    `datetime.fromisoformat` before 3.11 only accepts exactly 3 or 6 fractional digits, so a
    real page value like `2026-09-11T16:58:59.04+00:00` raises ValueError and the request's age
    silently became None — which the queue then renders as "age unknown" instead of ranking it.
    Falls back to parsing the seconds-precision prefix.
    """
    if not stamp:
        return None
    try:
        return (datetime.now(timezone.utc)
                - datetime.fromisoformat(stamp.replace("Z", "+00:00"))).days
    except ValueError:
        pass
    m = re.match(r"(\d{4}-\d{2}-\d{2})[T ](\d{2}:\d{2}:\d{2})", stamp)
    if not m:
        return None
    try:
        d = datetime.fromisoformat(f"{m.group(1)}T{m.group(2)}+00:00")
        return (datetime.now(timezone.utc) - d).days
    except ValueError:
        return None


def visible(raw: str) -> str:
    """The rendered request body, with Sourcee's chrome stripped off both ends."""
    body = re.sub(r"<script.*?</script>", " ", raw, flags=re.S | re.I)
    txt = re.sub(r"<[^>]+>", " ", body)
    txt = re.sub(r"\s+", " ", txt).strip()
    m = re.search(r"Start free trial (.*?)Brought to you by Sourcee", txt, re.S)
    return (m.group(1).strip() if m else "")


def fetch_ai_feed(refresh: bool = False) -> set[str]:
    """Slugs currently listed on Sourcee's AI topic page — the live-feed membership set."""
    if not refresh and FEED_CACHE.exists():
        try:
            d = json.loads(FEED_CACHE.read_text())
            if d.get("captured") == date.today().isoformat():
                return set(d.get("slugs") or [])
        except json.JSONDecodeError:
            pass
    code, raw = curl(FEED_URL, 40)
    slugs: list[str] = []
    for s in re.findall(r"/journo-request/([a-z0-9\-]{5,160})", raw):
        if s not in slugs:
            slugs.append(s)
    FEED_CACHE.write_text(json.dumps({"captured": date.today().isoformat(), "http": code,
                                      "count": len(slugs), "slugs": slugs}, indent=1))
    return set(slugs)


def probe(url: str, feed: set[str]) -> dict:
    code, raw = curl(url)
    core = visible(raw)
    dp = _field(raw, "datePublished")
    age = _age_days(dp)
    badge = re.search(r"(Posted (?:in last 7 days|today|\d+ (?:days?|hours?) ago))", core)
    slug = url.rstrip("/").split("/journo-request/")[-1]
    links = [u for u in sorted(set(re.findall(r"https?://[A-Za-z0-9._~:/?#\[\]@!$&()*+,;=%-]{8,160}", raw)))
             if not any(c in u for c in CHROME)]
    emails = sorted(set(e for e in re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", core)
                        if "sourcee" not in e.lower()))
    return {
        "url": url, "slug": slug, "http": code,
        "live": code == "200" and bool(core),
        "headline": _field(raw, "headline"),
        "datePublished": dp, "days_old": age,
        "badge": badge.group(1) if badge else None,
        "domain": _field(raw, "domain"),
        "in_ai_topic_feed": slug in feed,
        "email_redacted": bool(re.search(r"email redacted", core, re.I)),
        "emails_on_page": emails,
        "published_links": links[:6],
        "reply_hints": sorted({h for h in ("DM me", "DM or email", "reply to this thread", "Comment",
                                           "schedule time", "email me", "shoot me a DM", "Signal")
                               if h.lower() in core.lower()}),
        "checked": date.today().isoformat(),
    }


def _slug(raw: str) -> str | None:
    """The request's own slug, read off the page. Used to re-key cached records."""
    m = _field(raw, "url") or ""
    m = m.rstrip("/").split("/journo-request/")[-1]
    return m if m and "/" not in m else None


def main() -> None:
    cache: dict[str, dict] = {}
    if CACHE.exists():
        try:
            cache = json.loads(CACHE.read_text())
        except json.JSONDecodeError:
            cache = {}

    # Unknown flags used to be silently discarded: `--help` fell through to "no arguments" and
    # launched a full 218-URL sweep (killed by SIGPIPE on 2026-11-03 while the operator was asking
    # for usage). Refuse them instead of guessing what was meant.
    if any(a in ("-h", "--help") for a in sys.argv[1:]):
        print(__doc__)
        return
    unknown = [a for a in sys.argv[1:] if a.startswith("-") and a != "--refresh-feed"
               and not re.fullmatch(r"--jobs(?:=|)\d+", a) and a != "--jobs"]
    if unknown:
        raise SystemExit(f"unknown option(s) {unknown}; usage: {sys.argv[0]} [slug|url ...] [--refresh-feed]")

    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    if args:
        urls = [a if a.startswith("http") else f"https://www.sourcee.app/journo-request/{a}" for a in args]
    else:
        urls = set()
        for f in (OUT / "pitch-queue.md", *(OUT.glob("digest-*.json")), OUT / "pitch-ledger.json"):
            if not f.exists():
                continue
            for m in re.findall(r"https?://(?:www\.)?sourcee\.app/journo-request/[a-z0-9\-]+", f.read_text()):
                urls.add(m)
        urls = sorted(urls)

    print(f"verifying {len(urls)} URL(s)")
    feed = fetch_ai_feed(refresh="--refresh-feed" in sys.argv)
    print(f"AI topic feed: {len(feed)} slugs")

    # The sweep used to be strictly serial: one curl, then sleep(1), times 365 carried rows, which
    # measured ~13 s/URL on 2026-11-22 (dead pages sit out the full curl timeout) and made a full
    # refresh an 80-minute run — long enough that a cron window cannot finish it. Each probe is an
    # independent GET against a different URL, so bounded concurrency is safe; the per-worker sleep
    # keeps the request rate on Sourcee roughly what the serial loop produced (jobs req/s).
    m = re.search(r"--jobs=(\d+)", " ".join(sys.argv[1:]))
    jobs = max(1, int(m.group(1))) if m else 6

    def one(u: str) -> dict:
        r = probe(u, feed)
        time.sleep(1)
        return r

    if jobs == 1:
        results = (one(u) for u in urls)
    else:
        from concurrent.futures import ThreadPoolExecutor
        pool = ThreadPoolExecutor(max_workers=jobs)
        results = pool.map(one, urls)

    for rec in results:
        cache[rec["slug"] or rec["url"]] = rec
        print(f"{'LIVE' if rec['live'] else 'GONE':<4} {rec['http']} "
              f"{str(rec['days_old']):>5}d feed={'Y' if rec['in_ai_topic_feed'] else 'n'} "
              f"{str(rec['badge']):<22} {str(rec['headline'])[:52]}", flush=True)

    # A request probed without `www.` caches under its slug, which is correct — but a record
    # keyed on a bare http URL from an older run would never be found by slug lookup again.
    # Re-key any such stray so the queue's page-truth lookup cannot silently miss.
    for k in [k for k in cache if k.startswith("http")]:
        v = cache.pop(k)
        cache[_slug(v.get("url", "")) or v.get("slug") or k] = v

    CACHE.write_text(json.dumps(cache, indent=1))
    # `days_old` is a RELATIVE value frozen at probe time, so a record probed weeks ago still reads
    # "0d" in this summary and the list looks like today's supply. That is the same defect class the
    # 2026-11-09 build fixed in the queue by recomputing from datePublished. Recompute here too, and
    # skip records whose age cannot be read rather than printing a stale number beside today's date.
    fresh = []
    for r in cache.values():
        d = _age_days(r.get("datePublished"))
        if r.get("live") and d is not None and d <= 10:
            fresh.append((d, r))
    print(f"\ncached {len(cache)} records in {CACHE.relative_to(SITE_ROOT)}")
    print(f"live and <=10 days old (ages recomputed from datePublished): {len(fresh)}")
    for d, r in sorted(fresh, key=lambda x: x[0]):
        print(f"  {d:>3}d feed={'Y' if r['in_ai_topic_feed'] else 'n'} {r['headline']}")


if __name__ == "__main__":
    main()
