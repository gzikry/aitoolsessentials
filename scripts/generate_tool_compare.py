#!/usr/bin/env python3
"""Compare line and Home > Category > Tool breadcrumb on each tool review.

Related links come from the comparison pairs and from allowlisted article or
comparison pages that name the tool or its category. Nothing outside
data/index_allowlist.json is linked. Canonical tags, robots, and the sitemap
generator are left alone.
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

from index_allowlist import allowlist_paths, comparison_pairs

DOMAIN = "https://aitoolsessentials.com"
BREADCRUMB_START = "<!-- AIT TOOL BREADCRUMB START -->"
BREADCRUMB_END = "<!-- AIT TOOL BREADCRUMB END -->"
COMPARE_START = "<!-- AIT TOOL COMPARE START -->"
COMPARE_END = "<!-- AIT TOOL COMPARE END -->"
_BREADCRUMB_BLOCK = re.compile(
    re.escape(BREADCRUMB_START) + r".*?" + re.escape(BREADCRUMB_END) + r"\n?",
    re.S,
)
_COMPARE_BLOCK = re.compile(
    re.escape(COMPARE_START) + r".*?" + re.escape(COMPARE_END) + r"\n?",
    re.S,
)
_MAIN = re.compile(r"<main\b[^>]*>", re.I)
_HERO = re.compile(r'<section class="review-hero\b[^"]*"[^>]*>.*?</section>', re.S)
_TITLE = re.compile(r"<title>(.*?)</title>", re.S | re.I)


def _names(tool: dict) -> tuple[str, str]:
    category = (tool.get("category") or "Tools").strip() or "Tools"
    name = (tool.get("name") or tool["slug"]).strip() or tool["slug"]
    return category, name


def match_keys(name: str, slug: str) -> set[str]:
    """Filename tokens that mean this product, including Otter.ai -> otter."""
    raw = re.sub(r"\s*\([^)]*\)", " ", name or "")
    key = re.sub(r"[^a-z0-9]+", "-", raw.lower()).strip("-")
    keys = {slug}
    if key:
        keys.add(key)
    shortened = set()
    for item in keys:
        if item.endswith("-ai") and len(item) > 4:
            shortened.add(item[:-3])
        if item.endswith("-fm") and len(item) > 4:
            shortened.add(item[:-3])
    keys |= shortened
    return {item for item in keys if len(item) >= 2}


def _tokens_match(stem: str, key: str) -> bool:
    tokens = stem.split("-")
    parts = key.split("-")
    if not parts or not parts[0]:
        return False
    width = len(parts)
    return any(tokens[i:i + width] == parts for i in range(len(tokens) - width + 1))


def tool_breadcrumb_schema(tool: dict, root: Path) -> dict | None:
    """Home > Category > Tool. None when the category page is not on disk."""
    category, name = _names(tool)
    if not (root / "categories" / category / "index.html").is_file():
        return None
    slug = tool["slug"]
    crumbs = [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{DOMAIN}/"},
        {
            "@type": "ListItem",
            "position": 2,
            "name": category,
            "item": f"{DOMAIN}/categories/{category}/",
        },
        {
            "@type": "ListItem",
            "position": 3,
            "name": name,
            "item": f"{DOMAIN}/tools/{slug}/",
        },
    ]
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": crumbs}


def _label(page_html: str, href: str) -> str:
    match = _TITLE.search(page_html)
    title = re.sub(r"\s+", " ", match.group(1)).strip() if match else Path(href).stem.replace("-", " ")
    title = re.sub(r"\s+(\||—|-)\s+AIToolsEssentials.*$", "", title)
    title = title.replace(" (moved)", "")
    head = title.split(":", 1)[0].strip()
    if re.search(r"\bvs\b", head, re.I) and len(head) >= 8:
        title = head
    title = title.replace("—", ", ").replace("–", ", ")
    title = title.replace(" Vs ", " vs ")
    return title or Path(href).stem.replace("-", " ")


def _candidate_pages(root: Path, tools: list[dict]) -> list[dict]:
    allowed = allowlist_paths(root)
    by_slug = {tool["slug"]: tool for tool in tools}
    pages = []
    for href in sorted(allowed):
        if href in {"/articles/", "/comparisons/"}:
            continue
        if not (
            (href.startswith("/articles/") and href.endswith(".html"))
            or (href.startswith("/comparisons/") and href.endswith(".html"))
        ):
            continue
        path = root / href.lstrip("/")
        if not path.is_file():
            continue
        page_html = path.read_text(encoding="utf-8", errors="ignore")
        if 'http-equiv="refresh"' in page_html:
            continue
        mentioned = {slug for slug in by_slug if f"tools/{slug}/" in page_html}
        stem = path.stem
        pages.append({
            "href": href,
            "stem": stem,
            "html": page_html,
            "mentioned": mentioned,
            "label": _label(page_html, href),
        })
    return pages


def _category_score(page: dict, category_slugs: set[str]) -> int:
    if page["href"] == "/comparisons/best-ai-tools.html":
        return 0
    same = page["mentioned"] & category_slugs
    if len(same) < 2:
        return 0
    if page["mentioned"] and len(same) / len(page["mentioned"]) < 0.5:
        return 0
    score = 20 + min(len(same), 6)
    if "-vs-" in page["stem"]:
        score += 15
    elif page["stem"].startswith("best-"):
        score += 8
    return score


def related_links(tool: dict, pages: list[dict], pair_hrefs: set[str], category_slugs: set[str]) -> list[tuple[str, str]]:
    """Up to three allowlisted comparison or article pages for this tool."""
    slug = tool["slug"]
    keys = match_keys(tool.get("name") or "", slug)
    scored: list[tuple[int, str, str]] = []
    for page in pages:
        score = 0
        if page["href"] in pair_hrefs:
            score = 100
        if any(_tokens_match(page["stem"], key) for key in keys):
            score = max(score, 90 if _tokens_match(page["stem"], slug) else 85)
        if f"tools/{slug}/" in page["html"]:
            score = max(score, 80)
        if score == 0:
            score = _category_score(page, category_slugs)
        if score:
            scored.append((score, page["href"], page["label"]))
    scored.sort(key=lambda row: (-row[0], row[1]))
    chosen: list[tuple[str, str]] = []
    seen: set[str] = set()
    for _score, href, label in scored:
        if href in seen:
            continue
        seen.add(href)
        chosen.append((href, label))
        if len(chosen) == 3:
            break
    return chosen


def _breadcrumb_html(tool: dict) -> str:
    category, name = _names(tool)
    cat_href = html.escape(f"/categories/{category}/", quote=True)
    return (
        f"{BREADCRUMB_START}\n"
        '<nav class="breadcrumbs" aria-label="Breadcrumb">'
        '<a href="/">Home</a> '
        '<span aria-hidden="true">&gt;</span> '
        f'<a href="{cat_href}">{html.escape(category)}</a> '
        '<span aria-hidden="true">&gt;</span> '
        f'<span aria-current="page">{html.escape(name)}</span>'
        "</nav>\n"
        f"{BREADCRUMB_END}\n"
    )


def _compare_html(links: list[tuple[str, str]]) -> str:
    if not links:
        return ""
    parts = ", ".join(
        f'<a href="{html.escape(href, quote=True)}">{html.escape(label)}</a>'
        for href, label in links
    )
    return (
        f"{COMPARE_START}\n"
        f'<p class="tool-compare">Compare: {parts}.</p>\n'
        f"{COMPARE_END}\n"
    )


def _place_breadcrumb(page_html: str, block: str) -> str:
    if BREADCRUMB_START in page_html:
        return _BREADCRUMB_BLOCK.sub(block, page_html, count=1)
    match = _MAIN.search(page_html)
    if not match:
        return page_html
    return page_html[:match.end()] + "\n" + block + page_html[match.end():]


def _place_compare(page_html: str, block: str) -> str:
    if COMPARE_START in page_html:
        if not block:
            return _COMPARE_BLOCK.sub("", page_html, count=1)
        return _COMPARE_BLOCK.sub(block, page_html, count=1)
    if not block:
        return page_html
    hero = _HERO.search(page_html)
    if hero:
        return page_html[:hero.end()] + "\n" + block + page_html[hero.end():]
    needle = f"{BREADCRUMB_END}\n"
    if needle in page_html:
        return page_html.replace(needle, needle + block, 1)
    return page_html


def apply(root: Path) -> str:
    tools = json.loads((root / "data" / "tools.json").read_text(encoding="utf-8"))
    by_category: dict[str, set[str]] = {}
    for tool in tools:
        by_category.setdefault(tool.get("category") or "", set()).add(tool["slug"])
    pages = _candidate_pages(root, tools)
    allowed = allowlist_paths(root)
    pair_by_slug: dict[str, set[str]] = {}
    for row in comparison_pairs(root):
        href = "/comparisons/" + row["file"]
        if href not in allowed:
            continue
        for slug in row.get("tools") or []:
            pair_by_slug.setdefault(slug, set()).add(href)

    changed = 0
    linked = 0
    for tool in tools:
        slug = tool["slug"]
        path = root / "tools" / slug / "index.html"
        if not path.is_file():
            continue
        page_html = path.read_text(encoding="utf-8", errors="ignore")
        if 'http-equiv="refresh"' in page_html:
            continue
        links = related_links(
            tool,
            pages,
            pair_by_slug.get(slug, set()),
            by_category.get(tool.get("category") or "", set()),
        )
        links = [(href, label) for href, label in links if href in allowed]
        updated = _place_breadcrumb(page_html, _breadcrumb_html(tool))
        updated = _place_compare(updated, _compare_html(links))
        if links:
            linked += 1
        if updated != page_html:
            path.write_text(updated, encoding="utf-8")
            changed += 1
    return f"updated {changed} tool pages; {linked} with a compare line"


if __name__ == "__main__":
    print(apply(Path(__file__).resolve().parents[1]))
