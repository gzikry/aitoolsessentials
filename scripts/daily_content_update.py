#!/usr/bin/env python3
"""Daily content maintenance for AIToolsEssentials.

Runs once per day to:
- Regenerate tool review pages from tools.json
- Regenerate category pages
- Regenerate sitemap.xml
- Write a content brief to content_briefs/YYYY-MM-DD-daily-content-brief.md
"""
from pathlib import Path
from datetime import datetime
import json
import re

from site_scope import is_working_rel

root = Path(__file__).resolve().parents[1]
today = datetime.today().strftime('%Y-%m-%d')
brief_file = root / 'content_briefs' / f'{today}-daily-content-brief.md'
brief_file.parent.mkdir(exist_ok=True)

# Load tools and benchmark evidence status
tools = json.loads((root / 'data/tools.json').read_text())
benchmark_data = json.loads((root / 'data/benchmarks.json').read_text())
tool_source_data = json.loads((root / 'data/tool_sources.json').read_text())
benchmark_age = (datetime.today().date() - datetime.fromisoformat(benchmark_data['snapshot_date']).date()).days
tool_source_age = (datetime.today().date() - datetime.fromisoformat(tool_source_data['checked_at']).date()).days
print(f'Loaded {len(tools)} tools')


def refresh_sitemap(root: Path) -> list[str]:
    from html import unescape
    from urllib.parse import quote, unquote, urlparse
    # Working directories are not public content and must never be in the sitemap.
    excluded_dirs = {'admin', 'marketing', 'scripts', 'content_briefs', 'audit_reports', 'go', 'templates'}
    sitemap_urls = []
    for p in sorted(root.rglob('*.html')):
        if '.hermes' in p.parts:
            continue
        rel = p.relative_to(root)
        if excluded_dirs.intersection(rel.parts):
            continue
        html_text = p.read_text()
        # Exclude internal, error, checkout-return, redirect, and noindex pages.
        if p.name == '404.html' or 'name="robots" content="noindex' in html_text:
            continue
        if 'http-equiv="refresh"' in html_text:
            continue
        if p.name == 'index.html':
            # A root-level index.html has rel.parent == '.', which must not
            # become '/./' (an unresolvable path that also loses homepage priority).
            url = '/' if str(rel.parent) == '.' else f'/{rel.parent}/'
        else:
            url = f'/{rel}'
        # A URL that declares a different canonical is an alternate, not a sitemap entry.
        canon = re.search(r'rel="canonical" href="([^"]+)"', html_text)
        if canon:
            target = unescape(unquote(urlparse(canon.group(1)).path))
            if target.rstrip('/') != url.rstrip('/'):
                continue
        sitemap_urls.append(url)

    from freshness import lastmod_map, url_to_repo_path
    lastmods = lastmod_map(root)
    sitemap = '''<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'''
    for url in sitemap_urls:
        # Category paths contain spaces and ampersands; encode so the XML stays valid.
        loc = f'https://aitoolsessentials.com{quote(url, safe="/")}'
        # lastmod is the last substantive edit, not the day the generator ran.
        lastmod = lastmods.get(url_to_repo_path(url)) or today
        sitemap += f'  <url><loc>{loc}</loc><lastmod>{lastmod}</lastmod></url>\n'
    sitemap += '</urlset>\n'
    (root / 'sitemap.xml').write_text(sitemap)
    return sitemap_urls


from generate_fit_interview import generate as generate_fit_interview
generate_fit_interview(root, today)
print('Generated AI Tool Fit Interview')

from generate_confidence_check import generate as generate_confidence_check
generate_confidence_check(root, today)
print('Generated decision confidence check')

from generate_methodology import generate as generate_methodology
generate_methodology(root, today)
print('Generated editorial methodology page')

from generate_evidence_ledger import generate as generate_evidence_ledger
generate_evidence_ledger(root, today)
print('Generated public evidence ledger')

# Generate enriched tool review pages
from generate_reviews import generate_all
generate_all(root, tools, today)

# Generate polished category buyer guides
from generate_categories import generate_all as generate_categories_all
generate_categories_all(root, tools, today)

# The directory index must list every tracked tool; regenerate it from data.
from generate_directory import generate as generate_directory
generate_directory(root, tools, today)
print('Generated tool directory index')

from generate_quiz import generate as generate_quiz, link_quiz as link_quiz_pages
generate_quiz(root)
print('Generated coding assistant keep/cut quiz')
print('Quiz linked from pages:', link_quiz_pages(root))

