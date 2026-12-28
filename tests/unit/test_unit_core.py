"""Unit tests for skill_breed core breeding, seed determinism, and Rust/fallback parity."""

from __future__ import annotations

from skill_breed.breed import (
    Allele,
    AlleleType,
    ChromosomeExtractor,
    SkillBreeder,
    SkillChromosome,
)
from skill_breed.rust_core import (
    extract_lexemes_fallback,
    extract_lexemes_via_rust,
    is_rust_available,
    xorshift64star,
)


def test_seed_determinism_and_variation() -> None:
    """Same seed must be deterministic; different seeds must vary non-dominant selection."""
    p1 = SkillChromosome(
        "parent-a",
        "code-intelligence",
        "Parent A",
        alleles=[
            Allele("s1", AlleleType.SENSOR, "S1", weight=1.0),
            Allele("s2", AlleleType.SENSOR, "S2", weight=1.1),
            Allele("c1", AlleleType.COGNITION, "C1", weight=1.2),
            Allele("a1", AlleleType.ACTUATOR, "A1", weight=1.3),
            Allele("inv1", AlleleType.INVARIANT, "Inv1", weight=2.0, dominant=True),
        ],
    )
    p2 = SkillChromosome(
        "parent-b",
        "security-governance",
        "Parent B",
        alleles=[
            Allele("b_s1", AlleleType.SENSOR, "BS1", weight=1.0),
            Allele("b_a1", AlleleType.ACTUATOR, "BA1", weight=1.2),
            Allele("b_a2", AlleleType.ACTUATOR, "BA2", weight=1.4),
            Allele("b_c1", AlleleType.COGNITION, "BC1", weight=1.1),
            Allele("inv2", AlleleType.INVARIANT, "Inv2", weight=2.0, dominant=True),
        ],
    )

    r1_a = SkillBreeder(seed=101).breed(p1, p2)
    r1_b = SkillBreeder(seed=101).breed(p1, p2)
    assert [a.name for a in r1_a.alleles] == [a.name for a in r1_b.alleles]

    seen_orders = {
        tuple(a.name for a in SkillBreeder(seed=s).breed(p1, p2).alleles)
        for s in (1, 2, 3, 4, 5)
    }
    assert len(seen_orders) > 1


def test_xorshift64star_nonzero_and_deterministic() -> None:
    assert xorshift64star(42) == xorshift64star(42)
    assert xorshift64star(42) != xorshift64star(43)


def test_rust_and_fallback_lexeme_parity() -> None:
    text = (
        "---\nname: audit-skill\ndescription: Checks files.\n---\n"
        "Scan files, evaluate risk, execute now, never bypass.\n"
    )
    fb = extract_lexemes_fallback(text)
    assert fb["sensor"] == "scan"
    assert fb["cognition"] == "evaluate"
    assert fb["actuator"] == "execute"
    assert fb["invariant"] == "never"
    if is_rust_available():
        rs = extract_lexemes_via_rust(text)
        assert rs == fb


def test_chromosome_extractor_fallback_alleles() -> None:
    chrom = ChromosomeExtractor.extract_from_text("plain", "Just plain words.")
    assert len(chrom.alleles) == 4
    assert any(a.dominant for a in chrom.alleles)
