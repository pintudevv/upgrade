"""Contamination check: flag training-pool problems that resemble the hard eval exam.

Two signals per (pool problem, eval task) pair:
1. Topic keywords: each eval task has keywords; we search the pool problem's
   slug + instructions + stub for them.
2. Code-identifier overlap: Jaccard similarity between identifier sets of the
   pool problem's stub/tests and the eval task's prompt/tests.

Flagged problems are reported for a human decision; nothing is auto-deleted.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from tasks.rust_tasks import RUST_TASKS

POOL_PATH = ROOT_DIR / "data" / "rust_train_pool.jsonl"
OUT_PATH = ROOT_DIR / "data" / "rust_overlap_report.json"

EVAL_KEYWORDS: dict[str, list[str]] = {
    "rust_01_lru_cache": ["lru", "least recently used", "evict", "cache"],
    "rust_02_zero_copy_kv_parser": ["key-value", "key=value", "config", "ini"],
    "rust_03_token_bucket": ["token bucket", "rate limit", "refill"],
    "rust_04_chunk_by_iter": ["chunk_by", "group consecutive", "iterator adapter"],
    "rust_05_trie_autocomplete": ["trie", "autocomplete", "prefix"],
    "rust_06_interval_set": ["interval", "half-open", "merge ranges"],
    "rust_07_bounded_channel": ["condvar", "bounded queue", "blocking", "channel"],
    "rust_08_checked_expr_eval": ["arithmetic", "expression", "precedence", "parenthes"],
    "rust_09_cow_template": ["template", "placeholder", "cow<"],
    "rust_10_dag_wave_scheduler": ["topological", "dependency graph", "dag", "cycle"],
}

_IDENT_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_]{2,}")
_RUST_COMMON = {
    "pub", "fn", "let", "mut", "use", "impl", "struct", "enum", "self", "Self", "for",
    "return", "match", "Some", "None", "Ok", "Err", "Vec", "String", "str", "usize",
    "u32", "u64", "i32", "i64", "bool", "true", "false", "assert_eq", "assert", "test",
    "ignore", "cfg", "mod", "super", "where", "Option", "Result", "new", "len", "the",
    "and", "derive", "Debug", "PartialEq", "Eq", "Clone", "expected", "input", "output",
    "char", "into", "iter", "collect", "unwrap", "todo", "with", "should_panic", "map",
}


def identifiers(text: str) -> set[str]:
    return {t for t in _IDENT_RE.findall(text) if t not in _RUST_COMMON}


def main() -> int:
    pool = [json.loads(line) for line in POOL_PATH.read_text(encoding="utf-8").splitlines()]
    eval_idents = {t.task_id: identifiers(t.prompt + t.hidden_tests) for t in RUST_TASKS}

    flags: list[dict[str, object]] = []
    for entry in pool:
        text = f"{entry['slug']}\n{entry['prompt']}".lower()
        pool_idents = identifiers(entry["stub"] + entry["tests"])
        for task in RUST_TASKS:
            hits = [kw for kw in EVAL_KEYWORDS[task.task_id] if kw in text]
            inter = pool_idents & eval_idents[task.task_id]
            union = pool_idents | eval_idents[task.task_id]
            jaccard = len(inter) / len(union) if union else 0.0
            if len(hits) >= 2 or jaccard >= 0.12:
                flags.append(
                    {
                        "pool_slug": entry["slug"],
                        "eval_task": task.task_id,
                        "keyword_hits": hits,
                        "identifier_jaccard": round(jaccard, 3),
                        "shared_identifiers": sorted(inter)[:15],
                    }
                )

    flags.sort(key=lambda f: (-float(str(f["identifier_jaccard"])), str(f["pool_slug"])))
    OUT_PATH.write_text(json.dumps(flags, indent=2), encoding="utf-8")

    print(f"Pool problems checked: {len(pool)} x {len(RUST_TASKS)} eval tasks")
    print(f"Flagged pairs: {len(flags)}")
    for f in flags:
        print(
            f"  {f['pool_slug']!s:28s} ~ {f['eval_task']!s:30s} "
            f"jaccard={f['identifier_jaccard']} keywords={f['keyword_hits']} "
            f"shared={f['shared_identifiers']}"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
