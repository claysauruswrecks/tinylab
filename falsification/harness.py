"""Shared harness for the falsification suite (plan §4.1, .hermes/plans/hermes_cpu_falsification_plan.md).

Every test (K0-K34) follows the same rules:

- Seeds: neural tests run seeds 42, 43, 44. Memory/C tests are
  deterministic, so their three "seeds" are corpus rotations
  (MEMORY_ROTATIONS): the scored tail is different text each time.
- Paired noise rule: for each seed s, gain g_s = bpb_baseline - bpb_treatment
  (positive = treatment better). Above noise only if all g_s share a sign
  and |mean g| > 2 * std(g) / sqrt(n).
- Three verdicts: PASS (exit 0), KILL (exit 1), INCONCLUSIVE (exit 3).
  A test that returns from main() without sys.exit is an ERROR, never a PASS.
- finish() is the only exit path: it writes results/<name>.json with
  allow_nan=False (a NaN crashes the run instead of being written — the
  K6 NaN-PASS bug), stamps git commit + thread counts, and exits.

Hygiene helpers every test should call (plan §9 checklist):
  assert_split   — train is not test, overlap < 0.01, logged
  assert_causal  — changing byte t+1 leaves logits at <= t unchanged
  assert_mixing  — changing byte t-5 DOES change logits at t
  count_params / param_ratio / memory_bytes / corpus_sha256 / bpb

Usage:
    from falsification.harness import SEEDS, paired_gain, decide, finish

    gains = [paired_gain(base_bpb_per_seed, treat_bpb_per_seed)]
    verdict, reason = decide(g, pass_at=0.005, kill_below=0.0)
    finish("k19_context_mixer", payload, verdict, reason)
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import statistics
import subprocess
import sys
import time
from pathlib import Path
from typing import Callable, NoReturn

RESULTS = Path(__file__).parent / "results"

# Neural seeds (plan §4.1). Memory/C tests use corpus rotations instead.
SEEDS = (42, 43, 44)

# Corpus rotations for deterministic memory/C tests: three book orders so
# the scored tail is different text each "seed" (plan §4.1).
MEMORY_ROTATIONS = (
    (100, 2600, 2701, 1342),
    (2600, 2701, 1342, 100),
    (2701, 1342, 100, 2600),
)

EXIT = {"PASS": 0, "KILL": 1, "INCONCLUSIVE": 3}

# Training sizes (plan §4.4).
SMOKE_TRAIN = 256 * 1024     # debug only, 1 seed
VERDICT_TRAIN = 1024 * 1024  # verdict runs, 3 seeds
CONFIRM_TRAIN = 4 * 1024 * 1024  # port confirmation, 2 seeds


# --------------------------------------------------------------------------
# Verdict machinery
# --------------------------------------------------------------------------

def paired_gain(base: list[float], treat: list[float]) -> dict:
    """Per-seed gains g_s = bpb_baseline - bpb_treatment (>0 = treatment better).

    Above noise only if all gains share a sign AND |mean| > 2*std/sqrt(n).
    """
    if len(base) != len(treat):
        raise ValueError(f"paired lengths differ: {len(base)} vs {len(treat)}")
    g = [b - t for b, t in zip(base, treat, strict=True)]
    # Never raise on non-finite data (the K6 NaN case): mean/std degrade to
    # nan/inf and decide() routes non-finite gains to KILL.
    try:
        m = statistics.fmean(g)
    except (OverflowError, ValueError):
        m = float("nan")
    if not all(math.isfinite(x) for x in g):
        s = float("inf")
    else:
        try:
            s = statistics.stdev(g) if len(g) > 1 else float("inf")
        except (ValueError, statistics.StatisticsError):
            s = float("inf")
    same = all(x > 0 for x in g) or all(x < 0 for x in g)
    return {
        "gains": g,
        "mean": m,
        "std": s,
        "above_noise": bool(same and abs(m) > 2 * s / math.sqrt(len(g))),
    }


def decide(gain: dict, pass_at: float, kill_below: float) -> tuple[str, str]:
    """Three-way verdict from a paired-gain dict (plan §4.1).

    PASS:  mean gain >= pass_at AND above noise.
    KILL:  mean gain < kill_below, or any non-finite metric (diverged arm).
    INCONCLUSIVE: everything else. Never PASS by default.
    """
    if not all(math.isfinite(x) for x in gain["gains"]) or not math.isfinite(gain["mean"]):
        return "KILL", "non-finite metric (diverged arm)"
    if gain["mean"] >= pass_at and gain["above_noise"]:
        return "PASS", f"mean gain {gain['mean']:+.4f} >= {pass_at} and above noise"
    if gain["mean"] < kill_below:
        return "KILL", f"mean gain {gain['mean']:+.4f} < {kill_below}"
    return "INCONCLUSIVE", f"mean gain {gain['mean']:+.4f}, noise rule {gain['above_noise']}"


def git_sha() -> str:
    try:
        out = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            capture_output=True, text=True, timeout=10,
            cwd=str(Path(__file__).parent.parent),
        )
        return out.stdout.strip() or "unknown"
    except Exception:
        return "unknown"


def log_env() -> dict:
    """Environment stamp for every JSON (plan §9.18-19): threads, cores, versions."""
    import platform
    env = {
        "python": platform.python_version(),
        "cpu_count": os.cpu_count(),
        "git_commit": git_sha(),
    }
    try:
        import torch
        env["torch"] = torch.__version__
        env["torch_threads"] = torch.get_num_threads()
    except ImportError:
        pass
    return env


def finish(name: str, payload: dict, verdict: str, reason: str) -> NoReturn:
    """The ONLY exit path for a test: write JSON, print VERDICT, sys.exit.

    - allow_nan=False: a NaN/inf metric crashes here instead of being
      written into the JSON (the K6 NaN-PASS bug).
    - Stamps verdict, verdict_reason, kill (back-compat boolean), git
      commit and thread counts.
    - Exits with EXIT[verdict]: PASS=0, KILL=1, INCONCLUSIVE=3.
    """
    if verdict not in EXIT:
        raise ValueError(f"unknown verdict {verdict!r}; expected one of {sorted(EXIT)}")
    RESULTS.mkdir(parents=True, exist_ok=True)
    payload = dict(payload)
    payload |= {
        "verdict": verdict,
        "verdict_reason": reason,
        "kill": verdict == "KILL",
        "git_commit": git_sha(),
        "env": log_env(),
        "elapsed_s": round(payload.get("elapsed_s", 0.0), 3),
    }
    path = RESULTS / f"{name}.json"
    path.write_text(json.dumps(payload, indent=2, allow_nan=False))
    print(f"\n  VERDICT: {verdict} — {reason}")
    print(f"  results written to {path}")
    sys.exit(EXIT[verdict])


def base_payload(
    test: str,
    description: str,
    covers: list[str],
    seeds: list[int] | tuple,
    train_bytes: int,
    test_bytes: int,
    corpus: bytes | None = None,
) -> dict:
    """Common JSON fields every test must carry (plan §4.6)."""
    p = {
        "test": test,
        "description": description,
        "covers": covers,
        "seeds": list(seeds),
        "train_bytes": train_bytes,
        "test_bytes": test_bytes,
        "env": log_env(),
        "t0": time.time(),
    }
    if corpus is not None:
        p["corpus_sha256"] = corpus_sha256(corpus)
    return p


# --------------------------------------------------------------------------
# Hygiene helpers (plan §9)
# --------------------------------------------------------------------------

def assert_split(train: bytes, test: bytes, window: int = 32, max_overlap: float = 0.01) -> float:
    """Split hygiene: train is not test, test non-empty, overlap < max_overlap.

    Returns the measured overlap fraction (logged into the JSON).
    """
    from falsification.data import overlap_fraction

    if train is test:
        raise AssertionError("assert_split: train is test (same object)")
    if len(test) == 0:
        raise AssertionError("assert_split: empty test slice")
    frac = overlap_fraction(train, test, window=window)
    if frac >= max_overlap:
        raise AssertionError(f"assert_split: overlap {frac:.4f} >= {max_overlap}")
    return frac


def assert_causal(logits_fn: Callable[[bytes], "object"], data: bytes, t: int = 64,
                  eps: float = 1e-6) -> None:
    """Causality: changing byte t+1 must not change logits at positions <= t.

    logits_fn(data) -> array-like [T, 256] where row i is the model's
    next-byte logits after seeing data[:i+1].
    """
    import numpy as np

    base = np.asarray(logits_fn(data), dtype=np.float64)
    mod = bytearray(data)
    if t + 1 >= len(mod):
        raise AssertionError("assert_causal: t+1 beyond data")
    mod[t + 1] = (mod[t + 1] + 1) % 256
    alt = np.asarray(logits_fn(bytes(mod)), dtype=np.float64)
    diff = float(np.abs(base[: t + 1] - alt[: t + 1]).max())
    if not (diff < eps):
        raise AssertionError(f"assert_causal: logits at <=t changed by {diff:.2e} >= {eps}")


def assert_mixing(logits_fn: Callable[[bytes], "object"], data: bytes, t: int = 64,
                  eps: float = 1e-4) -> None:
    """Sequence mixing: changing byte t-5 MUST change logits at t (audit root cause 2).

    A model with zero sequence mixing (predicting from byte 0 alone) fails
    this. t must be >= 5.
    """
    import numpy as np

    if t < 5:
        raise AssertionError("assert_mixing: t must be >= 5")
    base = np.asarray(logits_fn(data), dtype=np.float64)
    mod = bytearray(data)
    mod[t - 5] = (mod[t - 5] + 1) % 256
    alt = np.asarray(logits_fn(bytes(mod)), dtype=np.float64)
    diff = float(np.abs(base[t] - alt[t]).max())
    if not (diff > eps):
        raise AssertionError(
            f"assert_mixing: logits at t unchanged by byte t-5 (diff {diff:.2e} <= {eps}) "
            f"— model has no sequence mixing"
        )


def count_params(model) -> int:
    """Total trainable parameters of a torch model."""
    return sum(p.numel() for p in model.parameters() if p.requires_grad)


def param_ratio(a, b) -> float:
    """param_ratio = params(a) / params(b). Keep within ±2% unless the
    hypothesis is about fewer params (plan §9.12)."""
    pa = count_params(a) if hasattr(a, "parameters") else a
    pb = count_params(b) if hasattr(b, "parameters") else b
    return pa / pb


def memory_bytes(*sizes: int) -> int:
    """Sum of table byte sizes (tables count against the memory budget)."""
    return sum(sizes)


def corpus_sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def bpb(cost_bits: float, n_scored: int) -> float:
    """bits-per-byte = total -log2(p) / bytes actually scored (plan §9.14).

    Never divide by a constant window size (the K1 bug).
    """
    if n_scored <= 0:
        raise ValueError("bpb: nothing scored")
    return cost_bits / n_scored


if __name__ == "__main__":
    # Self-test: verdict machinery + hygiene helpers on toy data.
    sys.path.insert(0, str(Path(__file__).parent.parent))
    print("harness self-test")
    g = paired_gain([3.10, 3.12, 3.09], [3.05, 3.07, 3.04])
    print("  paired_gain:", {k: (round(v, 4) if isinstance(v, float) else v) for k, v in g.items()})
    assert g["mean"] > 0 and g["above_noise"]
    v, r = decide(g, pass_at=0.005, kill_below=0.0)
    print(f"  decide -> {v}: {r}")
    assert v == "PASS"
    g2 = paired_gain([3.10, 3.12, 3.09], [3.20, 3.22, 3.19])
    v2, r2 = decide(g2, pass_at=0.005, kill_below=0.0)
    print(f"  decide(negative) -> {v2}: {r2}")
    assert v2 == "KILL"
    g3 = paired_gain([3.10, 3.12, float("nan")], [3.05, 3.07, 3.04])
    v3, r3 = decide(g3, pass_at=0.005, kill_below=0.0)
    assert v3 == "KILL" and "non-finite" in r3
    print("  decide(nan) -> KILL ok")
    # hygiene on toy bytes (different window structure -> low overlap)
    train = bytes(range(256)) * 40
    test = bytes([(7 * i + 13) % 256 for i in range(256)]) * 40
    frac = assert_split(train, test)
    print(f"  assert_split ok (overlap {frac:.4f})")
    print("OK")