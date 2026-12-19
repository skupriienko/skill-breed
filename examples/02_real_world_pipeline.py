"""Real-world combinatorial breeding matrix across multiple SKILL.md files."""

from __future__ import annotations

import tempfile
from pathlib import Path

from skill_breed import ChromosomeExtractor, SkillBreeder


def main() -> None:
    specs = {
        "ast-auditor": "Scan Python AST. Evaluate complexity. Never mutate source.",
        "sec-guard": "Audit secrets. Decide block policy. Strictly enforce ceiling.",
        "patch-runner": "Inspect diffs. Plan minimal fix. Execute verified patch.",
    }
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        chroms = []
        for name, body in specs.items():
            sdir = root / name
            sdir.mkdir()
            (sdir / "SKILL.md").write_text(
                f"---\nname: {name}\ndescription: {body}\n---\n{body}\n",
                encoding="utf-8",
            )
            chroms.append(ChromosomeExtractor.load_skill_file(sdir))

        breeder = SkillBreeder(seed=7, threshold=1.10)
        for i in range(len(chroms)):
            for j in range(i + 1, len(chroms)):
                res = breeder.breed(chroms[i], chroms[j])
                print(
                    f"{chroms[i].name} x {chroms[j].name} -> {res.offspring_name} ({res.heterosis_score:.2f}x)"
                )


if __name__ == "__main__":
    main()
