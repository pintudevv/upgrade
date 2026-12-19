"""End-to-end evaluator for running an Ollama model against the 20-task Rust & React Native suite."""

from __future__ import annotations

import argparse
import dataclasses
import datetime as dt
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from runner.extract import extract_code
from runner.models import (
    BenchmarkReport,
    EvalTask,
    FailureStage,
    LanguageTrack,
    TaskRunResult,
    TrackSummary,
)
from runner.verify_harness import run_rn_verification, run_rust_verification
from tasks.rn_tasks import RN_TASKS
from tasks.rust_tasks import RUST_TASKS

SYSTEM_PROMPT = (
    "You are an expert software engineer. Solve the task accurately following every type signature "
    "and behavioral rule in the prompt. Output ONLY a single markdown fenced code block containing "
    "the complete solution file, with no prose before or after."
)


def query_ollama(
    base_url: str,
    model: str,
    messages: list[dict[str, str]],
    think: bool,
    num_ctx: int,
    num_predict: int,
    num_gpu: int | None,
    timeout_sec: int = 240,
) -> tuple[str, int, int]:
    options: dict[str, Any] = {
        "temperature": 0.0,
        "presence_penalty": 0.0,
        "frequency_penalty": 0.0,
        "repeat_penalty": 1.0,
        "num_ctx": num_ctx,
        "num_predict": num_predict,
    }
    if num_gpu is not None:
        options["num_gpu"] = num_gpu

    payload: dict[str, Any] = {
        "model": model,
        "think": think,
        "stream": False,
        "keep_alive": "20m",
        "messages": messages,
        "options": options,
    }

    req = urllib.request.Request(
        f"{base_url.rstrip('/')}/api/chat",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout_sec) as resp:
        body: dict[str, Any] = json.loads(resp.read().decode("utf-8"))

    msg = body.get("message") or {}
    content = str(msg.get("content") or "")
    prompt_tokens = int(body.get("prompt_eval_count") or 0)
    eval_tokens = int(body.get("eval_count") or 0)
    return content, prompt_tokens, eval_tokens


