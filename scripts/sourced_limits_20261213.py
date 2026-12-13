#!/usr/bin/env python3
"""Sourced price, limit, and cancellation blocks fetched 2026-12-13.

Visible on six pages only. Every figure is tied to a vendor URL read that day.
Monthly prices that the fetch did not print are left blank on purpose.
"""
from __future__ import annotations

CHECKED = "2026-12-13"

FF_PRICE = "https://fireflies.ai/pricing"
FF_BILL = "https://guide.fireflies.ai/articles/4475230290-manage-fireflies-account-subscriptions-billing-and-refunds"
OT_PRICE = "https://otter.ai/pricing"
OT_CANCEL = "https://help.otter.ai/hc/en-us/articles/23346776714903-Cancel-an-Otter-subscription"
OT_TERMS = "https://otter.ai/terms-of-service"
EL_PRICE = "https://elevenlabs.io/pricing"
EL_BILL = "https://elevenlabs.io/docs/overview/administration/billing"
EL_PUBLISH = "https://elevenlabs.io/docs/help-center/legal/can-i-publish-the-content-i-generate-on-the-platform"
DE_PRICE = "https://www.descript.com/pricing"
DE_CANCEL = "https://help.descript.com/billing-payments-plans/cancel"
MK_PRICE = "https://www.make.com/en/pricing"
MK_CANCEL = "https://help.make.com/cancel-your-subscription"
N8_PRICE = "https://n8n.io/pricing"
N8_TRIAL = "https://docs.n8n.io/deploy/use-n8n-cloud/start-your-free-trial"
HG_PRICE = "https://www.heygen.com/pricing"
HG_CANCEL = "https://help.heygen.com/en/articles/8304328-how-to-cancel-or-pause-your-heygen-subscription"
HG_REFUND = "https://help.heygen.com/en/articles/8304807-refund-process-and-policy"
SY_PRICE = "https://www.synthesia.io/pricing"
SY_BILL = "https://help.synthesia.io/en/articles/15972027-how-do-i-manage-my-synthesia-plan-and-billing"
SY_REFUND = "https://help.synthesia.io/en/articles/15972602-what-is-synthesia-s-refund-and-billing-policy"
GA_PRICE = "https://gamma.app/pricing"
GA_CANCEL = "https://help.gamma.app/en/articles/8568920-how-do-i-manage-or-cancel-my-gamma-subscription"
GA_DOWN = "https://help.gamma.app/en/articles/15197946-how-do-i-downgrade-my-gamma-subscription"


def L(href: str, label: str) -> str:
    return f'<a href="{href}" target="_blank" rel="external noopener">{label}</a>'


def _also(items: list[str]) -> str:
    lis = "".join(f"<li>{item}</li>" for item in items)
    return (
        "<h2>Other buying decisions checked on 2026-12-13</h2>"
        "<p>These are different jobs. A storage cap, credit, or seat rule on one page does not move to the next.</p>"
        f"<ul>{lis}</ul>"
    )


_ARTICLES = {
    "meetings": '<a href="fireflies-vs-otter-deep-comparison.html">Fireflies vs Otter limits</a>',
    "voice": '<a href="elevenlabs-vs-descript-deep-comparison.html">ElevenLabs vs Descript limits</a>',
    "auto": '<a href="make-vs-n8n-deep-comparison.html">Make vs n8n limits</a>',
    "avatar": '<a href="heygen-vs-synthesia-deep-comparison.html">HeyGen vs Synthesia limits</a>',
}
def _article_also(skip: str) -> str:
    # Article pages must not gain a new /tools/<partner>/ link. That would add an affiliate hop.
    return _also([html for key, html in _ARTICLES.items() if key != skip])


def _tool_also(skip: str) -> str:
    items = [
        '<a href="../../articles/fireflies-vs-otter-deep-comparison.html">Fireflies vs Otter limits</a>',
        '<a href="../../articles/elevenlabs-vs-descript-deep-comparison.html">ElevenLabs vs Descript limits</a>',
        '<a href="../../articles/make-vs-n8n-deep-comparison.html">Make vs n8n limits</a>',
        '<a href="../../articles/heygen-vs-synthesia-deep-comparison.html">HeyGen vs Synthesia limits</a>',
    ]
    if skip != "descript":
        items.append('<a href="../descript/">Descript review</a>')
    if skip != "gamma":
        items.append('<a href="../gamma/">Gamma review</a>')
    return _also(items)


INTRO = (
    "<p>The figures in this section were read from each vendor's own pricing, help, or terms page on "
    "2026-12-13. Where a page showed two prices and only one of them was labeled annual, the table says so. "
    "Where a month-to-month dollar amount was not printed in the fetch, the cell says that, instead of guessing. "
    "Nothing here is a hands-on test of the product.</p>"
)


ARTICLE_EXTRAS: dict[str, str] = {}

