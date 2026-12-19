# Baseline Evaluation Report — `qwen25-7b-grpo`

- **Timestamp (UTC):** `2026-12-18T09-53-45Z`
- **Overall Score:** **1 / 10** (10.0%)

## Track Breakdown

| Track | Score | Pass Rate | Compile / Type Errors | Unit Test Failures | Other Errors | Avg Gen (s) | Avg Test (s) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Rust (`cargo test`) | **1/10** | 10.0% | 5 | 4 | 0 | 56.1s | 1.8s |

## Per-Task Results

| Task ID | Track | Difficulty | Status | Failure Stage | Tests (P/F) | Gen (s) | Tokens |
|---|---|---|---|---|---:|---:|---:|
| `rust_01_lru_cache` | `rust` | medium | **FAIL** | `unit_tests` | 1/3 | 55.1s | 864 |
| `rust_02_zero_copy_kv_parser` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 46.5s | 734 |
| `rust_03_token_bucket` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 46.9s | 747 |
| `rust_04_chunk_by_iter` | `rust` | medium | **FAIL** | `unit_tests` | 0/2 | 41.8s | 668 |
| `rust_05_trie_autocomplete` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 72.3s | 1131 |
| `rust_06_interval_set` | `rust` | hard | **FAIL** | `unit_tests` | 0/2 | 69.0s | 1054 |
| `rust_07_bounded_channel` | `rust` | hard | **FAIL** | `compile_or_typecheck` | 0/0 | 70.4s | 1062 |
| `rust_08_checked_expr_eval` | `rust` | hard | **FAIL** | `compile_or_typecheck` | 0/0 | 83.4s | 1262 |
| `rust_09_cow_template` | `rust` | medium | **FAIL** | `unit_tests` | 0/2 | 52.0s | 812 |
| `rust_10_dag_wave_scheduler` | `rust` | hard | **PASS** | `none` | 2/0 | 23.8s | 390 |

## Diagnostic Failure Log

### `rust_01_lru_cache` — Generic LRU Cache (`unit_tests`)
```text
Compiling rust_eval_harness v0.1.0 (C:\Users\Piyush\.gemini\antigravity\scratch\qwen-lora-eval\rust_harness)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 2.21s
     Running unittests src\lib.rs (target\debug\deps\rust_eval_harness-04888d7030663c21.exe)
error: test failed, to rerun pass `--lib`
```

### `rust_02_zero_copy_kv_parser` — Zero-Copy Key-Value Config Parser (`compile_or_typecheck`)
```text
, ParseError>`
   |
   = note: expected enum `Option<Result<(&str, &str), _>>`
              found enum `Result<_, ParseError>`
note: return type inferred to be `Option<Result<(&str, &str), _>>` here
  --> src\lib.rs:17:31
   |
17 |             let (key, rest) = line.split_once('=').ok_or(ParseError::MissingEquals(i + 1))?;
   |                               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
help: try wrapping the expression in `Some`
   |
29 |                     Some(Err(ParseError::TrailingCharacters(i + 1)))
   |                     +++++                                          +

Some errors have detailed explanations: E0277, E0308.
For more information about an error, try `rustc --explain E0277`.
warning: `rust_eval_harness` (lib test) generated 1 warning
error: could not compile `rust_eval_harness` (lib test) due to 3 previous errors; 1 warning emitted
```

### `rust_03_token_bucket` — Exact Sub-Millisecond Token Bucket Rate Limiter (`compile_or_typecheck`)
```text
red to parse this as an expression
   |
33 ~         (if *tokens < cost {
34 |             let retry_after_ms = ((cost - *tokens + self.refill_per_sec - 1) / self.refill_per_sec) * 1000;
35 |             return Err(retry_after_ms.into());
36 ~         })
   |

error[E0614]: type `u32` cannot be dereferenced
  --> src\lib.rs:38:19
   |
38 |         *tokens = *tokens.saturating_sub(cost);
   |                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^ can't be dereferenced

error[E0614]: type `u32` cannot be dereferenced
  --> src\lib.rs:39:12
   |
39 |         Ok(*tokens)
   |            ^^^^^^^ can't be dereferenced

Some errors have detailed explanations: E0277, E0308, E0614.
For more information about an error, try `rustc --explain E0277`.
warning: `rust_eval_harness` (lib test) generated 1 warning
error: could not compile `rust_eval_harness` (lib test) due to 13 previous errors; 1 warning emitted
```

### `rust_04_chunk_by_iter` — Lazy Generic ChunkBy Iterator Adapter (`unit_tests`)
```text
Compiling rust_eval_harness v0.1.0 (C:\Users\Piyush\.gemini\antigravity\scratch\qwen-lora-eval\rust_harness)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.48s
     Running unittests src\lib.rs (target\debug\deps\rust_eval_harness-04888d7030663c21.exe)
