import unittest
from unittest.mock import patch

from scripts.stats.collect_bb_usage import opencode_usage, session_usage


class CollectBbUsageTests(unittest.TestCase):
    def test_keeps_latest_cumulative_snapshot_per_session(self):
        events = [
            {
                "type": "thread/tokenUsage/updated",
                "createdAt": index,
                "data": {
                    "providerThreadId": session,
                    "tokenUsage": {"total": {"totalTokens": total}},
                },
            }
            for index, (session, total) in enumerate([("a", 5), ("b", 9), ("a", 18)])
        ]
        self.assertEqual(
            [(row["sessionId"], row["tokens"]["totalTokens"]) for row in session_usage("pi", events)],
            [("a", 18), ("b", 9)],
        )

    def test_context_alone_is_not_cumulative_usage(self):
        self.assertEqual(session_usage("acp-cursor", [
            {
                "type": "thread/contextWindowUsage/updated",
                "data": {"contextWindowUsage": {"usedTokens": 500}},
            },
        ]), [])

    @patch("scripts.stats.collect_bb_usage.read_json")
    def test_opencode_reads_session_summary_instead_of_summing_messages(self, read_json):
        read_json.return_value = {
            "info": {
                "id": "ses_test",
                "tokens": {"input": 15, "output": 7, "cache": {"read": 40, "write": 0}},
                "cost": 0,
            },
            "messages": [{"type": "assistant"}],
        }
        report = opencode_usage("ses_test")
        self.assertEqual(report["tokens"], {
            "inputTokens": 15, "outputTokens": 7,
            "cacheReadInputTokens": 40, "cacheWriteInputTokens": 0,
        })
        self.assertEqual(report["cost"], {"amount": 0, "currency": "USD"})
        read_json.assert_called_once_with("opencode", "session", "export", "--sanitize", "ses_test")

    @patch("scripts.stats.collect_bb_usage.read_json")
    def test_failed_opencode_session_preserves_missing_usage_reason(self, read_json):
        read_json.return_value = {"info": {"id": "ses_test", "tokens": {"input": 0}}}
        records = session_usage("acp-opencode", [
            {"type": "turn/started", "data": {"providerThreadId": "ses_test"}},
        ])
        self.assertEqual(records, [{
            "sessionId": "ses_test", "reason": "OpenCode recorded no token usage for this session",
        }])
