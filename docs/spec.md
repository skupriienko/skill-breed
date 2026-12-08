# Technical Specification: `skill-breed`

## 1. Purpose & Scope

`skill-breed` is a zero-dependency Python 3.10+ and pure safe Rust (`#![forbid(unsafe_code)]`) engine for biomimetic interspecific cross-breeding of AI agent skills (`SKILL.md`). It decomposes parent skills into functional genetic alleles, executes deterministic seeded meiotic crossover with 100% dominant-invariant preservation, and gates offspring through a heterosis threshold before emitting a hybrid `SKILL.md` and Mermaid DAG.

## 2. Core Data Model (`src/skill_breed/breed.py`)

| Symbol | Kind | Role |
| :--- | :--- | :--- |
| `AlleleType` | `StrEnum` | Four allele classes: `sensor`, `cognition`, `actuator`, `invariant`. |
| `Allele` | Dataclass | Extracted functional unit (`name`, `allele_type`, `keywords`, `source_skill`, `dominant`, `weight`). |
| `SkillChromosome` | Dataclass | Decomposed skill representation (`skill_name`, `genus`, `alleles`, `raw_text`, `vigor_score`). |
| `HybridResult` | Dataclass | Crossover output (`offspring_name`, `parent_a`, `parent_b`, `alleles`, `heterosis_score`, `passed_gate`, `mermaid_dag`, `skill_markdown`). |

## 3. Pipeline & Algorithms

1. **Allele Extraction (`ChromosomeExtractor`):** Parses `SKILL.md` or raw instruction text into `SkillChromosome` instances, classifying clauses into `sensor`, `cognition`, `actuator`, and dominant `invariant` alleles.
2. **Seeded Meiotic Crossover (`SkillBreeder(seed, threshold)`):**
   - Derives deterministic PRNG state from `seed` so identical inputs and seeds yield bit-identical hybrids.
   - Preserves 100% of `dominant=True` (`AlleleType.INVARIANT`) alleles from both parents.
   - Synthesizes bridge cognition and guard nodes linking Parent A sensors to Parent B actuators.
3. **Heterosis Gate (`HeterosisEvaluator`):** Computes hybrid vigor $V(H)$ relative to $\max(V_A, V_B)$ and rejects hybrids where `heterosis_score < threshold`.
4. **Mutation Fuzzer (`HybridMutationFuzzer`):** Explores deterministic boundary mutations on hybrid chromosomes.
5. **Security & Path Hygiene:** `sanitize_identifier()` and `safe_resolve_path()` prevent path traversal and invalid Mermaid/Markdown identifiers.

## 4. Pure Safe Rust Kernel (`rust/src/lib.rs`, `skill-breed-rs`)

- Compiled with `#![forbid(unsafe_code)]` and zero external crate dependencies.
- Public API: `extract_lexemes(&str) -> LexemeSummary`, `xorshift64star(u64) -> u64`, `seeded_indices(usize, u64) -> Vec<usize>`, `batch_heterosis_score(...)`.
- Invoked from Python via `src/skill_breed/rust_core/` (`skill-breed-rs --worker` 4-byte length-prefixed UTF-8 pipe) with a 1:1 pure-Python fallback.

## 5. CLI Interface (`src/skill_breed/cli.py`)

- `skill-breed inspect <skill> [--json]`
- `skill-breed breed <skill_a> <skill_b> [--seed 42] [--threshold 1.15] [--out DIR] [--format human|json|mermaid]`
- `skill-breed matrix <skills_dir> [--threshold 1.15] [--out FILE]`
- `skill-breed benchmark`
