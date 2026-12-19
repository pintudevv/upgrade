# Baseline Evaluation Report — `qwen3.5-rust-lora-4b`

- **Timestamp (UTC):** `2026-12-15T18-18-38Z`
- **Overall Score:** **0 / 10** (0.0%)

## Track Breakdown

| Track | Score | Pass Rate | Compile / Type Errors | Unit Test Failures | Other Errors | Avg Gen (s) | Avg Test (s) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Rust (`cargo test`) | **0/10** | 0.0% | 9 | 1 | 0 | 24.5s | 0.5s |

## Per-Task Results

| Task ID | Track | Difficulty | Status | Failure Stage | Tests (P/F) | Gen (s) | Tokens |
|---|---|---|---|---|---:|---:|---:|
| `rust_01_lru_cache` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 9.3s | 408 |
| `rust_02_zero_copy_kv_parser` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 53.9s | 2500 |
| `rust_03_token_bucket` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 12.9s | 590 |
| `rust_04_chunk_by_iter` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 10.2s | 460 |
| `rust_05_trie_autocomplete` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 54.4s | 2500 |
| `rust_06_interval_set` | `rust` | hard | **FAIL** | `compile_or_typecheck` | 0/0 | 14.0s | 633 |
| `rust_07_bounded_channel` | `rust` | hard | **FAIL** | `compile_or_typecheck` | 0/0 | 13.9s | 629 |
| `rust_08_checked_expr_eval` | `rust` | hard | **FAIL** | `compile_or_typecheck` | 0/0 | 55.0s | 2500 |
| `rust_09_cow_template` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 12.5s | 556 |
| `rust_10_dag_wave_scheduler` | `rust` | hard | **FAIL** | `unit_tests` | 0/2 | 9.2s | 409 |

## Diagnostic Failure Log

### `rust_01_lru_cache` — Generic LRU Cache (`compile_or_typecheck`)
```text
   |
10 | impl<K: Eq + Hash + Clone + std::cmp::Ord, V> LruCache<K, V> {
   |                           +++++++++++++++

error[E0277]: the trait bound `K: Ord` is not satisfied
  --> src\lib.rs:49:28
   |
49 |                 self.cache.insert(key, value);
   |                            ^^^^^^ the trait `Ord` is not implemented for `K`
   |
note: required by a bound in `BTreeMap::<K, V, A>::insert`
  --> /rustc/ac68faa20c58cbccd01ee7208bf3b6e93a7d7f96/library\alloc\src\collections\btree\map.rs:1045:4
help: consider further restricting type parameter `K` with trait `Ord`
   |
10 | impl<K: Eq + Hash + Clone + std::cmp::Ord, V> LruCache<K, V> {
   |                           +++++++++++++++

Some errors have detailed explanations: E0277, E0599.
For more information about an error, try `rustc --explain E0277`.
error: could not compile `rust_eval_harness` (lib test) due to 11 previous errors
```

