#!/usr/bin/env python3
"""Assemble the public GitHub Pages tree.

The repository root contains admin drafts, marketing scrapes, generators, and
internal JSON. Pages should publish only the site a reader can open. Front-end
JSON that pages fetch (the search index) is copied. Everything else under
data/, plus admin, marketing, templates, scripts, tests, docs, and Python or
Markdown sources, stays out of the artifact.
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

EXCLUDE_DIRS = frozenset({
    "admin",
    "marketing",
    "templates",
    "scripts",
    "tests",
    "docs",
    "content_briefs",
    "audit_reports",
    "workers",
    "site",
    "__pycache__",
    ".git",
    ".github",
    ".hermes",
})
PUBLIC_DATA = frozenset({"search_index.json"})
EXCLUDE_SUFFIXES = frozenset({".py", ".md", ".pyc"})


def _skip_dir(name: str) -> bool:
    if name in EXCLUDE_DIRS:
        return True
    if name.startswith(".") and name != ".well-known":
        return True
    return False


def should_publish(rel: Path) -> bool:
    name = rel.name
    if name.startswith(".") and name != ".nojekyll":
        return False
    if rel.suffix.lower() in EXCLUDE_SUFFIXES:
        return False
    if rel.parts and rel.parts[0] == "data" and name not in PUBLIC_DATA:
        return False
    return True


def build(root: Path, dest: Path) -> int:
    root = root.resolve()
    dest = dest.resolve()
    if dest == root:
        raise SystemExit("refusing to build the site on top of the repository")
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True)
    inside = dest.is_relative_to(root)
    copied = 0
    for dirpath, dirnames, filenames in os_walk(root):
        rel_dir = dirpath.relative_to(root)
        if any(_skip_dir(part) for part in rel_dir.parts):
            dirnames[:] = []
            continue
        kept = []
        for name in dirnames:
            if _skip_dir(name):
                continue
            child = (dirpath / name).resolve()
            if inside and (child == dest or dest.is_relative_to(child)):
                continue
            kept.append(name)
        dirnames[:] = kept
        for name in filenames:
            rel = rel_dir / name
            if not should_publish(rel):
                continue
            target = dest / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(dirpath / name, target)
            copied += 1
    nojekyll = dest / ".nojekyll"
    if not nojekyll.exists():
        nojekyll.write_text("")
        copied += 1
    return copied


def os_walk(root: Path):
    import os
    for dirpath, dirnames, filenames in os.walk(root):
        yield Path(dirpath), dirnames, filenames


def main(argv: list[str]) -> int:
    root = Path(__file__).resolve().parents[1]
    dest = Path(argv[1]) if len(argv) > 1 else root / "site"
    if not dest.is_absolute():
        dest = root / dest
    count = build(root, dest)
    print(f"Assembled {count} files into {dest}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
