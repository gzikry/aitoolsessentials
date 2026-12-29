#!/usr/bin/env python3

from __future__ import annotations

import re
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from newsletter_archive import parse_draft, sync_archive
from premium_copy import homepage_footer_html

REPO = Path(__file__).resolve().parent.parent


def _pager(html: str) -> str:
    match = re.search(r'<nav class="newsletter-pager"[^>]*>.*?</nav>', html, flags=re.S)
    return match.group(0) if match else ""


def main() -> None:
    errors: list[str] = []
    committed_w45 = _pager((REPO / "newsletter" / "2026-w45.html").read_text(encoding="utf-8"))
    if 'href="/newsletter/2026-w47.html"' not in committed_w45 or "Next · Issue 10 ·" not in committed_w45:
        errors.append("committed w45 pager missing the next issue")
    committed_w47 = _pager((REPO / "newsletter" / "2026-w47.html").read_text(encoding="utf-8"))
    if 'href="/newsletter/2026-w48.html"' not in committed_w47 or "Next · Issue 11 ·" not in committed_w47:
        errors.append("committed w47 pager missing the next issue")
    if "Previous · Issue 8 · Synthesia’s $9 Starter lasts one month" not in committed_w47:
        errors.append("committed w47 pager missing the previous issue")
    committed_w48 = _pager((REPO / "newsletter" / "2026-w48.html").read_text(encoding="utf-8"))
    if 'href="/newsletter/2026-w49.html"' not in committed_w48 or "Next · Issue 12 ·" not in committed_w48:
        errors.append("committed w48 pager missing the next issue")
    if "Previous · Issue 10 · Gemini now has a $4.99 plan" not in committed_w48:
        errors.append("committed w48 pager missing the previous issue")
    committed_w49 = _pager((REPO / "newsletter" / "2026-w49.html").read_text(encoding="utf-8"))
    if 'href="/newsletter/2026-w50.html"' not in committed_w49 or "Next · Issue 13 ·" not in committed_w49:
        errors.append("committed w49 pager missing the next issue")
    if "Previous · Issue 11 · Firefly Pro is $9.99 until 6 Dec" not in committed_w49:
        errors.append("committed w49 pager missing the previous issue")
    committed_w50 = _pager((REPO / "newsletter" / "2026-w50.html").read_text(encoding="utf-8"))
    if 'href="/newsletter/2026-w51.html"' not in committed_w50 or "Next · Issue 14 ·" not in committed_w50:
        errors.append("committed w50 pager missing the next issue")
    if "Previous · Issue 12 · Two price cards, one company" not in committed_w50:
        errors.append("committed w50 pager missing the previous issue")
    committed_w51 = _pager((REPO / "newsletter" / "2026-w51.html").read_text(encoding="utf-8"))
    if 'href="/newsletter/2026-w52.html"' not in committed_w51 or "Next · Issue 15 ·" not in committed_w51:
        errors.append("committed w51 pager missing the next issue")
    if "Previous · Issue 13 · Firefly's $9.99 window closed Sunday" not in committed_w51:
        errors.append("committed w51 pager missing the previous issue")
    committed_w52 = _pager((REPO / "newsletter" / "2026-w52.html").read_text(encoding="utf-8"))
    if 'href="/newsletter/2026-w53.html"' not in committed_w52 or "Next · Issue 16 ·" not in committed_w52:
        errors.append("committed w52 pager missing the next issue")
    if "Previous · Issue 14 · Otter Pro costs double when you pay monthly" not in committed_w52:
        errors.append("committed w52 pager missing the previous issue")
    committed_w53 = _pager((REPO / "newsletter" / "2026-w53.html").read_text(encoding="utf-8"))
    if "newsletter-pager-next" in committed_w53:
        errors.append("committed w53 pager invented a newer issue")
    if "Previous · Issue 15 · Ideogram's yearly plans just got pricier" not in committed_w53:
        errors.append("committed w53 pager missing the previous issue")
    root = Path(tempfile.mkdtemp())
    shutil.copytree(REPO / "admin" / "newsletter", root / "admin" / "newsletter")
    shutil.copytree(REPO / "newsletter", root / "newsletter")
    before = (root / "newsletter" / "2026-w35.html").read_text(encoding="utf-8")
    (root / "newsletter" / "2026-w42.html").unlink()
    (root / "newsletter" / "2026-w38.html").unlink()
    sync_archive(root)
    page = (root / "newsletter" / "2026-w42.html").read_text(encoding="utf-8")
    if "<h1 class=\"newsletter-subject\">ChatGPT Go is $8 a month</h1>" not in page:
        errors.append("w42 title missing")
    if "newsletter-letter" not in page or "letter-rule--gold" not in page:
        errors.append("w42 missing the paper letter")
    if "Morning." in page:
        errors.append("w42 copied the issue 1 opening")
    if "george" in page.casefold():
        errors.append("w42 uses a personal name")
    if "1090 West Foothill, Claremont, CA 91711" not in page:
        errors.append("w42 missing the postal address")
    if "not reliably exposed" in page:
        errors.append("w42 kept issue 1's price note")
    if "newsletter-pager-prev" not in page or "Issue 4 · Sonaopus is $99 once" not in page:
        errors.append("w42 missing the previous issue")
    if 'href="/newsletter/2026-w43.html"' not in page or "Next · Issue 6 ·" not in page:
        errors.append("w42 missing the next issue")
    w43_page = (root / "newsletter" / "2026-w43.html").read_text(encoding="utf-8")
    if 'href="/newsletter/2026-w44.html"' not in w43_page or "Next · Issue 7 ·" not in w43_page:
        errors.append("w43 missing the next issue")
    if "Previous · Issue 5 · ChatGPT Go is $8 a month" not in w43_page:
        errors.append("w43 missing the previous issue")
    if "Issue 6 · 20 Oct 2026" not in w43_page or "Cursor’s $20 Pro is off the page" not in w43_page:
        errors.append("w43 missing the issue line or headline")
    w44_page = (root / "newsletter" / "2026-w44.html").read_text(encoding="utf-8")
    if 'href="/newsletter/2026-w45.html"' not in w44_page or "Next · Issue 8 ·" not in w44_page:
        errors.append("w44 missing the next issue")
    if "Previous · Issue 6 · Cursor’s $20 Pro is off the page" not in w44_page:
        errors.append("w44 missing the previous issue")
    w45_page = (root / "newsletter" / "2026-w45.html").read_text(encoding="utf-8")
    if 'href="/newsletter/2026-w47.html"' not in w45_page or "Next · Issue 10 ·" not in w45_page:
        errors.append("w45 missing the next issue")
    if "Previous · Issue 7 · v0’s $20 tier is closed to new signups" not in w45_page:
        errors.append("w45 missing the previous issue")
    if "Issue 8 · 3 Nov 2026" not in w45_page or "Synthesia’s $9 Starter lasts one month" not in w45_page:
        errors.append("w45 missing the issue line or headline")
    if "{{{RESEND_UNSUBSCRIBE_URL}}}" in w45_page:
        errors.append("w45 published the send placeholder")
    w47_page = (root / "newsletter" / "2026-w47.html").read_text(encoding="utf-8")
    if 'href="/newsletter/2026-w48.html"' not in w47_page or "Next · Issue 11 ·" not in w47_page:
        errors.append("w47 missing the next issue")
    if "Previous · Issue 8 · Synthesia’s $9 Starter lasts one month" not in w47_page:
        errors.append("w47 missing the previous issue")
    if "Issue 10 · 17 Nov 2026" not in w47_page or "Gemini now has a $4.99 plan" not in w47_page:
        errors.append("w47 missing the issue line or headline")
    if "Tue 17 Nov 2026" in w47_page:
        errors.append("w47 public page kept the weekday")
    if "{{{RESEND_UNSUBSCRIBE_URL}}}" in w47_page:
        errors.append("w47 published the send placeholder")
    if "<strong>KEEP.</strong>" not in w47_page or "<strong>TEST FIRST.</strong>" not in w47_page or "<strong>CUT.</strong>" not in w47_page:
        errors.append("w47 missing keep/test/cut paragraphs")
    if "<table" in w47_page:
        errors.append("w47 public page kept an email table")
    w48_page = (root / "newsletter" / "2026-w48.html").read_text(encoding="utf-8")
    if 'href="/newsletter/2026-w49.html"' not in w48_page or "Next · Issue 12 ·" not in w48_page:
        errors.append("w48 missing the next issue")
    if "Previous · Issue 10 · Gemini now has a $4.99 plan" not in w48_page:
        errors.append("w48 missing the previous issue")
    if "Issue 11 · 24 Nov 2026" not in w48_page or "Firefly Pro is $9.99 until 6 Dec" not in w48_page:
        errors.append("w48 missing the issue line or headline")
    if "Tue 24 Nov 2026" in w48_page:
        errors.append("w48 public page kept the weekday")
    if "{{{RESEND_UNSUBSCRIBE_URL}}}" in w48_page:
        errors.append("w48 published the send placeholder")
    if "<strong>KEEP.</strong>" not in w48_page or "<strong>TEST FIRST.</strong>" not in w48_page or "<strong>CUT.</strong>" not in w48_page:
        errors.append("w48 missing keep/test/cut paragraphs")
    if "<table" in w48_page:
        errors.append("w48 public page kept an email table")
    w49_page = (root / "newsletter" / "2026-w49.html").read_text(encoding="utf-8")
    if 'href="/newsletter/2026-w50.html"' not in w49_page or "Next · Issue 13 ·" not in w49_page:
        errors.append("w49 missing the next issue")
    if "Previous · Issue 11 · Firefly Pro is $9.99 until 6 Dec" not in w49_page:
        errors.append("w49 missing the previous issue")
    if "Issue 12 · 1 Dec 2026" not in w49_page or "Two price cards, one company" not in w49_page:
        errors.append("w49 missing the issue line or headline")
    if "Tue 1 Dec 2026" in w49_page:
        errors.append("w49 public page kept the weekday")
    if "{{{RESEND_UNSUBSCRIBE_URL}}}" in w49_page:
        errors.append("w49 published the send placeholder")
    if "<strong>KEEP.</strong>" not in w49_page or "<strong>TEST FIRST.</strong>" not in w49_page or "<strong>CUT.</strong>" not in w49_page:
        errors.append("w49 missing keep/test/cut paragraphs")
    if "<table" in w49_page:
        errors.append("w49 public page kept an email table")
    w50_page = (root / "newsletter" / "2026-w50.html").read_text(encoding="utf-8")
    if 'href="/newsletter/2026-w51.html"' not in w50_page or "Next · Issue 14 ·" not in w50_page:
        errors.append("w50 missing the next issue")
    if "Previous · Issue 12 · Two price cards, one company" not in w50_page:
        errors.append("w50 missing the previous issue")
    if "Issue 13 · 8 Dec 2026" not in w50_page or "Firefly's $9.99 window closed Sunday" not in w50_page:
        errors.append("w50 missing the issue line or headline")
    if "Tue 8 Dec 2026" in w50_page:
        errors.append("w50 public page kept the weekday")
    if "{{{RESEND_UNSUBSCRIBE_URL}}}" in w50_page:
        errors.append("w50 published the send placeholder")
    if "<strong>KEEP.</strong>" not in w50_page or "<strong>TEST FIRST.</strong>" not in w50_page or "<strong>CUT.</strong>" not in w50_page:
        errors.append("w50 missing keep/test/cut paragraphs")
    if "<table" in w50_page:
        errors.append("w50 public page kept an email table")
    w51_page = (root / "newsletter" / "2026-w51.html").read_text(encoding="utf-8")
    if 'href="/newsletter/2026-w52.html"' not in w51_page or "Next · Issue 15 ·" not in w51_page:
        errors.append("w51 missing the next issue")
    if "Previous · Issue 13 · Firefly's $9.99 window closed Sunday" not in w51_page:
        errors.append("w51 missing the previous issue")
    if "Issue 14 · 15 Dec 2026" not in w51_page or "Otter Pro costs double when you pay monthly" not in w51_page:
        errors.append("w51 missing the issue line or headline")
    if "Tue 15 Dec 2026" in w51_page:
        errors.append("w51 public page kept the weekday")
    if "{{{RESEND_UNSUBSCRIBE_URL}}}" in w51_page:
        errors.append("w51 published the send placeholder")
    if "<strong>KEEP.</strong>" not in w51_page or "<strong>TEST FIRST.</strong>" not in w51_page or "<strong>CUT.</strong>" not in w51_page:
        errors.append("w51 missing keep/test/cut paragraphs")
    if "<table" in w51_page:
        errors.append("w51 public page kept an email table")
    w52_page = (root / "newsletter" / "2026-w52.html").read_text(encoding="utf-8")
    if 'href="/newsletter/2026-w53.html"' not in w52_page or "Next · Issue 16 ·" not in w52_page:
        errors.append("w52 missing the next issue")
    if "Previous · Issue 14 · Otter Pro costs double when you pay monthly" not in w52_page:
        errors.append("w52 missing the previous issue")
    w53_page = (root / "newsletter" / "2026-w53.html").read_text(encoding="utf-8")
    if "newsletter-pager-next" in w53_page:
        errors.append("w53 invented a newer issue")
    if "Previous · Issue 15 · Ideogram's yearly plans just got pricier" not in w53_page:
        errors.append("w53 missing the previous issue")
    if "Issue 16 · 29 Dec 2026" not in w53_page or "Suno's new top plan costs $120 a month" not in w53_page:
        errors.append("w53 missing the issue line or headline")
    if "Tue 29 Dec 2026" in w53_page:
        errors.append("w53 public page kept the weekday")
    if "{{{RESEND_UNSUBSCRIBE_URL}}}" in w53_page:
        errors.append("w53 published the send placeholder")
    if "<strong>KEEP.</strong>" not in w53_page or "<strong>TEST FIRST.</strong>" not in w53_page or "<strong>CUT.</strong>" not in w53_page:
        errors.append("w53 missing keep/test/cut paragraphs")
    if "<table" in w53_page:
        errors.append("w53 public page kept an email table")
    if "Issue 15 · 22 Dec 2026" not in w52_page or "Ideogram's yearly plans just got pricier" not in w52_page:
        errors.append("w52 missing the issue line or headline")
    if "Tue 22 Dec 2026" in w52_page:
        errors.append("w52 public page kept the weekday")
    if "{{{RESEND_UNSUBSCRIBE_URL}}}" in w52_page:
        errors.append("w52 published the send placeholder")
    if "<strong>KEEP.</strong>" not in w52_page or "<strong>TEST FIRST.</strong>" not in w52_page or "<strong>CUT.</strong>" not in w52_page:
        errors.append("w52 missing keep/test/cut paragraphs")
    if "<table" in w52_page:
        errors.append("w52 public page kept an email table")
    if "Issue 7 · 27 Oct 2026" not in w44_page or "v0’s $20 tier is closed to new signups" not in w44_page:
        errors.append("w44 missing the issue line or headline")
    if 'href="/compare/ai-app-builders/"' not in w44_page:
        errors.append("w44 missing the app-builder calculator")
    if "Premium $20/mo closed to new signups" not in w44_page or "Starter tier from our 21 Aug check is off the page" not in w44_page:
        errors.append("w44 missing the verified pricing copy")
    if "george" in w43_page.casefold():
        errors.append("w43 uses a personal name")
    if "1090 West Foothill, Claremont, CA 91711" not in w43_page:
        errors.append("w43 missing the postal address")
    if 'href="/subscribe/">Get the free email' not in page:
        errors.append("w42 missing the subscribe CTA")
    w38_page = (root / "newsletter" / "2026-w38.html").read_text(encoding="utf-8")
    if "newsletter-pager-prev" not in w38_page or "newsletter-pager-next" not in w38_page:
        errors.append("w38 missing prev and next")
    if 'href="/subscribe/">Get the free email' not in w38_page:
        errors.append("w38 missing the subscribe CTA")
    sitemap = (REPO / "sitemap.xml").read_text(encoding="utf-8")
    for slug in ("2026-w53.html", "2026-w52.html", "2026-w51.html", "2026-w50.html", "2026-w49.html", "2026-w48.html", "2026-w47.html", "2026-w45.html", "2026-w44.html", "2026-w43.html", "2026-w42.html", "2026-w38.html", "2026-w35.html"):
        if f"https://aitoolsessentials.com/newsletter/{slug}" not in sitemap:
            errors.append(f"sitemap missing {slug}")
    issue1 = (root / "newsletter" / "2026-w35.html").read_text(encoding="utf-8")

    def _body(html: str) -> str:
        match = re.search(
            r'<div class="newsletter-body">(.*)</div>\s*<div class="newsletter-colophon">',
            html,
            flags=re.S,
        )
        return match.group(1) if match else ""

    if _body(issue1) != _body(before):
        errors.append("issue 1 body changed")
    if "Morning." not in issue1:
        errors.append("issue 1 fixture lost Morning.")
    if 'href="/newsletter/">← All past issues' not in issue1:
        errors.append("issue 1 missing the archive back-link")
    if 'href="/newsletter/">← All past issues' not in w44_page:
        errors.append("w44 missing the archive back-link")
    if 'href="/newsletter/">← All past issues' not in w45_page:
        errors.append("w45 missing the archive back-link")
    if 'href="/newsletter/">← All past issues' not in w47_page:
        errors.append("w47 missing the archive back-link")
    if 'href="/newsletter/">← All past issues' not in w48_page:
        errors.append("w48 missing the archive back-link")
    if 'href="/newsletter/">← All past issues' not in w49_page:
        errors.append("w49 missing the archive back-link")
    if 'href="/newsletter/">← All past issues' not in w50_page:
        errors.append("w50 missing the archive back-link")
    if 'href="/newsletter/">← All past issues' not in w51_page:
        errors.append("w51 missing the archive back-link")
    if 'href="/newsletter/">← All past issues' not in w52_page:
        errors.append("w52 missing the archive back-link")
    if 'href="/newsletter/">← All past issues' not in w53_page:
        errors.append("w53 missing the archive back-link")
    if "george" in w45_page.casefold():
        errors.append("w45 uses a personal name")
    if "1090 West Foothill, Claremont, CA 91711" not in w45_page:
        errors.append("w45 missing the postal address")
    hub = (root / "newsletter" / "index.html").read_text(encoding="utf-8")
    w53 = hub.find("/newsletter/2026-w53.html")
    w52 = hub.find("/newsletter/2026-w52.html")
    w51 = hub.find("/newsletter/2026-w51.html")
    w50 = hub.find("/newsletter/2026-w50.html")
    w49 = hub.find("/newsletter/2026-w49.html")
    w48 = hub.find("/newsletter/2026-w48.html")
    w47 = hub.find("/newsletter/2026-w47.html")
    w45 = hub.find("/newsletter/2026-w45.html")
    w44 = hub.find("/newsletter/2026-w44.html")
    w43 = hub.find("/newsletter/2026-w43.html")
    w42 = hub.find("/newsletter/2026-w42.html")
    w38 = hub.find("/newsletter/2026-w38.html")
    w35 = hub.find("/newsletter/2026-w35.html")
    if not (0 <= w53 < w52 < w51 < w50 < w49 < w48 < w47 < w45 < w44 < w43 < w42 < w38 < w35):
        errors.append(f"archive order is {w53}, {w52}, {w51}, {w50}, {w49}, {w48}, {w47}, {w45}, {w44}, {w43}, {w42}, {w38}, {w35}")
    if "Auteo and Magi2AI match each other line for line, and their vendor says one company runs both. Pick one, for a month, or neither." not in hub:
        errors.append("archive index dropped the issue 12 dek")
    if 'The six-month Pro intro ran out on 6 Dec. If you got in, you bought six cheap months, and the bill has two dates in it.' not in hub:
        errors.append("archive index dropped the issue 13 dek")
    if "On 13 Dec, the same Otter seat cost more than twice as much month to month as it did billed yearly, the widest gap we found." not in hub:
        errors.append("archive index dropped the issue 14 dek")
    if "Between our 15 Dec and 22 Dec checks, yearly Plus, Pro and Team all went up. Their monthly prices didn't move." not in hub:
        errors.append("archive index dropped the issue 15 dek")
    if "On 29 Dec, Suno's pricing page showed a fourth plan, Platinum, above Premier. Pro and Premier didn't move." not in hub:
        errors.append("archive index dropped the issue 16 dek")
    if "Adobe, ElevenLabs, Slack and TinyCommand all cut the first payment this month. The renewal stays at list, so price the year, not the month." not in hub:
        errors.append("archive index dropped the issue 11 dek")
    if "Google, OpenAI and xAI all sell a chat plan under $10 now, and the $100 tiers bundle API credits. A second $20 assistant is the easy cut." not in hub:
        errors.append("archive index dropped the issue 10 dek")
    if "Synthesia cut its Starter renewal from $29 to $19 and put $9 on the first month. You still need only one AI avatar seat." not in hub:
        errors.append("archive index dropped the issue 8 dek")
    if "Cursor now sells one five-rung ladder. If you already pay for a plan, nothing forces you to move." not in hub:
        errors.append("archive index dropped the issue 6 dek")
    if "which coding subscription to keep" in hub:
        errors.append("archive index kept issue 1's second sentence")
    parsed = parse_draft((REPO / "admin" / "newsletter" / "2026-w43-draft.html").read_text(encoding="utf-8"), "2026-w43")
    if parsed.when != "Tue 20 Oct 2026" or parsed.issue != 6:
        errors.append(f"w43 draft parsed as issue {parsed.issue} {parsed.when!r}")
    parsed44 = parse_draft((REPO / "admin" / "newsletter" / "2026-w44-draft.html").read_text(encoding="utf-8"), "2026-w44")
    if parsed44.when != "27 Oct 2026" or parsed44.issue != 7:
        errors.append(f"w44 draft parsed as issue {parsed44.issue} {parsed44.when!r}")
    if parsed44.title != "v0’s $20 tier is closed to new signups":
        errors.append(f"w44 title parsed as {parsed44.title!r}")
    parsed45 = parse_draft((REPO / "admin" / "newsletter" / "2026-w45-draft.html").read_text(encoding="utf-8"), "2026-w45")
    if parsed45.when != "Tue 3 Nov 2026" or parsed45.issue != 8:
        errors.append(f"w45 draft parsed as issue {parsed45.issue} {parsed45.when!r}")
    if parsed45.title != "Synthesia’s $9 Starter lasts one month":
        errors.append(f"w45 title parsed as {parsed45.title!r}")
    parsed47 = parse_draft((REPO / "admin" / "newsletter" / "2026-w47-draft.html").read_text(encoding="utf-8"), "2026-w47")
    if parsed47.when != "Tue 17 Nov 2026" or parsed47.issue != 10:
        errors.append(f"w47 draft parsed as issue {parsed47.issue} {parsed47.when!r}")
    if parsed47.title != "Gemini now has a $4.99 plan":
        errors.append(f"w47 title parsed as {parsed47.title!r}")
    parsed48 = parse_draft((REPO / "admin" / "newsletter" / "2026-w48-draft.html").read_text(encoding="utf-8"), "2026-w48")
    if parsed48.when != "Tue 24 Nov 2026" or parsed48.issue != 11:
        errors.append(f"w48 draft parsed as issue {parsed48.issue} {parsed48.when!r}")
    if parsed48.title != "Firefly Pro is $9.99 until 6 Dec":
        errors.append(f"w48 title parsed as {parsed48.title!r}")
    parsed49 = parse_draft((REPO / "admin" / "newsletter" / "2026-w49-draft.html").read_text(encoding="utf-8"), "2026-w49")
    if parsed49.when != "Tue 1 Dec 2026" or parsed49.issue != 12:
        errors.append(f"w49 draft parsed as issue {parsed49.issue} {parsed49.when!r}")
    if parsed49.title != "Two price cards, one company":
        errors.append(f"w49 title parsed as {parsed49.title!r}")
    parsed50 = parse_draft((REPO / "admin" / "newsletter" / "2026-w50-draft.html").read_text(encoding="utf-8"), "2026-w50")
    if parsed50.when != "Tue 8 Dec 2026" or parsed50.issue != 13:
        errors.append(f"w50 draft parsed as issue {parsed50.issue} {parsed50.when!r}")
    if parsed50.title != "Firefly's $9.99 window closed Sunday":
        errors.append(f"w50 title parsed as {parsed50.title!r}")
    parsed51 = parse_draft((REPO / "admin" / "newsletter" / "2026-w51-draft.html").read_text(encoding="utf-8"), "2026-w51")
    if parsed51.when != "Tue 15 Dec 2026" or parsed51.issue != 14:
        errors.append(f"w51 draft parsed as issue {parsed51.issue} {parsed51.when!r}")
    if parsed51.title != "Otter Pro costs double when you pay monthly":
        errors.append(f"w51 title parsed as {parsed51.title!r}")
    parsed52 = parse_draft((REPO / "admin" / "newsletter" / "2026-w52-draft.html").read_text(encoding="utf-8"), "2026-w52")
    if parsed52.when != "Tue 22 Dec 2026" or parsed52.issue != 15:
        errors.append(f"w52 draft parsed as issue {parsed52.issue} {parsed52.when!r}")
    if parsed52.title != "Ideogram's yearly plans just got pricier":
        errors.append(f"w52 title parsed as {parsed52.title!r}")
    parsed53 = parse_draft((REPO / "admin" / "newsletter" / "2026-w53-draft.html").read_text(encoding="utf-8"), "2026-w53")
    if parsed53.when != "Tue 29 Dec 2026" or parsed53.issue != 16:
        errors.append(f"w53 draft parsed as issue {parsed53.issue} {parsed53.when!r}")
    if parsed53.title != "Suno's new top plan costs $120 a month":
        errors.append(f"w53 title parsed as {parsed53.title!r}")
    if "Sonaopus is $99 once" not in hub or "The AI bill you forgot to cancel" not in hub:
        errors.append("archive index dropped an issue")
    if "Issues 2 and 3 were not published." not in hub:
        errors.append("archive index skipped the unpublished gap")
    if "call-pill-keep" not in hub or "call-pill-test" not in hub or "call-pill-cut" not in hub:
        errors.append("archive index missing keep/test/cut pills")
    if 'href="/subscribe/"' not in hub:
        errors.append("archive index missing the subscribe page")
    first = (root / "newsletter" / "2026-w42.html").read_bytes()
    sync_archive(root)
    if (root / "newsletter" / "2026-w42.html").read_bytes() != first:
        errors.append("second publish changed w42")
    if (root / "newsletter" / "index.html").read_text(encoding="utf-8") != hub:
        errors.append("second publish changed the index")
    footer = homepage_footer_html()
    if '<a href="/newsletter/">Newsletter</a>' not in footer:
        errors.append("homepage generator dropped the Newsletter link")
    if '<a href="/newsletter/">Newsletter</a>' not in (REPO / "index.html").read_text(encoding="utf-8"):
        errors.append("homepage footer missing the Newsletter link")
    if errors:
        raise SystemExit("\n".join(errors))


if __name__ == "__main__":
    main()
