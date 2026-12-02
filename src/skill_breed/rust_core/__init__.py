"""Rust acceleration core with 1:1 pure-Python fallback for skill-breed."""

from skill_breed.rust_core.fallback import (
    batch_heterosis_fallback,
    extract_lexemes_fallback,
    xorshift64star,
)
from skill_breed.rust_core.worker import (
    batch_heterosis,
    extract_lexemes,
    extract_lexemes_via_rust,
    is_rust_available,
)

__all__ = [
    "batch_heterosis",
    "batch_heterosis_fallback",
    "extract_lexemes",
    "extract_lexemes_fallback",
    "extract_lexemes_via_rust",
    "is_rust_available",
    "xorshift64star",
]
