#!/usr/bin/env python3
"""Honest freshness signals for the public site.

Sitemap ``<lastmod>`` is the date of the last substantive edit, stored in
``data/page_lastmod.json``. That store is seeded from git, skipping commits
titled "Daily generated maintenance", and a date moves forward only when the
page text changes. Visible "Updated" stamps and ``dateModified`` are put back
when a generator run rewrote nothing else.

IndexNow is told about allowlisted URLs whose lastmod moved in this run.
Without ``data/index_allowlist.json`` it sends nothing.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
from datetime import datetime
from pathlib import Path
from urllib.parse import unquote, urlparse

DOMAIN = "https://aitoolsessentials.com"
STORE_NAME = "data/page_lastmod.json"
MAINTENANCE_PREFIX = "Daily generated maintenance"
SKIP_STABILIZE = {
    "sitemap.xml",
    STORE_NAME,
}

_UPDATED = re.compile(r"(?i)(updated )\d{4}-\d{2}-\d{2}")
_JSON_DATE = re.compile(
    r'("(?:dateModified|last_generated|built|generated_at)"\s*:\s*")\d{4}-\d{2}-\d{2}'
)
_GENERATED = re.compile(r"(Generated )\d{4}-\d{2}-\d{2}")
_PUBDATE = re.compile(
    r"(<pubDate>)\d{4}-\d{2}-\d{2}( \d{2}:\d{2}:\d{2} [+-]\d{4}</pubDate>)"
)
_ASSET_HASH = re.compile(r"\?v=[0-9a-fA-F]+")
_SITEMAP_PAIR = re.compile(r"<loc>([^<]+)</loc>\s*<lastmod>([^<]+)</lastmod>")


def today() -> str:
    return datetime.today().strftime("%Y-%m-%d")


def strip_stamps(text: str) -> str:
    """Blank freshness stamps so a date-only rewrite compares equal."""
    from analytics_tag import strip_ga_tag

    text = strip_ga_tag(text)
    text = _UPDATED.sub(r"\1DATE", text)
    text = _JSON_DATE.sub(r"\1DATE", text)
    text = _GENERATED.sub(r"\1DATE", text)
    text = _PUBDATE.sub(r"\1DATE\2", text)
    text = _ASSET_HASH.sub("?v=HASH", text)
    return text


def fingerprint(text: str) -> str:
    return hashlib.sha256(strip_stamps(text).encode("utf-8")).hexdigest()[:20]


def url_to_repo_path(url_path: str) -> str:
    path = unquote(url_path.split("?", 1)[0].split("#", 1)[0])
    if not path.startswith("/"):
        path = "/" + path
    if path == "/":
        return "index.html"
    if path.endswith("/"):
        return path.strip("/") + "/index.html"
    return path.strip("/")


def git_content_dates(root: Path) -> dict[str, str]:
    """Newest non-maintenance commit date per path.

    A path that only appears in daily maintenance commits keeps the oldest of
    those commits, which is when the file was added.
    """
    try:
        result = subprocess.run(
            ["git", "log", "--pretty=format:AITCOMMIT%x09%as%x09%s", "--name-only"],
            cwd=root,
            capture_output=True,
            text=True,
            timeout=180,
        )
    except (OSError, subprocess.TimeoutExpired):
        return {}
    if result.returncode != 0:
        return {}
    newest_real: dict[str, str] = {}
    oldest: dict[str, str] = {}
    date = ""
    maintenance = False
    for line in result.stdout.splitlines():
        if line.startswith("AITCOMMIT\t"):
            parts = line.split("\t", 2)
            date = parts[1] if len(parts) > 1 else ""
            subject = parts[2] if len(parts) > 2 else ""
            maintenance = subject.startswith(MAINTENANCE_PREFIX)
            continue
        if not line.strip() or not date:
            continue
        oldest[line] = date
        if not maintenance and line not in newest_real:
            newest_real[line] = date
    return {path: newest_real.get(path) or oldest[path] for path in oldest}


def _public_html(root: Path) -> list[Path]:
    from site_scope import is_public_rel

    found = []
    for path in sorted(root.rglob("*.html")):
        rel = path.relative_to(root)
        if not is_public_rel(rel):
            continue
        found.append(path)
    return found


def load_store(root: Path) -> dict:
    path = root / STORE_NAME
    if not path.is_file():
        return {"version": 1, "dates": {}, "hashes": {}}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {"version": 1, "dates": {}, "hashes": {}}
    data.setdefault("dates", {})
    data.setdefault("hashes", {})
    return data


def save_store(root: Path, store: dict) -> None:
    path = root / STORE_NAME
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "version": 1,
        "dates": dict(sorted(store.get("dates", {}).items())),
        "hashes": dict(sorted(store.get("hashes", {}).items())),
    }
    text = json.dumps(payload, indent=2) + "\n"
    if path.is_file() and path.read_text(encoding="utf-8") == text:
        return
    path.write_text(text, encoding="utf-8")


def _git_diff_names(root: Path) -> set[str]:
    try:
        out = subprocess.check_output(
            ["git", "diff", "--name-only", "-z", "HEAD"],
            cwd=root,
        )
    except (OSError, subprocess.CalledProcessError):
        return set()
    return {name for name in out.decode().split("\0") if name}


def _head_bytes(root: Path, rel: str) -> bytes | None:
    try:
        result = subprocess.run(
            ["git", "show", f"HEAD:{rel}"],
            cwd=root,
            capture_output=True,
            timeout=30,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    if result.returncode != 0:
        return None
    return result.stdout


def stabilize_freshness(root: Path) -> int:
    """Put date-only generator rewrites back to the committed bytes."""
    restored = 0
    for name in sorted(_git_diff_names(root)):
        if name in SKIP_STABILIZE or name.startswith("content_briefs/"):
            continue
        if not name.endswith((".html", ".json", ".xml", ".txt")):
            continue
        path = root / name
        if not path.is_file():
            continue
        old = _head_bytes(root, name)
        if old is None:
            continue
        try:
            new = path.read_bytes()
        except OSError:
            continue
        if old == new:
            continue
        try:
            old_t = old.decode("utf-8")
            new_t = new.decode("utf-8")
        except UnicodeDecodeError:
            continue
        if strip_stamps(old_t) == strip_stamps(new_t):
            path.write_bytes(old)
            restored += 1
    return restored


def sync_lastmod_store(root: Path) -> dict[str, str]:
    """Record a new lastmod only when stripped page text changed.

    Call this after ``stabilize_freshness`` so a stamp-only rewrite is not
    treated as an edit. The first time a page is recorded, the date is the
    git content date when the working file still matches HEAD.
    """
    store = load_store(root)
    dates: dict[str, str] = dict(store["dates"])
    hashes: dict[str, str] = dict(store["hashes"])
    dirty = _git_diff_names(root)
    git_dates: dict[str, str] | None = None
    seen: set[str] = set()
    for path in _public_html(root):
        rel = path.relative_to(root).as_posix()
        seen.add(rel)
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        fp = fingerprint(text)
        if hashes.get(rel) == fp and rel in dates:
            continue
        if rel not in hashes and rel not in dirty:
            if git_dates is None:
                git_dates = git_content_dates(root)
            dates[rel] = git_dates.get(rel) or today()
        else:
            dates[rel] = today()
        hashes[rel] = fp
    for rel in list(dates):
        if rel not in seen:
            dates.pop(rel, None)
            hashes.pop(rel, None)
    store["dates"] = dates
    store["hashes"] = hashes
    save_store(root, store)
    return dates


def lastmod_map(root: Path) -> dict[str, str]:
    store = load_store(root)
    return dict(store.get("dates") or {})


def sitemap_lastmods(xml: str) -> dict[str, str]:
    return {loc: last for loc, last in _SITEMAP_PAIR.findall(xml)}


def allowlist_urls(root: Path) -> set[str] | None:
    path = root / "data" / "index_allowlist.json"
    if not path.is_file():
        return None
    data = json.loads(path.read_text(encoding="utf-8"))
    rows = data.get("urls") if isinstance(data, dict) else data
    urls = set()
    for row in rows or []:
        if isinstance(row, str):
            urls.add(row.split("?", 1)[0])
        elif isinstance(row, dict) and row.get("url"):
            urls.add(str(row["url"]).split("?", 1)[0])
    return urls


def changed_allowlisted_urls(before_xml: str, after_xml: str, allowed: set[str] | None) -> list[str]:
    if not allowed:
        return []
    before = sitemap_lastmods(before_xml)
    after = sitemap_lastmods(after_xml)
    changed = [
        loc
        for loc, last in after.items()
        if before.get(loc) != last and loc in allowed
    ]
    return sorted(changed)


def _head_sitemap(root: Path) -> str:
    raw = _head_bytes(root, "sitemap.xml")
    if raw is None:
        return ""
    return raw.decode("utf-8", "replace")


def ping_changed_allowlist(root: Path, before_xml: str, after_xml: str) -> int:
    """POST IndexNow for allowlisted URLs whose lastmod changed.

    Returns how many URLs were eligible. Skips the network in CI unless
    ``AIT_INDEXNOW=1``, and skips entirely when the allowlist is absent.
    """
    urls = changed_allowlisted_urls(before_xml, after_xml, allowlist_urls(root))
    if not urls:
        print("IndexNow skipped: no changed allowlisted URLs")
        return 0
    if os.environ.get("GITHUB_ACTIONS") == "true" and os.environ.get("AIT_INDEXNOW") != "1":
        print(f"IndexNow skipped in CI ({len(urls)} changed allowlisted URLs)")
        return len(urls)
    try:
        key = json.loads((root / "data" / "integrations.json").read_text(encoding="utf-8"))["bing"]["indexnow_key"]
        host = urlparse(DOMAIN).netloc
        body = json.dumps({"host": host, "key": key, "urlList": urls[:10000]})
        result = subprocess.run(
            [
                "curl", "-sS", "-o", "/dev/null", "-w", "%{http_code}",
                "-X", "POST", "https://api.indexnow.org/indexnow",
                "-H", "Content-Type: application/json; charset=utf-8",
                "-d", body,
            ],
            capture_output=True,
            text=True,
            timeout=60,
        )
        print(f"IndexNow ping: {result.stdout.strip()} ({len(urls)} URLs)")
    except Exception:
        print("IndexNow ping skipped")
    return len(urls)


def read_sitemap_before_refresh(root: Path) -> str:
    return _head_sitemap(root)
