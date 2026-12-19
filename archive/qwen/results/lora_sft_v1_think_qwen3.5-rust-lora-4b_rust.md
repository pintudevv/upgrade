# Baseline Evaluation Report — `qwen3.5-rust-lora-4b`

- **Timestamp (UTC):** `2026-12-16T02-41-44Z`
- **Overall Score:** **0 / 10** (0.0%)

## Track Breakdown

| Track | Score | Pass Rate | Compile / Type Errors | Unit Test Failures | Other Errors | Avg Gen (s) | Avg Test (s) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Rust (`cargo test`) | **0/10** | 0.0% | 6 | 1 | 3 | 50.4s | 1.4s |

## Per-Task Results

| Task ID | Track | Difficulty | Status | Failure Stage | Tests (P/F) | Gen (s) | Tokens |
|---|---|---|---|---|---:|---:|---:|
| `rust_01_lru_cache` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 28.3s | 1277 |
| `rust_02_zero_copy_kv_parser` | `rust` | medium | **FAIL** | `empty_extraction` | 0/0 | 91.3s | 4096 |
| `rust_03_token_bucket` | `rust` | medium | **FAIL** | `empty_extraction` | 0/0 | 92.6s | 4096 |
| `rust_04_chunk_by_iter` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 20.5s | 907 |
| `rust_05_trie_autocomplete` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 31.3s | 1396 |
| `rust_06_interval_set` | `rust` | hard | **FAIL** | `unit_tests` | 0/2 | 38.1s | 1715 |
| `rust_07_bounded_channel` | `rust` | hard | **FAIL** | `compile_or_typecheck` | 0/0 | 35.9s | 1600 |
| `rust_08_checked_expr_eval` | `rust` | hard | **FAIL** | `empty_extraction` | 0/0 | 92.3s | 4096 |
| `rust_09_cow_template` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 25.5s | 1133 |
| `rust_10_dag_wave_scheduler` | `rust` | hard | **FAIL** | `compile_or_typecheck` | 0/0 | 48.2s | 1920 |

## Diagnostic Failure Log

### `rust_01_lru_cache` — Generic LRU Cache (`compile_or_typecheck`)
```text
declared on the struct `LruCache`
   |
help: consider specifying the generic arguments
   |
84 |         let mut cache = LruCache::<i32, V>::new(2);
   |                                 ++++++++++

error[E0282]: type annotations needed
   --> src\lib.rs:102:25
    |
102 |         let mut cache = LruCache::new(1);
    |                         ^^^^^^^^^^^^^ cannot infer type of the type parameter `V` declared on the struct `LruCache`
    |
help: consider specifying the generic arguments
    |
102 |         let mut cache = LruCache::<i32, V>::new(1);
    |                                 ++++++++++

Some errors have detailed explanations: E0282, E0308, E0425, E0433.
For more information about an error, try `rustc --explain E0282`.
warning: `rust_eval_harness` (lib test) generated 3 warnings
error: could not compile `rust_eval_harness` (lib test) due to 7 previous errors; 3 warnings emitted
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
ds
   |
   = note: the following trait bounds were not satisfied:
           `ChunkBy<std::ops::RangeFrom<u64>, {closure@src\lib.rs:72:61: 72:67}>: Iterator`
           which is required by `&mut ChunkBy<std::ops::RangeFrom<u64>, {closure@src\lib.rs:72:61: 72:67}>: Iterator`
note: the trait `Iterator` must be implemented
  --> /rustc/ac68faa20c58cbccd01ee7208bf3b6e93a7d7f96/library\core\src\iter\traits\iterator.rs:42:0
   = help: items from traits can only be used if the trait is implemented and in scope
   = note: the following traits define an item `take`, perhaps you need to implement one of them:
           candidate #1: `Iterator`
           candidate #2: `std::io::Read`

Some errors have detailed explanations: E0220, E0223, E0599, E0658.
For more information about an error, try `rustc --explain E0220`.
error: could not compile `rust_eval_harness` (lib test) due to 8 previous errors
```

### `rust_05_trie_autocomplete` — Weighted Prefix Autocomplete Trie (`compile_or_typecheck`)
```text
efault` found for struct `Node` in the current scope
  --> src\lib.rs:64:15
   |
