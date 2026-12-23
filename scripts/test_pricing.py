#!/usr/bin/env python3
"""Regression tests for free-plan classification, Offer prices, and untested review copy."""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from generate_reviews import evaluation_copy  # noqa: E402
from pricing import has_free_plan, offer_price, pricing_pressure, software_offer  # noqa: E402
from stack_audit_lib import map_use_cases  # noqa: E402


PAID_RANGE = (
    "Build $29–$99/month; Launch $300–$500/month; Scale custom. "
    "Director starts at $29 for five videos, free with Build. "
    "Seven-day trial costs $1, then the chosen plan begins on day eight. No free plan."
)
PAID_TRIAL = "$99/month billed monthly (10-day free trial; cancel anytime)"
NO_FREE = "No free plan. Checked 2026-12-21."
FREE_WITH_PAID = "Director starts at $29 for five videos, free with Build."
TRUE_FREE = "Free + paid plans"
CUSTOM = "Custom per-seat subscription; no public self-serve price list on the official homepage"


class PricingClassifierTests(unittest.TestCase):
    def test_paid_only_range_is_not_free_and_omits_price(self):
        self.assertFalse(has_free_plan(PAID_RANGE))
        self.assertIsNone(offer_price(PAID_RANGE))
        offer = software_offer({"price": PAID_RANGE})
        self.assertNotIn("price", offer)
        self.assertEqual(offer["description"], PAID_RANGE)

    def test_paid_trial_is_not_a_free_plan(self):
        self.assertFalse(has_free_plan(PAID_TRIAL))
        self.assertEqual(offer_price(PAID_TRIAL), "99")
        self.assertNotEqual(pricing_pressure(PAID_TRIAL), "free-first")

    def test_no_free_plan_is_not_free(self):
        self.assertFalse(has_free_plan(NO_FREE))
        self.assertIsNone(offer_price(NO_FREE))

    def test_free_with_paid_plan_is_not_free(self):
        self.assertFalse(has_free_plan(FREE_WITH_PAID))
        self.assertNotEqual(pricing_pressure(FREE_WITH_PAID), "free-first")

    def test_true_free_plan_emits_zero(self):
        self.assertTrue(has_free_plan(TRUE_FREE))
        self.assertEqual(offer_price(TRUE_FREE), "0")
        self.assertEqual(pricing_pressure(TRUE_FREE), "free-first")
        self.assertTrue(has_free_plan("Free"))
        self.assertTrue(has_free_plan("Free plan; Pro $8/mo"))
        self.assertTrue(has_free_plan("Free with ads: manual entry works without paying."))

    def test_custom_pricing_omits_offer_price(self):
        self.assertFalse(has_free_plan(CUSTOM))
        self.assertIsNone(offer_price(CUSTOM))
        offer = software_offer({"price": CUSTOM})
        self.assertNotIn("price", offer)


class UntestedReviewCopyTests(unittest.TestCase):
    def test_untested_review_keeps_editorial_score_without_claiming_a_test(self):
        copy = evaluation_copy({"name": "Sprites AI"}, "Sprites AI", 3.9)
        self.assertIn("editorial score of 3.9/5", copy)
        self.assertIn("not a hands-on test result", copy)
        self.assertIn("We have not tested Sprites AI yet", copy)
        self.assertNotIn("until we have tested a tool hands-on", copy)
        self.assertNotIn("We don't publish an editorial score", copy)


class GeneratedPageTests(unittest.TestCase):
    def test_sprites_page_and_free_hub(self):
        sprites = (ROOT / "tools/sprites-ai/index.html").read_text()
        self.assertNotIn('"price":"0"', sprites)
        self.assertNotIn('"price": "0"', sprites)
        self.assertIn("We have not tested Sprites AI yet", sprites)
        self.assertNotIn("We don't publish an editorial score until we have tested a tool hands-on", sprites)
        free_hub = (ROOT / "free-ai-tools.html").read_text()
        self.assertNotIn("/tools/sprites-ai/", free_hub)
        self.assertIn("/tools/chatgpt/", free_hub)
        self.assertIn("/tools/meta-ai/", free_hub)

    def test_sprites_is_not_tagged_coding(self):
        catalog = json.loads((ROOT / "data/stack_audit_catalog.json").read_text())
        row = next(item for item in catalog["tools"] if item["slug"] == "sprites-ai")
        self.assertNotIn("coding", row["suggested_use_cases"])
        tools = json.loads((ROOT / "data/tools.json").read_text())
        sprites = next(item for item in tools if item["slug"] == "sprites-ai")
        suggested, _confidence = map_use_cases(sprites)
        self.assertNotIn("coding", suggested)

    def test_coding_guide_date_follows_its_own_tools(self):
        html = (ROOT / "articles/best-ai-coding-tools.html").read_text()
        self.assertNotIn("Official product sources checked 2026-12-21", html)
        self.assertNotIn("Official product sources checked 2026-12-22", html)
        self.assertIn("Official product sources checked ", html)


if __name__ == "__main__":
    unittest.main()
