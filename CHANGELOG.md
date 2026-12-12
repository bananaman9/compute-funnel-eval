# Changelog

All notable public releases of `compute-funnel-eval` are documented in this file.

## [v0.2.0] - 2026-12-12

### Added
* `receipts.py` and `examples/sample_receipt.json`: Standalone zero-dependency builder and canonical SHA-256 verifier for tamper-evident execution and privacy-tier audit receipts (`cf_receipt`, `payload_logged: false`, `cash_spent_usd: 0.0`).
* `directory.json` and `validate_directory.py`: Open, schema-validated 16-ecosystem JSON index of cardless `$0.00` APIs, GPU/cloud grant programs, data-retention classifications, and billing-trap shields (synced with `https://computefunnel.com/directory.json`).
* `BENCHMARKS.md`: Published internal benchmark methodology and verified Champion/Challenger progression telemetry (`0/6 -> 6/6` paired planning benchmark; `17/48 -> 40/48` across the 6-domain JSON agentic held-out suite at `$0.00` cash).
* `test_receipts.py` and `test_directory.py`: Expanded `unittest` coverage (tamper detection, duplicate-key guards, HTTPS/ISO-date schema validation, and CLI smoke tests).

### Changed
* Updated `README.md` to clearly distinguish Live Today open-source tools and index data from Private Beta hosted routing.

## [v0.1.0] - 2026-11-23

### Added
* Initial MIT release of `calculator.py`, `test_calculator.py`, and `examples/` (`quota`, `batch`, and `placement` deterministic verifiers across 12,012 synthetic boundary cases).
