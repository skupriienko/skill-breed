# Architecture — `skill-breed`

**`skill-breed`** (`v1.0.3`, `Apache-2.0`, `requires-python = ">=3.10"`, `dependencies = []`) stops context-window bloat and dropped safety invariants when merging AI agent `SKILL.md` bundles. It decomposes skills into **4 allele classes**, executes **seeded meiotic crossover** with **100% invariant preservation**, and gates resulting hybrids via a **Pure Safe Rust heterosis kernel** (`src/skill_breed/rust_core/`).

## Dual-Plane System Topology

```text
+------------------------------------------------------------------------------+
|                       Parent Skill Inputs (SKILL.md)                         |
|   Parent A (frontmatter + body + rules)  |  Parent B (frontmatter + body)    |
+--------------------------------------+---------------------------------------+
                                       |
                                       v
+------------------------------------------------------------------------------+
|                  Python Control Plane (src/skill_breed/)                     |
|   breed.py     — 4-allele decomposition, seeded meiotic crossover,           |
|                  100% invariant union, hybrid SKILL.md emission              |
|   cli.py       — `skill-breed` CLI entrypoint (`skill_breed.cli:main`)       |
|   rust_core/   — heterosis scoring bridge + 1:1 pure-Python fallback         |
+--------------------+----------------------------------+----------------------+
                     |                                  |
                     v                                  v
+------------------------------------+  +--------------------------------------+
|   Pure Safe Rust Heterosis Kernel  |  |   Finite-State Verification Gate     |
|   rust/ (#![forbid(unsafe_code)])  |  |   100% safety-invariant preservation |
|   Zero external Rust crates        |  |   Context-budget ceiling check       |
+--------------------+---------------+  +------------------+-------------------+
                     |                                     |
                     +------------------+------------------+
                                        v
+------------------------------------------------------------------------------+
|                 Sealed Hybrid SKILL.md & Heterosis Report                    |
|   Preserved invariants | Deduplicated alleles | Deterministic seed lineage   |
+------------------------------------------------------------------------------+
```

## Core Synthesis Pipeline

### 1. 4-Allele Skill Decomposition (`src/skill_breed/breed.py`)
- Parses each parent `SKILL.md` into four orthogonal allele classes representing identity/frontmatter metadata, non-negotiable safety invariants, procedural heuristics, and domain examples.
- Separating hard invariants from soft procedural alleles prevents naive string concatenation from silently dropping or contradicting critical guardrails.

### 2. Seeded Meiotic Crossover
- Executes deterministic, seed-pinned crossover between Parent A and Parent B alleles.
- Re-running with the same seed and identical parent inputs produces a byte-identical hybrid `SKILL.md`, enabling reproducible CI verification and peer review.

### 3. 100% Safety-Invariant Preservation
- Safety-invariant alleles are combined via strict union with conflict detection rather than probabilistic selection.
- Any crossover that would drop a parent safety invariant is rejected before emission.

### 4. Heterosis Gate (Pure Safe Rust Core + Python Fallback)
- Evaluates whether the hybrid improves capability coverage relative to token/context-window cost (heterosis) over both parents individually.
- `src/skill_breed/rust_core/` delegates hot-path scoring to the `#![forbid(unsafe_code)]` Rust kernel when built, falling back to an identical pure-Python implementation when absent.

### 5. CLI Entrypoint (`skill-breed`)
- Exposes `skill_breed.cli:main` for deterministic command-line breeding, verification, and scripted CI pipelines.
- Requires **zero runtime Python dependencies** (`dependencies = []`, `requires-python = ">=3.10"`).

## Key Source Modules & Symbols

| Module / Path | Primary Responsibility | Key Symbols / Contracts |
| :--- | :--- | :--- |
| `src/skill_breed/breed.py` | Core 4-allele parser, crossover & invariant union | `breed` pipeline, `mutmut` target |
| `src/skill_breed/cli.py` | CLI entrypoint | `skill_breed.cli:main` (`skill-breed`) |
| `src/skill_breed/rust_core/` | Dual-engine heterosis kernel dispatch | Pure Safe Rust worker + 1:1 Python fallback |
| `examples/` | Reproducible breeding walkthroughs | Shipped in package / `mutmut` `also_copy` |
| `tests/` | Unit, integration, property & fuzz suites | `pytest -W error`, `hypothesis>=6.100.0`, `fuzz_long` |

