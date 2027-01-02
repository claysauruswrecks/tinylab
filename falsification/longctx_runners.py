"""Model-dependent long-context runners (plan §2.5, issue #17 review item M1).

``falsification/longctx_metrics.py`` collects the PURE, model-independent
pieces (needle generation, the paired-bpb gate, Wilson intervals, the timing
hygiene wrappers, bucket bpb). Those are unit-tested on synthetic data and must
stay that way. This module is the other half: the RUNNERS that need a real
model and turn those pieces into the per-tier numbers the long-context ladder
reports.

Why this file exists (review M1): before this slice, every one of the 48
``longctx_metrics`` imports in the tree was test-side — the K4-big runner never
called a single metric, so the "long-context" tiers reported a bpb and nothing
else. The plan (§2.5 metric 6 / M1, and §5 Task 4) is explicit that quality is
scored with **teacher-forced logits, not generate output**, and that the needle
probe is a CONTINUOUS PAIRED metric, never a binary gate.

Runners landed here so far
--------------------------
* ``score_answer_bpb``      — the shared teacher-forced answer-byte bpb core.
* ``build_needle_window``   — lays out one needle window (needle at depth,
  fixed cue, answer at the tail).
* ``needle_recall_probe``   — the multi-key NIAH needle probe (metric 6 / M5):
  per depth, the paired gate ``answer-byte bpb(true key) - (wrong key)`` with
  expected null 0, plus the in-receptive-field positive control and the
  secondary binary-recall number with a Wilson interval.
* ``composition_decode_fn`` / ``make_composition_decode_pair`` — the
  composition-config decode runner (metric 3 / Task 4, M2): the real
  ``infer.generate`` callables that feed ``run_decode_two_path``. The model is
  rebuilt INSIDE each spawn child from a picklable config DUMP (the model is
  never pickled), lazily on the untimed warm-up call so the rebuild stays out
  of the timed region.

Still to land (later R3 increments): the chunked memory-logit scorer (S6) —
``precompute_mem_logits`` allocates ``(n, 256)`` float32 (1 KiB/byte), so a
long held-out slice must be scored in chunks to bound peak RSS. It is
deliberately NOT guessed here; its chunking spec is confirmed against plan
§2.5 metric 4 before it lands.

Hard gate (plan §2.5 metric 6, falsification-battery skill §11)
---------------------------------------------------------------
The needle probe runs on LONG tiers only. ``metrics_enabled("smoke")`` is
False, so the caller MUST NOT invoke any of this at smoke — the smoke tier
stays bit-identical. Nothing here may execute during a smoke run.
"""
from __future__ import annotations

import math
import random

import torch
import torch.nn.functional as F

from falsification.longctx_metrics import (
    NEEDLE_CUE,
    NEEDLE_PAIRS_PER_WINDOW,
    NEEDLE_PASSKEY_BYTES,
    NEEDLE_POSITIVE_CONTROL_OFFSET,
    generate_passkeys,
    needle_depths,
    paired_answer_bpb,
    wilson_interval,
)

__all__ = [
    "score_answer_bpb",
    "build_needle_window",
    "needle_recall_probe",
    "composition_decode_fn",
    "make_composition_decode_pair",
    "_build_decode_context",
]

_LN2 = math.log(2)


# ---------------------------------------------------------------------------
# Teacher-forced scoring core (plan §2.5 metric 6 / M1: "teacher-forced logits,
# not generate output"). Mirrors k4_hybrid.train_and_eval's eval loop EXACTLY:
# the model sees the window as one chunk, position t predicts token t+1, and we
# accumulate log-probs of the target tokens only.
# ---------------------------------------------------------------------------
def score_answer_bpb(
    model: torch.nn.Module,
    tokens: torch.Tensor,
    mem_logits: torch.Tensor,
    answer_start: int,
) -> float:
    """Teacher-forced bits-per-byte of ``tokens[answer_start:]``.

    ``tokens`` is a 1-D int64 tensor (byte-level, vocab 256) of length ``L``;
    ``mem_logits`` is the ALIGNED memory logit tensor ``[L, 256]`` produced by
    ``k4_big_hybrid.precompute_mem_logits`` (position t predicts token t+1, the
    same target as the net's tied logits). The answer is the tail of the window
    starting at ``answer_start``; everything before it is context.

    Returns ``-sum(logprob) / (n * ln2)`` over the ``L - answer_start`` answer
    tokens, or ``inf`` when the window has no answer tokens. Scored with
    teacher-forced logits in ONE forward — never by generating — so the number
    is a pure scoring pass and the probe setup stays outside any timed region.
    """
    n = tokens.shape[0]
    if not 0 <= answer_start < n:
        raise ValueError(
            f"answer_start must be in [0, {n}), got {answer_start}"
        )
    n_answer = n - answer_start
    if n_answer <= 0:
        return float("inf")

    x = tokens.unsqueeze(0)                 # [1, L]
    mem = mem_logits.unsqueeze(0)           # [1, L, 256]
    with torch.no_grad():
        logits = model(x, mem)              # [1, L, 256]
        log_probs = F.log_softmax(logits[0], dim=-1)  # [L, 256]

    # Position t predicts token t+1. Token index j (in [answer_start, L)) is
    # predicted by position j-1, so score positions [answer_start-1, L-1).
    pos = torch.arange(answer_start - 1, n - 1, device=tokens.device)
    tgt = tokens[answer_start:]
    logprob = log_probs[pos, tgt]
    total_lp = logprob.sum().item()
    return -total_lp / (n_answer * _LN2)


