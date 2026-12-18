"""Build the cargo-verified Rust SFT training dataset (human code only).

Reads the 86 verified practice exercises from `data/rust_train_pool.jsonl`
(plus any active Exercism concept exercises that pass the same real-cargo
positive + negative checks) and pairs each prompt with its human-written,
MIT-licensed reference solution (`.meta/example.rs` / `.meta/exemplar.rs`).

Zero Gemini/Claude outputs and zero eval tasks from `tasks/rust_tasks.py`.
"""

from __future__ import annotations

import json
import sys
import tomllib
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from data_prep.build_rust_pool import (
    RAW_DIR,
    WORK_ROOT,
    Candidate,
    _has_external_deps,
    build_prompt,
    run_cargo,
)
from tasks.rust_tasks import RUST_TASKS

POOL_PATH = ROOT_DIR / "data" / "rust_train_pool.jsonl"
CONCEPT_DIR = RAW_DIR / "exercises" / "concept"
OUT_SFT = ROOT_DIR / "data" / "rust_sft_train.jsonl"
OUT_SFT_MANIFEST = ROOT_DIR / "data" / "rust_sft_manifest.json"

SYSTEM_PROMPT = (
    "You are an expert software engineer. Solve the task accurately following every type signature "
    "and behavioral rule in the prompt. Output ONLY a single markdown fenced code block containing "
    "the complete solution file, with no prose before or after."
)


def _format_record(
    record_id: str,
    slug: str,
    kind: str,
    difficulty: int,
    num_tests: int,
    prompt: str,
    solution_code: str,
) -> dict[str, Any]:
    assistant_content = f"```rust\n{solution_code.strip()}\n```"
    total_chars = len(SYSTEM_PROMPT) + len(prompt) + len(assistant_content)
    return {
        "id": record_id,
        "slug": slug,
        "kind": kind,
        "difficulty": difficulty,
        "num_tests": num_tests,
        "approx_tokens": max(1, total_chars // 3),
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
            {"role": "assistant", "content": assistant_content},
        ],
    }


def _collect_verified_concept_records() -> list[dict[str, Any]]:
    if not CONCEPT_DIR.is_dir():
        return []

    config = json.loads((RAW_DIR / "config.json").read_text(encoding="utf-8"))
    target_dir = WORK_ROOT / "target-concept"
    WORK_ROOT.mkdir(parents=True, exist_ok=True)
    records: list[dict[str, Any]] = []

    for ex in config["exercises"].get("concept", []):
        slug = str(ex["slug"])
        if ex.get("status") != "active":
            continue
        ex_dir = CONCEPT_DIR / slug
        exemplar_path = ex_dir / ".meta" / "exemplar.rs"
        if not ex_dir.is_dir() or not exemplar_path.is_file():
            continue

        cargo = tomllib.loads((ex_dir / "Cargo.toml").read_text(encoding="utf-8"))
        if _has_external_deps(cargo):
            continue

        src_files = [p for p in (ex_dir / "src").rglob("*") if p.is_file()]
        test_files = [p for p in (ex_dir / "tests").iterdir() if p.is_file()]
        if len(src_files) != 1 or len(test_files) != 1:
            continue

        package = cargo["package"]
        cand = Candidate(
            slug=slug,
            difficulty=int(ex.get("difficulty", 1)),
            crate_name=str(package["name"]),
            edition=str(package.get("edition", "2021")),
            exercise_dir=ex_dir,
        )
        exemplar = exemplar_path.read_text(encoding="utf-8")
        stub = (ex_dir / "src" / "lib.rs").read_text(encoding="utf-8")

        ref_run = run_cargo(cand, exemplar, target_dir)
        stub_run = run_cargo(cand, stub, target_dir)

        ref_ok = ref_run.compiled and ref_run.failed == 0 and ref_run.passed > 0
        stub_rejected = (not stub_run.compiled) or stub_run.failed > 0 or stub_run.timed_out
        if not ref_ok or not stub_rejected:
            print(f"[SKIP concept] {slug}: ref_ok={ref_ok} stub_rejected={stub_rejected}")
            continue

        records.append(
            _format_record(
                record_id=f"exercism-rust-concept/{slug}",
                slug=slug,
                kind="concept",
                difficulty=cand.difficulty,
                num_tests=ref_run.passed,
                prompt=build_prompt(cand, stub),
                solution_code=exemplar,
            )
        )
        print(f"[OK concept] {slug:28s} tests={ref_run.passed}")
    return records


def main() -> int:
    if not POOL_PATH.is_file():
        print(f"Missing {POOL_PATH}. Run data_prep/build_rust_pool.py first.")
        return 1

    eval_ids = {t.task_id for t in RUST_TASKS}
    pool_rows = [
        json.loads(line)
        for line in POOL_PATH.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]

    records: list[dict[str, Any]] = []
    for row in pool_rows:
        if not row.get("verified"):
            continue
        slug = str(row["slug"])
        if slug in eval_ids:
            raise RuntimeError(f"Eval contamination detected: {slug}")
        example_path = RAW_DIR / "exercises" / "practice" / slug / ".meta" / "example.rs"
        solution_code = example_path.read_text(encoding="utf-8")
        records.append(
            _format_record(
                record_id=str(row["id"]),
                slug=slug,
                kind="practice",
                difficulty=int(row["difficulty"]),
                num_tests=int(row["num_tests"]),
                prompt=str(row["prompt"]),
                solution_code=solution_code,
            )
        )

    concept_records = _collect_verified_concept_records()
    records.extend(concept_records)

    with OUT_SFT.open("w", encoding="utf-8") as fh:
        for rec in records:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")

    approx_tokens = [int(r["approx_tokens"]) for r in records]
    manifest = {
        "source": "https://github.com/exercism/rust",
        "license": "MIT",
        "total_examples": len(records),
        "practice_examples": len(records) - len(concept_records),
        "concept_examples": len(concept_records),
        "max_approx_tokens": max(approx_tokens) if approx_tokens else 0,
        "avg_approx_tokens": round(sum(approx_tokens) / len(approx_tokens), 1)
        if approx_tokens
        else 0.0,
        "over_4096_approx_tokens": sum(1 for t in approx_tokens if t > 4096),
        "eval_overlap_checked": True,
        "synthetic_llm_data": False,
    }
    OUT_SFT_MANIFEST.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    print("\n=== SFT DATASET SUMMARY ===")
    for k, v in manifest.items():
        print(f"  {k}: {v}")
    print(f"  Output: {OUT_SFT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
