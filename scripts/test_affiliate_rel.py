#!/usr/bin/env python3
"""Approved /go/ hops are sponsored, disclosed, and free of public partner slugs."""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from affiliate_util import approved_programs
from index_allowlist import allowlist_paths
from site_scope import is_public_rel

ROOT = Path(__file__).resolve().parents[1]
_ANCHOR = re.compile(r"<a\b[^>]*>.*?</a>", re.I | re.S)
_HREF = re.compile(r"""href=(["'])([^"']+)\1""", re.I)
_REL = re.compile(r"""rel=(["'])([^"']*)\1""", re.I)


def main() -> int:
    errors: list[str] = []
    slugs = set(approved_programs(ROOT))
    allowed = allowlist_paths(ROOT)
    checked = 0
    for path in sorted(ROOT.rglob("*.html")):
        rel = path.relative_to(ROOT)
        if not is_public_rel(rel) or "go" in rel.parts:
            continue
        html = path.read_text(encoding="utf-8", errors="ignore")
        if re.search(r"customgpt\.ai/\?fpr=", html, re.I):
            errors.append(f"{rel.as_posix()} publishes a CustomGPT partner URL")
        needs_disclosure = False
        for match in _ANCHOR.finditer(html):
            tag = match.group(0)
            href_match = _HREF.search(tag)
            if not href_match:
                continue
            hop = re.fullmatch(r"/go/([a-z0-9-]+)/?", href_match.group(2).strip())
            if not hop or hop.group(1) not in slugs:
                continue
            checked += 1
            needs_disclosure = True
            rel_match = _REL.search(tag)
            rel_value = rel_match.group(2) if rel_match else ""
            if "sponsored" not in rel_value.split():
                errors.append(f"{rel.as_posix()} {href_match.group(2)} missing sponsored")
        if needs_disclosure and "Affiliate disclosure" not in html and "affiliate disclosure" not in html.lower():
            errors.append(f"{rel.as_posix()} has an affiliate hop and no disclosure")
    embed = (ROOT / "embed" / "credit-traps.html").read_text(encoding="utf-8")
    if "Affiliate disclosure" not in embed:
        errors.append("embed/credit-traps.html has no affiliate disclosure")
    for url in allowed:
        if not (url.startswith("/tools/") or (url.startswith("/comparisons/") and url != "/comparisons/")):
            continue
        if url.endswith("/"):
            page = ROOT / url.strip("/") / "index.html"
        else:
            page = ROOT / url.lstrip("/")
        if not page.is_file():
            continue
        html = page.read_text(encoding="utf-8", errors="ignore")
        if 'http-equiv="refresh"' in html:
            continue
        if "AIT FOUNDER DESK" not in html:
            errors.append(f"{url} missing the founder desk link")
    submit = (ROOT / "submit-tool.html").read_text(encoding="utf-8")
    if 'href="/founders/"' not in submit:
        errors.append("submit-tool.html does not link the founder desk")
    if errors:
        print("affiliate rel failed:")
        for err in errors[:30]:
            print("-", err)
        if len(errors) > 30:
            print(f"- and {len(errors) - 30} more")
        return 1
    print(f"affiliate rel ok: {checked} approved hops")
    return 0


if __name__ == "__main__":
    sys.exit(main())
