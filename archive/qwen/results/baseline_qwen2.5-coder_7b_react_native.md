# Baseline Evaluation Report — `qwen2.5-coder:7b`

- **Timestamp (UTC):** `2026-12-18T08-09-56Z`
- **Overall Score:** **2 / 10** (20.0%)

## Track Breakdown

| Track | Score | Pass Rate | Compile / Type Errors | Unit Test Failures | Other Errors | Avg Gen (s) | Avg Test (s) |
|---|---:|---:|---:|---:|---:|---:|---:|
| React Native (`tsc` + `jest`) | **2/10** | 20.0% | 3 | 4 | 1 | 62.0s | 150.8s |

## Per-Task Results

| Task ID | Track | Difficulty | Status | Failure Stage | Tests (P/F) | Gen (s) | Tokens |
|---|---|---|---|---|---:|---:|---:|
| `rn_01_otp_pin_input` | `react_native` | medium | **FAIL** | `unit_tests` | 1/1 | 58.1s | 576 |
| `rn_02_debounced_search_list` | `react_native` | hard | **FAIL** | `compile_or_typecheck` | 0/0 | 70.5s | 691 |
| `rn_03_optimistic_like_button` | `react_native` | medium | **FAIL** | `unit_tests` | 0/1 | 43.6s | 443 |
| `rn_04_paginated_feed` | `react_native` | hard | **PASS** | `none` | 1/0 | 55.4s | 558 |
| `rn_05_multi_filter_chips` | `react_native` | easy | **PASS** | `none` | 1/0 | 49.9s | 503 |
| `rn_06_countdown_resend_timer` | `react_native` | medium | **FAIL** | `compile_or_typecheck` | 0/0 | 43.2s | 438 |
| `rn_07_quantity_stepper_cart_row` | `react_native` | easy | **FAIL** | `compile_or_typecheck` | 0/0 | 55.5s | 537 |
| `rn_08_form_validator_hook` | `react_native` | hard | **FAIL** | `unit_tests` | 0/1 | 84.5s | 753 |
| `rn_09_collapsible_accordion` | `react_native` | medium | **FAIL** | `timeout` | 0/0 | 60.7s | 561 |
| `rn_10_offline_sync_queue` | `react_native` | hard | **FAIL** | `unit_tests` | 0/1 | 98.9s | 834 |

## Diagnostic Failure Log

### `rn_01_otp_pin_input` — Multi-Slot OTP / PIN Input with Paste Support (`unit_tests`)
```text
)[33m.[39mtoBe([32m'8'[39m)[33m;[39m
     [90m    |[39m                                                          [31m[1m^[22m[39m
     [90m 43 |[39m     expect(screen[33m.[39mgetByTestId([32m'otp-slot-2'[39m)[33m.[39mprops[33m.[39mvalue)[33m.[39mtoBe([32m'4'[39m)[33m;[39m
     [90m 44 |[39m     expect(screen[33m.[39mgetByTestId([32m'otp-slot-3'[39m)[33m.[39mprops[33m.[39mvalue)[33m.[39mtoBe([32m'2'[39m)[33m;[39m
     [90m 45 |[39m     expect(onComplete)[33m.[39mtoHaveBeenCalledWith([32m'9842'[39m)[33m;[39m[0m

      at Object.toBe (__tests__/solution.test.tsx:42:58)

Test Suites: 1 failed, 1 total
Tests:       1 failed, 1 passed, 2 total
Snapshots:   0 total
Time:        8.494 s
Ran all test suites.
Force exiting Jest: Have you considered using `--detectOpenHandles` to detect async operations that kept running after all tests finished?
```

### `rn_02_debounced_search_list` — Debounced Async Search List with Stale-Request Cancellation (`compile_or_typecheck`)
```text
src/solution.tsx(29,31): error TS2503: Cannot find namespace 'NodeJS'.
```

### `rn_03_optimistic_like_button` — Optimistic Like Button with Rollback & In-Flight Guard (`unit_tests`)
```text
n'[39m)[33m.[39mprops[33m.[39maccessibilityState)[33m.[39mtoEqual(
     [90m 36 |[39m       expect[33m.[39mobjectContaining({ selected[33m:[39m [36mtrue[39m[33m,[39m busy[33m:[39m [36mtrue[39m })[33m,[39m[0m

      at Object.toBe (__tests__/solution.test.tsx:33:61)
      at asyncGeneratorStep (node_modules/@babel/runtime/helpers/asyncToGenerator.js:3:17)
      at _next (node_modules/@babel/runtime/helpers/asyncToGenerator.js:17:9)
      at node_modules/@babel/runtime/helpers/asyncToGenerator.js:22:7
      at Object.<anonymous> (node_modules/@babel/runtime/helpers/asyncToGenerator.js:14:12)

Test Suites: 1 failed, 1 total
Tests:       1 failed, 1 total
Snapshots:   0 total
Time:        2.614 s, estimated 6 s
Ran all test suites.
Force exiting Jest: Have you considered using `--detectOpenHandles` to detect async operations that kept running after all tests finished?
```

### `rn_06_countdown_resend_timer` — Verification Resend Countdown Timer with Async Failure Recovery (`compile_or_typecheck`)
```text
src/solution.tsx(16,19): error TS2503: Cannot find namespace 'NodeJS'.
```

### `rn_07_quantity_stepper_cart_row` — Cart Item Stepper with Cents Formatting & Min-1 Remove Trigger (`compile_or_typecheck`)
```text
src/solution.tsx(27,6): error TS2304: Cannot find name 'View'.
src/solution.tsx(43,7): error TS2304: Cannot find name 'View'.
```

### `rn_08_form_validator_hook` — Generic Type-Safe useForm Hook with Cross-Field Validation (`unit_tests`)
```text
1m[1m^[22m[39m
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
Time:        5.238 s
Ran all test suites.
Force exiting Jest: Have you considered using `--detectOpenHandles` to detect async operations that kept running after all tests finished?
```

### `rn_09_collapsible_accordion` — Accessible Single & Multi-Mode Collapsible Accordion (`timeout`)
```text
Jest timed out
```

### `rn_10_offline_sync_queue` — Offline FIFO Mutation Queue with Auto-Flush & Error Retry (`unit_tests`)
```text
[31m[1m>[22m[39m[90m 40 |[39m     expect(screen[33m.[39mgetByTestId([32m'sync-error'[39m))[33m.[39mtoBeTruthy()[33m;[39m
     [90m    |[39m                   [31m[1m^[22m[39m
     [90m 41 |[39m
     [90m 42 |[39m     [90m// Press retry -> local-2 succeeds and queue empties[39m
     [90m 43 |[39m     [36mawait[39m act([36masync[39m () [33m=>[39m {[0m

      at Object.getByTestId (__tests__/solution.test.tsx:40:19)
      at asyncGeneratorStep (node_modules/@babel/runtime/helpers/asyncToGenerator.js:3:17)
      at _next (node_modules/@babel/runtime/helpers/asyncToGenerator.js:17:9)

Test Suites: 1 failed, 1 total
Tests:       1 failed, 1 total
Snapshots:   0 total
Time:        4.351 s, estimated 5 s
Ran all test suites.
Force exiting Jest: Have you considered using `--detectOpenHandles` to detect async operations that kept running after all tests finished?
```
