# Baseline Evaluation Report — `qwen3.5-rust-sft-grpo-r32-4b`

- **Timestamp (UTC):** `2026-12-18T07-17-35Z`
- **Overall Score:** **0 / 10** (0.0%)

## Track Breakdown

| Track | Score | Pass Rate | Compile / Type Errors | Unit Test Failures | Other Errors | Avg Gen (s) | Avg Test (s) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Rust (`cargo test`) | **0/10** | 0.0% | 9 | 0 | 1 | 52.3s | 5.6s |

## Per-Task Results

| Task ID | Track | Difficulty | Status | Failure Stage | Tests (P/F) | Gen (s) | Tokens |
|---|---|---|---|---|---:|---:|---:|
| `rust_01_lru_cache` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 109.1s | 4760 |
| `rust_02_zero_copy_kv_parser` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 29.1s | 1025 |
| `rust_03_token_bucket` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 117.7s | 5000 |
| `rust_04_chunk_by_iter` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 13.2s | 556 |
| `rust_05_trie_autocomplete` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 32.7s | 1405 |
| `rust_06_interval_set` | `rust` | hard | **FAIL** | `compile_or_typecheck` | 0/0 | 40.8s | 1760 |
| `rust_07_bounded_channel` | `rust` | hard | **FAIL** | `compile_or_typecheck` | 0/0 | 20.7s | 884 |
| `rust_08_checked_expr_eval` | `rust` | hard | **FAIL** | `compile_or_typecheck` | 0/0 | 66.2s | 2860 |
| `rust_09_cow_template` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 66.7s | 2920 |
| `rust_10_dag_wave_scheduler` | `rust` | hard | **FAIL** | `timeout` | 0/0 | 27.1s | 1153 |

## Diagnostic Failure Log

### `rust_01_lru_cache` — Generic LRU Cache (`compile_or_typecheck`)
```text
ry<K, Option<V>> for LruCache<K, V> {
    |                                         ^^^^^^^^^^^ not found in `std::ops`

error[E0405]: cannot find trait `RemoveEntry` in module `std::ops`
   --> src\lib.rs:249:41
    |
249 | impl<K: Eq + Hash + Clone, V> std::ops::RemoveEntry<&K, Option<V>> for LruCache<K, V> {
    |                                         ^^^^^^^^^^^ not found in `std::ops`

warning: unused import: `std::collections::hash_map::DefaultHasher`
 --> src\lib.rs:1:5
  |
1 | use std::collections::hash_map::DefaultHasher;
  |     ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  |
  = note: `#[warn(unused_imports)]` (part of `#[warn(unused)]`) on by default

For more information about this error, try `rustc --explain E0405`.
warning: `rust_eval_harness` (lib test) generated 1 warning
error: could not compile `rust_eval_harness` (lib test) due to 10 previous errors; 1 warning emitted
```

### `rust_02_zero_copy_kv_parser` — Zero-Copy Key-Value Config Parser (`compile_or_typecheck`)
```text
Compiling rust_eval_harness v0.1.0 (C:\Users\Piyush\.gemini\antigravity\scratch\qwen-lora-eval\rust_harness)
error[E0599]: no method named `is_ascii_whitespace` found for reference `&str` in the current scope
  --> src\lib.rs:53:80
   |
