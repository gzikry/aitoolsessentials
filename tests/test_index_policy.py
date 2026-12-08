#!/usr/bin/env python3
"""Sitemap stays inside the allowlist, and allowlisted pages stay indexable."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from index_allowlist import allowlist_paths, allowlist_urls  # noqa: E402
from site_scope import is_public_rel  # noqa: E402

# The cap exists to stop generated comparison/effect pages flooding the index, not
# to hold back reviews. Every catalogue review is now allowlisted, so the ceiling
# tracks the catalogue plus the curated page set.
MAX_INDEXABLE = 340
REQUIRED = (
    "https://aitoolsessentials.com/founders/",
    "https://aitoolsessentials.com/sponsor/",
    "https://aitoolsessentials.com/submit-tool.html",
)


def _page_url(rel: Path) -> str:
    if rel.name == "index.html":
        if str(rel.parent) == ".":
            return "/"
        return "/" + rel.parent.as_posix().strip("/") + "/"
    return "/" + rel.as_posix()


def main() -> int:
    errors: list[str] = []
    allowed = allowlist_paths(ROOT)
    urls = set(allowlist_urls(ROOT))
    for url in REQUIRED:
        if url not in urls:
            errors.append(f"allowlist missing {url}")
    # Every published review must be indexable: a noindexed review cannot earn a
    # visitor, and the catalogue is the part of the site vendors link to.
    catalogue = json.loads((ROOT / "data" / "tools.json").read_text(encoding="utf-8"))
    for row in catalogue:
        url = f"https://aitoolsessentials.com/tools/{row['slug']}/"
        if url not in urls:
            errors.append(f"tool review is not allowlisted: {url}")
    sitemap = (ROOT / "sitemap.xml").read_text(encoding="utf-8")

    locs = re.findall(r"<loc>([^<]+)</loc>", sitemap)
    if len(locs) > MAX_INDEXABLE:
        errors.append(f"sitemap has {len(locs)} URLs, over {MAX_INDEXABLE}")
    for loc in locs:
        if loc not in urls:
            errors.append(f"sitemap URL is not allowlisted: {loc}")
    indexable = 0
    for path in sorted(ROOT.rglob("*.html")):
        rel = path.relative_to(ROOT)
        if not is_public_rel(rel) or path.name == "404.html":
            continue
        html = path.read_text(encoding="utf-8", errors="ignore")
        url = _page_url(rel)
        noindex = 'name="robots" content="noindex' in html or "name='robots' content='noindex" in html
        if url in allowed:
            if noindex:
                errors.append(f"allowlisted page is noindexed: {url}")
            if 'http-equiv="refresh"' in html:
                errors.append(f"allowlisted page is a redirect stub: {url}")
        if noindex or 'http-equiv="refresh"' in html:
            continue
        indexable += 1
        loc = "https://aitoolsessentials.com" + url
        if loc not in locs and url not in ("/404.html",):
            # encoded sitemap locs are compared after the legacy test; here the
            # raw path is enough when the URL has no reserved characters.
            if not any(urlparse(item).path == url for item in locs):
                errors.append(f"indexable page missing from sitemap: {url}")
    if indexable > MAX_INDEXABLE:
        errors.append(f"{indexable} indexable pages, over {MAX_INDEXABLE}")
    home = (ROOT / "index.html").read_text(encoding="utf-8")
    footer = home
    for needle in ("/founders/", "/sponsor/", "/submit-tool.html", "/faq.html", "/contact.html"):
        if needle not in footer:
            errors.append(f"homepage/footer missing {needle}")
    if errors:
        print("index policy failed:")
        for err in errors:
            print("-", err)
        return 1
    print(f"index policy ok: sitemap {len(locs)}, indexable {indexable}, allowlist {len(urls)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
