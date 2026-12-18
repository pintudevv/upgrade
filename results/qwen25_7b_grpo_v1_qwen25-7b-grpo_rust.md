# Baseline Evaluation Report — `qwen25-7b-grpo`

- **Timestamp (UTC):** `2026-12-18T09-43-57Z`
- **Overall Score:** **0 / 10** (0.0%)

## Track Breakdown

| Track | Score | Pass Rate | Compile / Type Errors | Unit Test Failures | Other Errors | Avg Gen (s) | Avg Test (s) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Rust (`cargo test`) | **0/10** | 0.0% | 8 | 2 | 0 | 28.8s | 1.3s |

## Per-Task Results

| Task ID | Track | Difficulty | Status | Failure Stage | Tests (P/F) | Gen (s) | Tokens |
|---|---|---|---|---|---:|---:|---:|
| `rust_01_lru_cache` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 29.3s | 430 |
| `rust_02_zero_copy_kv_parser` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 28.0s | 433 |
| `rust_03_token_bucket` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 22.6s | 373 |
| `rust_04_chunk_by_iter` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 19.8s | 327 |
| `rust_05_trie_autocomplete` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 33.2s | 553 |
| `rust_06_interval_set` | `rust` | hard | **FAIL** | `compile_or_typecheck` | 0/0 | 32.7s | 541 |
| `rust_07_bounded_channel` | `rust` | hard | **FAIL** | `compile_or_typecheck` | 0/0 | 32.5s | 531 |
| `rust_08_checked_expr_eval` | `rust` | hard | **FAIL** | `compile_or_typecheck` | 0/0 | 41.4s | 631 |
| `rust_09_cow_template` | `rust` | medium | **FAIL** | `unit_tests` | 0/2 | 25.2s | 406 |
| `rust_10_dag_wave_scheduler` | `rust` | hard | **FAIL** | `unit_tests` | 1/1 | 23.6s | 388 |

## Diagnostic Failure Log

### `rust_01_lru_cache` — Generic LRU Cache (`compile_or_typecheck`)
```text
Compiling rust_eval_harness v0.1.0 (C:\Users\Piyush\.gemini\antigravity\scratch\qwen-lora-eval\rust_harness)
error[E0507]: cannot move out of `*old_value` which is behind a mutable reference
  --> src\lib.rs:49:18
   |
49 |             Some(*old_value)
   |                  ^^^^^^^^^^ move occurs because `*old_value` has type `V`, which does not implement the `Copy` trait
   |
help: if `V` implemented `Clone`, you could clone the value
  --> src\lib.rs:11:28
   |
11 | impl<K: Eq + Hash + Clone, V> LruCache<K, V> {
   |                            ^ consider constraining this type parameter with `Clone`
...
49 |             Some(*old_value)
   |                  ---------- you could clone this value

For more information about this error, try `rustc --explain E0507`.
error: could not compile `rust_eval_harness` (lib test) due to 1 previous error
```

### `rust_02_zero_copy_kv_parser` — Zero-Copy Key-Value Config Parser (`compile_or_typecheck`)
```text
 `Result<_, ParseError>`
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
36 |                     Some(Err(ParseError::UnclosedQuote(i + 1)))
   |                     +++++                                     +

Some errors have detailed explanations: E0277, E0308.
For more information about an error, try `rustc --explain E0277`.
warning: `rust_eval_harness` (lib test) generated 1 warning
error: could not compile `rust_eval_harness` (lib test) due to 3 previous errors; 1 warning emitted
```

### `rust_03_token_bucket` — Exact Sub-Millisecond Token Bucket Rate Limiter (`compile_or_typecheck`)
```text
e required to parse this as an expression
   |
33 ~         (if *tokens < cost {
34 |             let retry_after_ms = ((cost - *tokens + self.refill_per_sec - 1) / self.refill_per_sec) * 1000;
35 |             return Err(retry_after_ms);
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
error: could not compile `rust_eval_harness` (lib test) due to 14 previous errors; 1 warning emitted
```

