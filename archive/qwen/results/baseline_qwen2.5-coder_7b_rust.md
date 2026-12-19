# Baseline Evaluation Report — `qwen2.5-coder:7b`

- **Timestamp (UTC):** `2026-12-18T07-34-15Z`
- **Overall Score:** **0 / 10** (0.0%)

## Track Breakdown

| Track | Score | Pass Rate | Compile / Type Errors | Unit Test Failures | Other Errors | Avg Gen (s) | Avg Test (s) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Rust (`cargo test`) | **0/10** | 0.0% | 7 | 3 | 0 | 45.6s | 0.6s |

## Per-Task Results

| Task ID | Track | Difficulty | Status | Failure Stage | Tests (P/F) | Gen (s) | Tokens |
|---|---|---|---|---|---:|---:|---:|
| `rust_01_lru_cache` | `rust` | medium | **FAIL** | `unit_tests` | 1/3 | 41.4s | 427 |
| `rust_02_zero_copy_kv_parser` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 33.4s | 340 |
| `rust_03_token_bucket` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 38.9s | 397 |
| `rust_04_chunk_by_iter` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 36.9s | 383 |
| `rust_05_trie_autocomplete` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 56.4s | 573 |
| `rust_06_interval_set` | `rust` | hard | **FAIL** | `compile_or_typecheck` | 0/0 | 51.9s | 525 |
| `rust_07_bounded_channel` | `rust` | hard | **FAIL** | `compile_or_typecheck` | 0/0 | 52.0s | 531 |
| `rust_08_checked_expr_eval` | `rust` | hard | **FAIL** | `compile_or_typecheck` | 0/0 | 68.1s | 681 |
| `rust_09_cow_template` | `rust` | medium | **FAIL** | `unit_tests` | 1/1 | 36.7s | 379 |
| `rust_10_dag_wave_scheduler` | `rust` | hard | **FAIL** | `unit_tests` | 1/1 | 40.1s | 415 |

## Diagnostic Failure Log

### `rust_01_lru_cache` — Generic LRU Cache (`unit_tests`)
```text
Compiling rust_eval_harness v0.1.0 (C:\Users\Piyush\.gemini\antigravity\scratch\qwen-lora-eval\rust_harness)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.82s
     Running unittests src\lib.rs (target\debug\deps\rust_eval_harness-04888d7030663c21.exe)
error: test failed, to rerun pass `--lib`
```

### `rust_02_zero_copy_kv_parser` — Zero-Copy Key-Value Config Parser (`compile_or_typecheck`)
```text
   `Iterator::Item` changed to `(usize, &str)` here
   | |     |     `Iterator::Item` is `&str` here
   | |     this expression has type `&str`
13 | |         let line_no = i + 1;
14 | |         let line = line.trim_start().trim_end_matches('\r');
15 | |         if line.is_empty() || line.starts_with('#') {
...  |
38 | |     }).filter_map(Result::ok).collect()
   | |      - ^^^^^^^^^^^^^^^^^^^^^^ `Iterator::Item` changed to `Option<(&str, &str)>` here
   | |______|
   |        `Iterator::Item` changed to `Result<Option<(&str, &str)>, ParseError>` here
note: required by a bound in `collect`
  --> /rustc/ac68faa20c58cbccd01ee7208bf3b6e93a7d7f96/library\core\src\iter\traits\iterator.rs:2079:4

Some errors have detailed explanations: E0277, E0432.
For more information about an error, try `rustc --explain E0277`.
error: could not compile `rust_eval_harness` (lib test) due to 2 previous errors
```

### `rust_03_token_bucket` — Exact Sub-Millisecond Token Bucket Rate Limiter (`compile_or_typecheck`)
```text
red to parse this as an expression
   |
34 ~         (if *tokens < cost {
35 |             let retry_after_ms = ((cost - *tokens + self.refill_per_sec - 1) / self.refill_per_sec) * 1000;
36 |             return Err(retry_after_ms);
37 ~         })
   |

error[E0614]: type `u32` cannot be dereferenced
  --> src\lib.rs:39:19
   |
39 |         *tokens = *tokens.saturating_sub(cost);
   |                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^ can't be dereferenced

error[E0614]: type `u32` cannot be dereferenced
  --> src\lib.rs:40:12
   |
40 |         Ok(*tokens)
   |            ^^^^^^^ can't be dereferenced

Some errors have detailed explanations: E0277, E0308, E0599, E0614.
For more information about an error, try `rustc --explain E0277`.
warning: `rust_eval_harness` (lib test) generated 1 warning
error: could not compile `rust_eval_harness` (lib test) due to 15 previous errors; 1 warning emitted
```

