"""Pure-Python 1:1 fallback for the skill-breed Rust core."""

from __future__ import annotations

import re

MAX_SKILL_FILE_BYTES = 512_000

_SENSOR_RE = re.compile(
    r"\b(?:detect|audit|scan|search|inspect|read|parse|measure|monitor)\w*",
    re.IGNORECASE,
)
_COGNITION_RE = re.compile(
    r"\b(?:reason|decide|plan|classify|evaluate|optimize|prioritize|synthesize)\w*",
    re.IGNORECASE,
)
_ACTUATOR_RE = re.compile(
    r"\b(?:write|modify|execute|format|lint|generate|patch|deploy|emit)\w*",
    re.IGNORECASE,
)
_INVARIANT_RE = re.compile(
    r"\b(?:invariant|ceiling|must|never|strictly|contract|bound|budget)\w*",
    re.IGNORECASE,
)


def xorshift64star(state: int) -> int:
    """Deterministic 64-bit xorshift64* PRNG step."""
    s = state & 0xFFFFFFFFFFFFFFFF
    if s == 0:
        s = 0x9E3779B97F4A7C15
    s ^= s >> 12
    s ^= (s << 25) & 0xFFFFFFFFFFFFFFFF
    s ^= s >> 27
    return (s * 0x2545F4914F6CDD1D) & 0xFFFFFFFFFFFFFFFF


def _top_token(tokens: list[str]) -> str | None:
    if not tokens:
        return None
    counts: dict[str, int] = {}
    for tok in tokens:
        low = tok.lower()
        counts[low] = counts.get(low, 0) + 1
    return max(counts, key=lambda k: (counts[k], k))


def extract_lexemes_fallback(text: str) -> dict[str, str | None]:
    """Extract top sensor, cognition, actuator, and invariant lexemes."""
    bounded = text[:MAX_SKILL_FILE_BYTES]
    return {
        "sensor": _top_token(_SENSOR_RE.findall(bounded)),
        "cognition": _top_token(_COGNITION_RE.findall(bounded)),
        "actuator": _top_token(_ACTUATOR_RE.findall(bounded)),
        "invariant": _top_token(_INVARIANT_RE.findall(bounded)),
    }


def batch_heterosis_fallback(
    score_a: float,
    score_b: float,
    hybrid_score: float,
    same_genus: bool,
    min_threshold: float,
) -> tuple[float, bool]:
    """Evaluate heterosis ratio and gate pass status."""
    base_max = max(score_a, score_b)
    if base_max <= 0.0:
        base_max = 1.0
    bonus = 1.08 if same_genus else 1.25
    ratio = (hybrid_score * bonus) / base_max
    return ratio, ratio >= min_threshold
