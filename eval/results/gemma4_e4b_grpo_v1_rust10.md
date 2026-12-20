# Gemma 4 E4B Rust GRPO v1 — 10-Task Hard Rust Eval

- **Model:** `unsloth/gemma-4-E4B-it-unsloth-bnb-4bit` + `adapters/rust/gemma4_e4b_grpo_v1` (`r=32`, 50 GRPO steps on `exercism/rust`)
- **Zero-Shot (`--retries 0`):** **1 / 10 passed** | **3 / 10 compiled**
- **HumanEval-Rust:** **110 / 164 (67.1%) pass@1** | **138 / 164 (84.1%) compile** (base `bf16`: 110/164, 135/164)

| Task | Difficulty | Status | Tests (P/F) | Gen (s) |
|---|---|---|---:|---:|
| `rust_01_lru_cache` | medium | `FAIL:compile` | 0/0 | 54.3 |
| `rust_02_zero_copy_kv_parser` | medium | `FAIL:unit` | 0/2 | 23.0 |
| `rust_03_token_bucket` | medium | `FAIL:compile` | 0/0 | 42.7 |
| `rust_04_chunk_by_iter` | medium | `FAIL:compile` | 0/0 | 42.3 |
| `rust_05_trie_autocomplete` | medium | `FAIL:compile` | 0/0 | 42.4 |
| `rust_06_interval_set` | hard | `FAIL:compile` | 0/0 | 42.4 |
| `rust_07_bounded_channel` | hard | **`PASS`** | **2/0** | **33.8** |
| `rust_08_checked_expr_eval` | hard | `FAIL:compile` | 0/0 | 42.4 |
| `rust_09_cow_template` | medium | `FAIL:compile` | 0/0 | 42.3 |
| `rust_10_dag_wave_scheduler` | hard | `FAIL:unit` | 1/1 | 23.4 |

> **Note:** Tasks `03`, `04`, `05`, `06`, `08`, `09` all stopped at `~42.3s–42.4s`, indicating they hit `max_new_tokens=1536` (truncation) rather than finishing cleanly.

## Diagnostic Re-run (`max_new_tokens=3072`)

Every previously truncated task finished cleanly at `EOS` (`1,732–2,620` tokens):

| Task | Status (`3072` cap) | Tokens | First Compiler Error |
|---|---|---:|---|
| `rust_01_lru_cache` | `FAIL:compile` | 1340 (`EOS`) | `error[E0658]: use of unstable library feature linked_list_cursors` |
| `rust_03_token_bucket` | `FAIL:unit (1P/2F)` | 1732 (`EOS`) | — (compiled) |
| `rust_04_chunk_by_iter` | `FAIL:compile` | 1750 (`EOS`) | `error[E0277]: I is not an iterator` |
| `rust_05_trie_autocomplete` | `FAIL:compile` | 1884 (`EOS`) | `error[E0277]: the trait bound TrieNode: Default is not satisfied` |
| `rust_06_interval_set` | `FAIL:unit (0P/2F)` | 2073 (`EOS`) | — (compiled) |
| `rust_08_checked_expr_eval` | `FAIL:compile` | 2007 (`EOS`) | `error[E0425]: cannot find function parse_expression in this scope` |
| `rust_09_cow_template` | `FAIL:compile` | 2620 (`EOS`) | `error[E0277]: the type str cannot be indexed by usize` |

- **Updated zero-shot total (`3072` cap):** **1 / 10 passed** (`rust_07_bounded_channel` hard) | **5 / 10 compiled** (`02`, `03`, `06`, `07`, `10`).
