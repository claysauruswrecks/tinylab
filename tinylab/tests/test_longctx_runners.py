"""Unit tests for issue #17 review item M1: falsification/longctx_runners.py.

The pure, model-independent needle pieces live in ``falsification.longctx_metrics``
and are tested in ``test_longctx_tiers.py``. This file covers the MODEL-DEPENDENT
runner half added by review item M1 / plan §2.5 metric 6:

  1. ``score_answer_bpb`` — the teacher-forced answer-byte bpb core. Verified
     against a manual re-implementation of the K4-big eval loop, and against the
     exact closed form log2(256) = 8 for a uniform-logit model.
  2. ``build_needle_window`` — the byte layout: needle at ``depth``, fixed cue,
     answer at the tail; guards on bad depth / short windows / wrong key size.
  3. ``needle_recall_probe`` — the multi-key NIAH probe: documented result
     structure, the expected NULL for a model with no long-range recall (K4-big
     is the declared negative control, N4), determinism under a seeded rng, and
     guards.
  4. Recall SENSITIVITY — a synthetic copy-model that can recall the needle must
     drive the paired gate strongly NEGATIVE, proving the gate measures recall
     and is not just returning null.

Everything runs on the real ``HybridModel`` + ``HashNGramBaseline`` at a small
context length so the suite stays fast; the real 16k/128k/1m runs happen in the
tier ladder (R4/R8), never here.

Run:  uv run pytest tinylab/tests/test_longctx_runners.py -v
"""

from __future__ import annotations

import math
import random
import sys
from pathlib import Path

import numpy as np
import pytest
import torch
import torch.nn.functional as F

# Make the repo root importable so `falsification.*` resolves (the falsification
# battery lives at the repo root, sibling of tinylab/).
_REPO_ROOT = str(Path(__file__).resolve().parents[2])
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)

from falsification.k4_big_hybrid import precompute_mem_logits  # noqa: E402
from falsification.k4_hybrid import HybridModel, create_standard_model  # noqa: E402
from falsification.longctx_metrics import (  # noqa: E402
    NEEDLE_CUE,
    NEEDLE_PASSKEY_BYTES,
)
from falsification.longctx_runners import (  # noqa: E402
    build_needle_window,
    needle_recall_probe,
    score_answer_bpb,
)
from falsification.memory_model import HashNGramBaseline  # noqa: E402

SEQ = 256  # small context length; the real ladder uses 16k/128k/1m


# ---------------------------------------------------------------------------
# Fixtures — real model + real fitted memory, seeded for determinism.
# ---------------------------------------------------------------------------

@pytest.fixture(scope="module")
def mem():
    """A fitted HashNGramBaseline(order=5) on deterministic train bytes."""
    torch.manual_seed(0)
    np.random.seed(0)
    train = bytes(np.random.randint(0, 256, size=4096, dtype=np.uint8))
    m = HashNGramBaseline(order=5)
    m.fit(np.frombuffer(train, dtype=np.uint8))
    return m


@pytest.fixture(scope="module")
def model():
    """The real (untrained) K4-big hybrid — the declared negative control."""
    torch.manual_seed(0)
    return HybridModel(create_standard_model(), memory=None)


@pytest.fixture()
def filler():
    """Deterministic haystack bytes, longer than any window we build."""
    rng = np.random.RandomState(123)
    return bytes(rng.randint(0, 256, size=SEQ * 2, dtype=np.uint8))


# ---------------------------------------------------------------------------
# 1. score_answer_bpb — the teacher-forced scoring core
# ---------------------------------------------------------------------------

def test_score_answer_bpb_matches_manual_eval_loop(model, mem, filler):
    """The runner's bpb equals a manual re-implementation of the eval loop."""
    key = bytes([1, 2, 3, 4, 5, 6, 7, 8])
    window, answer_start = build_needle_window(filler, 32, key, key, SEQ)
    tokens = torch.tensor(list(window), dtype=torch.long)
    mem_logits = precompute_mem_logits(mem, tokens)

    bpb = score_answer_bpb(model, tokens, mem_logits, answer_start)

    # Manual: one forward, log_softmax, gather the shifted targets over the
    # answer span — exactly k4_hybrid.train_and_eval's eval convention.
    with torch.no_grad():
        logits = model(tokens.unsqueeze(0), mem_logits.unsqueeze(0))[0]
        lp = F.log_softmax(logits, dim=-1)
    manual = 0.0
    n_ans = SEQ - answer_start
    for j in range(answer_start, SEQ):
        manual += -lp[j - 1, int(tokens[j])].item()
    manual /= n_ans * math.log(2)
    assert abs(bpb - manual) < 1e-5  # float32 accumulation-order tolerance