# ---------------------------------------------------------------------------
# Needle window layout (plan §2.5 metric 6, M5; RULER multi-key NIAH template).
# ---------------------------------------------------------------------------
def build_needle_window(
    filler: bytes,
    depth: int,
    embedded_key: bytes,
    answer: bytes,
    seq_len: int,
) -> tuple[bytes, int]:
    """Lay out one needle window; return ``(window_bytes, answer_start)``.

    Layout (the answer is ALWAYS the tail, so the paired arms differ ONLY in
    which random key is embedded at ``depth``):

        [filler:0..depth] [embedded_key] [filler..] [NEEDLE_CUE] [answer]

    * ``embedded_key`` (NEEDLE_PASSKEY_BYTES random bytes) sits at byte offset
      ``depth`` — the "needle in the haystack".
    * ``NEEDLE_CUE`` (b"PASSKEY:") is the fixed trigger placed immediately
      before the answer; identical across arms.
    * ``answer`` occupies the final ``len(answer)`` bytes and is the scored
      region (``answer_start = seq_len - len(answer)``).

    The PAIRED gate works because the answer target is held FIXED while the
    embedded key varies: a model with real long-range recall predicts the true
    answer well when the true key is embedded and poorly when a DIFFERENT random
    key is embedded (the true answer is then absent from the context), so
    ``paired_answer_bpb`` goes negative; a model with no recall scores both arms
    equally poorly and the difference is 0 (the expected null). K4-big's net is
    3 SWA layers (receptive field <= 3*64 = 192 bytes + order-5 memory), so a
    needle at 10% depth of 16k (1638 B out) is unreachable BY CONSTRUCTION and
    K4-big is the declared expected-null negative control (N4).

    ``filler`` must supply at least ``seq_len`` bytes; it is truncated/padded to
    fit so the window is exactly ``seq_len`` long.
    """
    if seq_len <= 0:
        raise ValueError(f"seq_len must be positive, got {seq_len}")
    if len(embedded_key) != NEEDLE_PASSKEY_BYTES:
        raise ValueError(
            f"embedded_key must be {NEEDLE_PASSKEY_BYTES} bytes, got "
            f"{len(embedded_key)}"
        )
    if not 0 <= depth <= seq_len - NEEDLE_PASSKEY_BYTES:
        raise ValueError(
            f"depth {depth} does not fit a needle in seq_len {seq_len}"
        )

    cue = NEEDLE_CUE
    # Fixed budget: needle + cue + answer must fit; the rest is filler.
    fixed = NEEDLE_PASSKEY_BYTES + len(cue) + len(answer)
    if seq_len < fixed + 1:
        raise ValueError(
            f"seq_len {seq_len} too short for needle+cue+answer ({fixed} bytes)"
        )
    filler_budget = seq_len - fixed
    if depth > filler_budget:
        # Keep the needle inside the filler region; clamp deterministically.
        depth = filler_budget

    hay = filler[:filler_budget]
    if len(hay) < filler_budget:  # deterministic pad so the window is exact
        hay = hay + bytes(filler_budget - len(hay))

    window = hay[:depth] + embedded_key + hay[depth:] + cue + answer
    assert len(window) == seq_len, (len(window), seq_len)
    answer_start = seq_len - len(answer)
    return window, answer_start


