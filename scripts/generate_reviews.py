#!/usr/bin/env python3
"""Enriched tool review page generator for AIToolsEssentials.
Called from daily_content_update.py. Expects `root`, `today`, `tools` in caller scope
when run as a function; can also run standalone."""
from __future__ import annotations

import json
import re
from pathlib import Path

DOMAIN = 'https://aitoolsessentials.com'
EMAIL = 'contact@aitoolsessentials.com'

from affiliate_util import approved_programs, public_affiliate_href, product_links_module, NOUS_OFFER
from badge_ledger import CITE_STYLE, cite_drawer_html
from enhance_structured_data import software_schema_for_tool, valid_rating_value
from pricing import has_free_plan
from redact import mask_personal
from sourced_limits_20261213 import TOOL_FAQS, TOOL_LEADS, TOOL_SECTIONS


def _source_record(root: Path, slug: str):
    path = root / 'data/tool_sources.json'
    if not path.exists():
        return None
    data = json.loads(path.read_text())
    return next((x for x in data.get('tools', []) if x.get('slug') == slug), None)


def _official_source_html(record, _prog=None) -> str:
    if not record:
        return '<div class="official-source-card pending"><span>Source status</span><strong>Official verification pending</strong><p>Verify the vendor pricing and policy pages before purchasing.</p></div>'
    labels = [('Official pricing', 'pricing_url'), ('Product documentation', 'docs_url'), ('Privacy / data use', 'privacy_url'), ('Rights / terms', 'rights_url')]
    link_bits = []
    for label, key in labels:
        href = record.get(key)
        if not href:
            continue
        rel = 'external noopener'
        link_bits.append(f'<a href="{href}" target="_blank" rel="{rel}">{label} ↗</a>')
    links = ''.join(link_bits)
    unresolved = ''.join(f'<li>{_text(x)}</li>' for x in record.get('unresolved_claims', []))
    unresolved_html = f'<details><summary>Open verification questions</summary><ul>{unresolved}</ul></details>' if unresolved else ''
    # Notes quote page markup such as <title> and <video>. Unescaped, an HTML parser
    # reads "<title>" as a real tag and swallows the rest of the page.
    notes = _text(mask_personal(record.get('verification_notes') or ''))
    return f'''<div class="official-source-card"><span>Last checked {record.get('pricing_checked_date', '')}</span><p><strong>Current official summary:</strong> {record.get('pricing_summary') or 'No stable public pricing was verified.'}</p><div class="official-source-links">{links}</div>{unresolved_html}<p class="source-notes">{notes}</p></div>'''


_NAMES: dict[str, str] | None = None


def _display_name(slug: str) -> str:
    """The product's own spelling from tools.json, e.g. "GitHub Copilot", not "Github Copilot"."""
    global _NAMES
    if _NAMES is None:
        data = json.loads((Path(__file__).resolve().parents[1] / 'data' / 'tools.json').read_text(encoding='utf-8'))
        _NAMES = {t['slug']: t['name'] for t in data}
    return _NAMES.get(slug) or slug.replace('-', ' ').title()


def _text(value) -> str:
    return str(value).replace('<', '&lt;').replace('>', '&gt;')


def evaluation_copy(tool, name, rating) -> str:
    links = (
        'See <a href="../../methodology/">how we review</a>, the '
        '<a href="../../evidence/">evidence log</a>, and our '
        '<a href="../../benchmarks/">benchmark policy</a>.'
    )
    if rating is not None:
        return (
            f'This page publishes an editorial score of {rating}/5 for {name}. '
            f'That score is an editorial product assessment of job fit, output quality, '
            f'adoption, and cost. It is not a hands-on test result. We have not tested {name} yet. '
            f'This review uses the vendor\'s published pricing and documentation, benchmark data '
            f'where the exact model is identifiable, and the trial checklist above. {links}'
        )
    return (
        f'We have not published an editorial score for {name} yet, and we have not tested {name} yet. '
        f'This review uses the vendor\'s published pricing and documentation, benchmark data '
        f'where the exact model is identifiable, and the trial checklist above. {links}'
    )


