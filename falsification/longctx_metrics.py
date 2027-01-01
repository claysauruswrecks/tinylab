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
      the metric-3 path_status contract (ok / signal / error / timeout);
    * 4d — the multi-key needle / NIAH probe pieces (M5): needle depths,
      passkey generation, the continuous paired answer-byte bpb gate, the
      Wilson interval for the secondary recall number, and the positive /
      negative control constants;
    * 4e — the generic prefill / decode throughput timers (§2.5 metrics 2 & 3):
      warm-up + >=3 timed repeats via ``timed_repeats``, tok/s conversion, and
      the S2 1M step protocol (tok/s = 1 / median step time);
    * 4f — the decode two-path runner: runs BOTH decode paths each in its own
      N2 child, times them with the generic timers, and flows the timing back
      through a JSON verdict file; stamps the infer.py blob SHA (N5) and marks
      the default path as the baseline until #18 merges.

The remaining model-dependent runners — the needle scoring forward pass (M5),
the chunked memory logit scorer (S6), and the composition-config baseline
runner that supplies the real infer.generate callables to the two-path runner —
build on these and land in later slices. (The per-phase peak-RSS child runner,
M4/N1, already lives in ``falsification/run_all.py`` as ``run_phase_in_child``.)

Conventions (plan §2.5 "Timing hygiene", falsification-battery skill §11):
    * ``time.perf_counter``, raw seconds; round only the FINAL tok/s.
    * 1 warm-up pass, then >= 3 timed repeats; report median and spread.
    * time only model work — diagnostics run OUTSIDE the timed region.
