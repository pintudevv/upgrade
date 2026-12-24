# Pre-Hackathon Baseline (`v0-before-machineage`)

> Frozen state of **Project Upgrade** (`pintudevv/upgrade`) prior to the **MACHINE AGE** hackathon (Jan 1 – Mar 31, 2027).  
> All figures below are recorded directly from existing evaluation files in the repository without re-running any training or evaluation.

---

## 1. Model & Training Methods

- **Base model:** Gemma 4 E4B (`unsloth/gemma-4-E4B-it-unsloth-bnb-4bit`), **4-bit** quantization, **LoRA** adapters
- **Training methods implemented so far:**
  - **SFT (Supervised Fine-Tuning):** Unsloth LoRA SFT (`notebooks/rust_sft_gemma4_e4b.ipynb`), plus Step 5 v1 rejection-sampling & compiler-repair SFT (`scripts/prep_step5_data.py`, trained 1 epoch from 4-bit base; `72.6%` `p0` / `75.6%` `p2` in [`eval/RESULTS.md`](eval/RESULTS.md))
  - **GRPO v1:** 50 GRPO steps using a `cargo`-based verifiable reward (`rl/reward.py`)

---

## 2. HumanEval-Rust Results (Held-Out Test Set, 164 Tasks)

Settings: `max_new_tokens=3072`, `seed=3407` (`temperature=0.0` for `p0`/`p1`/`p2`; `temperature=0.8` with 8 samples/task for `pass@8`).

| Configuration | `pass@0` (0 retries) | `pass@2` (2 retries) | `compile@0` | `pass@8` mean pass rate | Source |
|---|---:|---:|---:|---:|---|
| **`4bit_base`** (no adapter) | **71.3%** (`117/164`) | **75.6%** (`124/164`) | 90.2% (`148/164`) | **68.67%** (`0.6867`) | [`eval/RESULTS.md`](eval/RESULTS.md), [`eval/results/fair_eval_4configs_summary.md`](eval/results/fair_eval_4configs_summary.md) *(and local gitignored `data/pass8_eval/he_pass8_summary.json`)* |
| **`4bit_grpo_v1`** (50 GRPO steps) | **70.7%** (`116/164`) | **78.0%** (`128/164`) | 88.4% (`145/164`) | **68.45%** (`0.6845`) | [`eval/RESULTS.md`](eval/RESULTS.md), [`eval/results/fair_eval_4configs_summary.md`](eval/results/fair_eval_4configs_summary.md) *(and local gitignored `data/pass8_eval/he_pass8_summary.json`)* |

- **`rust10` (10 hard tasks, held-out):** `4bit_base` scored `1/10 p0` / `2/10 p2` (`5/10 c0`); `4bit_grpo_v1` scored `1/10 p0` / `1/10 p2` (`5/10 c0`) ([`eval/RESULTS.md`](eval/RESULTS.md)).

---

## 3. What Exists Today

- **Training & data-prep scripts / notebooks:**
  - `notebooks/rust_sft_gemma4_e4b.ipynb`
  - `notebooks/build_rust_pool_v1.ipynb`
  - `rust_pool/verify_and_dedup.py`
  - `scripts/prep_step5_data.py`
  - `scripts/drive_sync.py`
  - `scripts/sync_colab_to_drive.py`
- **Reward function:**
  - `rl/reward.py` (`cargo`-based Rust compilation & unit-test reward)
- **Evaluation scripts & result reports:**
  - `eval/humaneval_rust.py`
  - `eval/RESULTS.md`
  - `eval/results/fair_eval_4configs_summary.md`
  - `eval/results/gemma4_e4b_grpo_v1_rust10.md`
  - `eval/results/gemma4_e4b_progress_report.md`
- **Archived prior experiments:**
  - `archive/qwen/` (earlier Qwen2.5-Coder / Qwen3.5 baselines and harnesses)

---

## 4. What Does NOT Exist Yet

- Compiler-in-the-loop repair
- Distillation from Gemma 4 31B
- GRPO v2
- GGUF export
- VS Code extension
- Hosted demo