def _price_rows(tool):
    detail = tool.get('pricing_detail')
    if detail:
        return [(r[0], f"{r[1]} — {r[2]}" if len(r) > 2 else r[1]) for r in detail]
    price = tool.get('price', '')
    rows = [('Entry price', price)]
    if has_free_plan(price):
        rows.insert(0, ('Free tier', 'Yes'))
    else:
        rows.append(('Free tier', 'Not advertised — check current offers'))
    return rows


def _who_for(tool):
    cat = tool.get('category', '')
    best = tool.get('best_for', '')
    return (f"{tool['name']} is aimed at teams and individuals who need {best.lower().rstrip('.')}. "
            f"It is designed for {cat.lower()} workflows where output quality, adoption effort, and operating cost all matter. "
            f"Compare alternatives first if you require self-hosting, unusually deep customization, or tighter policy controls than the official plan provides.")


def _benchmark_html(root: Path, slug: str, category: str) -> str:
    path = root / 'data/benchmarks.json'
    if not path.exists():
        return ''
    data = json.loads(path.read_text())
    sources = {x['id']: x for x in data.get('sources', [])}
    snapshot = next((x for x in data.get('arena_text_snapshot', []) if x['tool_slug'] == slug), None)
    if snapshot:
        source = sources[snapshot['source_id']]
        return f'''<div class="review-benchmark">
<div class="review-benchmark-head"><div><span class="evidence-label">External benchmark snapshot</span><h3>Arena Text · {snapshot['model']}</h3><span class="benchmark-meta">Snapshot {data['snapshot_date']} · {snapshot['votes']:,} preference votes · exact model version shown</span></div><div class="review-benchmark-score"><strong>#{snapshot['rank']}</strong><small>Arena rank</small><span>{snapshot['score']}</span><em>rating ± 95% confidence interval</em></div></div>
<p>{snapshot['note']} This is supporting context—not the AIToolsEssentials product score. <a href="{source['url']}" target="_blank" rel="external noopener">Source [{source['id']}] ↗</a></p>
</div>'''
    coding_snapshot = next((x for x in data.get('coding_agent_snapshot', []) if x['tool_slug'] == slug), None)
    if coding_snapshot:
        source = sources[coding_snapshot['source_id']]
        return f'''<div class="review-benchmark">
<div class="review-benchmark-head"><div><span class="evidence-label">Verified agent configuration</span><h3>{coding_snapshot['benchmark']} · {coding_snapshot['configuration']}</h3><span class="benchmark-meta">Run {coding_snapshot['run_date']} · {coding_snapshot['trials']} trials · exact agent/model/effort shown</span></div><div class="review-benchmark-score">{coding_snapshot['score']}</div></div>
<p>{coding_snapshot['note']} Reward-hack disqualifications: {coding_snapshot['reward_hack_disqualification']}. <a href="{source['url']}" target="_blank" rel="external noopener">Source [{source['id']}] ↗</a></p>
</div>'''
    unavailable = next((x for x in data.get('benchmark_unavailable', []) if x['tool_slug'] == slug), None)
    if unavailable:
        links = ' · '.join(
            f'<a href="{sources[i]["url"]}" target="_blank" rel="external noopener">Evaluation framework [{i}] ↗</a>'
            for i in unavailable.get('method_source_ids', []) if i in sources
        )
        return f'''<div class="review-benchmark"><span class="evidence-label">Benchmark unavailable</span><h3>No trustworthy comparable product score</h3><p>{unavailable['reason']} We therefore do not publish a numeric benchmark for this product.</p><p>{links} · <a href="../../benchmarks/">See benchmark policy →</a></p></div>'''
    source_ids = data.get('coverage', {}).get(category, [])
    if not source_ids:
        return ''
    links = ' · '.join(
        f'<a href="{sources[i]["url"]}" target="_blank" rel="external noopener">{sources[i]["name"]} [{i}] ↗</a>'
        for i in source_ids if i in sources
    )
    arena_definition = "Arena Text is a human-preference leaderboard from anonymous pairwise battles. Its rank is the model's position; its rating is the statistical preference score; and any ± value is a confidence interval, not a guarantee of quality. " if 1 in source_ids else "Benchmark numbers are evidence for a specific task and configuration, not a universal product score. "
    return f'''<div class="review-benchmark"><span class="evidence-label">Relevant benchmark coverage</span><h3>Use category-specific evidence</h3><p>{links}</p><p>{arena_definition}<a href="../../benchmarks/">See benchmark policy →</a></p></div>'''


