#!/usr/bin/env python3

from __future__ import annotations

import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from newsletter_hold import POSTAL_ADDRESS, Held
from send_keep_cut import FROM_ADDRESS, Refused, email_html, send_issue

REPO = Path(__file__).resolve().parent.parent


def main() -> None:
    errors: list[str] = []
    root = Path(tempfile.mkdtemp())
    pack = root / "admin" / "newsletter"
    pack.mkdir(parents=True)
    shutil.copy(REPO / "admin" / "newsletter" / "2026-w42-draft.html", pack / "2026-w42-draft.html")
    shutil.copy(REPO / "admin" / "newsletter" / "2026-w42-subject.txt", pack / "2026-w42-subject.txt")
    calls: list[tuple[dict, str]] = []

    def post(payload: dict, key: str) -> dict:
        calls.append((payload, key))
        return {"id": "br_test"}

    held = send_issue(root, "2026-w42", {}, post=post)
    if held != Held("disabled") or calls:
        errors.append(f"flag off returned {held!r} with {calls!r}")
    held = send_issue(root, "2026-w42", {"NEWSLETTER_SEND_ENABLED": "true"}, post=post)
    if held != Held("needs_approval") or calls:
        errors.append(f"unapproved returned {held!r}")
    (pack / "2026-w42.approved").write_text("yes\n", encoding="utf-8")
    held = send_issue(root, "2026-w42", {"NEWSLETTER_SEND_ENABLED": "true"}, post=post)
    if held != Held("needs_approval") or calls:
        errors.append(f"wrong approval word returned {held!r}")
    (pack / "2026-w42.approved").write_text("approved\n", encoding="utf-8")
    held = send_issue(root, "2026-w42", {"NEWSLETTER_SEND_ENABLED": "true"}, post=post)
    if held != Held("no_transport") or calls:
        errors.append(f"missing key returned {held!r}")
    env = {
        "NEWSLETTER_SEND_ENABLED": "true",
        "RESEND_API_KEY": "test-key",
        "RESEND_SEGMENT_ID": "seg_test",
    }
    sent = send_issue(root, "2026-w42", env, post=post)
    if sent != {"id": "br_test"} or len(calls) != 1:
        errors.append(f"approved send returned {sent!r} calls={len(calls)}")
    else:
        payload, key = calls[0]
        if key != "test-key":
            errors.append(f"key was {key}")
        if payload["from"] != FROM_ADDRESS or payload["from"] != "Keep, Test, Cut <weekly@news.aitoolsessentials.com>":
            errors.append(f"from was {payload['from']}")
        if payload["subject"] != "ChatGPT Go is $8 a month":
            errors.append(f"subject was {payload['subject']}")
        if payload["segment_id"] != "seg_test" or payload["send"] is not True:
            errors.append(f"broadcast fields {payload['segment_id']!r} {payload['send']!r}")
        if payload["name"] != "Keep, Test, Cut 2026-w42":
            errors.append(f"name was {payload['name']}")
        html = payload["html"]
        if "{{{RESEND_UNSUBSCRIBE_URL}}}" not in html:
            errors.append("broadcast missing the Resend unsubscribe URL")
        if "mailto:aitoolsessentials@gmail.com?subject=Unsubscribe%20Keep%2C%20Test%2C%20Cut" in html:
            errors.append("broadcast still uses the mailto unsubscribe")
        if POSTAL_ADDRESS not in html or "\u2014 AIToolsEssentials" not in html:
            errors.append("broadcast missing the footer or the brand sign-off")
        if "george" in html.casefold():
            errors.append("broadcast uses a personal name")
    calls.clear()
    named = (pack / "2026-w42-draft.html").read_text(encoding="utf-8").replace("ChatGPT", "George")
    (pack / "2026-w99-draft.html").write_text(named, encoding="utf-8")
    (pack / "2026-w99-subject.txt").write_text("Nope\n", encoding="utf-8")
    (pack / "2026-w99.approved").write_text("approved\n", encoding="utf-8")
    refused = send_issue(root, "2026-w99", env, post=post)
    if refused != Refused("personal_name") or calls:
        errors.append(f"personal name returned {refused!r} calls={calls!r}")
    draft = (REPO / "admin" / "newsletter" / "2026-w43-draft.html").read_text(encoding="utf-8")
    try:
        html = email_html(draft)
    except ValueError as exc:
        errors.append(f"w43 draft refused: {exc}")
    else:
        if "{{{RESEND_UNSUBSCRIBE_URL}}}" not in html:
            errors.append("w43 broadcast missing the Resend unsubscribe URL")
        if POSTAL_ADDRESS not in html or "\u2014 AIToolsEssentials" not in html:
            errors.append("w43 broadcast missing the footer or the brand sign-off")
        if "george" in html.casefold():
            errors.append("w43 broadcast uses a personal name")
        if "mailto:aitoolsessentials@gmail.com?subject=Unsubscribe%20Keep%2C%20Test%2C%20Cut" in html:
            errors.append("w43 broadcast still uses the mailto unsubscribe")
    draft45 = (REPO / "admin" / "newsletter" / "2026-w45-draft.html").read_text(encoding="utf-8")
    try:
        html = email_html(draft45)
    except ValueError as exc:
        errors.append(f"w45 draft refused: {exc}")
    else:
        if "{{{RESEND_UNSUBSCRIBE_URL}}}" not in html:
            errors.append("w45 broadcast missing the Resend unsubscribe URL")
        if POSTAL_ADDRESS not in html or "\u2014 AIToolsEssentials" not in html:
            errors.append("w45 broadcast missing the footer or the brand sign-off")
        if "george" in html.casefold():
            errors.append("w45 broadcast uses a personal name")
        if "mailto:aitoolsessentials@gmail.com?subject=Unsubscribe%20Keep%2C%20Test%2C%20Cut" in html:
            errors.append("w45 broadcast still uses the mailto unsubscribe")
        subject = (REPO / "admin" / "newsletter" / "2026-w45-subject.txt").read_text(encoding="utf-8").strip()
        if subject != "Synthesia’s $9 Starter lasts one month":
            errors.append(f"w45 subject was {subject!r}")
    draft47 = (REPO / "admin" / "newsletter" / "2026-w47-draft.html").read_text(encoding="utf-8")
    try:
        html = email_html(draft47)
    except ValueError as exc:
        errors.append(f"w47 draft refused: {exc}")
    else:
        if "{{{RESEND_UNSUBSCRIBE_URL}}}" not in html:
            errors.append("w47 broadcast missing the Resend unsubscribe URL")
        if POSTAL_ADDRESS not in html or "\u2014 AIToolsEssentials" not in html:
            errors.append("w47 broadcast missing the footer or the brand sign-off")
        if "george" in html.casefold():
            errors.append("w47 broadcast uses a personal name")
        if "mailto:aitoolsessentials@gmail.com?subject=Unsubscribe%20Keep%2C%20Test%2C%20Cut" in html:
            errors.append("w47 broadcast still uses the mailto unsubscribe")
        subject = (REPO / "admin" / "newsletter" / "2026-w47-subject.txt").read_text(encoding="utf-8").strip()
        if subject != "Gemini now has a $4.99 plan":
            errors.append(f"w47 subject was {subject!r}")
    if (REPO / "admin" / "newsletter" / "2026-w47.approved").exists():
        errors.append("w47 approval file must not be committed")
    draft48 = (REPO / "admin" / "newsletter" / "2026-w48-draft.html").read_text(encoding="utf-8")
    try:
        html = email_html(draft48)
    except ValueError as exc:
        errors.append(f"w48 draft refused: {exc}")
    else:
        if "{{{RESEND_UNSUBSCRIBE_URL}}}" not in html:
            errors.append("w48 broadcast missing the Resend unsubscribe URL")
        if POSTAL_ADDRESS not in html or "\u2014 AIToolsEssentials" not in html:
            errors.append("w48 broadcast missing the footer or the brand sign-off")
        if "george" in html.casefold():
            errors.append("w48 broadcast uses a personal name")
        if "mailto:aitoolsessentials@gmail.com?subject=Unsubscribe%20Keep%2C%20Test%2C%20Cut" in html:
            errors.append("w48 broadcast still uses the mailto unsubscribe")
        subject = (REPO / "admin" / "newsletter" / "2026-w48-subject.txt").read_text(encoding="utf-8").strip()
        if subject != "Firefly Pro is $9.99 until 6 Dec":
            errors.append(f"w48 subject was {subject!r}")
    if (REPO / "admin" / "newsletter" / "2026-w48.approved").exists():
        errors.append("w48 approval file must not be committed")
    draft49 = (REPO / "admin" / "newsletter" / "2026-w49-draft.html").read_text(encoding="utf-8")
    try:
        html = email_html(draft49)
    except ValueError as exc:
        errors.append(f"w49 draft refused: {exc}")
    else:
        if "{{{RESEND_UNSUBSCRIBE_URL}}}" not in html:
            errors.append("w49 broadcast missing the Resend unsubscribe URL")
        if POSTAL_ADDRESS not in html or "\u2014 AIToolsEssentials" not in html:
            errors.append("w49 broadcast missing the footer or the brand sign-off")
        if "george" in html.casefold():
            errors.append("w49 broadcast uses a personal name")
        if "mailto:aitoolsessentials@gmail.com?subject=Unsubscribe%20Keep%2C%20Test%2C%20Cut" in html:
            errors.append("w49 broadcast still uses the mailto unsubscribe")
        subject = (REPO / "admin" / "newsletter" / "2026-w49-subject.txt").read_text(encoding="utf-8").strip()
        if subject != "Auteo and Magi2AI: same $15 plan, same company":
            errors.append(f"w49 subject was {subject!r}")
    if (REPO / "admin" / "newsletter" / "2026-w49.approved").exists():
        errors.append("w49 approval file must not be committed")
    draft50 = (REPO / "admin" / "newsletter" / "2026-w50-draft.html").read_text(encoding="utf-8")
    try:
        html = email_html(draft50)
    except ValueError as exc:
        errors.append(f"w50 draft refused: {exc}")
    else:
        if "{{{RESEND_UNSUBSCRIBE_URL}}}" not in html:
            errors.append("w50 broadcast missing the Resend unsubscribe URL")
        if POSTAL_ADDRESS not in html or "\u2014 AIToolsEssentials" not in html:
            errors.append("w50 broadcast missing the footer or the brand sign-off")
        if "george" in html.casefold():
            errors.append("w50 broadcast uses a personal name")
        if "mailto:aitoolsessentials@gmail.com?subject=Unsubscribe%20Keep%2C%20Test%2C%20Cut" in html:
            errors.append("w50 broadcast still uses the mailto unsubscribe")
        subject = (REPO / "admin" / "newsletter" / "2026-w50-subject.txt").read_text(encoding="utf-8").strip()
        if subject != "Firefly's $9.99 window closed Sunday":
            errors.append(f"w50 subject was {subject!r}")
    if (REPO / "admin" / "newsletter" / "2026-w50.approved").exists():
        errors.append("w50 approval file must not be committed")
    draft51 = (REPO / "admin" / "newsletter" / "2026-w51-draft.html").read_text(encoding="utf-8")
    try:
        html = email_html(draft51)
    except ValueError as exc:
        errors.append(f"w51 draft refused: {exc}")
    else:
        if "{{{RESEND_UNSUBSCRIBE_URL}}}" not in html:
            errors.append("w51 broadcast missing the Resend unsubscribe URL")
        if POSTAL_ADDRESS not in html or "\u2014 AIToolsEssentials" not in html:
            errors.append("w51 broadcast missing the footer or the brand sign-off")
        if "george" in html.casefold():
            errors.append("w51 broadcast uses a personal name")
        if "mailto:aitoolsessentials@gmail.com?subject=Unsubscribe%20Keep%2C%20Test%2C%20Cut" in html:
            errors.append("w51 broadcast still uses the mailto unsubscribe")
        subject = (REPO / "admin" / "newsletter" / "2026-w51-subject.txt").read_text(encoding="utf-8").strip()
        if subject != "Otter Pro costs double when you pay monthly":
            errors.append(f"w51 subject was {subject!r}")
    if (REPO / "admin" / "newsletter" / "2026-w51.approved").exists():
        errors.append("w51 approval file must not be committed")
    draft52 = (REPO / "admin" / "newsletter" / "2026-w52-draft.html").read_text(encoding="utf-8")
    try:
        html = email_html(draft52)
    except ValueError as exc:
        errors.append(f"w52 draft refused: {exc}")
    else:
        if "{{{RESEND_UNSUBSCRIBE_URL}}}" not in html:
            errors.append("w52 broadcast missing the Resend unsubscribe URL")
        if POSTAL_ADDRESS not in html or "\u2014 AIToolsEssentials" not in html:
            errors.append("w52 broadcast missing the footer or the brand sign-off")
        if "george" in html.casefold():
            errors.append("w52 broadcast uses a personal name")
        if "mailto:aitoolsessentials@gmail.com?subject=Unsubscribe%20Keep%2C%20Test%2C%20Cut" in html:
            errors.append("w52 broadcast still uses the mailto unsubscribe")
        subject = (REPO / "admin" / "newsletter" / "2026-w52-subject.txt").read_text(encoding="utf-8").strip()
        if subject != "Ideogram's yearly plans just got pricier":
            errors.append(f"w52 subject was {subject!r}")
    if (REPO / "admin" / "newsletter" / "2026-w52.approved").exists():
        errors.append("w52 approval file must not be committed")
    draft53 = (REPO / "admin" / "newsletter" / "2026-w53-draft.html").read_text(encoding="utf-8")
    try:
        html = email_html(draft53)
    except ValueError as exc:
        errors.append(f"w53 draft refused: {exc}")
    else:
        if "{{{RESEND_UNSUBSCRIBE_URL}}}" not in html:
            errors.append("w53 broadcast missing the Resend unsubscribe URL")
        if POSTAL_ADDRESS not in html or "\u2014 AIToolsEssentials" not in html:
            errors.append("w53 broadcast missing the footer or the brand sign-off")
        if "george" in html.casefold():
            errors.append("w53 broadcast uses a personal name")
        if "mailto:aitoolsessentials@gmail.com?subject=Unsubscribe%20Keep%2C%20Test%2C%20Cut" in html:
            errors.append("w53 broadcast still uses the mailto unsubscribe")
        subject = (REPO / "admin" / "newsletter" / "2026-w53-subject.txt").read_text(encoding="utf-8").strip()
        if subject != "Suno's new top plan costs $120 a month":
            errors.append(f"w53 subject was {subject!r}")
    if (REPO / "admin" / "newsletter" / "2026-w53.approved").exists():
        errors.append("w53 approval file must not be committed")
    drafts = sorted((REPO / "admin" / "newsletter").glob("*-draft.html"))
    if not drafts:
        errors.append("no newsletter drafts to balance")
    for path in drafts:
        depth = _table_depth(path.read_text(encoding="utf-8"))
        if depth != 0:
            errors.append(f"{path.name} table tags are unbalanced ({depth:+d})")
    if errors:
        raise SystemExit("\n".join(errors))


def _table_depth(html: str) -> int:
    depth = 0
    i = 0
    lower = html.lower()
    while True:
        open_at = lower.find("<table", i)
        close_at = lower.find("</table>", i)
        if open_at == -1 and close_at == -1:
            return depth
        if close_at != -1 and (open_at == -1 or close_at < open_at):
            depth -= 1
            if depth < 0:
                return depth
            i = close_at + len("</table>")
            continue
        depth += 1
        i = open_at + len("<table")


if __name__ == "__main__":
    main()
