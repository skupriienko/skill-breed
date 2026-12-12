# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html)
and [Calendar Versioning](https://calver.org/) (`YYYY.MM.DD.MICRO`).

## [1.0.2] - 2026-12-12

### Changed
- Standardized CI matrix, packaging floors, 5-tier smoke tests, and release hygiene.

## [1.0.1] - 2026-12-08

### Added
- `docs/spec.md` technical specification covering `AlleleType`, `SkillChromosome`, `HybridResult`, `skill-breed-rs` worker protocol, and CLI subcommands.
- `maintainers` metadata and pain-first description in `pyproject.toml`.

### Changed
- Updated `README.md` with version badge (`1.0.1`), `## Technical Architecture & Specialist Reference`, and `## Maintainer` sections.
- Verified `cargo test` (4 passed), `pytest -q` (17 passed, 1 skipped), CLI subcommands, and `examples/*.py` on `gemini-env`.

## [1.0.0] - 2026.11.03.1

### Added
- Biomimetic interspecific cross-breeding engine for AI Agent Skills.
- Functional genetic allele decomposition: Sensors, Cognition, Actuators, Invariants.
- FSM-driven combinatorial meiosis and boundary mutation fuzzer.
- Aleksakha Heterosis Gate enforcing hybrid vigor ($V(H) > \max(V_A, V_B)$).
- High-throughput CLI (`skill-breed breed`, `inspect`, `benchmark`).
- Zero-dependency pure Python stdlib architecture with PEP 517/621 packaging.
- Multi-AI tools compatibility layer (Kilo, Claude Code, Cursor, Windsurf).
