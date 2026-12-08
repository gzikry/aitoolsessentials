# Directory submission queue — free + do-follow targets

Source: **SaaSHub Submit**, the free distribution tool unlocked when SaaSHub approved the
AIToolsEssentials listing (2026-09-28). Reachable only from the token-login links in
SaaSHub's mail — `https://www.saashub.com/manage/aitoolsessentials/submit`.

Columns are SaaSHub's own: **Pop** (popularity score), **Traffic** (monthly), **DS**
(average of Moz DA and Ahrefs DR), **Follow** (do-follow), **Free**.

## Rules carried from site policy

- **Free and do-follow only.** Paid queue jumps and "fast track" tiers are declined —
  same answer already given to MemeBurn, ToolScout, techsy.io, zplatform.ai and SaaSHub
  Priority+ ($75).
- **No account creation by the agent.** Any target whose `Registration` is Yes is
  George-only (third-party signups are his lane). Do not accept credential-bearing work.
- **Record a listing only after a fetched 200 with the link visible.** A directory's own
  "approved" email is not a backlink — one prior cycle counted a listing that had never
  been live.

## Tier 1 — free, do-follow, no registration (agent-executable)

| Target | Traffic | DS | Submit URL | Status |
|---|---|---|---|---|
| AI to Grow | 200 | 14 | https://aitogrow.com/#send-your-tool | **SUBMITTED 2026-09-28 — never listed; follow-up emailed 2026-12-07** |
| TOOOLS.design | 185 K | 32 | https://www.toools.design | **SUBMITTED BY EMAIL 2026-12-07** (`hey@toools.design`) |

**AI to Grow — the September submission never produced a listing.** Re-checked 2026-12-07:
`aitogrow.com/?s=aitoolsessentials` returns the search page with **"Sorry, no results were found"**,
and `/tools/` and `/aitoolsessentials` are 404. So the Contact Form 7 thank-you was a form receipt,
not a listing — exactly the failure the "verify a 200 with the link visible" rule exists for.
Follow-up emailed 2026-12-07 to `hey@aitogrow.com` (published on their homepage), which asks them to
either list it or say why not, and says the re-submission stops if the answer is a decline. MX is
`ni-spamexperts.guzel.net.tr`; `RCPT TO` returns `250` for both the target and a random local part,
so it is a **catch-all** — recorded "accepts mail, mailbox unconfirmed".

**TOOOLS.design — submitted by email 2026-12-07** to `hey@toools.design` (published in their footer).
Chosen because the site states it is free, needs no account, and is curated by one designer
(Pascal Strasche), so nothing here is paid or account-gated. The mail names the design-relevant
reviews (Midjourney, Ideogram, Leonardo AI, Adobe Firefly, Canva AI, plus the multi-model studios
Auteo / SharkFoto / MiniMax H3 Image that resell Nano Banana, Seedream and FLUX) and says plainly
that this is a review publisher rather than a design tool, inviting a decline if that does not fit.
Our SMTP probe hit `554 5.7.1` host-blocking from their MX (`mxext1.mailbox.org`) for both the target
and the control, so the probe was **inconclusive**, not a rejection — the send went from Gmail.
Still unverified: whether their listing links are dofollow (their tool entries render client-side,
so the rel attribute cannot be read without a browser session), and whether they accept publishers.

> Caution: the same page also carries a SendFox newsletter form that requires a password
> (`sendfox.com/form/...`). That is not a submission form — do not fill or submit it.

**FutureTools.io is not agent-executable after all.** `/submit-a-tool` is live (200) and the form is
a plain field set (`submitter_name`, `tool_name`, `tool_url`, `description`, `category`,
`pricing_tier`, `submitter_email`, `newsletter_opt_in`) with **no `action`** and a "Loading CAPTCHA…"
slot — submission needs a solved bot check, so it is George-in-a-browser only. Do not script it.


## Tier 2 — free + do-follow, registration required (George-gated)

Highest-reach first. These are worth George's time; the agent should not sign up.

| Target | Traffic | DS | Submit URL |
|---|---|---|---|
| FutureTools.io | 602 K | 49 | https://futuretools.io/submit-a-tool |
| TOOOLS.design | 185 K | 32 | https://www.toools.design |
| StartupInspire | 11.7 K | 30 | https://www.startupinspire.com/ |
| AppRater | 11.3 K | 15 | https://apprater.net/ |
| AI Agents Directory | 6.5 K | 26 | https://aiagentsdirectory.com/ |
| Startup Fame | 5.2 K | 49 | https://startupfa.me/ |
| Hrefgo | 5 K | 23 | https://hrefgo.com/submit |
| Awesome Indie | 4.1 K | 15 | https://awesomeindie.com |
| Nick Launches | 3 K | 48 | https://nicklaunches.com/ |
| Theres An AI | 1.5 K | 9 | https://theresanai.com |
| Tool Summary | 100 | 3 | https://toolsummary.com/submit-ai-tool |
| LunarList | 50 | 37 | https://www.lunarlist.ai/list-your-tool |
| PeerPush | — | 47 | https://peerpush.net/ |
| LaunchBoard.dev | — | 8 | https://launchboard.dev/ |
| e-SideHustles | 0 | 12 | https://esidehustles.com/submit-a-resource/ |
| CyberSecTools | 0 | 11 | https://cybersectools.com |
| GrowthBoosters.com | 0 | 10 | https://growthboosters.com/product/add |
| launched.tools | ~40 (3rd-party est.) | 51 (their `/stats`) | https://launched.tools/submit |

