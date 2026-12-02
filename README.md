# skill-breed

Combining two agent skills by copy-pasting their Markdown instructions bloats context windows and drops safety invariants. `skill-breed` decomposes `SKILL.md` files into functional alleles, runs seeded meiotic crossover with 100% dominant-invariant preservation, and filters hybrids through a heterosis gate using a pure safe Rust core.

[![License: Apache-2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
[![Python: 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](pyproject.toml)

---

## Quickstart

```bash
cargo build --release --manifest-path rust/Cargo.toml
pip install -e ".[dev]"
skill-breed benchmark
```

```python
from skill_breed import ChromosomeExtractor, SkillBreeder

a = ChromosomeExtractor.extract_from_text("code-auditor", "Scan AST. Never mutate source.")
b = ChromosomeExtractor.extract_from_text("patch-runner", "Evaluate diff. Execute patch.")
hybrid = SkillBreeder(seed=42, threshold=1.15).breed(a, b)
print(hybrid.offspring_name, hybrid.passed_gate, round(hybrid.heterosis_score, 2))
```

---

## Core Capabilities

- **Four-Class Allele Extraction:** Decomposes skills into `sensor`, `cognition`, `actuator`, and dominant `invariant` alleles.
- **Seeded Meiotic Crossover:** Reproducible allele selection and FSME boundary synthesis controlled by `seed`.
- **Heterosis Gate:** Rejects regressive hybrids where combined vigor fails to exceed the strongest parent.
- **Mermaid DAG Export:** Generates `flowchart LR` diagrams linking sensors, cognition nodes, actuators, and invariant guards.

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

See [docs/ARCHITECTURE_AND_RATIONALE.md](docs/ARCHITECTURE_AND_RATIONALE.md) and [docs/USAGE_AND_EXAMPLES.md](docs/USAGE_AND_EXAMPLES.md) for details.

## License

Licensed under the [Apache License 2.0](LICENSE). See [NOTICE](NOTICE) for attribution.
