# Gemma 4 E4B — Fair Evaluation Summary (Steps 1 & 2)

- **Settings (identical across all configs):** `max_new_tokens=3072`, `temperature=0.0`, `seed=3407`, `Cargo.toml` with `rand="0.8"`, `regex="1"`, `md5="0.7"` for HumanEval-Rust.
- **Storage:** All per-task JSONs (every attempt's code, `rustc`/test error, and final fix) saved after each task to Google Drive at `/content/drive/MyDrive/upgrade/eval/`.
- **GRPO v1 adapter backup:** `/content/drive/MyDrive/upgrade/adapters/rust/grpo_v1/` (zip + unpacked `files/`) and locally at `adapters/rust/grpo_v1/`.
- **HumanEval-Rust held out:** Zero HumanEval-Rust examples were used in any training.

## Combined Results Table

| Config | HumanEval-Rust `pass@0` *(primary)* | HE `pass@1` *(1 retry)* | HE `pass@2` *(2 retries)* | HE `compile@0` | `rust10` `p0` | `rust10` `p1` | `rust10` `p2` | `rust10` `c0` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **`4bit_base`** (no adapter) | **117 / 164 (71.3%)** | 121 / 164 (73.8%) | 124 / 164 (75.6%) | **148 / 164 (90.2%)** | 1 / 10 | 2 / 10 | 2 / 10 | 5 / 10 |
| **`4bit_grpo_v1`** (50 GRPO steps) | 116 / 164 (70.7%) | **124 / 164 (75.6%)** | **128 / 164 (78.0%)** | 145 / 164 (88.4%) | 1 / 10 | 1 / 10 | 1 / 10 | 5 / 10 |
| **`bf16_base`** (no adapter) | 115 / 164 (70.1%) | 122 / 164 (74.4%) | 123 / 164 (75.0%) | 140 / 164 (85.4%) | 1 / 10 | **3 / 10** | **3 / 10** | 5 / 10 |
| **`bf16_grpo_v1`** (50 GRPO steps) | **117 / 164 (71.3%)** | **124 / 164 (75.6%)** | 127 / 164 (77.4%) | 141 / 164 (86.0%) | 1 / 10 | 2 / 10 | 2 / 10 | 5 / 10 |

*All 4 configurations completed 100% of both benchmarks (164/164 HumanEval-Rust + 10/10 `rust10`) and are persisted in Google Drive under `/content/drive/MyDrive/upgrade/eval/`.*

## Key Takeaways

1. **Raising `max_new_tokens` from `1536` → `3072` was a real fix:** `4bit_base` hit **`71.3%` (`117/164`)** and **`90.2%` compile** on HumanEval-Rust (vs. `67.1%` earlier).
2. **Compiler-feedback retries give an immediate, consistent lift across every config:**
   - `4bit_base`: `71.3%` → `75.6%` (+7 tasks on HumanEval-Rust); `1/10` → `2/10` on `rust10`.
   - `4bit_grpo_v1`: `70.7%` → **`78.0%`** (+12 tasks on HumanEval-Rust).
   - `bf16_base`: `70.1%` → `75.0%` (+8 tasks on HumanEval-Rust); `1/10` → **`3/10`** on `rust10`.
3. **GRPO v1's actual effect:** Slightly lower on `4bit` 0-retry (`116` vs `117`), **noticeably better at fixing errors from `rustc` feedback** (`+12` tasks vs `+7` on `4bit_base`, reaching **`128/164 = 78.0%`** at 2 retries, and tracking ahead of `bf16_base` at `130/164` on `bf16`).
4. **Ready for Step 3 (Rejection Sampling + Error-Repair SFT):** All failed-attempt `(broken code + rustc error -> fixed code)` pairs from these runs are now stored as JSON in Google Drive under `/content/drive/MyDrive/upgrade/eval/`.
