"""Schema and freshness validator for Compute Funnel's open directory.json index."""
import argparse
from datetime import date
import json
from pathlib import Path
import sys
from typing import Any, Dict, List

from calculator import unique_fields

REQUIRED_ECOSYSTEM_FIELDS = (
    "name",
    "url",
    "access",
    "gate",
    "offer",
    "privacy",
    "guardrail",
    "verified",
    "tags",
)


def _require_nonempty_str(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a non-empty string")
    return value.strip()


def _require_iso_date(value: Any, field: str) -> str:
    text = _require_nonempty_str(value, field)
    try:
        parsed = date.fromisoformat(text)
    except ValueError as exc:
        raise ValueError(f"{field} must be an ISO YYYY-MM-DD date: {text!r}") from exc
    if parsed.isoformat() != text:
        raise ValueError(f"{field} must use canonical YYYY-MM-DD format: {text!r}")
    return text


def validate_directory(data: Dict[str, Any]) -> Dict[str, Any]:
    """Validates directory.json structure, HTTPS URLs, ISO dates, and unique ecosystem names."""
    if not isinstance(data, dict):
        raise ValueError("Directory root must be a JSON object")

    schema_version = _require_nonempty_str(data.get("schema_version"), "schema_version")
    updated_at = _require_iso_date(data.get("updated_at"), "updated_at")
    if type(data.get("byok_only")) is not bool:
        raise ValueError("byok_only must be a boolean")

    ecosystems = data.get("ecosystems")
    if not isinstance(ecosystems, list) or not ecosystems:
        raise ValueError("ecosystems must be a non-empty list")

    seen_names: set[str] = set()
    for idx, entry in enumerate(ecosystems):
        prefix = f"ecosystems[{idx}]"
        if not isinstance(entry, dict):
            raise ValueError(f"{prefix} must be a JSON object")
        for field in REQUIRED_ECOSYSTEM_FIELDS:
            if field not in entry:
                raise ValueError(f"{prefix} missing required field: {field}")

        name = _require_nonempty_str(entry["name"], f"{prefix}.name")
        lowered = name.lower()
        if lowered in seen_names:
            raise ValueError(f"Duplicate ecosystem name: {name}")
        seen_names.add(lowered)

        url = _require_nonempty_str(entry["url"], f"{prefix}.url")
        if not url.startswith("https://"):
            raise ValueError(f"{prefix}.url must start with https:// (got {url!r})")

        for text_field in ("access", "gate", "offer", "privacy", "guardrail"):
            _require_nonempty_str(entry[text_field], f"{prefix}.{text_field}")

        _require_iso_date(entry["verified"], f"{prefix}.verified")

        tags = entry["tags"]
        if not isinstance(tags, list) or not tags:
            raise ValueError(f"{prefix}.tags must be a non-empty list")
        for tag_idx, tag in enumerate(tags):
            _require_nonempty_str(tag, f"{prefix}.tags[{tag_idx}]")

    return {
        "valid": True,
        "schema_version": schema_version,
        "updated_at": updated_at,
        "byok_only": data["byok_only"],
        "ecosystem_count": len(ecosystems),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory_path", type=Path, nargs="?", default=Path("directory.json"))
    args = parser.parse_args()
    try:
        payload = json.loads(
            args.directory_path.read_text(encoding="utf-8"),
            object_pairs_hook=unique_fields,
        )
        summary = validate_directory(payload)
        print(json.dumps(summary, indent=2, sort_keys=True))
        return 0
    except (OSError, ValueError, TypeError, KeyError) as error:
        print(json.dumps({"valid": False, "error": str(error)}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