def _price_gap_link(slug: str) -> str:
    """Link the five tools with the largest verified monthly-to-annual gap."""
    path = Path(__file__).resolve().parents[1] / "data" / "monthly_annual_pairs.json"
    if not path.is_file():
        return ""
    data = json.loads(path.read_text(encoding="utf-8"))
    ranked = [row for row in data.get("pairs") or [] if row.get("include_in_stats") is not False]
    ranked.sort(key=lambda row: (-float(row["ratio"]), row["slug"]))
    top: list[str] = []
    for row in ranked:
        if row["slug"] not in top:
            top.append(row["slug"])
        if len(top) == 5:
            break
    if slug not in top:
        return ""
    return (
        ' This plan is one of the five largest gaps in the '
        '<a href="../../research/ai-subscription-price-gap-2026-12/">December 2026 price-gap table</a>.'
    )


def generate_review_page(root: Path, tool: dict, tools: list, today: str) -> None:
    slug = tool['slug']
    name = tool.get('name', '')
    rating = valid_rating_value(tool)
    official = tool.get('official') or tool.get('url', '')
    # Some vendor-added records carry only `description`; falling back keeps the
    # meta description and on-page summary from rendering empty.
    summary = tool.get('summary') or tool.get('description') or ''
    category = tool.get('category', '')
    source_record = _source_record(root, slug)
    try:
        prog = approved_programs(root).get(slug)
    except Exception:
        prog = None
    official_source_html = _official_source_html(source_record, prog)
    product_links_html = product_links_module(prog)
    benchmark_html = _benchmark_html(root, slug, category)

    same_cat = [t for t in tools if t['slug'] != slug and category in t.get('category', '')]
    others = [t for t in tools if t['slug'] != slug and t not in same_cat]
    related = (same_cat + others)[:3]

    comp_dir = root / 'comparisons'
    comp_links = []
    if comp_dir.exists():
        name_key = name.lower().replace(' ', '-')
        for c in sorted(comp_dir.glob('*.html')):
            parts = re.split('-vs-', c.stem)
            if any(p == slug or p == name_key or p in name_key for p in parts):
                comp_links.append((c.name, ' vs '.join(_display_name(x) for x in parts)))
    comp_links = comp_links[:5]

    # Find related articles (worth-it guides, deep comparisons, audience guides)
    article_links = []
    articles_dir = root / 'articles'
    if articles_dir.exists():
        name_key = name.lower().replace(' ', '-')
        from consolidate_duplicates import PAIRS, is_redirect_stub
        from apply_index_policy import consolidation_rows
        losers = {loser: winner for loser, winner, _title in PAIRS}
        sources = {rel for rel, _target in consolidation_rows(root)}
        seen_hrefs = set()
        for a in sorted(articles_dir.glob('*.html')):
            a_html = a.read_text()
            rel = f'articles/{a.name}'
            if rel in sources:
                continue
            if rel not in losers and is_redirect_stub(a_html):
                continue
            if f'/tools/{slug}/' not in a_html and f'/{slug}' not in a_html and rel not in losers:
                continue
            target_rel = losers.get(rel, rel)
            target = root / target_rel
            if not target.is_file():
                continue
            target_html = target.read_text()
            if is_redirect_stub(target_html):
                continue
            if rel in losers and f'/tools/{slug}/' not in a_html and f'/{slug}' not in a_html:
                continue
            title_match = re.search(r'<title>(.*?)</title>', target_html)
            title = title_match.group(1).replace(' | AIToolsEssentials', '') if title_match else target.stem.replace('-', ' ').title()
            title = title.replace(' (moved)', '')
            if '(moved)' in title:
                continue
            href = '../../' + target_rel
            if href in seen_hrefs:
                continue
            seen_hrefs.add(href)
            article_links.append((href, title))
    article_links = article_links[:5]

    related_html = ''
    for r in related:
        related_html += (f'<li><a href="../{r["slug"]}/">{r["name"]}</a>'
                         f'<span style="color:#6e6e73;font-size:13px"> · {r.get("category","")}</span></li>\n')

    comp_html = ''
    for fname, label in comp_links:
        comp_html += f'<a class="text-link" href="../../comparisons/{fname}">{label}</a><br>\n'
    if slug in {'v0', 'bolt-new', 'lovable', 'replit-ai'}:
        comp_html = '<a class="text-link" href="/compare/ai-app-builders/">v0 vs Bolt.new vs Lovable vs Replit</a><br>\n' + comp_html
    if slug in {'cursor', 'github-copilot', 'claude'}:
        comp_html = '<a class="text-link" href="/compare/ai-coding-assistants/">Cursor, Claude Code, Copilot, and Windsurf prices</a><br>\n' + comp_html
    if not comp_html:
        comp_html = '<a class="text-link" href="../../comparisons/best-ai-tools.html">All AI tool comparisons</a>\n'

    article_aside_html = ''
    if article_links:
        items = ''.join(f'<li><a href="{href}">{title[:80]}</a></li>' for href, title in article_links)
        article_aside_html = f'<div class="score-card"><span>Guides &amp; deep dives</span><ul style="margin:0;padding-left:0;list-style:none;display:grid;gap:10px">{items}</ul></div>'

    if source_record:
        price_html = official_source_html
    else:
        price_rows = _price_rows(tool)
        price_html = '<table class="price-table"><tbody>\n'
        for k, v in price_rows:
            price_html += f'<tr><th>{k}</th><td>{v}</td></tr>\n'
        price_html += '</tbody></table>\n'

    who_for = _who_for(tool)
    score_percent = max(0, min(100, (rating or 0) / 5 * 100))
    if rating is not None:
        score_heading = (
            f'<strong>{rating}<small style="font-size:20px;color:#6e6e73">/5</small></strong>\n'
            f'<div class="score-meter" aria-label="Editorial score {rating} out of 5"><i style="width:{score_percent}%"></i></div>'
        )
    else:
        # Wording must not imply that a scored page has a published hands-on result:
        # 65 rated pages carry protocol_ready_not_published, so a score is an editorial
        # assessment, never a test claim.
        score_heading = (
            '<strong>Not yet scored</strong>\n'
            '<span>Our editorial score needs a completed assessment across job fit, output quality, adoption, and operational cost.</span>'
        )

    # SoftwareApplication only unless a hands-on result is published.
    # A standalone Review plus AggregateRating is what GSC flagged as 2 invalid items.
    schema = json.dumps(software_schema_for_tool(tool))

    # Records arrive with `key_features` (list), `features` (comma-separated string,
    # as vendor submissions carry them), or nothing. Normalise all three so a page
    # never renders an empty Key features list.
    raw_features = tool.get('key_features') or tool.get('features') or []
    if isinstance(raw_features, str):
        raw_features = [x.strip() for x in raw_features.split(',') if x.strip()]
    features_html = ''.join(f'<li>{f}</li>\n' for f in raw_features)
    # Publish the recorded reasoning so the score is auditable by a reader, not just
    # asserted. Every scored record carries one.
    _rat = (tool.get('rating_rationale') or '').strip()
    rationale_html = f'<p class="rating-rationale">{_rat}</p>' if _rat else ''
    trial_checklist = tool.get('trial_checklist', '')
    best_plan = tool.get('best_plan', '')
    faq = list(tool.get('faq', [])) + list(TOOL_FAQS.get(slug, []))
    faq_html = ''
    for q, a in faq:
        faq_html += f'<details><summary>{q}</summary><p>{a}</p></details>\n'

    # FAQPage JSON-LD schema for rich results
    faq_schema = ''
    if faq:
        faq_entities = []
        for q, a in faq:
            import html as _html
            faq_entities.append({
                "@type": "Question",
                "name": q,
                "acceptedAnswer": {
                    "@type": "Answer",
                    "text": _html.unescape(re.sub(r'<[^>]+>', '', a))
                }
            })
        faq_schema = json.dumps({
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": faq_entities
        })
    same_cat_n = len([x for x in tools if x['slug'] != slug and category in x.get('category', '')])
    compare_names = ', '.join(r['name'] for r in related[:3])
    compare_para = (
        f"In {category.lower()}, {name} sits next to {compare_names}"
        f"{f' and {same_cat_n - 3} others' if same_cat_n > 3 else ''}. "
        f"The useful part is {tool.get('pros', ['its core workflow'])[0].lower().rstrip('.')}. "
        f"The part to price first is {tool.get('cons', ['pricing'])[0].lower().rstrip('.')}. "
        f"Read the side-by-side before you pay for a second seat."
    )

    best_plan_html = ''
    if best_plan:
        best_plan_html = f'<div class="best-plan-card"><span>Our recommendation</span><strong>{best_plan}</strong></div>\n'
    buying_decision_html = (
        f'<table class="ledger-table">'
        f'<tbody>'
        f'<tr><th>Keep it when</th><td>{tool.get("best_for", "its core workflow")} is the job you repeat.</td></tr>'
        f'<tr><th>Test first when</th><td>{tool.get("cons", ["The trade-offs affect your workflow"])[0]}.</td></tr>'
        f'<tr><th>Before you pay</th><td>Run the trial checklist and check the current plan limit on the official pricing page.</td></tr>'
        f'</tbody></table>'
    )

    pro1 = tool.get('pros', ['It delivers on its core promise'])[0]
    con1 = tool.get('cons', ['Costs can grow with usage'])[0].lower().rstrip('.')
    if rating is not None:
        verdict_html = (
            f'<p><strong>The call:</strong> {name} has an AIToolsEssentials editorial score of {rating}/5. '
            f'{pro1}. Price this before you renew: {con1}.</p>'
        )
    else:
        verdict_html = (
            f'<p><strong>The call:</strong> {name} does not yet have a published AIToolsEssentials editorial score. '
            f'{pro1}. Price this before you renew: {con1}.</p>'
        )

    automation_decoder_categories = {'Automation', 'Browser Automation', 'Productivity', 'AI Agents'}
    automation_decoder_block = ''
    if category in automation_decoder_categories:
        automation_decoder_block = f'''<section class="score-card"><span>Automation billing decoder</span><h2>Translate this workflow into billing units.</h2><p>Estimate Zapier tasks, Make credits, and n8n executions for the same monthly run volume before comparing plan prices.</p><p><a class="button button-blue" href="/automation-cost-decoder/">Open the free decoder</a></p></section>\n'''

    app_builder_block = ''
    if slug in {'v0', 'bolt-new', 'lovable', 'replit-ai'}:
        app_builder_block = '''<section class="score-card"><span>App-builder seats</span><h2>Price the duplicate seat before it renews.</h2><p>Legacy v0 Premium is $20 a month and closed to new signups. Replit no longer lists a free Starter tier. Bolt.new Pro is $25 a month and Lovable Pro is $25 a month. Keep one paid builder, or test the free tiers first.</p><p><a class="button button-blue" href="/compare/ai-app-builders/">Open the credit-burn calculator</a></p></section>\n'''

    coding_calc_block = ''
    if slug in {'cursor', 'github-copilot', 'claude'}:
        coding_calc_block = '''<section class="score-card"><span>Coding seats</span><h2>Price the coding seat before the other one renews.</h2><p>Cursor, Claude Code, GitHub Copilot, and Windsurf do not publish a dollar per prompt. The calculator picks the published plan for the workload and leaves overage at $0.</p><p><a class="button button-blue" href="/compare/ai-coding-assistants/">Open the coding-assistant calculator</a></p></section>\n'''

    visit_href = official
    visit_rel = 'external noopener nofollow'
    visit_target = ' target="_blank"'
    visit_label = f'Visit {name}'
    visit_note = 'Official site — no paid placement affects this review.'
    visit_offer = ''
    visit_fineprint = ''
    if prog:
        visit_href = public_affiliate_href(prog)
        is_internal = visit_href.startswith('/')
        visit_rel = 'sponsored nofollow' if is_internal else 'sponsored noopener nofollow'
        visit_target = '' if is_internal else ' target="_blank"'
        offer = prog.get('offer_copy') or (NOUS_OFFER if slug == 'hermes-agent' else '')
        if offer:
            visit_label = prog.get('cta_label') or 'Claim the $15 first-month referral'
            visit_offer = f'<p class="affiliate-inline">{offer}</p>'
            visit_note = 'Affiliate / referral link — labeled because this is a partner offer.'
            visit_fineprint = '<p class="pricing-fineprint">Affiliate / referral link — we may earn a commission at no cost to you. See our <a href="../../legal/affiliate-disclosure.html">disclosure</a>.</p>'
        else:
            visit_note = ''
            visit_fineprint = '<p class="pricing-fineprint">Affiliate link — we may earn a commission at no cost to you. See our <a href="../../legal/affiliate-disclosure.html">disclosure</a>.</p>'

    visit_note_html = f'<span>{visit_note}</span>' if visit_note else ''
    hero_lead = TOOL_LEADS.get(slug, summary)
    limit_section = TOOL_SECTIONS.get(slug, '')

    html = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="{summary}">