def test_score_answer_bpb_uniform_model_is_log2_256(mem, filler):
    """A uniform-logit model scores exactly log2(256) = 8 bpb (closed form)."""

    class Uniform(torch.nn.Module):
        def forward(self, idx, mem_logits):
            return torch.zeros(idx.shape[0], idx.shape[1], 256)

    key = bytes([1, 2, 3, 4, 5, 6, 7, 8])
    window, answer_start = build_needle_window(filler, 32, key, key, SEQ)
    tokens = torch.tensor(list(window), dtype=torch.long)
    mem_logits = precompute_mem_logits(mem, tokens)
    bpb = score_answer_bpb(Uniform(), tokens, mem_logits, answer_start)
    assert abs(bpb - 8.0) < 1e-6


def test_score_answer_bpb_rejects_out_of_range_answer_start(model, mem, filler):
    key = bytes([1, 2, 3, 4, 5, 6, 7, 8])
    window, _ = build_needle_window(filler, 32, key, key, SEQ)
    tokens = torch.tensor(list(window), dtype=torch.long)
    mem_logits = precompute_mem_logits(mem, tokens)
    with pytest.raises(ValueError):
        score_answer_bpb(model, tokens, mem_logits, SEQ)  # answer_start == n


# ---------------------------------------------------------------------------
# 2. build_needle_window — the byte layout
# ---------------------------------------------------------------------------

def test_build_needle_window_layout(filler):
    key = bytes([1, 2, 3, 4, 5, 6, 7, 8])
    depth = 32
    window, answer_start = build_needle_window(filler, depth, key, key, SEQ)

    assert len(window) == SEQ
    # needle sits at `depth`
    assert window[depth:depth + NEEDLE_PASSKEY_BYTES] == key
    # the cue immediately precedes the answer, and the answer is the tail
    assert window[answer_start:] == key
    assert window[answer_start - len(NEEDLE_CUE):answer_start] == NEEDLE_CUE
    assert answer_start == SEQ - NEEDLE_PASSKEY_BYTES


def test_build_needle_window_arms_differ_only_in_embedded_key(filler):
    """True vs wrong arm: SAME answer target, different embedded key."""
    true_key = bytes([9, 8, 7, 6, 5, 4, 3, 2])
    wrong_key = bytes([1, 1, 1, 1, 1, 1, 1, 1])
    depth = 32
    w_true, a_start = build_needle_window(filler, depth, true_key, true_key, SEQ)
    w_wrong, a_start2 = build_needle_window(filler, depth, wrong_key, true_key, SEQ)
    assert a_start == a_start2
    # answer tail identical across arms ...
    assert w_true[a_start:] == w_wrong[a_start2:] == true_key
    # ... but the embedded needle differs
    assert w_true[depth:depth + NEEDLE_PASSKEY_BYTES] == true_key
    assert w_wrong[depth:depth + NEEDLE_PASSKEY_BYTES] == wrong_key


def test_build_needle_window_guards(filler):
    key = bytes([1, 2, 3, 4, 5, 6, 7, 8])
    # wrong key size
    with pytest.raises(ValueError):
        build_needle_window(filler, 32, b"\x01" * 7, key, SEQ)
    # window too short for needle + cue + answer
    with pytest.raises(ValueError):
        build_needle_window(filler, 32, key, key, 8)
    # non-positive seq_len
    with pytest.raises(ValueError):
        build_needle_window(filler, 0, key, key, 0)


# ---------------------------------------------------------------------------
# 3. needle_recall_probe — structure, null, determinism, guards
# ---------------------------------------------------------------------------

