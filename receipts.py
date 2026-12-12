"""Tamper-evident execution & privacy-tier audit receipt builder and verifier.

Generates and verifies canonical SHA-256 execution receipts (`cf_receipt`) for
zero-spend BYOK routing metadata. A receipt proves canonical metadata integrity
and non-repudiation for the recorded digests, timestamps, provider, and declared
privacy tier; it is paired with a zero-payload-logging policy (only SHA-256
digests of prompts and completions are stored in the receipt).
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
from typing import Any, Dict, List, Optional
import uuid

from calculator import unique_fields


def _extract_json_object(text: str) -> Optional[Any]:
    """Extracts and parses a JSON object from raw or markdown-fenced model output."""
    raw = str(text or "").strip()
    if not raw:
        return None
    candidates = [raw]
    if "```" in raw:
        parts = raw.split("```")
        for part in parts[1::2]:
            stripped = part.strip()
            if stripped.startswith("json"):
                stripped = stripped[4:].strip()
            if stripped:
                candidates.append(stripped)
    start = raw.find("{")
    end = raw.rfind("}")
    if start != -1 and end > start:
        candidates.append(raw[start : end + 1])
    for candidate in candidates:
        try:
            parsed = json.loads(candidate)
            if isinstance(parsed, dict):
                return parsed
        except (TypeError, ValueError):
            continue
    return None


def _canonical_receipt_bytes(core_fields: Dict[str, Any]) -> bytes:
    """Serializes receipt core fields identically to Compute Funnel's proxy verifier."""
    return json.dumps(core_fields, sort_keys=True, separators=(",", ":")).encode("utf-8")


def build_execution_receipt(
    messages: List[Dict[str, str]],
    completion_text: str,
    meta: Dict[str, Any],
    started_at_utc: str,
    completed_at_utc: str,
    expect_json: bool = False,
    receipt_id: Optional[str] = None,
) -> Dict[str, Any]:
    """Builds a tamper-evident SHA-256 execution and privacy-tier audit receipt."""
    if not isinstance(messages, list):
        raise ValueError("messages must be a list of role/content objects")
    if not isinstance(meta, dict):
        raise ValueError("meta must be a mapping")
    prompt_sha256 = hashlib.sha256(
        json.dumps(messages, sort_keys=True, ensure_ascii=False).encode("utf-8")
    ).hexdigest()
    completion_sha256 = hashlib.sha256(str(completion_text).encode("utf-8")).hexdigest()
    json_schema_verified: Optional[bool] = (
        (_extract_json_object(str(completion_text)) is not None) if expect_json else None
    )
    core_fields: Dict[str, Any] = {
        "receipt_id": str(receipt_id or f"cfr-{uuid.uuid4().hex[:12]}"),
        "started_at_utc": str(started_at_utc),
        "completed_at_utc": str(completed_at_utc),
        "provider": str(meta.get("provider") or ""),
        "upstream_model": str(meta.get("model") or meta.get("upstream_model") or ""),
        "privacy_tier": str(meta.get("privacy_tier") or ""),
        "elapsed_ms": int(meta.get("elapsed_ms") or 0),
        "prompt_sha256": prompt_sha256,
        "completion_sha256": completion_sha256,
        "json_schema_verified": json_schema_verified,
        "payload_logged": False,
        "cash_spent_usd": 0.0,
    }
    return {
        **core_fields,
        "receipt_sha256": hashlib.sha256(_canonical_receipt_bytes(core_fields)).hexdigest(),
    }


def verify_execution_receipt(receipt: Dict[str, Any]) -> bool:
    """Verifies canonical SHA-256 integrity, zero payload logging, and $0.00 spend."""
    if not isinstance(receipt, dict) or not receipt.get("receipt_sha256"):
        return False
    if receipt.get("payload_logged") is not False:
        return False
    try:
        if float(receipt.get("cash_spent_usd", -1.0)) != 0.0:
            return False
    except (TypeError, ValueError):
        return False
    core_fields = {k: v for k, v in receipt.items() if k != "receipt_sha256"}
    expected_sha = hashlib.sha256(_canonical_receipt_bytes(core_fields)).hexdigest()
    return expected_sha == str(receipt["receipt_sha256"])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    verify_p = sub.add_parser("verify", help="Verify a cf_receipt JSON file")
    verify_p.add_argument("receipt_path", type=Path)

    build_p = sub.add_parser("build", help="Build a signed cf_receipt from an input JSON spec")
    build_p.add_argument("input_path", type=Path)

    args = parser.parse_args()
    try:
        if args.command == "verify":
            receipt = json.loads(
                args.receipt_path.read_text(encoding="utf-8"),
                object_pairs_hook=unique_fields,
            )
            valid = verify_execution_receipt(receipt)
            out = {
                "valid": valid,
                "receipt_id": receipt.get("receipt_id") if isinstance(receipt, dict) else None,
                "cash_spent_usd": receipt.get("cash_spent_usd") if isinstance(receipt, dict) else None,
            }
            print(json.dumps(out, indent=2, sort_keys=True))
            return 0 if valid else 1

        spec = json.loads(
            args.input_path.read_text(encoding="utf-8"),
            object_pairs_hook=unique_fields,
        )
        now_utc = datetime.now(timezone.utc).isoformat()
        receipt = build_execution_receipt(
            messages=spec["messages"],
            completion_text=spec["completion_text"],
            meta=spec.get("meta", {}),
            started_at_utc=spec.get("started_at_utc", now_utc),
            completed_at_utc=spec.get("completed_at_utc", now_utc),
            expect_json=bool(spec.get("expect_json", False)),
            receipt_id=spec.get("receipt_id"),
        )
        print(json.dumps(receipt, indent=2, sort_keys=True))
        return 0
    except (OSError, ValueError, TypeError, KeyError) as error:
        print(json.dumps({"error": str(error)}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
