"""Self-verification script for the 20-task Rust & React Native evaluation harness.

1. Exports `tasks/rust_tasks.json` and `tasks/rn_tasks.json` (tagged DO_NOT_TRAIN).
2. Runs every task's `harness_self_check_solution` through real `cargo test` or `tsc + jest`
   to prove 20/20 hidden test suites compile and pass on valid solutions.
3. Runs a negative stub check on each track to prove broken code fails verification.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from runner.models import EvalTask, FailureStage
from tasks.rn_tasks import RN_TASKS
from tasks.rust_tasks import RUST_TASKS

RUST_HARNESS_DIR = ROOT_DIR / "rust_harness"
RN_HARNESS_DIR = ROOT_DIR / "rn_harness"

_CARGO_RESULT_RE = re.compile(r"test result: (?:ok|FAILED)\. (\d+) passed; (\d+) failed;")
_JEST_TESTS_RE = re.compile(r"Tests:\s+(?:(\d+)\s+failed,\s+)?(?:(\d+)\s+passed,\s+)?(\d+)\s+total")


def run_rust_verification(code: str, hidden_tests: str, timeout_sec: int = 45) -> tuple[bool, FailureStage, int, int, str, str]:
    lib_rs = RUST_HARNESS_DIR / "src" / "lib.rs"
    combined = f"{code.rstrip()}\n\n{hidden_tests.lstrip()}\n"
    lib_rs.write_text(combined, encoding="utf-8")

    try:
        proc = subprocess.run(
            ["cargo", "test", "--lib", "--color", "never"],
            cwd=str(RUST_HARNESS_DIR),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout_sec,
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        out_str = exc.stdout.decode("utf-8", "replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        return False, "timeout", 0, 0, out_str, "Cargo test timed out"

    stdout = proc.stdout
    stderr = proc.stderr
    match = _CARGO_RESULT_RE.search(stdout)
    passed_count = int(match.group(1)) if match else 0
    failed_count = int(match.group(2)) if match else 0

    if proc.returncode == 0 and match and passed_count > 0 and failed_count == 0:
        return True, "none", passed_count, 0, stdout, stderr

    if match:
        return False, "unit_tests", passed_count, failed_count, stdout, stderr
    return False, "compile_or_typecheck", 0, 0, stdout, stderr


def run_rn_verification(code: str, hidden_tests: str, timeout_sec: int = 60) -> tuple[bool, FailureStage, int, int, str, str]:
    sol_tsx = RN_HARNESS_DIR / "src" / "solution.tsx"
    test_tsx = RN_HARNESS_DIR / "__tests__" / "solution.test.tsx"
    sol_tsx.write_text(code, encoding="utf-8")
    test_tsx.write_text(hidden_tests, encoding="utf-8")

    npx_cmd = "npx.cmd" if os.name == "nt" else "npx"

    # Step 1: Strict TypeScript check
    try:
        tsc_proc = subprocess.run(
            [npx_cmd, "tsc", "--noEmit"],
            cwd=str(RN_HARNESS_DIR),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout_sec,
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        out_str = exc.stdout.decode("utf-8", "replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        return False, "timeout", 0, 0, out_str, "tsc --noEmit timed out"

    if tsc_proc.returncode != 0:
        return (
            False,
            "compile_or_typecheck",
            0,
            0,
            tsc_proc.stdout,
            tsc_proc.stderr,
        )

    # Step 2: Jest + React Native Testing Library
    try:
        jest_proc = subprocess.run(
            [npx_cmd, "jest", "--runInBand", "--forceExit", "--no-colors"],
            cwd=str(RN_HARNESS_DIR),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout_sec,
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        out_str = exc.stdout.decode("utf-8", "replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        return False, "timeout", 0, 0, out_str, "Jest timed out"

    combined_out = f"{jest_proc.stdout}\n{jest_proc.stderr}"
    match = _JEST_TESTS_RE.search(combined_out)
    failed_count = int(match.group(1)) if (match and match.group(1)) else 0
    passed_count = int(match.group(2)) if (match and match.group(2)) else 0

    if jest_proc.returncode == 0 and passed_count > 0 and failed_count == 0:
        return True, "none", passed_count, 0, jest_proc.stdout, jest_proc.stderr
    return False, "unit_tests", passed_count, max(1, failed_count), jest_proc.stdout, jest_proc.stderr


def export_task_json_files() -> None:
    tasks_dir = ROOT_DIR / "tasks"
    for filename, task_list in [
        ("rust_tasks.json", RUST_TASKS),
        ("rn_tasks.json", RN_TASKS),
    ]:
        payload = {
            "_notice": "STRICT_EVAL_BENCHMARK_ONLY__DO_NOT_USE_IN_LORA_TRAINING_DATA",
            "count": len(task_list),
            "tasks": [
                {
                    "task_id": t.task_id,
                    "track": t.track,
                    "title": t.title,
                    "difficulty": t.difficulty,
                    "focus_area": t.focus_area,
                    "prompt": t.prompt,
                    "hidden_tests": t.hidden_tests,
                }
                for t in task_list
            ],
        }
        (tasks_dir / filename).write_text(
            json.dumps(payload, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )


def verify_track(tasks: list[EvalTask]) -> bool:
    all_ok = True
    for task in tasks:
        t0 = time.perf_counter()
        if task.track == "rust":
            ok, stage, n_pass, n_fail, out, err = run_rust_verification(
                task.harness_self_check_solution, task.hidden_tests
            )
        else:
            ok, stage, n_pass, n_fail, out, err = run_rn_verification(
                task.harness_self_check_solution, task.hidden_tests
            )
        dt = time.perf_counter() - t0
        status = "PASS" if ok else f"FAIL ({stage})"
        print(f"[{status}] {task.task_id} ({n_pass} passed, {n_fail} failed, {dt:.2f}s)")
        if not ok:
            all_ok = False
            print("  STDOUT:", out[-800:])
            print("  STDERR:", err[-800:])
    return all_ok


def main() -> int:
    export_task_json_files()
    print("=== Verifying 10 Rust hidden-test suites ===")
    rust_ok = verify_track(RUST_TASKS)

    print("\n=== Verifying 10 React Native hidden-test suites ===")
    rn_ok = verify_track(RN_TASKS)

    print("\n=== Negative check (broken code MUST fail) ===")
    neg_rust_ok, neg_rust_stage, *_ = run_rust_verification(
        "pub fn broken() {}", RUST_TASKS[0].hidden_tests
    )
    neg_rn_ok, neg_rn_stage, *_ = run_rn_verification(
        "export const broken: number = 'bad';", RN_TASKS[0].hidden_tests
    )
    print(f"Negative Rust rejected: {not neg_rust_ok} (stage={neg_rust_stage})")
    print(f"Negative RN rejected:   {not neg_rn_ok} (stage={neg_rn_stage})")

    if rust_ok and rn_ok and (not neg_rust_ok) and (not neg_rn_ok):
        print("\nVERDICT: PASS (20/20 hidden test suites verified + negative checks passed)")
        return 0
    print("\nVERDICT: FAIL")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
