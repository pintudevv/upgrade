# Gemma 4 E4B — Evaluation Results

Held-out test sets (**ANALYSIS ONLY — NEVER USED FOR TRAINING**):
- `diversoailab/humaneval-rust` (164 tasks)
- `rust10` (`archive/qwen/tasks/rust_tasks.json`, 10 hard tasks)

## Fair 4-Config Comparison (`max_new_tokens=3072`, `temperature=0.0`, `seed=3407`)

| Config | HE `pass@0` *(primary)* | HE `pass@1` *(1 retry)* | HE `pass@2` *(2 retries)* | HE `compile@0` | `rust10` `p0` | `rust10` `p1` | `rust10` `p2` | `rust10` `c0` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **`4bit_base`** (no adapter) | **117 / 164 (71.3%)** | 121 / 164 (73.8%) | 124 / 164 (75.6%) | **148 / 164 (90.2%)** | 1 / 10 | 2 / 10 | 2 / 10 | 5 / 10 |
| **`4bit_grpo_v1`** (50 GRPO steps) | 116 / 164 (70.7%) | **124 / 164 (75.6%)** | **128 / 164 (78.0%)** | 145 / 164 (88.4%) | 1 / 10 | 1 / 10 | 1 / 10 | 5 / 10 |
| **`bf16_base`** (no adapter) | 115 / 164 (70.1%) | 122 / 164 (74.4%) | 123 / 164 (75.0%) | 140 / 164 (85.4%) | 1 / 10 | **3 / 10** | **3 / 10** | 5 / 10 |
| **`bf16_grpo_v1`** (50 GRPO steps) | **117 / 164 (71.3%)** | **124 / 164 (75.6%)** | 127 / 164 (77.4%) | 141 / 164 (86.0%) | 1 / 10 | 2 / 10 | 2 / 10 | 5 / 10 |
| **`4bit_step5_v1`** (Rejection + Repair SFT, 1 epoch) | **119 / 164 (72.6%)** | **124 / 164 (75.6%)** | 124 / 164 (75.6%) | 147 / 164 (89.6%) | 1 / 10 | 2 / 10 | 2 / 10 | 2 / 10 |

## Per-Task Flip Analysis (HumanEval-Rust)

- `4bit_grpo_v1 vs 4bit_base [passed_at_0]`: **fixed=4** `['Rust/156', 'Rust/70', 'Rust/83', 'Rust/85']` | **broken=5** `['Rust/120', 'Rust/123', 'Rust/148', 'Rust/62', 'Rust/65']` (net `-1`)
- `bf16_grpo_v1 vs bf16_base [passed_at_0]`: **fixed=3** `['Rust/158', 'Rust/40', 'Rust/65']` | **broken=1** `['Rust/77']` (net `+2`)
- `4bit_grpo_v1 vs 4bit_base [passed_at_2]`: **fixed=6** `['Rust/140', 'Rust/156', 'Rust/67', 'Rust/70', 'Rust/77', 'Rust/85']` | **broken=2** `['Rust/116', 'Rust/19']` (net **`+4`**)
- `bf16_grpo_v1 vs bf16_base [passed_at_2]`: **fixed=4** `['Rust/111', 'Rust/158', 'Rust/38', 'Rust/65']` | **broken=0** `[]` (net **`+4`**)

**One-line conclusion:** GRPO v1 is mostly noise on 0-retry (`-1` in 4-bit, `+2` in bf16), but shows a real, consistent gain on 2-retry error recovery (`+4` net in both 4-bit and bf16, with zero regressions in bf16).

---

## Rust Training Pool (`pool_v1.jsonl` & Borderline Decisions)

- **Exclusions verified:** `exercism:practice:reverse-string`, `exercism:practice:nth-prime`, and 7 overlapping `mbpp_rs` problems (`mbpp_119_search`, `mbpp_256_count_Primes_nums`, `mbpp_309_maximum`, `mbpp_461_upper_ctr`, `mbpp_605_prime_num`, `mbpp_626_triangle_area`, `mbpp_99_decimal_to_binary`) are excluded from `pool_v1.jsonl` and `samples_v1.jsonl`.
- **Restored:** 19 `exercism/rust` false positives (18 after removing `nth-prime`) + 14 `mbpp_rs` borderline false positives (`too_easy: 8`, `train_band: 3`, `too_hard: 3`).
- **Final `pool_v1.jsonl`:** **422 problems** (`too_easy: 235`, `train_band: 76`, `too_hard: 111`), **2,436** samples.

---

## Codeforces 50-Problem Pilot (`open-r1/codeforces:verifiable`, CC-BY-4.0)

