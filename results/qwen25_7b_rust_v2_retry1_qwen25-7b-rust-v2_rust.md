# Baseline Evaluation Report — `qwen25-7b-rust-v2`

- **Timestamp (UTC):** `2026-12-18T17-03-47Z`
- **Overall Score:** **1 / 10** (10.0%)

## Track Breakdown

| Track | Score | Pass Rate | Compile / Type Errors | Unit Test Failures | Other Errors | Avg Gen (s) | Avg Test (s) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Rust (`cargo test`) | **1/10** | 10.0% | 5 | 3 | 1 | 65.5s | 10.8s |

## Per-Task Results

| Task ID | Track | Difficulty | Status | Failure Stage | Tests (P/F) | Gen (s) | Tokens |
|---|---|---|---|---|---:|---:|---:|
| `rust_01_lru_cache` | `rust` | medium | **PASS** | `none` | 4/0 | 23.8s | 320 |
| `rust_02_zero_copy_kv_parser` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 56.5s | 732 |
| `rust_03_token_bucket` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 51.1s | 673 |
| `rust_04_chunk_by_iter` | `rust` | medium | **FAIL** | `unit_tests` | 0/2 | 49.0s | 656 |
| `rust_05_trie_autocomplete` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 77.9s | 988 |
| `rust_06_interval_set` | `rust` | hard | **FAIL** | `unit_tests` | 0/2 | 81.4s | 1058 |
| `rust_07_bounded_channel` | `rust` | hard | **FAIL** | `timeout` | 0/0 | 72.0s | 1056 |
| `rust_08_checked_expr_eval` | `rust` | hard | **FAIL** | `compile_or_typecheck` | 0/0 | 124.1s | 1728 |
| `rust_09_cow_template` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 54.0s | 766 |
| `rust_10_dag_wave_scheduler` | `rust` | hard | **FAIL** | `unit_tests` | 1/1 | 65.2s | 818 |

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
um\mod.rs:1239:4
  ::: /rustc/ac68faa20c58cbccd01ee7208bf3b6e93a7d7f96/library\core\src\num\mod.rs:1263:5
   |
   = note: in this macro invocation
   = note: this error originates in the macro `uint_impl` (in Nightly builds, run with -Z macro-backtrace for more info)
help: you can convert a `u64` to a `u32` and panic if the converted value doesn't fit
   |
31 |         tokens = tokens.saturating_add(refill_amount.try_into().unwrap()).min(self.capacity);
   |                                                     ++++++++++++++++++++

error[E0614]: type `u64` cannot be dereferenced
  --> src\lib.rs:32:9
   |
32 |         *last_seen = now_ms;
   |         ^^^^^^^^^^ can't be dereferenced

Some errors have detailed explanations: E0277, E0308, E0614.
For more information about an error, try `rustc --explain E0277`.
error: could not compile `rust_eval_harness` (lib test) due to 7 previous errors
```

### `rust_04_chunk_by_iter` — Lazy Generic ChunkBy Iterator Adapter (`unit_tests`)
```text
Compiling rust_eval_harness v0.1.0 (C:\Users\Piyush\.gemini\antigravity\scratch\qwen-lora-eval\rust_harness)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.69s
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

### `rust_06_interval_set` — Disjoint Half-Open Interval Set with Merge & Subtract (`unit_tests`)
```text
Compiling rust_eval_harness v0.1.0 (C:\Users\Piyush\.gemini\antigravity\scratch\qwen-lora-eval\rust_harness)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.16s
     Running unittests src\lib.rs (target\debug\deps\rust_eval_harness-04888d7030663c21.exe)
error: test failed, to rerun pass `--lib`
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

### `rust_09_cow_template` — Zero-Allocation Cow<'a, str> Template Renderer (`compile_or_typecheck`)
```text
              +++++++++++++++

error[E0308]: mismatched types
  --> src\lib.rs:34:60
   |
34 |             let placeholder = &template[placeholder_start..chars.position()];
   |                                                            ^^^^^^^^^^^^^^^^ expected integer, found `Option<usize>`
   |
   = note: expected type `{integer}`
              found enum `Option<usize>`
help: consider using `Option::expect` to unwrap the `Option<usize>` value, panicking if the value is an `Option::None`
   |
34 |             let placeholder = &template[placeholder_start..chars.position().expect("REASON")];
   |                                                                            +++++++++++++++++

Some errors have detailed explanations: E0061, E0308.
For more information about an error, try `rustc --explain E0061`.
error: could not compile `rust_eval_harness` (lib test) due to 4 previous errors
```

### `rust_10_dag_wave_scheduler` — Parallel DAG Execution Wave Scheduler (`unit_tests`)
```text
Compiling rust_eval_harness v0.1.0 (C:\Users\Piyush\.gemini\antigravity\scratch\qwen-lora-eval\rust_harness)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.30s
     Running unittests src\lib.rs (target\debug\deps\rust_eval_harness-04888d7030663c21.exe)
error: test failed, to rerun pass `--lib`
```
