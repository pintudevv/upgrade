# Baseline Evaluation Report — `qwen25-7b-rust-v2`

- **Timestamp (UTC):** `2026-12-18T16-50-55Z`
- **Overall Score:** **1 / 10** (10.0%)

## Track Breakdown

| Track | Score | Pass Rate | Compile / Type Errors | Unit Test Failures | Other Errors | Avg Gen (s) | Avg Test (s) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Rust (`cargo test`) | **1/10** | 10.0% | 5 | 3 | 1 | 32.1s | 5.9s |

## Per-Task Results

| Task ID | Track | Difficulty | Status | Failure Stage | Tests (P/F) | Gen (s) | Tokens |
|---|---|---|---|---|---:|---:|---:|
| `rust_01_lru_cache` | `rust` | medium | **PASS** | `none` | 4/0 | 21.1s | 320 |
| `rust_02_zero_copy_kv_parser` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 29.2s | 366 |
| `rust_03_token_bucket` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 24.5s | 336 |
| `rust_04_chunk_by_iter` | `rust` | medium | **FAIL** | `unit_tests` | 0/2 | 24.5s | 328 |
| `rust_05_trie_autocomplete` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 36.6s | 493 |
| `rust_06_interval_set` | `rust` | hard | **FAIL** | `compile_or_typecheck` | 0/0 | 38.9s | 528 |
| `rust_07_bounded_channel` | `rust` | hard | **FAIL** | `timeout` | 0/0 | 33.2s | 528 |
| `rust_08_checked_expr_eval` | `rust` | hard | **FAIL** | `compile_or_typecheck` | 0/0 | 56.1s | 864 |
| `rust_09_cow_template` | `rust` | medium | **FAIL** | `unit_tests` | 0/2 | 26.1s | 352 |
| `rust_10_dag_wave_scheduler` | `rust` | hard | **FAIL** | `unit_tests` | 1/1 | 30.6s | 410 |

## Diagnostic Failure Log

### `rust_02_zero_copy_kv_parser` — Zero-Copy Key-Value Config Parser (`compile_or_typecheck`)
```text
>`, found `(&str, &str)`
note: the method call chain might not have had the expected associated types
  --> src\lib.rs:44:10
   |
10 | /     input
11 | |         .lines()
12 | |         .enumerate()
13 | |         .map(|(i, line)| {
...  |
41 | |         })
42 | |         .collect::<Result<Vec<_>, _>>()?
   | |________________________________________- this expression has type `Vec<Option<(&str, &str)>>`
43 |           .into_iter()
   |            ----------- `Iterator::Item` is `Option<(&str, &str)>` here
44 |           .flatten()
   |            ^^^^^^^^^ `Iterator::Item` changed to `(&str, &str)` here
note: required by a bound in `collect`
  --> /rustc/ac68faa20c58cbccd01ee7208bf3b6e93a7d7f96/library\core\src\iter\traits\iterator.rs:2079:4

For more information about this error, try `rustc --explain E0277`.
error: could not compile `rust_eval_harness` (lib test) due to 1 previous error
```

### `rust_03_token_bucket` — Exact Sub-Millisecond Token Bucket Rate Limiter (`compile_or_typecheck`)
```text
ected `u64`, found `u32`
   |                    |
   |                    arguments to this enum variant are incorrect
   |
help: the type constructed contains `u32` due to the type of the argument passed
  --> src\lib.rs:36:20
   |
36 |             return Err(retry_after_ms);
   |                    ^^^^--------------^
   |                        |
   |                        this argument influences the type of `Err`
note: tuple variant defined here
  --> /rustc/ac68faa20c58cbccd01ee7208bf3b6e93a7d7f96/library\core\src\result.rs:566:4
help: you can convert a `u32` to a `u64`
   |
36 |             return Err(retry_after_ms.into());
   |                                      +++++++

Some errors have detailed explanations: E0277, E0308, E0614.
For more information about an error, try `rustc --explain E0277`.
error: could not compile `rust_eval_harness` (lib test) due to 8 previous errors
```

### `rust_04_chunk_by_iter` — Lazy Generic ChunkBy Iterator Adapter (`unit_tests`)
```text
Compiling rust_eval_harness v0.1.0 (C:\Users\Piyush\.gemini\antigravity\scratch\qwen-lora-eval\rust_harness)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.77s
     Running unittests src\lib.rs (target\debug\deps\rust_eval_harness-04888d7030663c21.exe)
