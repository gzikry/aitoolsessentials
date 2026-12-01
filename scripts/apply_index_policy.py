#!/usr/bin/env python3
"""Apply the index allowlist after the generators and affiliate wiring.

Allowlisted pages stay indexable and keep a self canonical. Every other public
HTML page gets noindex,follow and stays live for readers. Rows in
data/consolidate.tsv become the same meta-refresh stub the legacy redirects use.
"""
from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

from consolidate_duplicates import redirect_stub
from index_allowlist import allowlist_paths
from site_scope import is_public_rel

DOMAIN = "https://aitoolsessentials.com"
_ROBOTS_NOINDEX = re.compile(
    r"<meta\b[^>]*name=[\"']robots[\"'][^>]*content=[\"'][^\"']*noindex[^\"']*[\"'][^>]*>\s*",
    re.I,
)
_INDEX_HREF = re.compile(
    r"href=([\"'])(?:(?:\.\./|\./)*)/?(tools|articles|categories|advertise)/index\.html(#[^\"']*)?\1"
)


def page_url(rel: Path) -> str:
    if rel.name == "index.html":
        if str(rel.parent) == ".":
            return "/"
        return "/" + rel.parent.as_posix().strip("/") + "/"
    return "/" + rel.as_posix()


def clean_index_hrefs(html: str) -> str:
    def repl(match: re.Match) -> str:
        quote, section, frag = match.group(1), match.group(2), match.group(3) or ""
        return f"href={quote}/{section}/{frag}{quote}"

    return _INDEX_HREF.sub(repl, html)


def _has_noindex(html: str) -> bool:
    return _ROBOTS_NOINDEX.search(html) is not None


def _insert_noindex(html: str) -> str:
    tag = '<meta name="robots" content="noindex,follow">'
    match = re.search(r"<head[^>]*>", html, flags=re.I)
    if match:
        at = match.end()
        return html[:at] + tag + html[at:]
    return tag + html


def _strip_noindex(html: str) -> str:
    return _ROBOTS_NOINDEX.sub("", html)


def consolidation_rows(root: Path) -> list[tuple[str, str]]:
    path = root / "data" / "consolidate.tsv"
    rows = []
    with path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        for row in reader:
            source = urlparse_path(row["duplicate_url"])
            target = urlparse_path(row["canonical_target"]).lstrip("/")
            rel = source.lstrip("/")
            if rel.endswith("/"):
                rel = rel + "index.html"
            rows.append((rel, target))
    return rows


def urlparse_path(url: str) -> str:
    from urllib.parse import urlparse

    return urlparse(url).path or "/"


def _title_from_rel(rel: str) -> str:
    name = Path(rel).stem.replace("-", " ")
    return name[:1].upper() + name[1:] if name else "This page"


def _rewrite_stub_hrefs(html: str, stub_to_target: dict[str, str], page_url: str = "") -> str:
    """Point links at the kept URL instead of a consolidation stub."""
    for stub, target in stub_to_target.items():
        kept = "/" + target
        name = Path(stub).name
        html = html.replace(f"https://aitoolsessentials.com/{stub}", f"https://aitoolsessentials.com/{target}")
        html = html.replace(f'href="/{stub}"', f'href="{kept}"')
        html = html.replace(f"href='/{stub}'", f"href='{kept}'")
        html = html.replace(f'href="../{stub}"', f'href="{kept}"')
        html = html.replace(f'href="../../{stub}"', f'href="{kept}"')
        html = html.replace(f'href="{stub}"', f'href="{kept}"')
        html = html.replace(f'href="{name}"', f'href="{kept}"')
        html = html.replace(f'href="./{name}"', f'href="{kept}"')
    if page_url:
        html = re.sub(
            rf'<p[^>]*>\s*<a\b[^>]*href="{re.escape(page_url)}"[^>]*>.*?</a>\s*</p>',
            "",
            html,
            flags=re.I | re.S,
        )
    return html


def apply(root: Path) -> dict[str, int]:
    root = Path(root)
    allowed = allowlist_paths(root)
    stats = {"stubs": 0, "noindex": 0, "indexed": 0, "hrefs": 0}
    stub_rels = set()
    for rel, target in consolidation_rows(root):
        page = root / rel
        page.parent.mkdir(parents=True, exist_ok=True)
        stub = redirect_stub(_title_from_rel(rel), target)
        if not page.is_file() or page.read_text(encoding="utf-8") != stub:
            page.write_text(stub, encoding="utf-8")
            stats["stubs"] += 1
        stub_rels.add(rel)
    stub_to_target = {rel: target for rel, target in consolidation_rows(root)}

    for path in sorted(root.rglob("*.html")):
        rel = path.relative_to(root)
        if not is_public_rel(rel):
            continue
        rel_s = rel.as_posix()
        if rel_s in stub_rels:
            continue
        html = path.read_text(encoding="utf-8", errors="ignore")
        url = page_url(rel)
        updated = _rewrite_stub_hrefs(clean_index_hrefs(html), stub_to_target, url)
        if url in allowed:
            updated = _strip_noindex(updated)
            stats["indexed"] += 1
        elif not _has_noindex(updated):
            updated = _insert_noindex(updated)
            stats["noindex"] += 1
        if clean_index_hrefs(html) != html:
            stats["hrefs"] += 1
        if updated != html:
            path.write_text(updated, encoding="utf-8")
    return stats


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    print("Index policy:", apply(root))
    return 0


if __name__ == "__main__":
    sys.exit(main())
