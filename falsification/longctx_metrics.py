"""Long-context tier metrics — pure, model-independent pieces (plan §2.5, Task 4).

The long-context ladder (smoke / 16k / 128k / ~1M) needs per-tier measurements
that the smoke-era falsification harness never produced: prefill / decode
throughput, per-phase peak RSS, bpb by position bucket, and a needle probe.
This module collects the parts that do NOT depend on a particular model so
they can be unit-tested on synthetic data and reused by every runner.

HARD GATE — smoke stays bit-identical (plan §2.5 metric 6, Task 4):
    Every new metric is gated to NON-SMOKE tiers. ``metrics_enabled(tier)``
    returns False for ``"smoke"`` and True otherwise; callers MUST skip all of
    this module's work at smoke. Nothing here may execute during a smoke run.

Slices landed in this file so far:
    * 4a — position-bucket bpb scoring with the join-offset exclusion (S5),
      the timing-hygiene repeat wrapper (warm-up + >=3 timed, median/spread),
      and the non-smoke gate;
    * 4b — the long-context environment stamp (§2.5 metric 7, §2.9 S1, N5);
    * 4c — the N2 decode-path wrapper: maps a child-process decode result onto
      the metric-3 path_status contract (ok / signal / error / timeout).

The remaining model-dependent runners — the prefill / decode timers, the
multi-key needle builder (M5), the chunked memory logit scorer (S6), and the
two-path decode runner over ``tinylab/infer.py`` — build on these and land in
later slices. (The per-phase peak-RSS child runner, M4/N1, already lives in
``falsification/run_all.py`` as ``run_phase_in_child``.)

Conventions (plan §2.5 "Timing hygiene", falsification-battery skill §11):
    * ``time.perf_counter``, raw seconds; round only the FINAL tok/s.
    * 1 warm-up pass, then >= 3 timed repeats; report median and spread.
    * time only model work — diagnostics run OUTSIDE the timed region.
"""
from __future__ import annotations

import statistics
import time

__all__ = [
    "POSITION_BUCKETS",
    "JOIN_EXCLUSION_BYTES",
    "BUCKET_BPB_SCOPE",
    "SMOKE_TIER",
    "ROPE_SCALING_POLICIES",
    "metrics_enabled",
    "bucket_label",
    "buckets_for_tier",
    "join_excluded_mask",
    "bucket_bpb",
    "timed_repeats",
    "extrapolation_flag",
    "infer_blob_sha",
    "longctx_env_stamp",
    "DECODE_ISSUE_LINK",
    "decode_path_status",
    "run_decode_path",
]

# ---------------------------------------------------------------------------
# §2.5 metric 5 — position buckets (absolute byte offsets), in order.
# Only buckets whose START falls inside the tier length are used for that tier
# ("use only buckets inside the tier length").
# ---------------------------------------------------------------------------
POSITION_BUCKETS: tuple[tuple[int, int], ...] = (
    (0, 64),
    (64, 1024),
    (1024, 4096),
    (4096, 16384),
    (16384, 32768),
    (32768, 65536),
    (65536, 131072),
    (131072, 262144),
    (262144, 524288),
    (524288, 1048576),
)

# §2.4 rule 5b / S5 — the first bytes right after a document join straddle two
# documents and carry no cross-document information; exclude them from scoring.
JOIN_EXCLUSION_BYTES = 64

# S5 scope label stamped on every bucket-bpb result: on joined short documents
# (and Shakespeare's separate plays) there is no information ACROSS documents,
# so bucket bpb can show "no degradation" only, never long-range gain.
BUCKET_BPB_SCOPE = "no-degradation-only"

# The tier that must stay bit-identical; no metric in this module runs there.
SMOKE_TIER = "smoke"


def metrics_enabled(tier: str) -> bool:
    """True for every tier EXCEPT smoke — the bit-identity gate.

    Callers use this to skip ALL long-context metric work at smoke so the
    smoke verdict and numbers stay byte-for-byte what they were before Task 4.
    """
    return tier != SMOKE_TIER


def bucket_label(lo: int, hi: int) -> str:
    """Human-readable, stable bucket key, e.g. ``"[64,1024)"``."""
    return f"[{lo},{hi})"


def buckets_for_tier(seq_len: int) -> list[tuple[int, int]]:
    """Buckets whose start is inside ``[0, seq_len)`` (§2.5 metric 5).

    A tier of 16384 uses ``[0,64) [64,1K) [1K,4K) [4K,16K)`` — the next bucket
    starts at 16384, which is the tier boundary, so it is excluded.
    """
    return [(lo, hi) for (lo, hi) in POSITION_BUCKETS if lo < seq_len]


def join_excluded_mask(
    n_positions: int,
    join_offsets,
    exclude: int = JOIN_EXCLUSION_BYTES,
) -> list[bool]:
    """Mask where ``True`` marks a position inside a join-exclusion region.

    For each join offset, the ``exclude`` bytes starting at that offset are
    dropped (rule 5b: don't score the first 64 bytes after a join). Offsets
    outside ``[0, n_positions)`` are clipped; a negative offset is ignored.
    """
    mask = [False] * max(0, n_positions)
    for off in join_offsets or ():
        off = int(off)
        if off < 0:
            continue
        for p in range(off, min(off + exclude, n_positions)):
            mask[p] = True
    return mask


