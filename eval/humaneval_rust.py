"""Evaluate base vs. fine-tuned models on diversoailab/humaneval-rust.

Features:
- Uses `rand = "0.8"`, `regex = "1"`, `md5 = "0.7"` in Cargo.toml (matches dataset declarations).
- Supports compiler/test-feedback retries (`--retries 0|1|2`).
- Reports pass@1 separately for 0, 1, and 2 retries (0-retry remains primary).
- Saves every attempt's code, rustc/test error, and final fix as resumable JSON after each task.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import tempfile
import time
import urllib.request
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from datasets import load_dataset

_FENCE_RE = re.compile(r"```([a-zA-Z0-9_+-]*)\s*\n(.*?)```", re.DOTALL)
_TEST_RESULT_RE = re.compile(r"test result: (?:ok|FAILED)\. (\d+) passed; (\d+) failed;")

CARGO_TOML = (
    '[package]\nname = "humaneval_rust_eval"\nversion = "0.1.0"\nedition = "2021"\n\n'
    '[dependencies]\nrand = "0.8"\nregex = "1"\nmd5 = "0.7"\n'
)

SYSTEM_PROMPT = (
    "You are an expert Rust engineer. Complete the Rust function accurately following every "
    "type signature and requirement. Output ONLY a single ```rust ... ``` code block containing "
    "the complete compilable code (imports, function signature, and body), with no tests and no prose."
)

RETRY_TEMPLATE = (
    "Your previous Rust attempt failed verification.\n\n"
    "Compiler/test output:\n```text\n{error}\n```\n\n"
    "Fix the issue and return ONLY a single ```rust ... ``` code block containing the complete "
    "compilable solution (no tests, no prose)."
)


@dataclass(frozen=True)
class AttemptRecord:
    """Single generation + verification attempt for a task."""

    attempt: int
    code: str
    compiled: bool
    passed: bool
    tests_passed: int
    tests_failed: int
    gen_seconds: float
    error: str = ""


@dataclass(frozen=True)
class TaskRecord:
    """Full resumable record for one HumanEval-Rust task."""

    task_id: str
    passed_at_0: bool
    passed_at_1: bool
    passed_at_2: bool
    compiled_at_0: bool
    final_code: str
    attempts: list[AttemptRecord]


def extract_rust(text: str) -> str:
    """Extract the longest Rust fenced block (or raw text if no fences)."""
    matches = [
        (lang.strip().lower(), body.strip())
        for lang, body in _FENCE_RE.findall(text)
        if body.strip()
    ]
    if matches:
        rust_blocks = [b for lang, b in matches if lang in {"rust", "rs"}]
        return str(max(rust_blocks, key=len) if rust_blocks else max((b for _, b in matches), key=len))
    return text.strip()


def assemble_source(declaration: str, completion_code: str, test_code: str) -> str:
    """Combine declaration, model code, and HumanEval unit tests into one Rust file."""
    decl = declaration.strip()
    code = completion_code.strip()
    sig_line = next((ln.strip() for ln in reversed(decl.splitlines()) if "fn " in ln), "")
    fn_name = ""
    if sig_line:
        m = re.search(r"fn\s+([A-Za-z0-9_]+)", sig_line)
        if m:
            fn_name = m.group(1)
    if fn_name and re.search(rf"\bfn\s+{re.escape(fn_name)}\b", code):
        body_src = code
        if "use std::" not in body_src and "use " in decl:
            uses = "\n".join(ln for ln in decl.splitlines() if ln.strip().startswith("use "))
            body_src = f"{uses}\n\n{body_src}"
    else:
        body_src = f"{decl}\n{code}"
        if not body_src.rstrip().endswith("}"):
            body_src += "\n}"
    return f"{body_src}\n\n{test_code.strip()}\n"


def _http_json(url: str, payload: dict[str, Any], timeout_s: float) -> dict[str, Any]:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout_s) as resp:
        loaded: dict[str, Any] = json.loads(resp.read().decode("utf-8"))
        return loaded


def generate_completion(
    backend: str,
    base_url: str,
    model: str,
    messages: list[dict[str, str]],
    num_ctx: int,
    max_tokens: int,
    temperature: float,
    timeout_s: float,
) -> str:
    """Query local OpenAI-compatible (llama.cpp) or Ollama chat API."""
    base = base_url.rstrip("/")
    if backend == "openai":
        res = _http_json(
            f"{base}/v1/chat/completions",
            {
                "model": model,
                "messages": messages,
                "temperature": temperature,
                "max_tokens": max_tokens,
            },
            timeout_s,
        )
        return str(res["choices"][0]["message"]["content"])
    if backend == "ollama":
        res = _http_json(
            f"{base}/api/chat",
            {
                "model": model,
                "messages": messages,
                "stream": False,
                "options": {
                    "temperature": temperature,
                    "num_ctx": num_ctx,
                    "num_predict": max_tokens,
                },
            },
            timeout_s,
        )
        return str(res["message"]["content"])
    raise ValueError(f"Unsupported backend: {backend}")


def warm_workspace(workspace: Path) -> None:
    """Pre-fetch/compile shared crate dependencies once so offline runs are fast."""
    target_dir = workspace / "target"
    target_dir.mkdir(parents=True, exist_ok=True)
    warm_dir = workspace / "_warm"
    (warm_dir / "src").mkdir(parents=True, exist_ok=True)
    (warm_dir / "Cargo.toml").write_text(CARGO_TOML, encoding="utf-8")
    (warm_dir / "src" / "lib.rs").write_text("pub fn _w() -> i32 { 1 }\n", encoding="utf-8")
    env = dict(os.environ, CARGO_TARGET_DIR=str(target_dir), CARGO_TERM_COLOR="never")
    subprocess.run(["cargo", "test", "--quiet"], cwd=str(warm_dir), env=env, capture_output=True, text=True, check=False)


def run_cargo_test(full_src: str, workspace: Path, timeout_s: float) -> tuple[bool, int, int, str]:
    """Compile and run unit tests in a reused Cargo workspace."""
    target_dir = workspace / "target"
    target_dir.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, CARGO_TARGET_DIR=str(target_dir), CARGO_TERM_COLOR="never")
    with tempfile.TemporaryDirectory(dir=workspace) as tmp:
        crate = Path(tmp)
        (crate / "src").mkdir()
        (crate / "Cargo.toml").write_text(CARGO_TOML, encoding="utf-8")
        (crate / "src" / "lib.rs").write_text(full_src, encoding="utf-8")
        try:
            proc = subprocess.run(
                ["cargo", "test", "--offline", "--quiet"],
                cwd=str(crate),
                env=env,
                capture_output=True,
                text=True,
                timeout=timeout_s,
                check=False,
            )
        except subprocess.TimeoutExpired:
            return False, 0, 0, "cargo test timed out"
    out = f"{proc.stdout}\n{proc.stderr}".strip()
    matches = _TEST_RESULT_RE.findall(out)
    if not matches:
        return False, 0, 0, out[-1800:]
    passed = sum(int(p) for p, _ in matches)
    failed = sum(int(f) for _, f in matches)
    return True, passed, failed, "" if failed == 0 else out[-1800:]


def _write_reports(
    json_path: Path,
    md_path: Path,
    tag: str,
    model: str,
    records: list[TaskRecord],
    max_tokens: int,
    temperature: float,
    max_retries: int,
) -> dict[str, Any]:
    total = len(records)
    p0 = sum(1 for r in records if r.passed_at_0)
    p1 = sum(1 for r in records if r.passed_at_1)
    p2 = sum(1 for r in records if r.passed_at_2)
    c0 = sum(1 for r in records if r.compiled_at_0)
    summary: dict[str, Any] = {
        "tag": tag,
        "model": model,
        "timestamp_utc": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "max_tokens": max_tokens,
        "temperature": temperature,
        "max_retries": max_retries,
        "total": total,
        "pass_at_0": p0,
        "pass_at_1_retry": p1,
        "pass_at_2_retries": p2,
        "compile_at_0": c0,
        "pass_rate_0": round(p0 / total, 4) if total else 0.0,
        "pass_rate_1": round(p1 / total, 4) if total else 0.0,
        "pass_rate_2": round(p2 / total, 4) if total else 0.0,
        "compile_rate_0": round(c0 / total, 4) if total else 0.0,
        "results": [asdict(r) for r in records],
    }
    json_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    lines = [
        f"# HumanEval-Rust Report — `{tag}` (`{model}`)",
        "",
        f"- **pass@1 (0 retries — primary):** **{p0}/{total}** ({summary['pass_rate_0'] * 100:.1f}%)",
        f"- **pass@1 (1 retry):** **{p1}/{total}** ({summary['pass_rate_1'] * 100:.1f}%)",
        f"- **pass@1 (2 retries):** **{p2}/{total}** ({summary['pass_rate_2'] * 100:.1f}%)",
        f"- **Compile rate (0 retries):** **{c0}/{total}** ({summary['compile_rate_0'] * 100:.1f}%)",
        f"- **Config:** `max_tokens={max_tokens}`, `temperature={temperature}`",
        "",
        "| Task | 0-retry | 1-retry | 2-retry | Compile@0 | Attempts |",
        "|---|---|---|---|---|---:|",
    ]
    for r in records:
        lines.append(
            f"| `{r.task_id}` | {'PASS' if r.passed_at_0 else 'FAIL'} | "
            f"{'PASS' if r.passed_at_1 else 'FAIL'} | {'PASS' if r.passed_at_2 else 'FAIL'} | "
            f"{'YES' if r.compiled_at_0 else 'NO'} | {len(r.attempts)} |"
        )
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return summary


def evaluate(args: argparse.Namespace) -> None:
    """Run resumable HumanEval-Rust evaluation with compiler-feedback retries."""
    ds = load_dataset("diversoailab/humaneval-rust", split="train")
    if args.limit > 0:
        ds = ds.select(range(min(args.limit, len(ds))))

    workspace = Path(args.workspace).resolve()
    workspace.mkdir(parents=True, exist_ok=True)
    warm_workspace(workspace)

    results_dir = Path(args.out_dir).resolve()
    results_dir.mkdir(parents=True, exist_ok=True)
    safe_tag = re.sub(r"[^A-Za-z0-9_.-]+", "_", args.tag)
    json_path = results_dir / f"humaneval_rust_{safe_tag}.json"
    md_path = results_dir / f"humaneval_rust_{safe_tag}.md"

    records: list[TaskRecord] = []
    done_ids: set[str] = set()
    if args.resume and json_path.is_file():
        existing = json.loads(json_path.read_text(encoding="utf-8"))
        for item in existing.get("results", []):
            atts = [AttemptRecord(**a) for a in item.get("attempts", [])]
            rec = TaskRecord(
                task_id=str(item["task_id"]),
                passed_at_0=bool(item["passed_at_0"]),
                passed_at_1=bool(item["passed_at_1"]),
                passed_at_2=bool(item["passed_at_2"]),
                compiled_at_0=bool(item["compiled_at_0"]),
                final_code=str(item["final_code"]),
                attempts=atts,
            )
            records.append(rec)
            done_ids.add(rec.task_id)
        print(f"Resuming {args.tag}: skipping {len(done_ids)} completed tasks.")

    for idx, row in enumerate(ds, start=1):
        task_id = str(row["task_id"])
        if task_id in done_ids:
            continue
        messages: list[dict[str, str]] = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"{row['prompt']}\n{row['declaration']}"},
        ]
        attempts: list[AttemptRecord] = []
        solved = False
        final_code = ""

        for att_idx in range(args.retries + 1):
            t0 = time.perf_counter()
            raw = generate_completion(
                args.backend,
                args.base_url,
                args.model,
                messages,
                args.num_ctx,
                args.max_tokens,
                args.temperature,
                args.gen_timeout,
            )
            gen_s = round(time.perf_counter() - t0, 2)
            code = extract_rust(raw)
            final_code = code
            full_src = assemble_source(str(row["declaration"]), code, str(row["test"]))
            compiled, t_pass, t_fail, err = run_cargo_test(full_src, workspace, args.test_timeout)
            ok = compiled and t_fail == 0 and t_pass > 0
            attempts.append(AttemptRecord(att_idx, code, compiled, ok, t_pass, t_fail, gen_s, err))
            if ok:
                solved = True
                break
            if att_idx < args.retries:
                messages.append({"role": "assistant", "content": f"```rust\n{code}\n```"})
                messages.append({"role": "user", "content": RETRY_TEMPLATE.format(error=err or "Unknown failure")})

        p0 = attempts[0].passed
        p1 = p0 or (len(attempts) > 1 and attempts[1].passed)
        p2 = solved
        c0 = attempts[0].compiled
        records.append(TaskRecord(task_id, p0, p1, p2, c0, final_code, attempts))
        _write_reports(
            json_path, md_path, args.tag, args.model, records,
            args.max_tokens, args.temperature, args.retries,
        )
        print(
            f"[{idx:03d}/{len(ds):03d}] {task_id} | r0={'P' if p0 else 'F'} "
            f"r1={'P' if p1 else 'F'} r2={'P' if p2 else 'F'} | c0={'Y' if c0 else 'N'} | atts={len(attempts)}"
        )

    summary = _write_reports(
        json_path, md_path, args.tag, args.model, records,
        args.max_tokens, args.temperature, args.retries,
    )
    print(
        f"\nSUMMARY: pass@0={summary['pass_at_0']}/{summary['total']} "
        f"| pass@1={summary['pass_at_1_retry']}/{summary['total']} "
        f"| pass@2={summary['pass_at_2_retries']}/{summary['total']} "
        f"| compile@0={summary['compile_at_0']}/{summary['total']}"
    )
    print(f"Saved: {md_path}")


def main() -> None:
    """CLI entry point."""
    parser = argparse.ArgumentParser(description="Evaluate a model on diversoailab/humaneval-rust")
    parser.add_argument("--backend", choices=["openai", "ollama"], default="openai")
    parser.add_argument("--base-url", default="http://127.0.0.1:18080")
    parser.add_argument("--model", required=True)
    parser.add_argument("--tag", required=True)
    parser.add_argument("--retries", type=int, default=2, choices=[0, 1, 2])
    parser.add_argument("--limit", type=int, default=0, help="0 = all tasks")
    parser.add_argument("--num-ctx", type=int, default=4096)
    parser.add_argument("--max-tokens", type=int, default=3072)
    parser.add_argument("--temperature", type=float, default=0.0)
    parser.add_argument("--gen-timeout", type=float, default=240.0)
    parser.add_argument("--test-timeout", type=float, default=20.0)
    parser.add_argument("--workspace", default="eval/.cargo_work")
    parser.add_argument("--out-dir", default="eval/results")
    parser.add_argument("--resume", action="store_true", help="Skip task_ids already in JSON output")
    evaluate(parser.parse_args())


if __name__ == "__main__":
    main()
