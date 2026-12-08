# Weekly traffic report — 2026-12-07

## Headline: third consecutive week of a rejected Plausible key; no traffic number exists

**Every traffic metric below is blank. Blank means unavailable — not zero.**
No figure in this report is estimated, ranged, or carried forward as current.

Both sanctioned wrapper runs failed against the Plausible **v2** API
(`/api/v2/query` only):

```
python3 scripts/plausible_report.py --period 30d   → exit 3
python3 scripts/plausible_report.py --period 7d    → exit 3

Plausible API returned an error — no metrics can be reported.
Reason: Invalid API key or site ID. Please make sure you're using a valid API key
with access to the site you've requested.
Do NOT record this as zero traffic; the data is unavailable.
```

This is the same 401 recorded on 2026-11-23 and 2026-11-30. Three weeks, no change.

### Credential diagnosis (v2 only for data; status codes only elsewhere)

| Probe | Result |
|---|---|
| Wrapper, `--period 30d` | exit 3 — `Invalid API key or site ID…` |
| Wrapper, `--period 7d` | exit 3 — `Invalid API key or site ID…` |
| Raw v2, `site_id=aitoolsessentials.com` | **HTTP 401**, `application/json` |
| Raw v2, `site_id=www.aitoolsessentials.com` | **HTTP 401**, identical error → not a site-ID mismatch |
| Legacy v1 aggregate, status code only (no metric read) | **HTTP 401** → rejected on both API versions |

Conclusion, and nothing more: the request is well-formed and the credential is being
sent and rejected. A rotated key, a revoked key and a never-valid key are
indistinguishable from outside. Token file is present, mode `600`, 65 bytes,
mtime **2026-08-25 13:40** — unchanged since it was created. The key is the variable
that changed state on Plausible's side, not on disk.

## Metrics

| Metric | 30d | 7d |
|---|---|---|
| Visitors | — | — |
| Pageviews | — | — |
| Bounce rate | — | — |
| Avg. visit duration | — | — |
| Top pages | — | — |
| Traffic sources | — | — |
| Conversion events | — | — |
| Stack Audit funnel | — | — |

## Site state (independently checked this run)

| | 2026-11-30 | 2026-12-07 | Δ |
|---|---|---|---|
| Tracked HTML files (`git ls-files '*.html'`) | 2062 | **2078** | +16 |
| Sitemap URLs | 1780 | **286** | **−1494** |
| Files carrying `noindex` | — | **1789** | new measurement |
| Comparison pages on disk | 1237 | **1181** | −56 |
| Comparison pages in sitemap | 1237 | **23** | −1214 |
| HTML files loading `js/analytics.js` | 1894 | **1903** | +9 |

### The big change: the site was de-indexed down to a keep list on 2026-12-01

Commit `52e95bb59` — *"Limit the index to the keep list and stop auto comparisons (#76)"* —
cut the sitemap from **1781 to 192 URLs** in one commit (1,817 files touched), set every
other public page to `noindex,follow`, and stopped auto-pairing comparisons across whole
categories. Since then three commits added kept pages back: **286 URLs today**.

Verified against the live site, not just the repo:

- `comparisons/01router-vs-ai-genjutsu-io.html` is **not** in the sitemap and serves
  `<meta name="robots" content="noindex,follow">` — the allowlist is real in production.
- The check is consistent at scale: **1,158 of 1,181** comparison files carry `noindex`;
  the **23** without it are exactly the 23 comparison URLs in `sitemap.xml`.
- Sitemap composition today: 148 tools · 73 articles · 23 comparisons · 10 newsletter ·
  8 legal · 20 other (root, pricing-watch, methodology, benchmarks, founders, etc.).
- Live 200: `/` · `/stack-audit.html` · `/sitemap.xml` · `/robots.txt` · `/js/analytics.js`.

So the 1,237 auto-generated comparison pages from last week's report did not disappear —
they exist and stay crawlable (`robots.txt` still allows `/`), but **only 23 are eligible
for indexing**. The site went from ~100% indexable to **~14% (286 of 2,078 HTML files)**.

That is the first structural answer to the thin-content problem this report has flagged
since September. It also means last week's advice — "run distribution instead of adding
volume until data picks winners" — was overtaken by a larger change: the index itself was
consolidated. Do not trend-line any pre-December page count against today's.

### Checked and not reported as a defect

`js/analytics.js:63` still reads `var CF_WA = { token: '', version: '2024.11.0' };` — the
Cloudflare Web Analytics block is present but **disabled by design** (empty token, early
return). No GA, GTM, Clarity or Cloudflare script loads on any page. The only loader is
the Plausible script, fired from 1,903 pages into an account that rejects our key.

## Actionable observations

1. **Re-issue the Plausible key — third week, still a one-line fix, still George-only.**
   The key is rejected on both v2 site IDs and on v1, so this is not a site-mismatch or
   endpoint problem. In Plausible: confirm `aitoolsessentials.com` still exists under the
   account and the plan is active, then issue a fresh stats key and write it to
   `~/.hermes/profiles/aitools/plausible_token`. Until then this report stays blank by
   design. Nothing in the de-indexing work is measurable without it.

2. **The free measurement path is still one string away.** Pasting a Cloudflare Web
   Analytics token into `js/analytics.js:63` gives pageviews, paths, referrers, countries
   and device class at $0, independent of Plausible. Right now 1,903 pages ask a dead
   account for analytics, so the site is effectively unmeasured — including the effect of
   the December 1 de-index.

3. **The one number that matters this week is a GSC export, and it is the only one
   available.** The verification meta tag is live in production (confirmed in the served
   `<head>`), so the property exists; only the 28-day export/login is outstanding. It would
   answer the question the de-index was meant to answer: do the 286 kept URLs earn
   impressions, and did dropping 1,200 comparison pages cost clicks? Export Search Console →
   Performance → last 28 days, and compare "Pages" against the keep list.

## Standing (historical, NOT current)

Week ending 2026-09-21: 18 visitors / 36 pageviews, 83% bounce, avg visit 74s.
30d to 2026-09-21: 95 visitors / 283 pageviews, 62% bounce, avg visit 124s.
~93 of those 95 were Direct/bot traffic; ~12 were organic search. Every one of these
predates both the growth to 2,078 pages and the December 1 de-index — do not read them as
this week.

*(Method: traffic metrics only from `scripts/plausible_report.py` (v2 `/api/v2/query`).
Page, sitemap, noindex and comparison counts from `git ls-files`, `grep -c '<loc>'`,
`grep -l noindex`, and the same greps run against `https://aitoolsessentials.com`.
Live status codes via `curl -o /dev/null -w '%{http_code}'`. The API key value was never
printed or included.)*