def query_openai_compatible(
    base_url: str,
    model: str,
    messages: list[dict[str, str]],
    think: bool,
    num_predict: int,
    timeout_sec: int = 240,
) -> tuple[str, int, int]:
    payload: dict[str, Any] = {
        "model": model,
        "messages": messages,
        "temperature": 0.0,
        "max_tokens": num_predict,
        "presence_penalty": 0.0,
        "frequency_penalty": 0.0,
        "repeat_penalty": 1.0,
        "chat_template_kwargs": {"enable_thinking": think},
    }
    req = urllib.request.Request(
        f"{base_url.rstrip('/')}/v1/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout_sec) as resp:
        body: dict[str, Any] = json.loads(resp.read().decode("utf-8"))

    choices = body.get("choices") or []
    msg = (choices[0].get("message") or {}) if choices else {}
    content = str(msg.get("content") or "")
    usage = body.get("usage") or {}
    prompt_tokens = int(usage.get("prompt_tokens") or 0)
    eval_tokens = int(usage.get("completion_tokens") or 0)
    return content, prompt_tokens, eval_tokens


def _query_backend(
    backend: str,
    base_url: str,
    model: str,
    messages: list[dict[str, str]],
    think: bool,
    num_ctx: int,
    num_predict: int,
    num_gpu: int | None,
) -> tuple[str, int, int]:
    if backend == "openai":
        return query_openai_compatible(
            base_url=base_url,
            model=model,
            messages=messages,
            think=think,
            num_predict=num_predict,
        )
    return query_ollama(
        base_url=base_url,
        model=model,
        messages=messages,
        think=think,
        num_ctx=num_ctx,
        num_predict=num_predict,
        num_gpu=num_gpu,
    )


def evaluate_single_task(
    task: EvalTask,
    index: int,
    total: int,
    backend: str,
    base_url: str,
    model: str,
    think: bool,
    num_ctx: int,
    num_predict: int,
    num_gpu: int | None,
    retries: int = 0,
) -> TaskRunResult:
    print(f"[{index:02d}/{total:02d}] {task.task_id} ({task.difficulty}) ... ", end="", flush=True)
    messages: list[dict[str, str]] = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": task.prompt},
    ]

    total_gen_sec = 0.0
    total_ver_sec = 0.0
    total_p_toks = 0
    total_e_toks = 0
    raw_response = ""
    code = ""
    ok = False
    stage: FailureStage = "generation_error"
    n_pass = 0
    n_fail = 0
    v_out = ""
    v_err = ""

    for attempt in range(retries + 1):
        t_gen_start = time.perf_counter()
        try:
            raw_response, p_toks, e_toks = _query_backend(
                backend=backend,
                base_url=base_url,
                model=model,
                messages=messages,
                think=think,
                num_ctx=num_ctx,
                num_predict=num_predict,
                num_gpu=num_gpu,
            )
        except (urllib.error.URLError, TimeoutError, OSError, ValueError) as exc:
            total_gen_sec += time.perf_counter() - t_gen_start
            print(f"GEN_ERROR ({total_gen_sec:.1f}s): {exc}", flush=True)
            return TaskRunResult(
                task_id=task.task_id,
                track=task.track,
                title=task.title,
                difficulty=task.difficulty,
                focus_area=task.focus_area,
                passed=False,
                failure_stage="generation_error",
                tests_passed=0,
                tests_failed=0,
                generation_seconds=round(total_gen_sec, 2),
                verification_seconds=round(total_ver_sec, 2),
                prompt_eval_count=total_p_toks,
                eval_count=total_e_toks,
                extracted_code=code,
                raw_response=raw_response,
                verifier_stdout=v_out,
                verifier_stderr=str(exc),
            )
        total_gen_sec += time.perf_counter() - t_gen_start
        total_p_toks += p_toks
        total_e_toks += e_toks

        code = extract_code(raw_response, task.track)
        if not code:
            stage = "empty_extraction"
            v_out = ""
            v_err = "No code block extracted from model response."
            if attempt < retries:
                messages.append({"role": "assistant", "content": raw_response})
                messages.append({
                    "role": "user",
                    "content": "Your previous response did not contain a complete fenced code block. Output ONLY a single fenced code block with the complete solution.",
                })
                continue
            print(f"EMPTY_CODE (gen {total_gen_sec:.1f}s, {total_e_toks} toks)", flush=True)
            return TaskRunResult(
                task_id=task.task_id,
                track=task.track,
                title=task.title,
                difficulty=task.difficulty,
                focus_area=task.focus_area,
                passed=False,
                failure_stage="empty_extraction",
                tests_passed=0,
                tests_failed=0,
                generation_seconds=round(total_gen_sec, 2),
                verification_seconds=round(total_ver_sec, 2),
                prompt_eval_count=total_p_toks,
                eval_count=total_e_toks,
                extracted_code="",
                raw_response=raw_response,
                verifier_stdout="",
                verifier_stderr=v_err,
            )

        t_ver_start = time.perf_counter()
        if task.track == "rust":
            ok, stage, n_pass, n_fail, v_out, v_err = run_rust_verification(code, task.hidden_tests)
        else:
            ok, stage, n_pass, n_fail, v_out, v_err = run_rn_verification(code, task.hidden_tests)
        total_ver_sec += time.perf_counter() - t_ver_start

        if ok or attempt >= retries:
            break

        err_snippet = (v_err.strip() or v_out.strip())[-1500:]
        messages.append({"role": "assistant", "content": raw_response})
        messages.append({
            "role": "user",
            "content": (
                f"Verification failed at `{stage}` with:\n```text\n{err_snippet}\n```\n"
                "Fix the code and return ONLY the complete corrected fenced code block."
            ),
        })

    badge = "PASS" if ok else f"FAIL:{stage}"
    print(
        f"{badge} | tests={n_pass}P/{n_fail}F | gen={total_gen_sec:.1f}s ({total_e_toks}t) | ver={total_ver_sec:.1f}s",
        flush=True,
    )
    return TaskRunResult(
        task_id=task.task_id,
        track=task.track,
        title=task.title,
        difficulty=task.difficulty,
        focus_area=task.focus_area,
        passed=ok,
        failure_stage=stage,
        tests_passed=n_pass,
        tests_failed=n_fail,
        generation_seconds=round(total_gen_sec, 2),
        verification_seconds=round(total_ver_sec, 2),
        prompt_eval_count=total_p_toks,
        eval_count=total_e_toks,
        extracted_code=code,
        raw_response=raw_response,
        verifier_stdout=v_out[-3000:],
        verifier_stderr=v_err[-3000:],
    )


