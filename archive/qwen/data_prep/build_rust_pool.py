"""Build the Rust RL practice-problem pool from the Exercism Rust track (MIT).

For every eligible exercise this script:
1. Builds a prompt from the human-written instructions + the function stub.
2. Verifies the hidden tests with REAL cargo:
   - positive check: the human-written reference solution (.meta/example.rs)
     must pass ALL tests (including #[ignore]d ones),
   - negative check: the untouched `todo!()` stub must NOT pass,
     proving the tests actually check behaviour.
3. Writes only verified problems to data/rust_train_pool.jsonl.

The reference solutions are used ONLY to prove the tests are valid. They are
not written into the pool; RL trains on the model's own attempts.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import tomllib
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT_DIR / "data" / "raw" / "exercism-rust"
PRACTICE_DIR = RAW_DIR / "exercises" / "practice"
OUT_POOL = ROOT_DIR / "data" / "rust_train_pool.jsonl"
OUT_MANIFEST = ROOT_DIR / "data" / "rust_train_pool_manifest.json"
WORK_ROOT = ROOT_DIR / "data" / ".work"

WORKERS = 6
TEST_TIMEOUT_SEC = 240
_RESULT_RE = re.compile(r"test result: (?:ok|FAILED)\. (\d+) passed; (\d+) failed;")

PROMPT_RULES = (
    "Constraints:\n"
    "- Use ONLY the Rust standard library (`std`). Do NOT import external crates.\n"
    "- Write the complete contents of `src/lib.rs` (Rust {edition} edition), keeping every "
    "public item from the stub with the same signatures.\n"
    "- Do NOT include a `main` function or any tests.\n"
    "- Return ONLY a single ```rust ... ``` code block."
)


@dataclass(frozen=True)
class Candidate:
    slug: str
    difficulty: int
    crate_name: str
    edition: str
    exercise_dir: Path


@dataclass(frozen=True)
class CargoRun:
    compiled: bool
    passed: int
    failed: int
    timed_out: bool
    tail: str


@dataclass(frozen=True)
class PoolEntry:
    id: str
    slug: str
    difficulty: int
    source: str
    license: str
    source_commit: str
    crate_name: str
    edition: str
    cargo_toml: str
    prompt: str
    stub: str
    tests_filename: str
    tests: str
    num_tests: int
    reference_passed: int
    verified: bool


def _has_external_deps(cargo: dict[str, Any]) -> bool:
    for section in ("dependencies", "dev-dependencies", "build-dependencies"):
        table = cargo.get(section)
        if isinstance(table, dict) and table:
            return True
    return False


def collect_candidates() -> tuple[list[Candidate], dict[str, str]]:
    config = json.loads((RAW_DIR / "config.json").read_text(encoding="utf-8"))
    excluded: dict[str, str] = {}
    candidates: list[Candidate] = []

    for ex in config["exercises"]["practice"]:
        slug = str(ex["slug"])
        exercise_dir = PRACTICE_DIR / slug
        if ex.get("status") == "deprecated":
            excluded[slug] = "deprecated"
            continue
        if not exercise_dir.is_dir():
            excluded[slug] = "missing directory"
            continue

        cargo = tomllib.loads((exercise_dir / "Cargo.toml").read_text(encoding="utf-8"))
        if _has_external_deps(cargo):
            excluded[slug] = "needs external crates"
            continue

        src_files = [p for p in (exercise_dir / "src").rglob("*") if p.is_file()]
        test_files = [p for p in (exercise_dir / "tests").iterdir() if p.is_file()]
        if len(src_files) != 1 or len(test_files) != 1:
            excluded[slug] = f"multi-file (src={len(src_files)}, tests={len(test_files)})"
            continue
        if not (exercise_dir / ".meta" / "example.rs").is_file():
            excluded[slug] = "no reference solution"
            continue

        package = cargo["package"]
        candidates.append(
            Candidate(
                slug=slug,
                difficulty=int(ex.get("difficulty", 0)),
                crate_name=str(package["name"]),
                edition=str(package.get("edition", "2021")),
                exercise_dir=exercise_dir,
            )
        )
    return candidates, excluded


def build_prompt(candidate: Candidate, stub: str) -> str:
    docs = candidate.exercise_dir / ".docs"
    parts = [(docs / "instructions.md").read_text(encoding="utf-8").strip()]
    append = docs / "instructions.append.md"
    if append.is_file():
        parts.append(append.read_text(encoding="utf-8").strip())
    instructions = "\n\n".join(parts)
    return (
        "Solve the following Rust exercise.\n\n"
        f"{instructions}\n\n"
        "Starting stub (`src/lib.rs`):\n"
        f"```rust\n{stub.strip()}\n```\n\n"
        + PROMPT_RULES.format(edition=candidate.edition)
    )


def run_cargo(candidate: Candidate, lib_rs: str, target_dir: Path) -> CargoRun:
    with tempfile.TemporaryDirectory(dir=WORK_ROOT) as tmp:
        crate = Path(tmp) / candidate.slug
        crate.mkdir()
        shutil.copy2(candidate.exercise_dir / "Cargo.toml", crate / "Cargo.toml")
        shutil.copytree(candidate.exercise_dir / "tests", crate / "tests")
        (crate / "src").mkdir()
        (crate / "src" / "lib.rs").write_text(lib_rs, encoding="utf-8")

        env = dict(os.environ, CARGO_TARGET_DIR=str(target_dir), CARGO_TERM_COLOR="never")
        try:
            proc = subprocess.run(
                ["cargo", "test", "--offline", "--quiet", "--", "--include-ignored"],
                cwd=str(crate),
                env=env,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=TEST_TIMEOUT_SEC,
                check=False,
            )
        except subprocess.TimeoutExpired:
            return CargoRun(compiled=True, passed=0, failed=0, timed_out=True, tail="timeout")

    output = f"{proc.stdout}\n{proc.stderr}"
    results = _RESULT_RE.findall(output)
    passed = sum(int(p) for p, _ in results)
    failed = sum(int(f) for _, f in results)
    return CargoRun(
        compiled=bool(results),
        passed=passed,
        failed=failed,
        timed_out=False,
        tail=output[-1200:],
    )


def verify_candidate(candidate: Candidate, worker_id: int) -> tuple[Candidate, CargoRun, CargoRun]:
    target_dir = WORK_ROOT / f"target-{worker_id}"
    reference = (candidate.exercise_dir / ".meta" / "example.rs").read_text(encoding="utf-8")
    stub = (candidate.exercise_dir / "src" / "lib.rs").read_text(encoding="utf-8")
    ref_run = run_cargo(candidate, reference, target_dir)
    stub_run = run_cargo(candidate, stub, target_dir)
    return candidate, ref_run, stub_run


def main() -> int:
    if not PRACTICE_DIR.is_dir():
        print(f"Missing {PRACTICE_DIR}. Clone https://github.com/exercism/rust first.")
        return 1

    commit = subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=str(RAW_DIR),
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()

    WORK_ROOT.mkdir(parents=True, exist_ok=True)
    candidates, excluded = collect_candidates()
    print(f"Eligible: {len(candidates)} | Excluded up front: {len(excluded)}", flush=True)

    t0 = time.perf_counter()
    jobs: list[tuple[Candidate, int]] = [(c, i % WORKERS) for i, c in enumerate(candidates)]
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        outcomes = list(pool.map(lambda job: verify_candidate(job[0], job[1]), jobs))

    entries: list[PoolEntry] = []
    rejected: dict[str, str] = {}
    for candidate, ref_run, stub_run in sorted(outcomes, key=lambda o: o[0].slug):
        ref_ok = ref_run.compiled and ref_run.failed == 0 and ref_run.passed > 0
        stub_rejected = (not stub_run.compiled) or stub_run.failed > 0 or stub_run.timed_out
        if not ref_ok:
            reason = "reference timed out" if ref_run.timed_out else "reference failed tests"
            rejected[candidate.slug] = reason
            print(f"[REJECT] {candidate.slug}: {reason}\n{ref_run.tail[-400:]}", flush=True)
            continue
        if not stub_rejected:
            rejected[candidate.slug] = "stub passes tests (tests check nothing)"
            print(f"[REJECT] {candidate.slug}: stub passed", flush=True)
            continue

        stub = (candidate.exercise_dir / "src" / "lib.rs").read_text(encoding="utf-8")
        test_file = next((candidate.exercise_dir / "tests").iterdir())
        tests_src = test_file.read_text(encoding="utf-8")
        entries.append(
            PoolEntry(
                id=f"exercism-rust/{candidate.slug}",
                slug=candidate.slug,
                difficulty=candidate.difficulty,
                source="https://github.com/exercism/rust",
                license="MIT",
                source_commit=commit,
                crate_name=candidate.crate_name,
                edition=candidate.edition,
                cargo_toml=(candidate.exercise_dir / "Cargo.toml").read_text(encoding="utf-8"),
                prompt=build_prompt(candidate, stub),
                stub=stub,
                tests_filename=test_file.name,
                tests=tests_src,
                num_tests=ref_run.passed,
                reference_passed=ref_run.passed,
                verified=True,
            )
        )
        print(
            f"[OK] {candidate.slug:32s} diff={candidate.difficulty:<2d} "
            f"tests={ref_run.passed:<3d} stub_rejected=yes",
            flush=True,
        )

    with OUT_POOL.open("w", encoding="utf-8") as fh:
        for entry in entries:
            fh.write(json.dumps(asdict(entry), ensure_ascii=False) + "\n")

    by_difficulty: dict[str, int] = {}
    for entry in entries:
        key = str(entry.difficulty)
        by_difficulty[key] = by_difficulty.get(key, 0) + 1

    manifest = {
        "_notice": "TRAINING POOL. Must never include eval tasks from tasks/*.py.",
        "source": "https://github.com/exercism/rust",
        "license": "MIT",
        "source_commit": commit,
        "verified_count": len(entries),
        "total_tests": sum(e.num_tests for e in entries),
        "by_difficulty": dict(sorted(by_difficulty.items(), key=lambda kv: int(kv[0]))),
        "excluded_up_front": excluded,
        "rejected_by_verification": rejected,
        "elapsed_seconds": round(time.perf_counter() - t0, 1),
    }
    OUT_MANIFEST.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    print("\n=== POOL SUMMARY ===")
    print(f"Verified problems : {len(entries)}")
    print(f"Total hidden tests: {manifest['total_tests']}")
    print(f"By difficulty     : {manifest['by_difficulty']}")
    print(f"Excluded up front : {len(excluded)}")
    print(f"Rejected by cargo : {len(rejected)} {rejected}")
    print(f"Elapsed           : {manifest['elapsed_seconds']}s")
    print(f"Pool              : {OUT_POOL}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