### `rust_04_chunk_by_iter` — Lazy Generic ChunkBy Iterator Adapter (`compile_or_typecheck`)
```text
:41
   |
37 |                 self.current_chunk.push(next.clone());
   |                                    ---- ^^^^^^^^^^^^ expected associated type, found `&<I as Iterator>::Item`
   |                                    |
   |                                    arguments to this method are incorrect
   |
   = note: expected associated type `_`
                    found reference `&_`
note: `<I as Iterator>::Item` does not implement `Clone`, so `&<I as Iterator>::Item` was cloned instead
  --> src\lib.rs:37:41
   |
37 |                 self.current_chunk.push(next.clone());
   |                                         ^^^^
note: method defined here
  --> /rustc/ac68faa20c58cbccd01ee7208bf3b6e93a7d7f96/library\alloc\src\vec\mod.rs:1003:11

For more information about this error, try `rustc --explain E0308`.
error: could not compile `rust_eval_harness` (lib test) due to 2 previous errors
```

### `rust_05_trie_autocomplete` — Weighted Prefix Autocomplete Trie (`compile_or_typecheck`)
```text
Compiling rust_eval_harness v0.1.0 (C:\Users\Piyush\.gemini\antigravity\scratch\qwen-lora-eval\rust_harness)
error: mismatched closing delimiter: `}`
  --> src\lib.rs:71:27
   |
 8 | impl AutocompleteTrie {
   |                       - closing delimiter possibly meant for this
...
71 |     fn collect_suggestions(&self, node: &TrieNode, prefix: &str, heap: &mut BinaryHeap<(u32, String)>> {
   |                           ^ unclosed delimiter
...
81 | }
   | ^ mismatched closing delimiter

error: could not compile `rust_eval_harness` (lib test) due to 1 previous error
```

### `rust_06_interval_set` — Disjoint Half-Open Interval Set with Merge & Subtract (`compile_or_typecheck`)
```text
lora-eval\rust_harness)
error[E0384]: cannot assign to immutable argument `start`
  --> src\lib.rs:33:17
   |
33 |                 start = min(start, s);
   |                 ^^^^^^^^^^^^^^^^^^^^^ cannot assign to immutable argument
   |
help: consider making this binding mutable
   |
15 |     pub fn insert(&mut self, mut start: u64, end: u64) {
   |                              +++

error[E0384]: cannot assign to immutable argument `end`
  --> src\lib.rs:34:17
   |
34 |                 end = max(end, e);
   |                 ^^^^^^^^^^^^^^^^^ cannot assign to immutable argument
   |
help: consider making this binding mutable
   |
15 |     pub fn insert(&mut self, start: u64, mut end: u64) {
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
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.04s
     Running unittests src\lib.rs (target\debug\deps\rust_eval_harness-04888d7030663c21.exe)
error: test failed, to rerun pass `--lib`
```

### `rust_10_dag_wave_scheduler` — Parallel DAG Execution Wave Scheduler (`unit_tests`)
```text
Compiling rust_eval_harness v0.1.0 (C:\Users\Piyush\.gemini\antigravity\scratch\qwen-lora-eval\rust_harness)
warning: unused imports: `HashMap` and `HashSet`
 --> src\lib.rs:1:24
  |
1 | use std::collections::{HashMap, HashSet, VecDeque};
  |                        ^^^^^^^  ^^^^^^^
  |
  = note: `#[warn(unused_imports)]` (part of `#[warn(unused)]`) on by default

warning: `rust_eval_harness` (lib test) generated 1 warning (run `cargo fix --lib -p rust_eval_harness --tests` to apply 1 suggestion)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.58s
     Running unittests src\lib.rs (target\debug\deps\rust_eval_harness-04888d7030663c21.exe)
error: test failed, to rerun pass `--lib`
```
