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

# The measurement id and gtag('config') sit in <head>. gtag.js is requested
# only after the visitor accepts cookies, and only on the production host.
# A stored decline leaves the request unsent on this visit and the next.
GA_HEAD_SNIPPET = f"""<!-- Google tag (gtag.js) -->
<script>
window.dataLayer = window.dataLayer || [];
function gtag(){{window.dataLayer.push(arguments);}}
(function () {{
  var KEY = 'aitoolsessentials.cookie_consent.v1';
  var SRC = '{GTAG_SRC}';
  function allowed() {{
    try {{ return localStorage.getItem(KEY) === 'accepted'; }}
    catch (e) {{ return false; }}
  }}
  window._aitools_ga_allowed = allowed;
  function start() {{
    if (window._aitools_ga_started) return;
    if (!allowed()) return;
    var host = location.hostname.replace(/^www\\./, '');
    if (host !== 'aitoolsessentials.com') return;
    window._aitools_ga_started = true;
    var s = document.createElement('script');
    s.async = true;
    s.src = SRC;
    document.head.appendChild(s);
    gtag('js', new Date());
    gtag('config', '{MEASUREMENT_ID}', {{
      allow_google_signals: false,
      allow_ad_personalization_signals: false
    }});
  }}
  window._aitools_ga_start = start;
  start();
}})();
</script>
"""

_HEAD_CLOSE = re.compile(r"</head>", re.I)
_BODY_OPEN = re.compile(r"<body\b", re.I)
_LIVE_LOADER = f'<script async src="{GTAG_SRC}"></script>'
_GA_BLOCK = re.compile(
    r"<!-- Google tag \(gtag\.js\) -->\s*"
    r"(?:<script async src=\"https://www\.googletagmanager\.com/gtag/js\?id="
    + re.escape(MEASUREMENT_ID)
    + r"\"></script>\s*)?"
    r"<script>.*?</script>\s*",
    re.S,
)


def has_ga_tag(html: str) -> bool:
    return (
        "_aitools_ga_start" in html
        and GTAG_SRC in html
        and f"gtag('config', '{MEASUREMENT_ID}'" in html
        and _LIVE_LOADER not in html
    )


def ensure_ga_tag(html: str) -> str:
    """Insert the consent-gated GA4 snippet. Replaces the ungated loader."""
    snippet = GA_HEAD_SNIPPET.strip("\n")
    if "_aitools_ga_start" in html and _LIVE_LOADER not in html and MEASUREMENT_ID in html:
        return html
    updated, count = _GA_BLOCK.subn(snippet + "\n", html, count=1)
    if count:
        return updated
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
