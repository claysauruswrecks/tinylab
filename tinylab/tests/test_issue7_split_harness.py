"""Unit tests for issue #7 (branch fix/issue-7-split-helpers).

Covers the three Phase-0a bugs and the shared helpers added to fix them:

  1. data.neural_eval_split / data.neural_split — the neural test slice is the
     contiguous in-book tail (corpus[train:train+test]), never the out-of-book
     Pride & Prejudice tail that corpus[-test:] used to return.
  2. harness._sanitize_non_finite / harness.finish — non-finite metrics are
     sanitized to JSON null so a diverged KILL or single-seed INCONCLUSIVE run
     writes valid JSON instead of crashing, and the K6 guard refuses a PASS
     that carries non-finite metrics.
  3. harness.decide_parity — a parity verdict for tie hypotheses, with
     harness.decide()'s improve-rule default left untouched.
  4. harness.wall_tok_s / wall_tok_s_by_arm — per-arm wall tok/s (review
     items 1-4): raw seconds in, epochs counted, threads stamped per entry,
     rounding only on the final rate.
  5. k20.eval_arm — the spinor health-check time (norm_drift re-scan) is
     reported separately so it stays out of the Q arm's inference seconds.

Run:  uv run pytest tinylab/tests/test_issue7_split_harness.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

# Make the repo root importable so `falsification.*` resolves (the falsification
# battery lives at the repo root, sibling of tinylab/).
_REPO_ROOT = str(Path(__file__).resolve().parents[2])
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)

import falsification.harness as H  # noqa: E402
from falsification.data import neural_eval_split, neural_split  # noqa: E402
from falsification.harness import _sanitize_non_finite, decide, decide_parity, paired_gain  # noqa: E402


# ---------------------------------------------------------------------------
# Bug 1 — contiguous in-book neural eval split
# ---------------------------------------------------------------------------

def test_neural_eval_split_slices():
    corpus = bytes(range(256)) * 100  # 25600 bytes
    train_bytes, test_bytes = 1000, 500
    train, test = neural_eval_split(corpus, train_bytes, test_bytes)
    assert train == corpus[:train_bytes]
    assert test == corpus[train_bytes:train_bytes + test_bytes]
    assert len(train) == train_bytes
    assert len(test) == test_bytes


def test_neural_eval_split_rejects_bad_sizes():
    corpus = bytes(range(256)) * 10
    with pytest.raises(ValueError):
        neural_eval_split(corpus, 0, 100)
    with pytest.raises(ValueError):
        neural_eval_split(corpus, 100, 0)
    with pytest.raises(ValueError):
        neural_eval_split(corpus, len(corpus) - 10, 100)  # train+test > corpus


def test_neural_split_in_book_synthetic():
    # Synthetic NON-periodic corpus (a periodic pattern would make every test
    # window also occur in train, inflating overlap). oob_book=None so no
    # Gutenberg cache is needed.
    import random

    corpus = random.Random(1234).randbytes(5000)
    train_bytes, test_bytes = 2000, 500
    sp = neural_split(corpus, train_bytes, test_bytes, oob_book=None)
    assert sp["train"] == corpus[:train_bytes]
    assert sp["test"] == corpus[train_bytes:train_bytes + test_bytes]
    # The old bug returned corpus[-test_bytes:] (out-of-book tail). The fixed
    # slice must NOT be that.
    assert sp["test"] != corpus[-test_bytes:]
    assert sp["overlap_inbook"] < 0.01


def test_neural_split_real_corpus_in_book():
    # Acceptance check on the real corpus (cached; skipped if unavailable).
    from falsification.data import CACHE_DIR, load_book, load_corpus

    if not (CACHE_DIR / "pg100.txt").exists():
        pytest.skip("Gutenberg cache unavailable")
    corpus = load_corpus(100, 2600, 2701, 1342)
    train_bytes, test_bytes = 1024 * 1024, 64 * 1024
    sp = neural_split(corpus, train_bytes, test_bytes)
    assert sp["test"] == corpus[train_bytes:train_bytes + test_bytes]
    pnp_tail = load_book(1342)[-test_bytes:]
    assert sp["test"] != pnp_tail
    assert sp["overlap_inbook"] < 0.01


# ---------------------------------------------------------------------------
# Bug 2 — finish() sanitizes non-finite floats; K6 guard blocks NaN-PASS
# ---------------------------------------------------------------------------

def test_sanitize_non_finite_replaces_and_flags():
    payload = {"a": float("nan"), "b": [1.0, float("inf"), -float("inf")], "c": 2.0, "d": "s"}
    out, had = _sanitize_non_finite(payload)
    assert had is True
    assert out["a"] is None
    assert out["b"] == [1.0, None, None]
    assert out["c"] == 2.0
    assert out["d"] == "s"


def test_sanitize_non_finite_clean_passthrough():
    payload = {"x": 1.0, "y": [2.0, 3.0], "z": {"w": 4.0}}
    out, had = _sanitize_non_finite(payload)
    assert had is False
    assert out == payload


def test_sanitize_nested_tuple():
    payload = {"t": (float("nan"), 1.0)}
    out, had = _sanitize_non_finite(payload)
    assert had is True
    assert isinstance(out["t"], tuple)
    assert out["t"] == (None, 1.0)


def test_finish_kill_with_nan_writes_valid_json(tmp_path, monkeypatch):
    # A diverged KILL run must write valid JSON (nulls) and exit 1, not crash.
    monkeypatch.setattr(H, "RESULTS", tmp_path)
    payload = {"bpb_treatment": float("nan"), "bpb_baseline": 3.9, "elapsed_s": 1.0}
    with pytest.raises(SystemExit) as exc:
        H.finish("k_nan_kill", payload, "KILL", "diverged arm")
    assert exc.value.code == 1
    written = json.loads((tmp_path / "k_nan_kill.json").read_text())
    assert written["verdict"] == "KILL"
    assert written["had_non_finite"] is True
    assert written["bpb_treatment"] is None


def test_finish_inconclusive_with_nan_writes_valid_json(tmp_path, monkeypatch):
    monkeypatch.setattr(H, "RESULTS", tmp_path)
    payload = {"gain": float("inf"), "elapsed_s": 0.5}
    with pytest.raises(SystemExit) as exc:
        H.finish("k_nan_inc", payload, "INCONCLUSIVE", "single seed")
    assert exc.value.code == 3
    written = json.loads((tmp_path / "k_nan_inc.json").read_text())
    assert written["verdict"] == "INCONCLUSIVE"
    assert written["had_non_finite"] is True
    assert written["gain"] is None


def test_finish_pass_with_nan_raises_k6_guard(tmp_path, monkeypatch):
    # K6 guard: a non-finite metric can never silently PASS.
    monkeypatch.setattr(H, "RESULTS", tmp_path)
    payload = {"bpb": float("nan")}
    with pytest.raises(ValueError, match="K6 NaN-PASS guard"):
        H.finish("k_nan_pass", payload, "PASS", "should never happen")
    # No JSON should have been written for the refused PASS.
    assert not (tmp_path / "k_nan_pass.json").exists()


def test_finish_clean_pass_writes_json(tmp_path, monkeypatch):
    monkeypatch.setattr(H, "RESULTS", tmp_path)
    payload = {"bpb": 3.5, "elapsed_s": 2.0}
    with pytest.raises(SystemExit) as exc:
        H.finish("k_clean_pass", payload, "PASS", "clean")
    assert exc.value.code == 0
    written = json.loads((tmp_path / "k_clean_pass.json").read_text())
    assert written["verdict"] == "PASS"
    assert written["had_non_finite"] is False


# ---------------------------------------------------------------------------
# Bug 3 — decide_parity for tie hypotheses; decide() default unchanged
# ---------------------------------------------------------------------------

def test_decide_parity_clean_tie_passes():
    gain = paired_gain([3.10, 3.12, 3.09], [3.10, 3.12, 3.09])
    verdict, _ = decide_parity(gain, max_regression=0.03, kill_regression=0.05)
    assert verdict == "PASS"


def test_decide_parity_regression_kills():
    gain = paired_gain([3.10, 3.12, 3.09], [3.20, 3.22, 3.19])  # ~ -0.10 worse
    verdict, _ = decide_parity(gain, max_regression=0.03, kill_regression=0.05)
    assert verdict == "KILL"


def test_decide_parity_nan_kills():
    gain = paired_gain([3.10, 3.12, float("nan")], [3.05, 3.07, 3.04])
    verdict, reason = decide_parity(gain, max_regression=0.03, kill_regression=0.05)
    assert verdict == "KILL"
    assert "non-finite" in reason


def test_decide_parity_band_inconclusive():
    gain = paired_gain([3.10, 3.12, 3.09], [3.14, 3.16, 3.13])  # ~ -0.04
    verdict, _ = decide_parity(gain, max_regression=0.03, kill_regression=0.05)
    assert verdict == "INCONCLUSIVE"


def test_decide_parity_rejects_inverted_thresholds():
    gain = paired_gain([3.10, 3.12, 3.09], [3.10, 3.12, 3.09])
    with pytest.raises(ValueError):
        decide_parity(gain, max_regression=0.05, kill_regression=0.03)


def test_decide_default_unchanged_tie_is_inconclusive():
    # Regression guard: decide() still uses the improve rule (PASS needs an
    # above-noise gain), NOT the parity rule. A clean tie is INCONCLUSIVE under
    # decide() — exactly the gap decide_parity fills.
    gain = paired_gain([3.10, 3.12, 3.09], [3.10, 3.12, 3.09])
    verdict, _ = decide(gain, pass_at=0.005, kill_below=0.0)
    assert verdict == "INCONCLUSIVE"


# ---------------------------------------------------------------------------
# Issue #7 task 3 — floor-arm undertrained guard (decide_floor + order-2 floor)
# ---------------------------------------------------------------------------

def test_decide_floor_arms_clear_verdict_unchanged():
    # Both arms beat the floor by >= margin -> verdict/reason untouched.
    verdict, reason = H.decide_floor("KILL", "mean gain -0.44", 3.0,
                                     {"Q": 2.5, "P149": 2.6}, 0.3)
    assert verdict == "KILL"
    assert reason == "mean gain -0.44"


def test_decide_floor_one_arm_short_downgrades():
    # Q=2.9 fails to beat floor 3.0 by 0.3 (2.9 > 2.7) -> undertrained.
    verdict, reason = H.decide_floor("KILL", "mean gain -0.44", 3.0,
                                     {"Q": 2.9, "P149": 2.6}, 0.3)
    assert verdict == "INCONCLUSIVE"
    assert "undertrained" in reason
    assert "Q=2.9000" in reason


def test_decide_floor_downgrades_pass_too():
    # The floor guard never upgrades, but it does downgrade a PASS.
    verdict, _ = H.decide_floor("PASS", "clean", 3.0,
                                {"Q": 3.5, "P149": 3.2}, 0.3)
    assert verdict == "INCONCLUSIVE"


def test_decide_floor_exact_margin_clears():
    # bpb == floor - margin exactly is NOT short (beat by >= margin).
    # Powers of two keep the subtraction exact in binary floating point.
    verdict, _ = H.decide_floor("KILL", "x", 4.0, {"Q": 3.0}, 1.0)
    assert verdict == "KILL"


# ---------------------------------------------------------------------------
# Review item b — wall tok/s per-arm structure (issue #7 review items 1-4)
# ---------------------------------------------------------------------------

def test_wall_tok_s_by_arm_structure_and_math():
    # Fake arms with known raw seconds; three arms mirror K20's Q/P149/P64
    # shape. Inputs are exact, so with the helper's 1-dp rounding the rates
    # must be exact too.
    block = H.wall_tok_s_by_arm(
        {"Q": 0.1, "P149": 0.2, "P64": 0.05},
        {"Q": 0.05, "P149": 0.1, "P64": 0.025},
        train_tokens=1000, infer_tokens=500, threads=12,
    )
    assert set(block) == {"Q", "P149", "P64"}
    for arm in ("Q", "P149", "P64"):
        entry = block[arm]
        assert set(entry) == {"train_tok_s", "infer_tok_s", "threads"}
        assert entry["threads"] == 12          # item 4: stamped per entry
    assert block["Q"]["train_tok_s"] == 10000.0
    assert block["Q"]["infer_tok_s"] == 10000.0
    assert block["P149"]["train_tok_s"] == 5000.0
    assert block["P64"]["train_tok_s"] == 20000.0


def test_wall_tok_s_by_arm_no_round_before_divide():
    # Item 1 regression: a ~0.2 s window must NOT quantize. The old code
    # stored round(inf_s, 1) = 0.2 and reported 65536/0.2 = 327680.0; with
    # raw seconds the rate reflects the true duration instead.
    raw = 0.234567
    block = H.wall_tok_s_by_arm({"net": raw}, {"net": raw},
                                train_tokens=65536, infer_tokens=65536,
                                threads=12)
    want = round(65536 / raw, 1)
    assert block["net"]["train_tok_s"] == want
    assert block["net"]["infer_tok_s"] == want
    assert block["net"]["train_tok_s"] != 327680.0


def test_wall_tok_s_by_arm_non_positive_seconds_are_nan():
    # finish()'s sanitizer turns these into JSON null; the helper itself
    # must not raise or silently divide by zero.
    import math
    block = H.wall_tok_s_by_arm({"Q": 0.0, "P": -1.0},
                                {"Q": 0.5, "P": 0.5},
                                train_tokens=100, infer_tokens=100, threads=12)
    assert math.isnan(block["Q"]["train_tok_s"])
    assert math.isnan(block["P"]["train_tok_s"])
    sanitized, had = _sanitize_non_finite(block)
    assert had
    assert sanitized["Q"]["train_tok_s"] is None
    assert sanitized["P"]["train_tok_s"] is None
    assert sanitized["Q"]["infer_tok_s"] == 200.0


def test_wall_tok_s_by_arm_known_sleep():
    # Reviewer's suggestion: a fake arm with a known sleep. sleep() waits AT
    # LEAST the requested time, so the rate has a hard upper bound (20000 for
    # 1000 tokens / 0.05 s); the lower bound is loose enough to survive
    # scheduler noise but still proves the rate comes from a real clock.
    import time
    t0 = time.perf_counter()
    time.sleep(0.05)
    elapsed = time.perf_counter() - t0
    block = H.wall_tok_s_by_arm({"fake": elapsed}, {"fake": elapsed / 2},
                                train_tokens=1000, infer_tokens=1000,
                                threads=12)
    assert 500.0 < block["fake"]["train_tok_s"] <= 20000.1
    assert block["fake"]["infer_tok_s"] <= 2 * block["fake"]["train_tok_s"] + 0.2


def test_eval_arm_reports_health_check_time_separately():
    # Post-review fix: the Q arm's norm_drift health check re-scans each
    # chunk; eval_arm must report that time separately (drift_s) so the
    # caller can keep it out of the arm's inference seconds. PhaseCore
    # runs no check, so its drift_s is exactly 0.0.
    import math
    import numpy as np
    import torch
    from falsification.k20_spinor_core import PhaseCore, SpinorCore, eval_arm

    torch.manual_seed(0)
    rng = np.random.RandomState(0)
    # int64 like production (uint8 indices are treated as bool masks).
    test_tokens = rng.randint(0, 256, size=4 * 64).astype(np.int64)

    q_bpb, q_drift, q_drift_s = eval_arm(SpinorCore(n_channels=8), test_tokens)
    p_bpb, p_drift, p_drift_s = eval_arm(PhaseCore(n_channels=8), test_tokens)

    assert math.isfinite(q_bpb) and q_drift >= 0.0
    assert q_drift_s > 0.0          # health check ran and was timed
    assert math.isfinite(p_bpb) and p_drift == 0.0
    assert p_drift_s == 0.0         # non-spinor arm: no check, no time


def _k20():
    # Lazy import: k20_spinor_core pulls in torch; keep it out of collection.
    from falsification import k20_spinor_core as K20
    return K20


def _ref_order2_floor_bpb(train, test, alpha=1.0):
    """Naive reference: tuple contexts + per-context dict, same bpb convention
    (-sum log2 p / n_scored). Independent of order2_floor_bpb's packed-int
    Counter implementation, so agreement validates both."""
    import math
    from collections import defaultdict
    counts = defaultdict(lambda: defaultdict(int))
    for i in range(2, len(train)):
        counts[(int(train[i - 2]), int(train[i - 1]))][int(train[i])] += 1
    total = 0.0
    n = 0
    for j in range(2, len(test)):
        ctx = (int(test[j - 2]), int(test[j - 1]))
        tgt = int(test[j])
        bucket = counts.get(ctx)
        if bucket is None:
            p = 1.0 / 256.0
        else:
            tot = sum(bucket.values())
            p = (bucket.get(tgt, 0) + alpha) / (tot + alpha * 256)
        total += -math.log2(p)
        n += 1
    return total / n


def test_order2_floor_matches_naive_reference():
    import random
    import numpy as np
    K20 = _k20()
    rng = random.Random(11)
    train = np.frombuffer(rng.randbytes(4000), dtype=np.uint8).astype(np.int64)
    test = np.frombuffer(rng.randbytes(1000), dtype=np.uint8).astype(np.int64)
    got = K20.order2_floor_bpb(train, test, alpha=1.0)
    want = _ref_order2_floor_bpb(train.tolist(), test.tolist(), alpha=1.0)
    assert abs(got - want) < 1e-12


def test_order2_floor_low_on_repeating_bytes():
    import numpy as np
    K20 = _k20()
    train = np.full(50_000, 0x61, dtype=np.int64)   # all 'a'
    test = np.full(10_000, 0x61, dtype=np.int64)
    bpb = K20.order2_floor_bpb(train, test)
    assert 0.0 < bpb < 0.5          # near-deterministic -> tiny cost, not NaN


def test_order2_floor_high_on_random_bytes():
    import random
    import numpy as np
    K20 = _k20()
    rng = random.Random(7)
    train = np.frombuffer(rng.randbytes(200_000), dtype=np.uint8).astype(np.int64)
    test = np.frombuffer(rng.randbytes(20_000), dtype=np.uint8).astype(np.int64)
    bpb = K20.order2_floor_bpb(train, test)
    assert 5.0 < bpb < 9.0          # random -> near-uniform prior, high cost