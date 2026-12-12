# Compute Funnel Eval — Benchmark Methodology & Recorded Results

> **Scope & Transparency**: All figures below are from **internal evaluation runs** executed at **`$0.00` cash spend**. This repository ships the deterministic verification tools (`calculator.py`, `receipts.py`, `validate_directory.py`) and unit tests; private orchestration pipelines, QLoRA training notebooks, and model weights remain private.

---

## 1. Paired 6-Case Deterministic Planning Suite (`Qwen3-4B`, Local RTX 4050)

* **Run Timestamp**: `2026-11-24T02:56:31+00:00`
* **Hardware**: Local laptop RTX 4050 (6 GB VRAM), `$0.00` out-of-pocket cash
* **Task**: Quota, startup-overhead batch accounting, and multi-GPU placement planning
* **Observed Outcome**:
  * **Unaided `Qwen3-4B` (`Q4_K_M`)**: **`0 / 6`** exact matches (drifted on integer division, startup overhead multipliers, and strict schema validation)
  * **Tool-Assisted (`Qwen3-4B` + `calculator.py`)**: **`6 / 6`** exact matches in **`37.88s`**

---

## 2. 6-Domain Deterministic JSON Agentic Held-Out Suite (`48` Held-Out + `6/6` Baseline Gate)

To evaluate fine-tuned `Qwen3-4B` QLoRA specialist adapters without train/test leakage, Compute Funnel evaluates every Challenger against the active Champion using:

1. **Zero-Regression Baseline Gate (`6 / 6`)**: Strict pass/fail gate covering reservation, batch, and placement boundary checks (`paired_res_2x`, `paired_res_3x_age30`, `paired_batch_2x`, `paired_batch_3x`, `paired_place_53g`, `paired_place_48g_window`). Any regression rejects promotion.
2. **Held-Out Deterministic Suite (`48` Tasks = `30` Agentic + `18` Hard-Negative)** across **6 Domains**:
   * `tool_call_json` — JSON tool-call selection & normalized argument synthesis
   * `error_self_heal` — traceback / verifier error diagnosis & payload repair
   * `multi_step_plan` — multi-step resource & dependency workflow planning
   * `structured_extraction` — strict schema extraction from noisy operational notes
   * `solver_param_proposal` — deterministic optimization parameter proposals
   * `quota_math` — quota, batch, and placement boundary calculations

### Recorded Champion / Challenger Progression

| Date (UTC) | Model ID | Baseline Gate | Held-Out Agentic (`/30`) | Held-Out Hard-Negative (`/18`) | Total Held-Out (`/48`) | Gate Outcome |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| `2026-11-26` | `qwen3-4b-instruct-2507-q4km-base` *(pretrained)* | `6 / 6` | `12 / 30` | `5 / 18` | **`17 / 48`** | Baseline |
| `2026-11-26` | `qwen3-4b-qlora-6dom-v1` | `6 / 6` | `24 / 30` | `14 / 18` | **`38 / 48`** | Promoted (`+21`) |
| `2026-11-28` | `qwen3-4b-qlora-6dom-v4` | `6 / 6` | `26 / 30` | `13 / 18` | **`39 / 48`** | Promoted (`v4` vs `v1`'s `37/48`) |
| `2026-12-10` | `qwen3-4b-qlora-6dom-v4` *(head-to-head vs `v5`)* | `6 / 6` | `25 / 30` | `15 / 18` | **`40 / 48`** | Retained Champion (`v5` tied at `40/48`) |

*(Promotion rule: zero baseline regressions AND strictly higher held-out score than the incumbent Champion; ties retain the incumbent Champion.)*

---

## 3. Reproducible Locally in This Repository

Run all deterministic calculators, directory schema checks, and receipt integrity tests locally using Python 3.10+ stdlib only:

```bash
python -m unittest discover -v
python calculator.py quota examples/quota_check.json
python receipts.py verify examples/sample_receipt.json
python validate_directory.py directory.json
```