<title>{name} review | AIToolsEssentials</title>
<link rel="canonical" href="{DOMAIN}/tools/{slug}/">
<link rel="stylesheet" href="../css/styles.css">
<!-- CITE STYLE -->
<script type="application/ld+json">{schema}</script>
{f'<script type="application/ld+json">{faq_schema}</script>' if faq_schema else ''}
</head>
<body>
<header class="global-nav">
<a class="brand" href="../index.html"><span class="brand-glyph">ATE</span><span>AIToolsEssentials</span></a>
<nav class="nav-links">
<a href="../tools/index.html">Tools</a>
<a href="../../fit-interview/">Fit interview</a>
<a href="../../confidence-check/">Confidence check</a>
<a href="../comparisons/best-ai-tools.html">Best AI tools</a>
<a href="../categories/index.html">Categories</a>
<a href="../articles/index.html">Guides</a>
</nav>
<a class="nav-cta" href="../legal/affiliate-disclosure.html">Disclosure</a>
</header>

<section class="review-hero scene scene-light">
<p class="kicker light">{category}</p>
<h1>{name} review</h1>
<p>{hero_lead}</p>
<p class="last-updated">Editorial review · Updated {today} · <a href="../../legal/testing-protocol.html">Hands-on result not yet published</a></p>
</section>

