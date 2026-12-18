"""Code block extractor for LLM responses (handles thinking tags and markdown fences)."""

from __future__ import annotations

import re

from runner.models import LanguageTrack

_THINK_CLOSED_RE = re.compile(r"<think>.*?</think>", re.DOTALL | re.IGNORECASE)
_THINK_UNCLOSED_RE = re.compile(r"<think>.*$", re.DOTALL | re.IGNORECASE)
_FENCE_RE = re.compile(r"```([a-zA-Z0-9_+-]*)\s*\n(.*?)```", re.DOTALL)
_UNCLOSED_FENCE_RE = re.compile(r"^```[a-zA-Z0-9_+-]*\s*\n", re.MULTILINE)


def strip_thinking(raw: str) -> str:
    """Removes `<think>...</think>` blocks emitted by reasoning models."""
    cleaned = _THINK_CLOSED_RE.sub("", raw)
    if "<think>" in cleaned.lower():
        cleaned = _THINK_UNCLOSED_RE.sub("", cleaned)
    return cleaned.strip()


def extract_code(raw: str, track: LanguageTrack) -> str:
    """Extracts the primary source code snippet for `track` from an LLM response."""
    cleaned = strip_thinking(raw)
    if not cleaned:
        return ""

    matches: list[tuple[str, str]] = [
        (lang.strip().lower(), body.strip())
        for lang, body in _FENCE_RE.findall(cleaned)
        if body.strip()
    ]

    if matches:
        preferred_tags = (
            {"rust", "rs"}
            if track == "rust"
            else {"tsx", "typescript", "ts", "jsx", "javascript", "js"}
        )
        preferred = [body for lang, body in matches if lang in preferred_tags]
        if preferred:
            return max(preferred, key=len)
        return max((body for _, body in matches), key=len)

    # Fallback if truncated before closing ``` or emitted without fences
    if cleaned.startswith("```"):
        cleaned = _UNCLOSED_FENCE_RE.sub("", cleaned, count=1).strip()

    if track == "rust" and ("pub fn " in cleaned or "pub struct " in cleaned):
        return cleaned
    if track == "react_native" and ("export " in cleaned):
        return cleaned
    return ""