### `rust_04_chunk_by_iter` — Lazy Generic ChunkBy Iterator Adapter (`compile_or_typecheck`)
```text
nt_chunk.push(next_item.clone());
   |                                        ---- ^^^^^^^^^^^^^^^^^ expected associated type, found `&<I as Iterator>::Item`
   |                                        |
   |                                        arguments to this method are incorrect
   |
   = note: expected associated type `_`
                    found reference `&_`
note: `<I as Iterator>::Item` does not implement `Clone`, so `&<I as Iterator>::Item` was cloned instead
  --> src\lib.rs:43:45
   |
43 |                     self.current_chunk.push(next_item.clone());
   |                                             ^^^^^^^^^
note: method defined here
  --> /rustc/ac68faa20c58cbccd01ee7208bf3b6e93a7d7f96/library\alloc\src\vec\mod.rs:1003:11

For more information about this error, try `rustc --explain E0308`.
error: could not compile `rust_eval_harness` (lib test) due to 3 previous errors
```

### `rust_05_trie_autocomplete` — Weighted Prefix Autocomplete Trie (`compile_or_typecheck`)
```text
    chars.pop();
   |                       ^^^ method not found in `&mut Chars<'_>`

error[E0499]: cannot borrow `*node` as mutable more than once at a time
  --> src\lib.rs:32:57
   |
31 |                 if let Some(child) = node.children.get_mut(&c) {
   |                                      ------------- first mutable borrow occurs here
32 |                     if remove_helper(child, chars, Some(node), Some(c)) {
   |                                                         ^^^^ second mutable borrow occurs here
33 |                         if child.children.is_empty() && child.score.is_none() {
   |                            -------------- first borrow later used here

Some errors have detailed explanations: E0277, E0499, E0599, E0614.
For more information about an error, try `rustc --explain E0277`.
error: could not compile `rust_eval_harness` (lib test) due to 8 previous errors
```

### `rust_06_interval_set` — Disjoint Half-Open Interval Set with Merge & Subtract (`compile_or_typecheck`)
```text
lora-eval\rust_harness)
error[E0384]: cannot assign to immutable argument `start`
  --> src\lib.rs:31:17
   |
31 |                 start = min(start, s);
   |                 ^^^^^^^^^^^^^^^^^^^^^ cannot assign to immutable argument
   |
help: consider making this binding mutable
   |
13 |     pub fn insert(&mut self, mut start: u64, end: u64) {
   |                              +++

error[E0384]: cannot assign to immutable argument `end`
  --> src\lib.rs:32:17
   |
32 |                 end = max(end, e);
   |                 ^^^^^^^^^^^^^^^^^ cannot assign to immutable argument
   |
help: consider making this binding mutable
   |
13 |     pub fn insert(&mut self, start: u64, mut end: u64) {
   |                                          +++

For more information about this error, try `rustc --explain E0384`.
error: could not compile `rust_eval_harness` (lib test) due to 2 previous errors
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
  --> src\lib.rs:63:31
   |
63 |                         if op == "(" || precedence(token) > precedence(op) {
   |                               ^^ no implementation for `&str == str`
   |
   = help: the trait `PartialEq<str>` is not implemented for `&str`
   = note: required for `&&str` to implement `PartialEq<&str>`
help: consider dereferencing here
   |
63 |                         if *op == "(" || precedence(token) > precedence(op) {
   |                            +

For more information about this error, try `rustc --explain E0277`.
error: could not compile `rust_eval_harness` (lib test) due to 1 previous error
```

### `rust_09_cow_template` — Zero-Allocation Cow<'a, str> Template Renderer (`unit_tests`)
```text
Compiling rust_eval_harness v0.1.0 (C:\Users\Piyush\.gemini\antigravity\scratch\qwen-lora-eval\rust_harness)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.62s
     Running unittests src\lib.rs (target\debug\deps\rust_eval_harness-04888d7030663c21.exe)
error: test failed, to rerun pass `--lib`
```

### `rust_10_dag_wave_scheduler` — Parallel DAG Execution Wave Scheduler (`unit_tests`)
```text
Compiling rust_eval_harness v0.1.0 (C:\Users\Piyush\.gemini\antigravity\scratch\qwen-lora-eval\rust_harness)
warning: unused import: `HashMap`
 --> src\lib.rs:1:24
  |
1 | use std::collections::{HashMap, HashSet, VecDeque};
  |                        ^^^^^^^
  |
  = note: `#[warn(unused_imports)]` (part of `#[warn(unused)]`) on by default

warning: `rust_eval_harness` (lib test) generated 1 warning (run `cargo fix --lib -p rust_eval_harness --tests` to apply 1 suggestion)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.64s
     Running unittests src\lib.rs (target\debug\deps\rust_eval_harness-04888d7030663c21.exe)
error: test failed, to rerun pass `--lib`
```
