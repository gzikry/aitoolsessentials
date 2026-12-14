#!/usr/bin/env python3
"""The $79 lane is measurable, and the free path stays open."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LANE = "https://buy.stripe.com/7sY6oG3Ed2SF7JZ3eD0x205"
HERO = (
    '<p class="home-intro-links"><a href="/founders/">Submitting an AI tool? '
    "Free queue, or a $79 optional fast lane.</a></p>"
)
WHY = (
    "Why people pay for the fast lane: a written decision within one working day, "
    "and a full refund if declined."
)
SUCCESS = (
    "<h3>Free queue received</h3><p>Your tool is in the free queue. "
    "The free path stays open.</p>"
)
SUCCESS_OFFER = (
    "Paying $79 only speeds up the review: a written decision within one working day. "
    "It never changes a score or a ranking. If we decline, the $79 is refunded."
)


def fail(errors: list[str]) -> None:
    print("verified lane placement failed")
    for err in errors:
        print("-", err)
    raise SystemExit(1)


def main() -> None:
    errors: list[str] = []
    home = (ROOT / "index.html").read_text(encoding="utf-8")
    intro = home.split('<section class="home-section home-intro">', 1)[1].split("</section>", 1)[0]
    if HERO not in intro:
        errors.append("homepage hero is missing the founders text link")
    header = home.split("</header>", 1)[0]
    if 'href="/founders/">For founders</a>' not in header:
        errors.append("main nav is missing the founders link")
    if "Premium" in intro:
        errors.append("homepage hero pitches Premium")

    form = (ROOT / "submit-tool.html").read_text(encoding="utf-8")
    alias = (ROOT / "submit" / "index.html").read_text(encoding="utf-8")
    for label, page in (("submit-tool.html", form), ("submit/index.html", alias)):
        card = page.find('id="verified-offer"')
        form_at = page.find('<form id="tool-submission"')
        field = page.find('id="tool-name"')
        if not (0 <= card < form_at < field):
            errors.append(f"{label} offer card is not above the form fields")
        if "the free path stays open" not in page:
            errors.append(f"{label} lost the free path stays open wording")
        if "It never changes a score or a ranking." not in page:
            errors.append(f"{label} changed the score wording")
        if page.count(LANE) < 3:
            errors.append(f"{label} changed the $79 Stripe link")
        if 'data-placement="submit-form"' not in page:
            errors.append(f"{label} form offer is missing data-placement")
        if 'data-placement="submit-success"' not in page:
            errors.append(f"{label} success offer is missing data-placement")
        if WHY not in page:
            errors.append(f"{label} is missing the fast-lane reason line")
        if SUCCESS not in page or SUCCESS_OFFER not in page:
            errors.append(f"{label} changed the success-state copy")

    founders = (ROOT / "founders" / "index.html").read_text(encoding="utf-8")
    if 'data-placement="founders-verified"' not in founders or LANE not in founders:
        errors.append("founders page verified link is missing data-placement")
    sponsor = (ROOT / "sponsor" / "index.html").read_text(encoding="utf-8")
    if 'data-placement="sponsor-verified"' not in sponsor or LANE not in sponsor:
        errors.append("sponsor verified link is missing data-placement")

    analytics = (ROOT / "js" / "verified-lane.js").read_text(encoding="utf-8")
    for needle in (
        "verified_lane_click",
        "submit_form_success",
        "page_path: location.pathname",
        "placement: el.getAttribute('data-placement')",
        "storedConsent() === 'declined'",
        LANE,
    ):
        if needle not in analytics:
            errors.append(f"analytics.js missing {needle}")
    if "_aitools_ga_allowed" in analytics or "George" in analytics:
        errors.append("analytics.js blocks on the old gate or names George")

    if errors:
        fail(errors)

    proc = subprocess.run(
        ["node", str(ROOT / "scripts" / "test_verified_lane.js")],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    sys.stdout.write(proc.stdout)
    sys.stderr.write(proc.stderr)
    if proc.returncode != 0:
        raise SystemExit(proc.returncode)
    print("verified lane placement ok")


if __name__ == "__main__":
    main()
