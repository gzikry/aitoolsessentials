#!/usr/bin/env python3
"""Audience guides must keep the evidence panel after the full generator pipeline."""
from __future__ import annotations

import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from enhance_guides import (  # noqa: E402
    AUDIENCE_GUIDE_FILES,
    GUIDES as ENHANCED_GUIDES,
    generate as enhance_buyer_guides,
    guide_source_checked_label,
)
from generate_audience_guides import GUIDES as AUDIENCE_GUIDES  # noqa: E402
from generate_audience_guides import generate as generate_audience_guides  # noqa: E402

PANEL_RE = re.compile(
    r"<!-- AIT GUIDE EVIDENCE START -->.*?<!-- AIT GUIDE EVIDENCE END -->",
    re.S,
)


def _panel(html: str) -> str:
    match = PANEL_RE.search(html)
    return match.group(0) if match else ""


class AudienceGuideEvidenceTests(unittest.TestCase):
    def test_committed_audience_guides_keep_evidence_panel(self) -> None:
        missing = []
        for filename in AUDIENCE_GUIDE_FILES:
            html = (ROOT / "articles" / filename).read_text(encoding="utf-8")
            if "Guide evidence status" not in html or not _panel(html):
                missing.append(filename)
        self.assertEqual(missing, [], f"audience guides missing evidence panel: {missing}")

    def test_audience_guide_dates_follow_only_linked_sources(self) -> None:
        source_by_slug = {
            item["slug"]: item
            for item in json.loads((ROOT / "data/tool_sources.json").read_text())["tools"]
        }
        labels = {}
        for filename, spec in AUDIENCE_GUIDES.items():
            html = (ROOT / "articles" / filename).read_text(encoding="utf-8")
            panel = _panel(html)
            self.assertTrue(panel, filename)
            expected = guide_source_checked_label(html, source_by_slug)
            self.assertIn(expected, panel, filename)
            labels[filename] = expected
            for slug in spec["slugs"]:
                self.assertIn(f"tools/{slug}/", html, filename)
        # Different shortlists must be allowed to carry different date ranges.
        self.assertGreater(len(set(labels.values())), 1, labels)

    def test_rewrite_then_enhance_is_idempotent(self) -> None:
        originals = {
            filename: (ROOT / "articles" / filename).read_text(encoding="utf-8")
            for filename in ENHANCED_GUIDES
        }
        try:
            generate_audience_guides(ROOT)
            enhance_buyer_guides(ROOT)
            first = {
                filename: (ROOT / "articles" / filename).read_text(encoding="utf-8")
                for filename in AUDIENCE_GUIDE_FILES
            }
            for filename, html in first.items():
                self.assertIn("Guide evidence status", html, filename)
                self.assertEqual(html.count("AIT GUIDE EVIDENCE START"), 1, filename)
            generate_audience_guides(ROOT)
            enhance_buyer_guides(ROOT)
            for filename, html in first.items():
                again = (ROOT / "articles" / filename).read_text(encoding="utf-8")
                self.assertEqual(again, html, filename)
                self.assertIn("Guide evidence status", again, filename)
        finally:
            for filename, html in originals.items():
                (ROOT / "articles" / filename).write_text(html, encoding="utf-8")


if __name__ == "__main__":
    unittest.main()
