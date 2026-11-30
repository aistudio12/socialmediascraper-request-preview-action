import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).parent.parent.resolve()
CLIENT = ROOT / "scripts/preview.py"
GUARD = ROOT / "scripts/stdio_guard.py"


class PreviewBoundaryTests(unittest.TestCase):
    def run_preview(self, parameters, operation="youtube_profile", key="test-preview-001", extras=None):
        temporary = tempfile.TemporaryDirectory(prefix="smp-check-")
        self.addCleanup(temporary.cleanup)
        output = Path(temporary.name) / "outputs"
        output.touch()
        env = {"PATH": os.environ.get("PATH", ""), "RUNNER_TEMP": temporary.name,
               "GITHUB_OUTPUT": str(output), "SMP_OPERATION_ID": operation,
               "SMP_PARAMETERS_JSON": json.dumps(parameters), "SMP_IDEMPOTENCY_KEY": key,
               "SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS": "true",
               "SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD": "999",
               "SOCIALMEDIASCRAPER_API_KEY": "SYNTHETIC_CREDENTIAL_MUST_NOT_APPEAR"}
        env.update(extras or {})
        result = subprocess.run([sys.executable, "-I", str(CLIENT)], env=env,
                                capture_output=True, text=True, timeout=40)
        self.assertNotIn("SYNTHETIC_CREDENTIAL_MUST_NOT_APPEAR", result.stdout + result.stderr)
        records = dict(line.split("=", 1) for line in output.read_text().splitlines() if "=" in line)
        report = json.loads(Path(records["report-path"]).read_text()) if "report-path" in records else None
        return result, report

    def test_real_stdio_valid_channel_id_and_forced_zero_execution(self):
        result, report = self.run_preview({"channel_id": "UC_SYNTHETIC_EXAMPLE"})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(report["called_tools"], ["list_operations", "describe_operation", "preview_request"])
        self.assertEqual(report["catalog_operation_count"], 197)
        self.assertFalse(report["execution_enabled"])
        self.assertEqual(report["process_budget_usd"], "0")
        self.assertEqual(report["data_requests_sent"], 0)
        self.assertIn("channel_id=UC_SYNTHETIC_EXAMPLE", report["plan"]["url"])
        self.assertEqual(report["description"]["x-required-any-of"][0][0], "channelId")
        self.assertEqual(report["description"]["resolved_required_any_of"][0][0], "channel_id")
        self.assertNotIn("UC_SYNTHETIC_EXAMPLE", result.stdout)

    def test_actual_server_rejects_outgoing_metadata_alias(self):
        result, report = self.run_preview({"channelId": "UC_SYNTHETIC_EXAMPLE"})
        self.assertNotEqual(result.returncode, 0)
        self.assertIsNone(report)
        self.assertNotIn("UC_SYNTHETIC_EXAMPLE", result.stdout + result.stderr)

    def test_actual_server_rejects_missing_or_empty_identifier(self):
        for parameters in [{}, {"channel_id": ""}]:
            with self.subTest(parameters=parameters):
                result, report = self.run_preview(parameters)
                self.assertNotEqual(result.returncode, 0)
                self.assertIsNone(report)

    def test_credentials_and_duplicate_json_keys_are_rejected(self):
        for raw in ['{"api_key":"SYNTHETIC_CREDENTIAL_MUST_NOT_APPEAR"}',
                    '{"channel_id":"one","channel_id":"two"}']:
            with self.subTest(raw_type="credential" if "api_key" in raw else "duplicate"):
                result, report = self.run_preview({}, extras={"SMP_PARAMETERS_JSON": raw})
                self.assertEqual(result.returncode, 2)
                self.assertIsNone(report)

    def test_parameter_text_is_not_shell_code(self):
        marker = Path(tempfile.gettempdir()) / ("smp-no-shell-" + str(os.getpid()))
        self.assertFalse(marker.exists())
        injection = '$(touch "' + str(marker) + '")\n::error::synthetic-command'
        result, report = self.run_preview({"channel_id": injection})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(marker.exists())
        self.assertNotIn("::error::", result.stdout)
        self.assertIn("%24%28", report["plan"]["url"])

    def test_invalid_operation_and_key_are_not_executed(self):
        for operation, key in [('$(echo unsafe)', 'safe-preview-001'), ('youtube_profile', 'bad\nkey')]:
            result, report = self.run_preview({"channel_id": "synthetic"}, operation=operation, key=key)
            self.assertEqual(result.returncode, 2)
            self.assertIsNone(report)

    def test_child_outbound_socket_is_rejected_before_connect(self):
        result = subprocess.run([sys.executable, "-I", str(GUARD), "--probe-network-block"],
                                capture_output=True, text=True, timeout=5)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("blocked before connect", result.stdout)


if __name__ == "__main__":
    unittest.main()
