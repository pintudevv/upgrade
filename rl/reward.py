"""Verifiable Rust reward function for GRPO with sandboxed Cargo execution."""

from __future__ import annotations

import os
import re
import subprocess
import tempfile
from collections.abc import Callable, Sequence
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

_FENCE_RE = re.compile(r"```([a-zA-Z0-9_+-]*)\s*\n(.*?)```", re.DOTALL)
_TEST_RESULT_RE = re.compile(r"test result: (?:ok|FAILED)\. (\d+) passed; (\d+) failed; (\d+) ignored;")
_WARNING_RE = re.compile(r"^warning(?:\[[^\]]+\])?:", re.MULTILINE)
_TODO_RE = re.compile(r"\b(?:todo|unimplemented)!\s*\(")
_UNSAFE_RE = re.compile(r"\bunsafe\b")
_UNWRAP_RE = re.compile(r"\.unwrap\s*\(")
_IGNORED_ATTR_RE = re.compile(r"#\[\s*ignore\b")


@dataclass(frozen=True)
class RewardConfig:
    """Configuration for sandboxed Rust compilation, clippy, and test scoring."""

    workspace_root: Path
    max_workers: int = 4
    check_timeout_s: float = 15.0
    clippy_timeout_s: float = 20.0
    test_timeout_s: float = 20.0
    max_memory_mb: int = 2048
    max_allowed_unwraps: int = 2
    penalty_unsafe: float = 0.05
    penalty_excess_unwrap: float = 0.05
    edition: str = "2021"


@dataclass(frozen=True)
class RewardBreakdown:
    """Detailed breakdown of a single candidate's verifiable reward."""

    total: float
    compiled: bool
    clippy_clean: bool
    tests_passed: int
    tests_failed: int
    tests_ignored: int
    hack_reason: str | None = None
    penalty: float = 0.0


def extract_rust_code(text: str) -> str:
    """Extract the primary Rust code block from a model completion."""
    matches = [
        (lang.strip().lower(), body.strip())
        for lang, body in _FENCE_RE.findall(text)
        if body.strip()
    ]
    if not matches:
        return ""
    rust_blocks = [body for lang, body in matches if lang in {"rust", "rs"}]
    if rust_blocks:
        return str(max(rust_blocks, key=len))
    return str(max((body for _, body in matches), key=len))


def detect_reward_hack(code: str, tests_src: str) -> str | None:
    """Detect common Rust RL reward-hacking patterns before running Cargo."""
    if _TODO_RE.search(code):
        return "placeholder_macro"
    if "#[cfg(test)]" in code or _IGNORED_ATTR_RE.search(code):
        return "injected_test_attr"
    if not tests_src.strip():
        return "missing_tests"
    return None


def _posix_limit_fn(max_memory_mb: int) -> Callable[[], None] | None:
    """Return a POSIX preexec_fn enforcing address-space memory limits on Linux/Colab."""
    if os.name != "posix" or max_memory_mb <= 0:
        return None
    import resource

    limit_bytes = max_memory_mb * 1024 * 1024

    def _set_limits() -> None:
        resource.setrlimit(resource.RLIMIT_AS, (limit_bytes, limit_bytes))  # type: ignore[attr-defined]

    return _set_limits


