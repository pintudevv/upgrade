# Baseline Evaluation Report — `qwen3.5-rust-grpo-4b`

- **Timestamp (UTC):** `2026-12-18T04-58-36Z`
- **Overall Score:** **0 / 10** (0.0%)

## Track Breakdown

| Track | Score | Pass Rate | Compile / Type Errors | Unit Test Failures | Other Errors | Avg Gen (s) | Avg Test (s) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Rust (`cargo test`) | **0/10** | 0.0% | 8 | 2 | 0 | 25.8s | 0.6s |

## Per-Task Results

| Task ID | Track | Difficulty | Status | Failure Stage | Tests (P/F) | Gen (s) | Tokens |
|---|---|---|---|---|---:|---:|---:|
| `rust_01_lru_cache` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 16.0s | 683 |
| `rust_02_zero_copy_kv_parser` | `rust` | medium | **FAIL** | `unit_tests` | 0/2 | 16.0s | 711 |
| `rust_03_token_bucket` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 55.4s | 2500 |
| `rust_04_chunk_by_iter` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 8.3s | 360 |
| `rust_05_trie_autocomplete` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 16.2s | 725 |
| `rust_06_interval_set` | `rust` | hard | **FAIL** | `compile_or_typecheck` | 0/0 | 17.7s | 792 |
| `rust_07_bounded_channel` | `rust` | hard | **FAIL** | `compile_or_typecheck` | 0/0 | 17.1s | 761 |
| `rust_08_checked_expr_eval` | `rust` | hard | **FAIL** | `compile_or_typecheck` | 0/0 | 21.5s | 957 |
| `rust_09_cow_template` | `rust` | medium | **FAIL** | `unit_tests` | 0/2 | 33.3s | 1484 |
| `rust_10_dag_wave_scheduler` | `rust` | hard | **FAIL** | `compile_or_typecheck` | 0/0 | 56.3s | 2500 |

## Diagnostic Failure Log

### `rust_01_lru_cache` — Generic LRU Cache (`compile_or_typecheck`)
```text
 it:
   |
11 | impl<K: Eq + Hash + Clone, V: Clone> LruCache<K, V> {
   |                             +++++++

error[E0308]: mismatched types
  --> src\lib.rs:62:33
   |
62 |                     if let Some(&evicted_key) = _evicted {
   |                                 ^^^^^^^^^^^^    -------- this expression has type `Option<(K, V)>`
   |                                 |
   |                                 expected `(K, V)`, found `&_`
   |
   = note:  expected tuple `(K, V)`
           found reference `&_`
help: consider removing `&` from the pattern
   |
62 -                     if let Some(&evicted_key) = _evicted {
62 +                     if let Some(evicted_key) = _evicted {
   |

Some errors have detailed explanations: E0308, E0599.
For more information about an error, try `rustc --explain E0308`.
error: could not compile `rust_eval_harness` (lib test) due to 3 previous errors
```

### `rust_02_zero_copy_kv_parser` — Zero-Copy Key-Value Config Parser (`unit_tests`)
```text
Compiling rust_eval_harness v0.1.0 (C:\Users\Piyush\.gemini\antigravity\scratch\qwen-lora-eval\rust_harness)
warning: unused import: `std::str::Chars`
 --> src\lib.rs:1:5
  |
1 | use std::str::Chars;
  |     ^^^^^^^^^^^^^^^
  |
  = note: `#[warn(unused_imports)]` (part of `#[warn(unused)]`) on by default

warning: `rust_eval_harness` (lib test) generated 1 warning (run `cargo fix --lib -p rust_eval_harness --tests` to apply 1 suggestion)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.22s
     Running unittests src\lib.rs (target\debug\deps\rust_eval_harness-04888d7030663c21.exe)
