# Architecture and Rationale

## Design Overview

`skill-breed` combines a pure safe Rust kernel (`skill-breed-rs`, `#![forbid(unsafe_code)]`) for single-pass lexeme extraction, `xorshift64*` PRNG, and heterosis scoring with Python orchestration for `SkillChromosome` and `HybridResult` synthesis.

## Key Engineering Decisions

1. **Deterministic Seeded Crossover:** `SkillBreeder(seed=...)` and `HybridMutationFuzzer(seed=...)` derive deterministic per-breed PRNG state so identical seeds yield identical hybrids while distinct seeds explore alternative non-dominant allele combinations.
2. **Dominant Invariant Preservation:** Alleles marked `dominant=True` (`AlleleType.INVARIANT`) are never dropped during crossover.
3. **Pure Safe Rust Worker:** `skill-breed-rs --worker` communicates over a 4-byte length-prefixed UTF-8 pipe with a 1:1 Python fallback.