### `rust_02_zero_copy_kv_parser` — Zero-Copy Key-Value Config Parser (`compile_or_typecheck`)
```text
0\n\
    |                           ^

error: unknown start of token: \
   --> src\lib.rs:270:14
    |
270 |              \n\
    |              ^

error: unknown start of token: \
   --> src\lib.rs:270:16
    |
270 |              \n\
    |                ^

error: unknown start of token: \
   --> src\lib.rs:271:25
    |
271 |              greeting = \"hello # not a comment\"   # inline comment ok\n\
    |                         ^

error: unexpected closing delimiter: `}`
   --> src\lib.rs:311:1
    |
257 |     fn test_parse_unquoted_empty_trailing_comment_whitespace_comment2() {
    |                                                                         - the nearest open delimiter
...
274 |         );
    |         - missing open `(` for this delimiter
...
311 | }
    | ^ unexpected closing delimiter

error: could not compile `rust_eval_harness` (lib test) due to 11 previous errors
```

### `rust_03_token_bucket` — Exact Sub-Millisecond Token Bucket Rate Limiter (`compile_or_typecheck`)
```text
      Err(retry_after_ms)
   |             --- ^^^^^^^^^^^^^^ expected `u64`, found `u32`
   |             |
   |             arguments to this enum variant are incorrect
   |
help: the type constructed contains `u32` due to the type of the argument passed
  --> src\lib.rs:46:13
   |
46 |             Err(retry_after_ms)
   |             ^^^^--------------^
   |                 |
   |                 this argument influences the type of `Err`
note: tuple variant defined here
  --> /rustc/ac68faa20c58cbccd01ee7208bf3b6e93a7d7f96/library\core\src\result.rs:566:4
help: you can convert a `u32` to a `u64`
   |
46 |             Err(retry_after_ms.into())
   |                               +++++++

Some errors have detailed explanations: E0277, E0308.
For more information about an error, try `rustc --explain E0277`.
error: could not compile `rust_eval_harness` (lib test) due to 4 previous errors
```

### `rust_04_chunk_by_iter` — Lazy Generic ChunkBy Iterator Adapter (`compile_or_typecheck`)
```text
alue, propagating an `Option::None` value to the caller
   |
42 |                     if (self.f)(prev, next.as_ref()?) {
   |                                                    +

error[E0599]: no method named `into_inner` found for type parameter `I` in the current scope
  --> src\lib.rs:65:23
   |
60 | pub fn chunk_by<I, F>(iter: I, f: F) -> ChunkBy<I::IntoIter, F>
   |                 - method `into_inner` not found for this type parameter
...
65 |     ChunkBy::new(iter.into_inner(), f)
   |                       ^^^^^^^^^^
   |
help: there is a method `into_iter` with a similar name
   |
65 -     ChunkBy::new(iter.into_inner(), f)
65 +     ChunkBy::new(iter.into_iter(), f)
   |

Some errors have detailed explanations: E0308, E0403, E0599.
For more information about an error, try `rustc --explain E0308`.
error: could not compile `rust_eval_harness` (lib test) due to 4 previous errors
```

### `rust_05_trie_autocomplete` — Weighted Prefix Autocomplete Trie (`compile_or_typecheck`)
```text
Compiling rust_eval_harness v0.1.0 (C:\Users\Piyush\.gemini\antigravity\scratch\qwen-lora-eval\rust_harness)
error: this file contains an unclosed delimiter
   --> src\lib.rs:191:2
    |
  9 | impl AutocompleteTrie {
    |                       - unclosed delimiter
...
 25 |     pub fn remove(&mut self, word: &str) -> bool {
    |                                                  - unclosed delimiter
...
127 |         node.children.retain(|
    |                             - unclosed delimiter
...
191 |
    | ^

error: could not compile `rust_eval_harness` (lib test) due to 1 previous error
```

### `rust_06_interval_set` — Disjoint Half-Open Interval Set with Merge & Subtract (`compile_or_typecheck`)
```text
s
  --> src\lib.rs:59:42
   |
59 |                     self.intervals.push((new_start, new_end));
   |                                          ^^^^^^^^^ expected `u64`, found `&u64`
   |
help: consider dereferencing the borrow
   |
59 |                     self.intervals.push((*new_start, new_end));
   |                                          +

error[E0308]: mismatched types
  --> src\lib.rs:59:53
   |
59 |                     self.intervals.push((new_start, new_end));
   |                                                     ^^^^^^^ expected `u64`, found `&u64`
   |
help: consider dereferencing the borrow
   |
59 |                     self.intervals.push((new_start, *new_end));
   |                                                     +

For more information about this error, try `rustc --explain E0308`.
error: could not compile `rust_eval_harness` (lib test) due to 16 previous errors
```

### `rust_07_bounded_channel` — Thread-Safe Blocking Bounded Queue (`compile_or_typecheck`)
```text
0 (C:\Users\Piyush\.gemini\antigravity\scratch\qwen-lora-eval\rust_harness)
error[E0432]: unresolved imports `std::sync::condvar`, `std::sync::mutex`
 --> src\lib.rs:3:5
  |
3 |     condvar::{Condvar, SendError},
  |     ^^^^^^^ could not find `condvar` in `sync`
4 |     mutex::{Mutex, MutexGuard},
  |     ^^^^^ could not find `mutex` in `sync`

error[E0282]: type annotations needed for `BoundedQueue<_>`
  --> src\lib.rs:98:13
   |
98 |         let q = BoundedQueue::new(2);
   |             ^
   |
help: consider giving `q` an explicit type, where the type for type parameter `T` is specified
   |
98 |         let q: BoundedQueue<T> = BoundedQueue::new(2);
   |              +++++++++++++++++

Some errors have detailed explanations: E0282, E0432.
For more information about an error, try `rustc --explain E0282`.
error: could not compile `rust_eval_harness` (lib test) due to 2 previous errors
```

### `rust_08_checked_expr_eval` — Checked Recursive-Descent Arithmetic Evaluator (`compile_or_typecheck`)
```text
Compiling rust_eval_harness v0.1.0 (C:\Users\Piyush\.gemini\antigravity\scratch\qwen-lora-eval\rust_harness)
error: this file contains an unclosed delimiter
   --> src\lib.rs:355:2
    |
315 | impl<'a> From<char> for Operator {
    |                                  - unclosed delimiter
...
355 |
    | ^

error: could not compile `rust_eval_harness` (lib test) due to 1 previous error
```

### `rust_09_cow_template` — Zero-Allocation Cow<'a, str> Template Renderer (`compile_or_typecheck`)
```text
 --> src\lib.rs:69:12
   |
69 |         Ok(out)
   |         -- ^^^ expected `Cow<'_, str>`, found `String`
   |         |
   |         arguments to this enum variant are incorrect
   |
   = note: expected enum `Cow<'_, str>`
            found struct `String`
help: the type constructed contains `String` due to the type of the argument passed
  --> src\lib.rs:69:9
   |
69 |         Ok(out)
   |         ^^^---^
   |            |
   |            this argument influences the type of `Ok`
note: tuple variant defined here
  --> /rustc/ac68faa20c58cbccd01ee7208bf3b6e93a7d7f96/library\core\src\result.rs:561:4
help: call `Into::into` on this expression to convert `String` into `Cow<'_, str>`
   |
69 |         Ok(out.into())
   |               +++++++

For more information about this error, try `rustc --explain E0308`.
error: could not compile `rust_eval_harness` (lib test) due to 1 previous error
```

### `rust_10_dag_wave_scheduler` — Parallel DAG Execution Wave Scheduler (`unit_tests`)
```text
Compiling rust_eval_harness v0.1.0 (C:\Users\Piyush\.gemini\antigravity\scratch\qwen-lora-eval\rust_harness)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.16s
     Running unittests src\lib.rs (target\debug\deps\rust_eval_harness-04888d7030663c21.exe)
error: test failed, to rerun pass `--lib`
```