<div class="review-layout">
<article class="review-content">
<h2>Overview</h2>
<p>{summary}</p>

<h2>Key features</h2>
<ul>
{features_html}</ul>

<h2>Trial checklist</h2>
<p>{trial_checklist}</p>
{benchmark_html}

<h2>Pricing</h2>
{price_html}
{product_links_html}
<p class="affiliate-inline">Pricing changes often — verify current plans on the official site before buying. Dated snapshots: <a href="../../pricing-watch/">Pricing Watch</a>.{_price_gap_link(slug)}</p>

<h2>Use cases</h2>
<ul>
'''
    for u in tool.get('use_cases', []):
        html += f'<li>{u}</li>\n'
    html += '</ul>\n<h2>Pros</h2>\n<ul>\n'
    for pr in tool.get('pros', []):
        html += f'<li>{pr}</li>\n'
    html += '</ul>\n<h2>Cons</h2>\n<ul>\n'
    for co in tool.get('cons', []):
        html += f'<li>{co}</li>\n'

    html += f'''</ul>
<h2>Who {name} is for</h2>
<p>{who_for}</p>

<h2>Buying decision</h2>
{buying_decision_html}

<h2>Verdict</h2>
{verdict_html}
<p>Run one real task from your work this week. That tells you more than this review.</p>
<h2>How {name} compares</h2>
<p>{compare_para}</p>
<h2>How we evaluated</h2>
{rationale_html}<p>{evaluation_copy(tool, name, rating)}</p>
{best_plan_html}{limit_section}<h2>Frequently asked questions</h2>
<div class="faq-list">
{faq_html}</div>
{cite_drawer_html(tool, source_record)}
</article>

