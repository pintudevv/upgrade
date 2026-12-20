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

## Per-Task Flip Analysis (HumanEval-Rust)

- `4bit_grpo_v1 vs 4bit_base [passed_at_0]`: **fixed=4** `['Rust/156', 'Rust/70', 'Rust/83', 'Rust/85']` | **broken=5** `['Rust/120', 'Rust/123', 'Rust/148', 'Rust/62', 'Rust/65']` (net `-1`)
- `bf16_grpo_v1 vs bf16_base [passed_at_0]`: **fixed=3** `['Rust/158', 'Rust/40', 'Rust/65']` | **broken=1** `['Rust/77']` (net `+2`)
- `4bit_grpo_v1 vs 4bit_base [passed_at_2]`: **fixed=6** `['Rust/140', 'Rust/156', 'Rust/67', 'Rust/70', 'Rust/77', 'Rust/85']` | **broken=2** `['Rust/116', 'Rust/19']` (net **`+4`**)
- `bf16_grpo_v1 vs bf16_base [passed_at_2]`: **fixed=4** `['Rust/111', 'Rust/158', 'Rust/38', 'Rust/65']` | **broken=0** `[]` (net **`+4`**)

**One-line conclusion:** GRPO v1 is mostly noise on 0-retry (`-1` in 4-bit, `+2` in bf16), but shows a real, consistent gain on 2-retry error recovery (`+4` net in both 4-bit and bf16, with zero regressions in bf16).
