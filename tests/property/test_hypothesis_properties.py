"""Property-based tests and stateful verification for skill-breed."""

from __future__ import annotations

from hypothesis import given, settings
from hypothesis import strategies as st
from hypothesis.stateful import RuleBasedStateMachine, rule

from skill_breed.breed import Allele, AlleleType, SkillBreeder, SkillChromosome
from skill_breed.rust_core import (
    extract_lexemes_fallback,
    extract_lexemes_via_rust,
    is_rust_available,
)


@given(
    text=st.text(
        alphabet=st.characters(whitelist_categories=("L", "N", "Z")), max_size=300
    )
)
@settings(max_examples=50)
def test_rust_and_python_lexeme_parity(text: str) -> None:
    fb = extract_lexemes_fallback(text)
    assert set(fb.keys()) == {"sensor", "cognition", "actuator", "invariant"}
    if is_rust_available():
        rs = extract_lexemes_via_rust(text)
        assert rs == fb


class BreederPoolStateMachine(RuleBasedStateMachine):
    """Stateful model verifying dominant invariant preservation across breeds."""

    def __init__(self) -> None:
        super().__init__()
        self.breeder = SkillBreeder(seed=42, threshold=1.0)
        self.pool: list[SkillChromosome] = [
            SkillChromosome(
                "base_a",
                "code-intelligence",
                "Base A",
                alleles=[
                    Allele("s_a", AlleleType.SENSOR, "S", weight=1.2),
                    Allele(
                        "inv_a", AlleleType.INVARIANT, "InvA", weight=2.0, dominant=True
                    ),
                ],
            ),
            SkillChromosome(
                "base_b",
                "security-governance",
                "Base B",
                alleles=[
                    Allele("a_b", AlleleType.ACTUATOR, "A", weight=1.3),
                    Allele(
                        "inv_b", AlleleType.INVARIANT, "InvB", weight=2.0, dominant=True
                    ),
                ],
            ),
        ]

    @rule(
        idx_a=st.integers(min_value=0, max_value=1),
        idx_b=st.integers(min_value=0, max_value=1),
    )
    def breed_pair(self, idx_a: int, idx_b: int) -> None:
        pa = self.pool[idx_a % len(self.pool)]
        pb = self.pool[idx_b % len(self.pool)]
        res = self.breeder.breed(pa, pb)
        dom_names = {a.name for p in (pa, pb) for a in p.alleles if a.dominant}
        out_names = {a.name for a in res.alleles}
        assert dom_names.issubset(out_names)


TestBreederPoolStateful = BreederPoolStateMachine.TestCase