ARTICLE_EXTRAS["fireflies-vs-otter-deep-comparison.html"] = f"""
<h2>Prices and limits on 2026-12-13</h2>
{INTRO}
<table class="ledger-table">
<thead><tr><th>Plan</th><th>Prices shown</th><th>Limits that decide the choice</th><th>Source</th></tr></thead>
<tbody>
<tr><td>Fireflies Free</td><td>$0. The card says free forever.</td><td>Card: unlimited transcription (with an asterisk), limited AI summaries, 400 minutes of storage per team, 20 AI credits. Video recording and downloads are listed on Pro, not on Free.</td><td>{L(FF_PRICE, "Fireflies pricing")}</td></tr>
<tr><td>Fireflies Pro</td><td>The card shows $18 and $10 per seat per month. The comparison table labels $10 per seat per month as billed annually. The fetch does not add a sentence that $18 is the month-to-month price.</td><td>Unlimited transcription, unlimited AI summaries, 8,000 minutes of storage per seat, 20 AI credits, video recording, and downloads of transcripts, summaries, and recordings.</td><td>{L(FF_PRICE, "Fireflies pricing")}</td></tr>
<tr><td>Fireflies Business</td><td>The card shows $29 and $19 per seat per month. The comparison table labels $19 per seat per month as billed annually.</td><td>Unlimited storage, 30 AI credits, conversation intelligence, and team analytics for admins. The card says this is everything in Pro plus those items.</td><td>{L(FF_PRICE, "Fireflies pricing")}</td></tr>
<tr><td>Fireflies Enterprise</td><td>$39 per seat per month, marked annual only. The card shows $39 twice.</td><td>Unlimited storage, 50 AI credits, SSO, SCIM, private storage, and custom data retention. HIPAA-ready is listed with a BAA.</td><td>{L(FF_PRICE, "Fireflies pricing")}</td></tr>
<tr><td>Otter Basic</td><td>Free. The page says prices are in USD.</td><td>300 monthly transcription minutes, shared across transcription types, with no rollover. 30 minutes max per conversation. 3 lifetime audio or video imports. 25 most recent conversations. 20 Otter AI Chat queries per user. 1 concurrent meeting. Workspace up to 5 members. Export mp3 and txt.</td><td>{L(OT_PRICE, "Otter pricing")}</td></tr>
<tr><td>Otter Pro</td><td>$16.99 per user per month on the monthly card. $8.33 per user per month on the annual card, labeled save 51%.</td><td>1,200 monthly transcription minutes per user, no rollover. 90 minutes max per conversation. 10 file imports a month. Unlimited storage and unlimited conversation history. 2 concurrent meetings. Export adds pdf, docx, and srt.</td><td>{L(OT_PRICE, "Otter pricing")}</td></tr>
<tr><td>Otter Business</td><td>The monthly card shows $30 and $24 per user per month, with the label 20% off for 3 months or more. The annual card shows $19.99 per user per month, labeled save 33%.</td><td>Unlimited meetings and in-app recordings. Imported-file transcription is 6,000 minutes per user per month. 4 hours max per conversation. 3 concurrent meetings. Up to 25 workspace members.</td><td>{L(OT_PRICE, "Otter pricing")}</td></tr>
<tr><td>Otter Enterprise</td><td>Custom pricing. The annual card does not print a dollar amount.</td><td>Unlimited members. SSO and SCIM require a minimum 100-user license on the comparison table. HIPAA is an add-on.</td><td>{L(OT_PRICE, "Otter pricing")}</td></tr>
</tbody>
</table>
<p>Two Otter prices are easy to misread. The Pro card also shows $8.49 monthly and $4.17 annual, and the page says that offer is valid only with an India-issued credit card. Those are not the standard USD prices in the table. A separate .edu discount on the same page is Otter Pro Annual at $6.67 per month, billed $79.99 annually, and Otter Pro Monthly at $13.59, for an individual student or teacher. The Business monthly buy link includes a code, so treat $24 as the labeled 20% promotion, not as a second list price.</p>
<p>The Fireflies comparison table also has a recording-limit row whose fetched cells did not line up cleanly with the four plan names, so this page does not assign a 2-hour, 3-hour, or 4-hour meeting cap to a named Fireflies plan.</p>
<h2>What the cheaper plan leaves out</h2>
<ul>
<li>Fireflies Free does not list video recording or downloads. Those bullets start on Pro. Free storage is 400 minutes for the whole team, not per seat. {L(FF_PRICE, "Fireflies pricing")}</li>
<li>Fireflies Free AI summaries are labeled limited. Pro and above say unlimited AI summaries. {L(FF_PRICE, "Fireflies pricing")}</li>
<li>Fireflies Pro storage stops at 8,000 minutes per seat. Unlimited storage is a Business and Enterprise line. {L(FF_PRICE, "Fireflies pricing")}</li>
<li>Otter Basic keeps only the 25 most recent conversations, caps a conversation at 30 minutes, and allows 3 file imports ever, not per month. {L(OT_PRICE, "Otter pricing")}</li>
<li>Otter Basic AI Chat is 20 queries per user, with 3 per conversation. Pro is 50 per user. Business is 200. {L(OT_PRICE, "Otter pricing")}</li>
<li>Otter Pro still meters meetings at 1,200 minutes a month and 90 minutes each. Unlimited meetings and a 4-hour cap are Business lines. {L(OT_PRICE, "Otter pricing")}</li>
</ul>
<h2>How to cancel or downgrade</h2>
<p>Fireflies: in the web app go to Settings, then Account. Under Subscriptions, click Cancel on the plan and follow the prompts. Cancellation moves the subscription to Free at the end of the current billing cycle. Paid features stay until then, and existing meetings stay. Business and Enterprise accounts see a downgrade to a lower paid plan as well as cancel. The same article says Fireflies does not offer refunds on subscriptions or AI credit purchases. {L(FF_BILL, "Fireflies billing help")}</p>
<p>Otter: an owner or admin signs in, then opens Account Settings, Billing, Cancel plan. Pick a reason, continue, and confirm Cancel subscription. Cancel at least 24 hours before the next billing date. Paid features last until the period ends, then Basic limits apply. The help article says subscriptions are non-refundable, and it points at the {L(OT_TERMS, "Otter terms")}. App Store and Google Play purchases are canceled in those stores, not in Otter's billing screen. Pausing is a separate control from canceling. {L(OT_CANCEL, "Otter cancel help")}</p>
<h2>Who should skip it</h2>
<ul>
<li>Skip Fireflies Free if the team must keep video or download the recording. Those controls are on the paid cards, and 400 minutes of storage is shared by the team.</li>
<li>Skip Otter Basic if a meeting runs past 30 minutes, you need more than 300 transcription minutes in a month, or you need the transcript from last quarter. Basic keeps 25 conversations.</li>
<li>Skip Otter Pro if several people record at once or meetings run past 90 minutes. The card's concurrent-meeting line is 2, and the conversation cap is 90 minutes. Business is the plan that says 3 concurrent meetings and 4 hours.</li>
</ul>
<h2>Buyer questions</h2>
<h3>What does Fireflies cost per seat?</h3>
<p>On 2026-12-13 the comparison table listed Pro at $10 per seat per month billed annually, Business at $19, and Enterprise at $39 annual only. The plan cards also showed $18 next to $10, and $29 next to $19, without a separate sentence naming the higher figure as the month-to-month price. Free is $0. {L(FF_PRICE, "Fireflies pricing")}</p>
<h3>What does Otter Free include?</h3>
<p>Otter Basic is $0 and includes 300 transcription minutes a month, 30 minutes per conversation, 3 lifetime imports, and the 25 most recent conversations. The page says those minutes do not roll over. {L(OT_PRICE, "Otter pricing")}</p>
<h3>Is Otter cheaper if billed annually?</h3>
<p>The annual card lists Pro at $8.33 per user per month, against $16.99 on the monthly card, and Business at $19.99 per user per month. The monthly Business card also shows a $24 figure labeled 20% off for 3 months or more, next to $30. {L(OT_PRICE, "Otter pricing")}</p>
<h3>Can I get the money back if I cancel?</h3>
<p>Fireflies' billing article says it does not offer refunds on subscriptions or AI credit purchases. Otter's cancel article says subscriptions are non-refundable and tells App Store and Play Store buyers to use those stores' refund rules. {L(FF_BILL, "Fireflies billing help")} {L(OT_CANCEL, "Otter cancel help")}</p>
{_article_also("meetings")}
"""

