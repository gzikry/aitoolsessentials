#!/usr/bin/env python3
"""Keep every published tool review on the index allowlist.

The allowlist in ``data/index_allowlist.json`` is a hand-curated keep list, so a
tool published after the list was last touched stayed ``noindex`` and out of
``sitemap.xml``. A review that nobody can index cannot earn a visitor. This step
adds a catalogue review URL whenever one is missing and never removes a row, so
the curated part of the list is preserved and publishing a tool is enough to make
its review indexable.
"""
from __future__ import annotations

import json
from pathlib import Path

DOMAIN = "https://aitoolsessentials.com"


def tool_urls(root: Path) -> list[str]:
    data = json.loads((root / "data" / "tools.json").read_text(encoding="utf-8"))
    return [f"{DOMAIN}/tools/{row['slug']}/" for row in data if row.get("slug")]


def sync(root: Path) -> dict[str, int]:
    root = Path(root)
    path = root / "data" / "index_allowlist.json"
    payload = json.loads(path.read_text(encoding="utf-8"))
    rows = payload["urls"] if isinstance(payload, dict) else payload
    known = {url.split("?", 1)[0] for url in rows if isinstance(url, str)}
    added = []
    for url in tool_urls(root):
        if url not in known:
            known.add(url)
            added.append(url)
    if added:
        # Existing curated rows keep their order; new review URLs are appended.
        rows.extend(sorted(added))
        payload["urls"] = rows
        path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return {"tool_reviews": len(tool_urls(root)), "added": len(added)}


def main() -> int:
    print("Index allowlist sync:", sync(Path(__file__).resolve().parents[1]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
