# Usage and Examples

## CLI Reference

- `skill-breed inspect <skill> [--json]`
- `skill-breed breed <skill_a> <skill_b> [--seed 42] [--threshold 1.15] [--out DIR] [--format human|json|mermaid]`
- `skill-breed matrix <skills_dir> [--threshold 1.15] [--out FILE]`
- `skill-breed benchmark`

## Runnable Scripts

- `examples/01_quickstart.py`: Cross-breeds two in-memory skill definitions and prints the Mermaid DAG.
- `examples/02_real_world_pipeline.py`: Runs a combinatorial matrix over temporary `SKILL.md` directories.
- `examples/03_edge_cases_and_benchmark.py`: Benchmarks Python fallback vs Rust worker lexeme extraction.
