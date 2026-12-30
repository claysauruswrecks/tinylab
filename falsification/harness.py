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


def decide_parity(gain: dict, max_regression: float, kill_regression: float) -> tuple[str, str]:
    """Parity verdict (issue #7 bug 3): treatment matches baseline within a margin.

    For hypotheses that should TIE the baseline (quantized / integer phases,
    lossless alternatives) rather than beat it. A clean tie has mean ~ 0 with
    above_noise False, which decide() would force to INCONCLUSIVE.

    PASS:  every gain finite AND mean >= -max_regression (no worse than the
           baseline by more than the allowed margin).
    KILL:  mean < -kill_regression, or any non-finite gain/metric (diverged arm).
    INCONCLUSIVE: the band between the pass and kill thresholds.

    gain: paired-gain dict from paired_gain() (g_s = bpb_baseline - bpb_treatment,
    > 0 means treatment better). max_regression / kill_regression are non-negative
    bpb margins with kill_regression >= max_regression. decide() is untouched.
    """
    if kill_regression < max_regression:
        raise ValueError(
            f"kill_regression ({kill_regression}) must be >= max_regression ({max_regression})"
        )
    if not all(math.isfinite(x) for x in gain["gains"]) or not math.isfinite(gain["mean"]):
        return "KILL", "non-finite metric (diverged arm)"
    m = gain["mean"]
    if m >= -max_regression:
        return "PASS", f"parity: mean gain {m:+.4f} >= -{max_regression} (within margin)"
    if m < -kill_regression:
        return "KILL", f"parity: mean gain {m:+.4f} < -{kill_regression} (regression)"
    return "INCONCLUSIVE", f"parity: mean gain {m:+.4f} in band (-{kill_regression}, -{max_regression})"


def decide_floor(verdict: str, reason: str, floor_bpb: float,
                 arm_bpbs: dict, margin: float) -> tuple[str, str]:
    """Undertrained floor guard (issue #7 task 3).

    Neural arms are only comparable to each other if they actually beat a
    simple count-model floor by >= margin bpb. If any arm in arm_bpbs fails
    to do so, the run is undertrained and the verdict downgrades to
    INCONCLUSIVE: the Q-vs-P comparison then carries no decision weight.
    When every arm clears the floor, (verdict, reason) is returned unchanged
    (the floor guard never upgrades a verdict).

    arm_bpbs maps arm name -> mean test bpb (lower is better). Verdict
    literals stay in this module, never in test modules — the same
    scrub-safe convention the math-gate path follows by routing through
    decide().
    """
    short = {n: b for n, b in arm_bpbs.items() if b > floor_bpb - margin}
    if short:
        detail = ", ".join(f"{n}={arm_bpbs[n]:.4f}" for n in sorted(short))
        return "INCONCLUSIVE", (
            f"undertrained: {detail} bpb do not beat floor {floor_bpb:.4f} "
            f"by >={margin} (was {verdict}: {reason})")
    return verdict, reason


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


def _sanitize_non_finite(obj):
    """Recursively replace non-finite floats with None; report whether any were found.

    Returns (sanitized, had_non_finite). nan / inf / -inf become None (JSON null)
    so the strict json.dumps(allow_nan=False) in finish() can serialize a diverged
    or single-seed payload instead of crashing before the verdict is recorded
    (issue #7 bug 2). Matches the module-local _sanitize pattern used by K19/K20,
    plus the had_non_finite flag the K6 guard needs.
    """
    had = False
    if isinstance(obj, float):
        if math.isfinite(obj):
            return obj, False
        return None, True
    if isinstance(obj, dict):
        out = {}
        for k, v in obj.items():
            sv, h = _sanitize_non_finite(v)
            out[k] = sv
            had = had or h
        return out, had
    if isinstance(obj, (list, tuple)):
        items = []
        for v in obj:
            sv, h = _sanitize_non_finite(v)
            items.append(sv)
            had = had or h
        return (type(obj)(items) if isinstance(obj, tuple) else items), had
    return obj, False


def wall_tok_s(n_tokens: int, seconds: float) -> float:
    """Tokens per wall-clock second — the project north star (issue #7 task 4).

    Used by the neural tests (K19/K20) to stamp train and inference throughput
    into their result JSON under a fixed thread count. Returns nan when seconds
    is not positive; finish()'s sanitizer turns that into JSON null.
    """
    return n_tokens / seconds if seconds > 0 else float("nan")


def wall_tok_s_by_arm(arm_train_s: dict, arm_infer_s: dict,
                      train_tokens: int, infer_tokens: int,
                      threads: int) -> dict:
    """Per-arm wall tok/s block (issue #7 review items 1-4).

    K20 compares three arms (Q / P149 / P64) and Q-vs-P speed is a core
    result, so each arm is timed separately and reported as
    ``{arm: {train_tok_s, infer_tok_s, threads}}``. K19 uses the same shape
    with a single ``net`` arm.

    Contract (the four review items, enforced here so K19/K20 stay thin):
    - item 1: ``arm_train_s`` / ``arm_infer_s`` carry RAW perf_counter seconds
      (aggregated over seeds before the call). Rounding happens only on the
      final tok/s below — never on the seconds — so a 0.2 s window can no
      longer quantize into a fake 327680 tok/s.
    - item 3: ``train_tokens`` must already include the training epochs
      (``EPOCHS * len(train)``), matching what the arm actually processed.
    - item 4: ``threads`` is stamped inside every entry, not only in ``env``.
    A non-positive duration yields a non-finite rate that finish()'s
    sanitizer records as JSON null.
    """
    return {
        arm: {
            "train_tok_s": round(wall_tok_s(train_tokens, arm_train_s[arm]), 1),
            "infer_tok_s": round(wall_tok_s(infer_tokens, arm_infer_s[arm]), 1),
            "threads": threads,
        }
        for arm in arm_train_s
    }


