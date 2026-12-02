#!/usr/bin/env python3
"""Guards for honest sitemap dates, IndexNow scope, and the Pages artifact."""
from __future__ import annotations

import json
import re
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from build_pages_site import build, should_publish
from freshness import (
    changed_allowlisted_urls,
    strip_stamps,
    url_to_repo_path,
)

ROOT = Path(__file__).resolve().parents[1]


def test_stabilize_puts_stamp_only_edits_back() -> None:
    import subprocess
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp)
        subprocess.check_call(["git", "init", "-b", "main"], cwd=repo, stdout=subprocess.DEVNULL)
        subprocess.check_call(["git", "config", "user.email", "test@example.com"], cwd=repo)
        subprocess.check_call(["git", "config", "user.name", "Test"], cwd=repo)
        page = repo / "index.html"
        page.write_text(
            '<p class="last-updated">Updated 2026-11-01</p>\n'
            '<p>Last checked 2026-10-02</p>\n'
            '{"dateModified":"2026-11-01","built":"2026-11-01"}\n',
            encoding="utf-8",
        )
        subprocess.check_call(["git", "add", "index.html"], cwd=repo)
        subprocess.check_call(["git", "commit", "-m", "add page"], cwd=repo, stdout=subprocess.DEVNULL)
        page.write_text(
            '<p class="last-updated">Updated 2026-12-02</p>\n'
            '<p>Last checked 2026-10-02</p>\n'
            '{"dateModified":"2026-12-02","built":"2026-12-02"}\n',
            encoding="utf-8",
        )
        from freshness import stabilize_freshness
        restored = stabilize_freshness(repo)
        if restored != 1:
            raise AssertionError(f"expected to restore 1 file, got {restored}")
        if "2026-12-02" in page.read_text(encoding="utf-8"):
            raise AssertionError("stamp-only edit survived")
        if "2026-10-02" not in page.read_text(encoding="utf-8"):
            raise AssertionError("checked date was lost")
        page.write_text(
            '<p class="last-updated">Updated 2026-12-02</p>\n'
            '<p>Last checked 2026-12-02 and the price changed</p>\n'
            '{"dateModified":"2026-12-02","built":"2026-12-02"}\n',
            encoding="utf-8",
        )
        if stabilize_freshness(repo) != 0:
            raise AssertionError("a real edit was reverted")
        if "price changed" not in page.read_text(encoding="utf-8"):
            raise AssertionError("real edit missing")


def test_stamp_strip_ignores_checked_dates() -> None:
    text = (
        '<p class="last-updated">Editorial review · Updated 2026-12-01 · checked</p>'
        '<span>Last checked 2026-11-19</span>'
        '{"dateModified":"2026-12-01","built": "2026-12-01"}'
    )
    blanked = strip_stamps(text)
    if "2026-12-01" in blanked:
        raise AssertionError(blanked)
    if "2026-11-19" not in blanked:
        raise AssertionError("a checked date is content, not a freshness stamp")


def test_url_paths() -> None:
    if url_to_repo_path("/") != "index.html":
        raise AssertionError("homepage")
    if url_to_repo_path("/tools/fireflies/") != "tools/fireflies/index.html":
        raise AssertionError("tool")
    if url_to_repo_path("/faq.html") != "faq.html":
        raise AssertionError("file")


def test_indexnow_needs_an_allowlist_and_a_date_change() -> None:
    before = "<url><loc>https://aitoolsessentials.com/tools/fireflies/</loc><lastmod>2026-11-01</lastmod></url>"
    after = "<url><loc>https://aitoolsessentials.com/tools/fireflies/</loc><lastmod>2026-12-01</lastmod></url>"
    if changed_allowlisted_urls(before, after, None):
        raise AssertionError("missing allowlist must not ping")
    if changed_allowlisted_urls(before, after, set()):
        raise AssertionError("empty allowlist must not ping")
    allowed = {"https://aitoolsessentials.com/tools/fireflies/"}
    got = changed_allowlisted_urls(before, after, allowed)
    if got != ["https://aitoolsessentials.com/tools/fireflies/"]:
        raise AssertionError(got)
    same = changed_allowlisted_urls(after, after, allowed)
    if same:
        raise AssertionError(same)
    other = {"https://aitoolsessentials.com/founders/"}
    if changed_allowlisted_urls(before, after, other):
        raise AssertionError("a changed URL outside the allowlist must not ping")


