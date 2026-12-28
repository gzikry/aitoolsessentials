#!/usr/bin/env python3
"""Print actionable new AIToolsEssentials mail, and re-alert unanswered alerts.

A message is alerted once. If no reply appears in mail-automation-sends.log,
it is re-alerted after 24 hours so an alerted-but-unanswered message cannot
stay silent forever.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ACCOUNT = "aitools"
SPAM = "[Gmail]/Spam"
TRASH = "[Gmail]/Trash"
# All Mail covers the inbox; Spam catches misfiled form submissions; Trash matters
# because Gmail files some outbound mail and bounce replies there, which otherwise
# hides dead recipient domains indefinitely.
FOLDERS = ["[Gmail]/All Mail", SPAM, TRASH]
SELF = "aitoolsessentials@gmail.com"
# Every address we send *as*. Verification requests go out from the site's
# forwarder alias, and Gmail files a copy of each in All Mail; without this the
# monitor treats our own outbound mail as incoming and re-alerts on it.
#
# `weekly@news.aitoolsessentials.com` is the newsletter's From address. Its only
# mail into this mailbox is the double opt-in confirmation we trigger ourselves
# when exercising the signup path — three of those fired as "actionable" on
# 2026-10-17. Scoped by exact address, not by domain: bounces for newsletter
# recipients arrive from mailer-daemon and stay actionable.
SELF_ALIASES = {
    SELF,
    "contact@aitoolsessentials.com",
    "weekly@news.aitoolsessentials.com",
}
ROOT = Path(__file__).resolve().parents[1]
SEND_LOG = ROOT / "mail-automation-sends.log"
STATE = Path.home() / ".local" / "state" / "aitoolsessentials" / "hourly-mail.json"

# Platform lifecycle/marketing drips that are never actionable on their own. Matched on the
# exact sender AND subject, deliberately — NOT by sender alone. Connectively sends its actual
# keyword/opportunity alerts from `community@connectively.us`, which is the one feed the
# journalist monitor exists to catch, so silencing the sender would blind the monitor.
# Observed onboarding drips 2026-09-03 → 2026-09-18: "Welcome to Connectively!" (Trash),
# "Verify Your Email on Connectively" (Trash, support@), "Create your Profile + best
# practices" (Trash), "Answer questions, get featured" (Trash), "Monitor Every Press
# Opportunity in One Place" (Trash), and "Checking in" (INBOX) — the last one raised this
# alert. Four of the six were already auto-filed to Trash. An unrecognised new subject still
# alerts, which is correct: a real query must never be suppressed, and an unknown drip costs
# one line of review to add here.
LIFECYCLE_DRIP_SUBJECTS = {
    ("community@connectively.us", "checking in"),
    ("community@connectively.us", "welcome to connectively!"),
    ("community@connectively.us", "create your profile + best practices"),
    ("community@connectively.us", "answer questions, get featured"),
    ("community@connectively.us", "monitor every press opportunity in one place"),
    ("support@connectively.us", "verify your email on connectively"),
}


def himalaya(*args: str) -> subprocess.CompletedProcess[str]:
    # Gmail IMAP occasionally stalls far past 90s on a fresh TLS handshake plus a
    # 100-envelope fetch; a single transient stall used to surface as
    # "MAIL MONITOR ERROR" and a non-zero exit with no mail problem at all
    # (observed 2026-10-20 02:35 UTC on the [Gmail]/All Mail listing). Retry once
    # on timeout, and keep the generous per-attempt budget. A genuine outage still
    # fails twice and stays visible.
    last_error: subprocess.TimeoutExpired | None = None
    for _attempt in (1, 2):
        try:
            return subprocess.run(
                ["himalaya", *args],
                capture_output=True,
                text=True,
                timeout=240,
            )
        except subprocess.TimeoutExpired as exc:
            last_error = exc
    assert last_error is not None
    raise last_error


def list_messages(folder: str) -> list[dict]:
    result = himalaya(
        "envelope", "list", "--account", ACCOUNT,
        "--folder", folder, "--page", "1", "--page-size", "100",
        "--output", "json",
    )
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or "himalaya envelope list failed")
    messages = json.loads(result.stdout)
    for message in messages:
        message["_folder"] = folder
    return messages


def fingerprint(message: dict) -> str:
    """Stable identity for a message: sender + subject + date.

    Deliberately excludes the folder and the IMAP sequence id. Both are unstable
    for the *same* message: Gmail refiles mail between folders (a bounce can sit in
    Trash while its original lives in All Mail), and IMAP ids are per-folder UIDs,
    so one message has a different id in every folder it appears in. Including
    either made already-handled mail re-alert — the failure that produced a run of
    21 stale "actionable" items.

    Known and accepted limitation: two *distinct* messages that share a sender, a
    subject and the same minute collapse to one key, because himalaya's envelope
    date has minute resolution and carries no Message-ID. That is safe here — an
    alert is a notification aid, not the source of truth: every run re-lists the
    whole mailbox and dedupes against the hold ledger, so a collapsed duplicate
    cannot cause a missed action.
    """
    sender = (message.get("from") or {}).get("addr", "").lower()
    return "|".join([
        sender,
        (message.get("subject") or "").strip(),
        message.get("date") or "",
    ])


def bounce_detail(folder: str, message_id: str) -> str:
    """Extract the failed recipient and delivery status from a DSN.

    The bounced address is not in the envelope ``To:`` — it lives inside the
    attached ``message/delivery-status`` / ``message/rfc822`` parts, so the
    message has to be exported and parsed rather than grepped.
    """
    try:
        result = himalaya(
            "message", "export", str(message_id),
            "--account", ACCOUNT, "--folder", folder, "--full",
        )
        if result.returncode:
            return ""
        import email
        from email import policy
        msg = email.message_from_string(result.stdout, policy=policy.default)
        recipients: list[str] = []
        actions: list[str] = []
        statuses: list[str] = []
        for part in msg.walk():
            if part.get_content_type() == "message/delivery-status":
                payload = part.get_payload()
                if not isinstance(payload, list):
                    continue
                for sub in payload:
                    if not hasattr(sub, "get"):
                        continue
                    recipient = sub.get("Final-Recipient") or sub.get("Original-Recipient")
                    if recipient:
                        recipients.append(str(recipient).split(";")[-1].strip())
                    if sub.get("Action"):
                        actions.append(str(sub.get("Action")))
                    if sub.get("Status"):
                        statuses.append(str(sub.get("Status")))
        if not recipients:
            body = msg.get_body(preferencelist=("plain",))
            text = body.get_content() if body else ""
            for line in text.splitlines():
                if "delivering your message to" in line:
                    recipients.append(line.split("delivering your message to")[-1].strip().rstrip("."))
                    break
        fields = []
        if recipients:
            fields.append("Recipient: " + ", ".join(dict.fromkeys(recipients)))
        if actions:
            fields.append("Action: " + ", ".join(dict.fromkeys(actions)))
        if statuses:
            fields.append("Status: " + ", ".join(dict.fromkeys(statuses)))
        return " ".join(fields)
    except Exception:
        return ""


def disposition(message: dict) -> tuple[bool, str]:
    sender = (message.get("from") or {}).get("addr", "").lower()
    subject = (message.get("subject") or "").strip()
    lower = subject.lower()

    # Outbound mail we sent is never actionable, whichever address we sent it as.
    if sender in SELF_ALIASES:
        return False, ""
    # Bounces and delivery delays matter whatever folder Gmail filed them to.
    if sender in {"mailer-daemon@googlemail.com", "mailer-daemon@gmail.com"}:
        detail = bounce_detail(message.get("_folder") or FOLDERS[0], message.get("id"))
        if "delay" in lower:
            # A Delay is a retry notice, not a verdict: it becomes a Failure
            # later if the recipient is genuinely unreachable. Worth diagnosing,
            # never worth declaring a recipient dead on its own.
            reason = (
                "Delivery DELAY (not final — a Failure may follow). "
                "Resolve MX for the recipient domain before concluding anything."
            )
        else:
            reason = (
                "Delivery FAILURE (final). Inspect the recipient and error; "
                "do not retry unless a working address exists."
            )
        return True, f"{reason} {detail}".strip()
    if sender == "submissions@formsubmit.co":
        if "audit" in lower or "intake" in lower:
            return True, "New AI Stack Audit intake — review and respond within 24 hours."
        if "tool" in lower:
            return True, "New vendor submission — verify the product before publishing."
        if "test" in lower or "report" in lower:
            return True, "New community test report — verify before publishing."
        return True, "New website form submission — review the details."

    # Mail in Spam or Trash is only actionable from senders we already trust, or
    # when it is a real reply. Plain junk must stay silent or the monitor becomes noise.
    folder = message.get("_folder")
    if folder in (SPAM, TRASH):
        if lower.startswith("re:") or lower.startswith("fw:"):
            return True, "A correspondent replied — read the full thread and respond if needed."
        return False, ""

    if lower.startswith("re:") or lower.startswith("fw:"):
        return True, "A correspondent replied — read the full thread and respond if needed."
    if (sender, lower) in LIFECYCLE_DRIP_SUBJECTS:
        return False, ""
    if message.get("has_attachment"):
        return True, "New incoming attachment — inspect before taking action."

    # Unknown incoming human mail is actionable; common machine-only senders are silent.
    machine_markers = ("noreply", "no-reply", "notifications@", "newsletter", "updates@")
    if any(marker in sender for marker in machine_markers):
        return False, ""
    return True, "New incoming message — review and classify."


# Alert state tracks messages we have alerted on, not just everything we have
# seen. A message that was alerted but never answered must re-alert after a
# cooldown; otherwise the next hourly run silently marks it seen forever.
STATE_VERSION = 3
ALERT_COOLDOWN_HOURS = 24
# How many fingerprints to retain. The mailbox window is 100/folder, but retaining
# more than the live window means mail that scrolls out of view and back in later
# (a reply thread Gmail re-lists) still never re-alerts.
STATE_LIMIT = 5000


def parse_send_log(path: Path = SEND_LOG) -> list[dict]:
    """Read mail-automation-sends.log into timestamped outbound records.

    The log is tab-separated with a leading UTC timestamp and key=value fields.
    A missing log is not an error: it simply means there is no evidence of a
    reply to match against.
    """
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return []
    records: list[dict] = []
    for line in text.splitlines():
        parts = line.split("\t")
        if not parts or not parts[0]:
            continue
        try:
            sent_at = datetime.fromisoformat(parts[0].replace("Z", "+00:00"))
        except ValueError:
            continue
        fields: dict[str, str] = {}
        for part in parts[1:]:
            if "=" in part:
                key, value = part.split("=", 1)
                fields[key] = value
        records.append(
            {
                "dt": sent_at,
                "to": fields.get("to", ""),
                "cc": fields.get("cc", ""),
                "subject": fields.get("subject", ""),
                "thread": fields.get("thread", ""),
            }
        )
    return records


def _recipients(record: dict) -> set[str]:
    raw = " ".join(part for part in (record.get("to", ""), record.get("cc", "")) if part)
    return {
        item.strip().lower()
        for item in raw.replace(";", ",").split(",")
        if item.strip()
    }


def _normalise_subject(subject: str) -> str:
    value = (subject or "").strip().lower()
    while value.startswith(("re:", "fw:")):
        value = value.split(":", 1)[-1].strip()
    return " ".join(value.split())


def alert_resolved(alert: dict, outbound: list[dict]) -> bool:
    """Return True when a logged reply answers the alerted message.

    Matching is deliberately conservative: same recipient/thread, or the same
    subject after stripping Re:/FW:. FormSubmit submission replies to a published
    support address often do not satisfy this, so those alerts re-alert until the
    next run can resolve them another way. That is better than silently dropping
    an unanswered request.
    """
    sender = (alert.get("sender") or "").lower()
    alert_at = datetime.fromisoformat(alert["first_alerted"].replace("Z", "+00:00"))
    for record in outbound:
        if record["dt"] < alert_at:
            continue
        if sender in _recipients(record):
            return True
        if alert.get("thread") and record.get("thread") and alert["thread"] == record["thread"]:
            return True
        if _normalise_subject(alert.get("subject", "")) == _normalise_subject(record.get("subject", "")):
            return True
    return False


def load_state() -> tuple[dict, bool]:
    """Return (state, is_current_shape). Version 2 is migrated, not reseeded."""
    try:
        payload = json.loads(STATE.read_text(encoding="utf-8"))
    except Exception:
        return {"version": STATE_VERSION, "seen": set(), "alerted": {}}, False
    version = payload.get("version")
    if version == 2:
        # Old runs had only a seen list and no reply tracking. Keep the baseline
        # and start with no alerted items rather than re-alerting the whole window.
        return {"version": STATE_VERSION, "seen": set(payload.get("seen", [])), "alerted": {}}, True
    if version != STATE_VERSION:
        return {"version": STATE_VERSION, "seen": set(), "alerted": {}}, False
    return (
        {
            "version": STATE_VERSION,
            "seen": set(payload.get("seen", [])),
            "alerted": dict(payload.get("alerted", {})),
        },
        True,
    )


def save_state(state: dict) -> None:
    STATE.parent.mkdir(parents=True, exist_ok=True)
    kept_seen = sorted(state["seen"])[-STATE_LIMIT:]
    alerted = {key: state["alerted"][key] for key in sorted(state["alerted"])}
    STATE.write_text(
        json.dumps(
            {"version": STATE_VERSION, "seen": kept_seen, "alerted": alerted},
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )


def compute_alerts(
    messages: list[dict],
    state: dict,
    outbound: list[dict],
    now: datetime | None = None,
    cooldown_hours: int = ALERT_COOLDOWN_HOURS,
) -> list[str]:
    """Return new and re-alerts, and update state in place.

    A message is alerted once, then remains alerted until a logged reply matches
    it or the cooldown expires. This closes the gap where an actionable message
    was alerted and then never answered, but the next hourly run treated its
    fingerprint as seen and stayed silent.
    """
    now = now or datetime.now(timezone.utc)
    seen = set(state["seen"])
    alerted = dict(state["alerted"])
    current = {fingerprint(message) for message in messages}
    alerts: list[str] = []

    for message in reversed(messages):
        key = fingerprint(message)
        if key in seen:
            continue
        actionable, reason = disposition(message)
        if not actionable:
            continue
        sender = (message.get("from") or {}).get("addr", "unknown sender")
        alerted[key] = {
            "first_alerted": now.isoformat(),
            "last_alerted": now.isoformat(),
            "sender": sender,
            "subject": message.get("subject") or "",
            "date": message.get("date") or "",
            "reason": reason,
        }
        seen.add(key)
        alerts.append(
            f"ACTIONABLE EMAIL\n"
            f"From: {sender}\n"
            f"Subject: {message.get('subject') or '(no subject)'}\n"
            f"Date: {message.get('date') or 'unknown'}\n"
            f"Next: {reason}"
        )

    for key, alert in list(alerted.items()):
        if key not in current:
            continue
        if alert_resolved(alert, outbound):
            del alerted[key]
            continue
        last = datetime.fromisoformat(alert["last_alerted"].replace("Z", "+00:00"))
        if now - last >= timedelta(hours=cooldown_hours):
            alerts.append(
                f"ACTIONABLE EMAIL — UNANSWERED\n"
                f"From: {alert.get('sender', 'unknown sender')}\n"
                f"Subject: {alert.get('subject') or '(no subject)'}\n"
                f"Date: {alert.get('date') or 'unknown'}\n"
                f"Next: {alert.get('reason', 'Review and respond.')}"
            )
            alert["last_alerted"] = now.isoformat()

    state["seen"] = seen
    state["alerted"] = alerted
    return alerts


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--initialize", action="store_true")
    args = parser.parse_args()

    try:
        messages = []
        for folder in FOLDERS:
            messages.extend(list_messages(folder))
        current = {fingerprint(message) for message in messages}
        state, shape_current = load_state()
        # A missing state file, --initialize, or a fingerprint-shape change all mean
        # "seed now, alert on nothing": we cannot tell old mail from new without a
        # baseline, and firing the whole window would bury a real alert in noise.
        if args.initialize or not shape_current:
            state["seen"] = state["seen"] | current
            state["alerted"] = {}
            save_state(state)
            return 0

        alerts = compute_alerts(messages, state, parse_send_log())
        save_state(state)
        if alerts:
            print("\n\n".join(alerts))
        return 0
    except Exception as exc:
        print(f"MAIL MONITOR ERROR\nHourly email check failed: {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
