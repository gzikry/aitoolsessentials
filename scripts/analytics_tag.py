#!/usr/bin/env python3
"""Google Analytics 4 snippet for every public HTML page.

The measurement id is G-BZS7L3VVQE (GA4 property 566567621). Generators
that emit a full page do not each paste the tag: cleanup_html.py and the
last step of daily_content_update.py insert this snippet before </head>.
A new public page gets it on the next generation pass. admin/, go/, and
other non-public paths are left alone.

gtag.js is requested on aitoolsessentials.com only. Consent Mode v2 sets
analytics storage denied for the EEA, UK and Switzerland, and granted
everywhere else. A stored Accept or Decline updates that choice before
config. Ad storage and ad personalization stay denied. page_location is
the origin plus the path, so the query string and fragment are not sent.
"""
from __future__ import annotations

import re
from pathlib import Path

MEASUREMENT_ID = "G-BZS7L3VVQE"
GTAG_SRC = f"https://www.googletagmanager.com/gtag/js?id={MEASUREMENT_ID}"
CONSENT_KEY = "aitoolsessentials.cookie_consent.v1"

# EEA (EU plus Iceland, Liechtenstein, Norway), the UK, and Switzerland.
# Google Consent Mode regions use ISO 3166-1 alpha-2, so the UK is GB.
CONSENT_REGIONS = (
    "AT", "BE", "BG", "HR", "CY", "CZ", "DK", "EE", "FI", "FR", "DE", "GR",
    "HU", "IS", "IE", "IT", "LV", "LI", "LT", "LU", "MT", "NL", "NO", "PL",
    "PT", "RO", "SK", "SI", "ES", "SE", "GB", "CH",
)


def _region_js() -> str:
    return "[" + ",".join(f"'{code}'" for code in CONSENT_REGIONS) + "]"


# Consent defaults run before gtag.js is requested and before config.
# The region command is first: Google uses the first default whose region
# matches, then the command with no region for everyone else.
GA_HEAD_SNIPPET = f"""<!-- Google tag (gtag.js) -->
<script>
window.dataLayer = window.dataLayer || [];
function gtag(){{window.dataLayer.push(arguments);}}
(function () {{
  var KEY = '{CONSENT_KEY}';
  var SRC = '{GTAG_SRC}';
  gtag('consent', 'default', {{
    analytics_storage: 'denied',
    ad_storage: 'denied',
    ad_user_data: 'denied',
    ad_personalization: 'denied',
    region: {_region_js()}
  }});
  gtag('consent', 'default', {{
    analytics_storage: 'granted',
    ad_storage: 'denied',
    ad_user_data: 'denied',
    ad_personalization: 'denied'
  }});
  function stored() {{
    try {{ return localStorage.getItem(KEY); }}
    catch (e) {{ return null; }}
  }}
  function applyStored() {{
    if (window._aitools_ga_consent_applied) return;
    window._aitools_ga_consent_applied = true;
    var choice = stored();
    if (choice === 'accepted') gtag('consent', 'update', {{ analytics_storage: 'granted' }});
    else if (choice === 'declined') gtag('consent', 'update', {{ analytics_storage: 'denied' }});
  }}
  function start() {{
    if (window._aitools_ga_started) return;
    applyStored();
    var host = location.hostname.replace(/^www\\./, '');
    if (host !== 'aitoolsessentials.com') return;
    window._aitools_ga_started = true;
    var s = document.createElement('script');
    s.async = true;
    s.src = SRC;
    document.head.appendChild(s);
    gtag('js', new Date());
    gtag('config', '{MEASUREMENT_ID}', {{
      page_location: location.origin + location.pathname,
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
    snippet = GA_HEAD_SNIPPET.strip("\n")
    return snippet in html and _LIVE_LOADER not in html


def ensure_ga_tag(html: str) -> str:
    """Insert the Consent Mode snippet. Replaces an older gated loader."""
    snippet = GA_HEAD_SNIPPET.strip("\n")
    if snippet in html and _LIVE_LOADER not in html:
        return html
    updated, count = _GA_BLOCK.subn(snippet + "\n", html, count=1)
    if count:
        return updated.replace(_LIVE_LOADER, "")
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