def bucket_bpb(values, seq_len: int, join_offsets=None) -> dict:
    """Mean bpb per position bucket for one scored sequence.

    ``values`` is the per-position bpb (bits-per-byte) indexed by ABSOLUTE
    position in the scored sequence. Positions at or past ``seq_len`` are
    ignored (they are outside the tier), as is every position inside a
    join-exclusion region (rule 5b). Returns ``{bucket_label: {"mean_bpb",
    "n"}}`` for the buckets that received at least one position; the S5 scope
    label is stamped by the caller, not here.
    """
    n = len(values)
    mask = join_excluded_mask(n, join_offsets)
    acc: dict[tuple[int, int], list[float]] = {}
    for pos in range(min(n, seq_len)):
        if mask[pos]:
            continue
        v = float(values[pos])
        for lo, hi in POSITION_BUCKETS:
            if lo <= pos < hi:
                acc.setdefault((lo, hi), []).append(v)
                break
    return {
        bucket_label(lo, hi): {"mean_bpb": sum(vs) / len(vs), "n": len(vs)}
        for (lo, hi), vs in acc.items()
    }


def timed_repeats(fn, warmup: int = 1, repeats: int = 3) -> dict:
    """Run ``fn`` once untimed, then ``repeats`` timed calls; report spread.

    §2.5 timing hygiene: 1 warm-up pass, then >= 3 timed repeats, median and
    spread reported. ``fn`` must do ONLY model work — diagnostics (causality,
    overlap, needle setup, ...) run outside this wrapper. Raw ``perf_counter``
    seconds are returned unrounded; the caller rounds only the final tok/s.

    Raises ``ValueError`` if fewer than 3 timed repeats are requested, so a
    caller can never silently ship a 1- or 2-sample timing.
    """
    if repeats < 3:
        raise ValueError("timing hygiene requires >= 3 timed repeats")
    for _ in range(max(0, int(warmup))):
        fn()
    times: list[float] = []
    for _ in range(repeats):
        t0 = time.perf_counter()
        fn()
        times.append(time.perf_counter() - t0)
    return {
        "median_s": statistics.median(times),
        "spread_s": max(times) - min(times),
        "times_s": times,
        "repeats": len(times),
        "warmup": max(0, int(warmup)),
    }


# ---------------------------------------------------------------------------
# §2.5 metric 7 / §2.9 (S1) — environment stamp for long-tier results.
#
# log_env() already stamps python / cpu_count / git_commit / torch / threads.
# A long-tier result must ADD the long-context provenance that log_env() does
# not know about: the position-encoding policy, whether we are evaluating past
# the trained length, and the decode-path blob SHA (note N5). These functions
# build that extra block; the runner merges it with log_env(). harness.py is
# deliberately left untouched so the smoke payload stays byte-identical.
# ---------------------------------------------------------------------------

# §2.9 / S1 — the RoPE scaling policies a result may record. The production
# composition config applies NONE (layer-0 SWA window 64 keeps relative
# distances <= 64 and the cross-round chunk attention has no RoPE at all, so
# the length risk lives in the SSD state, not in RoPE). Global-attention arms
# (K41/K42) may need PI / NTK / YaRN when eval L exceeds trained_at.
ROPE_SCALING_POLICIES = ("none", "PI", "NTK", "YaRN")


def extrapolation_flag(trained_at: int, eval_L: int) -> bool:
    """True when evaluating beyond the trained length (``eval_L > trained_at``).

    §2.9: an extrapolated eval length is the condition under which a
    global-attention arm needs YaRN/NTK treatment; the production SWA/no-RoPE
    config records the flag but applies no scaling (its risk is SSD state).
    """
    return int(eval_L) > int(trained_at)


def infer_blob_sha(infer_path: str) -> str:
    """Git blob SHA of the inference entry point (note N5).

    N5: until #18 merges, default-path decode timing is a valid baseline but
    must be stamped with the ``infer.py`` blob SHA so a later re-baseline can
    tell whether the numbers still describe the same code. Returns the 40-hex
    ``git hash-object`` value; raises if the file is missing or the SHA is
    malformed.
    """
    import subprocess

    out = subprocess.run(
        ["git", "hash-object", infer_path],
        capture_output=True, text=True, check=True,
    )
    sha = out.stdout.strip()
    if len(sha) != 40 or any(c not in "0123456789abcdef" for c in sha):
        raise ValueError(f"unexpected blob SHA for {infer_path}: {sha!r}")
    return sha


