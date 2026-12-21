# Weekly traffic report — 2026-12-21

**Traffic data unavailable, not zero.** No visitor totals, page rankings, source counts, conversion counts, or week-over-week changes can be verified from the prescribed wrapper. No historical figure is substituted for a current result.

## Required wrapper runs

| Window | Command | Result |
|---|---|---|
| 30d | `python3 scripts/plausible_report.py --period 30d` | Exit 3: `Invalid API key or site ID. Please make sure you're using a valid API key with access to the site you've requested.` |
| 7d | `python3 scripts/plausible_report.py --period 7d` | Exit 3: same error |

The wrapper uses Plausible v2 `/api/v2/query`; no v1 or manual API query was used. Its failure is not a zero-traffic result. The token value was not exposed.

## Metrics

| Metric | 7d | 30d |
|---|---|---|
| Visitors | — | — |
| Pageviews | — | — |
| Bounce rate and visit duration | — | — |
| Top pages | — | — |
| Traffic sources | — | — |
| Conversion goals | — | — |
| Stack Audit funnel | — | — |

Week-over-week comparison: unavailable. In particular, no conclusion about Direct / None, engagement, or conversions is justified without the actual data.

## Observations and next actions

1. Both required windows fail before returning any figures. Do not use this report to prioritize pages, infer a traffic trend, or claim conversions increased or fell.
2. Cross-check against the latest `origin/main`: the homepage and Stack Audit page contain GA4 measurement ID `G-BZS7L3VVQE`, while the homepage does not load the Plausible script. Thus the prescribed Plausible wrapper does not read the analytics integration currently deployed by the site. A new Plausible key is not necessarily the remedy.
3. To restore a numeric weekly report, replace the scheduled report's source with an authorized GA4 Data API read path for property `566567621`, then verify 7d/30d totals, page paths, sources and conversion events from that source. Until an authorized read exists, leave these fields blank rather than estimating them. Account authorization is George's lane; no credential value should be shared in a report.

*Method: required Plausible v2 wrapper runs for both windows; read-only inspection of `origin/main` for the deployed analytics tag. Site tag presence does not prove GA4 data availability.*