ARTICLE_EXTRAS["elevenlabs-vs-descript-deep-comparison.html"] = f"""
<h2>Prices and limits on 2026-12-13</h2>
{INTRO}
<table class="ledger-table">
<thead><tr><th>Plan</th><th>Monthly price</th><th>Annual-billed price</th><th>Limits that decide the choice</th><th>Source</th></tr></thead>
<tbody>
<tr><td>ElevenLabs Free</td><td>$0</td><td>The pricing FAQ does not list an annual free tier.</td><td>10,000 credits a month. No commercial license. Non-commercial publishing is allowed if the title attributes ElevenLabs. Images only, up to 3 a day. No credit rollover. 1 full seat.</td><td>{L(EL_PRICE, "ElevenLabs pricing")} {L(EL_BILL, "ElevenLabs billing")} {L(EL_PUBLISH, "ElevenLabs publication rules")}</td></tr>
<tr><td>ElevenLabs Starter</td><td>$6 per month after a $1 first month. The card labels that first month Until Dec 15. The FAQ says the first-month offer can be used once.</td><td>$60 a year, which the FAQ equates to $5 a month. The card also shows $5 a month with 2 months free.</td><td>30,000 credits a month. Commercial license, instant voice cloning, 20 Studio projects. Professional voice cloning is not in this list.</td><td>{L(EL_PRICE, "ElevenLabs pricing")}</td></tr>
<tr><td>ElevenLabs Creator</td><td>$22 per month after an $11 first month. The FAQ says that first-month offer can be used once.</td><td>$220 a year, equated to $18.33 a month.</td><td>121,000 credits a month. Professional voice cloning is listed here, not on Starter.</td><td>{L(EL_PRICE, "ElevenLabs pricing")}</td></tr>
<tr><td>ElevenLabs Pro</td><td>$99 a month. The fetched card does not show a first-month discount on Pro.</td><td>$990 a year, equated to $82.50 a month.</td><td>600,000 credits a month. 44.1 kHz PCM via API and 192 kbps audio are listed on Pro.</td><td>{L(EL_PRICE, "ElevenLabs pricing")}</td></tr>
<tr><td>ElevenLabs Scale</td><td>$299 a month.</td><td>$2,990 a year, equated to $249.17 a month.</td><td>1.8 million credits a month and 3 workspace seats.</td><td>{L(EL_PRICE, "ElevenLabs pricing")}</td></tr>
<tr><td>ElevenLabs Business</td><td>$990 a month.</td><td>$9,900 a year, equated to $825 a month.</td><td>6 million credits a month and 10 workspace seats.</td><td>{L(EL_PRICE, "ElevenLabs pricing")}</td></tr>
<tr><td>Descript Free</td><td>$0. The pricing FAQ says no credit card is required.</td><td>Not a paid annual plan.</td><td>The comparison table lists media time as 60 minutes a month, then 10 hours, 30 hours, and 40 hours. The three larger numbers match the Hobbyist, Creator, and Business cards, so the 60-minute figure is the remaining Free column.</td><td>{L(DE_PRICE, "Descript pricing")}</td></tr>
<tr><td>Descript Hobbyist</td><td>The card shows $24 per person per month beside $16. The Get started link uses selected_interval=year.</td><td>$16 per person per month on that yearly checkout. The page says annual billing saves up to 35% over the monthly plan.</td><td>10 media hours a month, 400 AI credits a month, 1080p export described as watermark-free. 1 person included.</td><td>{L(DE_PRICE, "Descript pricing")}</td></tr>
<tr><td>Descript Creator</td><td>The card shows $35 per person per month beside $24.</td><td>$24 per person per month on the yearly checkout link.</td><td>30 media hours, 800 AI credits, 4K export described as watermark-free, stock media, and top-ups.</td><td>{L(DE_PRICE, "Descript pricing")}</td></tr>
<tr><td>Descript Business</td><td>The card shows $65 per person per month beside $50.</td><td>$50 per person per month on the yearly checkout link.</td><td>40 media hours, 1,500 AI credits, and translate-and-dub in 30+ languages with proofread.</td><td>{L(DE_PRICE, "Descript pricing")}</td></tr>
</tbody>
</table>
<p>ElevenLabs says prices exclude taxes, levies, and duties. Customers in India are charged in INR. Everyone else on that FAQ pays in USD. Paid-plan credits roll over for up to two months, up to 2 times the monthly quota, with the balance capped at 3 times. Rollover does not apply to Free, and it ends if you downgrade or cancel. Top-up credits expire 12 months after purchase. {L(EL_PRICE, "ElevenLabs pricing")}</p>
<p>Descript's page does not print a currency name next to the dollar signs. Enterprise is custom and is not given a public dollar amount. The Free column is not given an AI-credit number on the paid cards, so this page does not invent one. Recording-session hours on the comparison table read 2 hours, then 5, 15, and 25 hours per month, in the same order as the media-hour row.</p>
<h2>What the cheaper plan leaves out</h2>
<ul>
<li>ElevenLabs Free has no commercial license and cannot be used for any commercial purpose. Paid plans include a commercial license, except for Beta Services. Free output can still be published for a non-commercial purpose if the title includes elevenlabs.io or 11.ai. Eleven Music on Free is attributed as Eleven Music instead. Content made outside a paid subscription always needs that attribution when it is shared non-commercially. {L(EL_PUBLISH, "ElevenLabs publication rules")}</li>
<li>Instant voice cloning starts on Starter. Professional voice cloning starts on Creator. Free is 10,000 credits and does not roll credits over. {L(EL_PRICE, "ElevenLabs pricing")}</li>
<li>Starter is one full seat. A third seat is a Scale line (3 seats). Business lists 10. {L(EL_PRICE, "ElevenLabs pricing")}</li>
<li>Descript Hobbyist export is described as 1080p. Creator's card says 4K. Translation with proofread is on the Business card, not Hobbyist. {L(DE_PRICE, "Descript pricing")}</li>
<li>Hobbyist is 10 media hours and 400 AI credits. Creator is 30 hours and 800 credits. A weekly show that passes 10 hours, or that needs top-ups, is past the cheapest paid card. {L(DE_PRICE, "Descript pricing")}</li>
</ul>
<h2>How to cancel or downgrade</h2>
<p>ElevenLabs billing doc, in this order: log in, open the profile menu, choose Subscription, click Billing, then in Modify Plan choose Cancel Plan and Proceed, then Cancel Subscription. Cancellation waits until the end of the billing cycle. The account moves to Free and unused credits are lost. Resume subscription undoes it before the cycle ends. Downgrade is the Downgrade menu in the same Modify Plan section, and it also waits until the cycle ends. The doc says you cannot pause a paid subscription. It does not describe a cash refund. {L(EL_BILL, "ElevenLabs billing")}</p>
<p>Descript help: log in at web.descript.com or the desktop app, open App Settings, pick the right Drive if you own more than one, open the Plan tab, click Change plan, and choose Downgrade to Free to cancel. A reason is required, then Cancel subscription. You stay on the current plan until the billing cycle ends, then the Drive switches to Free. Projects remain. A top-up balance is kept but cannot be used on Free. The original 12-month expiration on that balance still runs. The article does not state a refund window. Each Drive is billed separately. {L(DE_CANCEL, "Descript cancel help")}</p>
<h2>Who should skip it</h2>
<ul>
<li>Skip ElevenLabs Free if the audio will be sold, used in a client project or product, or otherwise published commercially. Keep Free if the publish is non-commercial and the title attributes ElevenLabs as the publication rules require. {L(EL_PUBLISH, "ElevenLabs publication rules")}</li>
<li>Skip ElevenLabs Starter if you need a professional voice clone or more than 30,000 credits. Professional voice cloning is listed on Creator, at 121,000 credits.</li>
<li>Skip Descript Hobbyist if the export has to be 4K, the episode runs past 10 media hours, or you need translation proofread. Those are Creator and Business lines on the pricing cards.</li>
</ul>
<h2>Buyer questions</h2>
<h3>How many ElevenLabs credits are free?</h3>
<p>The pricing FAQ says Free is $0 with 10,000 credits. Starter is 30,000, Creator 121,000, Pro 600,000, Scale 1,800,000, and Business 6,000,000. Credits are shared across products. {L(EL_PRICE, "ElevenLabs pricing")}</p>
<h3>Does ElevenLabs annual billing change the price?</h3>
<p>The same FAQ lists annual prices as $60 Starter, $220 Creator, $990 Pro, $2,990 Scale, and $9,900 Business, which it equates to $5, $18.33, $82.50, $249.17, and $825 a month. It calls that two months free. {L(EL_PRICE, "ElevenLabs pricing")}</p>
<h3>What is the cheapest Descript plan that drops the watermark?</h3>
<p>The Hobbyist card is the first paid card, and it says export 1080p, watermark-free, at $16 per person per month on the yearly checkout or $24 on the other figure printed on the card, with 10 media hours and 400 AI credits. {L(DE_PRICE, "Descript pricing")}</p>
<h3>What happens to credits if I cancel?</h3>
<p>ElevenLabs says unused paid credits are lost when the cancellation takes effect and the workspace drops to Free. Descript says you keep a top-up balance but cannot spend it on Free, and the 12-month expiration keeps running. {L(EL_BILL, "ElevenLabs billing")} {L(DE_CANCEL, "Descript cancel help")}</p>
{_article_also("voice")}
"""

