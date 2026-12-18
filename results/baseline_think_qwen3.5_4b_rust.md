# Baseline Evaluation Report — `qwen3.5:4b`

- **Timestamp (UTC):** `2026-12-16T02-51-14Z`
- **Overall Score:** **0 / 10** (0.0%)

## Track Breakdown

| Track | Score | Pass Rate | Compile / Type Errors | Unit Test Failures | Other Errors | Avg Gen (s) | Avg Test (s) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Rust (`cargo test`) | **0/10** | 0.0% | 7 | 0 | 3 | 55.0s | 0.2s |

## Per-Task Results

| Task ID | Track | Difficulty | Status | Failure Stage | Tests (P/F) | Gen (s) | Tokens |
|---|---|---|---|---|---:|---:|---:|
| `rust_01_lru_cache` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 44.1s | 1514 |
| `rust_02_zero_copy_kv_parser` | `rust` | medium | **FAIL** | `empty_extraction` | 0/0 | 84.3s | 4096 |
| `rust_03_token_bucket` | `rust` | medium | **FAIL** | `empty_extraction` | 0/0 | 83.9s | 4096 |
| `rust_04_chunk_by_iter` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 83.8s | 4096 |
| `rust_05_trie_autocomplete` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 28.5s | 1383 |
| `rust_06_interval_set` | `rust` | hard | **FAIL** | `compile_or_typecheck` | 0/0 | 43.2s | 2112 |
| `rust_07_bounded_channel` | `rust` | hard | **FAIL** | `compile_or_typecheck` | 0/0 | 33.0s | 1605 |
| `rust_08_checked_expr_eval` | `rust` | hard | **FAIL** | `compile_or_typecheck` | 0/0 | 39.5s | 1935 |
| `rust_09_cow_template` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 25.9s | 1256 |
| `rust_10_dag_wave_scheduler` | `rust` | hard | **FAIL** | `empty_extraction` | 0/0 | 84.0s | 4096 |

## Diagnostic Failure Log

### `rust_01_lru_cache` — Generic LRU Cache (`compile_or_typecheck`)
```text
              ^^^^ value used here after partial move
   |
   = note: partial move occurs because value has type `Box<Node<K, V>>`, which does not implement the `Copy` trait
help: borrow this binding in the pattern to avoid moving the value
   |
58 |         if let Some(ref next) = head.next {
   |                     +++

warning: unused variable: `tail`
  --> src\lib.rs:56:13
   |
56 |         let tail = self.tail.take()?;
   |             ^^^^ help: if this is intentional, prefix it with an underscore: `_tail`
   |
   = note: `#[warn(unused_variables)]` (part of `#[warn(unused)]`) on by default

