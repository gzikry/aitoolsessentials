#!/usr/bin/env python3
"""Generate the public AI Pricing Watch page — a verified pricing-snapshot tracker.

Honest by design: it shows each tool's last-verified official pricing snapshot with
its checked date, plus any promos/deadlines found in the evidence. It does NOT
fabricate price history — change log entries are added only when a re-check detects
a difference vs the stored snapshot. Premium members get alert-style monitoring.
"""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from html import escape
from typing import Any

DOMAIN = "https://aitoolsessentials.com"
SNAPSHOT_PATH = Path(__file__).resolve().parent.parent / "data" / "pricing_snapshots.json"


def _load(root: Path) -> dict[str, Any]:
    src = json.loads((root / "data/tool_sources.json").read_text())
    return src


def pricing_digest(summary: str, limit: int = 200) -> str:
    """Snapshot text that keeps the sentence stating the plan prices.

    A hard 200-character cut is what left CustomGPT.ai as "Standard is ".
    When that cut misses a dollar amount, or splits the sentence that contains
    the first one, keep through the end of that sentence (within a short
    extension). Summaries that already show a price inside the cap stay on
    the historical prefix so existing snapshots are not rewritten.
    """
    text = " ".join((summary or "").split())
    if len(text) <= limit:
        return text
    window = text[:limit]
    price_at = text.find("$")
    if price_at < 0:
        return window
    sentence_end = -1
    for mark in ".!?":
        pos = text.find(mark, price_at)
        if pos != -1 and (sentence_end == -1 or pos < sentence_end):
            sentence_end = pos
    if sentence_end == -1:
        return window
    end = sentence_end + 1
    if price_at >= limit or (price_at < limit < end <= limit + 280):
        return text[:end].strip()
    return window


def _lead_now_states_price(previous: str, summary: str, current: str) -> bool:
    """True when a rewritten summary now leads with prices the stored cut missed.

    Does not touch snapshots whose 200-character prefix is still the stored
    digest. Those stay as recorded even when a later sentence holds a price.
    """
    if "$" in (previous or "") or "$" not in current:
        return False
    flat = " ".join((summary or "").split())
    if previous and flat.startswith(previous):
        return False
    return "$" in flat[:200]