ARTICLE_EXTRAS["make-vs-n8n-deep-comparison.html"] = f"""
<h2>Prices and limits on 2026-12-13</h2>
{INTRO}
<table class="ledger-table">
<thead><tr><th>Plan</th><th>Price printed on the fetch</th><th>Limits that decide the choice</th><th>Source</th></tr></thead>
<tbody>
<tr><td>Make Free</td><td>$0 a month.</td><td>1,000 credits a month. 2 active scenarios. 15-minute minimum gap between scheduled runs. 5-minute maximum scenario run. 5 MB maximum file. 512 MB data transfer. No Make API. Execution logs kept 7 days.</td><td>{L(MK_PRICE, "Make pricing")}</td></tr>
<tr><td>Make Core</td><td>At the 10,000 credits a month setting, the card showed $12 a month and $1.20 per 1,000 credits, with a Save 25% label. A second dollar amount for the other billing period was not printed.</td><td>Unlimited active scenarios. Schedule down to 1 minute. 40-minute maximum run. 100 MB files. Make API at 60 calls a minute. Logs kept 30 days.</td><td>{L(MK_PRICE, "Make pricing")}</td></tr>
<tr><td>Make Pro</td><td>At the same 10,000-credit setting, $21 a month and $2.10 per 1,000 credits, also labeled Save 25%.</td><td>Custom variables, priority execution, full-text execution log search, 250 MB files, API at 120 calls a minute. Yearly credit flexibility, meaning prepaid annual credits expire after 12 months, is listed from Pro up.</td><td>{L(MK_PRICE, "Make pricing")}</td></tr>
<tr><td>Make Teams</td><td>At the same setting, $38 a month and $3.80 per 1,000 credits, labeled Save 25%.</td><td>Teams and team roles. 500 MB files. API at 240 calls a minute. 3 event subscriptions.</td><td>{L(MK_PRICE, "Make pricing")}</td></tr>
<tr><td>Make Enterprise</td><td>Custom. No public dollar amount on the fetch.</td><td>1,000 MB files, API at 1,000 calls a minute, 60-day logs, SSO, overage protection.</td><td>{L(MK_PRICE, "Make pricing")}</td></tr>
<tr><td>n8n Cloud trial</td><td>$0. The pricing FAQ says no credit card for the Cloud trial. A Business-plan trial does require a card.</td><td>Docs: 14 days, Pro features, 1,000 executions, Starter computing power. Pricing FAQ also lists 5 concurrent executions, a 180-second timeout, 1 team project, and 800 Assistant credits. If you do not upgrade, n8n deletes the instance. Workflows can be downloaded for 90 days after the trial ends.</td><td>{L(N8_PRICE, "n8n pricing")} {L(N8_TRIAL, "n8n trial docs")}</td></tr>
<tr><td>n8n Starter</td><td>20 euros a month, billed annually. A month-to-month euro amount was not in the fetched annual view.</td><td>2,500 workflow executions with unlimited steps. 5 concurrent executions. 1 shared project. 1,600 Assistant credits a month. 5-minute max execution on the comparison table. Forum support.</td><td>{L(N8_PRICE, "n8n pricing")}</td></tr>
<tr><td>n8n Pro</td><td>50 euros a month, billed annually. Month-to-month price not printed in that view.</td><td>10,000 executions. The card says up to 50 concurrent executions. The comparison table lists 20 / 50. 3 shared projects. Admin roles. Up to 9,600 Assistant credits. 40-minute max execution.</td><td>{L(N8_PRICE, "n8n pricing")}</td></tr>
<tr><td>n8n Business</td><td>667 euros a month, billed annually. The card says self-hosted only, not n8n Cloud.</td><td>40,000 executions. 6 shared projects. SSO and LDAP. 30 days of insights. Git version control. The FAQ says there is no pro-rata refund.</td><td>{L(N8_PRICE, "n8n pricing")}</td></tr>
</tbody>
</table>
<p>Make's FAQ says most module actions cost 1 credit, credits expire at the end of the term, and extra credits follow the same expiry: one month on a monthly subscription, or the end of the year on an annual Pro or Teams subscription. Free data transfer on the table is 512 MB. The usage-allowance FAQ also says 5 GB of data transfer per 10,000 credits, which is the paid scale, not the Free row. Hosting is listed as AWS in the EU or North America. The page did not name USD in the fetched text. {L(MK_PRICE, "Make pricing")}</p>
<p>n8n prices above are the annual view, in euros, as printed. This page does not convert them. A Community Edition is described as a standard self-hosted build on GitHub, separate from the Cloud prices. Hosted plan data is stored in the EU, on servers in Frankfurt. {L(N8_PRICE, "n8n pricing")}</p>
<h2>What the cheaper plan leaves out</h2>
<ul>
<li>Make Free stops at 2 active scenarios, a 15-minute schedule gap, a 5-minute run, and a 5 MB file. Core removes the scenario cap and moves the schedule to 1 minute and the run cap to 40 minutes. {L(MK_PRICE, "Make pricing")}</li>
<li>Make Free has no API access. Core starts at 60 calls a minute. {L(MK_PRICE, "Make pricing")}</li>
<li>Make credits on Free do not become a second free organization. The cancel article says you can have only one Free organization, and a later canceled organization can be left with no license and no running scenarios. {L(MK_CANCEL, "Make cancel help")}</li>
<li>n8n's Cloud trial is not a standing free plan. The docs say the instance is deleted if you do not upgrade, and you do not need to cancel the trial because no charge happens. {L(N8_TRIAL, "n8n trial docs")}</li>
<li>n8n Starter is forum support, 5 concurrent executions, and one shared project. Admin roles and the higher concurrency line are on Pro. SSO is on Business, and Business is self-hosted only on the card fetched today. {L(N8_PRICE, "n8n pricing")}</li>
</ul>
<h2>How to cancel or downgrade</h2>
<p>Make cancel help, for an Owner or Admin: open Org in the left sidebar, then the Subscription tab in My Plan, click Cancel subscription, give a reason, continue, keep one team if asked, confirm you understand the one-Free-organization rule, and click Cancel subscription. Make emails a confirmation. The paid plan runs until the end of the billing cycle, then switches to Free with the standard 1,000 credits. Unused paid credits are not transferred onto that Free plan. Renew subscription is available if you change your mind before then. {L(MK_CANCEL, "Make cancel help")}</p>
<p>Make's pricing FAQ, not the cancel article, describes a downgrade: scenarios that use higher-plan features stop, the card is charged immediately, the billing cycle restarts, and unused credits move to the new subscription for the next month or year. The cancel article itself does not state a cash refund. {L(MK_PRICE, "Make pricing")}</p>
<p>n8n's pricing FAQ says a monthly Business subscription can be canceled any time and ends at the close of the billing cycle. An annual commitment ends at the end of the annual term. n8n does not offer pro-rata refunds. The Cloud trial docs say you do not cancel the trial. It expires, no charge is made, and the instance is deleted. A click-by-click cancel path for Starter and Pro was not in the pages fetched today, so it is not invented here. The pricing FAQ is the source for the Business rule. {L(N8_PRICE, "n8n pricing")} {L(N8_TRIAL, "n8n trial docs")}</p>
<h2>Who should skip it</h2>
<ul>
<li>Skip Make Free if you need more than two live scenarios, a schedule tighter than every 15 minutes, or a file over 5 MB. Those caps are on the Free column of the comparison table.</li>
<li>Skip n8n Cloud if you need the Business card. That card says self-hosted only. The Cloud plans in the fetch are the trial, Starter, and Pro.</li>
<li>Skip n8n's trial as a place to keep production data. The docs say the instance is deleted when the 14 days end unless you upgrade, with 90 days to download workflows.</li>
</ul>
<h2>Buyer questions</h2>
<h3>What is Make's free credit cap?</h3>
<p>The Free card says 1,000 credits a month. The FAQ says most actions cost 1 credit, and Free credits are the standard allowance after a paid plan ends. {L(MK_PRICE, "Make pricing")} {L(MK_CANCEL, "Make cancel help")}</p>
<h3>Does Make show a monthly and an annual price?</h3>
<p>The fetch showed a monthly/annual control and one set of prices at 10,000 credits: Core $12, Pro $21, Teams $38 a month, each with Save 25%. It did not print the other period's dollar amount, so this page does not calculate it. {L(MK_PRICE, "Make pricing")}</p>
<h3>What does n8n charge for?</h3>
<p>The pricing page says an execution is one run of the whole workflow, not a per-step charge. Starter is 2,500 executions at 20 euros a month billed annually. Pro is 10,000 at 50 euros a month billed annually. {L(N8_PRICE, "n8n pricing")}</p>
<h3>Will n8n refund an annual plan?</h3>
<p>The pricing FAQ says n8n does not offer pro-rata refunds. A monthly Business plan ends at the close of the cycle. An annual plan ends at the end of the term. {L(N8_PRICE, "n8n pricing")}</p>
{_article_also("auto")}
"""