def summarize_track(track: LanguageTrack, results: list[TaskRunResult]) -> TrackSummary:
    subset = [r for r in results if r.track == track]
    total = len(subset)
    passed = sum(1 for r in subset if r.passed)
    comp_fail = sum(1 for r in subset if r.failure_stage == "compile_or_typecheck")
    unit_fail = sum(1 for r in subset if r.failure_stage == "unit_tests")
    other_fail = total - passed - comp_fail - unit_fail
    avg_gen = sum(r.generation_seconds for r in subset) / total if total else 0.0
    avg_ver = sum(r.verification_seconds for r in subset) / total if total else 0.0
    return TrackSummary(
        track=track,
        total_tasks=total,
        passed_tasks=passed,
        pass_rate=round((passed / total) * 100.0, 1) if total else 0.0,
        compile_or_typecheck_failures=comp_fail,
        unit_test_failures=unit_fail,
        other_failures=other_fail,
        avg_generation_seconds=round(avg_gen, 2),
        avg_verification_seconds=round(avg_ver, 2),
    )


def format_markdown_report(report: BenchmarkReport) -> str:
    lines: list[str] = [
        f"# Baseline Evaluation Report — `{report.model}`",
        "",
        f"- **Timestamp (UTC):** `{report.timestamp_utc}`",
        f"- **Overall Score:** **{report.total_passed} / {report.total_tasks}** ({report.overall_pass_rate:.1f}%)",
        "",
        "## Track Breakdown",
        "",
        "| Track | Score | Pass Rate | Compile / Type Errors | Unit Test Failures | Other Errors | Avg Gen (s) | Avg Test (s) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for s in report.track_summaries:
        label = "Rust (`cargo test`)" if s.track == "rust" else "React Native (`tsc` + `jest`)"
        lines.append(
            f"| {label} | **{s.passed_tasks}/{s.total_tasks}** | {s.pass_rate:.1f}% | "
            f"{s.compile_or_typecheck_failures} | {s.unit_test_failures} | {s.other_failures} | "
            f"{s.avg_generation_seconds:.1f}s | {s.avg_verification_seconds:.1f}s |"
        )

    lines.extend(
        [
            "",
            "## Per-Task Results",
            "",
            "| Task ID | Track | Difficulty | Status | Failure Stage | Tests (P/F) | Gen (s) | Tokens |",
            "|---|---|---|---|---|---:|---:|---:|",
        ]
    )
    for r in report.results:
        status = "PASS" if r.passed else "FAIL"
        lines.append(
            f"| `{r.task_id}` | `{r.track}` | {r.difficulty} | **{status}** | `{r.failure_stage}` | "
            f"{r.tests_passed}/{r.tests_failed} | {r.generation_seconds:.1f}s | {r.eval_count} |"
        )

    failures = [r for r in report.results if not r.passed]
    if failures:
        lines.extend(["", "## Diagnostic Failure Log", ""])
        for r in failures:
            snippet = (r.verifier_stderr.strip() or r.verifier_stdout.strip())[-900:]
            lines.extend(
                [
                    f"### `{r.task_id}` — {r.title} (`{r.failure_stage}`)",
                    "```text",
                    snippet or "(no verifier output)",
                    "```",
                    "",
                ]
            )
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Run Rust + React Native hidden-test eval.")
    parser.add_argument("--backend", choices=["ollama", "openai"], default="ollama")
    parser.add_argument("--model", default="qwen3.5:4b", help="Model tag or name")
    parser.add_argument("--base-url", default="http://127.0.0.1:11434", help="Ollama server URL")
    parser.add_argument(
        "--track",
        choices=["all", "rust", "react_native"],
        default="all",
        help="Which language track(s) to evaluate",
    )
    parser.add_argument("--think", action="store_true", help="Enable extended thinking mode")
    parser.add_argument("--num-ctx", type=int, default=4096)
    parser.add_argument("--num-predict", type=int, default=2048)
    parser.add_argument("--num-gpu", type=int, default=33)
    parser.add_argument("--retries", type=int, default=0, help="Compiler/test feedback retries")
    parser.add_argument("--tag", default="baseline", help="Label for output report filename")
    args = parser.parse_args()

    selected_tasks: list[EvalTask] = []
    if args.track in ("all", "rust"):
        selected_tasks.extend(RUST_TASKS)
    if args.track in ("all", "react_native"):
        selected_tasks.extend(RN_TASKS)

    print(
        f"=== Running {len(selected_tasks)} tasks on model={args.model} "
        f"(think={args.think}, num_ctx={args.num_ctx}, num_predict={args.num_predict}) ===",
        flush=True,
    )

    results: list[TaskRunResult] = []
    for idx, task in enumerate(selected_tasks, start=1):
        res = evaluate_single_task(
            task=task,
            index=idx,
            total=len(selected_tasks),
            backend=args.backend,
            base_url=args.base_url,
            model=args.model,
            think=args.think,
            num_ctx=args.num_ctx,
            num_predict=args.num_predict,
            num_gpu=args.num_gpu,
            retries=args.retries,
        )
        results.append(res)

    summaries: list[TrackSummary] = []
    if args.track in ("all", "rust"):
        summaries.append(summarize_track("rust", results))
    if args.track in ("all", "react_native"):
        summaries.append(summarize_track("react_native", results))

    total_passed = sum(1 for r in results if r.passed)
    total_tasks = len(results)
    timestamp = dt.datetime.now(dt.UTC).strftime("%Y-%m-%dT%H-%M-%SZ")

    report = BenchmarkReport(
        model=args.model,
        timestamp_utc=timestamp,
        total_tasks=total_tasks,
        total_passed=total_passed,
        overall_pass_rate=round((total_passed / total_tasks) * 100.0, 1) if total_tasks else 0.0,
        track_summaries=summaries,
        results=results,
    )

    results_dir = ROOT_DIR / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    safe_model = args.model.replace(":", "_").replace("/", "_")
    stem = f"{args.tag}_{safe_model}_{args.track}"

    json_path = results_dir / f"{stem}.json"
    md_path = results_dir / f"{stem}.md"

    json_path.write_text(
        json.dumps(dataclasses.asdict(report), indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    md_path.write_text(format_markdown_report(report), encoding="utf-8")

    print("\n=== SUMMARY ===", flush=True)
    for s in summaries:
        print(
            f"  {s.track:12s}: {s.passed_tasks}/{s.total_tasks} ({s.pass_rate:.1f}%) "
            f"[compile/type={s.compile_or_typecheck_failures}, unit={s.unit_test_failures}, other={s.other_failures}]",
            flush=True,
        )
    print(f"  OVERALL     : {total_passed}/{total_tasks} ({report.overall_pass_rate:.1f}%)", flush=True)
    print(f"  Saved JSON  : {json_path}", flush=True)
    print(f"  Saved Report: {md_path}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
