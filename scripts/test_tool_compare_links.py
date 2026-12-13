#!/usr/bin/env python3
"""Homepage re-check links, tool breadcrumbs, and allowlisted Compare lines."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from generate_homepage import recheck_rows  # noqa: E402
from generate_tool_compare import related_links, _candidate_pages  # noqa: E402
from index_allowlist import allowlist_paths, comparison_pairs  # noqa: E402

REQUIRED = (
    "/articles/fireflies-vs-otter-deep-comparison.html",
    "/articles/elevenlabs-vs-descript-deep-comparison.html",
    "/articles/make-vs-n8n-deep-comparison.html",
    "/articles/heygen-vs-synthesia-deep-comparison.html",
    "/tools/descript/",
    "/tools/gamma/",
    "/pricing-watch/",
    "/research/ai-subscription-price-gap-2026-12/",
)
RESEARCH = "/research/ai-subscription-price-gap-2026-12/"
_COMPARE = re.compile(
    r"<!-- AIT TOOL COMPARE START -->(.*?)<!-- AIT TOOL COMPARE END -->",
    re.S,
)
_HREF = re.compile(r'href="([^"]+)"')


def main() -> None:
    errors: list[str] = []
    home = (ROOT / "index.html").read_text(encoding="utf-8")
    if home.count(f'href="{RESEARCH}"') < 2:
        errors.append("homepage dropped the price-gap link or the re-check card")
    intro_at = home.find('class="home-section home-intro"')
    recheck_at = home.find('id="home-recheck"')
    popular_at = home.find('id="home-popular"')
    if intro_at < 0 or recheck_at < 0 or popular_at < 0 or not (intro_at < recheck_at < popular_at):
        errors.append("Prices we re-check is not below the first homepage section")
    if "Prices we re-check" not in home:
        errors.append("homepage is missing the Prices we re-check heading")
    section = home.split('id="home-recheck"', 1)[-1].split("</section>", 1)[0]
    for href in REQUIRED:
        if f'href="{href}"' not in section:
            errors.append(f"re-check section missing {href}")
    if "Premium" in section:
        errors.append("re-check section pitches Premium")
    rows = recheck_rows(ROOT)
    if [row[0] for row in rows] != list(REQUIRED):
        errors.append(f"recheck rows { [row[0] for row in rows] }")

    tools = json.loads((ROOT / "data" / "tools.json").read_text(encoding="utf-8"))
    allowed = allowlist_paths(ROOT)
    by_category: dict[str, set[str]] = {}
    for tool in tools:
        by_category.setdefault(tool.get("category") or "", set()).add(tool["slug"])
    pages = _candidate_pages(ROOT, tools)
    pair_by_slug: dict[str, set[str]] = {}
    for row in comparison_pairs(ROOT):
        href = "/comparisons/" + row["file"]
        if href not in allowed:
            continue
        for slug in row.get("tools") or []:
            pair_by_slug.setdefault(slug, set()).add(href)

    for tool in tools:
        slug = tool["slug"]
        path = ROOT / "tools" / slug / "index.html"
        if not path.is_file():
            errors.append(f"missing tool page {slug}")
            continue
        text = path.read_text(encoding="utf-8")
        category = tool.get("category") or ""
        name = tool.get("name") or slug
        if 'aria-label="Breadcrumb"' not in text:
            errors.append(f"{slug} missing breadcrumb")
        if f'<span aria-current="page">{name}</span>' not in text and name not in text:
            errors.append(f"{slug} breadcrumb missing tool name")
        cat_href = f"/categories/{category}/".replace("&", "&amp;")
        if f'href="{cat_href}"' not in text:
            errors.append(f"{slug} breadcrumb missing category {category}")
        if '"@type":"BreadcrumbList"' not in text and '"@type": "BreadcrumbList"' not in text:
            errors.append(f"{slug} missing BreadcrumbList")
        else:
            block = text.split("BreadcrumbList", 1)[1][:1200]
            for label in ("Home", category, name):
                if label not in block:
                    errors.append(f"{slug} BreadcrumbList missing {label}")
            if '"name":"Tools"' in block or '"name": "Tools"' in block:
                errors.append(f"{slug} BreadcrumbList still uses Tools instead of the category")
        links = related_links(tool, pages, pair_by_slug.get(slug, set()), by_category.get(category, set()))
        if len(links) > 3:
            errors.append(f"{slug} planner returned {len(links)} links")
        for href, _label in links:
            if href not in allowed:
                errors.append(f"{slug} planner linked outside allowlist: {href}")
            if not (href.startswith("/articles/") or href.startswith("/comparisons/")):
                errors.append(f"{slug} planner linked a non-article page: {href}")
        match = _COMPARE.search(text)
        if links and not match:
            errors.append(f"{slug} missing Compare line")
        if match:
            found = _HREF.findall(match.group(1))
            if len(found) > 3:
                errors.append(f"{slug} Compare line has {len(found)} links")
            if found != [href for href, _label in links]:
                errors.append(f"{slug} Compare line {found} != planner {[href for href, _ in links]}")
            for href in found:
                if href not in allowed:
                    errors.append(f"{slug} Compare line left the allowlist: {href}")

    def compare_text(slug: str) -> str:
        match = _COMPARE.search((ROOT / "tools" / slug / "index.html").read_text(encoding="utf-8"))
        return match.group(1) if match else ""

    jasper = compare_text("jasper")
    if "Jasper vs Copy.ai: same-task pick" not in jasper or " , " in jasper:
        errors.append(f"jasper compare label is {jasper!r}")
    for slug in ("fireflies", "otter-ai", "fathom"):
        line = compare_text(slug)
        if "an AI meeting workflow" not in line:
            errors.append(f"{slug} meeting-notes label is cut off")
    leonardo = compare_text("leonardo-ai")
    if "Copy.ai vs Leonardo AI" not in leonardo or "Copy Ai" in leonardo or "Leonardo Ai" in leonardo:
        errors.append(f"leonardo compare label is {leonardo!r}")
    notebook = compare_text("notebooklm")
    if "NotebookLM vs You.com" not in notebook or "Notebooklm" in notebook:
        errors.append(f"notebooklm compare label is {notebook!r}")

    if errors:
        raise SystemExit("\n".join(errors[:40]))
    print(f"tool compare links ok ({len(tools)} tools, {len(rows)} re-check links)")


if __name__ == "__main__":
    main()
