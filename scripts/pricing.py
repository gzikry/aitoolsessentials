#!/usr/bin/env python3
"""Classify directory price labels without treating every 'free' substring as a free plan."""
from __future__ import annotations

import re
from typing import Any

# Phrases that mention "free" without offering a free plan.
_NON_PLAN_FREE = re.compile(
    r"""
    no\s+(?:self-serve\s+)?free\s+(?:plan|tier)(?:\s+or\s+trial)?
    | is\s+there\s+a\s+free\s+plan\?\s*no
    | free\s+with\s+(?!ads\b)[a-z0-9][\w+-]*
    | (?:\d+-day|two-week|seven-day|one-week)?\s*free\s+trial(?:\s+credits)?
    | free\s+trial\s+credits
    | months?\s+free
    | (?:two|2)\s+months\s+free
    """,
    re.I | re.X,
)

_FREE_PLAN = re.compile(
    r"""
    (?:^|[^\w])free(?:
        \s+plan
        | \s+tier
        | \s+forever
        | \s+core
        | \s+local
        | \s+self-hosted
        | \s+account
        | \s+starter
        | \s+with\s+ads
        | \s+to\s+use
        | \s*:
        | \s*\$0
        | \s*\+
        | \s*\(
        | \s*,
        | \s*$
        | \s+with\s+published
        | \s+with\s+ads
        | \s+on-device
        | \s+instant
        | \s+after\s+sign-in
        | \s+\d
    )
    | \bstarter\s+free\b
    | \bgo\s+free\b
    | \bfreemium\b
    | \bfree\s+forever\b
    | \bofficially\s+free\b
    | \bfree\s+for\s+healthcare\b
    | \bentire\s+free\s+tier\b
    | \bno\s+card\s+for\s+the\s+free\b
    | \bfree\s+tier\b
    | \bfree\s+plan\b
    | \bfree\s+credits\b
    | \bfree\s+guest\s+generations\b
    | \bfree\s+after\s+sign-in\b
    """,
    re.I | re.X,
)

_RANGE = re.compile(
    r"\$\s*\d+(?:\.\d+)?\s*[–-]\s*\$?\s*\d+(?:\.\d+)?",
)
_AMOUNT = re.compile(
    r"(?:USD\s*|\$)\s*(\d+(?:\.\d+)?)",
    re.I,
)
_AMBIGUOUS = re.compile(
    r"\b(?:custom|quote|quoted|sales-assisted|sales-quoted|varies|from\s+\$|starting\s+at)\b",
    re.I,
)


def _price_text(tool_or_price: Any) -> str:
    if isinstance(tool_or_price, dict):
        return str(tool_or_price.get("price") or "")
    return str(tool_or_price or "")


def has_free_plan(tool_or_price: Any) -> bool:
    """True only when the label advertises a free plan, tier, or $0 starting point."""
    text = _price_text(tool_or_price).strip()
    if not text:
        return False
    stripped = _NON_PLAN_FREE.sub(" ", text)
    return bool(_FREE_PLAN.search(stripped))


def pricing_pressure(tool_or_price: Any) -> str:
    text = _price_text(tool_or_price)
    if has_free_plan(text):
        return "free-first"
    if re.search(r"\bpaid\b", text, re.I):
        return "paid-only"
    return "verify official page"


def offer_price(tool_or_price: Any) -> str | None:
    """Return a schema.org Offer price, or None when no single verified amount exists.

    0 is emitted only for a verified free plan. A numeric price is emitted only
    when the label contains exactly one amount and is not a range, custom quote,
    or otherwise ambiguous.
    """
    text = _price_text(tool_or_price)
    if has_free_plan(text):
        return "0"
    if not text.strip():
        return None
    if _RANGE.search(text) or _AMBIGUOUS.search(text):
        return None
    amounts = []
    for match in _AMOUNT.finditer(text):
        value = match.group(1)
        if value not in amounts:
            amounts.append(value)
    if len(amounts) == 1:
        return amounts[0]
    return None


def software_offer(tool: dict[str, Any]) -> dict[str, Any]:
    offer: dict[str, Any] = {
        "@type": "Offer",
        "description": tool.get("price") or "See official pricing",
    }
    price = offer_price(tool)
    if price is not None:
        offer["price"] = price
        offer["priceCurrency"] = "USD"
    return offer