# ---------------------------------------------------------------------------
# The needle / passkey probe (plan §2.5 metric 6, M5).
# ---------------------------------------------------------------------------
def needle_recall_probe(
    model: torch.nn.Module,
    mem,
    filler: bytes,
    seq_len: int,
    *,
    precompute_mem_logits,
    n_pairs: int = NEEDLE_PAIRS_PER_WINDOW,
    rng: random.Random | None = None,
    with_positive_control: bool = True,
) -> dict:
    """Run the multi-key NIAH needle probe on ONE context length ``seq_len``.

    For each needle depth (10% / 50% / 90% of ``seq_len``) and each of
    ``n_pairs`` key/value pairs, the continuous PAIRED gate is measured:
    ``answer-byte bpb(true key) - answer-byte bpb(wrong key)``, expected null 0
    (``paired_answer_bpb``). Binary recall (answer predicted better than the
    wrong-key arm) is reported as a SECONDARY number with a Wilson interval —
    never the gate.

    ``model`` is a K4-big ``NetOnly``/``HybridModel``; ``mem`` is the fitted
    ``HashNGramBaseline``; ``precompute_mem_logits`` is
    ``k4_big_hybrid.precompute_mem_logits`` (injected so this module stays
    import-light and the caller controls the memory fit). ``filler`` is the
    held-out haystack bytes for the tier.

    Returns a dict keyed by depth with ``paired_bpb`` (mean over pairs),
    ``recall`` (secondary binary fraction), ``recall_wilson`` (interval), and
    ``n_pairs``; plus an optional ``positive_control`` block. Smoke tiers must
    never reach this (caller gates on ``metrics_enabled``).
    """
    if seq_len <= 0:
        raise ValueError(f"seq_len must be positive, got {seq_len}")
    rng = rng if rng is not None else random.Random()
    depths = needle_depths(seq_len)
    answer_len = NEEDLE_PASSKEY_BYTES

    def _arm_bpb(window: bytes, answer_start: int) -> float:
        tokens = torch.tensor(list(window), dtype=torch.long)
        mem_logits = precompute_mem_logits(mem, tokens)
        return score_answer_bpb(model, tokens, mem_logits, answer_start)

    per_depth: dict[str, dict] = {}
    all_paired: list[float] = []
    all_recalled: list[int] = []  # 1 if true arm beats wrong arm, else 0

    for depth in depths:
        # One shared set of true keys per depth, paired by seed (the wrong-key
        # control draws a DIFFERENT random key from the same rng, per
        # generate_passkeys' contract).
        true_keys = generate_passkeys(n_pairs, rng)
        paired: list[float] = []
        recalled: list[int] = []
        for key in true_keys:
            wrong_key = generate_passkeys(1, rng)[0]
            while wrong_key == key:  # genuinely different key in the same slot
                wrong_key = generate_passkeys(1, rng)[0]

            # True arm: embed the true key, answer = the true key bytes.
            w_true, a_start = build_needle_window(
                filler, depth, key, key, seq_len
            )
            bpb_true = _arm_bpb(w_true, a_start)

            # Wrong arm: SAME answer target, but a different key embedded.
            w_wrong, _ = build_needle_window(
                filler, depth, wrong_key, key, seq_len
            )
            bpb_wrong = _arm_bpb(w_wrong, a_start)

            paired.append(paired_answer_bpb(bpb_true, bpb_wrong))
            recalled.append(1 if bpb_true < bpb_wrong else 0)

        per_depth[str(depth)] = {
            "depth_frac": depth / seq_len,
            "paired_bpb": sum(paired) / len(paired),
            "recall": sum(recalled) / len(recalled),
            "recall_wilson": list(wilson_interval(sum(recalled), len(recalled))),
            "n_pairs": len(paired),
        }
        all_paired.extend(paired)
        all_recalled.extend(recalled)

    result: dict = {
        "seq_len": seq_len,
        "n_pairs_per_depth": n_pairs,
        "per_depth": per_depth,
        "paired_bpb": sum(all_paired) / len(all_paired),
        "recall": sum(all_recalled) / len(all_recalled),
        "recall_wilson": list(
            wilson_interval(sum(all_recalled), len(all_recalled))
        ),
        "n_samples": len(all_paired),
        "gate": "continuous_paired_answer_bpb",
    }

    if with_positive_control:
        # A needle INSIDE the receptive window (32 B before the cue) proves the
        # probe can detect recall at all. Placed just before the cue/answer.
        pc_depth = max(0, seq_len - NEEDLE_POSITIVE_CONTROL_OFFSET
                       - len(NEEDLE_CUE) - answer_len)
        pc_keys = generate_passkeys(n_pairs, rng)
        pc_paired: list[float] = []
        for key in pc_keys:
            wrong_key = generate_passkeys(1, rng)[0]
            while wrong_key == key:
                wrong_key = generate_passkeys(1, rng)[0]
            w_true, a_start = build_needle_window(
                filler, pc_depth, key, key, seq_len
            )
            bpb_true = _arm_bpb(w_true, a_start)
            w_wrong, _ = build_needle_window(
                filler, pc_depth, wrong_key, key, seq_len
            )
            bpb_wrong = _arm_bpb(w_wrong, a_start)
            pc_paired.append(paired_answer_bpb(bpb_true, bpb_wrong))
        result["positive_control"] = {
            "depth": pc_depth,
            "paired_bpb": sum(pc_paired) / len(pc_paired),
            "n_pairs": len(pc_paired),
            "note": "needle inside receptive window; proves probe detects recall",
        }

    return result


