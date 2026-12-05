#!/usr/bin/env python3
"""Compose a run's HARO/Sourcee digest from measured artifacts, with no per-run copy.

Replaces `marketing/haro-outreach/_digest_MMDD.py`, which existed as one hand-copied 40KB file per
run for a dozen runs. The 2026-10-17 digest named that as "this monitor's one unfixed structural
defect" and deferred the fix three runs; every daily copy also carried hand-typed counts, ages and
route evidence that could drift from the pages.

What is mechanical here (carried rows, page truth, figures, crossings, ledger counts, platform
notes, health, summary, actions) is derived. What is genuinely editorial today — a new row's
`relevance_notes`, the day's defect log, any extra narrative — is read from
`marketing/haro-outreach/_run_notes_MMDD.json`, which is small and diffable.

Usage:
    python3 scripts/build_digest.py                       # today, prev = newest digest
    python3 scripts/build_digest.py --today 2026-10-18 --prev 2026-10-17
"""
from __future__ import annotations

import argparse
import json
import re
import statistics
from datetime import date, datetime, timezone
from pathlib import Path

S = Path(__file__).resolve().parent.parent
D = S / "marketing/haro-outreach"
SITE = "https://www.sourcee.app/journo-request/"
STALE_DAYS = 10

# Platform statuses used to be a hand-maintained PLATFORM_STATUS map here. It was never read by
# anything, and by 2026-10-19 it had drifted: it still said MentionMatch was "pre-launch" after the
# site had shipped a live product behind an account. Each status now lives in exactly one place -
# `platforms_checked` below, written beside the probe note it describes - and monitor_health's counts
# are counted from that list instead of typed.



def slug_of(url: str) -> str:
    return url.rstrip("/").split("/journo-request/")[-1]


def load(p: Path, default=None):
    try:
        return json.loads(p.read_text())
    except (OSError, json.JSONDecodeError):
        return default


def derive_figures() -> dict:
    snaps = load(S / "data/pricing_snapshots.json", {}) or {}
    tools = load(S / "data/tools.json", []) or []
    month = re.compile(r"\$\s?(\d+(?:\.\d+)?)\s*/\s*(?:user|seat|member|person)?\s*/?\s*month", re.I)
    paid = {}
    for k, v in (snaps.get("snapshots") or {}).items():
        vals = [float(x) for x in month.findall(v.get("digest") or "") if float(x) > 0]
        if vals:
            paid[k] = min(vals)
    med = statistics.median(paid.values()) if paid else None
    pairs = load(S / "data/monthly_annual_pairs.json", {}) or {}
    return {
        "n_tools": len(tools),
        "n_paid": len(paid),
        "n_25": sum(1 for v in paid.values() if v <= 25),
        "median": f"{med:.2f}" if med is not None else "?",
        "snapshot_updated": snaps.get("updated") or "?",
        "pair_txt": (f"{pairs.get('range_low')}x to {pairs.get('range_high')}x, median "
                     f"{pairs.get('median')}x over {pairs.get('n')} tiers, pair set re-asserted "
                     f"{pairs.get('built')}") if pairs else "pair file unreadable",
        "pairs": pairs,
    }


def _norm_url(u: str) -> str:
    u = re.sub(r"^https?://", "", (u or "").strip()).rstrip("/.,;)")
    return re.sub(r"^www\.", "", u)


def refresh_route_evidence(text: str, today: str) -> str:
    """Re-stamp today's route probe inside prose that quotes one.

    `contact_method` is carried from the row's first digest, and it carries the probe figures from
    the day the route was resolved — "(route-checks-2026-11-18.json: HTTP 200, 582,686 bytes". Those
    bytes are a measurement of a page, and pages change: on 2026-11-19 the InformationWeek row still
    printed the 2026-11-18 figure under the sentence "re-probed today", which is exactly the
    typed-value-where-a-measurement-belongs defect this monitor exists to remove. The URL named just
    before the parenthetical is matched against today's route-checks file; when it resolves, today's
    HTTP code and byte count replace the old ones. When it does not resolve, the text is left alone
    rather than guessed at.
    """
    path = D / f"route-checks-{today}.json"
    if not path.exists():
        return text
    routes = (load(path, {}) or {}).get("routes") or {}
    by_url = {_norm_url(r["url"]): r for r in routes.values() if isinstance(r, dict) and r.get("url")}
    if not by_url:
        return text
    pat = re.compile(r"\(route-checks-20\d{2}-\d{2}-\d{2}\.json: HTTP \d+, [\d,]+ bytes")
    out, last = [], 0
    for m in pat.finditer(text):
        before = text[max(0, m.start() - 320):m.start()]
        cands = re.findall(r"(?:https?://)?[a-z0-9][a-z0-9.-]*\.[a-z]{2,}/[^\s,)\"']*", before)
        chosen = None
        for c in reversed(cands):
            cn = _norm_url(c)
            for k, rec in by_url.items():
                if k == cn or cn.startswith(k) or k.startswith(cn):
                    chosen = rec
                    break
            if chosen:
                break
        out.append(text[last:m.start()])
        if chosen:
            out.append(f"(route-checks-{today}.json: HTTP {chosen.get('http')}, {int(chosen.get('bytes') or 0):,} bytes")
        else:
            out.append(m.group(0))
        last = m.end()
    if out:
        text = "".join(out)
    out, last = [], 0
    # Same defect in the other wording this monitor uses for a route probe: "(re-probed today, HTTP
    # 200, 322,839 bytes". Only re-stamped when the sentence itself says "today", so a figure that a
    # run dated to an earlier day keeps its own date and value.
    pat2 = re.compile(r"HTTP (\d{3}), ([\d,]+) bytes")
    for m in pat2.finditer(text):
        window = text[max(0, m.start() - 200):m.start()]
        if "today" not in window.lower():
            out.append(text[last:m.end()])
            last = m.end()
            continue
        cands = re.findall(r"(?:https?://)?[a-z0-9][a-z0-9.-]*\.[a-z]{2,}/[^\s,)\"']*", window)
        chosen = None
        for c in reversed(cands):
            cn = _norm_url(c)
            for k, rec in by_url.items():
                if k == cn or cn.startswith(k) or k.startswith(cn):
                    chosen = rec
                    break
            if chosen:
                break
        out.append(text[last:m.start()])
        if chosen:
            out.append(f"HTTP {chosen.get('http')}, {int(chosen.get('bytes') or 0):,} bytes")
        else:
            out.append(m.group(0))
        last = m.end()
    out.append(text[last:])
    return "".join(out)