ARTICLE_EXTRAS["heygen-vs-synthesia-deep-comparison.html"] = f"""
<h2>Prices and limits on 2026-12-13</h2>
{INTRO}
<table class="ledger-table">
<thead><tr><th>Plan</th><th>Monthly price</th><th>Annual-billed price</th><th>Limits that decide the choice</th><th>Source</th></tr></thead>
<tbody>
<tr><td>HeyGen Free</td><td>$0 a month. No credit card, according to the pricing FAQ.</td><td>Not listed as an annual paid plan.</td><td>3 videos a month, watermarked, up to 1 minute each. 30+ languages. 1 custom video avatar and 500+ stock avatars. Up to 3 photo avatars. Motion control 3 uses a month. 1 seat. Export resolution cell for Free is blank on the comparison table.</td><td>{L(HG_PRICE, "HeyGen pricing")}</td></tr>
<tr><td>HeyGen Creator</td><td>$29 a month. The FAQ states this figure.</td><td>The same FAQ says $24 a month if you pay annually. The yearly toggle also says 2 months free, without a second printed total for Pro or Business.</td><td>600 credits. 1080p export. Branding removed. 175+ languages. Up to 10 hours of text to speech. Videos up to 30 minutes. Monthly unused credits roll over for one more month.</td><td>{L(HG_PRICE, "HeyGen pricing")}</td></tr>
<tr><td>HeyGen Pro</td><td>Starts at $49 a month for 1,000 credits. The FAQ says tiers run to 100,000 credits a month at $4,300. Features stay the same across those tiers.</td><td>A Pro annual dollar amount was not printed. The yearly control says 2 months free.</td><td>4K export. 30-minute videos. 16+ hours of text to speech. 1 professional voice clone listed as included.</td><td>{L(HG_PRICE, "HeyGen pricing")}</td></tr>
<tr><td>HeyGen Business</td><td>$149 a month for 1,500 credits, plus $20 per seat per month.</td><td>Not printed as a separate annual total on the fetch.</td><td>Videos up to 60 minutes. 5 custom video avatars. Shared workspace, SAML/SSO, SCORM export. 1+ seats on the comparison table.</td><td>{L(HG_PRICE, "HeyGen pricing")}</td></tr>
<tr><td>Synthesia Basic</td><td>$0 a month.</td><td>Not an annual paid plan.</td><td>500 credits a month, 10 minutes of Studio video or dubbing, 3 survey responses, and 1 Syren video described as a limited promo. Syren videos capped at 3 minutes. Watermark. Downloads and logo removal are listed on Starter, not Basic.</td><td>{L(SY_PRICE, "Synthesia pricing")}</td></tr>
<tr><td>Synthesia Starter</td><td>The card shows $9 for the first month, then $19 a month, with 1,250 credits a month.</td><td>$14 a month, $168 billed yearly, with 15,000 credits a year.</td><td>Download, logo removal, no 3-minute Syren cap, 125+ avatars, 3 guests.</td><td>{L(SY_PRICE, "Synthesia pricing")}</td></tr>
<tr><td>Synthesia Pro</td><td>List price on the 2026-12-13 page: $49 the first month, then $89 a month. A promo-only layer and the banner price the 6,000-credit tier at $19 the first month, then the same $89.</td><td>List price: $59 a month, $708 billed yearly. The promo layer shows $44 a month, $528 billed yearly.</td><td>6,000 credits a month, or 72,000 credits a year on the annual card. 5 personal avatars, 180+ stock avatars, 5 guests, interactive video. The promo is the first billing period only, then the standard rate, through 10:00 GMT on 21 December 2026.</td><td>{L(SY_PRICE, "Synthesia pricing")}</td></tr>
</tbody>
</table>
<p>HeyGen's FAQ says monthly unused credits roll over for one more month, while annual credits accumulate until the renewal date. Credits do not carry over after cancellation. The credit cost of a video is not a fixed number. It varies by model, duration, and complexity. {L(HG_PRICE, "HeyGen pricing")}</p>
<p>Fetched 2026-12-13 from the Synthesia pricing page. The comparison-table markup lists Pro at $49 the first month, then $89 a month, and $59 a month ($708 billed yearly). A promo-only layer, labeled limited time, and the banner "Get Pro from $19" put $19 on the first month of the 6,000-credit tier, with an annual promo of $44 a month ($528 billed yearly). The printed offer runs from 11:00 GMT on 9 December 2026 to 10:00 GMT on 21 December 2026, for new customers and free-plan users upgrading, and then renews at the standard rate. A holiday banner also said Team from $29. That banner is not the standing Team list price. The billing help article says an extra Team member on annual billing is $240 a year, written as $20 times 12. {L(SY_PRICE, "Synthesia pricing")} {L(SY_BILL, "Synthesia billing help")}</p>
<h2>What the cheaper plan leaves out</h2>
<ul>
<li>HeyGen Free videos are watermarked, limited to 3 a month, and limited to 1 minute. 1080p without branding starts on Creator. {L(HG_PRICE, "HeyGen pricing")}</li>
<li>HeyGen Free lists 30+ languages. Creator lists 175+ languages and dialects. {L(HG_PRICE, "HeyGen pricing")}</li>
<li>HeyGen Creator is 1 seat and 30 minutes per video. A shared workspace, SSO, and 60-minute videos are Business lines. Extra seats on Business are $20 a month. {L(HG_PRICE, "HeyGen pricing")}</li>
<li>Synthesia Basic cannot download, and videos carry a watermark. Starter is where download and logo removal appear. After a paid plan ends, the billing article says you lose access to the videos unless you exported them. {L(SY_PRICE, "Synthesia pricing")} {L(SY_BILL, "Synthesia billing help")}</li>
<li>Synthesia Starter is 1,250 credits a month, or 15,000 a year on the annual card. Pro is 6,000 a month or 72,000 a year. Personal avatars are listed as 5 on Pro, not on the Basic card. {L(SY_PRICE, "Synthesia pricing")}</li>
</ul>
<h2>How to cancel or downgrade</h2>
<p>HeyGen desktop help: click your profile in the bottom-left, open Settings, open Plan and Billing, open the arrow next to Manage Billing, then Cancel Plan or Pause Plan, and confirm. Cancel takes effect at the end of the current cycle, including the rest of a paid year. Unused months on an annual plan are not prorated or automatically refunded. Pause postpones the next charge by 30 days, switches the account to Free while paused, and expires the credit balance. Pausing is desktop-only. Add-ons are not removed on their own. Canceling the subscription cancels the whole plan. The refund article says payments are generally non-refundable. HeyGen and Google Play purchases may be refunded within 15 days, and Apple within 14 days, with web refunds reviewed case by case and possibly refused if a significant amount of credits was used. {L(HG_CANCEL, "HeyGen cancel help")} {L(HG_REFUND, "HeyGen refund help")}</p>
<p>Synthesia billing help: profile icon, Account info, Billing. Downgrade plan takes effect at the next billing period. If Downgrade is missing, contact support. Cancel, on Starter, Pro, and Team: three-dot menu, Cancel your subscription, then confirm. Enterprise with a signed order form goes through the account team. Access lasts until the period ends, then you lose access to Synthesia and to every video in the account. Export before that date. A mistaken cancel can be reviewed if you contact support within 48 hours. The refund article says purchases are non-cancelable and non-refundable except where the contract says otherwise, including if you forgot to cancel before renewal. Removing a Team seat does not produce a refund or a proration credit. {L(SY_BILL, "Synthesia billing help")} {L(SY_REFUND, "Synthesia refund help")}</p>
<h2>Who should skip it</h2>
<ul>
<li>Skip HeyGen Free if the video must be longer than 1 minute, must be free of the HeyGen watermark, or must be one of more than 3 videos in a month.</li>
<li>Skip HeyGen Creator if several people need seats or a video runs past 30 minutes. Business is the card with $20 extra seats and a 60-minute video cap.</li>
<li>Skip Synthesia Basic if you need a downloadable file. Download is a Starter line, and the cancel article says videos in the account are not available after the paid period ends.</li>
</ul>
<h2>Buyer questions</h2>
<h3>What does HeyGen Free allow?</h3>
<p>The pricing FAQ says up to 3 videos a month, no credit card. The plan card adds a watermark and a 1-minute cap. {L(HG_PRICE, "HeyGen pricing")}</p>
<h3>Is HeyGen Creator cheaper on an annual plan?</h3>
<p>The pricing FAQ says Creator is $29 a month, or $24 a month if you pay annually. It does not print a Pro or Business annual total. Those cards show $49 and $149 a month. {L(HG_PRICE, "HeyGen pricing")}</p>
<h3>What is Synthesia's price after the first month?</h3>
<p>On the 2026-12-13 pricing page, Starter is $9 for the first month, then $19 a month, or $14 a month at $168 a year. Pro's list price is $49 for the first month, then $89 a month, or $59 a month at $708 a year. The $19 first month, and $44 a month ($528 a year), are the holiday price on the 6,000-credit tier and the banner, not the list price. That offer runs until 10:00 GMT on 21 December 2026, then renews at the standard rate. {L(SY_PRICE, "Synthesia pricing")}</p>
<h3>Do I get a refund if I cancel?</h3>
<p>HeyGen's refund article says payments are generally non-refundable, with a 15-day window for HeyGen and Google Play purchases and 14 days for Apple. Synthesia's refund article says purchases are non-refundable, including when you did not use the subscription. {L(HG_REFUND, "HeyGen refund help")} {L(SY_REFUND, "Synthesia refund help")}</p>
{_article_also("avatar")}
"""


