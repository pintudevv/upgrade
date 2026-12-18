# Baseline Evaluation Report — `qwen3.5-rust-grpo-4b`

- **Timestamp (UTC):** `2026-12-18T05-11-19Z`
- **Overall Score:** **0 / 10** (0.0%)

## Track Breakdown

| Track | Score | Pass Rate | Compile / Type Errors | Unit Test Failures | Other Errors | Avg Gen (s) | Avg Test (s) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Rust (`cargo test`) | **0/10** | 0.0% | 7 | 3 | 0 | 45.5s | 1.6s |

## Per-Task Results

| Task ID | Track | Difficulty | Status | Failure Stage | Tests (P/F) | Gen (s) | Tokens |
|---|---|---|---|---|---:|---:|---:|
| `rust_01_lru_cache` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 30.7s | 1349 |
| `rust_02_zero_copy_kv_parser` | `rust` | medium | **FAIL** | `unit_tests` | 0/2 | 31.6s | 1414 |
| `rust_03_token_bucket` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 90.1s | 3928 |
| `rust_04_chunk_by_iter` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 17.4s | 718 |
| `rust_05_trie_autocomplete` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 33.8s | 1447 |
| `rust_06_interval_set` | `rust` | hard | **FAIL** | `compile_or_typecheck` | 0/0 | 37.0s | 1586 |
| `rust_07_bounded_channel` | `rust` | hard | **FAIL** | `compile_or_typecheck` | 0/0 | 35.4s | 1512 |
| `rust_08_checked_expr_eval` | `rust` | hard | **FAIL** | `compile_or_typecheck` | 0/0 | 44.9s | 1914 |
| `rust_09_cow_template` | `rust` | medium | **FAIL** | `unit_tests` | 0/2 | 59.7s | 2560 |
| `rust_10_dag_wave_scheduler` | `rust` | hard | **FAIL** | `unit_tests` | 1/1 | 74.5s | 3193 |

## Diagnostic Failure Log

### `rust_01_lru_cache` — Generic LRU Cache (`compile_or_typecheck`)
```text
key`
  --> src\lib.rs:68:39
   |
