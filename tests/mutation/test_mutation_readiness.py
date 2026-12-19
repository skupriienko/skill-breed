"""Mutation-readiness tests targeting heterosis gate and dominant allele invariants."""

from __future__ import annotations

from skill_breed.breed import Allele, AlleleType, HeterosisEvaluator, SkillChromosome


def test_heterosis_threshold_exact_boundary() -> None:
    p1 = SkillChromosome(
        "a", "g1", "A", [Allele("s", AlleleType.SENSOR, "S", weight=2.0)]
    )
    p2 = SkillChromosome(
        "b", "g2", "B", [Allele("a", AlleleType.ACTUATOR, "A", weight=2.0)]
    )
    hybrid = [Allele("h", AlleleType.COGNITION, "H", weight=2.0)]

    ev_pass = HeterosisEvaluator(min_threshold=1.25)
    ratio, passed = ev_pass.evaluate(p1, p2, hybrid)
    assert ratio == 1.25
    assert passed is True

    ev_fail = HeterosisEvaluator(min_threshold=1.26)
    _, failed = ev_fail.evaluate(p1, p2, hybrid)
    assert failed is False
