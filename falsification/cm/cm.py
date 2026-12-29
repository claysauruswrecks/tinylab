"""Python wrapper for the cm_harness C binary (plan §4.3).

- Compiles cm_harness.c on first use (cc -O2 ... -lm), caches the binary,
  logs the cc --version line.
- Writes corpus bytes to data/cache/<sha256[:16]>.bin, runs the binary,
  parses the machine-readable RESULT {json} last line, checks rc == 0.
- verify_c1(): the plan §8 definition-of-done check — reproduce §13 C1's
  fixed-table number (raw pg2600.txt, 4 MB request, 48 MiB budget,
  holdout 0.1 → last10% = 1.7659) to within 0.002 bpb.

CLI:
    uv run python -m falsification.cm.cm            # compile + verify C1
    uv run python -m falsification.cm.cm --grow 2   # custom flags (verify only)
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
SRC = HERE / "cm_harness.c"
BIN = HERE / "cm_harness"
REPO = HERE.parent.parent
CACHE = REPO / "falsification" / "data" / "cache"


def cc_version() -> str:
    try:
        out = subprocess.run(["cc", "--version"], capture_output=True, text=True, timeout=30)
        return (out.stdout or out.stderr).strip().splitlines()[0]
    except Exception as e:  # pragma: no cover
        return f"cc --version failed: {e}"


def ensure_binary(force: bool = False) -> dict:
    """Compile cm_harness.c if the binary is missing (or force=True)."""
    info: dict = {"binary": str(BIN), "cc": cc_version()}
    if BIN.exists() and not force:
        info["compiled"] = False
        return info
    cmd = ["cc", "-O2", "-o", str(BIN), str(SRC), "-lm"]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    if r.returncode != 0:
        raise RuntimeError(f"compile failed: {r.stderr}")
    info["compiled"] = True
    info["compile_cmd"] = " ".join(cmd)
    return info


def _parse_result(stdout: str) -> dict:
    for line in reversed(stdout.splitlines()):
        if line.startswith("RESULT "):
            return json.loads(line[len("RESULT "):])
    raise RuntimeError(f"no RESULT line in harness output:\n{stdout[-2000:]}")


def run_file(
    path: str | Path,
    nbytes: int,
    budget: float,
    grow: int = 0,
    start: float = 0,
    tags: int = 0,
    door: int = 0,
    dual: int = 0,
    extra: int = 0,
    holdout: float = 0.1,
    env: dict | None = None,
) -> dict:
    """Run cm_harness on a file; return the parsed RESULT dict + rc/stdout."""
    ensure_binary()
    args = [
        str(BIN), str(path), str(nbytes), repr(float(budget)),
        str(grow), repr(float(start)), str(tags), str(door), str(dual),
        str(extra), repr(float(holdout)),
    ]
    run_env = dict(os.environ)
    if env:
        run_env.update({k: str(v) for k, v in env.items()})
    r = subprocess.run(args, capture_output=True, text=True, timeout=3600, env=run_env)
    if r.returncode != 0:
        raise RuntimeError(f"cm_harness rc={r.returncode}: {r.stderr[-2000:]}")
    result = _parse_result(r.stdout)
    result["_rc"] = r.returncode
    result["_stdout"] = r.stdout
    result["_args"] = args[1:]
    return result


def run_corpus(
    corpus: bytes,
    budget: float,
    grow: int = 0,
    start: float = 0,
    tags: int = 0,
    door: int = 0,
    dual: int = 0,
    extra: int = 0,
    holdout: float = 0.1,
    env: dict | None = None,
) -> dict:
    """Write corpus to data/cache/<sha256[:16]>.bin and run the harness on it."""
    sha = hashlib.sha256(corpus).hexdigest()
    path = CACHE / f"{sha[:16]}.bin"
    CACHE.mkdir(parents=True, exist_ok=True)
    if not path.exists() or path.stat().st_size != len(corpus):
        path.write_bytes(corpus)
    result = run_file(path, len(corpus), budget, grow, start, tags, door, dual, extra, holdout, env)
    result["_corpus_sha256"] = sha
    result["_corpus_path"] = str(path)
    return result


def verify_c1(verbose: bool = True) -> dict:
    """Plan §8 DoD: reproduce §13 C1's fixed-table number to within 0.002 bpb.

    Reference (archive/scratch-grokbot-research/code/s13_runs1.txt line 1):
        ./s13_cm pg2600.txt 4000000 50331648 0 0 0 0 0 0 0.1
    Expected (s13_runs1_out.txt line 1):
        ... slots/table=1048576 tables=32.00MiB growths=0 bpb=1.8357 last10%=1.7659
    Run on the RAW, unstripped Gutenberg 2600-0.txt (the cached download).
    """
    raw = CACHE / "pg2600.txt"
    if not raw.exists():
        # Trigger the deterministic download via data.py, then use the raw cache.
        from falsification.data import load_book
        load_book(2600)
    if not raw.exists():
        raise FileNotFoundError(f"raw pg2600.txt not cached at {raw}")
    info = ensure_binary()
    r = run_file(raw, 4_000_000, 50_331_648, grow=0, start=0, tags=0, door=0,
                 dual=0, extra=0, holdout=0.1)
    expected_tail = 1.7659
    expected_tables_mib = 32.00
    tol = 0.002
    got_tail = r["bpb_tail"]
    got_tables = r["table_bytes"] / 1048576.0
    ok = abs(got_tail - expected_tail) <= tol and abs(got_tables - expected_tables_mib) <= 0.05
    out = {
        "check": "C1 fixed-table reproduction (plan §8)",
        "expected_bpb_tail": expected_tail,
        "got_bpb_tail": got_tail,
        "delta": got_tail - expected_tail,
        "tolerance": tol,
        "expected_tables_mib": expected_tables_mib,
        "got_tables_mib": got_tables,
        "bytes_scored": r["bytes_scored"],
        "elapsed_s": r["elapsed_s"],
        "cc": info["cc"],
        "pass": ok,
    }
    if verbose:
        print(json.dumps(out, indent=2))
        print("C1 reproduction:", "PASS" if ok else "FAIL")
    return out


if __name__ == "__main__":
    import argparse

    p = argparse.ArgumentParser()
    p.add_argument("--grow", type=int, default=None, help="override grow flag for verify")
    p.add_argument("--force-compile", action="store_true")
    args = p.parse_args()
    ensure_binary(force=args.force_compile)
    verify_c1()