def generate(root: Path, tools: list[dict[str, Any]] | None = None, today: str | None = None) -> int:
    tools_list: list[dict[str, Any]] = tools if tools is not None else json.loads((root / "data/tools.json").read_text())
    today = today or datetime.today().strftime("%Y-%m-%d")
    sources = _load(root)
    checked_at = sources.get("checked_at", today)
    records = {r["slug"]: r for r in sources.get("tools", []) if r.get("slug")}
    names = {t["slug"]: t.get("name", t["slug"]) for t in tools_list}

    # Build/merge snapshot store (only real evidence; changes appended on future diffs)
    store: dict[str, Any] = {}
    if SNAPSHOT_PATH.exists():
        try:
            store = json.loads(SNAPSHOT_PATH.read_text())
        except Exception:
            store = {}
    snapshots = store.setdefault("snapshots", {})
    changelog = store.setdefault("changes", [])
    for slug, rec in records.items():
        prev = snapshots.get(slug)
        cur_digest = pricing_digest(rec.get("pricing_summary") or "")
        cur_date = rec.get("pricing_checked_date") or ""
        # A change entry is only credible if the re-check moved FORWARD in time and the recorded
        # evidence text actually differs. Two guards, both earned:
        #
        #  * new_check must be strictly later than previous_check. Without this, re-dating a
        #    snapshot can emit an entry like "changed since 2026-09-18 check. Re-verified
        #    2026-08-28" — a re-verification that predates the check it claims to follow. That
        #    entry was live on the public page.
        #  * A digest diff alone does not prove the VENDOR changed. Our own prose edits (a
        #    correction, a re-wording) change the digest too. The note therefore says the
        #    RECORDED pricing changed, not that the vendor's page did — we can support the
        #    former from our own evidence and not the latter.
        moved_forward = bool(prev) and cur_date > (prev.get("date") or "")
        if prev and prev.get("digest") != cur_digest and moved_forward:
            changelog.append({
                "slug": slug,
                "detected": today,
                "previous_check": prev.get("date"),
                "new_check": cur_date,
                "note": (
                    f"{names.get(slug, slug)}: recorded pricing updated since the "
                    f"{prev.get('date')} check, re-verified {cur_date}."
                ),
            })
            snapshots[slug] = {"date": cur_date, "digest": cur_digest}
        elif not prev:
            snapshots[slug] = {"date": cur_date, "digest": cur_digest}
        elif cur_date > (prev.get("date") or ""):
            # Same evidence re-confirmed on a later date: advance the date only.
            snapshots[slug] = {"date": cur_date, "digest": cur_digest}
        elif prev.get("digest") != cur_digest and _lead_now_states_price(prev.get("digest") or "", rec.get("pricing_summary") or "", cur_digest):
            # Same check date. The stored cut dropped the prices. Refresh the
            # digest only — this is our snapshot text, not a new vendor check.
            updated = dict(prev)
            updated["digest"] = cur_digest
            snapshots[slug] = updated
    store["updated"] = today
    SNAPSHOT_PATH.write_text(json.dumps(store, indent=2) + "\n")

    rows = ""
    for t in sorted(tools_list, key=lambda x: x.get("name", "")):
        slug = t["slug"]
        rec = records.get(slug, {})
        pdate = rec.get("pricing_checked_date") or "—"
        promo_hint = ""
        summary = rec.get("pricing_summary") or "See review for current verified pricing."
        low = summary.lower()
        if "promo" in low or "% off" in low or "promotion" in low:
            promo_hint = '<span class="pill pill-promo">Promo live</span>'
        url = rec.get("pricing_url") or "#"
        rows += (
            f'<tr><td><strong><a href="/tools/{slug}/">{names.get(slug, slug)}</a></strong></td>'
            f'<td>{pdate}</td><td>{promo_hint}</td>'
            f'<td style="max-width:520px"><span class="muted">{summary[:180]}{"…" if len(summary) > 180 else ""}</span></td>'
            f'<td><a href="{url}" rel="external nofollow" target="_blank">Official pricing ↗</a></td></tr>'
        )

    watch_html = ""
    watches_path = root / "data/vendor_watches.json"
    if watches_path.exists():
        try:
            watch_data = json.loads(watches_path.read_text())
        except Exception:
            watch_data = {}
        watch_items = []
        for w in watch_data.get("watches", []):
            src = w.get("source_url") or "#"
            note = escape((w.get("pricing_note") or w.get("summary") or "")[:220], quote=True)
            status = str(w.get("status") or "")
            pricing_status = str(w.get("pricing_status") or "")
            if w.get("status_label"):
                pill = str(w.get("status_label"))
            elif status == "open_source" or pricing_status == "open_source_no_sku":
                pill = "Open source · not a directory SKU"
            elif status == "limited_rollout" or pricing_status == "existing_plans_rollout":
                pill = "Limited rollout · existing plans"
            else:
                pill = "Early access · no public pricing"
            watch_items.append(
                f'<tr><td><strong>{escape(str(w.get("name") or ""), quote=True)}</strong></td>'
                f'<td>{escape(str(w.get("checked_at") or "—"), quote=True)}</td>'
                f'<td><span class="pill">{escape(pill, quote=True)}</span></td>'
                f'<td style="max-width:520px"><span class="muted">{note}</span></td>'
                f'<td><a href="{escape(src, quote=True)}" rel="external nofollow" target="_blank">Official source ↗</a></td></tr>'
            )
        if watch_items:
            watch_html = (
                '<section class="score-card" style="margin-top:28px;border-left:4px solid #d97706">'
                '<span>Unlisted launches</span>'
                '<h3>Watches without directory SKUs</h3>'
                '<p>These vendor launches were checked against official posts. They are not directory listings and have no invented SKU prices. Open-source engines can appear here without a paid plan.</p>'
                '<div class="table-wrap"><table><thead><tr><th>Launch</th><th>Checked</th><th>Status</th><th>Snapshot</th><th>Source</th></tr></thead>'
                f'<tbody>{"".join(watch_items)}</tbody></table></div></section>'
            )

    change_html = ""
    if changelog:
        items = "".join(
            f'<li><strong>{c["note"]}</strong> <span class="muted">(detected {c["detected"]})</span></li>'
            for c in reversed(changelog[-20:])
        )
        change_html = f'<section class="score-card" style="margin-top:28px;border-left:4px solid #d97706"><span>Change log</span><h3>Recorded pricing updates</h3><ul style="padding-left:20px">{items}</ul></section>'
    else:
        change_html = ('<section class="score-card" style="margin-top:28px"><span>Change log</span>'
                       '<h3>No changes detected yet</h3>'
                       '<p>The first verification snapshot is the baseline above. Every future pipeline '
                       're-check compares against it; confirmed differences appear here with dates.</p></section>')

    html = f'''<!doctype html><html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="Verified AI tool pricing snapshots with a checked date for every figure across {len(tools_list)} tools, a public log of recorded pricing updates, and Premium member price alerts.">
<title>AI Pricing Watch, verified price snapshots | AIToolsEssentials</title>
<link rel="canonical" href="{DOMAIN}/pricing-watch/">
<meta property="og:title" content="AI Pricing Watch, AIToolsEssentials"><meta property="og:image" content="{DOMAIN}/assets/og-ai-tools.jpg">
<link rel="stylesheet" href="/css/styles.css"><link rel="stylesheet" href="/css/share.css">
<script type="application/ld+json">{{"@context":"https://schema.org","@type":"WebPage","name":"AI Pricing Watch","description":"Verified AI tool pricing snapshots and a public log of recorded pricing updates.","dateModified":"{today}","publisher":{{"@type":"Organization","name":"AIToolsEssentials"}}}}</script>
</head><body>
<header class="global-nav"><a class="brand" href="/index.html"><span class="brand-glyph">ATE</span><span>AIToolsEssentials</span></a><nav class="nav-links"><a href="/tools/index.html">Tools</a><a href="/comparisons/best-ai-tools.html">Best AI tools</a><a href="/alternatives/">Alternatives</a><a href="/guides/switch-guides/">Switching</a><a href="/pricing-index/">Pricing index</a><a href="/evidence/">Evidence ledger</a><a href="/resources/">Resources</a></nav><a class="nav-cta" href="/pricing/">Premium</a></header>
<main>
<section class="scene scene-dark ledger-mast"><div style="max-width:900px;margin:0 auto;padding:48px 0 28px;text-align:left">
<p class="kicker">Pricing watch · Baseline verified {checked_at}</p>
<h1>Know when AI prices move.</h1>
<p class="subhead">Every figure below comes from the vendor's own pricing page, with the date we checked it. We do not guess a missing price. When a re-check finds a change, it lands in the public log.</p>
<p>Same-tier monthly and annual prices checked 2026-12-13: <a href="/research/ai-subscription-price-gap-2026-12/">AI subscription price gap</a>. <a href="/downloads/ai-subscription-price-gap-2026-12.csv">Download the CSV</a>.</p>
<p><a class="button button-blue" href="/premium/">Get price alerts with Premium</a><a class="button button-ghost-dark" href="/newsletter/" style="margin-left:8px">Keep, Test, Cut</a></p>
</div></section>
<section class="scene scene-light content-hub"><div class="article-shell wide">
<div class="table-wrap"><table>
<thead><tr><th>Tool</th><th>Pricing verified</th><th>Status</th><th>Snapshot</th><th>Source</th></tr></thead>
<tbody>{rows}</tbody></table></div>
{watch_html}
{change_html}
<article class="score-card" id="credit-trap-card"><span>Credit traps</span><h2>The AI Credit Expiry, Rollover &amp; Downgrade-Lock Tracker</h2><p>Filter monthly resets, 60–65 day expiry, cancel locks, attempted-vs-resolved meters, and long validity. Slide utilization from 25% to 100% and read the effective cost of a seat you do not finish.</p><p><a class="button button-blue" href="/pricing-watch/credit-traps/">Open the credit-trap ledger</a></p></article>
<p><a href="/pricing-watch/credit-traps/">Credit expiry and lock tracker</a> lists the verified windows. <a href="/compare/ai-presentation-cost/">Deck cost</a> prices a presentation seat from the checked pages.</p>
<p class="affiliate-inline" style="margin-top:16px">Methodology: snapshots come from each vendor's official pricing page on the date shown; we never infer or estimate missing values. This page is informational — always confirm final pricing with the vendor before purchasing.</p>
</div></section>
</main>
<footer class="footer"><span>© 2026 AIToolsEssentials</span><a href="/legal/about.html">About</a><a href="/legal/privacy.html">Privacy</a><a href="/legal/terms.html">Terms</a><a href="/legal/corrections.html">Corrections</a><a href="mailto:contact@aitoolsessentials.com">Contact</a></footer>
<script src="/js/site.js" defer></script><script src="/js/analytics.js" defer></script>
</body></html>'''
    out = root / "pricing-watch"
    out.mkdir(exist_ok=True)
    (out / "index.html").write_text(html)
    return len(records)


