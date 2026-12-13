#!/usr/bin/env python3
"""Add durable structured data enhancements to AIToolsEssentials pages.

Idempotent post-generation pass:
- BreadcrumbList schema for public HTML pages.
- ItemList schema for discovery/growth hubs that list tools.
- SoftwareApplication schema for tool reviews when the page does not already
  have one. Review / AggregateRating is omitted unless a hands-on result is
  published — editorial scores are not Google Review snippets.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from site_scope import is_working_rel

ROOT = Path(__file__).resolve().parents[1]
DOMAIN = 'https://aitoolsessentials.com'
MARKER_START = '<!-- AIT STRUCTURED DATA START -->'
MARKER_END = '<!-- AIT STRUCTURED DATA END -->'

# Only these statuses mean a retained hands-on test log exists and may be marked up.
HANDS_ON_PUBLISHED = frozenset({
    'published',
    'hands_on_published',
    'tested',
    'hands_on_tested',
})


def is_hands_on_published(tool: dict) -> bool:
    return str(tool.get('hands_on_status') or '').strip().lower() in HANDS_ON_PUBLISHED


def valid_rating_value(tool: dict) -> float | None:
    """Return a 0-exclusive..5 rating, or None when missing/invalid.

    A missing rating must not default to 4 or 0 — Google rejects ratingValue 0,
    and inventing a score pretends we tested a product we have not tested.
    """
    raw = tool.get('rating')
    try:
        value = float(raw)
    except (TypeError, ValueError):
        return None
    if value <= 0 or value > 5:
        return None
    return value


def page_has_schema_type(html: str, schema_type: str) -> bool:
    return (
        f'"@type": "{schema_type}"' in html
        or f'"@type":"{schema_type}"' in html
    )


def load_tools():
    tools = json.loads((ROOT / 'data/tools.json').read_text())
    return tools, {t['slug']: t for t in tools}


def public_pages():
    for p in ROOT.rglob('*.html'):
        rel = p.relative_to(ROOT)
        if 'admin' in rel.parts or 'go' in rel.parts:
            continue
        if is_working_rel(rel):
            continue
        yield p


def url_for_rel(rel: Path) -> str:
    if rel.name == 'index.html':
        if len(rel.parts) == 1:
            return f'{DOMAIN}/'
        return f'{DOMAIN}/' + '/'.join(rel.parts[:-1]) + '/'
    return f'{DOMAIN}/' + '/'.join(rel.parts)


def title_from_file(html: str, rel: Path) -> str:
    """A short, human label for a breadcrumb crumb.

    Prefer <title> over <h1>: several pages use an <h1> as a marketing line
    ("Paying twice for AI tools? Find out in two minutes."), which reads as nonsense
    inside a breadcrumb trail. The <title> is already the page's short name.
    """
    m = re.search(r'<title>(.*?)</title>', html, re.S | re.I)
    if m:
        title = re.sub(r'\s*[—|].*$', '', m.group(1)).strip()
        if title:
            return title
    m = re.search(r'<h1[^>]*>(.*?)</h1>', html, re.S | re.I)
    if m:
        return re.sub(r'<.*?>', '', m.group(1)).strip()
    stem = rel.stem if rel.name != 'index.html' else (rel.parts[-2] if len(rel.parts) > 1 else 'Home')
    return stem.replace('-', ' ').title()


def _dir_has_index(path_accum: list) -> bool:
    """True when the directory exists and serves an index.html (GitHub Pages 403s otherwise)."""
    d = ROOT / Path(*path_accum)
    return d.is_dir() and (d / 'index.html').exists()


def breadcrumb_schema(rel: Path, html: str, by_slug: dict | None = None):
    if rel.name == 'index.html' and len(rel.parts) == 1:
        return None
    if by_slug and len(rel.parts) == 3 and rel.parts[0] == 'tools' and rel.parts[2] == 'index.html':
        tool = by_slug.get(rel.parts[1])
        if tool:
            from generate_tool_compare import tool_breadcrumb_schema
            schema = tool_breadcrumb_schema(tool, ROOT)
            if schema:
                return schema
    crumbs = [{"@type": "ListItem", "position": 1, "name": "Home", "item": f"{DOMAIN}/"}]
    parts = list(rel.parts)
    is_index = parts[-1] == 'index.html'
    if is_index:
        parts = parts[:-1]
    path_accum = []
    for part in parts:
        is_leaf = part == parts[-1]
        if part in ('tools', 'categories', 'articles', 'comparisons', 'legal', 'services', 'benchmarks', 'research', 'community', 'alternatives'):
            name = {
                'tools': 'Tools', 'categories': 'Categories', 'articles': 'Guides', 'comparisons': 'Comparisons',
                'legal': 'Legal', 'services': 'Services', 'benchmarks': 'Benchmarks', 'research': 'Research',
                'community': 'Community', 'alternatives': 'Alternatives'
            }.get(part, part.title())
        else:
            name = title_from_file(html, rel) if is_leaf else part.replace('-', ' ').replace('%20', ' ').title()
        path_accum.append(part)
        item = f"{DOMAIN}/" + '/'.join(path_accum)
        # GitHub Pages serves neither extensionless URLs (/stack-audit 404s while
        # /stack-audit.html is 200) nor a directory without an index.html (403). Every
        # crumb below resolves: a leaf links the file as served, a directory links only
        # when it has an index.html, and an unresolvable intermediate is dropped.
        if is_index or not is_leaf:
            if not _dir_has_index(path_accum):
                continue
            item += '/'
        elif not part.endswith('.html') and _dir_has_index(path_accum):
            item += '/'
        crumbs.append({"@type": "ListItem", "position": len(crumbs) + 1, "name": name, "item": item})
    for i, c in enumerate(crumbs, start=1):
        c['position'] = i
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": crumbs}


def itemlist_for_page(rel: Path, tools: list, by_slug: dict):
    rel_s = str(rel)
    if rel_s == 'tools/index.html':
        items = tools
        name = 'AI Tools Directory'
    elif rel_s == 'free-ai-tools.html':
        items = [t for t in tools if 'free' in t.get('price', '').lower()]
        name = 'Best Free AI Tools'
    elif rel_s == 'tool-finder.html':
        items = sorted(tools, key=lambda t: float(t.get('rating', 0) or 0), reverse=True)[:20]
        name = 'AI Tool Finder Recommendations'
    elif rel_s == 'alternatives/index.html':
        slugs = ['claude','gemini','perplexity','grok','deepseek','meta-ai','copy-ai','chatgpt','grammarly','make','n8n','airtable-ai','leonardo-ai','adobe-firefly','canva-ai','descript','allvideoai','heygen','synthesia']
        items = [by_slug[s] for s in slugs if s in by_slug]
        name = 'AI Tool Alternatives'
    else:
        return None
    return {
        "@context": "https://schema.org",
        "@type": "ItemList",
        "name": name,
        "numberOfItems": len(items),
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "url": f"{DOMAIN}/tools/{t['slug']}/", "name": t['name']}
            for i, t in enumerate(items)
        ]
    }


def software_schema_for_tool(tool: dict) -> dict[str, Any]:
    """Honest SoftwareApplication markup. No Review/AggregateRating unless tested.

    Google Search Console flags Review snippets when a page emits both a
    standalone Review and a SoftwareApplication AggregateRating (two items),
    or when ratingValue is 0 / ratingCount is a fake 1-review aggregate.
    """
    schema: dict[str, Any] = {
        "@context": "https://schema.org",
        "@type": "SoftwareApplication",
        "name": tool.get('name'),
        "applicationCategory": tool.get('category'),
        "description": tool.get('summary'),
        "url": f"{DOMAIN}/tools/{tool['slug']}/",
        "offers": {
            "@type": "Offer",
            "price": "0",
            "priceCurrency": "USD",
            "description": tool.get('price', 'See official pricing'),
        },
        "publisher": {"@type": "Organization", "name": "AIToolsEssentials", "url": f"{DOMAIN}/"},
    }
    official = tool.get('official')
    if official:
        schema['sameAs'] = official
    rating = valid_rating_value(tool)
    # A single editorial score is not an aggregate of reviews. Nest one critic
    # Review only after a hands-on result is published — never alongside
    # AggregateRating, and never with a Person author on public pages.
    if is_hands_on_published(tool) and rating is not None:
        schema['review'] = {
            "@type": "Review",
            "author": {"@type": "Organization", "name": "AIToolsEssentials", "url": f"{DOMAIN}/"},
            "reviewRating": {
                "@type": "Rating",
                "ratingValue": str(rating),
                "bestRating": "5",
                "worstRating": "1",
            },
            "reviewBody": tool.get('summary') or '',
        }
    return schema


def inject(p: Path, schemas: list[dict[str, Any] | None]) -> bool:
    h = p.read_text()
    orig = h
    # Remove only our previous block, not the whitespace/newline before it.
    # Earlier this used leading/trailing \s*, which consumed the preceding newline
    # and caused daily_content_update.py to dirty dozens of generated files with
    # `<meta...><!-- AIT STRUCTURED DATA START -->` formatting.
    h = re.sub(r'<!-- AIT STRUCTURED DATA START -->.*?<!-- AIT STRUCTURED DATA END -->\s*', '', h, flags=re.S)
    schemas = [s for s in schemas if s]
    if schemas:
        block = MARKER_START + '\n' + '\n'.join(
            '<script type="application/ld+json">' + json.dumps(s, ensure_ascii=False, separators=(',', ':')) + '</script>'
            for s in schemas
        ) + '\n' + MARKER_END + '\n'
        h = re.sub(r'\s*</head>', '\n' + block + '</head>', h, count=1)
    if h != orig:
        p.write_text(h)
        return True
    return False


def main():
    tools, by_slug = load_tools()
    changed = 0
    for p in public_pages():
        rel = p.relative_to(ROOT)
        html = p.read_text()
        schemas = [breadcrumb_schema(rel, html, by_slug), itemlist_for_page(rel, tools, by_slug)]
        if len(rel.parts) == 3 and rel.parts[0] == 'tools' and rel.parts[2] == 'index.html':
            slug = rel.parts[1]
            # Ignore the AIT block we are about to replace. Only skip if
            # generate_reviews.py already emitted SoftwareApplication outside it.
            html_without_ait = re.sub(
                r'<!-- AIT STRUCTURED DATA START -->.*?<!-- AIT STRUCTURED DATA END -->\s*',
                '',
                html,
                flags=re.S,
            )
            if slug in by_slug and not page_has_schema_type(html_without_ait, 'SoftwareApplication'):
                schemas.append(software_schema_for_tool(by_slug[slug]))
        if inject(p, schemas):
            changed += 1
    print(f'Structured data enhanced on {changed} pages')


if __name__ == '__main__':
    main()