## AIAG-VDA FMEA Failure Mode Matrix

| Failure Mode | Potential Effect | Severity | Occurrence | Detection | Mitigation |
| :--- | :--- | :---: | :---: | :---: | :--- |
| Dropped safety invariant during merge | Unsafe hybrid agent skill | High | High | High | Strict union + 100% invariant preservation gate in `breed.py` |
| Context-window bloat from raw concatenation | Harness truncation past 24 KB | High | High | High | 4-allele deduplication + heterosis gate |
| Non-deterministic crossover output | Unreproducible CI artifacts | Medium | Medium | High | Explicit PRNG seed pinning |
| Contradictory parent heuristics | Conflicting instructions in hybrid | High | Medium | Medium | Allele separation & conflict flagging |
| Missing compiled Rust kernel | Broken local/CI execution | Low | Medium | High | Automatic pure-Python fallback in `src/skill_breed/rust_core/` |
| Silent Rust/Python parity drift | Different heterosis verdicts | High | Low | High | `hypothesis` + `fuzz_long` differential tests |
| Malformed `SKILL.md` frontmatter | Broken skill loader ingestion | Medium | Low | High | Deterministic parse checks prior to crossover |
| Over-optimized prompt without evals | Goodhart drift on unseen tasks | Medium | Medium | Medium | Pair structural breeding with held-out task evaluation |

## Verification & Quality Gates

- **Tests:** `pytest` (`testpaths = ["tests"]`, `pythonpath = ["src"]`, `addopts = "-W error"`, `hypothesis>=6.100.0`).
- **Mutation Testing:** `mutmut` targeting `src/skill_breed/breed.py` (excluding `fuzz_long`, `tests/fuzz`, `tests/property`, `tests/integration`, `tests/test_stress.py` for fast feedback).
- **Static Checks:** `ruff>=0.11.0`, `mypy>=1.14.0` (`py.typed` included in package data).
- **License:** `Apache-2.0` (`LICENSE`, `NOTICE`).

## Operational & Scope Boundaries

- `skill-breed` performs **deterministic structural skill breeding** without making LLM API calls during crossover.
- It excels at merging two or more vetted `SKILL.md` specifications while keeping every safety invariant intact and staying under harness context ceilings.
- For **weight-space fine-tuning** or **open-ended LLM reflective prompt rewriting** driven by execution traces, pair `skill-breed` with `DSPy GEPA` or `TextGrad`.

## Appendix: Package Metadata

- **Package Name:** `skill-breed` (`v1.0.3`, `Development Status :: 5 - Production/Stable`).
- **Entrypoint:** `skill-breed = "skill_breed.cli:main"`.
- **Homepage:** `https://github.com/skupriienko/skill-breed`.
- **Zero Runtime Dependencies:** Pure Python 3.10+ stdlib plus optional Pure Safe Rust heterosis kernel.
- **Test Strategy:** Unit, integration, property-based (`hypothesis`), and `fuzz_long` Atheris fuzzing markers.
- **Safety Gate:** Every hybrid `SKILL.md` must preserve 100% of parent safety invariants.
- **Crossover Determinism:** Same `(parent_a, parent_b, seed)` always produces the same output bytes.
- **Rust Kernel Discipline:** Compiled with `#![forbid(unsafe_code)]` and zero external Rust crates.
- **Python Compatibility:** Verified across Python 3.10, 3.11, and 3.12 (`py.typed` exported).
- **CI Hygiene:** `ruff>=0.11.0`, `mypy>=1.14.0`, and `pytest -W error` run on every PR.
- **Packaging:** `setuptools>=75.0.0` backend with `src/` package layout.
- **Issue Tracker:** `https://github.com/skupriienko/skill-breed/issues`.
- **License Files:** `LICENSE` and `NOTICE` included in distributed wheels and sdists.
- **Maintenance:** Update `CHANGELOG.md` and `docs/COMPETITIVE_RESEARCH.md` on major releases.