"""
from __future__ import annotations

import math
import random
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
    "NEEDLE_DEPTHS",
    "NEEDLE_PAIRS_PER_WINDOW",
    "NEEDLE_PASSKEY_BYTES",
    "NEEDLE_CUE",
    "NEEDLE_POSITIVE_CONTROL_OFFSET",
    "K4_BIG_RECEPTIVE_FIELD_BYTES",
    "needle_depths",
    "generate_passkeys",
    "paired_answer_bpb",
    "wilson_interval",
    "TOK_S_ROUNDED_DP",
    "time_prefill",
    "time_decode",
    "time_decode_steps",
    "read_decode_verdict",
    "run_decode_two_path",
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


# ---------------------------------------------------------------------------
# §2.5 metric 6 (M5) — multi-key needle / NIAH probe pieces.
#
# The probe embeds several random key/value "needles" at known depths and
# scores recall with a CONTINUOUS PAIRED metric: answer-byte bpb of the true
# passkey minus the answer-byte bpb of the same prompt where the embedded
# passkey is a DIFFERENT random key (expected null 0), paired by seed and
# window. Binary recall is a secondary number with a Wilson interval, never
# the gate. Runs on long tiers only — smoke stays bit-identical (metrics_enabled
# is False there, so none of this executes at smoke).
# ---------------------------------------------------------------------------

# Needle depths as a fraction of the tier length L (10% / 50% / 90%).
NEEDLE_DEPTHS: tuple[float, ...] = (0.10, 0.50, 0.90)

# RULER-style multi-key NIAH: 8 key/value pairs per window, so 4 windows give
# 32 recall samples per depth instead of the 12 that made the old binary gate
# powerless (plan §2.5 metric 6, M5).
NEEDLE_PAIRS_PER_WINDOW = 8

# Each passkey is 8 random bytes; NEEDLE_CUE is the fixed byte string that
# follows the needles and triggers the recall (identical across arms).
NEEDLE_PASSKEY_BYTES = 8
NEEDLE_CUE = b"PASSKEY:"

# Positive control: a needle placed INSIDE the model's receptive window (32
# bytes before the cue) proves the probe can detect recall at all.
NEEDLE_POSITIVE_CONTROL_OFFSET = 32

# Negative control (N4): K4-big's net is 3 SWA layers with window 64, so its
# receptive field is 3 * 64 = 192 bytes (+ order-5 memory). A needle at 10%
# depth of 16k (1638 B) is out of reach by construction, so K4-big is the
# declared expected-null (negative) control for long needles.
K4_BIG_RECEPTIVE_FIELD_BYTES = 3 * 64


def needle_depths(seq_len: int) -> tuple[int, ...]:
    """Byte offsets for the needle depths (10% / 50% / 90% of L).

    One integer offset per entry in :data:`NEEDLE_DEPTHS`, in order, computed
    as ``floor(depth * seq_len)`` so they are deterministic and land inside the
    sequence. The runner places the multi-key needles at these offsets.
    """
    if seq_len <= 0:
        raise ValueError(f"seq_len must be positive, got {seq_len}")
    return tuple(int(depth * seq_len) for depth in NEEDLE_DEPTHS)


def generate_passkeys(n_pairs: int, rng: random.Random | None = None) -> list[bytes]:
    """Generate ``n_pairs`` distinct random passkeys of NEEDLE_PASSKEY_BYTES.

    ``rng`` makes the result reproducible (tests pass a seeded Random). The
    wrong-key control draws from this too, so the "wrong" key is a genuinely
    different random key in the same slot, never a near-miss of the true one.
    """
    if n_pairs < 1:
        raise ValueError(f"n_pairs must be >= 1, got {n_pairs}")
    rng = rng if rng is not None else random.Random()
    passkeys: list[bytes] = []
    seen: set[bytes] = set()
    while len(passkeys) < n_pairs:
        key = bytes(rng.getrandbits(8) for _ in range(NEEDLE_PASSKEY_BYTES))
        if key not in seen:
            seen.add(key)
            passkeys.append(key)
    return passkeys


def paired_answer_bpb(true_bpb: float, wrong_key_bpb: float) -> float:
    """Continuous paired needle gate (§2.5 metric 6, M5).

    Returns ``true_bpb - wrong_key_bpb``. The true prompt embeds the real
    passkey; the wrong-key prompt embeds a DIFFERENT random key in the same
    slot, so a model with no long-range recall scores the answer bytes equally
    poorly in both arms and the difference is 0 (the expected null). A model
    that recalls the true passkey predicts its bytes better, making the
    difference negative. Binary recall is secondary and never the gate.
    """
    return true_bpb - wrong_key_bpb


def wilson_interval(successes: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Wilson score interval for a binomial proportion (secondary recall CI).

    Returns ``(lower, upper)``. Used ONLY for the secondary binary-recall
    number; the gate is the continuous paired metric, never this interval. At
    0/12 the 95% upper bound is ~0.24, which is exactly why 12 binary samples
    cannot separate arms and the metric was redesigned as continuous (M5).
    """
    if n <= 0:
        raise ValueError(f"n must be positive, got {n}")
    if not 0 <= successes <= n:
        raise ValueError(f"successes must be in [0, n], got {successes}/{n}")
    p = successes / n
    z2 = z * z
    denom = 1.0 + z2 / n
    center = (p + z2 / (2.0 * n)) / denom
    margin = (z / denom) * math.sqrt(p * (1.0 - p) / n + z2 / (4.0 * n * n))
    # Clamp to [0, 1]: a proportion's confidence interval cannot leave the valid
    # range; floating point can nudge a bound a hair outside it at k=0 / k=n.
    return (max(0.0, center - margin), min(1.0, center + margin))


# ---------------------------------------------------------------------------
# §2.5 metrics 2 & 3 — prefill and decode throughput timers.
#
# Both wrap ONE model-work callable in the timing-hygiene protocol (1 warm-up,
# >= 3 timed repeats, median + spread, via timed_repeats) and convert the
# median seconds to tok/s. The timed region wraps ONLY the model callable, so
# diagnostics (causality, overlap, needle setup, ...) run outside it and can
# never inflate the reported throughput (rule #11). Raw seconds stay unrounded;
# only the final tok/s is rounded, per the timing-hygiene rule.
#
# These are the GENERIC timers the harness provides. The model-specific wiring
# — which forward / generate callable to pass, the pinned greedy decode kwargs,
# the recurrent vs default path split, and the #18 INCONCLUSIVE handling —
# lands in the two-path decode runner slice, NOT here, so these stay pure.
# ---------------------------------------------------------------------------

# tok/s rounding precision (4 dp). Matches the codebase's bpb convention and is
# far finer than any real decode cadence, so it never changes a comparison.
TOK_S_ROUNDED_DP = 4