def test_sitemap_lastmod_is_not_a_daily_stamp() -> None:
    xml = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    if "<changefreq>" in xml or "<priority>" in xml:
        raise AssertionError("sitemap still publishes changefreq or priority")
    pairs = re.findall(r"<loc>([^<]+)</loc>\s*<lastmod>([^<]+)</lastmod>", xml)
    if len(pairs) < 100:
        raise AssertionError(f"sitemap too small: {len(pairs)}")
    dates = {last for _loc, last in pairs}
    if len(dates) < 2:
        raise AssertionError("every sitemap URL carries the same lastmod")
    store = json.loads((ROOT / "data" / "page_lastmod.json").read_text(encoding="utf-8"))
    home = store["dates"].get("index.html")
    home_loc = [last for loc, last in pairs if loc == "https://aitoolsessentials.com/"]
    if not home or home_loc != [home]:
        raise AssertionError(f"homepage lastmod {home_loc} != store {home}")
    for loc, last in pairs:
        path = urlparse_path(loc)
        rel = url_to_repo_path(path)
        recorded = store["dates"].get(rel)
        if recorded != last:
            raise AssertionError(f"{loc} lastmod {last} != store {recorded}")


def urlparse_path(loc: str) -> str:
    from urllib.parse import urlparse
    return urlparse(loc).path


def test_robots_hides_internal_paths_and_the_feed_sitemap() -> None:
    robots = (ROOT / "robots.txt").read_text(encoding="utf-8")
    for line in (
        "Disallow: /marketing/",
        "Disallow: /templates/",
        "Disallow: /scripts/",
        "Disallow: /data/",
        "Sitemap: https://aitoolsessentials.com/sitemap.xml",
    ):
        if line not in robots:
            raise AssertionError(f"robots.txt missing {line}")
    if "Sitemap: https://aitoolsessentials.com/feed.xml" in robots:
        raise AssertionError("robots.txt still lists the RSS feed as a sitemap")


def test_admin_pages_are_noindex() -> None:
    pages = list((ROOT / "admin").rglob("*.html"))
    if len(pages) < 1:
        raise AssertionError("expected admin HTML to remain in the repo")
    for path in pages:
        html = path.read_text(encoding="utf-8", errors="ignore").lower()
        if 'content="noindex' not in html and "content='noindex" not in html:
            raise AssertionError(f"{path.relative_to(ROOT)} is still indexable")


def test_haro_scrapes_are_noindex() -> None:
    pages = list((ROOT / "marketing" / "haro-outreach").glob("*.html"))
    if len(pages) < 1:
        raise AssertionError("expected the haro scrapes to still be in the repo")
    for path in pages:
        html = path.read_text(encoding="utf-8", errors="ignore").lower()
        if 'content="noindex' not in html and "content='noindex" not in html:
            raise AssertionError(f"{path.name} is still indexable")
        if "index, follow" in html or "index,follow" in html:
            raise AssertionError(f"{path.name} still says index, follow")


def test_pages_artifact_omits_internal_files() -> None:
    if should_publish(Path("data/tools.json")):
        raise AssertionError("tools.json is internal")
    if should_publish(Path("scripts/daily_content_update.py")):
        raise AssertionError("scripts are internal")
    if not should_publish(Path("data/search_index.json")):
        raise AssertionError("search index is fetched by the site")
    if not should_publish(Path("research/ai-tool-pricing-2026.html")):
        raise AssertionError("the pricing research page is public")
    with tempfile.TemporaryDirectory() as tmp:
        dest = Path(tmp) / "site"
        build(ROOT, dest)
        for banned in (
            "admin",
            "marketing",
            "templates",
            "scripts",
            "tests",
            "docs",
            "workers",
            "data/tools.json",
            "data/affiliate_programs.json",
            "README.md",
        ):
            if (dest / banned).exists():
                raise AssertionError(f"artifact contains {banned}")
        for required in (
            "index.html",
            "data/search_index.json",
            "research/ai-tool-pricing-2026.html",
            "robots.txt",
            "sitemap.xml",
            "CNAME",
            ".nojekyll",
            ".well-known/security.txt",
            "css/styles.css",
            "js/search-core.js",
        ):
            if not (dest / required).is_file():
                raise AssertionError(f"artifact missing {required}")
        py = list(dest.rglob("*.py"))
        md = list(dest.rglob("*.md"))
        if py or md:
            raise AssertionError(f"artifact has sources: {py[:3]} {md[:3]}")


def main() -> int:
    test_stabilize_puts_stamp_only_edits_back()
    test_stamp_strip_ignores_checked_dates()
    test_url_paths()
    test_indexnow_needs_an_allowlist_and_a_date_change()
    test_sitemap_lastmod_is_not_a_daily_stamp()
    test_robots_hides_internal_paths_and_the_feed_sitemap()
    test_admin_pages_are_noindex()
    test_haro_scrapes_are_noindex()
    test_pages_artifact_omits_internal_files()
    print("freshness ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