error: test failed, to rerun pass `--lib`
```

### `rust_03_token_bucket` — Exact Sub-Millisecond Token Bucket Rate Limiter (`compile_or_typecheck`)
```text
Compiling rust_eval_harness v0.1.0 (C:\Users\Piyush\.gemini\antigravity\scratch\qwen-lora-eval\rust_harness)
error: this file contains an unclosed delimiter
   --> src\lib.rs:230:2
    |
 23 | impl RateLimiter {
    |                  - unclosed delimiter
...
 45 |     pub fn check(&mut self, client_id: &str, now_ms: u64, cost: u32) -> Result<u32, u64> {
    |                                                                                          - unclosed delimiter
...
125 |         if client.balance >= cost_milli {
    |                                         - unclosed delimiter
...
230 |
    | ^

error: could not compile `rust_eval_harness` (lib test) due to 1 previous error
```

### `rust_04_chunk_by_iter` — Lazy Generic ChunkBy Iterator Adapter (`compile_or_typecheck`)
```text
  |
5 |     last_item: Option<I::Item>,
  |                          ^^^^ associated type `Item` not found

error[E0599]: no method named `clone` found for associated type `<I as Iterator>::Item` in the current scope
  --> src\lib.rs:42:46
   |
42 |                 self.current_chunk.push(item.clone());
   |                                              ^^^^^ method not found in `<I as Iterator>::Item`

error[E0599]: no method named `clone` found for associated type `<I as Iterator>::Item` in the current scope
  --> src\lib.rs:43:44
   |
43 |                 self.last_item = Some(item.clone());
   |                                            ^^^^^ method not found in `<I as Iterator>::Item`

Some errors have detailed explanations: E0220, E0599.
For more information about an error, try `rustc --explain E0220`.
error: could not compile `rust_eval_harness` (lib test) due to 4 previous errors
```

### `rust_05_trie_autocomplete` — Weighted Prefix Autocomplete Trie (`compile_or_typecheck`)
```text
is is `char`
   |
help: consider removing the borrow
   |
61 -             let child = node.children.iter().find(|(k, _)| *k == &c);
61 +             let child = node.children.iter().find(|(k, _)| *k == c);
   |

error[E0599]: no method named `iter` found for tuple `(char, Node)` in the current scope
  --> src\lib.rs:71:41
   |
71 |             for (i, (c, n)) in children.iter().enumerate() {
   |                                         ^^^^ method not found in `(char, Node)`
   |
help: one of the expressions' fields has a method of the same name
   |
71 |             for (i, (c, n)) in children.1.children.iter().enumerate() {
   |                                         +++++++++++

Some errors have detailed explanations: E0308, E0599, E0609.
For more information about an error, try `rustc --explain E0308`.
error: could not compile `rust_eval_harness` (lib test) due to 7 previous errors
```

### `rust_06_interval_set` — Disjoint Half-Open Interval Set with Merge & Subtract (`compile_or_typecheck`)
```text
arness)
warning: unused import: `std::cmp::Ordering`
 --> src\lib.rs:1:5
  |
1 | use std::cmp::Ordering;
  |     ^^^^^^^^^^^^^^^^^^
  |
  = note: `#[warn(unused_imports)]` (part of `#[warn(unused)]`) on by default

error[E0282]: type annotations needed for `Vec<_>`
  --> src\lib.rs:26:13
   |
26 |         let mut merged = Vec::new();
   |             ^^^^^^^^^^
...
29 |                 if s <= *last.1 {
   |                          ------ type must be known at this point
   |
help: consider giving `merged` an explicit type, where the type for type parameter `T` is specified
   |
26 |         let mut merged: Vec<T> = Vec::new();
   |                       ++++++++

For more information about this error, try `rustc --explain E0282`.
warning: `rust_eval_harness` (lib test) generated 1 warning
error: could not compile `rust_eval_harness` (lib test) due to 1 previous error; 1 warning emitted
```

### `rust_07_bounded_channel` — Thread-Safe Blocking Bounded Queue (`compile_or_typecheck`)
```text
          found type parameter `T`
help: try wrapping the expression in `Some`
   |
83 |                 return Some(data.remove(0));
   |                        +++++              +

error[E0308]: mismatched types
  --> src\lib.rs:87:33
   |
87 |             self.not_empty.wait(&mut *data).unwrap();
   |                            ---- ^^^^^^^^^^ expected `MutexGuard<'_, _>`, found `&mut Vec<T>`
   |                            |
   |                            arguments to this method are incorrect
   |
   = note:         expected struct `std::sync::MutexGuard<'_, _>`
           found mutable reference `&mut Vec<T>`
note: method defined here
  --> /rustc/ac68faa20c58cbccd01ee7208bf3b6e93a7d7f96/library\std\src\sync\poison\condvar.rs:125:11

For more information about this error, try `rustc --explain E0308`.
error: could not compile `rust_eval_harness` (lib test) due to 3 previous errors
```

### `rust_08_checked_expr_eval` — Checked Recursive-Descent Arithmetic Evaluator (`compile_or_typecheck`)
```text
 for mutable reference `&mut Chars<'_>` in the current scope
  --> src\lib.rs:92:27
   |
92 |         let start = chars.peek().copied().unwrap();
   |                           ^^^^
   |
help: there is a method `peekable` with a similar name
   |
92 |         let start = chars.peekable().copied().unwrap();
   |                               ++++

error[E0599]: no method named `peek` found for mutable reference `&mut Chars<'_>` in the current scope
   --> src\lib.rs:102:18
    |
102 |         if chars.peek().is_none() {
    |                  ^^^^
    |
help: there is a method `peekable` with a similar name
    |
102 |         if chars.peekable().is_none() {
    |                      ++++

Some errors have detailed explanations: E0308, E0599.
For more information about an error, try `rustc --explain E0308`.
error: could not compile `rust_eval_harness` (lib test) due to 10 previous errors
```

### `rust_09_cow_template` — Zero-Allocation Cow<'a, str> Template Renderer (`unit_tests`)
```text
Compiling rust_eval_harness v0.1.0 (C:\Users\Piyush\.gemini\antigravity\scratch\qwen-lora-eval\rust_harness)
warning: value assigned to `processed_placeholder` is never read
   --> src\lib.rs:102:37
    |
102 |     let mut processed_placeholder = false;
    |                                     ^^^^^ this value is reassigned later and never used
...
108 |     processed_placeholder = false;
    |     ----------------------------- `processed_placeholder` is overwritten here before the previous value is read
    |
    = note: `#[warn(unused_assignments)]` (part of `#[warn(unused)]`) on by default

warning: `rust_eval_harness` (lib test) generated 1 warning
    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.60s
     Running unittests src\lib.rs (target\debug\deps\rust_eval_harness-04888d7030663c21.exe)
error: test failed, to rerun pass `--lib`
```

### `rust_10_dag_wave_scheduler` — Parallel DAG Execution Wave Scheduler (`compile_or_typecheck`)
```text
Compiling rust_eval_harness v0.1.0 (C:\Users\Piyush\.gemini\antigravity\scratch\qwen-lora-eval\rust_harness)
error: this file contains an unclosed delimiter
   --> src\lib.rs:260:2
    |
 11 | ) -> Result<Vec<Vec<usize>>, DagError> {
    |                                        - unclosed delimiter
...
108 |     while !queue.is_empty() {
    |                             - unclosed delimiter
...
218 |         while !queue.is_empty() {
    |                                 - unclosed delimiter
...
223 |             for _ in 0..current_wave_size {
    |                                           - unclosed delimiter
...
260 |
    | ^

error: could not compile `rust_eval_harness` (lib test) due to 1 previous error
```
