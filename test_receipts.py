"""Unit and CLI tests for tamper-evident execution receipt builder and verifier."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

from receipts import build_execution_receipt, verify_execution_receipt

ROOT = Path(__file__).resolve().parent
SAMPLE_RECEIPT = ROOT / "examples" / "sample_receipt.json"


class ReceiptTests(unittest.TestCase):
    def _sample(self):
        return build_execution_receipt(
            messages=[{"role": "user", "content": "Return {\"ok\": true} as JSON."}],
            completion_text='{"ok": true}',
            meta={
                "provider": "groq",
                "model": "openai/gpt-oss-120b",
                "privacy_tier": "zero_training_api",
                "elapsed_ms": 412,
            },
            started_at_utc="2026-12-12T10:00:00+00:00",
            completed_at_utc="2026-12-12T10:00:00.412000+00:00",
            expect_json=True,
            receipt_id="cfr-test00000001",
        )

    def test_build_and_verify_valid_receipt(self):
        receipt = self._sample()
        self.assertTrue(verify_execution_receipt(receipt))
        self.assertIs(receipt["payload_logged"], False)
        self.assertEqual(receipt["cash_spent_usd"], 0.0)
        self.assertIs(receipt["json_schema_verified"], True)

    def test_tampered_field_fails_verification(self):
        receipt = self._sample()
        receipt["provider"] = "tampered-provider"
        self.assertFalse(verify_execution_receipt(receipt))

    def test_nonzero_spend_fails_even_if_rehashed(self):
        receipt = self._sample()
        receipt["cash_spent_usd"] = 0.01
        self.assertFalse(verify_execution_receipt(receipt))

    def test_payload_logged_true_fails(self):
        receipt = self._sample()
        receipt["payload_logged"] = True
        self.assertFalse(verify_execution_receipt(receipt))

    def test_missing_hash_fails(self):
        receipt = self._sample()
        del receipt["receipt_sha256"]
        self.assertFalse(verify_execution_receipt(receipt))

    def test_cli_verify_sample_receipt(self):
        res = subprocess.run(
            [sys.executable, str(ROOT / "receipts.py"), "verify", str(SAMPLE_RECEIPT)],
            capture_output=True,
            text=True,
            check=True,
        )
        payload = json.loads(res.stdout)
        self.assertTrue(payload["valid"])
        self.assertEqual(payload["cash_spent_usd"], 0.0)


if __name__ == "__main__":
    unittest.main()