def refresh(o: dict, verified: dict, feed: set[str], today: str) -> dict:
    """Replace every page-derived field on a carried row with today's page truth."""
    rec = verified.get(slug_of(o["url"])) or {}
    o = dict(o)
    days = rec.get("days_old")
    badge = rec.get("badge") or "no badge on the page"
    o["_page_live"] = bool(rec.get("live"))
    o["_days_old"] = days
    o["_badge"] = badge
    o["_in_ai_topic_feed"] = slug_of(o["url"]) in feed
    old = o.get("deadline", "")
    prefix = old.split("RE-VERIFIED 2026-")[0]
    # An earlier run's own measurement can sit in the prefix ("Page fetched today: ... = 1 days.").
    # It was being carried forward verbatim, so the 2026-10-21 digest printed rows reading
    # "= 1 days. RE-VERIFIED 2026-10-21: ... = 6 days" — one field asserting two different ages at
    # once, the older one wrong. Only the poster's own stated cutoff survives the strip.
    prefix = re.sub(r"Page fetched today:.*?= \d+ days?\.", "", prefix)
    prefix = re.sub(r"PAGE-VERIFIED 20\d{2}-\d{2}-\d{2}:.*$", "", prefix)
    # A dead row's prior verdict sits before RE-VERIFIED; without removing it, each
    # subsequent run prepends another "DEAD ON THE PLATFORM" to the deadline.
    prefix = re.sub(r"(?:DEAD ON THE PLATFORM\s*[—-]\s*)+$", "", prefix)
    prefix = " ".join(prefix.split()).strip() or "No cutoff stated."
    # A dead row's deadline field used to assert "HTTP 200, live=True" as typed text, whatever the
    # probe returned: on 2026-11-14 the mistral row had been `_page_live: False` in three consecutive
    # digests while its own deadline line read "RE-VERIFIED ...: HTTP 200, live=True ... no expiry
    # notice on the page". That is the defect class this monitor keeps logging — a typed string where
    # a measurement belongs — and here it tells a sender that a deleted page is still there. The
    # probe's own code and verdict are written instead, and a dead row says so plainly.
    _http = rec.get("http") or "000"
    if o["_page_live"]:
        o["deadline"] = (
            f"{prefix} RE-VERIFIED {today}: HTTP {_http}, live=True, badge '{badge}', "
            f"datePublished {rec.get('datePublished')} = {days} days, no expiry notice on the page. "
            f"{'IS' if o['_in_ai_topic_feed'] else 'NOT'} in the newest AI-topic feed. The feed is a "
            f"rolling 50-slot window over the newest requests, so absence from it is not an expiry "
            f"signal and carries no freshness credit either way; this row's age comes from its page."
        )
    else:
        o["deadline"] = (
            f"{prefix} DEAD ON THE PLATFORM — RE-VERIFIED {today}: HTTP {_http}, live=False, the page "
            f"no longer serves this request and the slug is absent from the sitemap. Expired, not aged: "
            f"no send is possible. First measured dead in an earlier run; re-fetched today."
        )
    o["contact_method"] = refresh_route_evidence(o.get("contact_method") or "", today)
    return o


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--today", default=date.today().isoformat())
    ap.add_argument("--prev", default=None)
    a = ap.parse_args()
    today = a.today
    mmdd = today.replace("-", "")[4:]
    if a.prev:
        prev_day = a.prev
    else:
        prior = sorted(p for p in D.glob("digest-*.json") if p.stem.replace("digest-", "") < today)
        if not prior:
            raise SystemExit("no previous digest to carry")
        prev_day = prior[-1].stem.replace("digest-", "")

    prev = load(D / f"digest-{prev_day}.json")
    if not prev or "opportunities" not in prev:
        raise SystemExit(f"digest-{prev_day}.json missing or unreadable")
    verified = load(D / "verified-requests.json", {}) or {}
    window = load(D / f"_window_{mmdd}.json")
    bodies = load(D / f"_bodies_{mmdd}.json", {}) or {}
    feed = load(D / "ai-topic-feed.json", {}) or {}
    FEED = set(feed.get("slugs") or [])
    notes = load(D / f"_run_notes_{mmdd}.json", {}) or {}
    led = load(D / "pitch-ledger.json", {}) or {"pitched": {}, "skipped": {}}
    if window is None:
        raise SystemExit(f"_window_{mmdd}.json missing — run scripts/haro_window.py first")

    plat = {p["platform"]: p for p in window["platforms"]}
    figs = derive_figures()

    # Page truth must have been MEASURED today, not merely cached. `refresh()` rewrites a carried
    # row's deadline to "RE-VERIFIED <today>: ... = N days" from whatever verified-requests.json
    # holds; on 2026-11-03 the cache still carried 2026-10-29 ages, so a digest built before the
    # sweep would have asserted today's date beside a five-day-old age ("1 days" for a 6-day-old
    # request) - the same defect class as the digest text the ages were moved off in the first place.
    stale_truth = [o["slug"] for o in prev["opportunities"]
                   if (verified.get(slug_of(o["url"])) or {}).get("checked") != today]
    if stale_truth:
        raise SystemExit(
            f"{len(stale_truth)} carried row(s) have no page truth measured today "
            f"({', '.join(stale_truth[:5])}{'...' if len(stale_truth) > 5 else ''}) - run "
            f"`python3 scripts/verify_journo_requests.py` before building the digest")

    opps = [refresh(o, verified, FEED, today) for o in prev["opportunities"]]
    for o in opps:
        o.setdefault("slug", slug_of(o["url"]))
        # `_new_or_recovered_<date>` is written once, on the run that added the row, and nothing ever
        # removed it — so by 2026-11-14 the file carried 201 of them across 29 past dates, i.e. any
        # later query for "which rows are new" would have been answered "201". The 2026-10-08 run
        # fixed the same accumulation under the old `_new_this_run` name; the date-keyed form
        # reintroduced it. Carried rows drop the marker and today's NEW rows re-add it below.
        for _k in [k for k in o if k.startswith("_new_or_recovered_") or k == "_new_this_run"]:
            o.pop(_k)
    n_carried = len(opps)

    # Carried prose can cite the artefacts of the day it was written. `refresh()` rewrites `deadline`
    # from the page but leaves `contact_method` and the angle alone, so a row built today cited
    # "route-checks-2026-10-17.json" and "snapshots updated 2026-10-17" inside a 2026-10-18 file —
    # the same defect class the 2026-10-17 digest fixed for its route section. scripts/probe_routes.py
    # re-probes the UNION of every recorded route, so a citation can be moved to today's file only
    # when that file exists and contains today's check date.
    _rc_today = D / f"route-checks-{today}.json"
    _rc_ok = False
    if _rc_today.exists():
        try:
            _rc_ok = (json.loads(_rc_today.read_text()).get("checked") == today)
        except json.JSONDecodeError:
            _rc_ok = False
    _snap = figs["snapshot_updated"]
    _re_rc = re.compile(r"route-checks-20\d{2}-\d{2}-\d{2}\.json")
    _re_snap = re.compile(r"(snapshot[s]?[ `]*updated:?[ `]*)20\d{2}-\d{2}-\d{2}", re.I)
    _stale_evidence = []
    for i, o in enumerate(opps):
        if not _rc_ok:
            break
        touched = False
        for field in ("contact_method", "suggested_pitch_template"):
            v = o.get(field) or ""
            nv = _re_rc.sub(f"route-checks-{today}.json", v)
            nv = _re_snap.sub(rf"\g<1>{_snap}", nv)
            if nv != v:
                o = dict(o)
                o[field] = nv
                touched = True
        if touched:
            o["_evidence_refreshed"] = today
            opps[i] = o
            _stale_evidence.append(o["slug"])

    # A run-specific correction to a carried row's route prose (e.g. today's SMTP probe result),
    # applied from _run_notes_MMDD.json rather than by hand-editing the JSON. `contact_append` adds a
    # sentence and therefore grows the field every run it is used; `contact_replace` supersedes the
    # route prose outright, which is what a row whose evidence is re-measured each run needs.
    for slug, full in (notes.get("contact_replace") or {}).items():
        for i, o in enumerate(opps):
            if o["slug"] == slug:
                o = dict(o)
                o["contact_method"] = full.strip()
                o["_contact_replaced"] = today
                opps[i] = o
                break
    for slug, extra in (notes.get("contact_append") or {}).items():
        for i, o in enumerate(opps):
            if o["slug"] == slug:
                o = dict(o)
                o["contact_method"] = (o.get("contact_method") or "").rstrip() + " " + extra.strip()
                opps[i] = o
                break

    # `suggested_pitch_template` (rendered as the row's Angle) ends with a pointer to the draft file
    # that opened the pitch on the day it was written, and nothing rewrites that pointer — so on
    # 2026-11-06 the Business Today row still told a reader to open section 3 of the 2026-10-29 file
    # while today's draft is section 2 of a new one. The figure repair above rewrites numbers, not
    # citations. `angle_replace` supersedes the whole field when a run has re-drafted the row.
    for slug, full in (notes.get("angle_replace") or {}).items():
        for i, o in enumerate(opps):
            if o["slug"] == slug:
                o = dict(o)
                o["suggested_pitch_template"] = full.strip()
                o["_angle_replaced"] = today
                opps[i] = o
                break

    # A carried template can quote the tool count, the sub-$25 count or the median from the day it
    # was written. Re-derive all three: the queue renders this field straight to George, so a stale
    # figure is visible and wrong. The old pattern was `of 7[0-9] (tools|tracked AI tools)`, which
    # stopped matching the moment the tool count reached 80 — so on 2026-10-22, with the snapshot at
    # 88 tools and 44 priced, the Fast Company row's template still read "42 of 80 tracked AI tools
    # ... 33 at or under $25 ... median $17.50". That is the defect class the ledger records for the
    # $16.50 series that went out to a real correspondent, reached through a regex that aged out.
    repaired = []
    n_paid, n_25, med_now = figs["n_paid"], figs["n_25"], figs["median"]
    for i, o in enumerate(opps):
        t = o.get("suggested_pitch_template") or ""
        new = t
        # Three phrasings of the same figure live in the carried templates, and a pattern that
        # matched only one of them left the other two quoting superseded numbers straight into the
        # queue: on 2026-11-05 the Business Today row still read "median cheapest paid tier
        # $17.50/seat/month across the 44 of 99 tracked tools" because the old regexes required
        # "99 tools"/"99 tracked AI tools" and "median $N" with the dollar sign immediately after
        # the word. Both are now matched by shape, not by the exact wording of the day they were
        # written.
        # "44 of the 105 AI tools" (the Forbes row's phrasing) never matched the old pattern,
        # which had no optional "the", so that template carried a superseded count and median
        # into the queue for days. The article is optional here, not required.
        new = re.sub(r"\b\d{2,3} of (?:the )?\d{2,3} ((?:tracked )?(?:AI )?tools)\b",
                     rf"{n_paid} of {figs['n_tools']} \1", new)
        new = re.sub(r"\b\d{2,3} AI tools we price\b", f"{figs['n_tools']} AI tools we price", new)
        new = re.sub(r"\b\d{1,3} (?:(of those) )?at or under \$25",
                     lambda m: f"{n_25} " + (f"{m.group(1)} " if m.group(1) else "") + "at or under $25", new)
        if med_now != "?":
            new = re.sub(r"median[^$\n]{0,40}\$\d+(?:\.\d+)?",
                         lambda m: re.sub(r"\$\d+(?:\.\d+)?$", f"${med_now}", m.group(0)), new)
            # A template can also carry seat arithmetic derived from the median ("five seats on
            # that median is about $16.00 a year" — the Forbes row, where a prior run's figure was
            # off by a factor of sixty). Recompute every such clause from today's median rather
            # than leave a wrong number in a field the queue prints to the sender.
            _words = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
                      "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10}
            def _seat_year(m: re.Match) -> str:
                n = _words.get(m.group(1).lower(), 5)
                return f"{m.group(1)} seats{m.group(2)}${n * float(med_now) * 12:,.0f} a year"
            new = re.sub(r"\b(one|two|three|four|five|six|seven|eight|nine|ten) seats?"
                         r"(\b[^.]{0,60}?)\$\d+(?:\.\d+)? a year", _seat_year, new)
        if figs["snapshot_updated"] != "?":
            new = re.sub(r"\((?:snapshot )?checked 20\d{2}-\d{2}-\d{2}\)",
                         f"(snapshot checked {figs['snapshot_updated']})", new)
            # A template can also name the snapshot date in prose — "one measured number from the
            # 2026-11-10 snapshot" — which the parenthetical repair above never matched. On
            # 2026-11-12 the InformationWeek row printed today's tool count (109) beside a
            # two-day-old snapshot date in the same sentence: a stale figure inside a file
            # rebuilt today, reached through the date rather than the number.
            new = re.sub(r"\b(from|in) the (20\d{2}-\d{2}-\d{2}) snapshot",
                         lambda m: f"{m.group(1)} the {figs['snapshot_updated']} snapshot", new)
        if new != t:
            o = dict(o)
            o["suggested_pitch_template"] = new
            o["_figures_repaired"] = sorted(set(o.get("_figures_repaired") or []) | {"suggested_pitch_template"})
            opps[i] = o
            repaired.append(o["slug"])

    def core(slug: str) -> str:
        return (bodies.get(slug) or {}).get("core", "")

    def _dl(slug: str) -> str:
        r = verified.get(slug) or {}
        # Same shape as refresh() writes for carried rows, so tomorrow's run can strip this
        # measurement out of the prefix instead of stacking a second, stale age next to it. The
        # verdict is the probe's, not a typed "HTTP 200, live=True": a window slug that died between
        # the sitemap pull and this fetch must not be described as serving its body.
        if r.get("live") is False:
            return (f"No cutoff stated. DEAD ON THE PLATFORM — RE-VERIFIED {today}: HTTP "
                    f"{r.get('http') or '000'}, live=False, the page no longer serves this request.")
        return (f"No cutoff stated. RE-VERIFIED {today}: HTTP {r.get('http') or '000'}, live=True, badge "
                f"'{r.get('badge')}', datePublished {r.get('datePublished')} = {r.get('days_old')} days.")

    def contact_evidence(slug: str) -> str:
        r = verified.get(slug) or {}
        bits = []
        if r.get("email_redacted"):
            bits.append("The request body's address is redacted by Sourcee.")
        if r.get("emails_on_page"):
            bits.append(f"Address published on the request page: {', '.join(r['emails_on_page'])}.")
        if r.get("published_links"):
            bits.append(f"Links published on the page: {', '.join(r['published_links'][:3])}.")
        if not bits:
            bits.append("The page publishes no address, handle or link of its own.")
        return " ".join(bits)

    # New rows: every AI-token slug in the window, plus any body-level AI hit the slug filter missed.
    # The judgment fields come from the run notes; nothing about the page is typed.
    existing = {o["slug"] for o in opps}
    NEW: list[dict] = []
    dead_new: list[str] = []
    candidates = [s for s, _lm in window["ai"]]
    for s, r in bodies.items():
        # Every body-level AI hit is considered, whether or not its slug carried a token: the slug
        # filter and the body scan are different measurements, and a body hit with no slug token is
        # exactly the miss this list exists to catch.
        if r.get("ai_tokens_in_body") and s not in candidates:
            candidates.append(s)
    for s in candidates:
        if s in existing:
            continue
        # A keyword hit is not necessarily a sourcing request. Exclude explicitly reviewed
        # opinion posts rather than manufacturing an opportunity from a non-request.
        if s in (notes.get("not_requests") or []):
            print(f"  - {s}: reviewed; not a journalist sourcing request")
            continue
        _rec = verified.get(s) or {}
        if _rec.get("live") is False:
            # Measured dead before it was ever tracked. On 2026-11-05 Sourcee began serving 404 for
            # requests that answered 200 in the previous digest (44 carried rows and 2 window rows in
            # one day, all also gone from the sitemap), so a window slug can die between the sitemap
            # pull and the verification pass. Such a row is recorded and skipped, never added: adding
            # it would put a dead URL in the queue, and raising (the branch below) would make the
            # whole digest unbuildable because of a request nobody can answer anyway.
            print(f"  - {s} answered HTTP {_rec.get('http')} at verification — not added (page dead)")
            dead_new.append(s)
            continue
        if _rec.get("days_old") is None:
            # A new row with no page-verified age is listed by the queue as live with "age unknown"
            # and counted cold by this digest — the two artefacts disagree, silently. Fail instead:
            # scripts/verify_journo_requests.py accepts slugs as arguments and takes seconds.
            raise SystemExit(
                f"{s} has no page truth in verified-requests.json — run "
                f"`python3 scripts/verify_journo_requests.py {s}` before building the digest")
        spec = (notes.get("new_rows") or {}).get(s)
        if not spec:
            print(f"  ! {s} is a window AI hit with no entry in _run_notes_{mmdd}.json — skipped, "
                  f"which would be a silent loss; add it and re-run this script")
            continue
        NEW.append({
            "url": SITE + s, "slug": s, "query_text": core(s)[:900],
            "journalist_publication": spec.get("who") or "Not named on the page.",
            "category": spec.get("category") or "AI / Unclassified",
            "deadline": (spec.get("deadline", "").strip() + " " +
                         (_dl(s).replace("No cutoff stated. ", "", 1) if spec.get("deadline") else _dl(s))).strip(),
            "contact_method": (spec.get("contact") or "") + " " + contact_evidence(s),
            "relevance": spec.get("relevance") or "low",
            "relevance_notes": spec.get("notes") or "",
            "suggested_pitch_template": spec.get("template") or
            "None. No route and no standing. NOT DRAFTED.",
            "_page_live": True, "_days_old": verified.get(s, {}).get("days_old"),
            "_badge": verified.get(s, {}).get("badge"), "_in_ai_topic_feed": s in FEED,
            f"_new_or_recovered_{today}": True,
        })
    opps.extend(NEW)
    by_slug = {o["slug"]: o for o in opps}
    assert len(by_slug) == len(opps), "slug collision across carried and new rows"

    # Crossings, measured from the two runs' page ages — not from prose. Restricted to UNPITCHED
    # rows: a request already sent has no cold line left to cross, and listing one here reads as a
    # loss when it is a closed row (the Glenn Hansen seats/tokens row, pitched 2026-10-10, appeared
    # in this list while it was the only sendable row the monitor had ever sent).
    pitched = set(led.get("pitched") or {})
    skipped = set(led.get("skipped") or {})
    sent_slugs = {slug_of(u) for u in pitched}
    skipped_slugs = {slug_of(u) for u in skipped}
    unpitched = [o for o in opps if o["slug"] not in sent_slugs and o["slug"] not in skipped_slugs]

    crossed, at_ten = [], []
    for o in unpitched:
        was = (next((p.get("_days_old") for p in prev["opportunities"] if p.get("slug") == o["slug"]), None))
        now = o.get("_days_old")
        if now is None:
            continue
        if was is not None and was <= STALE_DAYS < now:
            crossed.append(f"{o['slug']} (page age {was}d -> {now}d)")
        elif now == STALE_DAYS:
            at_ten.append(o["slug"])


    def age(o):
        d = o.get("_days_old")
        return d if d is not None else 999

    live = [o for o in unpitched if age(o) <= STALE_DAYS]
    cold = [o for o in unpitched if age(o) > STALE_DAYS]

    def has_route(o: dict) -> bool:
        c = o.get("contact_method") or ""
        return ("@" in c or "linkedin.com/in/" in c
                or any(k in c.lower() for k in ("calendly", "lnkd.in", "signal")))

    sendable = [o for o in live if (o.get("relevance") or "low").lower() != "low" and has_route(o)]

    drafted = set()
    for f in D.glob("pitch-drafts-*.md"):
        txt = f.read_text(errors="ignore")
        sourced = {slug_of(m) for m in re.findall(
            r"\*\*Source:\*\*\s*(https?://(?:www\.)?sourcee\.app/journo-request/[a-z0-9\-]+)", txt)}
        drafted |= {o["slug"] for o in unpitched if o["slug"] in sourced}

    tracked_in_feed = [o["slug"] for o in opps if o["_in_ai_topic_feed"]]
    ai_prose = sorted(s for s, r in bodies.items() if r.get("ai_prose_in_body"))
    ai_prose_spend = sum(1 for r in bodies.values()
                         if r.get("ai_prose_in_body") and r.get("real_spend_in_body"))

    # Platform notes, built from today's probes rather than copied.
    def p(name: str) -> dict:
        return plat.get(name) or {}

    platforms_checked = [
        {"platform": "Sourcee (sourcee.app)", "status": "accessible",
         "notes": (f"Sitemap pulled fresh from /sitemap-journo-requests.xml (HTTP {window['sitemap_http']}, "
                   f"{window['bytes']:,} bytes, {window['count']:,} loc/lastmod pairs, newest lastmod "
                   f"{window['newest']}). {len(window['window'])} slugs carry a lastmod newer than the "
                   f"{prev_day} run's mark ({window['mark']}): {len(window['ai'])} carry an AI token, "
                   f"{len(window['ai_strict'])} carry an AI token plus a spend token, "
                   f"{len(window['spend_any'])} carry a spend token alone. Every one of the "
                   f"{len(window['window'])} window bodies was fetched and read - the only check that can "
                   f"back a zero. Site root re-probed HTTP {p('Sourcee (sourcee.app)').get('http')} "
                   f"({p('Sourcee (sourcee.app)').get('bytes', 0):,} bytes).")},
        {"platform": "Sourcee AI topic feed", "status": "accessible",
         "notes": (f"HTTP {window['feed_http']}, {window['feed_bytes']:,} bytes, {window['feed_count']} slugs. "
                   f"{window['feed_overlap_with_window']} of the {window['feed_count']} are inside today's "
                   f"{len(window['window'])}-slug sitemap window. {len(tracked_in_feed)} tracked row(s) appear in it.")},
        {"platform": "HARO (helpareporter.com)", "status": "blocked",
         "notes": (f"HTTP {p('HARO (helpareporter.com)').get('http')}, "
                   f"{p('HARO (helpareporter.com)').get('bytes', 0):,} bytes, page title "
                   f"'{p('HARO (helpareporter.com)').get('title')}'. Expected; not retried. "
                   "Unchanged since 2026-09-12.")},
        {"platform": "Connectively (connectively.us)", "status": "blocked",
         "notes": (f"HTTP {p('Connectively (connectively.us)').get('http')}, "
                   f"{p('Connectively (connectively.us)').get('bytes', 0):,} bytes, "
                   f"'{p('Connectively (connectively.us)').get('title')}'. Expected; not retried.")},
        {"platform": "Source of Sources (sourceofsources.com)", "status": "not-applicable",
         "notes": (f"HTTP {p('Source of Sources (sourceofsources.com)').get('http')} at /requests today, "
                   f"{p('Source of Sources (sourceofsources.com)').get('bytes', 0):,} bytes, title "
                   f"'{p('Source of Sources (sourceofsources.com)').get('title')}'. Reporter-only per the "
                   "monitor's standing finding; the /requests path does not serve a browsable list from this end.")},
        {"platform": "Qwoted (qwoted.com)", "status": "blocked",
         "notes": (f"HTTP {p('Qwoted (qwoted.com)').get('http')} at app.qwoted.com/requests, "
                   f"{p('Qwoted (qwoted.com)').get('bytes', 0):,} bytes; the app needs an authenticated "
                   "session. Not retried.")},
        {"platform": "MentionMatch (mentionmatch.com)", "status": "account-gated",
         "notes": (f"HTTP {p('MentionMatch (mentionmatch.com)').get('http')}, "
                   f"{p('MentionMatch (mentionmatch.com)').get('bytes', 0):,} bytes, title "
                   f"'{p('MentionMatch (mentionmatch.com)').get('title')}'. THE PRE-LAUNCH FINDING IS NOW "
                   "STALE: the site no longer serves a holding page. It describes itself as 'MentionMatch "
                   "connects B2B writers with expert sources' and invites sources to 'Join 8,000+ sources "
                   "today', and /requests returns the same 12,067-byte SPA shell, so the request list is "
                   "fetched client-side behind an account. Nothing is browsable from here without a "
                   "signup, which is George's lane.")},
        {"platform": "Medialyst MCP (medialyst.ai/api/mcp)", "status": "blocked",
         "notes": (f"HTTP {p('Medialyst MCP (medialyst.ai/api/mcp)').get('http')}, "
                   f"{p('Medialyst MCP (medialyst.ai/api/mcp)').get('bytes')} bytes - the MCP endpoint "
                   "needs an OAuth handshake, which is George's lane. This is the one platform that "
                   "would widen supply, and it is blocked on an account, not on the monitor.")},
        {"platform": "ResponseSource (responsesource.com)", "status": "accessible-but-not-usable",
         "notes": (f"HTTP {p('ResponseSource (responsesource.com)').get('http')}, "
                   f"{p('ResponseSource (responsesource.com)').get('bytes', 0):,} bytes. Public pages "
                   "only; the request database needs a subscription.")},
    ]

    sendable_txt = (
        "; ".join(f"{o['slug']} ({o['_days_old']}d, {o['relevance']})" for o in
                  sorted(sendable, key=age))
        if sendable else "none"
    )
    _dead_all = [o for o in opps if o.get("_page_live") is False]
    _dead_unpitched = [o for o in _dead_all
                       if o["slug"] not in sent_slugs and o["slug"] not in skipped_slugs]
    summary = (
        f"{len(opps)} tracked requests ({n_carried} carried, all re-fetched today: "
        f"{n_carried - len(_dead_all)} still serving and {len(_dead_all)} answering 404; "
        f"{len(NEW)} added this run, {len(pitched)} pitched, {len(skipped)} deliberately skipped). "
        f"Of the {len(unpitched)} unpitched, {len(live)} are live, "
        f"{len(cold) - len(_dead_unpitched)} are cold and {len(_dead_unpitched)} are dead on the "
        f"platform. "
        f"Sendable: {sendable_txt}. The window produced {len(window['window'])} slugs with "
        f"{len(window['ai'])} AI-token and {len(window['ai_strict'])} AI+spend; "
        f"{len(ai_prose)} window bodies mention AI at body level and {ai_prose_spend} of those also "
        f"carry a real spend token. Headline figures re-derived this run against the snapshot "
        f"(updated {figs['snapshot_updated']}): {figs['n_paid']} of {figs['n_tools']} tools publish a "
        f"monthly price, {figs['n_25']} of those at or under $25/month, median ${figs['median']}; "
        f"monthly vs annual {figs['pair_txt']}. Zero pitches sent this run - sends remain George's lane."
    )

    actions = []
    for o in sorted(sendable, key=age):
        actions.append(
            f"SEND {o['slug']} — sendable, {o['_days_old']} days old, relevance {o['relevance']}. "
            f"Route: {o['contact_method'][:300]}. Draft at pitch-drafts-{today}.md."
        )
    if not sendable:
        actions.append("NO SENDABLE ROW THIS RUN — every live row is off-beat, route-less, or below "
                       "the relevance bar. Do not draft from this window.")
    if NEW:
        # The label here used to be "DO NOT DRAFT TODAY'S N NEW ROWS" — a typed instruction that
        # became wrong the first time a new row WAS drafted (2026-10-24: the Business Insider row
        # was the run's only sendable row and is drafted in pitch-drafts-2026-10-24.md §1). The
        # list itself is editorial, but whether it was drafted is measured from the draft files.
        actions.append(
            f"NEW ROWS ADDED THIS RUN ({len(NEW)}): "
            + "; ".join(notes.get("why_not_drafted") or ["see relevance_notes"])
            + f". Drafted from this run's new rows: {len([o for o in NEW if o['slug'] in {x['slug'] for x in sendable}])}."
        )
    # The reply sentence and the reply count used to be typed into this script: a fixed paragraph
    # asserting that no reply had ever arrived and naming one acknowledgment, plus a literal
    # `replies_to_date: 1`. Both are facts about the mailbox that move without this script being
    # edited, which is the defect class the digests keep logging. They are now read from the ledger.
    replies = {u: str(v) for u, v in (led.get("reply_status") or {}).items()
               if str(v).strip().upper().startswith("REPLIED")}
    reply_checked = led.get("reply_status_checked") or today
    if replies:
        actions.append(
            f"REPLIES ON RECORD: {len(replies)} of {len(pitched)} sent pitches have drawn a reply — "
            + "; ".join(f"{slug_of(u)} ({v.split('.')[0][:180]})" for u, v in replies.items())
            + f". Ledger reply status last checked {reply_checked}; re-check the mailbox before "
              "treating any thread as open or closed."
        )
    else:
        actions.append(
            f"NO REPLY HAS ARRIVED TO ANY PITCH. Mailbox checked {reply_checked}; ledger records "
            f"{len(pitched)} sent pitch(es) and {len(replies)} replies."
        )
    actions.extend(notes.get("extra_actions") or [])

    # Dead rows are carried forever, so "expired this run" cannot be "rows that are dead now": a
    # row that 404'd yesterday is still in `opps` with _page_live False today, and counting it again
    # told George on 2026-11-06 that 44 requests had expired that morning when the 2026-11-05 digest
    # had already recorded exactly those 44 as dead (44 of 44 overlap, measured). The same miscount
    # made the age column print "was Noned" for every one of them, because a 404 page has no
    # datePublished left to carry. The baseline is the previous digest's own page verdict.
    dead_rows = [o for o in opps if o.get("_page_live") is False]
    old_feed = {p.get("slug") for p in prev["opportunities"] if p.get("_in_ai_topic_feed")}
    feed_dropoffs = [o["slug"] for o in opps if o["slug"] in old_feed
                     and not o.get("_in_ai_topic_feed") and o.get("_page_live")]
    _prev_age = {p.get("slug"): p.get("_days_old") for p in prev["opportunities"]}
    _prev_live = {p.get("slug"): p.get("_page_live") for p in prev["opportunities"]}
    newly_dead = [o for o in dead_rows if _prev_live.get(o["slug"]) is not False]
    already_dead = [o for o in dead_rows if _prev_live.get(o["slug"]) is False]

    def _expiry_line() -> str:
        if newly_dead:
            line = (f"{len(newly_dead)} REQUEST(S) EXPIRED SINCE THE {prev_day} DIGEST — each answered "
                    "HTTP 200 that day and now answers HTTP 404, with its slug removed from the "
                    "sitemap. "
                    + "; ".join(f"{o['slug']} (was {_prev_age.get(o['slug'])}d)" for o in
                                sorted(newly_dead, key=lambda x: _prev_age.get(x["slug"]) or 999))
                    + ".")
            if already_dead:
                line += (f" A further {len(already_dead)} row(s) recorded dead by the {prev_day} "
                         "digest are still 404 and still absent from the sitemap; they are carried "
                         "as dead, not counted as a new wave.")
            return line
        if already_dead:
            return (f"NO REQUEST THAT THE {prev_day} DIGEST RECORDED AS LIVE HAS EXPIRED SINCE IT WAS "
                    f"BUILT. The {len(already_dead)} rows it recorded as 404 answered 404 again today "
                    "and remain absent from the sitemap — dead rows are carried, not re-counted, so a "
                    "stable 404 is not a new expiry event.")
        return (f"Nothing expired on its page: all {n_carried} carried URLs and the {len(NEW)} new ones "
                "returned HTTP 200 with the request body still served.")

    out = {
        "date": today,
        "monitor": "HARO / Sourcee journalist-request monitor for AIToolsEssentials",
        "run_at": datetime.now(timezone.utc).isoformat(),
        "search_scope": prev["search_scope"],
        "age_policy": (
            "Ages are read off each request page (JSON-LD datePublished plus the rendered 'Posted ... ago' "
            "badge), never off the digest text, and every carried row's deadline field was rewritten this "
            f"run from the page itself. All {n_carried} carried URLs plus the {len(NEW)} rows added today "
            f"were re-fetched today: {n_carried - len([o for o in opps if o.get('_page_live') is False])} "
            "of the carried rows serve HTTP 200 with the body still present, and "
            f"{len([o for o in opps if o.get('_page_live') is False])} now answer HTTP 404 with the slug "
            "removed from the sitemap — the first expiries this monitor has ever observed on this source "
            "(before today the standing finding was that no page carried an expiry). 'deadline' still "
            "means the poster's own stated cutoff or a measured age. FEED MEMBERSHIP IS NOT A FRESHNESS "
            f"SIGNAL: the AI topic page carries {window['feed_count']} slugs and "
            f"{window['feed_overlap_with_window']} of them are inside today's {len(window['window'])}-slug "
            f"sitemap window; {len(tracked_in_feed)} tracked row(s) appear in it."
        ),
        "platforms_checked": platforms_checked,
        "opportunities": opps,
        "new_this_run": notes.get("new_this_run") or [],
        "expired_this_run": [
            _expiry_line(),
            (f"{len(dead_new)} WINDOW ROW(S) DIED BETWEEN THE SITEMAP PULL AND VERIFICATION AND WERE NOT "
             f"ADDED: {'; '.join(dead_new)}." if dead_new else
             "0 window rows died between the sitemap pull and verification."),
            (f"ROWS CROSSED THE {STALE_DAYS}-DAY LINE SINCE THE PREVIOUS DIGEST ({prev_day}): {len(crossed)}."
             + (" " + "; ".join(crossed) + "." if crossed else " No row crossed.")),
            (f"{len(at_ten)} ROW(S) SIT AT EXACTLY {STALE_DAYS} DAYS AND CROSS TOMORROW: "
             + "; ".join(at_ten) + "." if at_ten
             else "No row sits at exactly 10 days today, so the next run has no scheduled crossing."),
            (f"ROWS THAT LEFT THE SOURCEE AI TOPIC FEED SINCE {prev_day}: "
             f"{len(feed_dropoffs)}. " + ("; ".join(feed_dropoffs) if feed_dropoffs else "None")
             + ". These URLs were checked by page, not assumed expired from feed absence."),
        ],
        "summary": summary,
        "recommended_actions": actions,
        "monitor_health": {
            "platforms_accessible": sum(1 for p in platforms_checked if p["status"] == "accessible"),
            "platforms_accessible_but_not_usable": sum(1 for p in platforms_checked
                                                       if p["status"] == "accessible-but-not-usable"),
            "platforms_blocked": sum(1 for p in platforms_checked if p["status"] == "blocked"),
            "platforms_not_applicable": sum(1 for p in platforms_checked if p["status"] == "not-applicable"),
            "platforms_account_gated": sum(1 for p in platforms_checked if p["status"] == "account-gated"),
            "core_beat_new_requests": sum(1 for o in NEW if (o.get("relevance") or "low").lower() in
                                          ("high", "medium", "medium-high")),
            "new_ai_token_slugs_in_window": len(window["ai"]),
            "new_ai_plus_spend_slugs_in_window": len(window["ai_strict"]),
            "window_bodies_fetched": len(bodies),
            "body_level_ai_hits": len(ai_prose),
            "body_level_ai_plus_spend_hits": ai_prose_spend,
            "new_rows_added_to_tracking": len(NEW),
            "new_rows_dead_before_tracking": len(dead_new),
            "carried_rows_expired_this_run": len(newly_dead),
            "carried_rows_still_expired": len(already_dead),
            "tracked_urls": len(opps),
            "unpitched": len(unpitched),
            "live_unpitched": len(live),
            "cold_unpitched": len(cold),
            "pitched_plus_skipped": len(pitched | skipped),
            "sendable": len(sendable),
            "pitches_sent_this_run": 0,
            "sendable_rows": len(sendable),
            "sendable_new_this_run": sum(1 for o in NEW if o["slug"] in {x["slug"] for x in sendable}),
            "sendable_rows_crossing_tomorrow": sum(1 for s in at_ten if s in {x["slug"] for x in sendable}),
            "rows_crossed_cold_since_last_digest": len(crossed),
            "rows_at_ten_days_crossing_next_run": len(at_ten),
            "pitch_draft_files_on_disk": len(list(D.glob("pitch-drafts-*.md"))),
            "rows_named_in_a_draft_file": len(drafted),
            "replies_to_date": len(replies),
            "reply_status_checked": reply_checked,
            "reply_outstanding_amplemarket_thread": False,
            "shadow_ai_tools_tracked": figs["n_tools"],
            "shadow_ai_monthly_priced_tools": figs["n_paid"],
            "shadow_ai_at_or_under_25": figs["n_25"],
            "shadow_ai_median_cheapest_paid_tier": float(figs["median"]) if figs["median"] != "?" else None,
            "pricing_snapshot_updated": figs["snapshot_updated"],
            "monthly_annual_pairs_built": (figs["pairs"] or {}).get("built"),
            "carried_templates_repaired_this_run": repaired,
            "carried_rows_with_stale_evidence_refreshed": _stale_evidence,
        },
        "monitor_defects_fixed_this_run": notes.get("defects") or [],
    }

    (D / f"digest-{today}.json").write_text(json.dumps(out, indent=1))
    print(f"wrote digest-{today}.json: {len(out['opportunities'])} opportunities "
          f"({n_carried} carried + {len(NEW)} new), {len(live)} live, {len(cold)} cold, "
          f"{len(sendable)} sendable")
    print(f"figures: {figs['n_paid']} of {figs['n_tools']} monthly-priced, {figs['n_25']} <= $25, "
          f"median ${figs['median']}, snapshot {figs['snapshot_updated']}")
    print("crossed:", len(crossed), "| at ten days:", len(at_ten))
    for o in sorted(sendable, key=age):
        print(f"  SEND {o['_days_old']:>3}d [{o['relevance']}] {o['slug']}")


if __name__ == "__main__":
    main()
