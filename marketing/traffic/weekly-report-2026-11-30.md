# Weekly traffic report — 2026-11-30

## Headline: second consecutive week the Plausible key is rejected — no metric changed hands in 7 days

**Every Plausible metric is blank. Blank is not zero — the data is unavailable.**
No figure below is estimated, ranged, or carried forward as current.

Both wrapper runs failed against the Plausible **v2** API (`/api/v2/query` only), the
sanctioned path:

```
python3 scripts/plausible_report.py --period 30d   → exit 3
python3 scripts/plausible_report.py --period 7d    → exit 3

Plausible API returned an error — no metrics can be reported.
Reason: Invalid API key or site ID. Please make sure you're using a valid API key
with access to the site you've requested.
Do NOT record this as zero traffic; the data is unavailable.
```

Re-run twice this session; identical result both periods. This is the **same 401 the
2026-11-23 report recorded** — it has not changed, cleared, or degraded in a week.

### What is new versus last week (2026-11-23)

Almost nothing on the measurement side, and that is the finding. The 2026-11-23 report
flagged that the failure had moved from a **billing lock** (weeks 2026-09-28 → 2026-11-16:
*"This Plausible site is locked due to missing active subscription…"*) to a **401 credential
rejection**. Seven days later the 401 is still there, so **nothing was re-issued or fixed in
the intervening week**. Meanwhile the site kept publishing (below).

### Credential diagnosis (v2 only; the token value was never printed)

| Probe | Result |
|---|---|
| Wrapper, `--period 30d` | exit 3 — `Invalid API key or site ID…` |
| Wrapper, `--period 7d` | exit 3 — `Invalid API key or site ID…` |
| Raw v2, `site_id=aitoolsessentials.com` | **HTTP/2 401**, `content-type: application/json`, `content-length: 127` |
| Raw v2, **deliberately garbage key** | 401, `Invalid API key or site ID…` *(identical)* |
| Raw v2, **no Authorization header** | 401, `{"error":"Missing API key…"}` *(different — the header IS being sent)* |

Facts that follow, and no more:

1. The request is well-formed and the credential is genuinely being **sent and rejected**.
   With no header the API says *"Missing API key"*; with any key (ours or garbage) it says
   *"Invalid API key or site ID."*
2. A rotated/revoked key and a never-valid key are **indistinguishable** from outside — same
   401. I can say *that* it is rejected, not *why*.
3. `cdn-requestpullcode: 401` in the response headers confirms the origin returned 401 (not a
   CDN edge artifact). One transient probe this run returned the Plausible app HTML instead of
   JSON — a CDN edge blip; the `-D -` capture is definitive: **401 `application/json`**.

Token file is present and unchanged: `~/.hermes/profiles/aitools/plausible_token`, mode `600`,
65 bytes, mtime **2026-08-25 13:40** — identical to every prior report. The file did not
change; the site's acceptance of it did.

## Metrics

| Metric | 7d | 30d |
|---|---|---|
| Visitors | *(unavailable)* | *(unavailable)* |
| Pageviews | *(unavailable)* | *(unavailable)* |
| Bounce rate | *(unavailable)* | *(unavailable)* |
| Avg visit duration | *(unavailable)* | *(unavailable)* |
| Top pages | *(unavailable)* | *(unavailable)* |
| Sources | *(unavailable)* | *(unavailable)* |
| Conversion goals | *(unavailable)* | *(unavailable)* |
| Stack Audit funnel | *(unavailable)* | *(unavailable)* |

## Site state (independently verifiable, checked this run)

| | 2026-11-23 | 2026-11-30 | Δ |
|---|---|---|---|
| Tracked HTML pages | 1829 | **2062** | +233 |
| Sitemap URLs | 1580 | **1780** | +200 |
| Comparison pages (`*-vs-*`) | 1034 | **1237** | +203 |
| Google verification meta tag | live | **live** | unchanged |

Roughly **+233 pages in seven days** (227 of the newly added HTML files are comparison
pages). The site is now ~60% comparison content (1237 of 2062 tracked HTML pages).

Live checks (2026-11-30), all **200**: `/` · `/stack-audit.html` · `/sitemap.xml` ·
`/js/analytics.js` · `/robots.txt`. The `google-site-verification` meta tag is still served
in production on `index.html`.

Instrumentation coverage: **1894** HTML files reference `js/analytics.js`, against 1780
sitemap URLs — the loader is wired into every indexable page.

### Checked and NOT reported as a problem

A raw grep matched *googletagmanager / gtag( / cloudflareinsights.com* in **374** HTML files,
which looks like new third-party tracking. It is not. The strict `<script src=…>` pattern
returns **0** real hits: the matches are (a) tool-review copy that *discusses* GTM/Clarity/
Cloudflare (e.g. the privacy-consent tool review) and (b) saved snapshots of third-party
media outlets under `marketing/haro-outreach/_sf_*` / `_raconteur_*`. No GA, GTM, Clarity or
Cloudflare script loads on any AIToolsEssentials page. The only loaders on our pages remain
the Plausible loader (aimed at an account that rejects our key) and the **disabled** Cloudflare
Web Analytics block at `js/analytics.js:63` (`var CF_WA = { token: '', version: '2024.11.0' };`
— empty token = off by design).

## Actionable observations

1. **Re-issue the Plausible API key — this is now two weeks stale and remains a one-line
   fix, not a billing decision.** The block since this week is a **401 on the key itself**.
   Action (George): in Plausible, confirm the site still exists under the account, then issue
   a fresh key and drop it at `~/.hermes/profiles/aitools/plausible_token`. Until then no
   Plausible number can exist, and this report stays blank by design — correctly, not as zero.
2. **The zero-cost measurement path is still one empty string away.** `js/analytics.js:63`
   still reads `var CF_WA = { token: '', version: '2024.11.0' };`. Pasting a Cloudflare Web
   Analytics token there buys pageviews, paths, referrers, countries and device class for $0
   and does not depend on Plausible at all. As of this run the site is firing one third-party
   Plausible request per visitor from **1894 pages** into an account that stores nothing —
   i.e. the site is effectively unmeasured. Either paste the token or state plainly that it
   is not being measured.
3. **Volume is still the only lever being pulled, and the measurement floor is zero.** Your
   own rule: after ~600 pages, run distribution instead of adding volume until data picks
   winners. This week added **+233 pages** (now **2062 pages / 1237 comparisons**) — with no
   working analytics. The one free source that does not touch Plausible is Search Console;
   the verification meta tag has been live since 2026-08-22, so only the **export/login**
   (George-only) is outstanding. A 28-day GSC export is the single highest-value action
   available this week: it is impressions/query/CTR for a 2062-page site, and it is the only
   signal that could tell you whether 1237 comparison pages earn anything.

## Standing (historical, NOT current)

Week ending 2026-09-21: 18 visitors / 36 pageviews, 83% bounce, avg visit 74s.
30d to 2026-09-21: 95 visitors / 283 pageviews, 62% bounce, avg visit 124s.
~93 of those 95 were Direct/bot traffic; ~12 were organic search. Do not read these as this
week: the site has grown from 740 to 2062 tracked HTML pages since that window closed, so a
trend line across the gap would be measuring a different site.

*(Method: metrics only from `scripts/plausible_report.py` (v2 `/api/v2/query`). Page/sitemap/
comparison counts from `git ls-files '*.html'`, `grep -c '<loc>' sitemap.xml`, and `*-vs-*`
filename match. Live checks via `curl -o /dev/null -w '%{http_code}'`. The API key value was
never printed or included.)*