if __name__ == "__main__":
    root0 = Path(__file__).resolve().parent.parent
    print(generate(root0))


def postprocess(root: Path, tools: list[dict[str, Any]] | None = None, today: str | None = None) -> int:
    """Re-inject Pricing Watch links into pricing-index and premium pages after regeneration."""
    n = 0
    pi = root / "pricing-index/index.html"
    if pi.exists():
        s = pi.read_text()
        if "/pricing-watch/" not in s:
            mod = ('<section class="score-card" style="margin:26px auto 0;max-width:880px"><span>Price monitoring</span>'
                   '<h3>AI Pricing Watch</h3><p>See each tool\'s last-verified pricing snapshot and every confirmed change.</p>'
                   '<p><a href="/pricing-watch/">Open Pricing Watch →</a></p></section>')
            i = s.rfind("</main>")
            pi.write_text(s[:i] + mod + "\n" + s[i:])
            n += 1
    pr = root / "premium/index.html"
    if pr.exists():
        s = pr.read_text()
        if "/pricing-watch/" not in s:
            mod = ('<section class="score-card" style="margin:26px auto 0;max-width:880px"><span>Member benefit</span>'
                   '<h3>Price-change alerts</h3><p>Premium members hear about confirmed official price changes first — before renewals hit. '
                   'Public baseline: <a href="/pricing-watch/">AI Pricing Watch</a>.</p></section>')
            i = s.rfind("</main>")
            pr.write_text(s[:i] + mod + "\n" + s[i:])
            n += 1
    return n


if __name__ == "__main__":
    root0 = Path(__file__).resolve().parent.parent
    print(generate(root0))
    print("postprocess:", postprocess(root0))
