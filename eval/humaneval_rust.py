"""Evaluate base vs. fine-tuned models on diversoailab/humaneval-rust."""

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

SYSTEM_PROMPT = (
    "You are an expert Rust engineer. Complete the Rust function accurately following every "
    "type signature and requirement. Output ONLY a single ```rust ... ``` code block containing "
    "the complete compilable code (imports, function signature, and body), with no tests and no prose."
)


@dataclass(frozen=True)
class TaskResult:
    """Single HumanEval-Rust task evaluation outcome."""

    task_id: str
    passed: bool
    compiled: bool
    tests_passed: int
    tests_failed: int
    gen_seconds: float
    error_excerpt: str = ""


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
        if "use std::" not in body_src and "use std::" in decl:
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
    user_prompt: str,
    num_ctx: int,
    max_tokens: int,
    timeout_s: float,
) -> str:
    """Query local OpenAI-compatible (llama.cpp) or Ollama chat API."""
    base = base_url.rstrip("/")
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_prompt},
    ]
    if backend == "openai":
        res = _http_json(
            f"{base}/v1/chat/completions",
            {
                "model": model,
                "messages": messages,
                "temperature": 0.0,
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
                "options": {"temperature": 0.0, "num_ctx": num_ctx, "num_predict": max_tokens},
            },
            timeout_s,
        )
        return str(res["message"]["content"])
    raise ValueError(f"Unsupported backend: {backend}")


def run_cargo_test(full_src: str, workspace: Path, timeout_s: float) -> tuple[bool, int, int, str]:
    """Compile and run unit tests in a reused Cargo workspace."""
    target_dir = workspace / "target"
    target_dir.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, CARGO_TARGET_DIR=str(target_dir), CARGO_TERM_COLOR="never")
    with tempfile.TemporaryDirectory(dir=workspace) as tmp:
        crate = Path(tmp)
        (crate / "src").mkdir()
        (crate / "Cargo.toml").write_text(
            '[package]\nname = "humaneval_rust_eval"\nversion = "0.1.0"\nedition = "2021"\n',
            encoding="utf-8",
        )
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
    out = f"{proc.stdout}\n{proc.stderr}"
    matches = _TEST_RESULT_RE.findall(out)
    if not matches:
        return False, 0, 0, out[-800:].strip()
    passed = sum(int(p) for p, _ in matches)
    failed = sum(int(f) for _, f in matches)
    return True, passed, failed, "" if failed == 0 else out[-800:].strip()


def evaluate(args: argparse.Namespace) -> None:
    """Run HumanEval-Rust evaluation and write JSON + Markdown reports."""
    ds = load_dataset("diversoailab/humaneval-rust", split="train")
    if args.limit > 0:
        ds = ds.select(range(min(args.limit, len(ds))))

    workspace = Path(args.workspace).resolve()
    workspace.mkdir(parents=True, exist_ok=True)
    results_dir = Path(args.out_dir).resolve()
    results_dir.mkdir(parents=True, exist_ok=True)

    results: list[TaskResult] = []
    for idx, row in enumerate(ds, start=1):
        task_id = str(row["task_id"])
        prompt = f"{row['prompt']}\n{row['declaration']}"
        t0 = time.perf_counter()
        raw = generate_completion(
            args.backend,
            args.base_url,
            args.model,
            prompt,
            args.num_ctx,
            args.max_tokens,
            args.gen_timeout,
        )
        gen_s = round(time.perf_counter() - t0, 2)
        code = extract_rust(raw)
        full_src = assemble_source(str(row["declaration"]), code, str(row["test"]))
        compiled, t_pass, t_fail, err = run_cargo_test(full_src, workspace, args.test_timeout)
        ok = compiled and t_fail == 0 and t_pass > 0
        results.append(TaskResult(task_id, ok, compiled, t_pass, t_fail, gen_s, err))
        status = "PASS" if ok else ("FAIL:unit" if compiled else "FAIL:compile")
        print(f"[{idx:03d}/{len(ds):03d}] {task_id} ... {status} ({t_pass}P/{t_fail}F) gen={gen_s}s")

    total = len(results)
    passed_cnt = sum(1 for r in results if r.passed)
    compiled_cnt = sum(1 for r in results if r.compiled)
    summary = {
        "tag": args.tag,
        "model": args.model,
        "timestamp_utc": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "total": total,
        "passed": passed_cnt,
        "compiled": compiled_cnt,
        "pass_at_1": round(passed_cnt / total, 4) if total else 0.0,
        "compile_rate": round(compiled_cnt / total, 4) if total else 0.0,
        "results": [asdict(r) for r in results],
    }

    safe_tag = re.sub(r"[^A-Za-z0-9_.-]+", "_", args.tag)
    json_path = results_dir / f"humaneval_rust_{safe_tag}.json"
    md_path = results_dir / f"humaneval_rust_{safe_tag}.md"
    json_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    lines = [
        f"# HumanEval-Rust Report — `{args.tag}` (`{args.model}`)",
        "",
        f"- **pass@1:** **{passed_cnt}/{total}** ({summary['pass_at_1'] * 100:.1f}%)",
        f"- **Compile rate:** **{compiled_cnt}/{total}** ({summary['compile_rate'] * 100:.1f}%)",
        "",
        "| Task | Status | Tests (P/F) | Gen (s) |",
        "|---|---|---:|---:|",
    ]
    for r in results:
        st = "PASS" if r.passed else ("unit_fail" if r.compiled else "compile_fail")
        lines.append(f"| `{r.task_id}` | {st} | {r.tests_passed}/{r.tests_failed} | {r.gen_seconds} |")
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\nSUMMARY: pass@1 = {passed_cnt}/{total} ({summary['pass_at_1']*100:.1f}%) | compile = {compiled_cnt}/{total}")
    print(f"Saved: {md_path}")


def main() -> None:
    """CLI entry point."""
    parser = argparse.ArgumentParser(description="Evaluate a model on diversoailab/humaneval-rust")
    parser.add_argument("--backend", choices=["openai", "ollama"], default="openai")
    parser.add_argument("--base-url", default="http://127.0.0.1:18080")
    parser.add_argument("--model", required=True)
    parser.add_argument("--tag", required=True)
    parser.add_argument("--limit", type=int, default=0, help="0 = all tasks")
    parser.add_argument("--num-ctx", type=int, default=4096)
    parser.add_argument("--max-tokens", type=int, default=1024)
    parser.add_argument("--gen-timeout", type=float, default=180.0)
    parser.add_argument("--test-timeout", type=float, default=20.0)
    parser.add_argument("--workspace", default="eval/.cargo_work")
    parser.add_argument("--out-dir", default="eval/results")
    evaluate(parser.parse_args())


if __name__ == "__main__":
    main()
