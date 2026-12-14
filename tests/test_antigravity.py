import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from collector.antigravity import collect, parse_limits, resolve_antigravity


class AntigravityTests(unittest.TestCase):
    @patch("collector.antigravity.subprocess.run")
    def test_usage_groups_are_converted_to_percent_used(self, run):
        groups = [
            {"name": "Gemini Models", "buckets": [
                {"id": "gemini-weekly", "window": "weekly", "remaining_fraction": 0.25,
                 "reset_time": "2026-12-17T15:06:23Z"},
                {"id": "gemini-5h", "window": "5h", "remaining_fraction": 1},
            ]},
            {"name": "Claude and GPT models", "buckets": [
                {"id": "3p-5h", "window": "5h", "remaining_fraction": 0},
            ]},
        ]
        run.return_value.stdout = json.dumps({
            "status": "SUCCESS", "command": {"name": "usage", "data": {"groups": groups}},
            "usage": {"total_tokens": 0},
        })

        record = collect("/custom/agy")

        self.assertEqual(run.call_args.args[0], ["/custom/agy", "usage", "--json"])
        self.assertEqual(record["account"]["status"], "ok")
        weekly, short, third_party = record["account"]["limits"]
        self.assertEqual(weekly, {
            "id": "gemini-weekly", "label": "Gemini Models · Weekly",
            "groupName": "Gemini Models", "windowLabel": "Weekly",
            "usedPercent": 75, "windowMinutes": 10080, "resetsAt": "2026-12-17T15:06:23+00:00",
        })
        self.assertEqual(short["windowMinutes"], 300)
        self.assertEqual(short["usedPercent"], 0)
        self.assertIsNone(short["resetsAt"])
        self.assertEqual(third_party["label"], "Claude and GPT models · 5-hour")
        self.assertEqual(third_party["usedPercent"], 100)
        self.assertEqual(record["localActivity"]["daily"], [])

    def test_malformed_buckets_do_not_hide_valid_limits(self):
        limits = parse_limits([None, {"buckets": None}, {"name": "Gemini", "buckets": [
            None, {}, {"remaining_fraction": True}, {"remaining_fraction": -1},
            {"remaining_fraction": 1.5}, {"remaining_fraction": "invalid"},
            {"remaining_fraction": 0.875, "window": "5h", "reset_time": "invalid"},
        ]}])
        self.assertEqual(len(limits), 1)
        self.assertEqual(limits[0]["usedPercent"], 12.5)
        self.assertIsNone(limits[0]["resetsAt"])

    @patch("collector.antigravity.subprocess.run")
    def test_informational_groups_have_no_meter(self, run):
        run.return_value.stdout = json.dumps({
            "status": "SUCCESS", "command": {"data": {"groups": [{"name": "Shared pool"}]}},
        })
        account = collect("agy")["account"]
        self.assertEqual(account["status"], "unavailable")
        self.assertEqual(account["limits"], [])

    @patch("collector.antigravity.subprocess.run")
    def test_cli_failures_return_safe_errors(self, run):
        for failure in (
            subprocess.TimeoutExpired("agy", 12), FileNotFoundError(),
            subprocess.CalledProcessError(1, "agy", stderr="private"),
            subprocess.CompletedProcess("agy", 0, stdout="private"),
            subprocess.CompletedProcess("agy", 0, stdout='{"status":"ERROR","response":"private"}'),
        ):
            with self.subTest(failure=failure):
                run.side_effect = [failure]
                account = collect("agy")["account"]
                self.assertEqual(account["status"], "error")
                self.assertEqual(account["limits"], [])
                self.assertNotIn("private", account["message"])

    @patch("collector.antigravity.subprocess.run")
    def test_local_only_does_not_run_agy(self, run):
        self.assertEqual(collect("agy", skip_remote=True)["account"]["status"], "skipped")
        run.assert_not_called()

    def test_fallback_location_and_override(self):
        with tempfile.TemporaryDirectory() as home, patch.dict(os.environ, HOME=home, PATH="", AGY_BIN=""):
            binary = Path(home) / ".local/bin/agy"
            binary.parent.mkdir(parents=True)
            binary.touch(mode=0o755)
            self.assertEqual(resolve_antigravity(), str(binary))
            override = Path(home) / "custom-agy"
            override.touch(mode=0o755)
            os.environ["AGY_BIN"] = str(override)
            self.assertEqual(resolve_antigravity(), str(override))
