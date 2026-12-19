# Baseline Evaluation Report — `qwen3.5:4b`

- **Timestamp (UTC):** `2026-12-15T16-54-07Z`
- **Overall Score:** **2 / 20** (10.0%)

## Track Breakdown

| Track | Score | Pass Rate | Compile / Type Errors | Unit Test Failures | Other Errors | Avg Gen (s) | Avg Test (s) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Rust (`cargo test`) | **0/10** | 0.0% | 9 | 1 | 0 | 28.9s | 0.4s |
| React Native (`tsc` + `jest`) | **2/10** | 20.0% | 2 | 6 | 0 | 23.3s | 6.2s |

## Per-Task Results

| Task ID | Track | Difficulty | Status | Failure Stage | Tests (P/F) | Gen (s) | Tokens |
|---|---|---|---|---|---:|---:|---:|
| `rust_01_lru_cache` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 53.1s | 2500 |
| `rust_02_zero_copy_kv_parser` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 53.5s | 2500 |
| `rust_03_token_bucket` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 18.8s | 881 |
| `rust_04_chunk_by_iter` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 13.2s | 576 |
| `rust_05_trie_autocomplete` | `rust` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 19.1s | 856 |
| `rust_06_interval_set` | `rust` | hard | **FAIL** | `compile_or_typecheck` | 0/0 | 20.7s | 935 |
| `rust_07_bounded_channel` | `rust` | hard | **FAIL** | `compile_or_typecheck` | 0/0 | 16.4s | 753 |
| `rust_08_checked_expr_eval` | `rust` | hard | **FAIL** | `compile_or_typecheck` | 0/0 | 53.1s | 2500 |
| `rust_09_cow_template` | `rust` | medium | **FAIL** | `unit_tests` | 1/1 | 21.0s | 948 |
| `rust_10_dag_wave_scheduler` | `rust` | hard | **FAIL** | `compile_or_typecheck` | 0/0 | 19.8s | 927 |
| `rn_01_otp_pin_input` | `react_native` | medium | **PASS** | `none` | 2/0 | 23.6s | 1119 |
| `rn_02_debounced_search_list` | `react_native` | hard | **FAIL** | `compile_or_typecheck` | 0/0 | 24.5s | 1147 |
| `rn_03_optimistic_like_button` | `react_native` | medium | **FAIL** | `unit_tests` | 0/1 | 11.8s | 532 |
| `rn_04_paginated_feed` | `react_native` | hard | **FAIL** | `unit_tests` | 0/1 | 26.7s | 1223 |
| `rn_05_multi_filter_chips` | `react_native` | easy | **PASS** | `none` | 1/0 | 19.6s | 919 |
| `rn_06_countdown_resend_timer` | `react_native` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 28.0s | 1346 |
| `rn_07_quantity_stepper_cart_row` | `react_native` | easy | **FAIL** | `unit_tests` | 0/1 | 16.9s | 783 |
| `rn_08_form_validator_hook` | `react_native` | hard | **FAIL** | `unit_tests` | 0/1 | 38.7s | 1844 |
| `rn_09_collapsible_accordion` | `react_native` | medium | **FAIL** | `unit_tests` | 0/2 | 21.4s | 997 |
| `rn_10_offline_sync_queue` | `react_native` | hard | **FAIL** | `unit_tests` | 0/1 | 22.2s | 1043 |

## Diagnostic Failure Log

### `rust_01_lru_cache` — Generic LRU Cache (`compile_or_typecheck`)
```text
Compiling rust_eval_harness v0.1.0 (C:\Users\Piyush\.gemini\antigravity\scratch\qwen-lora-eval\rust_harness)
error: this file contains an unclosed delimiter
   --> src\lib.rs:275:2
    |
 16 | impl<K: Eq + Hash + Clone, V> LruCache<K, V> {
    |                                              - unclosed delimiter
...
 36 |     pub fn get(&mut self, key: &K) -> Option<&V> {
    |                                                  - unclosed delimiter
 37 |         if let Some((value, _index)) = self.cache.get(key) {
    |                                                            - unclosed delimiter
...
275 |
    | ^

error: could not compile `rust_eval_harness` (lib test) due to 1 previous error
```

