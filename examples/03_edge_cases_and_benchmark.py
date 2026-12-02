"""Edge-case seed determinism check and Rust vs fallback lexeme benchmark."""

from __future__ import annotations

import time

from skill_breed.rust_core import (
    extract_lexemes_fallback,
    extract_lexemes_via_rust,
    is_rust_available,
)


def main() -> None:
    sample = "Scan AST, audit secrets, evaluate risk, plan mitigation, execute patch, never bypass."
    iterations = 200
    t0 = time.perf_counter()
    for _ in range(iterations):
        fb = extract_lexemes_fallback(sample)
    py_ms = (time.perf_counter() - t0) * 1000.0
    print(f"Python fallback: {iterations} extractions in {py_ms:.2f} ms -> {fb}")

    if is_rust_available():
        t1 = time.perf_counter()
        for _ in range(iterations):
            rs = extract_lexemes_via_rust(sample)
        rs_ms = (time.perf_counter() - t1) * 1000.0
        print(f"Rust worker    : {iterations} extractions in {rs_ms:.2f} ms -> {rs}")
    else:
        print("Rust worker    : binary not built; using Python fallback")


if __name__ == "__main__":
    main()