Some errors have detailed explanations: E0308, E0382, E0594, E0609.
For more information about an error, try `rustc --explain E0308`.
warning: `rust_eval_harness` (lib test) generated 1 warning
error: could not compile `rust_eval_harness` (lib test) due to 18 previous errors; 1 warning emitted
```

### `rust_02_zero_copy_kv_parser` — Zero-Copy Key-Value Config Parser (`empty_extraction`)
```text
No code block extracted from model response.
```

### `rust_03_token_bucket` — Exact Sub-Millisecond Token Bucket Rate Limiter (`empty_extraction`)
```text
No code block extracted from model response.
```

### `rust_04_chunk_by_iter` — Lazy Generic ChunkBy Iterator Adapter (`compile_or_typecheck`)
```text
Compiling rust_eval_harness v0.1.0 (C:\Users\Piyush\.gemini\antigravity\scratch\qwen-lora-eval\rust_harness)
error: this file contains an unclosed delimiter
   --> src\lib.rs:388:2
    |
 27 | {
    | - unclosed delimiter
...
 30 |     fn next(&mut self) -> Option<Self::Item> {
    |                                              - unclosed delimiter
...
388 |
    | ^

error: could not compile `rust_eval_harness` (lib test) due to 1 previous error
```

### `rust_05_trie_autocomplete` — Weighted Prefix Autocomplete Trie (`compile_or_typecheck`)
```text
--- value moved here
26 |             node = node.children.get_mut(&key).unwrap();
   |                                          ^^^^ value borrowed here after move
   |
help: consider cloning the value if the performance cost is acceptable
   |
25 |             node.children.entry(key.clone()).or_insert_with(|| Node::default());
   |                                    ++++++++

warning: unused variable: `key`
  --> src\lib.rs:68:14
   |
68 |         for (key, child) in node.children.iter() {
   |              ^^^ help: if this is intentional, prefix it with an underscore: `_key`
   |
   = note: `#[warn(unused_variables)]` (part of `#[warn(unused)]`) on by default

For more information about this error, try `rustc --explain E0382`.
warning: `rust_eval_harness` (lib test) generated 1 warning
error: could not compile `rust_eval_harness` (lib test) due to 1 previous error; 1 warning emitted
```

### `rust_06_interval_set` — Disjoint Half-Open Interval Set with Merge & Subtract (`compile_or_typecheck`)
```text
5
   |
89 |             if start <= point && point < end {
   |                         ^^^^^ expected `&u64`, found `u64`
   |
help: consider dereferencing the borrow
   |
89 |             if *start <= point && point < end {
   |                +

error[E0308]: mismatched types
  --> src\lib.rs:89:42
   |
89 |             if start <= point && point < end {
   |                                  -----   ^^^ expected `u64`, found `&u64`
   |                                  |
   |                                  expected because this is `u64`
   |
help: consider dereferencing the borrow
   |
89 |             if start <= point && point < *end {
   |                                          +

Some errors have detailed explanations: E0308, E0614.
For more information about an error, try `rustc --explain E0308`.
error: could not compile `rust_eval_harness` (lib test) due to 3 previous errors
```

### `rust_07_bounded_channel` — Thread-Safe Blocking Bounded Queue (`compile_or_typecheck`)
```text
^ method not found in `Vec<T>`

error[E0599]: no method named `lock` found for struct `Vec<T>` in the current scope
  --> src\lib.rs:45:34
   |
45 |         let mut data = self.data.lock().unwrap();
   |                                  ^^^^ method not found in `Vec<T>`

error[E0599]: no method named `lock` found for struct `Vec<T>` in the current scope
  --> src\lib.rs:58:34
   |
58 |         let mut data = self.data.lock().unwrap();
   |                                  ^^^^ method not found in `Vec<T>`

error[E0599]: no method named `lock` found for struct `Vec<T>` in the current scope
  --> src\lib.rs:71:34
   |
71 |         let mut data = self.data.lock().unwrap();
   |                                  ^^^^ method not found in `Vec<T>`

For more information about this error, try `rustc --explain E0599`.
error: could not compile `rust_eval_harness` (lib test) due to 4 previous errors
```

### `rust_08_checked_expr_eval` — Checked Recursive-Descent Arithmetic Evaluator (`compile_or_typecheck`)
```text
: mismatched types
   --> src\lib.rs:50:43
    |
 50 |                 let mut expr = parse_expr(&expr_chars, &mut expr_pos)?;
    |                                ---------- ^^^^^^^^^^^ types differ in mutability
    |                                |
    |                                arguments to this function are incorrect
    |
    = note: expected mutable reference `&mut VecDeque<_>`
                       found reference `&VecDeque<_>`
note: function defined here
   --> src\lib.rs:118:8
    |
118 |     fn parse_expr<'a>(chars: &mut std::collections::VecDeque<char>, pos: &mut usize) -> Result<i64, EvalError> {
    |        ^^^^^^^^^^     --------------------------------------------

Some errors have detailed explanations: E0308, E0599.
For more information about an error, try `rustc --explain E0308`.
error: could not compile `rust_eval_harness` (lib test) due to 4 previous errors
```

### `rust_09_cow_template` — Zero-Allocation Cow<'a, str> Template Renderer (`compile_or_typecheck`)
```text
Compiling rust_eval_harness v0.1.0 (C:\Users\Piyush\.gemini\antigravity\scratch\qwen-lora-eval\rust_harness)
error[E0277]: the type `str` cannot be indexed by `usize`
  --> src\lib.rs:56:34
   |
56 |             result.push(template[i]);
   |                                  ^ string indices are ranges of `usize`
   |
   = help: the trait `SliceIndex<str>` is not implemented for `usize`
help: `usize` implements trait `SliceIndex<T>`
  --> /rustc/ac68faa20c58cbccd01ee7208bf3b6e93a7d7f96/library\core\src\bstr\traits.rs:197:0
   |
   = note: `SliceIndex<ByteStr>`
  --> /rustc/ac68faa20c58cbccd01ee7208bf3b6e93a7d7f96/library\core\src\slice\index.rs:214:0
   |
   = note: `SliceIndex<[T]>`
   = note: required for `str` to implement `Index<usize>`

For more information about this error, try `rustc --explain E0277`.
error: could not compile `rust_eval_harness` (lib test) due to 1 previous error
```

### `rust_10_dag_wave_scheduler` — Parallel DAG Execution Wave Scheduler (`empty_extraction`)
```text
No code block extracted from model response.
```
