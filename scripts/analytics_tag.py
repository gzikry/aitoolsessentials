#!/usr/bin/env python3
"""Google Analytics 4 snippet for every public HTML page.

The measurement id is G-BZS7L3VVQE (GA4 property 566567621). Generators
that emit a full page do not each paste the tag: cleanup_html.py and the
last step of daily_content_update.py insert this snippet before </head>.
A new public page gets it on the next generation pass. admin/, go/, and
other non-public paths are left alone.
"""
from __future__ import annotations

import re
from pathlib import Path

MEASUREMENT_ID = "G-BZS7L3VVQE"
GTAG_SRC = f"https://www.googletagmanager.com/gtag/js?id={MEASUREMENT_ID}"

# Official gtag.js snippet. The async loader and gtag('config') both sit in <head>.
GA_HEAD_SNIPPET = f"""<!-- Google tag (gtag.js) -->
<script async src="{GTAG_SRC}"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());

  gtag('config', '{MEASUREMENT_ID}', {{
    allow_google_signals: false,
    allow_ad_personalization_signals: false
  }});
</script>
"""

_HEAD_CLOSE = re.compile(r"</head>", re.I)
_BODY_OPEN = re.compile(r"<body\b", re.I)
_GA_BLOCK = re.compile(
    r"<!-- Google tag \(gtag\.js\) -->\s*"
    r"<script async src=\"https://www\.googletagmanager\.com/gtag/js\?id="
    + re.escape(MEASUREMENT_ID)
    + r"\"></script>\s*<script>.*?</script>\s*",
    re.S,
)


def has_ga_tag(html: str) -> bool:
    return (
        GTAG_SRC in html
        and f"gtag('config', '{MEASUREMENT_ID}'" in html
    )


def ensure_ga_tag(html: str) -> str:
    """Insert the GA4 snippet before </head>. No-op when it is already there."""
    if has_ga_tag(html):
        return html
    snippet = GA_HEAD_SNIPPET.strip("\n")
    match = _HEAD_CLOSE.search(html)
    if match:
        return html[: match.start()] + snippet + "\n" + html[match.start() :]
    match = _BODY_OPEN.search(html)
    if match:
        return html[: match.start()] + snippet + "\n" + html[match.start() :]
    return html + "\n" + snippet + "\n"


def strip_ga_tag(text: str) -> str:
    """Drop the snippet so a tag-only edit does not move sitemap lastmod."""
    return _GA_BLOCK.sub("", text)


def apply_public(root: Path) -> int:
    """Add the snippet to public HTML. Returns how many files changed."""
    from site_scope import is_public_rel

    root = Path(root)
    changed = 0
    for path in sorted(root.rglob("*.html")):
        rel = path.relative_to(root)
        if not is_public_rel(rel):
            continue
        original = path.read_text(encoding="utf-8")
        updated = ensure_ga_tag(original)
        if updated != original:
            path.write_text(updated, encoding="utf-8")
            changed += 1
    return changed
