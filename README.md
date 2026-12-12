# Compute Funnel Eval

Zero-dependency deterministic planning calculators, tamper-evident execution audit receipt verifier (`cf_receipt`), and schema-validated `$0.00` compute/grant index for open-weight LLM workflows.

## Live Today vs. Private Beta

* **Live Today (Open & MIT-Licensed)**:
  * Interactive 16-ecosystem Resource, Privacy & Billing-Trap Explorer + open `/directory.json` at [https://computefunnel.com](https://computefunnel.com).
  * This repository (`calculator.py`, `receipts.py`, `directory.json`, `validate_directory.py`, and full `unittest` suite) requiring **Python 3.10+ standard library only**.
* **In Private Beta**:
  * Hosted multi-tenant `100% BYOK` OpenAI-compatible `/v1` router (`cf-private` zero-training enforcement, `HTTP 429` failover, and `cf_receipt` audit metadata).

## Included Tools & Files

| File | Purpose |
| :--- | :--- |
| `calculator.py` | Deterministic `quota`, `batch`, and `placement` boundary verifier with duplicate-key JSON guards. |
| `receipts.py` | Canonical SHA-256 builder & verifier (`build_execution_receipt`, `verify_execution_receipt`) for tamper-evident execution and privacy-tier audit receipts (`payload_logged: false`, `cash_spent_usd: 0.0`). |
| `directory.json` | Machine-readable 16-ecosystem catalog of cardless `$0.00` inference tiers, GPU/cloud grants, retention policies, and billing-trap shields. |
| `validate_directory.py` | Strict JSON schema, HTTPS URL, ISO date, and uniqueness validator for `directory.json`. |
| `BENCHMARKS.md` | Documented internal benchmark methodology & Champion/Challenger QLoRA progression (`0/6 -> 6/6` paired planning; `17/48 -> 40/48` on the 6-domain JSON agentic held-out suite). |
| `CHANGELOG.md` | Release history (`v0.1.0`, `v0.2.0`). |

## Quickstart

Requires Python 3.10+ (standard library only; zero external dependencies).

```bash
python calculator.py quota examples/quota_check.json
python calculator.py batch examples/batch_check.json
python calculator.py placement examples/placement_check.json

python receipts.py verify examples/sample_receipt.json
python validate_directory.py directory.json
```

Run the full unit and CLI test suite:

```bash
python -m unittest discover -v
```

## License

Released under the [MIT License](LICENSE).
