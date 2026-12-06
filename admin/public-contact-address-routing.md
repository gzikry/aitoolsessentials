# Published contact address: where inbound mail actually goes

**Finding, 2026-12-06:** `contact@aitoolsessentials.com` is the address the site publishes — it
appears on `/contact.html`, `/legal/trust.html`, `/legal/privacy.html`, `/legal/terms.html`,
`/legal/corrections.html`, `/legal/about.html`, `/legal/editorial-methodology.html`,
`/legal/testing-protocol.html`, `/legal/affiliate-disclosure.html` and the homepage — but **none of
the mail sent to it reaches the mailbox the mail-operator job reads** (`aitoolsessentials@gmail.com`).

Evidence:

- `aitoolsessentials.com` MX is Porkbun forwarding (`fwd1/fwd2.porkbun.com`, SPF
  `include:_spf.porkbun.com`), so the domain accepts mail and forwards it to a destination configured
  in the Porkbun panel.
- A FlowJam outreach mail addressed to `contact@aitoolsessentials.com` on 2026-12-05 18:43 PT was
  read by George in his own mail client, but IMAP searches of `INBOX`, `[Gmail]/All Mail` (sender
  **and** body text), `Sent Mail`, `Spam` and `Trash` on `aitoolsessentials@gmail.com` return nothing
  for `flowjam`, `umar`, `waseem`, `Runway vs Pika breakdown`, or `to contact@aitoolsessentials.com`.
  Control searches on the same folders (`body formsubmit` = 97 hits, `body auteo` = 13) prove the
  search path works.

## Why it matters

The published address is where the site's own policies point readers for corrections, privacy and
data requests, DMCA/takedown notices, and vendor outreach. If that mail lands in a mailbox the
operator job cannot read:

- a **corrections request** can sit unanswered while the page stays wrong,
- a privacy/data request is invisible until a statutory deadline is already running,
- vendor replies to a hold or a submission sent to `contact@` are never seen as answers,
- and the ledger records "no reply" for threads that did reply, which is exactly the failure the
  dedupe rules exist to prevent.

## Fix (George's lane — Porkbun panel, no credentials needed by the agent)

1. In Porkbun → Email Forwarding for `aitoolsessentials.com`, confirm the destination for
   `contact@`. If it points at a personal inbox, add or repoint a second forward
   (`contact@` → the operator mailbox, or a filter/label forward from the personal inbox).
2. Either way, decide one address the site publishes as the **agent-readable** channel and point the
   policies at it, so the correction/privacy promise and the monitored mailbox are the same place.
3. Until then, treat `contact@` mail as **unseen by the operator job**: a vendor thread that only
   exists there is not "no reply", it is "not read", and must not be recorded as unresponsive.

Do not ask George for credentials: this is a panel setting, and the agent cannot verify it from
outside beyond the MX and the absence of forwarded mail in the Gmail account.
