# Weekly traffic report — 2026-12-28

**Traffic data unavailable, not zero.** The prescribed Plausible v2 wrapper returned no metrics for either window. No historical data or estimates are substituted.

## Required wrapper runs

| Window | Command | Result |
|---|---|---|
| 30d | `python3 scripts/plausible_report.py --period 30d` | Exit 3: `Invalid API key or site ID. Please make sure you're using a valid API key with access to the site you've requested.` |
| 7d | `python3 scripts/plausible_report.py --period 7d` | Exit 3: same error |

The wrapper queries Plausible v2; no manual or v1 API query was made. Its error is not evidence of zero traffic. No token value was printed.

## Metrics

| Metric | 7d | 30d |
|---|---|---|
| Visitors | — | — |
| Pageviews | — | — |
| Bounce rate / visit duration | — | — |
| Top pages | — | — |
| Sources | — | — |
| Conversion goals | — | — |
| Stack Audit funnel | — | — |

Week-over-week change: unavailable. There is no basis here to rank pages, assess Direct / None, interpret bounces, or claim any conversion trend.

## Actions

1. Resolve the wrapper's invalid-key-or-site-access error **only if Plausible remains an intended reporting source**; confirm site access in the account without copying a credential into this report.
2. Reconcile the scheduled report's prescribed source with the site's current analytics deployment. If reporting has moved to GA4, update the job and authorize its read path before producing numbers; do not blend figures from different providers.
3. Once the chosen source works, rerun both windows and compare actual page, source, and goal counts before prioritizing distribution or funnel changes.