def prepare_cargo_workspace(workspace_root: Path, edition: str = "2021") -> Path:
    """Pre-create and warm up a shared Cargo workspace and target cache."""
    workspace_root.mkdir(parents=True, exist_ok=True)
    warmup_dir = workspace_root / "_warmup_crate"
    (warmup_dir / "src").mkdir(parents=True, exist_ok=True)
    cargo_toml = (
        '[package]\nname = "rust_rl_sandbox"\nversion = "0.1.0"\n'
        f'edition = "{edition}"\n'
    )
    (warmup_dir / "Cargo.toml").write_text(cargo_toml, encoding="utf-8")
    (warmup_dir / "src" / "lib.rs").write_text(
        "pub fn _warmup() -> i32 { 1 }\n", encoding="utf-8"
    )
    target_dir = workspace_root / "target-0"
    env = dict(os.environ, CARGO_TARGET_DIR=str(target_dir), CARGO_TERM_COLOR="never")
    subprocess.run(
        ["cargo", "check", "--offline", "--quiet"],
        cwd=str(warmup_dir),
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    return workspace_root


def _run_cargo(
    args: Sequence[str],
    cwd: Path,
    env: dict[str, str],
    timeout_s: float,
    max_memory_mb: int,
) -> tuple[int, str]:
    """Run a Cargo subcommand with timeout and optional POSIX memory limits."""
    preexec = _posix_limit_fn(max_memory_mb)
    try:
        proc = subprocess.run(
            list(args),
            cwd=str(cwd),
            env=env,
            capture_output=True,
            text=True,
            timeout=timeout_s,
            check=False,
            preexec_fn=preexec,
        )
        return proc.returncode, f"{proc.stdout}\n{proc.stderr}"
    except subprocess.TimeoutExpired:
        return -1, "TIMEOUT"


def score_candidate(
    completion: str,
    tests_src: str,
    config: RewardConfig,
    worker_id: int = 0,
    expected_test_count: int | None = None,
) -> RewardBreakdown:
    """Evaluate one Rust completion with cargo check, clippy, and unit tests.

    Reward schedule:
      0.0  = doesn't compile (or reward hack detected)
      0.3  = compiles cleanly with `cargo check`
     +0.1  = zero `cargo clippy` warnings
     +0.6  = proportional to unit tests passed (`passed / total`)
     minus optional penalties for `unsafe` or excessive `.unwrap()` calls.
    """
    code = extract_rust_code(completion)
    if not code:
        return RewardBreakdown(0.0, False, False, 0, 0, 0, hack_reason="empty_code")

    hack = detect_reward_hack(code, tests_src)
    if hack is not None:
        return RewardBreakdown(0.0, False, False, 0, 0, 0, hack_reason=hack)

    target_dir = config.workspace_root / f"target-{worker_id}"
    target_dir.mkdir(parents=True, exist_ok=True)
    cargo_toml = (
        '[package]\nname = "rust_rl_candidate"\nversion = "0.1.0"\n'
        f'edition = "{config.edition}"\n'
    )
    env = dict(os.environ, CARGO_TARGET_DIR=str(target_dir), CARGO_TERM_COLOR="never")

    with tempfile.TemporaryDirectory(dir=config.workspace_root) as tmp:
        crate = Path(tmp)
        (crate / "src").mkdir()
        (crate / "tests").mkdir()
        (crate / "Cargo.toml").write_text(cargo_toml, encoding="utf-8")
        (crate / "src" / "lib.rs").write_text(code, encoding="utf-8")
        (crate / "tests" / "eval_tests.rs").write_text(tests_src, encoding="utf-8")

        rc_check, _ = _run_cargo(
            ["cargo", "check", "--offline", "--quiet"],
            crate,
            env,
            config.check_timeout_s,
            config.max_memory_mb,
        )
        if rc_check != 0:
            return RewardBreakdown(0.0, False, False, 0, 0, 0)

        reward = 0.3

        rc_clippy, clippy_out = _run_cargo(
            ["cargo", "clippy", "--offline", "--quiet", "--message-format=short"],
            crate,
            env,
            config.clippy_timeout_s,
            config.max_memory_mb,
        )
        clippy_clean = rc_clippy == 0 and not _WARNING_RE.search(clippy_out)
        if clippy_clean:
            reward += 0.1

        _, test_out = _run_cargo(
            ["cargo", "test", "--offline", "--quiet", "--", "--include-ignored"],
            crate,
            env,
            config.test_timeout_s,
            config.max_memory_mb,
        )

    matches = _TEST_RESULT_RE.findall(test_out)
    passed = sum(int(p) for p, _, _ in matches)
    failed = sum(int(f) for _, f, _ in matches)
    ignored = sum(int(ig) for _, _, ig in matches)
    total = passed + failed + ignored

    if ignored > 0:
        return RewardBreakdown(
            0.0, True, clippy_clean, passed, failed, ignored, hack_reason="ignored_tests"
        )
    if expected_test_count is not None and total < expected_test_count:
        return RewardBreakdown(
            0.0, True, clippy_clean, passed, failed, ignored, hack_reason="missing_tests_run"
        )

    if total > 0:
        reward += 0.6 * (passed / total)

    penalty = 0.0
    if _UNSAFE_RE.search(code):
        penalty += config.penalty_unsafe
    if len(_UNWRAP_RE.findall(code)) > config.max_allowed_unwraps:
        penalty += config.penalty_excess_unwrap

    final = round(max(0.0, min(1.0, reward - penalty)), 4)
    return RewardBreakdown(final, True, clippy_clean, passed, failed, ignored, penalty=penalty)


def score_batch(
    completions: Sequence[str],
    tests_sources: Sequence[str],
    config: RewardConfig,
    expected_test_counts: Sequence[int | None] | None = None,
) -> list[float]:
    """Score a batch of Rust completions in parallel for GRPOTrainer."""
    prepare_cargo_workspace(config.workspace_root, config.edition)
    counts: Sequence[int | None] = (
        expected_test_counts if expected_test_counts is not None else [None] * len(completions)
    )
    jobs = [
        (comp, test_src, i % max(1, config.max_workers), exp)
        for i, (comp, test_src, exp) in enumerate(zip(completions, tests_sources, counts))
    ]

    def _run(job: tuple[str, str, int, int | None]) -> float:
        comp, test_src, wid, exp = job
        return score_candidate(comp, test_src, config, worker_id=wid, expected_test_count=exp).total

    with ThreadPoolExecutor(max_workers=max(1, config.max_workers)) as pool:
        return list(pool.map(_run, jobs))