- **Filter:** `input_mode=stdio`, no `generated_checker`, not interactive, `rating` 800–1500, ≥ 2 official tests, overlap-checked against `HumanEval-Rust`.
- **Overall (`n=50`):** `train_band: 26` (52%), `too_easy: 13` (26%), `too_hard: 11` (22%) | **348** samples (`194` compiled = 55.7%, `147` passed = 42.2%).

| Rating Bucket | `n` | `too_easy` (4/4) | `train_band` (1–7/8) | `too_hard` (0/8) | Avg Pass Rate | Avg Compile Rate |
|---|---:|---:|---:|---:|---:|---:|
| **`800–1000`** | 27 | 12 (44%) | 12 (44%) | 3 (11%) | 65.3% | 74.5% |
| **`1100–1300`** | 17 | 1 (6%) | **11 (65%)** | 5 (29%) | 32.4% | 47.8% |
| **`1400–1500`** | 6 | 0 (0%) | 3 (50%) | 3 (50%) | 29.2% | 41.7% |

- **Recommended rating range:** **`900–1400` (sweet spot `1000–1300`)** — `800–1000` has 44% `too_easy`, while `1100–1300` yields 65% `train_band` with only 6% `too_easy` and a 32.4% average pass rate ideal for GRPO v2.

---

## Step 5 v1: Rejection Sampling + Real Repair SFT (from 4-bit BASE)

- **Data prep (pool-only, zero test-set data):**
  - Passing solutions pool: 519 deduped solutions (`136` `train_band`, `383` `too_easy`; max 2 per problem).
  - Real repair retry loop (187 `train_band` + `too_hard` candidates, up to 2 retries with real `cargo test` / `rustc` feedback): **69** passing repair pairs (`53` `train_band`, `16` `too_hard`).
  - **Training mix (173 examples):** **104** `train_band` passing solutions (**60.1%**; `7/8`: 18, `6/8`: 16, `5/8`: 18, `4/8`: 9, `3/8`: 9, `2/8`: 26, `1/8`: 8) + **69** real repair pairs (**39.9%**).
- **Training:** LoRA `r=16`, `lora_alpha=32`, `lr=2e-5`, cosine schedule, `1 epoch` (22 steps, `train_loss=1.1047`, `mean_token_accuracy=0.8126`), saved to `adapters/rust/step5_v1/step5_v1_adapter.zip` and Google Drive.
- **Step 5 v1 Per-Task Flips (`HumanEval-Rust`):**
  - `4bit_step5_v1 vs 4bit_base [p0]`: **fixed=4** `['Rust/134', 'Rust/156', 'Rust/70', 'Rust/85']` | **broken=2** `['Rust/151', 'Rust/84']` (net **`+2`**, `119/164`)
  - `4bit_step5_v1 vs 4bit_base [p2]`: **fixed=5** `['Rust/134', 'Rust/156', 'Rust/70', 'Rust/77', 'Rust/85']` | **broken=5** `['Rust/116', 'Rust/19', 'Rust/49', 'Rust/83', 'Rust/84']` (net `0`, `124/164`)
  - `4bit_step5_v1 vs 4bit_grpo_v1 [p0]`: **fixed=6** `['Rust/120', 'Rust/123', 'Rust/134', 'Rust/148', 'Rust/62', 'Rust/65']` | **broken=3** `['Rust/151', 'Rust/83', 'Rust/84']` (net **`+3`**, `119/164`)
  - `4bit_step5_v1 vs 4bit_grpo_v1 [p2]`: **fixed=1** `['Rust/134']` | **broken=5** `['Rust/140', 'Rust/49', 'Rust/67', 'Rust/83', 'Rust/84']` (net `-4`, `124/164`)
- **Step 5 v1 Per-Task Flips (`rust10`):**
  - `vs 4bit_base [p0]`: `fixed=1 ['rust_06_interval_set'] | broken=1 ['rust_07_bounded_channel']` (net `0`, `1/10`)
  - `vs 4bit_base [p2]`: `fixed=1 ['rust_06_interval_set'] | broken=1 ['rust_05_trie_autocomplete']` (net `0`, `2/10`)
  - `vs 4bit_grpo_v1 [p0]`: `fixed=1 ['rust_06_interval_set'] | broken=1 ['rust_07_bounded_channel']` (net `0`, `1/10`)
  - `vs 4bit_grpo_v1 [p2]`: `fixed=1 ['rust_06_interval_set'] | broken=0 []` (net **`+1`**, `2/10`)

**Takeaway:** Step 5 v1 (rejection sampling + real repair SFT from the 4-bit base) improved 0-retry `HumanEval-Rust` `pass@0` from **71.3% (117/164) → 72.6% (119/164)** (`+2` vs `4bit_base`, `+3` vs `4bit_grpo_v1`), passing the regression guardrail cleanly.