def finish(name: str, payload: dict, verdict: str, reason: str) -> NoReturn:
    """The ONLY exit path for a test: write JSON, print VERDICT, sys.exit.

    - Non-finite metrics are sanitized to JSON null and flagged
      (had_non_finite) instead of crashing the run (issue #7 bug 2): a
      diverged KILL or single-seed INCONCLUSIVE still writes valid JSON
      and exits cleanly.
    - K6 NaN-PASS guard: a non-finite metric can never silently PASS —
      finish() raises if the payload had non-finite values and the
      verdict is PASS.
    - Stamps verdict, verdict_reason, kill (back-compat boolean), git
      commit and thread counts.
    - Exits with EXIT[verdict]: 0 (PASS), 1 (KILL), 3 (INCONCLUSIVE).
    """
    if verdict not in EXIT:
        raise ValueError(f"unknown verdict {verdict!r}; expected one of {sorted(EXIT)}")
    RESULTS.mkdir(parents=True, exist_ok=True)
    payload = dict(payload)
    # Issue #7 bug 2: sanitize non-finite floats to null BEFORE the strict
    # json.dumps and record whether any were replaced. A diverged (KILL) or
    # single-seed (INCONCLUSIVE) run now writes valid JSON instead of
    # crashing here before the verdict is recorded.
    payload, had_non_finite = _sanitize_non_finite(payload)
    payload |= {
        "verdict": verdict,
        "verdict_reason": reason,
        "kill": verdict == "KILL",
        "had_non_finite": had_non_finite,
        "git_commit": git_sha(),
        "env": log_env(),
        "elapsed_s": round(payload.get("elapsed_s", 0.0), 3),
    }
    # K6 NaN-PASS guard: never let a non-finite metric silently PASS. KILL
    # and INCONCLUSIVE runs still write the valid JSON above; only PASS is
    # refused.
    if had_non_finite and verdict == "PASS":
        raise ValueError(
            "finish: refusing PASS with non-finite metrics in payload "
            "(K6 NaN-PASS guard)"
        )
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
    # Issue #7 bug 2: sanitizer replaces non-finite floats with None + flags them.
    s, had = _sanitize_non_finite({"a": float("nan"), "b": [1.0, float("inf"), -float("inf")], "c": 2.0})
    assert had and s["a"] is None and s["b"] == [1.0, None, None] and s["c"] == 2.0
    s2, had2 = _sanitize_non_finite({"x": 1.0, "y": [2.0]})
    assert not had2 and s2 == {"x": 1.0, "y": [2.0]}
    print("  _sanitize_non_finite ok")
    # Issue #7 bug 3: parity verdict helper (decide() untouched).
    gp_tie = paired_gain([3.10, 3.12, 3.09], [3.10, 3.12, 3.09])
    vp, rp = decide_parity(gp_tie, max_regression=0.03, kill_regression=0.05)
    assert vp == "PASS", vp
    gp_reg = paired_gain([3.10, 3.12, 3.09], [3.20, 3.22, 3.19])
    vr, rr = decide_parity(gp_reg, max_regression=0.03, kill_regression=0.05)
    assert vr == "KILL", vr
    gp_nan = paired_gain([3.10, 3.12, float("nan")], [3.05, 3.07, 3.04])
    vn, rn = decide_parity(gp_nan, max_regression=0.03, kill_regression=0.05)
    assert vn == "KILL" and "non-finite" in rn, vn
    gp_band = paired_gain([3.10, 3.12, 3.09], [3.14, 3.16, 3.13])
    vb, rb = decide_parity(gp_band, max_regression=0.03, kill_regression=0.05)
    assert vb == "INCONCLUSIVE", vb
    print("  decide_parity ok (tie PASS / regression KILL / nan KILL / band INCONCLUSIVE)")
    # Issue #7 review items 1-4: per-arm wall tok/s structure. Raw seconds in,
    # rounded tok/s out, threads stamped per entry, non-positive -> null.
    block = wall_tok_s_by_arm({"Q": 0.1, "P": 0.2}, {"Q": 0.05, "P": 0.1},
                              train_tokens=1000, infer_tokens=500, threads=12)
    assert set(block) == {"Q", "P"}
    assert block["Q"] == {"train_tok_s": 10000.0, "infer_tok_s": 10000.0, "threads": 12}
    assert block["P"]["train_tok_s"] == 5000.0 and block["P"]["infer_tok_s"] == 5000.0
    zb = wall_tok_s_by_arm({"Q": 0.0}, {"Q": -1.0}, 100, 100, 12)
    zs, zhad = _sanitize_non_finite(zb)
    assert zhad and zs["Q"]["train_tok_s"] is None and zs["Q"]["infer_tok_s"] is None
    print("  wall_tok_s_by_arm ok (per-arm structure / raw-seconds / null on 0s)")
    print("OK")