### `rust_02_zero_copy_kv_parser` — Zero-Copy Key-Value Config Parser (`compile_or_typecheck`)
```text
Compiling rust_eval_harness v0.1.0 (C:\Users\Piyush\.gemini\antigravity\scratch\qwen-lora-eval\rust_harness)
error: this file contains an unclosed delimiter
   --> src\lib.rs:350:2
    |
 11 | pub fn parse_kv_config<'a>(input: &'a str) -> Result<Vec<(&'a str, &'a str)>, ParseError> {
    |                                                                                           - unclosed delimiter
...
296 |     fn is_ascii_whitespace_char(c: char) -> bool {
    |                                                  - unclosed delimiter
...
350 |
    | ^

error: could not compile `rust_eval_harness` (lib test) due to 1 previous error
```

### `rust_03_token_bucket` — Exact Sub-Millisecond Token Bucket Rate Limiter (`compile_or_typecheck`)
```text
                      ^^^^^^^^^^^^^^^^^^^ expected `u64`, found `u32`

error[E0277]: cannot divide `u64` by `u32`
  --> src\lib.rs:77:76
   |
77 |             let retry_after_ms = (needed * 1000 + self.refill_per_sec - 1) / self.refill_per_sec;
   |                                                                            ^ no implementation for `u64 / u32`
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
error: could not compile `rust_eval_harness` (lib test) due to 4 previous errors
```

### `rust_04_chunk_by_iter` — Lazy Generic ChunkBy Iterator Adapter (`compile_or_typecheck`)
```text
       ^^^^ associated type `Item` not found

error[E0599]: no method named `predicate` found for mutable reference `&mut ChunkBy<I, F>` in the current scope
  --> src\lib.rs:55:22
   |
55 |             if !self.predicate(last_item, &next_item) {
   |                      ^^^^^^^^^ field, not a method
   |
help: there is a method `product` with a similar name, but with different arguments
  --> /rustc/ac68faa20c58cbccd01ee7208bf3b6e93a7d7f96/library\core\src\iter\traits\iterator.rs:3703:4
help: to call the type parameter stored in `predicate`, surround the field access with parentheses
   |
55 |             if !(self.predicate)(last_item, &next_item) {
   |                 +              +

Some errors have detailed explanations: E0220, E0599.
For more information about an error, try `rustc --explain E0220`.
error: could not compile `rust_eval_harness` (lib test) due to 3 previous errors
```

### `rust_05_trie_autocomplete` — Weighted Prefix Autocomplete Trie (`compile_or_typecheck`)
```text
             ------------ move occurs because `current_word` has type `String`, which does not implement the `Copy` trait
...
91 |             candidates.push((current_word, node.score));
   |                              ------------ value moved here
...
96 |             let new_word = format!("{}{}", current_word, c);
   |                                            ^^^^^^^^^^^^ value borrowed here after move
   |
help: consider cloning the value if the performance cost is acceptable
   |
91 |             candidates.push((current_word.clone(), node.score));
   |                                          ++++++++

Some errors have detailed explanations: E0277, E0382.
For more information about an error, try `rustc --explain E0277`.
warning: `rust_eval_harness` (lib test) generated 1 warning
error: could not compile `rust_eval_harness` (lib test) due to 2 previous errors; 1 warning emitted
```

### `rust_06_interval_set` — Disjoint Half-Open Interval Set with Merge & Subtract (`compile_or_typecheck`)
```text
   |
108 |             if start <= point && point < end {
    |                                  -----   ^^^ expected `u64`, found `&u64`
    |                                  |
    |                                  expected because this is `u64`
    |
help: consider dereferencing the borrow
    |
108 |             if start <= point && point < *end {
    |                                          +

warning: variable does not need to be mutable
  --> src\lib.rs:22:13
   |
22 |         let mut i = 0;
   |             ----^
   |             |
   |             help: remove this `mut`
   |
   = note: `#[warn(unused_mut)]` (part of `#[warn(unused)]`) on by default

For more information about this error, try `rustc --explain E0308`.
warning: `rust_eval_harness` (lib test) generated 2 warnings
error: could not compile `rust_eval_harness` (lib test) due to 2 previous errors; 2 warnings emitted
```

### `rust_07_bounded_channel` — Thread-Safe Blocking Bounded Queue (`compile_or_typecheck`)
```text
 mismatched types
  --> src\lib.rs:81:33
   |