# Generate benchmark evidence hub
from generate_benchmarks import generate as generate_benchmarks_page
generate_benchmarks_page(root)
print('Generated benchmark evidence hub')

# Generate honest community shortlist (never fabricated votes/traffic)
from generate_community import generate as generate_community_page
generate_community_page(root, tools, today)
print('Generated community shortlist')

# Add official-source and benchmark context to major comparison pages.
from enhance_comparisons import generate as enhance_comparison_pages
enhance_comparison_pages(root)

from enhance_guides import generate as enhance_buyer_guides
enhance_buyer_guides(root)

from generate_new_comparisons import generate as generate_new_comparison_pages
from generate_static_comparisons import generate_all as generate_static_comparisons
from generate_comparison_hub import generate as generate_comparison_hub
generate_new_comparison_pages(root)
print('Generated static comparisons:', generate_static_comparisons(root))
generate_comparison_hub(root)

from generate_audience_guides import generate as generate_audience_guide_pages
generate_audience_guide_pages(root)
# generate_audience_guides.py rewrites those pages from scratch and drops the
# evidence panel injected above. Re-apply the panel after that rewrite so each
# audience guide keeps its own linked-source dates.
enhance_buyer_guides(root)

from enhance_faq_schema import generate as enhance_faq_schema
enhance_faq_schema(root)

from generate_faq_articles import generate as generate_faq_articles
generate_faq_articles(root, today)

from generate_learn_hub import generate as generate_learn_hub
generate_learn_hub(root)
from generate_growth_hubs import generate as generate_growth_hubs
generate_growth_hubs(root)

from generate_article_hub import generate as generate_article_hub
generate_article_hub(root)

from generate_deep_comparisons import generate as generate_deep_comparisons, cross_link_comparisons as cross_link_deep_comparisons
generate_deep_comparisons(root)
cross_link_deep_comparisons(root)

from generate_worth_it_articles import generate as generate_worth_it_articles
generate_worth_it_articles(root)
generate_article_hub(root)
print('Generated deep comparison editorials, worth-it articles, and refreshed article hub')

from generate_viral_growth import generate as generate_viral_growth
generate_viral_growth(root, tools, today)
print('Generated viral growth utilities')

from generate_conversion_growth import generate as generate_conversion_growth
generate_conversion_growth(root, tools, today)
print('Generated conversion growth utilities')

from generate_workflow_pages import generate as generate_workflow_pages
print('Generated workflow SEO pages:', generate_workflow_pages(root))

from generate_knowledge_growth import generate as generate_knowledge_growth
generate_knowledge_growth(root, tools, today)
print('Generated knowledge growth utilities')

from generate_resource_library import generate as generate_resource_library
generate_resource_library(root, tools, today)
print('Generated resource library')

from generate_premium_membership import generate as generate_premium_membership
generate_premium_membership(root, tools, today)
print('Generated premium membership pages and Whop pack')

from generate_decision_brief import generate as generate_decision_brief
generate_decision_brief(root, tools, today)
print('Generated decision brief generator')

from generate_stack_audit import generate as generate_stack_audit
generate_stack_audit(root, today)
print('Generated stack audit')

# Public paid service pages. Runs AFTER stack_audit so the free-audit cross-links exist.
# Must run before the premium postprocess, which rewrites /services/ai-stack-audit.html.
from generate_paid_audit_service import generate_all as generate_paid_audit_service
generate_paid_audit_service(root, today)
print('Generated paid audit service pages')

# Route existing offer-page traffic to the paid audit. Runs after every generator that writes
# those pages, so the markers survive regeneration; idempotent by marker replacement.
from generate_paid_audit_crosslinks import apply_crosslinks as apply_paid_audit_crosslinks
apply_paid_audit_crosslinks(root)
print('Applied paid audit cross-links')

from generate_switch_guides import generate as generate_switch_guides
generate_switch_guides(root, tools, today)
print('Generated switch-from migration guides')

from generate_pricing_watch import generate as generate_pricing_watch
generate_pricing_watch(root, tools, today)
print('Generated pricing watch page')

from generate_pricing_research import generate as generate_pricing_research
generate_pricing_research(root, tools, today)
print('Generated current pricing research')

from generate_automation_cost_decoder import generate as generate_automation_cost_decoder
generate_automation_cost_decoder(root, tools, today)
print('Generated automation billing decoder')

