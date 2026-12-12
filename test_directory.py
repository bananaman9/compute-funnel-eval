"""Unit and CLI tests for directory.json schema and integrity validation."""
import copy
import json
import subprocess
import sys
import unittest
from pathlib import Path

from calculator import unique_fields
from validate_directory import validate_directory

ROOT = Path(__file__).resolve().parent
DIRECTORY_FILE = ROOT / "directory.json"


class DirectoryValidationTests(unittest.TestCase):
    def _load_valid(self):
        return json.loads(DIRECTORY_FILE.read_text(encoding="utf-8"), object_pairs_hook=unique_fields)

    def test_repo_directory_json_is_valid(self):
        data = self._load_valid()
        summary = validate_directory(data)
        self.assertTrue(summary["valid"])
        self.assertEqual(summary["ecosystem_count"], 16)
        self.assertIs(summary["byok_only"], True)

    def test_rejects_duplicate_ecosystem_names(self):
        data = copy.deepcopy(self._load_valid())
        data["ecosystems"][1]["name"] = data["ecosystems"][0]["name"]
        with self.assertRaises(ValueError):
            validate_directory(data)

    def test_rejects_non_https_url(self):
        data = copy.deepcopy(self._load_valid())
        data["ecosystems"][0]["url"] = "http://insecure.example.com"
        with self.assertRaises(ValueError):
            validate_directory(data)

    def test_rejects_invalid_verified_date(self):
        data = copy.deepcopy(self._load_valid())
        data["ecosystems"][0]["verified"] = "2026-13-45"
        with self.assertRaises(ValueError):
            validate_directory(data)

    def test_rejects_missing_required_field(self):
        data = copy.deepcopy(self._load_valid())
        del data["ecosystems"][0]["guardrail"]
        with self.assertRaises(ValueError):
            validate_directory(data)

    def test_rejects_duplicate_json_keys(self):
        with self.assertRaises(ValueError):
            json.loads('{"a": 1, "a": 2}', object_pairs_hook=unique_fields)

    def test_cli_validates_directory_json(self):
        res = subprocess.run(
            [sys.executable, str(ROOT / "validate_directory.py"), str(DIRECTORY_FILE)],
            capture_output=True,
            text=True,
            check=True,
        )
        summary = json.loads(res.stdout)
        self.assertTrue(summary["valid"])
        self.assertGreaterEqual(summary["ecosystem_count"], 16)


if __name__ == "__main__":
    unittest.main()
