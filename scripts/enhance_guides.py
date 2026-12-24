#!/usr/bin/env python3
"""Add transparent evidence/test-status panels to primary buyer guides."""
import json, re
from pathlib import Path

from generate_audience_guides import (
    ASSISTANTS_DEPTH, SEARCH_DEPTH, REALESTATE_DEPTH,
    PODCAST_DEPTH, FREELANCER_DEPTH, APPBUILDER_DEPTH, IMAGE_DEPTH,
)

# page -> depth block. Injected as a marker-delimited section so reruns replace it
# rather than duplicating it.
PAGE_DEPTH = {
    'best-ai-assistants.html': ASSISTANTS_DEPTH,
    'best-ai-search-engines.html': SEARCH_DEPTH,
    'best-ai-tools-for-real-estate-agents.html': REALESTATE_DEPTH,
    'best-ai-tools-for-podcast-shows.html': PODCAST_DEPTH,
    'best-ai-tools-for-freelancers.html': FREELANCER_DEPTH,
    'best-ai-app-builders.html': APPBUILDER_DEPTH,
    'best-ai-image-tools.html': IMAGE_DEPTH,
}

GUIDES = {
 'best-ai-assistants.html':'General AI Assistant',
 'best-ai-coding-tools.html':'Development',
 'best-ai-automation-tools.html':'Automation',
 'best-ai-image-tools.html':'Creative',
 'best-ai-video-tools.html':'Video',
 'best-ai-voice-tools.html':'Audio',
 'best-ai-research-tools.html':'Research',
 'best-ai-productivity-tools.html':'Productivity',
 'best-ai-meeting-tools.html':'Meetings',
 'best-ai-presentation-tools.html':'Presentations',
 'best-ai-app-builders.html':'Development',
 'best-ai-search-engines.html':'Research',
 'best-ai-image-tools.html':'Creative',
 'best-ai-tools-for-real-estate-agents.html':'Productivity',
 # Audience guides rewritten later by generate_audience_guides.py. Keep them
 # here so a post-rewrite enhance pass can restore the evidence panel.
 'best-ai-tools-for-freelancers.html':'Productivity',
 'best-ai-tools-for-students.html':'Research',
 'best-ai-tools-for-agencies.html':'Creative',
 'best-ai-tools-for-developers.html':'Development',
 'best-ai-tools-for-consultants.html':'General AI Assistant',
 'best-ai-tools-for-healthcare-admin.html':'Research',
 'best-ai-tools-for-lawyers.html':'Research',
 'best-ai-tools-for-teachers.html':'Productivity',
 'best-ai-tools-for-nonprofits.html':'Productivity',
 'best-ai-tools-for-podcast-shows.html':'Audio',
 'best-ai-tools-for-property-managers.html':'Productivity',
}

AUDIENCE_GUIDE_FILES = (
    'best-ai-tools-for-freelancers.html',
    'best-ai-tools-for-students.html',
    'best-ai-tools-for-agencies.html',
    'best-ai-tools-for-developers.html',
    'best-ai-tools-for-consultants.html',
    'best-ai-tools-for-healthcare-admin.html',
    'best-ai-tools-for-lawyers.html',
    'best-ai-tools-for-teachers.html',
    'best-ai-tools-for-nonprofits.html',
    'best-ai-tools-for-podcast-shows.html',
    'best-ai-tools-for-property-managers.html',
)

def guide_source_checked_label(html: str, source_by_slug: dict) -> str:
    """Date this guide from the tools it actually links, not the directory-wide stamp."""
    slugs = []
    for match in re.finditer(r'(?:\.\./|/)?tools/([a-z0-9-]+)/', html):
        slug = match.group(1)
        if slug in source_by_slug and slug not in slugs:
            slugs.append(slug)
    dates = sorted({
        str(source_by_slug[slug].get('pricing_checked_date') or '')
        for slug in slugs
        if source_by_slug[slug].get('pricing_checked_date')
    })
    if not dates:
        return 'Official product sources are listed on each linked review'
    if dates[0] == dates[-1]:
        return f'Official product sources checked {dates[0]}'
    return f'Official product sources checked {dates[0]} to {dates[-1]}'


def _depth_heading(depth: str) -> str:
    match = re.search(r'<h2>(.*?)</h2>', depth)
    return match.group(1) if match else ''


def generate(root: Path) -> int:
    source_data=json.loads((root/'data/tool_sources.json').read_text())
    source_by_slug={item.get('slug'): item for item in source_data.get('tools', [])}
    benchmark_data=json.loads((root/'data/benchmarks.json').read_text())
    benchmark_sources={x['id']:x for x in benchmark_data['sources']}
    changed=0
    for filename,category in GUIDES.items():
        p=root/'articles'/filename
        if not p.exists():continue
        h=p.read_text();original=h
        # Strip both injected blocks before locating the first article heading.
        # Depth sections contain <h2> tags, so inserting the evidence panel while
        # a depth block is still on the page plants the panel inside that block.
        # The next depth replace then deletes the panel with the old depth block.
        h=re.sub(r'<!-- AIT GUIDE EVIDENCE START -->.*?<!-- AIT GUIDE EVIDENCE END -->','',h,flags=re.S)
        h=re.sub(r'<!-- AIT GUIDE DEPTH START -->.*?<!-- AIT GUIDE DEPTH END -->','',h,flags=re.S)
        ids=benchmark_data.get('coverage',{}).get(category,[])
        links=' · '.join(f'<a href="{benchmark_sources[i]["url"]}" target="_blank" rel="external noopener">{benchmark_sources[i]["name"]} [{i}] ↗</a>' for i in ids if i in benchmark_sources)
        if not links:links='<a href="../benchmarks/">No directly comparable category benchmark—see evidence policy</a>'
        checked_label=guide_source_checked_label(h, source_by_slug)
        panel=f'''<!-- AIT GUIDE EVIDENCE START --><div class="review-benchmark"><span class="evidence-label">Guide evidence status</span><h3>{checked_label}</h3><p>Prices and vendor-policy links are maintained in the individual reviews. External benchmarks apply only to exact model/configuration records: {links}</p><p>Independent same-task hands-on ranking: <strong>not yet published</strong>. Until retained test logs exist, ordering remains an editorial product assessment. <a href="../legal/testing-protocol.html">Testing protocol →</a></p></div><!-- AIT GUIDE EVIDENCE END -->'''
        idx=h.find('<h2>')
        if idx>=0:h=h[:idx]+panel+h[idx:]

        # Depth section: replaces any previous marker block so the pass stays idempotent.
        # Audience-guide pages already carry unmarked depth copy from
        # generate_audience_guides.py; do not inject a second copy.
        depth=PAGE_DEPTH.get(filename)
        if depth:
            heading = _depth_heading(depth)
            already = bool(heading) and heading in h
            if not already:
                block=('<!-- AIT GUIDE DEPTH START -->'+depth+'<!-- AIT GUIDE DEPTH END -->')
                pos=h.find('<h2>')
                if pos>=0:
                    h=h[:pos]+block+h[pos:]
        if h!=original:p.write_text(h);changed+=1
    print(f'Enhanced buyer-guide evidence on {changed} pages')
    return changed

if __name__=='__main__':generate(Path(__file__).resolve().parents[1])