def longctx_env_stamp(
    tier: str,
    eval_L: int,
    trained_at: int,
    rope_base: int,
    rope_scaling: str | None,
    data_rule: str,
    n_rounds: int,
    decode_path: str,
    infer_sha: str | None = None,
) -> dict:
    """Long-context provenance block merged onto each long-tier result.

    Records the §2.9 position-encoding policy, the extrapolation flag, and the
    decode-path provenance (metric 7 + note N5). ``rope_scaling`` must be one
    of :data:`ROPE_SCALING_POLICIES` or ``None`` (not applicable); anything
    else is a contract violation and raises. ``infer_sha`` may be supplied by
    the caller (e.g. computed once) or left ``None``.
    """
    if rope_scaling is not None and rope_scaling not in ROPE_SCALING_POLICIES:
        raise ValueError(
            f"rope_scaling {rope_scaling!r} not in {ROPE_SCALING_POLICIES}"
        )
    return {
        "tier": tier,
        "eval_L": int(eval_L),
        "trained_at": int(trained_at),
        "extrapolated": extrapolation_flag(trained_at, eval_L),
        "rope_base": int(rope_base),
        "rope_scaling": rope_scaling,
        "data_rule": data_rule,
        "n_rounds": int(n_rounds),
        "decode_path": decode_path,
        "infer_blob_sha": infer_sha,
    }


# ---------------------------------------------------------------------------
# §2.5 metric 3 wrapper (note N2) — decode path_status mapping.
#
# Each decode path (default full-prefix, recurrent) runs inside a child-process
# runner so a broken path is contained. run_all.run_phase_in_child already
# isolates the child and reports its outcome (tier_status / error / exitcode);
# this layer maps that result onto the metric-3 path_status contract. The tier
# never crashes on a decode problem: every outcome is a RECORDED status.
# ---------------------------------------------------------------------------

# Decode paths are broken in the production config until #18 merges (§2.5
# metric 3 hard dependency). The error path links the issue so a reader knows
# why a decode path raised instead of producing tokens.
DECODE_ISSUE_LINK = "#18"


def _signal_name(exitcode: int | None) -> str | None:
    """Signal name for a negative (signal-death) exit code, e.g. -9 -> SIGKILL.

    Returns None when the exit code is not a signal death. A signal value the
    platform's ``signal`` module does not know falls back to ``"signal N"``.
    """
    if exitcode is None or exitcode >= 0:
        return None
    import signal as _signal
    try:
        return _signal.Signals(-exitcode).name
    except ValueError:
        return f"signal {-exitcode}"


def decode_path_status(child_result: dict, issue_link: str = DECODE_ISSUE_LINK) -> dict:
    """Map a ``run_phase_in_child`` result onto the §2.5 metric-3 path_status.

    Contract (plan §2.5 metric 3, note N2) — one decode path, one child:
      * child ran clean                -> ``{"path_status": "ok"}``
      * child killed by a signal (OOM) -> ``{"path_status": "signal", "signal": name}``
      * in-process exception in child  -> ``{"path_status": "error"}`` + issue link
      * child exceeded its timeout     -> ``{"path_status": "timeout"}``

    Nothing here raises. The whole point of the wrapper is that a broken decode
    path is recorded, never propagated — the tier stays up and the result JSON
    carries the status (the §2.6 "never crash the tier" rule).
    """
    tier_status = child_result.get("tier_status")
    error = child_result.get("error")
    exitcode = child_result.get("exitcode")

    if tier_status == "ok" and error is None:
        return {"path_status": "ok", "signal": None, "error": None, "issue_link": None}
    if tier_status == "oom":
        # Signal death (e.g. the OOM killer's SIGKILL). No exception reaches
        # the parent (N2); the negative exit code carries the signal number.
        return {
            "path_status": "signal",
            "signal": _signal_name(exitcode),
            "error": error,
            "issue_link": None,
        }
    if tier_status == "timeout":
        return {"path_status": "timeout", "signal": None, "error": error, "issue_link": None}
    # tier_status == "ok" but the child reported an error: an in-process
    # exception (or a child that exited without reporting). Either way the
    # decode path did not complete in-process; #18 tracks the decode breakage.
    return {
        "path_status": "error",
        "signal": None,
        "error": error,
        "issue_link": issue_link,
    }


def run_decode_path(
    decode_fn,
    args=(),
    timeout_s: float | None = None,
    issue_link: str = DECODE_ISSUE_LINK,
) -> dict:
    """Run one decode path in a fresh child and record its path_status (N2).

    Wraps :func:`falsification.run_all.run_phase_in_child` so the decode path is
    isolated: an OOM kill, an in-process exception, or a timeout becomes a
    ``path_status`` value instead of a crash that would take the tier down. The
    child's own peak RSS (metric 4) and exit code pass through unchanged.

    ``decode_fn`` must be picklable (module-level function or
    ``functools.partial``) because the spawn context re-imports it in the child.
    """
    # Lazy import: keeps this module import-light (run_all pulls in torch).
    from falsification.run_all import run_phase_in_child

    child_result = run_phase_in_child(decode_fn, args, timeout_s=timeout_s)
    status = decode_path_status(child_result, issue_link=issue_link)
    return {**child_result, **status}