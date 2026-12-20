# Gemma 4 E4B Rust Fine-Tuning — Progress Report

## 1. Setup & Verified Identifiers
- **Local hardware (inference target):** RTX 3050 (4 GB VRAM), 16 GB RAM, Intel i7 (Windows).
- **Training hardware:** Google Colab Pro — NVIDIA L4 (`23034 MiB` / `22.034 GiB` VRAM), `rustc 1.100.1`, `cargo 1.100.1`.
- **Base models verified on Hugging Face:**
  - `bf16`: `unsloth/gemma-4-E4B-it`
  - 4-bit BnB: `unsloth/gemma-4-E4B-it-unsloth-bnb-4bit`
  - Important quirk: `Gemma4Processor` treats a positional text argument as `images`. Pass `text_tok = getattr(tokenizer, "tokenizer", tokenizer)` (or `text=...`) for tokenization/decoding and `processing_class=text_tok` in `SFTTrainer`/`GRPOTrainer`.
- **Datasets & benchmarks verified:**
  - SFT: `Fortytwo-Network/Strandset-Rust-v1` (191,008 train rows; columns: `crate_name`, `input_data`, `output_data`, `task_category`, `test`).
  - GRPO RL pool: `exercism/rust` (`std`-only practice exercises with `difficulty >= 3` → **76 problems**, completely separate from HumanEval-Rust).
  - Eval 1: `diversoailab/humaneval-rust` (`split="train"`, **164 tasks**; columns: `task_id`, `prompt`, `declaration`, `cannonical_solution`, `test`). Declarations/tests import `rand = "0.8"`, `regex = "1"`, `md5 = "0.7"`.
  - Eval 2: Custom 10-task hard Rust suite (`archive/qwen/tasks/rust_tasks.json`, zero-shot `--retries 0`).

## 2. Repo & Cleanup Status
- Archived all prior Qwen3.5 / Qwen2.5-Coder work into `archive/qwen/` (with `archive/qwen/README.md`).
- Set up Gemma 4 structure and pushed to `pintudevv/upgrade.git` (`f6f6997`):
  - `notebooks/rust_sft_gemma4_e4b.ipynb` (5 cells, valid JSON)
  - `rl/reward.py` (sandboxed Cargo reward: `0.0` fail/hack, `0.3` `cargo check`, `+0.1` `cargo clippy` clean, up to `+0.6` `cargo test` proportional pass, `-0.05` penalty for `unsafe` or `>2` `.unwrap()`, reward-hack checks for `todo!()`/`unimplemented!()`/`#[cfg(test)]`/`#[ignore]`)
  - `eval/humaneval_rust.py` (`diversoailab/humaneval-rust` evaluator)
  - Verified locally: `ruff check rl eval` passed, `mypy --strict` passed (2 files), `rl/reward.py` Cargo smoke test returned `[1.0, 0.0, 0.0]`.
- Deleted confirmed old Qwen weights + emptied `C:` Recycle Bin: **49.011 GB freed** (`40.231 GB` on `C:`, `8.780 GB` on `D:`).

## 3. Experimental Results (All Observed Runs)

### A. HumanEval-Rust (`164` tasks)
| Run | Base / Precision | Training | `pass@1` | Compile Rate | Runtime |
|---|---|---|---:|---:|---:|
| Baseline | `unsloth/gemma-4-E4B-it` (`bf16`) | None | **110 / 164 (67.1%)** | 135 / 164 (82.3%) | 754.6s gen |
| Stage 1 SFT | `unsloth/gemma-4-E4B-it` (`bf16`) | `Strandset-Rust-v1`, 15k filtered rows, 300 steps, `r=32`, `alpha=64`, `lr=1e-4` (0.87% trained) | **73 / 164 (44.5%)** | 123 / 164 (75.0%) | 1432.9s train, 593.2s gen |
| Stage 2 GRPO v1 | `unsloth/gemma-4-E4B-it-unsloth-bnb-4bit` | `exercism/rust` (76 `std`-only), 50 steps, `r=32`, `alpha=64`, `lr=5e-6`, `beta=0.04`, `batch=2x8`, `num_gen=4`, `max_comp=1280` | **110 / 164 (67.1%)** | **138 / 164 (84.1%)** | 9621.6s train (~2h40m), 793.9s gen |

*(Note: A 20-step `r=16` GRPO prototype ran first to verify the RL loop: reward climbed from `0.225` / 75% clipped at step 1 to `0.577` / 0% clipped at step 20. A server restart reset that VM at `128/164` of its post-eval, so no final HumanEval-Rust score was obtained for the 20-step prototype.)*

