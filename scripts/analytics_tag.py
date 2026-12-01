#!/usr/bin/env python3
"""Google Analytics 4 snippet shared by page generators and the cleanup pass.

The measurement id is in the head of every public page. The gtag.js request
and gtag('config') run only after the visitor accepts cookies, and only on
the production hostname. Page views are the path only: the query string and
the URL fragment stay in the browser.
"""
from __future__ import annotations

import re

MEASUREMENT_ID = "G-BZS7L3VVQE"
GTAG_SRC = f"https://www.googletagmanager.com/gtag/js?id={MEASUREMENT_ID}"

# The gtag.js URL and gtag('config', MEASUREMENT_ID) stay in the head.
# Neither runs until cookie consent is "accepted". Decline leaves them idle
# on this visit and on later visits. The extra config fields strip the query
# string and turn off ad personalization.
GA_HEAD_SNIPPET = f"""<script>
window.dataLayer = window.dataLayer || [];
function gtag(){{dataLayer.push(arguments);}}
(function () {{
  var KEY = 'aitoolsessentials.cookie_consent.v1';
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
    s.src = '{GTAG_SRC}';
    document.head.appendChild(s);
    gtag('js', new Date());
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
  }}
  window._aitools_ga_start = start;
  start();
}})();
</script>"""

# The first version loaded gtag.js on every production visit, before a choice.
_UNCONDITIONAL = re.compile(
    r'<script async src="https://www\.googletagmanager\.com/gtag/js\?id='
    + MEASUREMENT_ID
    + r'"></script>\s*<script>.*?</script>',
    re.S,
)

_HEAD_CLOSE = re.compile(r"</head>", re.I)
_BODY_OPEN = re.compile(r"<body\b", re.I)


def has_ga_tag(html: str) -> bool:
    return MEASUREMENT_ID in html and "googletagmanager.com/gtag/js" in html


def ensure_ga_tag(html: str) -> str:
    """Insert the GA4 snippet before </head>, and replace the ungated loader."""
    snippet = GA_HEAD_SNIPPET.strip()
    if "_aitools_ga_start" in html and MEASUREMENT_ID in html:
        return html
    updated, count = _UNCONDITIONAL.subn(snippet, html, count=1)
    if count:
        return updated
    if has_ga_tag(html):
        return html
    match = _HEAD_CLOSE.search(html)
    if match:
        return html[: match.start()] + snippet + "\n" + html[match.start() :]
    match = _BODY_OPEN.search(html)
    if match:
        return html[: match.start()] + snippet + "\n" + html[match.start() :]
    return html + "\n" + snippet + "\n"
