"""Quickstart example: cross-breed two agent skills."""

from __future__ import annotations

from skill_breed import ChromosomeExtractor, SkillBreeder


def main() -> None:
    chrom_a = ChromosomeExtractor.extract_from_text(
        "code-scanner",
        "Scan AST nodes. Never allow unsafe eval.",
    )
    chrom_b = ChromosomeExtractor.extract_from_text(
        "security-patcher",
        "Evaluate CVEs and execute minimal patches under strict contract.",
    )
    result = SkillBreeder(seed=42, threshold=1.15).breed(chrom_a, chrom_b)
    print(
        f"Hybrid: {result.offspring_name} | passed={result.passed_gate} | score={result.heterosis_score:.2f}x"
    )
    print(result.to_mermaid())


if __name__ == "__main__":
    main()
