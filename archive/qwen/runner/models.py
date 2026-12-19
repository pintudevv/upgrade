"""Typed data models for evaluation tasks and execution results.

NOTE: All files in this repository belong strictly to the evaluation benchmark
(DO_NOT_TRAIN). Reference solutions exist solely to verify hidden test suites.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

LanguageTrack = Literal["rust", "react_native"]
FailureStage = Literal["none", "generation_error", "empty_extraction", "compile_or_typecheck", "unit_tests", "timeout"]


@dataclass(frozen=True)
class EvalTask:
    task_id: str
    track: LanguageTrack
    title: str
    difficulty: Literal["easy", "medium", "hard"]
    focus_area: str
    prompt: str
    hidden_tests: str
    harness_self_check_solution: str


@dataclass(frozen=True)
class TaskRunResult:
    task_id: str
    track: LanguageTrack
    title: str
    difficulty: str
    focus_area: str
    passed: bool
    failure_stage: FailureStage
    tests_passed: int
    tests_failed: int
    generation_seconds: float
    verification_seconds: float
    prompt_eval_count: int
    eval_count: int
    extracted_code: str
    raw_response: str
    verifier_stdout: str
    verifier_stderr: str


@dataclass(frozen=True)
class TrackSummary:
    track: LanguageTrack
    total_tasks: int
    passed_tasks: int
    pass_rate: float
    compile_or_typecheck_failures: int
    unit_test_failures: int
    other_failures: int
    avg_generation_seconds: float
    avg_verification_seconds: float


@dataclass(frozen=True)
class BenchmarkReport:
    model: str
    timestamp_utc: str
    total_tasks: int
    total_passed: int
    overall_pass_rate: float
    track_summaries: list[TrackSummary] = field(default_factory=list)
    results: list[TaskRunResult] = field(default_factory=list)
