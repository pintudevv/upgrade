# Baseline Evaluation Report — `qwen3.5-rust-lora:4b`

- **Timestamp (UTC):** `2026-12-15T18-11-42Z`
- **Overall Score:** **0 / 10** (0.0%)

## Track Breakdown

| Track | Score | Pass Rate | Compile / Type Errors | Unit Test Failures | Other Errors | Avg Gen (s) | Avg Test (s) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Rust (`cargo test`) | **0/10** | 0.0% | 0 | 0 | 10 | 2.5s | 0.0s |

## Per-Task Results

| Task ID | Track | Difficulty | Status | Failure Stage | Tests (P/F) | Gen (s) | Tokens |
|---|---|---|---|---|---:|---:|---:|
| `rust_01_lru_cache` | `rust` | medium | **FAIL** | `generation_error` | 0/0 | 3.6s | 0 |
| `rust_02_zero_copy_kv_parser` | `rust` | medium | **FAIL** | `generation_error` | 0/0 | 2.5s | 0 |
| `rust_03_token_bucket` | `rust` | medium | **FAIL** | `generation_error` | 0/0 | 2.5s | 0 |
| `rust_04_chunk_by_iter` | `rust` | medium | **FAIL** | `generation_error` | 0/0 | 2.5s | 0 |
| `rust_05_trie_autocomplete` | `rust` | medium | **FAIL** | `generation_error` | 0/0 | 2.2s | 0 |
| `rust_06_interval_set` | `rust` | hard | **FAIL** | `generation_error` | 0/0 | 2.5s | 0 |
| `rust_07_bounded_channel` | `rust` | hard | **FAIL** | `generation_error` | 0/0 | 2.2s | 0 |
| `rust_08_checked_expr_eval` | `rust` | hard | **FAIL** | `generation_error` | 0/0 | 2.2s | 0 |
| `rust_09_cow_template` | `rust` | medium | **FAIL** | `generation_error` | 0/0 | 2.2s | 0 |
| `rust_10_dag_wave_scheduler` | `rust` | hard | **FAIL** | `generation_error` | 0/0 | 2.5s | 0 |

## Diagnostic Failure Log

### `rust_01_lru_cache` — Generic LRU Cache (`generation_error`)
```text
HTTP Error 500: Internal Server Error
```

### `rust_02_zero_copy_kv_parser` — Zero-Copy Key-Value Config Parser (`generation_error`)
```text
HTTP Error 500: Internal Server Error
```

### `rust_03_token_bucket` — Exact Sub-Millisecond Token Bucket Rate Limiter (`generation_error`)
```text
HTTP Error 500: Internal Server Error
```

### `rust_04_chunk_by_iter` — Lazy Generic ChunkBy Iterator Adapter (`generation_error`)
```text
HTTP Error 500: Internal Server Error
```

### `rust_05_trie_autocomplete` — Weighted Prefix Autocomplete Trie (`generation_error`)
```text
HTTP Error 500: Internal Server Error
```

### `rust_06_interval_set` — Disjoint Half-Open Interval Set with Merge & Subtract (`generation_error`)
```text
HTTP Error 500: Internal Server Error
```

### `rust_07_bounded_channel` — Thread-Safe Blocking Bounded Queue (`generation_error`)
```text
HTTP Error 500: Internal Server Error
```

### `rust_08_checked_expr_eval` — Checked Recursive-Descent Arithmetic Evaluator (`generation_error`)
```text
HTTP Error 500: Internal Server Error
```

### `rust_09_cow_template` — Zero-Allocation Cow<'a, str> Template Renderer (`generation_error`)
```text
HTTP Error 500: Internal Server Error
```

### `rust_10_dag_wave_scheduler` — Parallel DAG Execution Wave Scheduler (`generation_error`)
```text
HTTP Error 500: Internal Server Error
```