**Why Stage 1 SFT regressed (`67.1%` → `44.5%`):**
- Training loss dropped smoothly (`1.944` → `0.640`, avg `0.7066`), but `Strandset-Rust-v1` mixes crate-internal snippets and non-standalone formats (`bug_detection`, `test_generation`, `refactoring`). 300 steps at `lr=1e-4` shifted Gemma 4 E4B away from clean standalone ```` ```rust ... ``` ```` functions. That checkpoint was discarded; Stage 2 GRPO v1 started from the clean base.

**GRPO v1 training dynamics:**
- Step 1: `reward=0.225`, `clipped_ratio=0.750`
- Step 5: `reward=0.615`, `clipped_ratio=0.125`
- Step 32: `reward=0.594`, `clipped_ratio=0.000`
- Step 43: `reward=0.666`, `clipped_ratio=0.000`, `mean_length=501.1`
- `kl` stayed very tight (`~0.00014–0.00025`), `train_loss=0.0105`.
- Artifact: `/content/gemma4_e4b_rust_grpo_v1_adapter.zip` (`251.63 MB`), downloaded via Colab browser (user confirmed downloaded; not yet located in `C:\Users\Piyush\Downloads`).

### B. Custom 10-Task Hard Rust Suite (`archive/qwen/tasks/rust_tasks.json`, zero-shot)
- Initial run (`max_new_tokens=1536`): **1/10 passed | 3/10 compiled**. Six tasks (`03, 04, 05, 06, 08, 09`) all stopped at `42.3s–42.4s` (hit the 1536-token cap).
- Diagnostic re-run (`max_new_tokens=3072`) on the 7 compile-failed tasks — **all finished cleanly at `EOS` (`1,340–2,620` tokens)**:
  - **Updated total:** **1/10 passed (`rust_07_bounded_channel`, hard `Mutex`/`Condvar` concurrency, `2P/0F`) | 5/10 compiled (`02, 03, 06, 07, 10`)**.
  - Remaining 5 compile errors:
    - `rust_01_lru_cache`: `error[E0658]: use of unstable library feature linked_list_cursors` (`1340` toks)
    - `rust_04_chunk_by_iter`: `error[E0277]: I is not an iterator` (`1750` toks)
    - `rust_05_trie_autocomplete`: `error[E0277]: the trait bound TrieNode: Default is not satisfied` (`1884` toks)
    - `rust_08_checked_expr_eval`: `error[E0425]: cannot find function parse_expression in this scope` (`2007` toks)
    - `rust_09_cow_template`: `error[E0277]: the type str cannot be indexed by usize` (`2620` toks)

### C. Comparison vs. Earlier Qwen2.5-Coder-7B (10-Task Hard Rust, zero-shot)
- `Qwen2.5-Coder-7B` base: `0/10` pass, `3/10` compiled
- `Qwen2.5-Coder-7B` Rust v2 (`SFT 110 + GRPO 60`): `1/10` pass (`rust_01_lru_cache`, medium), `5/10` compiled
- `Gemma 4 E4B` GRPO v1 (`GRPO 50`, 4-bit): `1/10` pass (`rust_07_bounded_channel`, hard), `5/10` compiled
- *(Qwen2.5-Coder-7B was never evaluated on HumanEval-Rust.)*

## 4. Open Technical Questions / Next Levers
1. **Why did GRPO v1 only lift HumanEval-Rust compile (`82.3%` → `84.1%`) and not `pass@1` (`67.1%`)?**
   - Very small `kl` (`~0.0002`) with `lr=5e-6`, `beta=0.04`, 50 steps on only 76 `exercism/rust` problems (different distribution from single-function algorithmic HumanEval-Rust).
   - Also trained on 4-bit base while baseline was `bf16`.
2. **Highest-leverage next experiments:**
   - **Evaluate with `--retries 1/2` (compiler error feedback)** on the 10-task suite — 4 of the 5 compile errors are 1-line `E0277`/`E0425` fixes.
   - **Compiler-error-repair RL/SFT:** Train on `(broken Rust + real rustc error) → passing fix` (not just one-shot generation).
   - **Higher LR / lower beta / harder dataset** for GRPO v2 (plus `max_new_tokens >= 3072` in evals), and make sure `eval/humaneval_rust.py` locally includes `rand`/`regex`/`md5` dependencies in `Cargo.toml`.
   - **Move to React adapter (`adapters/react/`)** on the same Gemma 4 E4B base model and export GGUF + LoRA adapters for local `llama.cpp` testing.
