"""Atheris-backed fuzz harness and 300+ adversarial byte inputs for skill-breed."""

from __future__ import annotations

import os
import sys

import pytest

from skill_breed.breed import ChromosomeExtractor, sanitize_identifier

atheris = pytest.importorskip("atheris")

from skill_breed.rust_core import (
    extract_lexemes_fallback,
    extract_lexemes_via_rust,
    is_rust_available,
)


def _fuzz_one(data: bytes) -> None:
    fdp = atheris.FuzzedDataProvider(data)
    name = fdp.ConsumeUnicodeNoSurrogates(32)
    text = fdp.ConsumeUnicodeNoSurrogates(256)
    sanitize_identifier(name)
    ChromosomeExtractor.extract_from_text(name or "x", text)
    fb = extract_lexemes_fallback(text)
    assert len(fb) == 4
    if is_rust_available():
        rs = extract_lexemes_via_rust(text)
        assert len(rs) == 4


def _generate_adversarial_corpus() -> list[bytes]:
    seeds = [
        b"",
        b"../../../etc/passwd",
        b"---\ndescription: test\n---\nscan evaluate execute never",
        b"\x00\xff\xfe\xfd",
    ]
    corpus: list[bytes] = list(seeds)
    for i in range(300):
        payload = bytes([(i * 43 + j * 19) % 256 for j in range((i % 64) + 1)])
        corpus.append(payload)
    return corpus


def test_adversarial_byte_corpus() -> None:
    corpus = _generate_adversarial_corpus()
    assert len(corpus) >= 300
    for sample in corpus:
        _fuzz_one(sample)


@pytest.mark.fuzz_long
def test_atheris_long_fuzz() -> None:
    if os.environ.get("RUN_ATHERIS_LONG") != "1":
        pytest.skip("Set RUN_ATHERIS_LONG=1 to run continuous Atheris fuzzing")
    atheris.Setup(sys.argv[:1], _fuzz_one)
    atheris.Fuzz()