45 |     pub fn put(&mut self, key: K, value: V) -> Option<V> {
   |                           --- move occurs because `key` has type `K`, which does not implement the `Copy` trait
...
67 |                 self.entries.push_front((key, value));
   |                                          --- value moved here
68 |                 self.index_map.insert(key, self.entries.len() - 1);
   |                                       ^^^ value used here after move
   |
help: consider cloning the value if the performance cost is acceptable
   |
67 |                 self.entries.push_front((key.clone(), value));
   |                                             ++++++++

Some errors have detailed explanations: E0308, E0382.
For more information about an error, try `rustc --explain E0308`.
error: could not compile `rust_eval_harness` (lib test) due to 2 previous errors
```

### `rust_02_zero_copy_kv_parser` — Zero-Copy Key-Value Config Parser (`unit_tests`)
```text
Compiling rust_eval_harness v0.1.0 (C:\Users\Piyush\.gemini\antigravity\scratch\qwen-lora-eval\rust_harness)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.00s
     Running unittests src\lib.rs (target\debug\deps\rust_eval_harness-04888d7030663c21.exe)
error: test failed, to rerun pass `--lib`
```

### `rust_03_token_bucket` — Exact Sub-Millisecond Token Bucket Rate Limiter (`compile_or_typecheck`)
```text
                 ^^^^^^^^^^^^^^^^^^^ expected `u64`, found `u32`

error[E0277]: cannot divide `u64` by `u32`
   --> src\lib.rs:121:72
    |
121 |             let retry_after = (needed_milli + self.refill_per_sec - 1) / self.refill_per_sec;
    |                                                                        ^ no implementation for `u64 / u32`
    |
    = help: the trait `Div<u32>` is not implemented for `u64`
    = help: the following other types implement trait `Div<Rhs>`:
              `&u64` implements `Div<u64>`
              `&u64` implements `Div`
              `u64` implements `Div<&u64>`
              `u64` implements `Div<NonZero<u64>>`
              `u64` implements `Div`

Some errors have detailed explanations: E0277, E0308.
For more information about an error, try `rustc --explain E0277`.
error: could not compile `rust_eval_harness` (lib test) due to 5 previous errors
```

### `rust_04_chunk_by_iter` — Lazy Generic ChunkBy Iterator Adapter (`compile_or_typecheck`)
```text
Compiling rust_eval_harness v0.1.0 (C:\Users\Piyush\.gemini\antigravity\scratch\qwen-lora-eval\rust_harness)
error[E0220]: associated type `Item` not found for `I`
 --> src\lib.rs:4:27
  |
4 |     current_chunk: Vec<I::Item>,
  |                           ^^^^ associated type `Item` not found

error[E0220]: associated type `Item` not found for `I`
 --> src\lib.rs:5:26
  |
5 |     last_item: Option<I::Item>,
  |                          ^^^^ associated type `Item` not found

For more information about this error, try `rustc --explain E0220`.
error: could not compile `rust_eval_harness` (lib test) due to 2 previous errors
```

### `rust_05_trie_autocomplete` — Weighted Prefix Autocomplete Trie (`compile_or_typecheck`)
```text
            Some((_, n)) => node = n,
   |                                        ^ types differ in mutability
   |
   = note: expected mutable reference `&mut Node`
                      found reference `&Node`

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
error: could not compile `rust_eval_harness` (lib test) due to 4 previous errors
```

### `rust_06_interval_set` — Disjoint Half-Open Interval Set with Merge & Subtract (`compile_or_typecheck`)
```text
Compiling rust_eval_harness v0.1.0 (C:\Users\Piyush\.gemini\antigravity\scratch\qwen-lora-eval\rust_harness)
error[E0614]: type `u64` cannot be dereferenced
  --> src\lib.rs:27:25
   |
27 |                 if s <= *last.1 {
   |                         ^^^^^^^ can't be dereferenced

error[E0614]: type `u64` cannot be dereferenced
  --> src\lib.rs:28:21
   |
28 |                     *last.1 = e.max(*last.1);
   |                     ^^^^^^^ can't be dereferenced

error[E0614]: type `u64` cannot be dereferenced
  --> src\lib.rs:28:37
   |
28 |                     *last.1 = e.max(*last.1);
   |                                     ^^^^^^^ can't be dereferenced

For more information about this error, try `rustc --explain E0614`.
error: could not compile `rust_eval_harness` (lib test) due to 3 previous errors
```

### `rust_07_bounded_channel` — Thread-Safe Blocking Bounded Queue (`compile_or_typecheck`)
```text
'_, _>`
           found mutable reference `&mut Vec<T>`
note: method defined here
  --> /rustc/ac68faa20c58cbccd01ee7208bf3b6e93a7d7f96/library\std\src\sync\poison\condvar.rs:125:11

error[E0308]: mismatched types
  --> src\lib.rs:86:33
   |
86 |             self.not_empty.wait(&mut *data).unwrap();
   |                            ---- ^^^^^^^^^^ expected `MutexGuard<'_, _>`, found `&mut Vec<T>`
   |                            |
   |                            arguments to this method are incorrect
   |
   = note:         expected struct `std::sync::MutexGuard<'_, _>`
           found mutable reference `&mut Vec<T>`
note: method defined here
  --> /rustc/ac68faa20c58cbccd01ee7208bf3b6e93a7d7f96/library\std\src\sync\poison\condvar.rs:125:11

For more information about this error, try `rustc --explain E0308`.
error: could not compile `rust_eval_harness` (lib test) due to 2 previous errors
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
warning: value assigned to `saw_placeholder` is never read
  --> src\lib.rs:77:31
   |
77 |     let mut saw_placeholder = false;
   |                               ^^^^^ this value is reassigned later and never used
...
85 |     saw_placeholder = false;
   |     ----------------------- `saw_placeholder` is overwritten here before the previous value is read
   |
   = note: `#[warn(unused_assignments)]` (part of `#[warn(unused)]`) on by default

warning: `rust_eval_harness` (lib test) generated 1 warning
    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.58s
     Running unittests src\lib.rs (target\debug\deps\rust_eval_harness-04888d7030663c21.exe)
error: test failed, to rerun pass `--lib`
```

### `rust_10_dag_wave_scheduler` — Parallel DAG Execution Wave Scheduler (`unit_tests`)
```text
Compiling rust_eval_harness v0.1.0 (C:\Users\Piyush\.gemini\antigravity\scratch\qwen-lora-eval\rust_harness)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.77s
     Running unittests src\lib.rs (target\debug\deps\rust_eval_harness-04888d7030663c21.exe)
error: test failed, to rerun pass `--lib`
```
