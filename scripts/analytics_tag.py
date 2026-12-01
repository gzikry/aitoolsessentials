#!/usr/bin/env python3
"""Google Analytics 4 snippet shared by page generators and the cleanup pass.

The measurement id is the public tag. Page views are sent as the path only:
the query string and the URL fragment stay in the browser, so a search, a
form, or a Stack Audit share link is not copied into the hit. The tag loads
on every public page. Hits are sent only from the production hostname, the
same gate the previous loader used, so a local preview does not write to the
property.
"""
from __future__ import annotations

import re

MEASUREMENT_ID = "G-BZS7L3VVQE"
GTAG_SRC = f"https://www.googletagmanager.com/gtag/js?id={MEASUREMENT_ID}"

# Standard gtag.js loader plus gtag('config', MEASUREMENT_ID). The extra
# config fields strip the query string and turn off ad personalization.
GA_HEAD_SNIPPET = f"""<script async src="{GTAG_SRC}"></script>
<script>
window.dataLayer = window.dataLayer || [];
function gtag(){{dataLayer.push(arguments);}}
gtag('js', new Date());
(function () {{
  var host = location.hostname.replace(/^www\\./, '');
  if (host !== 'aitoolsessentials.com') return;
  var path = location.pathname || '/';
  var ref = '';
  try {{
    if (document.referrer) {{
      var prev = new URL(document.referrer);
      ref = prev.origin + prev.pathname;
    }}
  }} catch (err) {{}}
  gtag('config', '{MEASUREMENT_ID}', {{
    page_location: location.origin + path,
    page_referrer: ref,
    allow_google_signals: false,
    allow_ad_personalization_signals: false
  }});
}})();
</script>"""

_HEAD_CLOSE = re.compile(r"</head>", re.I)
_BODY_OPEN = re.compile(r"<body\b", re.I)


def has_ga_tag(html: str) -> bool:
    return MEASUREMENT_ID in html and "googletagmanager.com/gtag/js" in html


def ensure_ga_tag(html: str) -> str:
    """Insert the GA4 snippet before </head> when the page does not have it."""
    if has_ga_tag(html):
        return html
    snippet = GA_HEAD_SNIPPET.strip()
    match = _HEAD_CLOSE.search(html)
    if match:
        return html[: match.start()] + snippet + "\n" + html[match.start() :]
    match = _BODY_OPEN.search(html)
    if match:
        return html[: match.start()] + snippet + "\n" + html[match.start() :]
    return html + "\n" + snippet + "\n"
