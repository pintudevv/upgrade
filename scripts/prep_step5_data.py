"""Prepare Step 5 v1 passing solutions (max 2/problem, deduped) and repair-candidate inputs from pool_v1 + samples_v1."""
import difflib
import json
import os
import pathlib
import re
from collections import Counter

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA_ROOT = pathlib.Path(os.environ.get("UPGRADE_DATA_DIR", str(REPO_ROOT / "data")))
DATA_DIR = DATA_ROOT / "rust_pool"
OUT_DIR = DATA_ROOT / "step5_v1"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def norm_code(s: str) -> str:
    s = re.sub(r"//.*", "", s)
    return re.sub(r"\s+", " ", s).strip()


def is_near_dup(code: str, kept: list[str], thresh: float = 0.90) -> bool:
    nc = norm_code(code)
    for k in kept:
        if difflib.SequenceMatcher(None, nc, norm_code(k)).ratio() >= thresh:
            return True
    return False


def format_user_prompt(prob: dict) -> str:
    if prob["source"].startswith("exercism"):
        return (
            f"{prob['prompt']}\n\n"
            f"Starter code / signature:\n```rust\n{prob['declaration']}\n```"
        )
    return (
        f"{prob['prompt']}\n\n"
        f"Function signature / starter code:\n```rust\n{prob['declaration']}\n```"
    )


def main():
    pool = [json.loads(l) for l in (DATA_DIR / "pool_v1.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    samples = [json.loads(l) for l in (DATA_DIR / "samples_v1.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]

    by_id = {p["id"]: p for p in pool}
    samps_by_id: dict[str, list[dict]] = {}
    for s in samples:
        if s["id"] in by_id:
            samps_by_id.setdefault(s["id"], []).append(s)

    # 1. Passing solutions: max 2 per problem, prefer train_band over too_easy, dedup near-duplicates
    passing_rows = []
    pass_group_counts: Counter[str] = Counter()

    ordered_probs = sorted(
        pool,
        key=lambda p: (0 if p["split_tag"] == "train_band" else 1, p["id"]),
    )
    for p in ordered_probs:
        pid = p["id"]
        ps = [s for s in samps_by_id.get(pid, []) if s.get("passed")]
        if not ps:
            continue
        kept_codes: list[str] = []
        for s in ps:
            code = s["code"].strip()
            if not code or is_near_dup(code, kept_codes):
                continue
            kept_codes.append(code)
            passing_rows.append({
                "id": pid,
                "source": p["source"],
                "split_tag": p["split_tag"],
                "base_pass_rate": p["base_pass_rate"],
                "user_prompt": format_user_prompt(p),
                "completion": f"```rust\n{code}\n```",
            })
            pass_group_counts[p["base_pass_rate"]] += 1
            if len(kept_codes) >= 2:
                break

    # 2. Repair candidates: 1 failed sample per train_band and too_hard problem
    # Prefer compiled=False (rustc error) or test-failure with non-empty error
    repair_cands = []
    for p in pool:
        if p["split_tag"] not in ("train_band", "too_hard"):
            continue
        pid = p["id"]
        fails = [s for s in samps_by_id.get(pid, []) if not s.get("passed") and (s.get("error") or "").strip()]
        if not fails:
            continue
        # Prefer samples that failed to compile first, or shortest error that isn't timeout
        fails.sort(key=lambda s: (0 if not s.get("compiled") else 1, len(s.get("error", ""))))
        chosen = fails[0]
        repair_cands.append({
            "id": pid,
            "source": p["source"],
            "split_tag": p["split_tag"],
            "base_pass_rate": p["base_pass_rate"],
            "user_prompt": format_user_prompt(p),
            "broken_code": chosen["code"].strip(),
            "error": chosen["error"].strip()[-1500:],
            "tests": p["tests"],
            "dependencies": p.get("dependencies", []),
        })

    (OUT_DIR / "passing_solutions.jsonl").write_text(
        "\n".join(json.dumps(r) for r in passing_rows) + "\n", encoding="utf-8"
    )
    (OUT_DIR / "repair_candidates.jsonl").write_text(
        "\n".join(json.dumps(r) for r in repair_cands) + "\n", encoding="utf-8"
    )
    summary = {
        "pool_total": len(pool),
        "passing_solutions_total": len(passing_rows),
        "passing_by_pass_rate": dict(sorted(pass_group_counts.items())),
        "repair_candidates_total": len(repair_cands),
        "repair_cands_by_tag": dict(Counter(r["split_tag"] for r in repair_cands)),
    }
    (OUT_DIR / "prep_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
