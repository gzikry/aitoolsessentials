# Weekly traffic report — 2026-12-14

## Measurement status

Traffic data is **unavailable, not zero**. Both required invocations of `scripts/plausible_report.py` failed against its Plausible v2 endpoint with exit code 3:

- `python3 scripts/plausible_report.py --period 30d`
- `python3 scripts/plausible_report.py --period 7d`

The wrapper returned: “Invalid API key or site ID. Please make sure you're using a valid API key with access to the site you've requested.” No manual API queries or v1 requests were made. The key value was not printed. The previous weekly report also documented this error; this run cannot establish a recovery or a traffic trend.

| Metric | 7d | 30d |
|---|---|---|
| Visitors | — | — |
| Pageviews | — | — |
| Bounce rate and visit duration | — | — |
| Top pages | — | — |
| Sources / genuine new audience | — | — |
| Conversion goals | — | — |
| Stack Audit funnel | — | — |

Blank means unavailable. No visitor counts, page rankings, referral claims, conversion deltas, or numerical recommendations can be derived from the wrapper output, so none are supplied. In particular, Direct / None cannot be interpreted as growth, and bounce rate cannot be interpreted without duration.

## Action

George: in Plausible, confirm the account can access `aitoolsessentials.com` and replace the rejected stats key in `~/.hermes/profiles/aitools/plausible_token` if needed. Then rerun the two wrapper commands. Only after they return data can we compare 7d and 30d totals, identify actual top pages and sources, and prioritize conversion work.