def _throughput(fn, n_tokens: int, *, warmup: int, repeats: int, metric: str) -> dict:
    """Shared core for the prefill / decode timers.

    Runs ``fn`` (model work ONLY) under the timing-hygiene protocol and returns
    the result block with ``tok_s = n_tokens / median_s``. ``fn`` is the only
    thing timed; any diagnostics the runner does stay outside this call.
    """
    stats = timed_repeats(fn, warmup=warmup, repeats=repeats)
    median_s = stats["median_s"]
    tok_s = (
        round(n_tokens / median_s, TOK_S_ROUNDED_DP) if median_s > 0 else None
    )
    return {
        "metric": metric,
        "n_tokens": n_tokens,
        "median_s": median_s,
        "spread_s": stats["spread_s"],
        "times_s": stats["times_s"],
        "repeats": stats["repeats"],
        "warmup": stats["warmup"],
        "tok_s": tok_s,
    }


def time_prefill(forward_fn, n_tokens: int, *, warmup: int = 1, repeats: int = 3) -> dict:
    """Metric 2 — prefill tok/s: ONE forward pass over an n_tokens prompt.

    ``forward_fn`` must do only the forward pass (model work); diagnostics run
    outside. Wrapped in the timing-hygiene protocol; ``tok_s = n_tokens /
    median_s``.
    """
    if n_tokens <= 0:
        raise ValueError(f"n_tokens must be positive, got {n_tokens}")
    return _throughput(
        forward_fn, n_tokens, warmup=warmup, repeats=repeats, metric="prefill"
    )


def time_decode(decode_fn, n_tokens: int, *, warmup: int = 1, repeats: int = 3) -> dict:
    """Metric 3 — decode tok/s: generate n_tokens via the model's sequential
    decode path (whatever path the model exposes).

    ``decode_fn`` must do only the decode (model work); diagnostics run outside.
    Wrapped in the timing-hygiene protocol; ``tok_s = n_tokens / median_s``.
    The decode kwargs (greedy / temperature 0, no EOS stop, fixed
    max_new_tokens) are pinned by the CALLER so every repeat emits exactly
    n_tokens.
    """
    if n_tokens <= 0:
        raise ValueError(f"n_tokens must be positive, got {n_tokens}")
    return _throughput(
        decode_fn, n_tokens, warmup=warmup, repeats=repeats, metric="decode"
    )


def time_decode_steps(step_fn, *, steps: int = 8, warmup: int = 1) -> dict:
    """S2 — the 1M decode protocol: time ``steps`` individual decode steps after
    warm-up and report ``tok_s = 1 / median(step time)``.

    Used at 1M (and any tier where generating the full N-token batch three or
    more times would blow the time budget). ``step_fn`` must do exactly ONE
    sequential decode step (model work only). The step count is stated in the
    result (S2) so a reader can see the protocol that produced the number.
    """
    if steps < 3:
        raise ValueError("S2 step protocol needs >= 3 timed steps")
    stats = timed_repeats(step_fn, warmup=warmup, repeats=steps)
    median_s = stats["median_s"]
    tok_s = round(1.0 / median_s, TOK_S_ROUNDED_DP) if median_s > 0 else None
    return {
        "metric": "decode",
        "protocol": "s2_steps",
        "steps": steps,
        "median_s": median_s,
        "spread_s": stats["spread_s"],
        "times_s": stats["times_s"],
        "repeats": stats["repeats"],
        "warmup": stats["warmup"],
        "tok_s": tok_s,
    }


# ---------------------------------------------------------------------------
# §2.5 metric 3 — the decode two-path runner (the §2.5 decision, Task 4).
#
# Times BOTH decode paths — the default full-prefix path (use_recurrent=False)
# and the recurrent path (use_recurrent=True) — each isolated in its own child
# process. A child killed by a signal (OOM) is INCONCLUSIVE because no exception
# reaches the parent (N2); an in-process exception writes path_status "error"
# (M1).
#
# N5 scoping: until #18 merges, the DEFAULT-path timing is the valid baseline,
# stamped with the infer.py blob SHA (infer_blob_sha); the recurrent path and
# generated-token quality are INCONCLUSIVE. Both paths still run so the record
# shows what was attempted and why it is inconclusive.
#
# Timing flow-back: run_phase_in_child carries peak RSS + tier_status but NOT
# the child fn's return value (the child reports only {peak_rss_raw, pid,
# error} over a queue). So the child's timing result travels back through a
# JSON verdict file — the verdict channel — which the parent reads after the
# child exits. This matches the standing decision: the verdict channel is the
# written JSON, not the child exit code.
#
# This is the MODEL-INDEPENDENT orchestration. Supplying the real infer.generate
# callables (the composition-config baseline runner) is a Task 5 concern; the
# caller hands in the two zero-arg, picklable decode callables.
# ---------------------------------------------------------------------------