from generate_change_radar import generate as generate_change_radar
print('Generated change radar:', generate_change_radar(root))

from generate_monthly_digest import generate as generate_monthly_digest
print('Generated monthly digests:', generate_monthly_digest(root))

from generate_subscribe import generate as generate_subscribe
print('Generated subscribe page:', generate_subscribe(root))

from generate_weekly_newsletter import generate as generate_weekly_newsletter
print('Generated weekly newsletter:', generate_weekly_newsletter(root))

from generate_how_tos import generate as generate_how_tos
print('Generated how-to library:', generate_how_tos(root))

from generate_saas_how_tos import generate as generate_saas_how_tos
print('Generated SaaS how-to guides:', generate_saas_how_tos(root))

from generate_hardware import generate as generate_hardware
print('Generated hardware guide:', generate_hardware(root))

from generate_local_ai_planner import generate as generate_local_ai_planner
generate_local_ai_planner(root)
print('Generated local AI planner')

from generate_bestfor_and_report import generate_best_for, generate_pricing_report
generate_best_for(root)
generate_pricing_report(root, today)
print('Generated best-for hub and pricing report')

from generate_verified_deals import generate as generate_verified_deals
generate_verified_deals(root)
print('Generated verified deals section')


from generate_site_discovery import generate as generate_site_discovery
generate_site_discovery(root, tools, today)
print('Generated site discovery utilities')

from generate_affiliate_tracker import generate as generate_affiliate_tracker
generate_affiliate_tracker(root)
print('Generated verified affiliate tracker')

from generate_press import generate as generate_press
generate_press(root)
print('Generated press / cite-us page')

from generate_indexability import generate as generate_indexability
print('Indexability pass:', generate_indexability(root))

# Generate sitemap
sitemap_urls = refresh_sitemap(root)
print(f'Generated sitemap with {len(sitemap_urls)} URLs')

# Write daily brief
brief = f'''# Daily Content Brief — {today}

## Summary
- Tools reviewed: {len(tools)}
- Category buyer guides: {len(set(t['category'] for t in tools))}
- Total HTML pages: {len(list(root.rglob('*.html')))}
- Sitemap URLs: {len(sitemap_urls)}
- Benchmark snapshot: {benchmark_data['snapshot_date']} ({benchmark_age} days old)
- Benchmark refresh due: {'YES' if benchmark_age > benchmark_data.get('policy', {}).get('staleness_days', 30) else 'No'}
- Official tool sources: {tool_source_data['checked_at']} ({tool_source_age} days old)
- Official source refresh due: {'YES' if tool_source_age > 30 else 'No'}

## Revenue Status
- Affiliate programs: Check `data/affiliate_programs.json` for application status.
- Sponsored placements: Check `data/sponsors.json` for inventory.

## Actions
- Refresh `data/benchmarks.json` from its source registry when the snapshot is over 30 days old.
- Do not copy a benchmark score unless the exact model/version and harness are known.
- Review tools with `program_status: not_applied` in `data/affiliate_programs.json`.
- Submit affiliate applications for high-priority tools.
- Draft sponsored placement offers for partners.

## Notes
- All tool review pages regenerated from `data/tools.json`.
- All category buyer guides regenerated.
- Sitemap updated.
'''
brief_file.write_text(brief)
print(f'Wrote daily brief: {brief_file}')

print('Daily content maintenance complete:', today)

from generate_media_kit import generate as generate_media_kit
generate_media_kit(root)

# Run post-generation cleanup (idempotent: fixes paths, structure, share rows, emails)
import subprocess
r = subprocess.run(['python3', 'scripts/cleanup_html.py'], capture_output=True, text=True, cwd=str(root))
print(r.stdout.strip() or r.stderr.strip())

# Inject/enhance Article schema on all article pages (idempotent)
from inject_article_schema import enhance_article_schema
enhance_article_schema(root)

# IndexNow runs once, after the final sitemap, and only for allowlisted URLs
# whose lastmod actually changed. Pinging the full sitemap here used to notify
# search engines about every page on every maintenance run.

subprocess.run(['python3', str(root / 'scripts' / 'enhance_structured_data.py')], check=False, capture_output=True, text=True)
# Apply approved affiliate tracking URLs last so regeneration cannot wipe them
import subprocess as _sp
_r=_sp.run(['python3','scripts/wire_affiliate_links.py'],capture_output=True,text=True,cwd=str(root))
print(_r.stdout.strip() or _r.stderr.strip())

