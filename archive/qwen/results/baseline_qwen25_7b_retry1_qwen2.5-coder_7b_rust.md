# Baseline Evaluation Report — `qwen2.5-coder:7b`

- **Timestamp (UTC):** `2026-12-18T10-28-15Z`
- **Overall Score:** **0 / 10** (0.0%)

## Track Breakdown

| Track | Score | Pass Rate | Compile / Type Errors | Unit Test Failures | Other Errors | Avg Gen (s) | Avg Test (s) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Rust (`cargo test`) | **0/10** | 0.0% | 6 | 4 | 0 | 167.1s | 2.2s |

## Per-Task Results

| Task ID | Track | Difficulty | Status | Failure Stage | Tests (P/F) | Gen (s) | Tokens |
|---|---|---|---|---|---:|---:|---:|
| `rust_01_lru_cache` | `rust` | medium | **FAIL** | `unit_tests` | 1/3 | 156.5s | 854 |
| `rust_02_zero_copy_kv_parser` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 124.7s | 728 |
| `rust_03_token_bucket` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 128.9s | 783 |
| `rust_04_chunk_by_iter` | `rust` | medium | **FAIL** | `unit_tests` | 0/2 | 117.3s | 702 |
| `rust_05_trie_autocomplete` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 206.0s | 1146 |
| `rust_06_interval_set` | `rust` | hard | **FAIL** | `unit_tests` | 0/2 | 202.3s | 1086 |
| `rust_07_bounded_channel` | `rust` | hard | **FAIL** | `compile_or_typecheck` | 0/0 | 198.3s | 1062 |
| `rust_08_checked_expr_eval` | `rust` | hard | **FAIL** | `compile_or_typecheck` | 0/0 | 247.6s | 1362 |
| `rust_09_cow_template` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 145.7s | 779 |
| `rust_10_dag_wave_scheduler` | `rust` | hard | **FAIL** | `unit_tests` | 1/1 | 143.2s | 828 |

## Diagnostic Failure Log

### `rust_01_lru_cache` — Generic LRU Cache (`unit_tests`)
```text
Compiling rust_eval_harness v0.1.0 (C:\Users\Piyush\.gemini\antigravity\scratch\qwen-lora-eval\rust_harness)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.54s
     Running unittests src\lib.rs (target\debug\deps\rust_eval_harness-04888d7030663c21.exe)
error: test failed, to rerun pass `--lib`
```

### `rust_02_zero_copy_kv_parser` — Zero-Copy Key-Value Config Parser (`compile_or_typecheck`)
```text
 to `(usize, &str)` here
15 |           .map(|(i, line)| {
   |  __________-
16 | |             let line = line.trim_start_matches(|c: char| c.is_ascii_whitespace() || c == '\r');
17 | |             if line.is_empty() || line.starts_with('#') {
18 | |                 return Ok(None);
...  |
38 | |         })
   | |__________- `Iterator::Item` changed to `Result<Option<(&str, &str)>, ParseError>` here
39 |           .filter_map(|result| result.ok())
   |            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ `Iterator::Item` changed to `Option<(&str, &str)>` here
note: required by a bound in `collect`
  --> /rustc/ac68faa20c58cbccd01ee7208bf3b6e93a7d7f96/library\core\src\iter\traits\iterator.rs:2079:4

Some errors have detailed explanations: E0277, E0432.
For more information about an error, try `rustc --explain E0277`.
error: could not compile `rust_eval_harness` (lib test) due to 2 previous errors
```

### `rust_03_token_bucket` — Exact Sub-Millisecond Token Bucket Rate Limiter (`compile_or_typecheck`)
```text
ed to parse this as an expression
   |
34 ~         (if *tokens < cost {
35 |             let retry_after = ((cost - *tokens + self.refill_per_sec - 1) / self.refill_per_sec) * 1000;
36 |             return Err(retry_after.into());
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
error: could not compile `rust_eval_harness` (lib test) due to 13 previous errors; 1 warning emitted
```

### `rust_04_chunk_by_iter` — Lazy Generic ChunkBy Iterator Adapter (`unit_tests`)
```text
Compiling rust_eval_harness v0.1.0 (C:\Users\Piyush\.gemini\antigravity\scratch\qwen-lora-eval\rust_harness)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.53s
     Running unittests src\lib.rs (target\debug\deps\rust_eval_harness-04888d7030663c21.exe)
error: test failed, to rerun pass `--lib`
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

### `rust_06_interval_set` — Disjoint Half-Open Interval Set with Merge & Subtract (`unit_tests`)
```text
end: u64) {
   |                              ----^^^^^
   |                              |
   |                              help: remove this `mut`
   |
   = note: `#[warn(unused_mut)]` (part of `#[warn(unused)]`) on by default

warning: variable does not need to be mutable
  --> src\lib.rs:43:46
   |
43 |     pub fn remove(&mut self, mut start: u64, mut end: u64) {
   |                                              ----^^^
   |                                              |
   |                                              help: remove this `mut`

warning: `rust_eval_harness` (lib test) generated 2 warnings (run `cargo fix --lib -p rust_eval_harness --tests` to apply 2 suggestions)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.21s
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

### `rust_09_cow_template` — Zero-Allocation Cow<'a, str> Template Renderer (`compile_or_typecheck`)
```text
 |                                                    +++++++++++++++

error[E0061]: this method takes 1 argument but 0 arguments were supplied
  --> src\lib.rs:32:70
   |
32 |                 let placeholder = &template[placeholder_start..chars.position().unwrap()];
   |                                                                      ^^^^^^^^-- argument #1 is missing
   |
note: method defined here
  --> /rustc/ac68faa20c58cbccd01ee7208bf3b6e93a7d7f96/library\core\src\iter\traits\iterator.rs:3136:7
help: provide the argument
   |
32 |                 let placeholder = &template[placeholder_start..chars.position(/* predicate */).unwrap()];
   |                                                                               +++++++++++++++

For more information about this error, try `rustc --explain E0061`.
error: could not compile `rust_eval_harness` (lib test) due to 2 previous errors
```

### `rust_10_dag_wave_scheduler` — Parallel DAG Execution Wave Scheduler (`unit_tests`)
```text
Compiling rust_eval_harness v0.1.0 (C:\Users\Piyush\.gemini\antigravity\scratch\qwen-lora-eval\rust_harness)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.02s
     Running unittests src\lib.rs (target\debug\deps\rust_eval_harness-04888d7030663c21.exe)
error: test failed, to rerun pass `--lib`
```
