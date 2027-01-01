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

Slice 4a (this file) holds the pure pieces:
    * position-bucket bpb scoring with the join-offset exclusion (S5);
    * the timing-hygiene repeat wrapper (warm-up + >=3 timed, median/spread);
    * the non-smoke gate.

The model-dependent runners — prefill / decode timers, the per-phase peak-RSS
child runner (M4/N1), the multi-key needle builder (M5), the chunked memory
logit scorer (S6), and the two-path decode runner over ``tinylab/infer.py`` —
build on these and land in later Task-4 slices.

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
    "metrics_enabled",
    "bucket_label",
    "buckets_for_tier",
    "join_excluded_mask",
    "bucket_bpb",
    "timed_repeats",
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