def test_needle_probe_structure_and_null(model, mem, filler):
    """Untrained model => expected null (K4-big negative control, N4)."""
    res = needle_recall_probe(
        model, mem, filler, SEQ,
        precompute_mem_logits=precompute_mem_logits,
        n_pairs=3, rng=random.Random(42),
    )
    assert res["gate"] == "continuous_paired_answer_bpb"
    assert res["seq_len"] == SEQ
    assert res["n_pairs_per_depth"] == 3
    # 3 depths x 3 pairs
    assert res["n_samples"] == 9
    assert len(res["per_depth"]) == 3
    assert math.isfinite(res["paired_bpb"])
    for d, dv in res["per_depth"].items():
        assert math.isfinite(dv["paired_bpb"])
        assert 0.0 <= dv["recall"] <= 1.0
        lo, hi = dv["recall_wilson"]
        assert 0.0 <= lo <= hi <= 1.0
    # a model with no long-range recall must sit near the null (|gate| small),
    # in stark contrast to the recall-detection test below (paired ~ -28).
    assert abs(res["paired_bpb"]) < 2.0
    # positive control block present
    assert "positive_control" in res
    assert res["positive_control"]["n_pairs"] == 3


def test_needle_probe_deterministic_under_seed(model, mem, filler):
    kw = dict(precompute_mem_logits=precompute_mem_logits, n_pairs=3)
    r1 = needle_recall_probe(model, mem, filler, SEQ, rng=random.Random(7), **kw)
    r2 = needle_recall_probe(model, mem, filler, SEQ, rng=random.Random(7), **kw)
    assert r1["paired_bpb"] == r2["paired_bpb"]
    assert r1["per_depth"] == r2["per_depth"]


def test_needle_probe_no_positive_control(model, mem, filler):
    res = needle_recall_probe(
        model, mem, filler, SEQ,
        precompute_mem_logits=precompute_mem_logits,
        n_pairs=2, rng=random.Random(1), with_positive_control=False,
    )
    assert "positive_control" not in res


def test_needle_probe_guards(model, mem, filler):
    with pytest.raises(ValueError):
        needle_recall_probe(
            model, mem, filler, 0,
            precompute_mem_logits=precompute_mem_logits,
        )


# ---------------------------------------------------------------------------
# 4. Recall SENSITIVITY — the gate must go negative when recall exists
# ---------------------------------------------------------------------------

def test_paired_gate_goes_negative_when_model_can_recall(mem, filler):
    """A copy-model that recalls the needle drives paired_bpb strongly < 0.

    This proves the paired gate is a sensitive recall measurement, not a constant
    null. The model predicts the byte `LAG` positions back, which — with LAG set
    so the answer prediction positions line up with the needle at DEPTH — makes
    it "recall" the embedded key. True arm: predicts the true key (low bpb).
    Wrong arm: predicts the wrong key against a true-key target (high bpb).
    """
    depth = 32
    lag = SEQ - 9 - depth  # aligns answer positions with the needle at `depth`
    true_key = bytes([9, 8, 7, 6, 5, 4, 3, 2])
    wrong_key = bytes([1, 1, 1, 1, 1, 1, 1, 1])
    w_true, a_start = build_needle_window(filler, depth, true_key, true_key, SEQ)
    w_wrong, _ = build_needle_window(filler, depth, wrong_key, true_key, SEQ)

    class LagCopy(torch.nn.Module):
        def forward(self, idx, mem_logits):
            b, t = idx.shape
            logits = torch.full((b, t, 256), -10.0)
            for p in range(lag, t):
                logits[:, p, idx[:, p - lag]] = 10.0
            return logits

    tok_true = torch.tensor(list(w_true), dtype=torch.long)
    tok_wrong = torch.tensor(list(w_wrong), dtype=torch.long)
    bpb_true = score_answer_bpb(
        LagCopy(), tok_true, precompute_mem_logits(mem, tok_true), a_start)
    bpb_wrong = score_answer_bpb(
        LagCopy(), tok_wrong, precompute_mem_logits(mem, tok_wrong), a_start)

    assert bpb_true < 1.0  # copy-model recalls the true key
    paired = bpb_true - bpb_wrong
    assert paired < -5.0  # gate strongly negative on recall