def _gamma_table() -> str:
    return f"""
<table class="ledger-table">
<thead><tr><th>Plan</th><th>Price printed</th><th>Annual bill</th><th>Limits that decide the choice</th><th>Source</th></tr></thead>
<tbody>
<tr><td>Free</td><td>$0. No credit card required.</td><td>Not an annual paid plan.</td><td>400 credits at signup. The FAQ says they do not refill. Up to 10 slides per prompt. Export to PDF, PPTX, PNG, and Google Slides is listed on Free.</td><td>{L(GA_PRICE, "Gamma pricing")}</td></tr>
<tr><td>Plus</td><td>$9 USD a month on the annual view. A month-to-month checkout price was not printed.</td><td>$108 billed annually.</td><td>1,500 monthly credits. Up to 100 slides per prompt. Removes Gamma branding. Advanced AI image models. The FAQ says unused paid credits roll over up to 2 times the monthly amount, so Plus can hold 3,000.</td><td>{L(GA_PRICE, "Gamma pricing")}</td></tr>
<tr><td>Pro</td><td>$18 USD a month on the annual view. Month-to-month checkout price not printed.</td><td>$216 billed annually.</td><td>4,000 monthly credits. The higher image models named on the pricing page, custom branding, analytics, and up to 10 custom domains.</td><td>{L(GA_PRICE, "Gamma pricing")}</td></tr>
<tr><td>Ultra</td><td>$90 USD a month on the annual view. Month-to-month checkout price not printed.</td><td>$1,080 billed annually.</td><td>20,000 monthly credits. Most advanced text, image, and video models. Up to 100 custom domains.</td><td>{L(GA_PRICE, "Gamma pricing")}</td></tr>
</tbody>
</table>
<p>The page says you can save up to 28% with annual billing and that taxes may apply. It does not print the month-to-month dollar amounts, so they are not calculated here. The FAQ mentions Business at 10,000 credits per seat per month and does not print a Business dollar price on the individual view fetched today. The API is listed as available on all plans and it spends AI credits. Credit use varies by model and prompt length, so the monthly credit number is not a fixed number of decks. {L(GA_PRICE, "Gamma pricing")}</p>
"""


