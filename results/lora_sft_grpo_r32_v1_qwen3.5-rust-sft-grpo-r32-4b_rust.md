# Baseline Evaluation Report — `qwen3.5-rust-sft-grpo-r32-4b`

- **Timestamp (UTC):** `2026-12-18T07-07-45Z`
- **Overall Score:** **0 / 10** (0.0%)

## Track Breakdown

| Track | Score | Pass Rate | Compile / Type Errors | Unit Test Failures | Other Errors | Avg Gen (s) | Avg Test (s) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Rust (`cargo test`) | **0/10** | 0.0% | 9 | 1 | 0 | 22.6s | 1.0s |

## Per-Task Results

| Task ID | Track | Difficulty | Status | Failure Stage | Tests (P/F) | Gen (s) | Tokens |
|---|---|---|---|---|---:|---:|---:|
| `rust_01_lru_cache` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 54.7s | 2500 |
| `rust_02_zero_copy_kv_parser` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 11.6s | 512 |
| `rust_03_token_bucket` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 54.5s | 2500 |
| `rust_04_chunk_by_iter` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 6.4s | 277 |
| `rust_05_trie_autocomplete` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 15.7s | 702 |
| `rust_06_interval_set` | `rust` | hard | **FAIL** | `compile_or_typecheck` | 0/0 | 19.6s | 878 |
| `rust_07_bounded_channel` | `rust` | hard | **FAIL** | `compile_or_typecheck` | 0/0 | 10.0s | 442 |
| `rust_08_checked_expr_eval` | `rust` | hard | **FAIL** | `compile_or_typecheck` | 0/0 | 32.0s | 1428 |
| `rust_09_cow_template` | `rust` | medium | **FAIL** | `unit_tests` | 0/2 | 9.6s | 420 |
| `rust_10_dag_wave_scheduler` | `rust` | hard | **FAIL** | `compile_or_typecheck` | 0/0 | 12.6s | 565 |

## Diagnostic Failure Log

### `rust_01_lru_cache` — Generic LRU Cache (`compile_or_typecheck`)
```text
Compiling rust_eval_harness v0.1.0 (C:\Users\Piyush\.gemini\antigravity\scratch\qwen-lora-eval\rust_harness)
error: this file contains an unclosed delimiter
   --> src\lib.rs:346:2
    |
281 | impl<K: Eq + Hash + Clone, V> std::ops::RemoveEntry<&K, &V> for LruCache<K, V> {
    |                                                                                - unclosed delimiter
282 |     fn remove_entry(&mut self, key: &K) -> Option<(K, V)> {
    |                                                           - unclosed delimiter
283 |         let key = key.clone();
284 |         match self.get(&key) {
    |                              - unclosed delimiter
285 |             Some(v) => {
    |                        - unclosed delimiter
...
346 |
    | ^

error: could not compile `rust_eval_harness` (lib test) due to 1 previous error
```

### `rust_02_zero_copy_kv_parser` — Zero-Copy Key-Value Config Parser (`compile_or_typecheck`)
```text
Compiling rust_eval_harness v0.1.0 (C:\Users\Piyush\.gemini\antigravity\scratch\qwen-lora-eval\rust_harness)
error[E0599]: no method named `is_whitespace` found for reference `&str` in the current scope
  --> src\lib.rs:53:80
   |
53 |             if !trailing.is_empty() && !trailing.starts_with('#') && !trailing.is_whitespace() {
   |                                                                                ^^^^^^^^^^^^^
   |
help: there is a method `split_ascii_whitespace` with a similar name
   |
53 -             if !trailing.is_empty() && !trailing.starts_with('#') && !trailing.is_whitespace() {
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
Compiling rust_eval_harness v0.1.0 (C:\Users\Piyush\.gemini\antigravity\scratch\qwen-lora-eval\rust_harness)
error[E0599]: no method named `predicate` found for mutable reference `&mut ChunkBy<I, F>` in the current scope
  --> src\lib.rs:32:21
   |
32 |             if self.predicate(&self.prev?, curr) {
   |                     ^^^^^^^^^ field, not a method
   |
help: there is a method `product` with a similar name, but with different arguments
  --> /rustc/ac68faa20c58cbccd01ee7208bf3b6e93a7d7f96/library\core\src\iter\traits\iterator.rs:3703:4
help: to call the type parameter stored in `predicate`, surround the field access with parentheses
   |
32 |             if (self.predicate)(&self.prev?, curr) {
   |                +              +

For more information about this error, try `rustc --explain E0599`.
error: could not compile `rust_eval_harness` (lib test) due to 1 previous error
```

### `rust_05_trie_autocomplete` — Weighted Prefix Autocomplete Trie (`compile_or_typecheck`)
```text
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

Some errors have detailed explanations: E0119, E0308, E0499.
For more information about an error, try `rustc --explain E0119`.
warning: `rust_eval_harness` (lib test) generated 2 warnings
error: could not compile `rust_eval_harness` (lib test) due to 4 previous errors; 2 warnings emitted
```

### `rust_06_interval_set` — Disjoint Half-Open Interval Set with Merge & Subtract (`compile_or_typecheck`)
```text
           ^^^^^ expected `&u64`, found `u64`
   |
help: consider dereferencing the borrow
   |
63 |             .any(|(s, e)| *s <= point && point < e)
   |                           +

error[E0308]: mismatched types
  --> src\lib.rs:63:49
   |
63 |             .any(|(s, e)| s <= point && point < e)
   |                                         -----   ^ expected `u64`, found `&u64`
   |                                         |
   |                                         expected because this is `u64`
   |
help: consider dereferencing the borrow
   |
63 |             .any(|(s, e)| s <= point && point < *e)
   |                                                 +

For more information about this error, try `rustc --explain E0308`.
warning: `rust_eval_harness` (lib test) generated 1 warning
error: could not compile `rust_eval_harness` (lib test) due to 11 previous errors; 1 warning emitted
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
s
    |
    = note: expected enum `Result<i64, EvalError>`
               found type `i64`
help: try wrapping the expression in `Ok`
    |
161 |                 Ok(-result)
    |                 +++       +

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

### `rust_09_cow_template` — Zero-Allocation Cow<'a, str> Template Renderer (`unit_tests`)
```text
Compiling rust_eval_harness v0.1.0 (C:\Users\Piyush\.gemini\antigravity\scratch\qwen-lora-eval\rust_harness)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.19s
     Running unittests src\lib.rs (target\debug\deps\rust_eval_harness-04888d7030663c21.exe)
error: test failed, to rerun pass `--lib`
```

### `rust_10_dag_wave_scheduler` — Parallel DAG Execution Wave Scheduler (`compile_or_typecheck`)
```text
    ^^^^^^ not found in this scope

error[E0425]: cannot find value `target` in this scope
  --> src\lib.rs:54:34
   |
54 |                     if in_degree[target] == 0 {
   |                                  ^^^^^^ not found in this scope

error[E0425]: cannot find value `target` in this scope
  --> src\lib.rs:55:42
   |
55 |                         available.insert(target);
   |                                          ^^^^^^ not found in this scope

error[E0599]: no method named `drain` found for struct `BTreeSet<T, A>` in the current scope
  --> src\lib.rs:50:28
   |
50 |         for i in available.drain(..) {
   |                            ^^^^^ method not found in `BTreeSet<usize>`

Some errors have detailed explanations: E0425, E0599.
For more information about an error, try `rustc --explain E0425`.
error: could not compile `rust_eval_harness` (lib test) due to 4 previous errors
```
