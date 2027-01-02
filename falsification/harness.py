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

# Make the repo root importable when this file is run directly as a script
# (python falsification/harness.py runs its self-test that way); a no-op
# when imported as part of the falsification package. Same pattern as
# run_all.py.
_REPO_ROOT = str(Path(__file__).resolve().parent.parent)
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)

from falsification import tiers as _tiers  # noqa: E402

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

# Tier status values a result can carry (issue #17 task 2, plan §2.6 rule 5
# and §2.7 edge rule). "ok" means the tier ran cleanly; every other value
# means the tier did NOT produce a usable measurement and counts as
# INCONCLUSIVE in verdict combination.
TIER_STATUSES = ("ok", "not_applicable", "timeout", "oom", "untrained")

# The tiers whose verdicts combine into the production verdict (plan §2.7
# rule 3). The 1m tier is the bonus: reported separately, never changes the
# production verdict (plan §2.7 rule 4). These names index into
# falsification.tiers.TIERS (the single source of truth for the tier table).
PRODUCTION_TIERS = ("16k", "128k")
BONUS_TIER = "1m"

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


def combine_tier_verdicts(tier_results: dict) -> dict:
    """Combine per-tier verdicts into the production verdict (plan §2.7).

    This is the verdict-combination helper for multi-tier runs. It does NOT
    change any existing verdict math (decide / decide_parity / decide_floor
    stay untouched) — it only combines the verdicts those functions already
    produced, one per tier.

    Input: ``tier_results`` maps tier name -> that tier's result dict. Each
    dict needs a "verdict" key ("PASS" / "KILL" / "INCONCLUSIVE") and may
    carry "tier_status" (default "ok") and "extrapolated" (default False).
    Smoke-only runs never call this helper: they keep finish()'s exit path
    unchanged (exit code = smoke verdict). Multi-tier runs exit with the
    "exit_code" returned here (plan §2.7 rule 6).

    Rules implemented (plan §2.7):
    - Rule 3: the production verdict uses the 16k + 128k tiers. KILL if
      either is KILL; PASS only if both are PASS; INCONCLUSIVE otherwise.
      A production tier missing from the input did not run, so it can never
      support PASS either (counted as INCONCLUSIVE).
    - Edge rule: a tier whose tier_status is not "ok" (not_applicable /
      timeout / oom / untrained) counts as INCONCLUSIVE in the combination.
    - Rule 4: the 1m tier is the bonus. It is reported separately and never
      changes the production verdict — a measured 1m KILL is reported but
      does not kill the production verdict.
    - §2.6 rule 3: an extrapolated result can never PASS, so a 1m PASS with
      extrapolated=True is downgraded to INCONCLUSIVE in the bonus report.
    - Rule 5: mixed results are kept as-is, never averaged away.

    Returns a dict with:
      production_verdict — "PASS" / "KILL" / "INCONCLUSIVE"
      production_reason  — human-readable explanation
      effective          — every input tier mapped to its effective verdict
                           (tier_status != "ok" folded to INCONCLUSIVE)
      bonus_1m           — the 1m bonus report ({"verdict", "note"}), or
                           None when the 1m tier did not run
      exit_code          — EXIT[production_verdict]; multi-tier runs exit
                           with this code (plan §2.7 rule 6)
    """
    effective: dict = {}
    for tier, entry in tier_results.items():
        if tier not in _tiers.TIERS:
            raise ValueError(f"combine_tier_verdicts: unknown tier {tier!r}")
        verdict = entry.get("verdict")
        if verdict not in EXIT:
            raise ValueError(
                f"combine_tier_verdicts: tier {tier!r} has unknown verdict {verdict!r}"
            )
        status = entry.get("tier_status", "ok")
        if status not in TIER_STATUSES:
            raise ValueError(
                f"combine_tier_verdicts: tier {tier!r} has unknown tier_status {status!r}"
            )
        # Edge rule (§2.7): a tier that did not run cleanly counts as
        # INCONCLUSIVE in the combination, whatever verdict it carried.
        effective[tier] = verdict if status == "ok" else "INCONCLUSIVE"

    # Rule 3: production verdict from the 16k + 128k tiers only.
    prod_detail = []
    prod_verdicts = []
    for tier in PRODUCTION_TIERS:
        if tier in effective:
            v = effective[tier]
            prod_detail.append(f"{tier}={v}")
        else:
            # The tier did not run at all: it can never support PASS either.
            v = "INCONCLUSIVE"
            prod_detail.append(f"{tier}=missing(did not run)")
        prod_verdicts.append(v)

    if any(v == "KILL" for v in prod_verdicts):
        production = "KILL"
    elif all(v == "PASS" for v in prod_verdicts):
        production = "PASS"
    else:
        production = "INCONCLUSIVE"
    production_reason = (
        f"production tiers {', '.join(prod_detail)} -> {production} "
        "(KILL if either KILL, PASS only if both PASS, else INCONCLUSIVE)"
    )

    # Rule 4: the 1m bonus is reported separately, never combined.
    bonus_1m = None
    if BONUS_TIER in tier_results:
        entry = tier_results[BONUS_TIER]
        bonus_verdict = effective[BONUS_TIER]
        note = f"1m bonus: {bonus_verdict} (reported separately, does not change the production verdict)"
        if entry.get("extrapolated", False) and bonus_verdict == "PASS":
            # §2.6 rule 3: an extrapolated value can never give PASS.
            bonus_verdict = "INCONCLUSIVE"
            note = (
                "1m bonus: INCONCLUSIVE (extrapolated results can never PASS; "
                "was PASS) — reported separately, does not change the production verdict"
            )
        bonus_1m = {"verdict": bonus_verdict, "note": note}

    return {
        "production_verdict": production,
        "production_reason": production_reason,
        "effective": effective,
        "bonus_1m": bonus_1m,
        "exit_code": EXIT[production],
    }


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