<aside class="review-aside">
<div class="score-card">
<span>AIToolsEssentials editorial score</span>
{score_heading}
<span>Evidence: editorial assessment + sourced benchmarks where the exact model is identifiable.</span>
<a class="button button-blue small" style="margin-top:8px" href="{visit_href}" rel="{visit_rel}"{visit_target}>{visit_label}</a>{visit_fineprint}
{visit_offer}{visit_note_html}
</div>
<div class="score-card">
<span>Related tools</span>
<ul style="margin:0;padding-left:0;list-style:none;display:grid;gap:10px">
{related_html}</ul>
</div>
<div class="score-card">
<span>Comparisons</span>
{comp_html}
</div>
{article_aside_html}
</aside>
</div>

<section class="newsletter-cta"><div class="cta-grid"><div class="cta-content"><h3>Choose with evidence, not hype.</h3><p>Use the free scorecard for your own trial, then check the benchmark hub for versioned external evidence.</p><div class="cta-actions"><a class="cta-button" href="../../downloads/ai-tool-evaluation-scorecard.html">Download the free scorecard</a><a class="cta-secondary" href="../../benchmarks/">Open benchmarks</a></div></div><div class="cta-actions" style="margin-top:12px"><a class="cta-button" href="../../newsletter/">Read Keep, Test, Cut</a><a class="cta-secondary" href="../../premium/">Paid Premium · $12/mo</a><a class="cta-secondary" href="../../press/">Press / cite us</a></div></div></section>

{automation_decoder_block}
{app_builder_block}
{coding_calc_block}
</main>
<footer class="footer">
<span>© 2026 AIToolsEssentials</span>
<a href="../advertise/index.html" rel="nofollow">Advertise</a>
<a href="../submit-tool.html" rel="nofollow">Submit a tool</a>
<a href="../legal/affiliate-disclosure.html" rel="nofollow">Affiliate disclosure</a>
<a href="mailto:{EMAIL}">Contact</a>
</footer>
<script src="../js/site.js" defer></script>
<script src="../js/analytics.js" defer></script>
</body>
</html>'''

    html = html.replace("<!-- CITE STYLE -->", CITE_STYLE)
    out = root / 'tools' / slug / 'index.html'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html)
    return out


def generate_all(root: Path, tools: list, today: str) -> int:
    n = 0
    for tool in tools:
        generate_review_page(root, tool, tools, today)
        print(f'Generated review: {tool["slug"]}')
        n += 1
    return n


if __name__ == '__main__':
    root = Path(__file__).resolve().parents[1]
    from datetime import datetime
    tools = json.loads((root / 'data/tools.json').read_text())
    generate_all(root, tools, datetime.today().strftime('%Y-%m-%d'))
