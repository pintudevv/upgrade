"""Sandboxed verification and held-out overlap/dedup utilities for Rust pool v1."""

from __future__ import annotations

import os
import re
import subprocess
import tempfile
from collections.abc import Callable
from dataclasses import asdict, dataclass
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any

ALLOWED_DEPS: dict[str, str] = {
    "rand": "0.8",
    "regex": "1",
    "md5": "0.7",
}

_TEST_RESULT_RE = re.compile(r"test result: (?:ok|FAILED)\. (\d+) passed; (\d+) failed;")
_FN_NAME_RE = re.compile(r"\b(?:pub\s+)?(?:async\s+)?fn\s+([A-Za-z_][A-Za-z0-9_]*)\s*(?:<[^>]*>)?\s*\(")
_WS_RE = re.compile(r"\s+")
_COMMENT_RE = re.compile(r"//[^\n]*|/\*.*?\*/", re.DOTALL)


@dataclass(frozen=True)
class OverlapMatch:
    """Recorded similarity match between a candidate problem and a held-out task."""

    candidate_id: str
    held_out_source: str
    held_out_id: str
    fn_name_match: bool
    prompt_sim: float
    sig_sim: float
    code_sim: float
    max_score: float


def normalize_text(text: str) -> str:
    """Lowercase and collapse whitespace for prompt/signature comparison."""
    return _WS_RE.sub(" ", text.lower()).strip()


def normalize_code(code: str) -> str:
    """Strip comments and normalize whitespace for code similarity comparison."""
    no_comments = _COMMENT_RE.sub(" ", code)
    return _WS_RE.sub(" ", no_comments.lower()).strip()


def extract_fn_names(code: str) -> set[str]:
    """Extract function names defined in a Rust snippet or declaration."""
    ignored = {"main", "new", "default", "from", "into", "fmt", "clone", "eq"}
    return {m.group(1).lower() for m in _FN_NAME_RE.finditer(code) if m.group(1).lower() not in ignored}


def sim_ratio(a: str, b: str) -> float:
    """Return SequenceMatcher similarity ratio in [0.0, 1.0]."""
    if not a or not b:
        return 0.0
    return round(float(SequenceMatcher(None, a, b).ratio()), 4)


def check_held_out_overlap(
    candidate: dict[str, Any],
    held_out_items: list[dict[str, Any]],
    drop_threshold: float = 0.80,
    borderline_threshold: float = 0.55,
) -> tuple[bool, list[OverlapMatch]]:
    """Check one candidate against held-out HumanEval-Rust and rust10 tasks.

    Returns (is_duplicate, borderline_or_duplicate_matches).
    """
    c_id = str(candidate["id"])
    c_prompt = normalize_text(str(candidate.get("prompt", "")))
    c_sig = normalize_text(str(candidate.get("declaration", "")))
    c_code = normalize_code(str(candidate.get("reference_solution", "")))
    c_fns = extract_fn_names(str(candidate.get("declaration", "")) + "\n" + str(candidate.get("reference_solution", "")))

    matches: list[OverlapMatch] = []
    is_dup = False
    for ho in held_out_items:
        ho_prompt = normalize_text(str(ho.get("prompt", "")))
        ho_sig = normalize_text(str(ho.get("declaration", "")))
        ho_code = normalize_code(str(ho.get("solution", "")))
        ho_fns = extract_fn_names(str(ho.get("declaration", "")) + "\n" + str(ho.get("solution", "")))

        fn_match = bool(c_fns and ho_fns and (c_fns & ho_fns))
        p_sim = sim_ratio(c_prompt, ho_prompt)
        s_sim = sim_ratio(c_sig, ho_sig)
        cd_sim = sim_ratio(c_code, ho_code) if c_code and ho_code else 0.0
        max_sc = max(p_sim, s_sim, cd_sim)

        if max_sc >= drop_threshold or (fn_match and max(p_sim, s_sim) >= 0.45):
            is_dup = True
            matches.append(
                OverlapMatch(c_id, str(ho["source"]), str(ho["id"]), fn_match, p_sim, s_sim, cd_sim, max_sc)
            )
        elif max_sc >= borderline_threshold or fn_match:
            matches.append(
                OverlapMatch(c_id, str(ho["source"]), str(ho["id"]), fn_match, p_sim, s_sim, cd_sim, max_sc)
            )
    return is_dup, matches