error: test failed, to rerun pass `--lib`
```

### `rust_05_trie_autocomplete` — Weighted Prefix Autocomplete Trie (`compile_or_typecheck`)
```text
                       +

error[E0308]: mismatched types
  --> src\lib.rs:62:56
   |
62 |                 if let Some(child) = node.children.get(c) {
   |                                                    --- ^ expected `&char`, found `char`
   |                                                    |
   |                                                    arguments to this method are incorrect
   |
note: method defined here
  --> /rustc/ac68faa20c58cbccd01ee7208bf3b6e93a7d7f96/library\std\src\collections\hash\map.rs:1030:11
help: consider borrowing here
   |
62 |                 if let Some(child) = node.children.get(&c) {
   |                                                        +

Some errors have detailed explanations: E0277, E0308, E0599.
For more information about an error, try `rustc --explain E0277`.
error: could not compile `rust_eval_harness` (lib test) due to 4 previous errors
```

### `rust_06_interval_set` — Disjoint Half-Open Interval Set with Merge & Subtract (`unit_tests`)
```text
end: u64) {
   |                              ----^^^^^
   |                              |
   |                              help: remove this `mut`
   |
   = note: `#[warn(unused_mut)]` (part of `#[warn(unused)]`) on by default

warning: variable does not need to be mutable
  --> src\lib.rs:41:46
   |
41 |     pub fn remove(&mut self, mut start: u64, mut end: u64) {
   |                                              ----^^^
   |                                              |
   |                                              help: remove this `mut`

warning: `rust_eval_harness` (lib test) generated 2 warnings (run `cargo fix --lib -p rust_eval_harness --tests` to apply 2 suggestions)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.20s
     Running unittests src\lib.rs (target\debug\deps\rust_eval_harness-04888d7030663c21.exe)
error: test failed, to rerun pass `--lib`
```

### `rust_07_bounded_channel` — Thread-Safe Blocking Bounded Queue (`compile_or_typecheck`)
```text
  --> src\lib.rs:65:13
   |
65 |         let mut queue = lock.lock().unwrap();
   |             ----^^^^^
   |             |
   |             help: remove this `mut`
   |
   = note: `#[warn(unused_mut)]` (part of `#[warn(unused)]`) on by default

error[E0594]: cannot assign to `*closed`, which is behind a `&` reference
  --> src\lib.rs:66:9
   |
66 |         *closed = true;
   |         ^^^^^^^^^^^^^^ `closed` is a `&` reference, so it cannot be written to

warning: unused variable: `queue`
  --> src\lib.rs:65:13
   |
65 |         let mut queue = lock.lock().unwrap();
   |             ^^^^^^^^^ help: if this is intentional, prefix it with an underscore: `_queue`

For more information about this error, try `rustc --explain E0594`.
warning: `rust_eval_harness` (lib test) generated 4 warnings
error: could not compile `rust_eval_harness` (lib test) due to 1 previous error; 4 warnings emitted
```

### `rust_08_checked_expr_eval` — Checked Recursive-Descent Arithmetic Evaluator (`compile_or_typecheck`)
```text
Compiling rust_eval_harness v0.1.0 (C:\Users\Piyush\.gemini\antigravity\scratch\qwen-lora-eval\rust_harness)
error[E0277]: can't compare `&str` with `str`
  --> src\lib.rs:55:31
   |
55 |                         if op == "(" || precedence(token) > precedence(op) {
   |                               ^^ no implementation for `&str == str`
   |
   = help: the trait `PartialEq<str>` is not implemented for `&str`
   = note: required for `&&str` to implement `PartialEq<&str>`
help: consider dereferencing here
   |
55 |                         if *op == "(" || precedence(token) > precedence(op) {
   |                            +

For more information about this error, try `rustc --explain E0277`.
error: could not compile `rust_eval_harness` (lib test) due to 1 previous error
```

### `rust_09_cow_template` — Zero-Allocation Cow<'a, str> Template Renderer (`unit_tests`)
```text
Compiling rust_eval_harness v0.1.0 (C:\Users\Piyush\.gemini\antigravity\scratch\qwen-lora-eval\rust_harness)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.94s
     Running unittests src\lib.rs (target\debug\deps\rust_eval_harness-04888d7030663c21.exe)
error: test failed, to rerun pass `--lib`
```