# ---------------------------------------------------------------------------
# Composition-config decode runner (plan §2.5 metric 3 / Task 4, review M2).
#
# ``run_decode_two_path`` (longctx_metrics) is the model-INDEPENDENT
# orchestration: it takes two zero-arg, picklable decode callables and times
# each in its own spawn child. This section supplies the REAL callables for the
# production composition config.
#
# The picklability constraint (the flagged R3 blocker) is resolved by
# parameterization: only a config DUMP (a plain dict from
# ``Config.model_dump()``) + primitives cross the spawn boundary. The model is
# NEVER pickled — it is rebuilt inside each child with
# ``build_model(Config.model_validate(dump), "composition")``. Fresh-init
# weights are valid for timing (plan §2.8 / Open question 1 ANSWERED), so no
# checkpoint is loaded.
#
# Timing hygiene: ``timed_repeats`` runs the warm-up call UN timed, then times
# the repeats. ``composition_decode_fn`` rebuilds its decode context lazily on
# the FIRST call — the warm-up — and reuses it for the timed repeats, so the
# model rebuild (and torch.compile warm-up) never enters the timed region.
#
# N5 scoping (until #18 merges): the DEFAULT path (use_recurrent=False) timing
# is the only valid baseline; the recurrent path and generated-token quality are
# INCONCLUSIVE. Both paths still run so the record shows what was attempted.
# ---------------------------------------------------------------------------

# Per-child lazy cache: (tokenizer_type, use_recurrent) -> decode context. A
# spawn child re-imports this module, so the cache starts empty there; the
# first (warm-up) call populates it and the timed repeats reuse it.
_DECODE_CTX: dict = {}


def _build_decode_context(
    config_dump: dict, tokenizer_type: str, prompt_text: str
) -> dict:
    """Rebuild model + tokenizer + prompt INSIDE the decode child.

    Only ``config_dump`` (a picklable dict) and primitives are passed across the
    spawn boundary; the model is constructed here, never pickled. Imports are
    function-local so importing this module stays cheap (no tinylab pull-in at
    import time). Returns the context dict ``composition_decode_fn`` reuses.
    """
    from tinylab import infer
    from tinylab.config import Config
    from tinylab.train.models import build_model

    config = Config.model_validate(config_dump)
    model = build_model(config, "composition")
    model.eval()
    tokenizer, tt = infer.load_tokenizer(tokenizer_type)
    prompt_ids = infer.build_prompt(prompt_text, tt, tokenizer)
    return {
        "model": model,
        "prompt_ids": prompt_ids,
        "tokenizer": tokenizer,
        "tokenizer_type": tt,
    }


def composition_decode_fn(
    config_dump: dict,
    tokenizer_type: str,
    prompt_text: str,
    use_recurrent: bool,
    n_tokens: int,
) -> None:
    """Zero-arg (after ``functools.partial``) decode callable for ONE path.

    Module-level so the spawn context can re-import it. Rebuilds the decode
    context lazily on the first call (the untimed warm-up), then runs the pinned
    greedy ``infer.generate`` for exactly ``n_tokens`` new tokens. Decode kwargs
    are pinned (temperature 0.0, no EOS stop, fixed max_new_tokens) so every
    repeat emits exactly ``n_tokens`` — the caller (``time_decode``) owns the
    timing; this function does model work ONLY.
    """
    from tinylab import infer

    key = (tokenizer_type, bool(use_recurrent))
    if key not in _DECODE_CTX:
        _DECODE_CTX[key] = _build_decode_context(
            config_dump, tokenizer_type, prompt_text
        )
    ctx = _DECODE_CTX[key]
    infer.generate(
        ctx["model"],
        ctx["prompt_ids"],
        ctx["tokenizer"],
        ctx["tokenizer_type"],
        max_new_tokens=n_tokens,
        temperature=0.0,
        use_recurrent=use_recurrent,
    )


def make_composition_decode_pair(
    config_dump: dict,
    tokenizer_type: str,
    prompt_text: str,
    n_tokens: int,
) -> tuple:
    """Return ``(default_decode_fn, recurrent_decode_fn)`` for the two paths.

    Each is a ``functools.partial`` of the module-level ``composition_decode_fn``
    with picklable args, so it survives the spawn boundary. ``use_recurrent``
    is pinned per path: False = the default full-prefix path (the baseline, N5),
    True = the recurrent O(1)-step path (INCONCLUSIVE until #18). Hand these to
    ``longctx_metrics.run_decode_two_path``.
    """
    import functools

    default_fn = functools.partial(
        composition_decode_fn,
        config_dump,
        tokenizer_type,
        prompt_text,
        False,
        n_tokens,
    )
    recurrent_fn = functools.partial(
        composition_decode_fn,
        config_dump,
        tokenizer_type,
        prompt_text,
        True,
        n_tokens,
    )
    return default_fn, recurrent_fn