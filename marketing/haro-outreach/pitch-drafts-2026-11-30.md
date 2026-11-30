# Pitch queue — 2026-11-30

**Two live, unpitched, routable requests. Neither message has been sent.** Both Sourcee request pages returned HTTP 200 today with a "Posted in last 7 days" badge; both routes were re-probed today (the address sits in the publication's own page text, `route-checks-2026-11-30.json`). Send only after re-reading the reporter's request and the current numbers. Both are dated pricing facts, not an HR employer case study or a British subscriber's personal account.

## 1. Personnel Today — Jo Faragher

**Source:** https://www.sourcee.app/journo-request/hr-professionals-ai-hiring-economics-and-workforce-planning
**Page:** HTTP 200, badge "Posted in last 7 days", 7 days old; no stated cutoff (page re-probed 2026-11-30).
**Reply route:** **jo.faragher@personneltoday.com** — **automatable? No.** Published in Personnel Today's own contact listing at https://www.personneltoday.com/contact-us/ (re-probed 2026-11-30: HTTP 200, 243,136 bytes, address present in the page text). The request page publishes no address. **George sends.**

**Subject:** A dated seat-and-token price for your AI-versus-hiring piece

> Hi Jo —
>
> GitHub Copilot's paid individual tiers list $10/month for Pro with 1,500 total monthly AI credits, $39/month for Pro+ with 7,000, and $100/month for Max with 20,000 (vendor-page snapshots checked 2026-11-14). That structure — a seat price plus a metered credit allowance — is why a workforce AI budget needs both numbers, rather than treating a subscription as an unlimited substitute for a hire.
>
> Across our dated vendor-page snapshots, 56 of 141 tracked AI tools publish a monthly price; 45 of those list a price at or under $25/month, and the median cheapest paid tier is $15.00 (snapshot updated 2026-11-30). These are public US-dollar list prices, not enterprise contract spend, employee-replacement rates or ROI — comparing them with salaries needs an employer's own hours, token use and review costs.
>
> I can share the vendor URLs and check dates behind any figure.
>
> AIToolsEssentials

## 2. Telegraph Money — Katie Strick

**Source:** https://www.sourcee.app/journo-request/brits-using-ai-subscription-spend-vs-annual-savings-and-earnings
**Page:** HTTP 200, badge "Posted in last 7 days", 6 days old; no stated cutoff (page re-probed 2026-11-30).
**Reply route:** **katiestrickwrites@gmail.com** — **automatable? No.** The request page redacts the address, but the reporter's own site publishes it in visible text at https://katiestrick.co.uk and https://katiestrick.co.uk/contact/ (both re-probed 2026-11-30: HTTP 200, address present). **George sends.**

**Subject:** Listed AI subscription prices for your Telegraph Money interviews

> Hi Katie —
>
> ChatGPT Plus lists $20/month and Claude Pro lists $20/month on month-to-month billing, with Claude's Pro tier dropping to $17/month only with a $200 annual prepayment (vendor-page snapshots checked 2026-11-14). A reader running both carries two separate US-dollar charges before counting any savings or income.
>
> Our snapshot set shows 56 of 141 tracked AI tools publishing a monthly price, with a $15.00 median cheapest paid tier among them (snapshot updated 2026-11-30); billing the same tier monthly instead of annually runs up to 2.53x more (1.11x to 2.53x, median 1.25x, over 19 curated tiers, re-asserted 2026-10-16). These are public US-dollar list prices — not British bank-statement spending, exchange-rate-adjusted costs or evidence of personal returns.
>
> You asked for British subscribers with firsthand savings or earnings stories. We cannot supply one and would not claim to be one; this is price evidence only, if useful alongside your interviews.
>
> AIToolsEssentials

**Source for quoted figures:** `data/tools.json` (141 records), `data/pricing_snapshots.json` (`updated: 2026-11-30`; `github-copilot`, `chatgpt`, `claude` individually checked 2026-11-14), `data/monthly_annual_pairs.json` (range 1.11x–2.53x, median 1.25x, 19 tiers, re-asserted 2026-10-16). The 56-tool subset, its $15.00 median and the 45 at-or-under-$25 count are derived by `scripts/build_digest.py` from the snapshot digests. No pitch is recorded as sent in `pitch-ledger.json`.