# Final viral review modules must run after cleanup/affiliate post-passes so they persist.
# Retired Nov 2026 (site cleanup P2): this band injector no longer runs.
# simplify_pages.py removes the band from older pages.
# from generate_viral_growth import inject_review_stack_modules as _inject_review_stack_modules
# _inject_review_stack_modules(root, tools)
# print('Injected review-page stack modules')

from generate_conversion_growth import postprocess as _conversion_postprocess
_conversion_postprocess(root, tools)
print('Injected conversion growth post-process modules')

# Re-link the quiz after module injectors run, so later passes cannot strip it.
# Retired Nov 2026 (site cleanup P2): this band injector no longer runs.
# simplify_pages.py removes the band from older pages.
# from generate_quiz import link_quiz as _link_quiz
# print('Quiz links refreshed:', _link_quiz(root))

from generate_site_discovery import postprocess as _site_discovery_postprocess
_site_discovery_postprocess(root, tools, today)
print('Injected site discovery head/status modules')

from generate_knowledge_growth import postprocess as _knowledge_postprocess
_knowledge_postprocess(root, tools, today)
print('Injected knowledge schema modules')

from generate_decision_brief import postprocess as _decision_brief_postprocess
_decision_brief_postprocess(root, tools, today)
print('Injected decision brief entry links')

from generate_stack_audit import postprocess as _stack_audit_postprocess
print('Injected stack audit entry links:', _stack_audit_postprocess(root))


# Retired Nov 2026 (site cleanup P2): this band injector no longer runs.
# simplify_pages.py removes the band from older pages.
# from generate_premium_membership import postprocess as _premium_postprocess
# _premium_postprocess(root, tools, today)
# print('Injected premium conversion modules')

# Retired Nov 2026 (site cleanup P2): this band injector no longer runs.
# simplify_pages.py removes the band from older pages.
# from generate_switch_guides import postprocess as _switch_postprocess
# _switch_postprocess(root, tools, today)
# print('Re-injected switch guide modules')

from generate_pricing_watch import postprocess as _pricing_watch_postprocess
_pricing_watch_postprocess(root, tools, today)
print('Re-injected pricing watch links')

from generate_model_lineups import generate as generate_model_lineups
generate_model_lineups(root)
print('Injected model lineup panels')

from generate_lineup_hub import generate as generate_lineup_hub
print('Generated model lineups hub:', generate_lineup_hub(root))

from generate_seo_monetization_sweep import postprocess as _sweep_postprocess
print('SEO/monetization sweep:', _sweep_postprocess(root, tools, today))

# Retired Nov 2026 (site cleanup P2): this band injector no longer runs.
# simplify_pages.py removes the band from older pages.
# from generate_evidence_ledger import postprocess_reviews as _evidence_review_postprocess
# print('Injected exact evidence links:', _evidence_review_postprocess(root))

# Retired Nov 2026 (site cleanup P2): this band injector no longer runs.
# simplify_pages.py removes the band from older pages.
# from generate_exit_plan import postprocess as _exit_plan_postprocess
# print('Injected exit plans:', _exit_plan_postprocess(root, tools))

# Retired Nov 2026 (site cleanup P2): this band injector no longer runs.
# simplify_pages.py removes the band from older pages.
# from generate_test_protocol import postprocess as _test_protocol_postprocess
# print('Injected test protocols:', _test_protocol_postprocess(root, tools))

from generate_bestfor_and_report import postprocess_refresh as _bestfor_refresh
print('Best-for deals strip refreshed:', _bestfor_refresh(root))