81 |             self.not_empty.wait(&mut data).unwrap();
   |                            ---- ^^^^^^^^^ expected `MutexGuard<'_, _>`, found `&mut MutexGuard<'_, Vec<T>>`
   |                            |
   |                            arguments to this method are incorrect
   |
   = note:         expected struct `std::sync::MutexGuard<'_, _>`
           found mutable reference `&mut std::sync::MutexGuard<'_, Vec<T>>`
note: method defined here
  --> /rustc/ac68faa20c58cbccd01ee7208bf3b6e93a7d7f96/library\std\src\sync\poison\condvar.rs:125:11
help: consider removing the borrow
   |
81 -             self.not_empty.wait(&mut data).unwrap();
81 +             self.not_empty.wait(data).unwrap();
   |

For more information about this error, try `rustc --explain E0308`.
error: could not compile `rust_eval_harness` (lib test) due to 2 previous errors
```

### `rust_08_checked_expr_eval` — Checked Recursive-Descent Arithmetic Evaluator (`compile_or_typecheck`)
```text
Compiling rust_eval_harness v0.1.0 (C:\Users\Piyush\.gemini\antigravity\scratch\qwen-lora-eval\rust_harness)
error: this file contains an unclosed delimiter
   --> src\lib.rs:207:2
    |
 55 | fn parse_multiplicative(chars: &mut Chars) -> Result<i64, EvalError> {
    |                                                                      - unclosed delimiter
 56 |     let mut result = parse_unary(chars)?;
 57 |     while let Some(op) = chars.peek() {
    |                                       - unclosed delimiter
...
 62 |         } else if *op == '/' {
    |                              - unclosed delimiter
...
207 |
    | ^

error: could not compile `rust_eval_harness` (lib test) due to 1 previous error
```

### `rust_09_cow_template` — Zero-Allocation Cow<'a, str> Template Renderer (`unit_tests`)
```text
Compiling rust_eval_harness v0.1.0 (C:\Users\Piyush\.gemini\antigravity\scratch\qwen-lora-eval\rust_harness)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.66s
     Running unittests src\lib.rs (target\debug\deps\rust_eval_harness-04888d7030663c21.exe)
error: test failed, to rerun pass `--lib`
```

### `rust_10_dag_wave_scheduler` — Parallel DAG Execution Wave Scheduler (`compile_or_typecheck`)
```text
    |
 92 |     let mut available = Vec::new();
    |         ------------- move occurs because `available` has type `Vec<usize>`, which does not implement the `Copy` trait
...
104 |     while !available.is_empty() {
    |     -------^^^^^^^^^-----------
    |     |      |
    |     |      value borrowed here after move
    |     inside of this loop
105 |         let current_wave = available;
    |                            --------- value moved here, in previous iteration of loop
    |
help: consider cloning the value if the performance cost is acceptable
    |
105 |         let current_wave = available.clone();
    |                                     ++++++++

For more information about this error, try `rustc --explain E0382`.
warning: `rust_eval_harness` (lib test) generated 1 warning
error: could not compile `rust_eval_harness` (lib test) due to 1 previous error; 1 warning emitted
```

### `rn_02_debounced_search_list` — Debounced Async Search List with Stale-Request Cancellation (`compile_or_typecheck`)
```text
: error TS2503: Cannot find namespace 'NodeJS'.
src/solution.tsx(138,11): error TS2769: No overload matches this call.
  Overload 1 of 2, '(props: FlatListProps<SearchItem>): FlatList<SearchItem>', gave the following error.
    Type '(item: SearchItem) => JSX.Element' is not assignable to type 'ListRenderItem<SearchItem>'.
      Types of parameters 'item' and 'info' are incompatible.
        Type 'ListRenderItemInfo<SearchItem>' is missing the following properties from type 'SearchItem': id, title
  Overload 2 of 2, '(props: FlatListProps<SearchItem>, context: any): FlatList<SearchItem>', gave the following error.
    Type '(item: SearchItem) => JSX.Element' is not assignable to type 'ListRenderItem<SearchItem>'.
      Types of parameters 'item' and 'info' are incompatible.
        Type 'ListRenderItemInfo<SearchItem>' is missing the following properties from type 'SearchItem': id, title
```

### `rn_03_optimistic_like_button` — Optimistic Like Button with Rollback & In-Flight Guard (`unit_tests`)
```text
                                                     [31m[1m^[22m[39m
     [90m 48 |[39m       expect[33m.[39mobjectContaining({ selected[33m:[39m [36mtrue[39m[33m,[39m busy[33m:[39m [36mfalse[39m })[33m,[39m
     [90m 49 |[39m     )[33m;[39m
     [90m 50 |[39m     expect(screen[33m.[39mqueryByTestId([32m'like-error'[39m))[33m.[39mtoBeNull()[33m;[39m[0m

      at Object.toEqual (__tests__/solution.test.tsx:47:72)
      at asyncGeneratorStep (node_modules/@babel/runtime/helpers/asyncToGenerator.js:3:17)
      at _next (node_modules/@babel/runtime/helpers/asyncToGenerator.js:17:9)

Test Suites: 1 failed, 1 total
Tests:       1 failed, 1 total
Snapshots:   0 total
Time:        2.625 s, estimated 3 s
Ran all test suites.
Force exiting Jest: Have you considered using `--detectOpenHandles` to detect async operations that kept running after all tests finished?
```

### `rn_04_paginated_feed` — Cursor-Paginated FlatList with Deduplication & Pull-to-Refresh (`unit_tests`)
```text
1m[1m^[22m[39m
     [90m 42 |[39m     expect(fetchPage)[33m.[39mtoHaveBeenLastCalledWith([32m'c2'[39m)[33m;[39m
     [90m 43 |[39m     expect(screen[33m.[39mgetByTestId([32m'post-p3'[39m))[33m.[39mtoBeTruthy()[33m;[39m
     [90m 44 |[39m     expect(screen[33m.[39mgetAllByTestId([32m'post-p2'[39m))[33m.[39mtoHaveLength([35m1[39m)[33m;[39m[0m

      at Object.toHaveBeenCalledTimes (__tests__/solution.test.tsx:41:23)
      at asyncGeneratorStep (node_modules/@babel/runtime/helpers/asyncToGenerator.js:3:17)
      at _next (node_modules/@babel/runtime/helpers/asyncToGenerator.js:17:9)

Test Suites: 1 failed, 1 total
Tests:       1 failed, 1 total
Snapshots:   0 total
Time:        2.741 s, estimated 3 s
Ran all test suites.
Force exiting Jest: Have you considered using `--detectOpenHandles` to detect async operations that kept running after all tests finished?
```

### `rn_06_countdown_resend_timer` — Verification Resend Countdown Timer with Async Failure Recovery (`compile_or_typecheck`)
```text
imerState'.
src/solution.tsx(113,18): error TS2339: Property 'ref' does not exist on type 'ResendCodeTimerState'.
src/solution.tsx(118,19): error TS2304: Cannot find name 'window'.
src/solution.tsx(119,7): error TS2552: Cannot find name 'setState'. Did you mean 'useState'?
src/solution.tsx(119,17): error TS7006: Parameter 'prev' implicitly has an 'any' type.
src/solution.tsx(137,5): error TS2552: Cannot find name 'setState'. Did you mean 'useState'?
src/solution.tsx(137,15): error TS7006: Parameter 'prev' implicitly has an 'any' type.
src/solution.tsx(141,7): error TS2552: Cannot find name 'setState'. Did you mean 'useState'?
src/solution.tsx(141,17): error TS7006: Parameter 'prev' implicitly has an 'any' type.
src/solution.tsx(147,7): error TS2552: Cannot find name 'setState'. Did you mean 'useState'?
src/solution.tsx(147,17): error TS7006: Parameter 'prev' implicitly has an 'any' type.
```

### `rn_07_quantity_stepper_cart_row` — Cart Item Stepper with Cents Formatting & Min-1 Remove Trigger (`unit_tests`)
```text
''[39m))[33m.[39mtoBe([32m'$0.05'[39m)[33m;[39m
     [90m 40 |[39m     fireEvent[33m.[39mpress(screen[33m.[39mgetByTestId([32m'decrement-btn'[39m))[33m;[39m
    [31m[1m>[22m[39m[90m 41 |[39m     expect(onRemove)[33m.[39mtoHaveBeenCalledTimes([35m1[39m)[33m;[39m
     [90m    |[39m                      [31m[1m^[22m[39m
     [90m 42 |[39m
     [90m 43 |[39m     [90m// At maxQuantity=3 and minQuantity=2 -> disabled checks[39m
     [90m 44 |[39m     onQuantityChange[33m.[39mmockClear()[33m;[39m[0m

      at Object.toHaveBeenCalledTimes (__tests__/solution.test.tsx:41:22)

Test Suites: 1 failed, 1 total
Tests:       1 failed, 1 total
Snapshots:   0 total
Time:        2.638 s, estimated 3 s
Ran all test suites.
Force exiting Jest: Have you considered using `--detectOpenHandles` to detect async operations that kept running after all tests finished?
```

### `rn_08_form_validator_hook` — Generic Type-Safe useForm Hook with Cross-Field Validation (`unit_tests`)
```text
9m
     [90m 38 |[39m
     [90m 39 |[39m     [90m// Submit while email & confirm are invalid -> returns false, touches all[39m
     [90m 40 |[39m     [36mconst[39m onValid [33m=[39m jest[33m.[39mfn()[33m;[39m[0m

      at Object.toEqual (__tests__/solution.test.tsx:37:35)
      at asyncGeneratorStep (node_modules/@babel/runtime/helpers/asyncToGenerator.js:3:17)
      at _next (node_modules/@babel/runtime/helpers/asyncToGenerator.js:17:9)
      at node_modules/@babel/runtime/helpers/asyncToGenerator.js:22:7
      at Object.<anonymous> (node_modules/@babel/runtime/helpers/asyncToGenerator.js:14:12)

Test Suites: 1 failed, 1 total
Tests:       1 failed, 1 total
Snapshots:   0 total
Time:        2.208 s, estimated 3 s
Ran all test suites.
Force exiting Jest: Have you considered using `--detectOpenHandles` to detect async operations that kept running after all tests finished?
```

### `rn_09_collapsible_accordion` — Accessible Single & Multi-Mode Collapsible Accordion (`unit_tests`)
```text
d([32m'accordion-header-s1'[39m))[33m;[39m
    [31m[1m>[22m[39m[90m 50 |[39m     expect(onChange)[33m.[39mtoHaveBeenLastCalledWith([[32m's1'[39m[33m,[39m [32m's2'[39m])[33m;[39m
     [90m    |[39m                      [31m[1m^[22m[39m
     [90m 51 |[39m     expect(screen[33m.[39mgetByTestId([32m'accordion-panel-s1'[39m))[33m.[39mtoBeTruthy()[33m;[39m
     [90m 52 |[39m     expect(screen[33m.[39mgetByTestId([32m'accordion-panel-s2'[39m))[33m.[39mtoBeTruthy()[33m;[39m
     [90m 53 |[39m   })[33m;[39m[0m

      at Object.toHaveBeenLastCalledWith (__tests__/solution.test.tsx:50:22)

Test Suites: 1 failed, 1 total
Tests:       2 failed, 2 total
Snapshots:   0 total
Time:        2.806 s
Ran all test suites.
Force exiting Jest: Have you considered using `--detectOpenHandles` to detect async operations that kept running after all tests finished?
```

### `rn_10_offline_sync_queue` — Offline FIFO Mutation Queue with Auto-Flush & Error Retry (`unit_tests`)
```text
39m(screen[33m.[39mgetByTestId([32m'pending-count'[39m)[33m.[39mprops[33m.[39mchildren))[33m.[39mtoBe([32m'1'[39m)[33m;[39m
     [90m 39 |[39m     expect(screen[33m.[39mgetByTestId([32m'queued-item-local-2'[39m))[33m.[39mtoBeTruthy()[33m;[39m
     [90m 40 |[39m     expect(screen[33m.[39mgetByTestId([32m'sync-error'[39m))[33m.[39mtoBeTruthy()[33m;[39m[0m

      at Object.toEqual (__tests__/solution.test.tsx:37:27)
      at asyncGeneratorStep (node_modules/@babel/runtime/helpers/asyncToGenerator.js:3:17)
      at _next (node_modules/@babel/runtime/helpers/asyncToGenerator.js:17:9)

Test Suites: 1 failed, 1 total
Tests:       1 failed, 1 total
Snapshots:   0 total
Time:        2.815 s, estimated 3 s
Ran all test suites.
Force exiting Jest: Have you considered using `--detectOpenHandles` to detect async operations that kept running after all tests finished?
```
