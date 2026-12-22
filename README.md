# Project Upgrade

Project Upgrade fine-tunes **Gemma 4 E4B** (`unsloth/gemma-4-E4B-it-unsloth-bnb-4bit`) into a Rust specialist (and next a React specialist) using modular LoRA adapters, aiming for a fully offline coding assistant on a 4 GB laptop GPU (RTX 3050). Training uses reinforcement learning (GRPO) with verifiable rewards, where the Rust compiler (`rustc`/`cargo`) and unit tests grade every generated solution.

---

## Results

All evaluations use identical settings (`max_new_tokens=3072`, `temperature=0` for greedy, `temperature=0.8` for `pass@8`). Full per-run breakdowns and per-task flip analyses are in [`eval/RESULTS.md`](eval/RESULTS.md).

| Model / Adapter | HumanEval-Rust (0 retries) | HumanEval-Rust (2 retries) | `pass@8` Mean Pass Rate (`temp=0.8`) |
|---|---:|---:|---:|
| **`4bit_base`** (Gemma 4 E4B) | **71.3%** (117/164) | 75.6% (124/164) | **68.67%** |
| **`4bit_grpo_v1`** | 70.7% (116/164) | **78.0%** (128/164) | 68.45% |

Most of the gain so far comes from compiler and test-failure feedback retries; GRPO v1 is flat on `pass@8` because the initial verifiable training pool was too small (76 `train_band` problems).

**Held-out test sets:** `diversoailab/humaneval-rust` (164 tasks) and our 10-task `rust10` suite are strictly held out for evaluation and are never used for training.

---

## Current Pipeline

- **Fair evaluation:** Identical prompt templates, `max_new_tokens=3072`, and seeds across every configuration, with per-task flip analysis (`fixed` vs. `broken`) and 8-sample `pass@8` (`temp=0.8`) to reduce greedy single-sample noise.
- **Compiler + test-failure feedback retries:** Up to 2 retries feeding real `rustc` compile errors and failing `cargo test` output back to the model.
- **Verified training problem pool (`data/rust_pool/`):** Combined `exercism/rust` + `MultiPL-E` (`mbpp-rs`), each verified in a sandboxed Cargo workspace (reference solution passes, `todo!()` stub fails), deduplicated against `HumanEval-Rust` and `rust10`, and tagged by base-model pass rate (`too_easy`, `train_band`, `too_hard`).
- **Codeforces expansion:** Filtering `open-r1/codeforces` (`verifiable`, ratings `1000–1300`, stdio I/O, no generated checker, `>= 2` official tests) for GRPO v2, with adaptive base-model sampling and overlap checks against held-out benchmarks.
- **Sandboxed Cargo reward (`rl/reward.py`):** Pre-built Cargo workspace with timeouts and anti-reward-hacking checks; GRPO v2 reward weights `0.1` for compilation + `0.9` for unit tests passed.

---

## What Didn't Work and Why

- **Strandset-Rust SFT (`67.1%` → `44.5%`):** Training on `Fortytwo-Network/Strandset-Rust-v1` (300 steps, `lr=1e-4`) mixed crate-internal snippets and non-standalone formats, causing format drift away from standalone compilable Rust functions. That checkpoint was discarded.
- **Rejection sampling + repair SFT v1:** Neutral (`119/164` 0-retry, `124/164` 2-retry on `HumanEval-Rust`) because only 173 verified examples (104 `train_band` solutions + 69 real repair pairs) were available.
- **GRPO v1:** Produced a small gain with retries (`75.6%` → `78.0%`), but remained flat on `pass@8` (`68.45%` vs. `68.67%`) with KL staying near `~0.0002` due to the 76-problem training pool.

---

## Next Steps and Compute Needed

- **GRPO v2 (Colab L4):** Run 75–100+ steps on several hundred verified `train_band` problems mixing Codeforces (`"program"`) and `pool_v1` (`"function"`), with `0.1` compile + `0.9` test reward and checkpoints every 25 steps.
- **Teacher distillation (G4 GPU):** Use Gemma 4 31B as a teacher on a G4 GPU to generate verified Rust solutions for distillation into Gemma 4 E4B.
- **Deployment & expansion:** Train the React/TypeScript LoRA adapter on the same frozen base, export to GGUF for local `llama.cpp` inference, and add a local hybrid-search memory system.

---

## Repository Structure

```text
.
├── adapters/       # Trained LoRA adapters (weights gitignored)
├── archive/qwen/   # Archived Qwen2.5-Coder / Qwen3.5 experiments and baselines
├── data/           # Processed manifests and summaries (large JSONLs gitignored)
├── eval/           # Evaluation harnesses (humaneval_rust.py) and RESULTS.md
├── notebooks/      # Colab training notebooks
├── rl/             # Sandboxed Rust reward function (reward.py) and GRPO utilities
├── rust_pool/      # Pool collection, verification, and deduplication modules
└── scripts/        # Data preparation and Drive sync utilities
```

---

## Hardware

- **Training:** Google Colab L4 GPU (22.5 GB VRAM) for fine-tuning, sampling, and evaluation; G4 GPU planned for 31B teacher generation.
- **Local inference target:** Laptop with NVIDIA RTX 3050 (4 GB VRAM) and 16 GB system RAM.

---

## Credits & Licenses

- **Repository code:** MIT License (see [`LICENSE`](LICENSE)).
- **Datasets:**
  - `exercism/rust` — MIT License
  - `nuprl/MultiPL-E` (`mbpp-rs`) — MIT License
  - `open-r1/codeforces` — CC-BY-4.0 (attribution to Open-R1 / Codeforces)
  - `diversoailab/humaneval-rust` — Evaluation only (held-out benchmark)
- **Models:** Google Gemma 4 E4B (`unsloth/gemma-4-E4B-it-unsloth-bnb-4bit`) — subject to the Gemma Terms of Use.