# Keep inventory claims accurate after adding or removing tools. Phrase these rules
# narrowly: "40 tools with a non-zero monthly price" is a real subset statistic in the
# HARO drafts, not a catalog total, so a bare '40 tools' rule would corrupt it into
# falsehood. Only whole phrases that can only mean the full catalog are listed here.
_current_count = len(tools)
_inventory_replacements = {
    '39 AI tools': f'{_current_count} AI tools',
    '39 AI tools reviewed': f'{_current_count} AI tools reviewed',
    '40 tools. Pricing verified': f'{_current_count} tools. Pricing verified',
    '45 AI tools': f'{_current_count} AI tools',
    '45 AI tools organized by real workflows': f'{_current_count} AI tools organized by real workflows',
    # The standalone pricing-research dataset is regenerated from the current inventory,
    # so its old fixed-size label is stale at every catalog size. Point at it by name.
    'across the 40-tool pricing snapshot': 'across the current pricing dataset',
    'for the 40-tool pricing snapshot': 'for the current pricing dataset',
    'the 40-tool pricing snapshot': 'the current pricing dataset',
    'for all 40 tools': f'for all {_current_count} tools',
    'across all 40 tools': f'across all {_current_count} tools',
    'across 40 tools': f'across {_current_count} tools',
    '67-tool decision matrix': f'{_current_count}-tool decision matrix',
    "can't personally test all 40 tools": f"can't personally test all {_current_count} tools",
    'verified snapshots for the 40-tool pricing snapshot': f'verified snapshots for {_current_count} tools',
}
# Catalog-size phrases are self-healing at ANY count: the literal dict above rots at every
# expansion (a "76-tool decision matrix" key matches nothing once the catalog hits 78). These
# regexes track the validator's own scoped patterns exactly — whole phrases that can only mean
# the full catalog — so a page can never ship a stale total.
_inventory_regex = (
    (re.compile(r'\b\d{2,3}(-tool\b)'), lambda m: f'{_current_count}{m.group(1)}'),
    (re.compile(r'\b\d{2,3}(\s+AI tools tracked\b)'), lambda m: f'{_current_count}{m.group(1)}'),
    (re.compile(r'\b\d{2,3}(\s+tools tracked\b)'), lambda m: f'{_current_count}{m.group(1)}'),
)
for _path in root.rglob('*'):
    if not _path.is_file() or _path.suffix not in {'.html', '.txt', '.md', '.xml'}:
        continue
    if '.git' in _path.parts or '.hermes' in _path.parts:
        continue
    # HTML in working dirs is scratch, not published copy; rewriting it only
    # pollutes third-party captures. Notes/XML handling stays unchanged.
    if _path.suffix == '.html' and is_working_rel(_path.relative_to(root)):
        continue
    try:
        _text = _path.read_text()
        _new = _text
        for _old, _replacement in _inventory_replacements.items():
            _new = _new.replace(_old, _replacement)
        # The validator ignores admin, marketing, and scripts when it checks
        # catalog-size claims, including dated HARO notes such as "the 94-tool
        # set in the 2026-10-25 draft". Rewriting those would turn a historical
        # count into the current catalog size.
        _skip_claim_rewrite = any(
            part in {'admin', 'marketing', 'scripts'}
            for part in _path.relative_to(root).parts
        )
        if not _skip_claim_rewrite:
            for _rx, _fn in _inventory_regex:
                _new = _rx.sub(_fn, _new)
        if _path.suffix == '.html':
            _new = re.sub(
                r'href="(?:/|(?:\.\./)*)index\.html([#?][^"]*)?"',
                lambda m: 'href="/' + (m.group(1) or '') + '"',
                _new,
            )
        if _new != _text:
            _path.write_text(_new)
    except (UnicodeDecodeError, OSError):
        continue
print(f'Refreshed inventory copy for {_current_count} tools')

from generate_app_builder_hub import generate as generate_app_builder_hub
print('Generated app-builder pricing hub:', generate_app_builder_hub(root))

from generate_coding_assistant_hub import generate as generate_coding_assistant_hub
print('Generated coding-assistant pricing hub:', generate_coding_assistant_hub(root))

from generate_price_changes import generate as generate_price_changes
print('Generated price-change tracker:', generate_price_changes(root))

from generate_voice_video_hub import generate as generate_voice_video_hub
print('Generated voice-video calculator:', generate_voice_video_hub(root))

from generate_automation_task_hub import generate as generate_automation_task_hub
print('Generated automation calculator:', generate_automation_task_hub(root))

from generate_presentation_hub import generate as generate_presentation_hub
print('Generated presentation calculator:', generate_presentation_hub(root))

from generate_credit_traps import generate as generate_credit_traps
print('Generated credit-trap tracker:', generate_credit_traps(root))

from generate_customer_support_hub import generate as generate_customer_support_hub
print('Generated support calculator:', generate_customer_support_hub(root))

from generate_embeds import generate as generate_embeds
print('Generated embeds:', generate_embeds(root, tools))

from generate_outreach_kit import generate as generate_outreach_kit
print('Generated outreach kit:', generate_outreach_kit(root))

from generate_affiliate_router import generate as generate_affiliate_router
print('Generated affiliate router:', generate_affiliate_router(root))

