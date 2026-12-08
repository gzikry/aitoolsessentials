#!/usr/bin/env python3
"""Consent Mode v2 snippet, banner copy, and the node host simulation."""
from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from analytics_tag import (  # noqa: E402
    CONSENT_REGIONS,
    GA_HEAD_SNIPPET,
    GTAG_SRC,
    MEASUREMENT_ID,
    apply_public,
    ensure_ga_tag,
    has_ga_tag,
    strip_ga_tag,
)
from freshness import strip_stamps  # noqa: E402


OLD_SNIPPET = """<!-- Google tag (gtag.js) -->
<script>
window.dataLayer = window.dataLayer || [];
function gtag(){window.dataLayer.push(arguments);}
(function () {
  var KEY = 'aitoolsessentials.cookie_consent.v1';
  function allowed() {
    try { return localStorage.getItem(KEY) === 'accepted'; }
    catch (e) { return false; }
  }
  window._aitools_ga_start = function () {};
  gtag('config', 'G-BZS7L3VVQE', { allow_ad_personalization_signals: false });
})();
</script>
"""


def fail(errors: list[str]) -> None:
    print("analytics consent failed")
    for err in errors:
        print("-", err)
    raise SystemExit(1)


def main() -> None:
    errors: list[str] = []
    snippet = GA_HEAD_SNIPPET.strip("\n")
    if "gtag('consent', 'default'" not in snippet:
        errors.append("snippet missing consent default")
    region_at = snippet.find("region:")
    granted_at = snippet.find("analytics_storage: 'granted'")
    config_at = snippet.find("gtag('config'")
    if not (0 < region_at < granted_at < config_at):
        errors.append("region default, global default, and config are out of order")
    for code in CONSENT_REGIONS:
        if f"'{code}'" not in snippet:
            errors.append(f"missing region {code}")
    if len(CONSENT_REGIONS) != 32 or len(set(CONSENT_REGIONS)) != 32:
        errors.append("region list is not the 32 EEA/UK/CH codes")
    if "ad_personalization: 'denied'" not in snippet or "allow_ad_personalization_signals: false" not in snippet:
        errors.append("ad personalization is not kept off")
    if "page_location: location.origin + location.pathname" not in snippet:
        errors.append("page_location is not limited to origin and path")
    if "gtag('consent', 'update', { analytics_storage: 'granted' })" not in snippet:
        errors.append("stored accept does not update consent")
    if "gtag('consent', 'update', { analytics_storage: 'denied' })" not in snippet:
        errors.append("stored decline does not update consent")
    if f"'{GTAG_SRC}'" not in snippet:
        errors.append("snippet does not name gtag.js")
    if '<script async src="' in snippet:
        errors.append("snippet contains a static gtag.js loader")
    if "George" in snippet:
        errors.append("snippet copy names George")

    page = "<head><title>x</title>\n" + OLD_SNIPPET + "</head><body></body>"
    updated = ensure_ga_tag(page)
    if not has_ga_tag(updated):
        errors.append("ensure_ga_tag did not install the consent snippet")
    if "function allowed()" in updated:
        errors.append("old consent gate survived replacement")
    if ensure_ga_tag(updated) != updated:
        errors.append("ensure_ga_tag is not idempotent")
    if strip_stamps(updated) != strip_stamps(page):
        errors.append("a snippet-only edit would move page_lastmod")
    if strip_ga_tag(updated) == updated:
        errors.append("strip_ga_tag left the snippet in place")

    bare = "<head></head><body></body>"
    inserted = ensure_ga_tag(bare)
    if not has_ga_tag(inserted) or inserted.find(snippet) > inserted.lower().find("</head>"):
        errors.append("new page did not get the snippet before </head>")

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for rel in (
            "index.html",
            "newsletter/index.html",
            "admin/secret.html",
            "go/out.html",
            "marketing/note.html",
            "templates/fragment.html",
        ):
            path = root / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("<head></head><body></body>", encoding="utf-8")
        changed = apply_public(root)
        if changed != 2:
            errors.append(f"apply_public changed {changed} files, expected the two public pages")
        if not has_ga_tag((root / "newsletter/index.html").read_text(encoding="utf-8")):
            errors.append("newsletter archive index missed the snippet")
        for rel in ("admin/secret.html", "go/out.html", "marketing/note.html", "templates/fragment.html"):
            if MEASUREMENT_ID in (root / rel).read_text(encoding="utf-8"):
                errors.append(f"{rel} was tagged")

    banner = (ROOT / "js" / "cookie-consent.js").read_text(encoding="utf-8")
    for sentence in (
        "Google Analytics runs by default to count visits.",
        "Visitors in the EEA, UK and Switzerland are asked first.",
        "Decline turns analytics cookies off.",
        "A cookieless visit count can still be sent.",
        "id=\"cookie-accept\"",
        "id=\"cookie-decline\"",
        "gtag('consent', 'update', { analytics_storage: 'granted' })",
        "gtag('consent', 'update', { analytics_storage: 'denied' })",
    ):
        if sentence not in banner:
            errors.append(f"cookie banner missing {sentence!r}")
    if "only if you accept" in banner or "Decline turns it off" in banner or "George" in banner:
        errors.append("cookie banner is stale or names George")

    privacy = (ROOT / "legal" / "privacy.html").read_text(encoding="utf-8")
    for sentence in (
        "Effective 2026-12-08",
        "Google Analytics runs by default to count visits",
        "Visitors in the EEA, UK and Switzerland are asked first",
        "Decline turns analytics cookies off",
        "cookieless visit count",
        "omits the query string and the fragment",
        "Ad personalization stays off",
        "Consent mode governs the cookies",
    ):
        if sentence not in privacy:
            errors.append(f"privacy page missing {sentence!r}")
    if "only after you choose Accept" in privacy or "Decline turns it off" in privacy or "George" in privacy:
        errors.append("privacy page still describes the old gate or names George")

    analytics = (ROOT / "js" / "analytics.js").read_text(encoding="utf-8")
    audit = (ROOT / "js" / "stack-audit.js").read_text(encoding="utf-8")
    if "_aitools_ga_allowed" in analytics or "_aitools_ga_allowed" in audit:
        errors.append("conversion events are still blocked on the stored choice")
    if "gtag('event', 'conversion_' + goal)" not in analytics:
        errors.append("conversion goals are not sent with gtag")
    if 'gtag("event", "stack_audit_" + name)' not in audit:
        errors.append("Stack Audit steps are not sent with gtag")

    if errors:
        fail(errors)

    proc = subprocess.run(
        ["node", str(ROOT / "scripts" / "test_consent_mode.js")],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    sys.stdout.write(proc.stdout)
    sys.stderr.write(proc.stderr)
    if proc.returncode != 0:
        raise SystemExit(proc.returncode)
    print("analytics consent ok")


if __name__ == "__main__":
    main()