56 | struct Node {
   | ----------- associated function or constant `default` not found for this struct
...
64 |         Self::default()
   |               ^^^^^^^ associated function or constant not found in `Node`
   |
note: if you're trying to build a new `Node`, consider using `Node::new` which returns `Node`
  --> src\lib.rs:63:5
   |
63 |     fn new() -> Self {
   |     ^^^^^^^^^^^^^^^^
   = help: items from traits can only be used if the trait is implemented and in scope
   = note: the following trait defines an item `default`, perhaps you need to implement it:
           candidate #1: `Default`

Some errors have detailed explanations: E0277, E0308, E0599.
For more information about an error, try `rustc --explain E0277`.
error: could not compile `rust_eval_harness` (lib test) due to 13 previous errors
```

### `rust_06_interval_set` — Disjoint Half-Open Interval Set with Merge & Subtract (`unit_tests`)
```text
Compiling rust_eval_harness v0.1.0 (C:\Users\Piyush\.gemini\antigravity\scratch\qwen-lora-eval\rust_harness)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.91s
     Running unittests src\lib.rs (target\debug\deps\rust_eval_harness-04888d7030663c21.exe)
error: test failed, to rerun pass `--lib`
```

### `rust_07_bounded_channel` — Thread-Safe Blocking Bounded Queue (`compile_or_typecheck`)
```text
pop(&mut self) -> Option<T> {
   |                 +++

error[E0594]: cannot assign to `self.closed`, which is behind a `&` reference
  --> src\lib.rs:78:9
   |
78 |         self.closed = true;
   |         ^^^^^^^^^^^^^^^^^^ `self` is a `&` reference, so it cannot be written to
   |
help: consider changing this to be a mutable reference
   |
76 |     pub fn close(&mut self) {
   |                   +++

warning: unused variable: `lock`
  --> src\lib.rs:77:13
   |
77 |         let lock = self.mutex.lock().unwrap();
   |             ^^^^ help: if this is intentional, prefix it with an underscore: `_lock`

Some errors have detailed explanations: E0382, E0594, E0596.
For more information about an error, try `rustc --explain E0382`.
warning: `rust_eval_harness` (lib test) generated 2 warnings
error: could not compile `rust_eval_harness` (lib test) due to 7 previous errors; 2 warnings emitted
```

### `rust_08_checked_expr_eval` — Checked Recursive-Descent Arithmetic Evaluator (`empty_extraction`)
```text
No code block extracted from model response.
```

### `rust_09_cow_template` — Zero-Allocation Cow<'a, str> Template Renderer (`compile_or_typecheck`)
```text
a-eval\rust_harness)
error[E0277]: the trait bound `&str: Borrow<String>` is not satisfied
  --> src\lib.rs:28:44
   |
28 |                 if let Some(&v) = vars.get(&placeholder_name) {
   |                                        --- ^^^^^^^^^^^^^^^^^ the trait `Borrow<String>` is not implemented for `&str`
   |                                        |
   |                                        required by a bound introduced by this call
   |
help: the trait `Borrow<str>` is implemented for `String`
  --> /rustc/ac68faa20c58cbccd01ee7208bf3b6e93a7d7f96/library\alloc\src\str.rs:189:0
note: required by a bound in `HashMap::<K, V, S, A>::get`
  --> /rustc/ac68faa20c58cbccd01ee7208bf3b6e93a7d7f96/library\std\src\collections\hash\map.rs:1030:4

For more information about this error, try `rustc --explain E0277`.
error: could not compile `rust_eval_harness` (lib test) due to 1 previous error
```

### `rust_10_dag_wave_scheduler` — Parallel DAG Execution Wave Scheduler (`compile_or_typecheck`)
```text
und `&_`
   |
   = note:  expected tuple `(usize, usize)`
           found reference `&_`

error[E0308]: mismatched types
  --> src\lib.rs:57:13
   |
57 |         for &node in available.drain(..) {
   |             ^^^^^    ------------------- this is an iterator with items of type `usize`
   |             |
   |             expected `usize`, found `&_`
   |
   = note:   expected type `usize`
           found reference `&_`

error[E0308]: mismatched types
  --> src\lib.rs:74:9
   |
74 |     for &node in (0..num_nodes).rev() {
   |         ^^^^^    -------------------- this is an iterator with items of type `usize`
   |         |
   |         expected `usize`, found `&_`
   |
   = note:   expected type `usize`
           found reference `&_`

For more information about this error, try `rustc --explain E0308`.
error: could not compile `rust_eval_harness` (lib test) due to 4 previous errors
```
