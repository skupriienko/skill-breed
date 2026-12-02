"""Integration tests for skill-breed CLI and end-to-end breeding workflows."""

from __future__ import annotations

import json
import subprocess  # nosec B404
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]


def _run_cli(args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(  # nosec B603
        [sys.executable, "-m", "skill_breed.cli", *args],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        check=False,
    )


def test_cli_inspect_breed_and_matrix(tmp_path: Path) -> None:
    s1 = tmp_path / "code_skill"
    s2 = tmp_path / "sec_skill"
    s1.mkdir()
    s2.mkdir()
    (s1 / "SKILL.md").write_text(
        "---\nname: code-skill\ndescription: Scans AST and plans patches.\n---\n"
        "Scan AST, evaluate risk, execute patch, never break API.\n",
        encoding="utf-8",
    )
    (s2 / "SKILL.md").write_text(
        "---\nname: sec-skill\ndescription: Audits secrets and enforces contracts.\n---\n"
        "Audit secrets, decide policy, emit report, strictly enforce boundary.\n",
        encoding="utf-8",
    )

    p_inspect = _run_cli(["inspect", str(s1), "--json"])
    assert p_inspect.returncode == 0
    assert json.loads(p_inspect.stdout)["name"] == "code_skill"

    out_dir = tmp_path / "hybrid_out"
    p_breed = _run_cli(
        ["breed", str(s1), str(s2), "--seed", "7", "--out", str(out_dir), "--json"]
    )
    assert p_breed.returncode == 0
    assert (out_dir / "SKILL.md").is_file()
    json_part = p_breed.stdout.split("\n", 1)[1]
    data = json.loads(json_part)
    assert data["passed_gate"] is True

    p_matrix = _run_cli(["matrix", str(tmp_path)])
    assert p_matrix.returncode == 0
    assert "Generated" in p_matrix.stdout


def test_cli_benchmark() -> None:
    proc = _run_cli(["benchmark"])
    assert proc.returncode == 0
    assert "PASS" in proc.stdout