def _descript_table() -> str:
    return f"""
<table class="ledger-table">
<thead><tr><th>Plan</th><th>Prices on the card</th><th>Limits that decide the choice</th><th>Source</th></tr></thead>
<tbody>
<tr><td>Free</td><td>$0. The FAQ says no credit card is required to record, edit, and mix.</td><td>Comparison table media row: 60 minutes a month, then 10 hours, 30 hours, and 40 hours. The last three match the paid cards, so 60 minutes is the Free column. No AI-credit number is printed for Free on the paid cards.</td><td>{L(DE_PRICE, "Descript pricing")}</td></tr>
<tr><td>Hobbyist</td><td>$16 and $24 per person per month. Get started links to checkout with selected_interval=year. The page says annual billing saves up to 35% over the monthly plan.</td><td>10 media hours, 400 AI credits, 1080p export described as watermark-free. 1 person. Underlord access.</td><td>{L(DE_PRICE, "Descript pricing")}</td></tr>
<tr><td>Creator</td><td>$24 and $35 per person per month, with the same yearly checkout parameter.</td><td>30 media hours, 800 AI credits, 4K watermark-free export, stock media library, top-ups.</td><td>{L(DE_PRICE, "Descript pricing")}</td></tr>
<tr><td>Business</td><td>$50 and $65 per person per month, with the same yearly checkout parameter.</td><td>40 media hours, 1,500 AI credits, translate and dub in 30+ languages with proofread, top-ups.</td><td>{L(DE_PRICE, "Descript pricing")}</td></tr>
<tr><td>Enterprise</td><td>Custom. No public dollar amount.</td><td>AI credits and media hours sized to the team. Brand Studio is described on the enterprise block.</td><td>{L(DE_PRICE, "Descript pricing")}</td></tr>
</tbody>
</table>
<p>The lower figure on each paid card sits on a button that already selects a yearly interval, and the page's own savings line is up to 35% versus monthly. This page still labels both numbers as printed, because the card does not spell out monthly versus annual in a sentence next to each figure. Recording-session hours on the comparison table are 2 hours, then 5, 15, and 25 hours per month, in the same order as the media row. Web-link export duration on that table is 1 hour, 1 hour, 3 hours, and 3 hours in that same order. The page does not name a currency beside the dollar sign.</p>
"""


TOOL_LEADS = {
    "descript": (
        "Pay for Descript only if you will edit by cutting the transcript and you can live with a media-hour cap. "
        "The free plan is the short allowance on the pricing table. The cheapest paid plan is the first one that "
        "says watermark-free 1080p. If you need 4K, translation with proofread, or a much larger media allowance, "
        "that cheapest paid plan is the wrong one. Read the dated table below before you pick a seat."
    ),
    "gamma": (
        "Pay for Gamma only if the deck has to outlive the free starter credits. Those credits do not refill. "
        "The cheapest paid plan is the one that removes Gamma branding, and the price printed today is the annual bill, "
        "not a separate month-to-month figure. If you need custom branding, analytics, or a much larger credit pool, "
        "that cheapest plan is the wrong one. The table below is what the pricing page showed on 2026-12-13."
    ),
}