def _decode_child_worker(
    decode_fn,
    verdict_path: str,
    *,
    n_tokens: int,
    steps_protocol: bool = False,
    steps: int = 8,
    warmup: int = 1,
    repeats: int = 3,
) -> None:
    """Run the timed decode in the child and write the verdict to verdict_path.

    Module-level so the spawn context can re-import it. ``decode_fn`` is the
    zero-arg model-work callable (the pinned greedy generate for ONE path).

    On success the verdict is ``{"ok": True, "timing": {...}}``. On failure the
    exception is recorded as ``{"ok": False, "error": ...}`` and then RE-RAISED,
    so run_phase_in_child still records the error and decode_path_status maps
    the path to status "error" (M1). A verdict write that fails never masks the
    original exception.
    """
    import json

    try:
        if steps_protocol:
            timing = time_decode_steps(decode_fn, steps=steps, warmup=warmup)
        else:
            timing = time_decode(decode_fn, n_tokens, warmup=warmup, repeats=repeats)
        verdict = {"ok": True, "timing": timing}
    except Exception as exc:  # noqa: BLE001 - record, then re-raise (M1)
        try:
            with open(verdict_path, "w", encoding="utf-8") as fh:
                json.dump({"ok": False, "error": f"{type(exc).__name__}: {exc}"}, fh)
        except OSError:
            pass  # a bad verdict path must not mask the original exception
        raise
    with open(verdict_path, "w", encoding="utf-8") as fh:
        json.dump(verdict, fh)


def read_decode_verdict(verdict_path: str) -> dict | None:
    """Read a child decode verdict file; ``None`` when missing or corrupt.

    The verdict channel is the written JSON (not the child exit code), so a
    missing or unparseable verdict simply means "no timing to report" — the
    path_status from decode_path_status is the authoritative outcome.
    """
    import json

    try:
        with open(verdict_path, encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) else None


def run_decode_two_path(
    default_decode_fn,
    recurrent_decode_fn,
    *,
    n_tokens: int,
    infer_path: str,
    verdict_dir: str,
    steps_protocol: bool = False,
    steps: int = 8,
    warmup: int = 1,
    repeats: int = 3,
    timeout_s: float | None = None,
) -> dict:
    """Task 4 decode two-path: time BOTH decode paths, each in its own child.

    ``default_decode_fn`` and ``recurrent_decode_fn`` are zero-arg, picklable
    model-work callables (the pinned greedy ``infer.generate`` for each path).
    Each runs inside ``run_decode_path`` (the N2 child wrapper), so a child
    killed by OOM/timeout is INCONCLUSIVE rather than a crash, and an in-process
    exception becomes path_status "error" (M1).

    The per-path timing travels back through a JSON verdict file (the verdict
    channel); ``timing`` is ``None`` whenever the child died or raised.

    Returns a combined payload: per-path child result + path_status + timing,
    plus the ``infer.py`` blob SHA stamp (N5) and the ``#18`` issue link.
    ``baseline_path`` is ``"default"`` — until #18 merges the default-path
    timing is the only valid baseline (N5).
    """
    import functools
    import os

    def run_one(decode_fn, path_name: str) -> dict:
        verdict_path = os.path.join(verdict_dir, f"decode_{path_name}_verdict.json")
        try:
            os.remove(verdict_path)  # never read a stale verdict
        except FileNotFoundError:
            pass
        worker = functools.partial(
            _decode_child_worker,
            decode_fn,
            verdict_path,
            n_tokens=n_tokens,
            steps_protocol=steps_protocol,
            steps=steps,
            warmup=warmup,
            repeats=repeats,
        )
        child_result = run_decode_path(worker, timeout_s=timeout_s)
        verdict = read_decode_verdict(verdict_path)
        timing = verdict.get("timing") if verdict and verdict.get("ok") else None
        return {"path": path_name, **child_result, "timing": timing}

    default_result = run_one(default_decode_fn, "default")
    recurrent_result = run_one(recurrent_decode_fn, "recurrent")
    return {
        "infer_blob_sha": infer_blob_sha(infer_path),
        "decode_issue_link": DECODE_ISSUE_LINK,
        "n_tokens": n_tokens,
        "protocol": "s2_steps" if steps_protocol else "timed_repeats",
        "baseline_path": "default",  # N5: default-path timing is the baseline
        "default_path": default_result,
        "recurrent_path": recurrent_result,
    }