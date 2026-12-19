# skill-breed

[![Version: 1.0.1](https://img.shields.io/badge/version-1.0.1-blue.svg)](CHANGELOG.md)
[![Rust: 2021 (Pure Safe)](https://img.shields.io/badge/rust-safe%20%2B%200%20unsafe-orange.svg)](rust/Cargo.toml)
[![Python: 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](pyproject.toml)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)

Combining two agent skills by copy-pasting their Markdown instructions bloats context windows and drops safety invariants. `skill-breed` decomposes `SKILL.md` files into functional alleles, runs seeded meiotic crossover with 100% dominant-invariant preservation, and filters hybrids through a heterosis gate using a pure safe Rust core.

---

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

---

## Core Capabilities

- **Four-Class Allele Extraction:** Decomposes skills into `sensor`, `cognition`, `actuator`, and dominant `invariant` alleles.
- **Seeded Meiotic Crossover:** Reproducible allele selection and boundary synthesis controlled by `seed`.
- **Heterosis Gate:** Rejects regressive hybrids where combined vigor fails to exceed the strongest parent.
- **Mermaid DAG Export:** Generates `flowchart LR` diagrams linking sensors, cognition nodes, actuators, and invariant guards.

---

## Technical Architecture & Specialist Reference

- **Python Orchestration (`src/skill_breed/breed.py`):** `ChromosomeExtractor` classifies instruction clauses into `Allele` records (`AlleleType.SENSOR`, `COGNITION`, `ACTUATOR`, `INVARIANT`) inside `SkillChromosome`. `SkillBreeder` executes deterministic crossover, preserves 100% of `dominant=True` invariant alleles, and gates offspring through `HeterosisEvaluator`. `sanitize_identifier()` and `safe_resolve_path()` enforce path and identifier safety.
- **Pure Safe Rust Kernel (`rust/src/lib.rs`, `skill-breed-rs`):** `#![forbid(unsafe_code)]`, zero external crates. Exposes `extract_lexemes`, `xorshift64star`, `seeded_indices`, and `batch_heterosis_score`, bridged via `src/skill_breed/rust_core/` (`--worker` 4-byte length-prefixed UTF-8 pipe) with a 1:1 Python fallback.
- **CLI (`src/skill_breed/cli.py`):** `inspect`, `breed`, `matrix`, and `benchmark`.
- See [docs/spec.md](docs/spec.md), [docs/ARCHITECTURE_AND_RATIONALE.md](docs/ARCHITECTURE_AND_RATIONALE.md), and [docs/USAGE_AND_EXAMPLES.md](docs/USAGE_AND_EXAMPLES.md).

---

## When NOT to Use

- **Runtime workflow execution:** `skill-breed` synthesizes static hybrid `SKILL.md` specifications and DAGs; it does not execute live tool calls.
- **Single-skill linting:** Use `skill-scanner` for security auditing or `ste-writer` for prose clarity.

---

## Testing & Verification

```bash
cargo test --manifest-path rust/Cargo.toml
pytest -q -W error
```

---

## Maintainer

Serhii Kupriienko (@skupriienko) — https://github.com/skupriienko · https://skupriienko.github.io/

## License

Licensed under the [Apache License 2.0](LICENSE). See [NOTICE](NOTICE) for attribution.
