"""Persistent length-prefixed UTF-8 worker client for skill-breed-rs."""

from __future__ import annotations

import atexit
import json
import os
import shutil
import struct
import subprocess  # nosec B404
import threading
from pathlib import Path
from typing import Any

from skill_breed.rust_core.fallback import (
    batch_heterosis_fallback,
    extract_lexemes_fallback,
)

_REPO_ROOT = Path(__file__).resolve().parents[3]
_WORKER_LOCK = threading.Lock()
_WORKER_PROC: subprocess.Popen[bytes] | None = None


def _find_rust_binary() -> Path | None:
    if os.environ.get("SKILL_BREED_DISABLE_RUST") == "1":
        return None
    for candidate in (
        _REPO_ROOT / "rust" / "target" / "release" / "skill-breed-rs",
        _REPO_ROOT / "rust" / "target" / "debug" / "skill-breed-rs",
    ):
        if candidate.is_file() and os.access(candidate, os.X_OK):
            return candidate
    which_bin = shutil.which("skill-breed-rs")
    if which_bin:
        return Path(which_bin)
    return None


def is_rust_available() -> bool:
    """Return True if the compiled skill-breed-rs binary is available."""
    return _find_rust_binary() is not None


def _shutdown_worker() -> None:
    global _WORKER_PROC
    proc = _WORKER_PROC
    _WORKER_PROC = None
    if proc is not None and proc.poll() is None:
        try:
            proc.terminate()
            proc.wait(timeout=2)
        except (OSError, subprocess.TimeoutExpired):
            proc.kill()


atexit.register(_shutdown_worker)


def _get_or_start_worker() -> subprocess.Popen[bytes]:
    global _WORKER_PROC
    if _WORKER_PROC is not None and _WORKER_PROC.poll() is None:
        return _WORKER_PROC
    bin_path = _find_rust_binary()
    if bin_path is None:
        raise FileNotFoundError("skill-breed-rs binary not found")
    _WORKER_PROC = subprocess.Popen(  # nosec B603
        [str(bin_path), "--worker"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        shell=False,
    )
    return _WORKER_PROC


def _read_exact(stream: Any, n: int) -> bytes:
    buf = bytearray()
    while len(buf) < n:
        chunk = stream.read(n - len(buf))
        if not chunk:
            raise EOFError("Unexpected EOF from skill-breed-rs worker")
        buf.extend(chunk)
    return bytes(buf)


def _rpc(payload: str) -> dict[str, Any]:
    data = payload.encode("utf-8", errors="replace")
    frame = struct.pack(">I", len(data)) + data
    with _WORKER_LOCK:
        proc = _get_or_start_worker()
        if proc.stdin is None or proc.stdout is None:
            raise RuntimeError("skill-breed-rs worker stdio unavailable")
        try:
            proc.stdin.write(frame)
            proc.stdin.flush()
            (resp_len,) = struct.unpack(">I", _read_exact(proc.stdout, 4))
            resp_bytes = _read_exact(proc.stdout, resp_len)
        except (OSError, EOFError, struct.error):
            _shutdown_worker()
            raise
    parsed: dict[str, Any] = json.loads(resp_bytes.decode("utf-8"))
    if not parsed.get("ok"):
        raise RuntimeError(parsed.get("error", "Unknown Rust worker error"))
    return parsed


def extract_lexemes_via_rust(text: str) -> dict[str, str | None]:
    """Extract lexemes using the persistent skill-breed-rs worker."""
    resp = _rpc(f"LEXEMES\n{text}")
    return {
        "sensor": resp.get("sensor"),
        "cognition": resp.get("cognition"),
        "actuator": resp.get("actuator"),
        "invariant": resp.get("invariant"),
    }


def extract_lexemes(text: str) -> dict[str, str | None]:
    """Extract lexemes via Rust worker when available, otherwise pure-Python fallback."""
    if is_rust_available():
        try:
            return extract_lexemes_via_rust(text)
        except (OSError, EOFError, RuntimeError, ValueError):
            pass
    return extract_lexemes_fallback(text)


def batch_heterosis(
    score_a: float,
    score_b: float,
    hybrid_score: float,
    same_genus: bool,
    min_threshold: float,
) -> tuple[float, bool]:
    """Evaluate heterosis via Rust worker when available, otherwise pure-Python fallback."""
    if is_rust_available():
        try:
            same_flag = 1 if same_genus else 0
            resp = _rpc(
                f"HETEROSIS\n{score_a} {score_b} {hybrid_score} {same_flag} {min_threshold}"
            )
            return float(resp["ratio"]), bool(resp["passed"])
        except (OSError, EOFError, RuntimeError, ValueError):
            pass
    return batch_heterosis_fallback(
        score_a, score_b, hybrid_score, same_genus, min_threshold
    )