def finish(
    name: str,
    payload: dict,
    verdict: str,
    reason: str,
    tier: str = "smoke",
    tier_status: str = "ok",
    extrapolated: bool = False,
    data_rule: str | None = None,
    n_eval: int | None = None,
    overlap: dict | None = None,
    provenance: dict | None = None,
) -> NoReturn:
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

    Tier arguments (issue #17 task 2, plan section 2.7 rule 6) are
    ADDITIVE: with the defaults (tier="smoke") the smoke path writes
    results/<name>.json with exactly the fields it writes today, so
    current readers keep working. For any other tier the result is
    written to results/<name>__<tier>.json and additionally stamped
    with tier, context_length, tier_status, extrapolated, data_rule,
    n_eval and the overlap/provenance numbers the test supplies.
    A tier that did not run cleanly (tier_status not "ok") is recorded
    as INCONCLUSIVE and exits 3 — never PASS (plan section 2.6 rule 5).
    """
    if verdict not in EXIT:
        raise ValueError(f"unknown verdict {verdict!r}; expected one of {sorted(EXIT)}")
    if tier not in _tiers.TIERS:
        raise ValueError(f"unknown tier {tier!r}; expected one of {sorted(_tiers.TIERS)}")
    if tier_status not in TIER_STATUSES:
        raise ValueError(
            f"unknown tier_status {tier_status!r}; expected one of {sorted(TIER_STATUSES)}"
        )
    # A tier that did not run cleanly is always recorded as INCONCLUSIVE
    # (plan section 2.6 rule 5: "Never crash, never write PASS"). tier_status
    # timeout / oom / not_applicable / untrained means the tier produced no
    # usable measurement, so whatever verdict the caller computed is
    # overridden to INCONCLUSIVE and the exit code is 3.
    if tier_status != "ok" and verdict != "INCONCLUSIVE":
        verdict = "INCONCLUSIVE"
        reason = (
            f"tier_status={tier_status}: the tier did not run cleanly, so "
            f"its result is INCONCLUSIVE (original verdict reason: {reason})"
        )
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
    # Tier-aware output (issue #17 task 2). The smoke tier keeps the exact
    # filename and field set it has today; every other tier writes to
    # results/<name>__<tier>.json and carries the tier stamp fields.
    if tier == "smoke":
        path = RESULTS / f"{name}.json"
    else:
        spec = _tiers.TIERS[tier]
        payload |= {
            "tier": tier,
            "context_length": spec.context_length,
            "tier_status": tier_status,
            "extrapolated": bool(extrapolated),
            "data_rule": data_rule,
            "n_eval": n_eval if n_eval is not None else _tiers.N_EVAL,
            "overlap": overlap,
            "provenance": provenance,
        }
        path = RESULTS / f"{name}__{tier}.json"
    path.write_text(json.dumps(payload, indent=2, allow_nan=False))
    print(f"\n  VERDICT: {verdict} — {reason}")
    print(f"  results written to {path}")
    # tier_status != "ok" already forced verdict to INCONCLUSIVE above, so
    # EXIT[verdict] is 3 for any tier that did not run cleanly (plan
    # section 2.6 rule 5) and the smoke verdict's code otherwise.
    sys.exit(EXIT[verdict])


def write_tier_failure(
    name: str,
    tier: str,
    tier_status: str,
    reason: str,
    *,
    path=None,
    data_rule: str | None = None,
    n_eval: int | None = None,
    budget: dict | None = None,
    report: dict | None = None,
    extra: dict | None = None,
):
    """Persist the INCONCLUSIVE record for a tier whose child died (M4).

    Plan section 2.6 rule 5: a tier that hits its time budget or memory
    limit is written as INCONCLUSIVE with tier_status "timeout" or "oom" —
    never a crash, never PASS. ``run_phase_in_child`` already classifies the
    death, but a caller that deletes the stale result file before spawning
    (so a previous run is never misread) is left with NO file when the child
    dies. This writes that missing record.

    It mirrors ``finish()``'s tier stamp shape but deliberately does NOT
    print a VERDICT line or ``sys.exit`` — the caller is usually mid-loop
    over several tiers and must keep going. ``finish()`` is untouched, so
    the smoke path and every other test's exit behaviour are unchanged.

    Args:
        name: test name (the result filename stem, e.g. "k4_big_hybrid").
        tier: tier name; must be a known tier (used for the context_length
            stamp and the default output path).
        tier_status: "timeout" or "oom" (any TIER_STATUSES value is allowed;
            the verdict is forced to INCONCLUSIVE regardless).
        reason: human-readable explanation of the death.
        path: output file; defaults to ``RESULTS/<name>__<tier>.json``
            (the smoke tier, if ever passed, uses ``RESULTS/<name>.json``).
        data_rule / n_eval / budget / report / extra: optional stamps merged
            into the record. ``budget`` records the time/RSS limits so the
            plan section 2.6 rule 4 multiples are reproducible from the
            result file; ``report`` is the child report (peak RSS, exitcode).

    Returns:
        The path written.
    """
    if tier not in _tiers.TIERS:
        raise ValueError(f"write_tier_failure: unknown tier {tier!r}")
    if tier_status not in TIER_STATUSES:
        raise ValueError(
            f"write_tier_failure: unknown tier_status {tier_status!r}; "
            f"expected one of {sorted(TIER_STATUSES)}"
        )
    if path is None:
        if tier == "smoke":
            path = RESULTS / f"{name}.json"
        else:
            path = RESULTS / f"{name}__{tier}.json"
    payload: dict = {
        "test": name,
        "tier_request": tier,
        "verdict": "INCONCLUSIVE",
        "verdict_reason": (
            f"tier_status={tier_status}: the tier child did not produce a "
            f"result ({reason}); recorded INCONCLUSIVE per plan section 2.6 "
            "rule 5"
        ),
        "kill": False,
        "had_non_finite": False,
        "tier": tier,
        "context_length": _tiers.TIERS[tier].context_length,
        "tier_status": tier_status,
        "extrapolated": False,
        "data_rule": data_rule,
        "n_eval": n_eval if n_eval is not None else _tiers.N_EVAL,
        "git_commit": git_sha(),
        "env": log_env(),
        "elapsed_s": 0.0,
    }
    if budget is not None:
        payload["budget"] = budget
    if report is not None:
        payload["peak_rss_bytes"] = report.get("peak_rss_bytes")
        payload["child_exitcode"] = report.get("exitcode")
    if extra:
        payload |= extra
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(payload, indent=2, allow_nan=False))
    return path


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