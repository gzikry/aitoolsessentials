#!/usr/bin/env python3
"""Load the index allowlist and comparison pairs the generators are allowed to emit."""
from __future__ import annotations

import json
from pathlib import Path
from urllib.parse import urlparse

DOMAIN = "https://aitoolsessentials.com"


def allowlist_urls(root: Path) -> list[str]:
    path = root / "data" / "index_allowlist.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    rows = data.get("urls") if isinstance(data, dict) else data
    urls = []
    for row in rows or []:
        if isinstance(row, str):
            urls.append(row.split("?", 1)[0])
        elif isinstance(row, dict) and row.get("url"):
            urls.append(str(row["url"]).split("?", 1)[0])
    return urls


def allowlist_paths(root: Path) -> set[str]:
    found = set()
    for url in allowlist_urls(root):
        path = urlparse(url).path or "/"
        found.add(path)
    return found


def is_indexed_path(root: Path, url_path: str) -> bool:
    path = url_path or "/"
    if not path.startswith("/"):
        path = "/" + path
    return path in allowlist_paths(root)


def comparison_pairs(root: Path) -> list[dict]:
    path = root / "data" / "comparison_allowlist.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    rows = data.get("pairs") if isinstance(data, dict) else data
    return list(rows or [])