TOOL_SECTIONS = {
    "descript": f"""
<h2>Prices and limits on 2026-12-13</h2>
{INTRO}
{_descript_table()}
<h2>What the cheaper plan leaves out</h2>
<ul>
<li>The Free card does not say watermark-free. Hobbyist is the first card that says 1080p, watermark-free. {L(DE_PRICE, "Descript pricing")}</li>
<li>Hobbyist is 10 media hours and 400 AI credits a month. Creator's card is 30 hours, 800 credits, and 4K. {L(DE_PRICE, "Descript pricing")}</li>
<li>Translation with proofread is on the Business card, at 40 media hours and 1,500 AI credits, not on Hobbyist. {L(DE_PRICE, "Descript pricing")}</li>
<li>Top-ups for more media hours and AI credits are listed on Creator and Business, not on the Hobbyist bullets. {L(DE_PRICE, "Descript pricing")}</li>
<li>A top-up balance survives cancellation but cannot be spent while the Drive is on Free. The 12-month expiration keeps running. {L(DE_CANCEL, "Descript cancel help")}</li>
</ul>
<h2>How to cancel or downgrade</h2>
<p>From Descript's help article, fetched 2026-12-13: log in at web.descript.com or open the desktop app. Open App Settings with Command or Control plus comma. If you own more than one Drive, pick the Drive in the sidebar. Open the Plan tab and click Change plan. Choose the plan you want, or Downgrade to Free to cancel. Select a reason, then Cancel subscription, and follow the prompts until the confirmation message. You stay on the paid plan until the billing cycle ends. Projects remain accessible. You can upgrade again from subscription settings. The article does not state a refund amount or a refund window. If charges continue, the article says to check other Drives, because each Drive has its own plan. {L(DE_CANCEL, "Descript cancel help")}</p>
<h2>Who should skip it</h2>
<ul>
<li>Skip the free plan if the video has to leave without a watermark or the media runs past the 60-minute column on the comparison table.</li>
<li>Skip Hobbyist if the delivery format is 4K or the month of media is more than 10 hours. Those figures are on the Creator card.</li>
<li>Skip Hobbyist and Creator if you need translation proofread. That bullet is on Business, at $50 and $65 per person per month on the card.</li>
</ul>
{_tool_also("descript")}
""",
    "gamma": f"""
<h2>Prices and limits on 2026-12-13</h2>
{INTRO}
{_gamma_table()}
<h2>What the cheaper plan leaves out</h2>
<ul>
<li>Free credits are 400 at signup and do not refill. Plus is 1,500 a month. You cannot treat the free grant as a monthly allowance. {L(GA_PRICE, "Gamma pricing")}</li>
<li>Free generation is up to 10 slides per prompt. Plus says up to 100. {L(GA_PRICE, "Gamma pricing")}</li>
<li>Removing Gamma branding is a Plus line. Custom branding, analytics, and 10 custom domains are Pro lines, at 4,000 credits. {L(GA_PRICE, "Gamma pricing")}</li>
<li>The most advanced text, image, and video models, and 100 custom domains, are Ultra, at 20,000 credits. {L(GA_PRICE, "Gamma pricing")}</li>
<li>A downgrade does not refund the current period. Moving all the way to Free is a cancellation, not a downgrade option. {L(GA_DOWN, "Gamma downgrade help")}</li>
</ul>
<h2>How to cancel or downgrade</h2>
<p>Cancel, from the help article: open Settings in the left sidebar (on a phone, open the three-line menu first). Confirm the workspace is the paid one. Click Billing. At the bottom, click Cancel subscription. If that control is greyed out, you are not the billing admin. The subscription stays active until the end of the current period, then the workspace shows Free. To avoid the next charge, the article says to cancel at least 30 days before the renewal date, and you have 30 days from an auto-renewal notice. Canceling does not automatically refund. If you subscribed within the last 3 days and have not passed the plan's credit-usage threshold, the article says you may be eligible and should ask. It does not print the threshold number. {L(GA_CANCEL, "Gamma cancel help")}</p>
<p>Downgrade, from the separate article: open the workspace menu, choose Manage billing, or Settings then Billing. Click View all plans, pick a lower plan, and click Confirm downgrade. The order they use is Ultra, then Pro, then Plus. Free is not in that list. The change waits until the current period ends. On an annual plan that means the rest of the year. No proration and no refund. Only one scheduled change at a time. {L(GA_DOWN, "Gamma downgrade help")}</p>
<h2>Who should skip it</h2>
<ul>
<li>Skip Free if the deck needs more than the one-time 400 credits or more than 10 slides from a prompt. Those credits do not refill.</li>
<li>Skip Plus if the deck needs your own branding, analytics, or more than 1,500 credits in a month. Those are Pro lines, and Plus rollover stops at 3,000 credits.</li>
<li>Skip a month-to-month assumption. The prices printed on the fetch were the annual view, $108, $216, and $1,080 a year. The page did not print the other checkout price.</li>
</ul>
{_tool_also("gamma")}
""",
}

TOOL_FAQS = {
    "descript": [
        (
            "What does Descript Free include?",
            "The pricing page lists Free at $0 and says no credit card is required. The comparison table's media row is 60 minutes a month, then 10, 30, and 40 hours. The last three match the paid cards, so the 60-minute figure is the Free column. "
            f'{L(DE_PRICE, "Descript pricing")}',
        ),
        (
            "What does the cheapest paid Descript plan cost?",
            "The Hobbyist card shows $16 and $24 per person per month. The button uses a yearly checkout interval. The card includes 10 media hours, 400 AI credits, and 1080p export described as watermark-free. "
            f'{L(DE_PRICE, "Descript pricing")}',
        ),
        (
            "Is Descript cheaper on an annual plan?",
            "The pricing page says annual billing saves up to 35% over the monthly plan. Each paid card prints two per-person figures, and the Get started link selects a yearly interval. This page does not invent a third price. "
            f'{L(DE_PRICE, "Descript pricing")}',
        ),
        (
            "How do I cancel Descript?",
            "Open App Settings, pick the Drive, open Plan, click Change plan, and choose Downgrade to Free. You keep the paid plan until the billing cycle ends. The help article does not state a refund window. A top-up balance stays, but you cannot spend it on Free. "
            f'{L(DE_CANCEL, "Descript cancel help")}',
        ),
    ],
    "gamma": [
        (
            "Does Gamma's free plan refill?",
            "No. The pricing FAQ says the Free plan includes 400 starter credits that do not refill. Plus, Pro, and Ultra include 1,500, 4,000, and 20,000 credits a month. "
            f'{L(GA_PRICE, "Gamma pricing")}',
        ),
        (
            "What is Gamma's annual price?",
            "On the annual view fetched 2026-12-13, Plus is $9 USD a month and $108 billed annually, Pro is $18 and $216, and Ultra is $90 and $1,080. The page says annual billing saves up to 28%. It does not print the month-to-month dollar amounts. "
            f'{L(GA_PRICE, "Gamma pricing")}',
        ),
        (
            "Can I export a Gamma deck on the free plan?",
            "The Free card lists export to PDF, PPTX, PNG, and Google Slides. Removing Gamma branding is listed on Plus, not on Free. "
            f'{L(GA_PRICE, "Gamma pricing")}',
        ),
        (
            "How do I cancel or downgrade Gamma?",
            "Cancel from Settings, then Billing, then Cancel subscription. You keep the paid period, and a refund is not automatic. A downgrade to Plus or Pro waits until the period ends and does not refund it. Moving to Free is a cancellation, not a downgrade option. "
            f'{L(GA_CANCEL, "Gamma cancel help")} {L(GA_DOWN, "Gamma downgrade help")}',
        ),
    ],
}
