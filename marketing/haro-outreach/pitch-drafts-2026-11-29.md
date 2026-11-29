# Pitch queue — 2026-11-29

**Two live, unpitched, routable requests. Neither message has been sent.** Both Sourcee request pages returned HTTP 200 today with a "Posted in last 7 days" badge; both routes were re-verified today (addresses present in the publication's own page text, `route-checks-2026-11-29.json`). Send only after re-reading the reporter's request and the current numbers. Both are dated pricing facts, not an HR employer case study or a British subscriber's personal account.

## 1. Personnel Today — Jo Faragher

**Source:** https://www.sourcee.app/journo-request/hr-professionals-ai-hiring-economics-and-workforce-planning
**Page:** HTTP 200, badge "Posted in last 7 days", 6 days old; no stated cutoff (page probed 2026-11-29).
**Reply route:** **jo.faragher@personneltoday.com** — **automatable? No.** Published in Personnel Today's own contact listing at https://www.personneltoday.com/contact-us/ (HTTP 200, 243,137 bytes, address present in the page text, 2026-11-29). The request page publishes no address. **George sends.**

**Subject:** A concrete seat-and-token price for your AI-versus-hiring piece

> Hi Jo —
>
> GitHub Copilot Pro lists $10/month with 1,500 total monthly AI credits (vendor-price snapshot checked 2026-11-14). That is a concrete example of why a workforce AI budget needs both seat prices and usage limits, rather than treating an AI subscription as an unlimited substitute for a hire.
>
> In our dated vendor-page snapshots, 56 of 141 tracked AI tools publish a monthly price; 45 of those list a price at or under $25/month, and the median cheapest paid tier is $15.00 (snapshot updated 2026-11-29). These are public list prices, not enterprise contract spend, employee-replacement rates or ROI. Comparing them with salaries needs an employer's own hours, token use, review costs and outcomes.
>
> I can share the vendor URLs and check dates for any price example. We are not an HR employer case study, but can supply the pricing context for your workforce-planning question.
>
> AIToolsEssentials

## 2. Telegraph Money — Katie Strick

**Source:** https://www.sourcee.app/journo-request/brits-using-ai-subscription-spend-vs-annual-savings-and-earnings
**Page:** HTTP 200, badge "Posted in last 7 days", 5 days old; no stated cutoff (page probed 2026-11-29).
**Reply route:** **katiestrickwrites@gmail.com** — **automatable? No.** The request page redacts the address, but the reporter's own site publishes it in visible text at https://katiestrick.co.uk/contact/ (HTTP 200, 99,121 bytes, address present, 2026-11-29). **George sends.**

**Subject:** Listed AI subscription prices for your Telegraph Money interviews

> Hi Katie —
>
> ChatGPT Plus lists $20/month and Claude Pro lists $20/month on month-to-month billing (vendor-page snapshots checked 2026-11-14). A subscriber using both carries two separate US-dollar listed charges before counting any savings or income.
>
> Our vendor-page snapshots show 56 of 141 tracked AI tools publishing a monthly price, with a $15.00 median cheapest paid tier among those (snapshot updated 2026-11-29); the same tier billed monthly instead of annually runs up to 2.53x more (1.11x to 2.53x, median 1.25x, over 19 curated tiers, re-asserted 2026-10-16). These are public US-dollar list prices — not British bank-statement spending, exchange-rate-adjusted costs or evidence of personal returns. I can share the vendor URLs and dated snapshots as background for the subscription-cost side of your piece.
>
> You asked for British subscribers with firsthand savings or earnings stories. We cannot supply one and would not claim to be one; this is price evidence only, if useful alongside your interviews.
>
> AIToolsEssentials

**Source for quoted figures:** `data/tools.json` (141 records), `data/pricing_snapshots.json` (`updated: 2026-11-29`; `github-copilot`, `chatgpt`, `claude` individually checked 2026-11-14), `data/monthly_annual_pairs.json` (range 1.11x–2.53x, median 1.25x, 19 tiers, re-asserted 2026-10-16). The 56-tool subset, its $15.00 median and the 45 at-or-under-$25 count are derived by `scripts/build_digest.py` from the snapshot digests. No pitch is recorded as sent in `pitch-ledger.json`.