error: test failed, to rerun pass `--lib`
```

### `rust_05_trie_autocomplete` — Weighted Prefix Autocomplete Trie (`compile_or_typecheck`)
```text
                                    `node.children` was mutably borrowed here in the previous iteration of the loop
   |                                      first borrow used here, in later iteration of loop

error[E0499]: cannot borrow `node.children` as mutable more than once at a time
  --> src\lib.rs:32:29
   |
28 |             if let Some(next_node) = node.children.get_mut(&c) {
   |                                      ------------- first mutable borrow occurs here
...
32 |                             node.children.remove(&c);
   |                             ^^^^^^^^^^^^^
   |                             |
   |                             second mutable borrow occurs here
   |                             first borrow later used here

For more information about this error, try `rustc --explain E0499`.
error: could not compile `rust_eval_harness` (lib test) due to 2 previous errors
```

### `rust_06_interval_set` — Disjoint Half-Open Interval Set with Merge & Subtract (`compile_or_typecheck`)
```text
wen-lora-eval\rust_harness)
error[E0384]: cannot assign to immutable argument `start`
  --> src\lib.rs:30:17
   |
30 |                 start = start.min(s);
   |                 ^^^^^^^^^^^^^^^^^^^^ cannot assign to immutable argument
   |
help: consider making this binding mutable
   |
11 |     pub fn insert(&mut self, mut start: u64, end: u64) {
   |                              +++

error[E0384]: cannot assign to immutable argument `end`
  --> src\lib.rs:31:17
   |
31 |                 end = end.max(e);
   |                 ^^^^^^^^^^^^^^^^ cannot assign to immutable argument
   |
help: consider making this binding mutable
   |
11 |     pub fn insert(&mut self, start: u64, mut end: u64) {
   |                                          +++

For more information about this error, try `rustc --explain E0384`.
error: could not compile `rust_eval_harness` (lib test) due to 2 previous errors
```

### `rust_07_bounded_channel` — Thread-Safe Blocking Bounded Queue (`timeout`)
```text
Cargo test timed out
```

### `rust_08_checked_expr_eval` — Checked Recursive-Descent Arithmetic Evaluator (`compile_or_typecheck`)
```text
b.rs:109:50
    |
109 |     while let Some(Token::Operator(op)) = tokens.peek() {
    |                                                  ^^^^
    |
help: there is a method `peekable` with a similar name
    |
109 |     while let Some(Token::Operator(op)) = tokens.peekable() {
    |                                                      ++++

error[E0614]: type `char` cannot be dereferenced
   --> src\lib.rs:110:12
    |
110 |         if *op == '+' || *op == '-' {
    |            ^^^ can't be dereferenced

error[E0614]: type `char` cannot be dereferenced
   --> src\lib.rs:110:26
    |
110 |         if *op == '+' || *op == '-' {
    |                          ^^^ can't be dereferenced

Some errors have detailed explanations: E0599, E0614, E0689.
For more information about an error, try `rustc --explain E0599`.
error: could not compile `rust_eval_harness` (lib test) due to 12 previous errors
```

### `rust_09_cow_template` — Zero-Allocation Cow<'a, str> Template Renderer (`unit_tests`)
```text
Compiling rust_eval_harness v0.1.0 (C:\Users\Piyush\.gemini\antigravity\scratch\qwen-lora-eval\rust_harness)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.72s
     Running unittests src\lib.rs (target\debug\deps\rust_eval_harness-04888d7030663c21.exe)
error: test failed, to rerun pass `--lib`
```

### `rust_10_dag_wave_scheduler` — Parallel DAG Execution Wave Scheduler (`unit_tests`)
```text
Compiling rust_eval_harness v0.1.0 (C:\Users\Piyush\.gemini\antigravity\scratch\qwen-lora-eval\rust_harness)
warning: unused import: `HashMap`
 --> src\lib.rs:1:24
  |
1 | use std::collections::{HashMap, HashSet};
  |                        ^^^^^^^
  |
  = note: `#[warn(unused_imports)]` (part of `#[warn(unused)]`) on by default

warning: `rust_eval_harness` (lib test) generated 1 warning (run `cargo fix --lib -p rust_eval_harness --tests` to apply 1 suggestion)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.94s
     Running unittests src\lib.rs (target\debug\deps\rust_eval_harness-04888d7030663c21.exe)
error: test failed, to rerun pass `--lib`
```
