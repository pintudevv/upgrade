# Project Upgrade — Gemma 4 E4B + Language LoRA Adapters

Building an offline, local coding assistant for a 4 GB VRAM laptop by training **language-specific LoRA adapters** on top of a single frozen open-weight base model.

---

## 1. Hardware & Base Model

- **Training:** Google Colab Pro (NVIDIA L4 GPU, ~22.5 GB VRAM, ~53 GB RAM)
- **Local Inference (Laptop):** NVIDIA RTX 3050 (4 GB VRAM), 16 GB RAM, Intel i7
- **Base Model:** [`unsloth/gemma-4-E4B-it`](https://huggingface.co/unsloth/gemma-4-E4B-it) (**Gemma 4 E4B Instruct**)
  - **Why Gemma 4 E4B:** One unified base model that fits on a 4 GB laptop in quantized GGUF, supports **multimodal image input**, and handles **multiple human languages** (English first, then Hindi and Gujarati).

---

## 2. Architecture: One Frozen Base + Modular LoRA Adapters

Instead of merging separate full models per language, we keep **one frozen Gemma 4 E4B base model** and train **separate LoRA adapters** on the exact same base model:

- `adapters/rust/` — **Rust specialist** (first priority)
- `adapters/react/` — **React / TypeScript specialist** (second priority, reusing our React dataset)

---

## 3. How We Change Weights (Rust Training Pipeline)

### Stage 1: Supervised Fine-Tuning (SFT)
- **Notebook:** [`notebooks/rust_sft_gemma4_e4b.ipynb`](notebooks/rust_sft_gemma4_e4b.ipynb)
- **Method:** Unsloth LoRA in **`bf16`** (`load_in_4bit=False`, `r=32`, `lora_alpha=64`, targeting attention + MLP projections `q/k/v/o/gate/up/down_proj`).
- **Dataset:** [`Fortytwo-Network/Strandset-Rust-v1`](https://huggingface.co/datasets/Fortytwo-Network/Strandset-Rust-v1), filtered to code-producing categories:
  - `code_generation`, `code_completion`, `bug_detection`, `refactoring` / `code_refactoring`, `optimization`, `test_generation`.

### Stage 2: Reinforcement Learning (GRPO with Verifiable Reward)
- **Reward Engine:** [`rl/reward.py`](rl/reward.py)
- **Method:** GRPO (Unsloth / TRL) where the model generates candidate Rust solutions and is scored against the real Rust compiler and test runner in a sandboxed temp directory (reusing a pre-warmed Cargo workspace with parallel workers, timeouts, and Linux memory limits):
  - **`0.0`** — Does not compile (or reward-hacking detected: `todo!()`, `unimplemented!()`, `#[cfg(test)]`, `#[ignore]`, skipped tests)
  - **`0.3`** — Compiles cleanly (`cargo check --offline`)
  - **`+0.1`** — Zero `cargo clippy` warnings
  - **`+0.6`** — Proportional to unit tests passed (`passed / total` via `cargo test --offline`)
  - **Penalties:** Optional deductions for `unsafe` blocks or excessive `.unwrap()` calls (`> 2`)

### Evaluation (Before & After Each Stage)
- **Evaluator:** [`eval/humaneval_rust.py`](eval/humaneval_rust.py)
- **Benchmark:** [`diversoailab/humaneval-rust`](https://huggingface.co/datasets/diversoailab/humaneval-rust) (`pass@1` and compile rate).

---

## 4. Repository Structure

```text
├── adapters/
│   ├── rust/                  # Trained Rust LoRA adapter
│   └── react/                 # Trained React LoRA adapter
├── data/                      # Gemma 4 training datasets
├── eval/
│   └── humaneval_rust.py      # HumanEval-Rust pass@1 & compile evaluator
├── notebooks/
│   └── rust_sft_gemma4_e4b.ipynb  # Colab Pro Stage 1 SFT notebook
├── rl/
│   └── reward.py              # Sandboxed Rust GRPO reward (check + clippy + test)
└── archive/
    └── qwen/                  # Preserved Qwen3.5 & Qwen2.5-Coder datasets, scripts,
                               # harnesses, notebooks, and benchmark reports (see README)
```

For the earlier Qwen3.5 and Qwen2.5-Coder experiments and why we switched, see [`archive/qwen/README.md`](archive/qwen/README.md).

---

## 5. Next Plan

1. **Baseline Gemma 4 E4B:** Run `eval/humaneval_rust.py` on the base `unsloth/gemma-4-E4B-it` model.
2. **Rust Stage 1 (SFT):** Run `notebooks/rust_sft_gemma4_e4b.ipynb` on Colab Pro (L4), save `adapters/rust/`, and re-run HumanEval-Rust.
3. **Rust Stage 2 (GRPO):** Prototype a small GRPO loop using `rl/reward.py`, verify no reward hacking, then scale up and evaluate `pass@1` again.
4. **React Adapter:** Train `adapters/react/` on the same frozen Gemma 4 E4B base model.
5. **Local Deployment (Later):** Export to GGUF and serve via `llama.cpp` (server/router mode or `llama-swap`) loading Rust/React LoRA adapters dynamically on the RTX 3050 laptop.
6. **Memory System (Later):** Target a ~16–32K real context window on the laptop plus long-term memory using chunking + linked summaries in a local hybrid-search database (LanceDB and/or Tantivy) with a small embedding model.
