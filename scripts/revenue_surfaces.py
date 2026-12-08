#!/usr/bin/env python3
"""Founder-desk prompt and affiliate link hygiene.

Runs after the index policy. Allowlisted tool reviews and comparisons get a
short link to /founders/ after the verdict. Approved /go/ hops carry
rel="sponsored nofollow", and the page carries the disclosure. CustomGPT
partner URLs stay in the /go/customgpt/ stub only.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from affiliate_util import approved_programs
from index_allowlist import allowlist_paths
from site_scope import is_public_rel
from wire_affiliate_links import DISCLOSURE

MARK_S = "<!-- AIT FOUNDER DESK START -->"
MARK_E = "<!-- AIT FOUNDER DESK END -->"
BLOCK = (
    f'{MARK_S}<p class="founder-desk">Building an AI tool? '
    f'<a href="/founders/">Get it reviewed</a>.</p>{MARK_E}'
)
_ANCHOR = re.compile(r"<a\b[^>]*>", re.I)
_HREF = re.compile(r"""href=(["'])([^"']+)\1""", re.I)
_REL = re.compile(r"""rel=(["'])([^"']*)\1""", re.I)
_FPR = re.compile(r"https://customgpt\.ai/\?fpr=[^\"'\s<]+", re.I)


def _page_url(rel: Path) -> str:
    if rel.name == "index.html":
        if str(rel.parent) == ".":
            return "/"
        return "/" + rel.parent.as_posix().strip("/") + "/"
    return "/" + rel.as_posix()


def _insert_after(html: str, needle: str) -> str:
    at = html.find(needle)
    if at < 0:
        return html
    end = html.find("</p>", at)
    if end < 0:
        return html
    end += len("</p>")
    return html[:end] + BLOCK + html[end:]


def _add_founder_block(html: str, url: str) -> str:
    if MARK_S in html:
        return html
    if url.startswith("/tools/") and "<strong>The call:</strong>" in html:
        return _insert_after(html, "<strong>The call:</strong>")
    if url.startswith("/comparisons/") and "<h2>Quick recommendation</h2>" in html:
        return _insert_after(html, "<h2>Quick recommendation</h2>")
    if "</main>" in html:
        return html.replace("</main>", BLOCK + "</main>", 1)
    return html + BLOCK


def _approved_slugs(root: Path) -> set[str]:
    return set(approved_programs(root))


def _go_slug(href: str, slugs: set[str]) -> str | None:
    match = re.fullmatch(r"/go/([a-z0-9-]+)/?", href.strip())
    if not match:
        return None
    slug = match.group(1)
    return slug if slug in slugs else None


def _with_sponsored(tag: str) -> str:
    rel_match = _REL.search(tag)
    if not rel_match:
        return tag[:-1] + ' rel="sponsored nofollow">'
    quote = rel_match.group(1)
    tokens = rel_match.group(2).split()
    for token in ("sponsored", "nofollow"):
        if token not in tokens:
            tokens.append(token)
    new = f"rel={quote}{' '.join(tokens)}{quote}"
    return tag[: rel_match.start()] + new + tag[rel_match.end() :]


def _fix_affiliate_anchors(html: str, slugs: set[str]) -> tuple[str, bool]:
    found = False

    def repl(match: re.Match) -> str:
        nonlocal found
        tag = match.group(0)
        href_match = _HREF.search(tag)
        if not href_match or not _go_slug(href_match.group(2), slugs):
            return tag
        found = True
        return _with_sponsored(tag)

    updated = _ANCHOR.sub(repl, html)
    if found and "ledger-disclosure" not in updated and "Affiliate disclosure" not in updated:
        if "</main>" in updated:
            updated = updated.replace("</main>", DISCLOSURE + "</main>", 1)
        else:
            updated += DISCLOSURE
    return updated, found


def _strip_customgpt_partner_urls(html: str) -> str:
    return _FPR.sub("/go/customgpt/", html)


def _submit_lane(html: str) -> str:
    if "/founders/" in html:
        return html
    line = '<p>The paid Verified lane is on <a href="/founders/">the founder desk</a>.</p>'
    if "</h1>" in html:
        return html.replace("</h1>", "</h1>" + line, 1)
    return html


def apply(root: Path) -> dict[str, int]:
    root = Path(root)
    allowed = allowlist_paths(root)
    slugs = _approved_slugs(root)
    stats = {"founder": 0, "rel": 0, "customgpt": 0, "submit": 0}
    for path in sorted(root.rglob("*.html")):
        rel = path.relative_to(root)
        if not is_public_rel(rel):
            continue
        if "go" in rel.parts:
            continue
        original = path.read_text(encoding="utf-8", errors="ignore")
        updated = original.replace('rel=""sponsored nofollow noopener""', 'rel="sponsored nofollow noopener"')
        if _FPR.search(updated):
            updated = _strip_customgpt_partner_urls(updated)
            stats["customgpt"] += 1
        url = _page_url(rel)
        if url in allowed and (url.startswith("/tools/") or url.startswith("/comparisons/")) and "http-equiv=\"refresh\"" not in updated:
            before = updated
            updated = _add_founder_block(updated, url)
            if updated != before:
                stats["founder"] += 1
        if rel.as_posix() == "submit-tool.html":
            before = updated
            updated = _submit_lane(updated)
            if updated != before:
                stats["submit"] += 1
        before = updated
        updated, _found = _fix_affiliate_anchors(updated, slugs)
        if updated != before:
            stats["rel"] += 1
        if updated != original:
            path.write_text(updated, encoding="utf-8")
    embed = root / "embed" / "credit-traps.html"
    if embed.is_file():
        html = embed.read_text(encoding="utf-8")
        if "ledger-disclosure" not in html:
            html = html.replace("</h1>", "</h1>" + DISCLOSURE, 1)
            embed.write_text(html, encoding="utf-8")
            stats["rel"] += 1
    return stats


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    print("Revenue surfaces:", apply(root))
    return 0


if __name__ == "__main__":
    sys.exit(main())