**launched.tools — inbound invitation 2026-12-07** (`hamza@outreach.launched.tools`, "AIToolsEssentials
on launched.tools (DR 53)"). Free listing and dofollow links check out; the blocking steps are
account creation and a reciprocal badge, both George-lane.

- **Dofollow confirmed, but only on maker submissions.** Verified live 2026-12-07 on four
  maker-submitted listings: `/tools/dopic`, `/tools/brandmov`, `/tools/scrollsonar`,
  `/tools/tooltip-kit` all link the vendor domain with `rel="noopener"` and no `nofollow`
  (the dopic page carries three such links). Editorial listings are nofollow —
  `/tools/elevenlabs` → `rel="nofollow noopener"`. So the mail's "dofollow link" is real for
  the route we would take.
- **Badge-gated.** `/stats` and `/verified`: "Free listing once our badge verifies on your
  site". The alternative is paid ("Launched++", or a badge waiver on the Pro dashboard, which
  `/trust` lists as one of only two things a maker can buy). We do not buy placement.
- **Account-gated.** `/submit` is a sign-in wall (Google OAuth or emailed 6-digit code) →
  George-only under the no-signup rule.
- **No deliverable route — the reply is blocked, not skipped (re-checked 2026-12-07).** The campaign
  came from `hamza@outreach.launched.tools`, and `outreach.launched.tools` has **no MX record**, so a
  reply bounces. The `/contact` page lists `hello@`, `corrections@` and `press@launched.tools`, and
  live `RCPT TO` probes against `route1`/`route2.mx.cloudflare.net` return
  **`550 5.1.1 Address does not exist`** for all three — identical to a random-local-part control —
  so none of the published addresses accepts mail either. Bulk campaign with a working
  `List-Unsubscribe`, and the blocking steps are George's. Revisit once George decides whether a
  third-party "REVIEWED ✓" badge on our site is acceptable — note the ask is the mirror of our own
  badge program, which asks vendors for a single placement rather than a sitewide link.
- **Reach claims are unverified and internally inconsistent.** Mail says DR 53; their `/stats` says
  51 (Ahrefs, Nov 11, 2026); third-party profile `agentlaun.ch` says 46 with ~40
  visits/month. Their own inventory counts disagree too — `/stats` 634 reviewed, sitemap 709
  tool URLs, `/verified` 368. Value here is the dofollow link, not traffic.
- **Not already listed:** `/tools/aitoolsessentials` and `/tools/ai-tools-essentials` both 404,
  and the brand is absent from their 709-URL sitemap.
- **Eligibility is plausible but not assured.** `/trust` auto-rejects "Link farms & doorway
  pages" and "pure GPT wrappers", and says they reject most submissions — but comparison and
  research sites do get in (FideNubi, a cloud-Mac comparison site, is on `/verified`), so a
  review-and-comparison site is not excluded by category. Either outcome is acceptable.
**Note on FutureTools.io:** the 2026-08 pass logged its submit page as a 404; `/submit-a-tool` is
live now (200), so that verdict was a stale path. It is still **not agent-executable**: the form has
no `action` attribute and a "Loading CAPTCHA…" slot, so submission needs a solved bot check — George
in a browser, not a script.

## Already handled

- **SaaSHub** — approved 2026-09-28. Listing completed and verified 2026-09-27 (features,
  platforms, screenshots, description count, Verify click). Do not re-submit or email.

## Evaluated and declined

- **FoundrList** (`foundrlist.com`) — inbound invitation 2026-10-26
  (`ghostyai@foundrlist.com`, Resend/SES campaign). **Declined: neither tier clears
  the "free *and* dofollow" rule.** Verified on the live site the same day:
  - **Free launch — $0 but nofollow.** Permanent product page, one week on the launch
    board, scheduled **at least 4 weeks out**, no card required. Qualifying requires
    either a **FoundrList badge on our site** (a sitewide reciprocal outbound link) or
    upvoting 3 launches and commenting on 1.
  - **Paid launches — dofollow, but purchased.** $29 (7-day featured) / $49 (14-day,
    or $39/wk) / $99 (30-day, or $79/mo), one-time, live the same day; add-ons
    newsletter $25, blog post $99, "SEO Boost… 50 directories" $278, "Boost Pro Max"
    $403, home-feed ads $49–$99. Buying a dofollow link is a link scheme, and the site
    publishes "No pay-to-rank listings" — same answer already given to MemeBurn,
    ToolScout, techsy.io, zplatform.ai and SaaSHub Priority+ ($75).
  - **Submission is account-gated** (`/submit` → `/agent` → `/signup`), so it would be
    George-only regardless.
  - Claims in the mail (DR 73, 100,000+ monthly visitors, 7,000 newsletter founders)
    are **the vendor's own and unverified**; their pricing FAQ says outright "Reach
    numbers on this page are estimates" and that they do not guarantee traffic,
    rankings or AI citations. Domain registered 2025-11-24 (Cloudflare NS), legal
    pages `/legal/privacy`, `/legal/terms`, `/legal/editorial-policy` all 200 —
    a real directory, just not a free dofollow one.
  - Not currently listed there (`/tools/aitoolsessentials` 404, site search returns
    nothing). **No reply sent:** bulk campaign with `List-Unsubscribe`, no question
    that needs an answer, and not submitting *is* the decline. Revisit only if the
    free tier drops the badge requirement **and** turns the site link dofollow.

## Copy assets

SaaSHub holds the submission kit (logo URL, name, tagline, description, image URLs) on any
`/manage/aitoolsessentials/submit/<target>` detail page under "YOUR PRODUCT". Pull from
there rather than rewriting positioning per directory.

Tagline in use:
> Independently verified AI tool reviews, comparisons and weekly pricing snapshots. No pay-to-rank listings.

## Verification recipe

After a submission, fetch the public listing and assert the site link is present. Do not
count the submission until it returns a 200 with the link visible in the rendered page.
