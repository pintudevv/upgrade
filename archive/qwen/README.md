# Qwen Archive (`qwen3.5:4b` & `qwen2.5-coder:7b`)

This directory preserves all datasets, notebooks, data-prep scripts, evaluation harnesses, configs, and benchmark results from the initial Qwen experiments before switching the base model to **Gemma 4 E4B (`unsloth/gemma-4-E4B-it`)**.

## What Was Tried & Results

All models were evaluated locally on a 20-task hidden-test suite (10 Rust `std` tasks verified with `cargo test`, 10 React Native tasks verified with `tsc --strict` + Jest).

| Model / Experiment | Rust (`--retries 0`) | Rust (`--retries 1`) | React Native (`--retries 0`) | Notes |
|---|---:|---:|---:|---|
| `qwen3.5:4b` (base, think=False/True) | 0/10 | — | 2/10 (`rn_01`, `rn_04`) | Reasoning mode helped slightly on RN; 0/10 on Rust |
| `qwen3.5:4b` Rust SFT v1 / GRPO v1 | 0/10 | — | — | Too small/weak on Rust borrow-checker & lifetimes |
| `qwen2.5-coder:7b` (base) | 0/10 (3/10 compiled) | 0/10 (4/10 compiled) | 2/10 (`rn_04`, `rn_05`) | Strong syntax, weak on lifetime/concurrency edge cases |
| `qwen2.5-coder:7b` Rust GRPO v1 (`r=16`, 30 steps) | 0/10 (2/10 compiled) | **1/10** (`rust_10`, 5/10 compiled) | — | First hard Rust pass with 1 `rustc` error retry |
| `qwen2.5-coder:7b` Rust v2 (SFT 110 + GRPO 60, `r=32`) | **1/10** (`rust_01`, 5/10 compiled) | **1/10** (`rust_01`, 5/10 compiled) | — | First zero-shot Rust pass (`rust_01_lru_cache`) |

## Preserved Contents

- `data/` — Exercism Rust training pool (`rust_train_pool.jsonl`, `rust_sft_train.jsonl`, manifests, overlap check, raw `exercism-rust` clone). Note: React3D SFT/GRPO used `exercism/typescript` + `pmndrs/drei` directly in Colab; the React Native eval tasks & Jest harness are preserved in `tasks/` and `rn_harness/`.
- `colab/` — Colab notebooks for Qwen3.5 Rust SFT and GRPO.
- `data_prep/`, `runner/`, `tasks/`, `rust_harness/`, `rn_harness/` — Dataset builders, overlap checker, evaluator, and test harnesses.
- `results/` — All JSON and Markdown benchmark reports.
- `scripts/`, `Modelfile.rust-lora` — Local Ollama import & evaluation helpers.

## Why We Switched to Gemma 4 E4B

1. **One unified multimodal + multilingual base model** (`unsloth/gemma-4-E4B-it`) that fits on a 4 GB RTX 3050 laptop in quantized GGUF, supports image inputs, and handles English + Hindi + Gujarati later.
2. **Modular LoRA architecture:** Train separate language-specific LoRA adapters (`adapters/rust/`, `adapters/react/`) on the exact same base model instead of baking separate merged models.
3. **Stronger Rust training data & verifiable reward:** Switch Rust SFT to `Fortytwo-Network/Strandset-Rust-v1` (filtered to code-producing categories) followed by GRPO with `cargo check` + `cargo clippy` + unit-test rewards, evaluated against `diversoailab/humaneval-rust`.
