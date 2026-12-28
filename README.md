# skill-breed

[![Version: 1.0.1](https://img.shields.io/badge/version-1.0.1-blue.svg)](CHANGELOG.md)
[![Rust: 2021 (Pure Safe)](https://img.shields.io/badge/rust-safe%20%2B%200%20unsafe-orange.svg)](rust/Cargo.toml)
[![Python: 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](pyproject.toml)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)

**`skill-breed`** decomposes `SKILL.md` files into functional alleles (`sensor`, `cognition`, `actuator`, `invariant`), runs seeded meiotic crossover with 100% dominant-invariant preservation, and filters hybrids through a heterosis gate using a pure safe Rust core.

## The Problem

Combining two agent skills by copy-pasting their Markdown instructions bloats context windows, introduces contradictory rules, and silently drops safety invariants.

```text
  Parent A (SKILL.md) + Parent B (SKILL.md)
        |
        +--> ChromosomeExtractor (sensor, cognition, actuator, dominant invariant)
        |      +-- SkillBreeder (seeded crossover, skill-breed-rs xorshift64star)
        |      +-- HeterosisEvaluator (rejects regressive hybrids)
        |
        +--> Hybrid SKILL.md spec + XSS-safe Mermaid DAG
```

## Quickstart

```bash
cargo build --release --manifest-path rust/Cargo.toml
pip install -e ".[dev]"
skill-breed benchmark
```

```python
from skill_breed import ChromosomeExtractor, SkillBreeder

a = ChromosomeExtractor.extract_from_text(
    "code-auditor", "Scan AST. Never mutate source."
)
b = ChromosomeExtractor.extract_from_text(
    "patch-runner", "Evaluate diff. Execute patch."
)
hybrid = SkillBreeder(seed=42, threshold=1.15).breed(a, b)
print(hybrid.offspring_name, hybrid.passed_gate, round(hybrid.heterosis_score, 2))
```

Runnable examples:
- `python examples/01_quickstart.py` — cross-breeds two in-memory skills and prints the Mermaid DAG.
- `python examples/02_real_world_pipeline.py` — runs a combinatorial breeding matrix over `SKILL.md` directories.
- `python examples/03_edge_cases_and_benchmark.py` — benchmarks Python fallback vs Rust worker lexeme extraction.

## Installation

```bash
cargo build --release --manifest-path rust/Cargo.toml
pip install -e ".[dev]"
```

## CLI & API

| Interface | Command / Class | Purpose |
| :--- | :--- | :--- |
| CLI | `inspect`, `breed`, `matrix`, `benchmark` | Inspect alleles, breed hybrids, run matrix, benchmark Rust vs Python |
| Extraction | `ChromosomeExtractor` | Classifies instruction clauses into `Allele` records inside `SkillChromosome` |
| Crossover | `SkillBreeder(seed, threshold)` | Deterministic crossover preserving 100% of `dominant=True` invariant alleles |
| Gating | `HeterosisEvaluator` | Rejects regressive hybrids below vigor threshold |
| Safety | `sanitize_identifier()`, `safe_resolve_path()` | Enforces path and identifier safety |

## Benchmarks

`skill-breed-rs` (`#![forbid(unsafe_code)]`, zero external crates) exposes `extract_lexemes`, `xorshift64star`, `seeded_indices`, and `batch_heterosis_score`, bridged via `src/skill_breed/rust_core/` (`--worker` 4-byte length-prefixed UTF-8 pipe) with a 1:1 Python fallback. Run `skill-breed benchmark` or `python examples/03_edge_cases_and_benchmark.py` for local timings.

## Competitive Comparison Matrix

| Capability | `skill-breed` | Manual Prompt Merging | `CrewAI` | `AutoGen` |
| :--- | :---: | :---: | :---: | :---: |
| Four-class allele extraction | Yes | No | No | No |
| 100% dominant invariant preservation | Yes | No | No | No |
| Quantitative heterosis gate | Yes | No | No | No |
| Pure-Safe-Rust kernel (`0 unsafe`) | Yes | No | No | No |

## When NOT to Use

- **Runtime workflow execution:** `skill-breed` synthesizes static hybrid `SKILL.md` specifications and DAGs; it does not execute live tool calls.
- **Single-skill linting:** Use `skill-scanner` for security auditing or `ste-writer` for prose clarity.

## Docs & Verification

```bash
cargo test --manifest-path rust/Cargo.toml
pytest -q -W error
```

- [Architecture](docs/ARCHITECTURE.md)
- [Competitive Research](docs/COMPETITIVE_RESEARCH.md)
- [Spec](docs/spec.md)
- [Architecture & Rationale](docs/ARCHITECTURE_AND_RATIONALE.md)
- [Usage & Examples](docs/USAGE_AND_EXAMPLES.md)

Maintainer: Serhii Kupriienko (@skupriienko) — https://github.com/skupriienko · https://skupriienko.github.io/

## License

Licensed under the [Apache License 2.0](LICENSE). See [NOTICE](NOTICE) for attribution.