def dedup_pool(
    candidates: list[dict[str, Any]],
    held_out_items: list[dict[str, Any]],
    drop_threshold: float = 0.80,
    borderline_threshold: float = 0.55,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], int, int]:
    """Remove held-out overlaps and intra-pool duplicates.

    Returns (clean_pool, borderline_records, dropped_held_out_count, dropped_internal_count).
    """
    clean: list[dict[str, Any]] = []
    seen_sigs: list[str] = []
    seen_prompts: list[str] = []
    borderline: list[dict[str, Any]] = []
    dropped_ho = 0
    dropped_internal = 0

    for cand in candidates:
        is_dup, matches = check_held_out_overlap(cand, held_out_items, drop_threshold, borderline_threshold)
        if matches:
            for m in matches:
                borderline.append({**asdict(m), "dropped": is_dup})
        if is_dup:
            dropped_ho += 1
            continue

        norm_p = normalize_text(str(cand.get("prompt", "")))
        norm_s = normalize_text(str(cand.get("declaration", "")))
        dup_internal = False
        for sp, ss in zip(seen_prompts, seen_sigs):
            if (norm_p and sp and sim_ratio(norm_p, sp) >= 0.88) or (
                norm_s and ss and len(norm_s) > 25 and sim_ratio(norm_s, ss) >= 0.92
            ):
                dup_internal = True
                break
        if dup_internal:
            dropped_internal += 1
            continue

        seen_prompts.append(norm_p)
        seen_sigs.append(norm_s)
        clean.append(cand)

    return clean, borderline, dropped_ho, dropped_internal


def make_cargo_toml(dependencies: dict[str, str], edition: str = "2021") -> tuple[str | None, str]:
    """Build a Cargo.toml string if all dependencies are within ALLOWED_DEPS."""
    for dep in dependencies:
        if dep not in ALLOWED_DEPS:
            return None, f"disallowed_dependency:{dep}"
    deps_block = "\n".join(f'{k} = "{ALLOWED_DEPS[k]}"' for k in sorted(dependencies))
    toml = (
        '[package]\nname = "rust_pool_candidate"\nversion = "0.1.0"\n'
        f'edition = "{edition}"\n'
    )
    if deps_block:
        toml += f"\n[dependencies]\n{deps_block}\n"
    return toml, ""


def _posix_limit_fn(max_memory_mb: int) -> Callable[[], None] | None:
    if os.name != "posix" or max_memory_mb <= 0:
        return None
    import resource

    limit_bytes = max_memory_mb * 1024 * 1024

    def _set_limits() -> None:
        resource.setrlimit(resource.RLIMIT_AS, (limit_bytes, limit_bytes))  # type: ignore[attr-defined]

    return _set_limits


def run_sandbox_cargo_test(
    lib_src: str,
    tests_src: str,
    cargo_toml: str,
    workspace: Path,
    timeout_s: float = 60.0,
    max_memory_mb: int = 2048,
    use_integration_test: bool = False,
    worker_id: int = 0,
) -> tuple[bool, int, int, str]:
    """Compile and run tests in a sandboxed temp Cargo crate with timeout & memory limit."""
    target_dir = workspace / f"target-{worker_id}"
    target_dir.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, CARGO_TARGET_DIR=str(target_dir), CARGO_TERM_COLOR="never")
    preexec = _posix_limit_fn(max_memory_mb)

    with tempfile.TemporaryDirectory(dir=workspace) as tmp:
        crate = Path(tmp)
        (crate / "src").mkdir()
        (crate / "Cargo.toml").write_text(cargo_toml, encoding="utf-8")
        if use_integration_test:
            (crate / "tests").mkdir()
            (crate / "src" / "lib.rs").write_text(lib_src, encoding="utf-8")
            (crate / "tests" / "eval_tests.rs").write_text(tests_src, encoding="utf-8")
        else:
            (crate / "src" / "lib.rs").write_text(f"{lib_src}\n\n{tests_src}\n", encoding="utf-8")
        try:
            proc = subprocess.run(
                ["cargo", "test", "--offline", "--quiet", "--", "--include-ignored"],
                cwd=str(crate),
                env=env,
                capture_output=True,
                text=True,
                timeout=timeout_s,
                check=False,
                preexec_fn=preexec,
            )
        except subprocess.TimeoutExpired:
            return False, 0, 0, "TIMEOUT"

    out = f"{proc.stdout}\n{proc.stderr}".strip()
    matches = _TEST_RESULT_RE.findall(out)
    if not matches:
        return False, 0, 0, out[-1200:]
    passed = sum(int(p) for p, _ in matches)
    failed = sum(int(f) for _, f in matches)
    return True, passed, failed, "" if failed == 0 else out[-1200:]