53 |             if !trailing.is_empty() && !trailing.starts_with('#') && !trailing.is_ascii_whitespace() {
   |                                                                                ^^^^^^^^^^^^^^^^^^^
   |
help: there is a method `split_ascii_whitespace` with a similar name
   |
53 -             if !trailing.is_empty() && !trailing.starts_with('#') && !trailing.is_ascii_whitespace() {
53 +             if !trailing.is_empty() && !trailing.starts_with('#') && !trailing.split_ascii_whitespace() {
   |

For more information about this error, try `rustc --explain E0599`.
error: could not compile `rust_eval_harness` (lib test) due to 1 previous error
```

### `rust_03_token_bucket` — Exact Sub-Millisecond Token Bucket Rate Limiter (`compile_or_typecheck`)
```text
|         ^^^^^^^^

error[E0433]: cannot find type `RateLimiter` in this scope
  --> src\lib.rs:23:17
   |
23 |         let _ = RateLimiter::new(0, 10);
   |                 ^^^^^^^^^^^ use of undeclared type `RateLimiter`

error[E0433]: cannot find type `RateLimiter` in this scope
  --> src\lib.rs:29:27
   |
29 |         let mut limiter = RateLimiter::new(5, 2);
   |                           ^^^^^^^^^^^ use of undeclared type `RateLimiter`

error[E0433]: cannot find type `RateLimiter` in this scope
  --> src\lib.rs:51:27
   |
51 |         let mut limiter = RateLimiter::new(10, 3);
   |                           ^^^^^^^^^^^ use of undeclared type `RateLimiter`

For more information about this error, try `rustc --explain E0433`.
warning: `rust_eval_harness` (lib test) generated 3 warnings
error: could not compile `rust_eval_harness` (lib test) due to 3 previous errors; 3 warnings emitted
```

### `rust_04_chunk_by_iter` — Lazy Generic ChunkBy Iterator Adapter (`compile_or_typecheck`)
```text
s\Piyush\.gemini\antigravity\scratch\qwen-lora-eval\rust_harness)
error[E0308]: mismatched types
  --> src\lib.rs:32:46
   |
32 |             if (self.predicate)(&self.prev?, curr) {
   |                ----------------              ^^^^ expected `&<I as Iterator>::Item`, found associated type
   |                |
   |                arguments to this function are incorrect
   |
   = note:    expected reference `&_`
           found associated type `_`
note: callable defined here
  --> src\lib.rs:24:8
   |
24 |     F: FnMut(&I::Item, &I::Item) -> bool,
   |        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
help: consider borrowing here
   |
32 |             if (self.predicate)(&self.prev?, &curr) {
   |                                              +

For more information about this error, try `rustc --explain E0308`.
error: could not compile `rust_eval_harness` (lib test) due to 1 previous error
```

### `rust_05_trie_autocomplete` — Weighted Prefix Autocomplete Trie (`compile_or_typecheck`)
```text
:13
   |
40 |         let mut node = &mut self.root;
   |                        -------------- first mutable borrow occurs here
...
49 |             self.prune(node);
   |             ^^^^       ---- first borrow later used here
   |             |
   |             second mutable borrow occurs here

warning: variable does not need to be mutable
  --> src\lib.rs:75:13
   |
75 |         let mut children: Vec<_> = node.children.drain().collect();
   |             ----^^^^^^^^
   |             |
   |             help: remove this `mut`
   |
   = note: `#[warn(unused_mut)]` (part of `#[warn(unused)]`) on by default

Some errors have detailed explanations: E0119, E0499.
For more information about an error, try `rustc --explain E0119`.
warning: `rust_eval_harness` (lib test) generated 2 warnings
error: could not compile `rust_eval_harness` (lib test) due to 3 previous errors; 2 warnings emitted
```

### `rust_06_interval_set` — Disjoint Half-Open Interval Set with Merge & Subtract (`compile_or_typecheck`)
```text
start {
   |                         ^^^^^ expected `&u64`, found `u64`
   |
help: consider dereferencing the borrow
   |
44 |                 if *s >= start {
   |                    +

error[E0308]: mismatched types
  --> src\lib.rs:46:21
   |
46 |                     (s, start)
   |                     ^^^^^^^^^^ expected `bool`, found `(&u64, u64)`
   |
   = note: expected type `bool`
             found tuple `(&u64, u64)`

error[E0308]: mismatched types
  --> src\lib.rs:49:21
   |
49 |                     (end, *e)
   |                     ^^^^^^^^^ expected `bool`, found `(u64, u64)`
   |
   = note: expected type `bool`
             found tuple `(u64, u64)`

For more information about this error, try `rustc --explain E0308`.
warning: `rust_eval_harness` (lib test) generated 1 warning
error: could not compile `rust_eval_harness` (lib test) due to 8 previous errors; 1 warning emitted
```

### `rust_07_bounded_channel` — Thread-Safe Blocking Bounded Queue (`compile_or_typecheck`)
```text
oundedQueue<i32>`, the trait `Sync` is not implemented for `std::sync::mpsc::Receiver<i32>`
note: required because it appears within the type `BoundedQueue<i32>`
   --> src\lib.rs:12:12
    |
 12 | pub struct BoundedQueue<T> {
    |            ^^^^^^^^^^^^
    = note: required for `Arc<BoundedQueue<i32>>` to implement `Send`
note: required because it's used within this closure
   --> src\lib.rs:135:44
    |
135 |         let blocked_sender = thread::spawn(move || q2_clone.push(2));
    |                                            ^^^^^^^
note: required by a bound in `spawn`
   --> /rustc/ac68faa20c58cbccd01ee7208bf3b6e93a7d7f96/library\std\src\thread\functions.rs:125:0

Some errors have detailed explanations: E0061, E0277, E0308, E0599, E0614.
For more information about an error, try `rustc --explain E0061`.
error: could not compile `rust_eval_harness` (lib test) due to 9 previous errors
```

### `rust_08_checked_expr_eval` — Checked Recursive-Descent Arithmetic Evaluator (`compile_or_typecheck`)
```text
pes
    |
    = note: expected enum `Result<i64, EvalError>`
               found type `i64`
help: try wrapping the expression in `Ok`
    |
167 |                 Ok(result)
    |                 +++      +

error[E0515]: cannot return value referencing temporary value
  --> src\lib.rs:27:9
   |
27 | /         Token {
28 | |             kind: TokenKind::Number(&value.to_string()),
   | |                                      ----------------- temporary value created here
29 | |             value,
30 | |         }
   | |_________^ returns a value referencing data owned by the current function

Some errors have detailed explanations: E0277, E0308, E0369, E0515, E0599.
For more information about an error, try `rustc --explain E0277`.
warning: `rust_eval_harness` (lib test) generated 1 warning
error: could not compile `rust_eval_harness` (lib test) due to 16 previous errors; 1 warning emitted
```

### `rust_09_cow_template` — Zero-Allocation Cow<'a, str> Template Renderer (`compile_or_typecheck`)
```text
Compiling rust_eval_harness v0.1.0 (C:\Users\Piyush\.gemini\antigravity\scratch\qwen-lora-eval\rust_harness)
error: this file contains an unclosed delimiter
   --> src\lib.rs:380:2
    |
 60 | mod tests {
    |           - unclosed delimiter
...
334 |     fn test_escaped21() {
    |                         - unclosed delimiter
335 |         let vars = HashMap::from([
    |                                 -- unclosed delimiter
    |                                 |
    |                                 unclosed delimiter
...
380 |
    | ^

error: could not compile `rust_eval_harness` (lib test) due to 1 previous error
```

### `rust_10_dag_wave_scheduler` — Parallel DAG Execution Wave Scheduler (`timeout`)
```text
Cargo test timed out
```
