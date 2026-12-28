#!/usr/bin/env python3
"""Regression tests for the hourly mail alert re-alert cooldown."""
from __future__ import annotations

import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

import hourly_mail_alert as hma


def message(sender: str, subject: str, date: str = "2026-12-28 10:00+00:00") -> dict:
    return {
        "from": {"addr": sender},
        "subject": subject,
        "date": date,
        "_folder": "[Gmail]/All Mail",
    }


def outbound(to: str, subject: str, when: datetime, thread: str = "") -> dict:
    return {
        "dt": when,
        "to": to,
        "cc": "",
        "subject": subject,
        "thread": thread,
    }


class HourlyMailAlertTests(unittest.TestCase):
    def test_new_alert_is_recorded_and_not_repeated(self) -> None:
        now = datetime(2026, 12, 28, 12, 0, tzinfo=timezone.utc)
        messages = [message("vendor@example.com", "Question about pricing")]
        state = {"version": hma.STATE_VERSION, "seen": set(), "alerted": {}}

        first = hma.compute_alerts(messages, state, [], now=now)
        self.assertEqual(len(first), 1)
        self.assertIn("Question about pricing", first[0])
        self.assertEqual(len(state["alerted"]), 1)

        second = hma.compute_alerts(messages, state, [], now=now)
        self.assertEqual(second, [])

    def test_unanswered_alert_re_alerts_after_cooldown(self) -> None:
        first_at = datetime(2026, 12, 28, 12, 0, tzinfo=timezone.utc)
        later_at = first_at + timedelta(hours=25)
        messages = [message("vendor@example.com", "Still unanswered")]
        state = {"version": hma.STATE_VERSION, "seen": set(), "alerted": {}}

        hma.compute_alerts(messages, state, [], now=first_at)
        alerts = hma.compute_alerts(messages, state, [], now=later_at)

        self.assertEqual(len(alerts), 1)
        self.assertIn("UNANSWERED", alerts[0])
        self.assertEqual(len(state["alerted"]), 1)

    def test_matching_outbound_reply_clears_the_alert(self) -> None:
        first_at = datetime(2026, 12, 28, 12, 0, tzinfo=timezone.utc)
        later_at = first_at + timedelta(hours=25)
        messages = [message("vendor@example.com", "Question about pricing")]
        state = {"version": hma.STATE_VERSION, "seen": set(), "alerted": {}}

        hma.compute_alerts(messages, state, [], now=first_at)
        replies = [outbound("vendor@example.com", "Re: Question about pricing", later_at)]
        alerts = hma.compute_alerts(messages, state, replies, now=later_at)

        self.assertEqual(alerts, [])
        self.assertEqual(state["alerted"], {})

    def test_v2_state_is_migrated_without_reseeding(self) -> None:
        key = hma.fingerprint(message("old@example.com", "Old alert"))
        with tempfile.TemporaryDirectory() as tmp:
            state_path = Path(tmp) / "hourly-mail.json"
            state_path.write_text(
                '{"version": 2, "seen": ["%s"], "alerted": {}}' % key
            )
            with patch.object(hma, "STATE", state_path):
                state, current_shape = hma.load_state()
        self.assertTrue(current_shape)
        self.assertIn(key, state["seen"])
        self.assertEqual(state["alerted"], {})

    def test_self_mail_is_silent(self) -> None:
        now = datetime(2026, 12, 28, 12, 0, tzinfo=timezone.utc)
        messages = [message(hma.SELF, "Internal note")]
        state = {"version": hma.STATE_VERSION, "seen": set(), "alerted": {}}
        self.assertEqual(hma.compute_alerts(messages, state, [], now=now), [])


if __name__ == "__main__":
    unittest.main()