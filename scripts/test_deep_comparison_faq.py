#!/usr/bin/env python3
"""FAQPage questions come from FAQ sections, not from 'where each one wins' headings."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from generate_deep_comparisons import ARTICLES, _build_page, _faq_pairs
from sourced_limits_20261213 import ARTICLE_EXTRAS, TOOL_SECTIONS

ROOT = Path(__file__).resolve().parents[1]

FIRST_QUESTIONS = {
    "elevenlabs-vs-descript-deep-comparison.html": (
        "Which is more natural, ElevenLabs or Descript?",
        "For pure TTS quality",
    ),
    "fireflies-vs-otter-deep-comparison.html": (
        "Is it legal to record meetings with AI notetakers?",
        "Consent rules vary",
    ),
    "heygen-vs-synthesia-deep-comparison.html": (
        "Do these look real enough for customers?",
        "For training and explainer content",
    ),
    "make-vs-n8n-deep-comparison.html": (
        "Can n8n replace Zapier and Make entirely?",
        "For most workflows, yes",
    ),
}


def _body(fname: str) -> str:
    return ARTICLES[fname]["body"] + ARTICLE_EXTRAS.get(fname, "")


def main() -> None:
    errors: list[str] = []
    for fname, article in ARTICLES.items():
        pairs = _faq_pairs(_body(fname))
        names = [question for question, _answer in pairs]
        if not names:
            errors.append(f"{fname} extracted no FAQ questions")
            continue
        for name in names:
            if not name.endswith("?"):
                errors.append(f"{fname} non-question in FAQ schema: {name[:80]}")
            if "Deeper integration" in name or name in {"Fireflies", "Otter", "Make", "n8n", "ElevenLabs", "Descript", "HeyGen", "Synthesia"}:
                errors.append(f"{fname} product heading treated as a question: {name[:80]}")
        page = _build_page(fname, article)
        for match in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', page, re.S):
            data = json.loads(match.group(1))
            if data.get("@type") != "FAQPage":
                continue
            schema_names = [item["name"] for item in data["mainEntity"]]
            if schema_names != names:
                errors.append(f"{fname} schema questions do not match the FAQ section")
            for item in data["mainEntity"]:
                if item["name"] not in page or item["acceptedAnswer"]["text"][:40] not in re.sub(r"<[^>]+>", "", page):
                    errors.append(f"{fname} schema answer is not on the page: {item['name']}")
    for fname, (question, answer_start) in FIRST_QUESTIONS.items():
        pairs = _faq_pairs(_body(fname))
        found = next((answer for name, answer in pairs if name == question), None)
        if found is None:
            errors.append(f"{fname} missing {question}")
        elif not found.startswith(answer_start):
            errors.append(f"{fname} paired {question} with the wrong answer: {found[:80]}")
    for fname in ARTICLE_EXTRAS:
        page = _build_page(fname, ARTICLES[fname])
        if "/research/ai-subscription-price-gap-2026-12/" in page:
            errors.append(f"{fname} still mentions the missing research page")
    for slug, section in TOOL_SECTIONS.items():
        if "/research/ai-subscription-price-gap-2026-12/" in section:
            errors.append(f"tools/{slug} section still mentions the missing research page")
    if errors:
        raise SystemExit("\n".join(errors))
    print("deep comparison faq ok")


if __name__ == "__main__":
    main()