# Final metadata pass: downstream generators can rewrite head sections, so restore
# structured data, discovery links, and knowledge schema after every other pass.
subprocess.run(['python3', str(root / 'scripts' / 'enhance_structured_data.py')], check=True)
_site_discovery_postprocess(root, tools, today)
_knowledge_postprocess(root, tools, today)

# Final postprocessors can rewrite status and discovery pages after the cleanup pass.
# Normalize homepage links once more so analytics and crawl signals stay on `/`.
for _html_path in root.rglob('*.html'):
    if is_working_rel(_html_path.relative_to(root)):
        continue
    _html = _html_path.read_text()
    _normalized = re.sub(
        r'href="(?:/|(?:\.\./)*)index\.html([#?][^"]*)?"',
        lambda m: 'href="/' + (m.group(1) or '') + '"',
        _html,
    )
    if _normalized != _html:
        _html_path.write_text(_normalized)

_expected_count = len(tools)
_metadata_targets = {
    root / 'change-radar/index.html': ('<article class="radar-row"', 'radar rows'),
    root / 'confidence-check/index.html': ('<article class="confidence-card"', 'confidence cards'),
    root / 'evidence/index.html': ('<tr id="evidence-', 'evidence rows'),
}
for _page, (_needle, _label) in _metadata_targets.items():
    _html = _page.read_text()
    _actual = _html.count(_needle)
    if _actual != _expected_count:
        raise RuntimeError(f'{_page}: expected {_expected_count} {_label}, found {_actual}')
    for _start, _end in [('AIT STRUCTURED DATA START', 'AIT STRUCTURED DATA END'), ('AIT KNOWLEDGE SCHEMA START', 'AIT KNOWLEDGE SCHEMA END')]:
        if _html.count(_start) != 1 or _html.count(_end) != 1:
            raise RuntimeError(f'{_page}: metadata marker pair is not exactly once')
    if _html.count('AIT DISCOVERY LINKS') != 1:
        raise RuntimeError(f'{_page}: discovery metadata marker is not exactly once')
if f'Search {_expected_count} tools' not in (root / 'confidence-check/index.html').read_text():
    raise RuntimeError('confidence-check: current tool-count search prompt missing')
print(f'Verified dynamic metadata coverage for {_expected_count} tools')
print('Final indexability pass:', generate_indexability(root))
# Downstream head rewrites can restore leftover homepage title/description/JSON-LD.
# SET second-person voice from data/voice_rewrites.json after every other pass.
from generate_premium_membership import enhance_homepage as _enhance_homepage
_enhance_homepage(root)
print('Re-applied homepage voice meta after final metadata pass')

from sponsor_chrome import write_page
write_page(root)

from generate_founder_launch import generate as _founder_launch
print('Founder launch desk:', _founder_launch(root))

# enhance_homepage rebuilds index.html from its own header template, which discards the
# sitewide injections added earlier in the run — the nav Search link and the predictive
# header search both live in the header. Re-apply after it, or the homepage is the one page
# of 749 without either. (Its nav template also carries the Search link directly, so the two
# mechanisms agree.)
from generate_site_discovery import postprocess_header_search as _hdr_search  # noqa: E402
_hdr_search(root)

_sitemap_urls_final = refresh_sitemap(root)
print(f'Refreshed final sitemap with {len(_sitemap_urls_final)} URLs')
# Post-processors can append shared scripts after the earlier cleanup pass.
# Run cleanup last so button handlers and other external scripts load once.
_final_cleanup = subprocess.run(
    ['python3', 'scripts/cleanup_html.py'],
    capture_output=True,
    text=True,
    cwd=str(root),
)
print(_final_cleanup.stdout.strip() or _final_cleanup.stderr.strip())
if _final_cleanup.returncode:
    raise RuntimeError('Final HTML cleanup failed')
_final_affiliate = subprocess.run(
    ['python3', 'scripts/wire_affiliate_links.py'],
    capture_output=True,
    text=True,
    cwd=str(root),
)
print(_final_affiliate.stdout.strip() or _final_affiliate.stderr.strip())
if _final_affiliate.returncode:
    raise RuntimeError('Final affiliate wiring failed')

from sponsor_chrome import stamp_site
stamp_site(root)

from consolidate_duplicates import consolidate as _consolidate_duplicates
print('Consolidated duplicate pages:', _consolidate_duplicates(root))
from site_chrome import unify_headers as _unify_headers
print('Unified headers:', _unify_headers(root))
from legacy_redirects import write_legacy_redirects as _write_legacy_redirects
print('Legacy redirects:', _write_legacy_redirects(root))
_sitemap_urls_final = refresh_sitemap(root)
print(f'Refreshed sitemap after redirects with {len(_sitemap_urls_final)} URLs')

from publish_submit_page import publish as _publish_submit
print('Published submit alias:', _publish_submit(root))

from inject_price_alerts import inject as _inject_price_alerts
print('Price-hike alerts:', _inject_price_alerts(root))

_audit_page = root / "stack-audit.html"
_audit_html = _audit_page.read_text(encoding="utf-8")
_audit_fixed = _audit_html.replace("button-ghost-dark", "button-ledger")
if _audit_fixed != _audit_html:
    _audit_page.write_text(_audit_fixed, encoding="utf-8")

from inject_ledger_pages import inject as _inject_ledger_pages
print('Ledger pages:', _inject_ledger_pages(root))
# The alias must stay a root-absolute copy of the form. Ledger chrome is
# applied to submit-tool.html above, then copied so the two pages match.
print('Republished submit alias:', _publish_submit(root))

from asset_rev import stamp_tree as _stamp_assets
print(f'Stamped content hashes on {_stamp_assets(root)} pages')

print('Re-injected final metadata layers')

# Build the site search index LAST, after every page generator, metadata pass and cleanup has
# run. It was previously built by nothing at all: data/search_index.json had no generator and had
# drifted to 74 tools and 438 entries against a 78-tool, 748-page site, so search quietly returned
# a stale subset of the site. Deriving it here means a page is searchable the day it ships.
from generate_static_comparisons import sync_gamma_category_labels as _sync_gamma_labels
print('Gamma category labels:', _sync_gamma_labels(root))

from generate_internal_links import apply as _apply_internal_links
print('Internal links:', _apply_internal_links(root))

from page_ctas import inject as _inject_page_ctas
print('Page CTAs:', _inject_page_ctas(root))

from park_premium_links import apply as _park_premium_links
print('Parked Premium links removed on', _park_premium_links(root), 'pages')
from simplify_pages import apply as _simplify_pages
print('Simplified pages:', _simplify_pages(root))
from generate_homepage import generate as _generate_homepage
print('Homepage body:', _generate_homepage(root))
from plain_copy import apply as _plain_copy
print('Plain copy:', _plain_copy(root))
from generate_tool_compare import apply as _apply_tool_compare
print('Tool compare and breadcrumbs:', _apply_tool_compare(root))

# Generators stamp today's date into "Updated" lines and dateModified even when
# the review text did not change. Put those bytes back, then write lastmod from
# the content-date store and tell IndexNow only about allowlisted URLs that moved.
from sync_index_allowlist import sync as _sync_index_allowlist
print('Index allowlist sync:', _sync_index_allowlist(root))
from apply_index_policy import apply as _apply_index_policy
print('Index policy:', _apply_index_policy(root))
from asset_rev import stamp_tree as _stamp_after_policy
print(f'Stamped content hashes after index policy on {_stamp_after_policy(root)} pages')

from freshness import ping_changed_allowlist, read_sitemap_before_refresh, stabilize_freshness, sync_lastmod_store
_sitemap_before = read_sitemap_before_refresh(root)
print(f'Restored freshness stamps on {stabilize_freshness(root)} files')

from revenue_surfaces import apply as _revenue_surfaces
print('Revenue surfaces:', _revenue_surfaces(root))
# Last page/asset pass must happen after all page-writing generators. In particular,
# viral.js can change during generation; its earlier stamped links then go stale.
print(f'Stamped final asset hashes on {_stamp_after_policy(root)} pages')

from analytics_tag import apply_public as _apply_ga_tag
print(f'Google tag on {_apply_ga_tag(root)} public pages')

from generate_search_index import main as _build_search_index  # noqa: E402
if _build_search_index() != 0:
    raise RuntimeError('Search index build failed (a catalog tool has no index entry)')

sync_lastmod_store(root)
_sitemap_urls_final = refresh_sitemap(root)
print(f'Sitemap lastmod from content dates: {len(_sitemap_urls_final)} URLs')
ping_changed_allowlist(root, _sitemap_before, (root / 'sitemap.xml').read_text(encoding='utf-8'))

