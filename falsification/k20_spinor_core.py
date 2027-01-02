#!/usr/bin/env python3
"""K20: integer SU(2) spinor core vs positional complex-phase core (plan §6, K20).

Hypothesis under test
---------------------
Math part: a product of unit quaternions is order-aware, so it keeps
distinct 4-grams apart, while a commutative phase sum merges them.

Neural part: that order-awareness makes a quaternion core >= 0.03 bpb
better than a positional complex-phase core at equal parameters.

Part 1 — math gate (plan §6 K20)
--------------------------------
On the shared corpus's distinct 4-grams, the merge rate is the share of
distinct 4-grams whose code collides with another distinct 4-gram.
Codes (one default_rng(0) stream, C6 draw order: quaternions first):
  (a) Z256 phase sum: 4 channels, random integer phase per byte, sum mod 256.
  (b) SU(2) product of random unit quaternions per byte, quantised to
      8 bits per component (round(s * 127) -> int16 keys).
  (c) the same at 6 bits (round(s * 31)).
  (d) affine Z256 control: ph = (3*ph + TH[x]) mod 256 per step
      (fixed odd multiplier 3, exactly as s13_checks.py C6 line 34).
Gate: the order-awareness claim is refuted (verdict routes to the kill
branch) if SU(2)-8bit merge >= merge_ratio_gate x phase-sum merge
(merge_ratio_gate = 0.1, plan choice). A refuted gate skips the neural
arms — measuring the consequence of a dead premise wastes CPU.
Book reference (War and Peace, C6, 60,985 distinct 4-grams):
multiset 64.1%, phase sum 45.8%, SU(2) 8-bit 0.069%, 6-bit 4.7%,
affine 0.002% (plan §6 K20 line 305).

Part 2 — neural arms (equal parameters, plan §6 K20)
----------------------------------------------------
Q (spinor): C_q = 64 quaternion channels. Learned 3-vector V[256, 64, 3]
per byte per channel, turned into a unit quaternion by the exponential
map. State s_t = s_{t-1} (x) q(x_t), starting at the identity, reset
every 64-byte chunk like seq_backbone. A linear readout maps the
4*64 = 256 state components to 256 logits. Params:
256*64*3 + 4*64*256 + 256 = 114,944.

P (positional phase): h_t = gamma (*) e^{i omega} (*) h_{t-1} + e^{i phi(x_t)}
with learned phi[256, C_p] per byte and channel and learned omega, gamma
per channel (gamma = sigmoid(.)). The readout maps [Re h; Im h] to 256
logits. C_p = 149 gives 256*149 + 2*149 + 2*149*256 + 256 = 114,986
params (ratio 1.0004 vs Q). The e^{i omega} rotation is what makes the
phase core positional — a pure phase sum without omega would merge by
byte multiset alone (the math gate's phase-sum code). P at C_p = 64
(the literal J6 wording "64 complex channels") is REPORTED but not
verdict-bearing.

Both readouts are linear, on purpose: the test is about the state
algebra, not the depth.

Data (plan §6 K20)
------------------
Shared corpus (100, 2600, 2701, 1342), 1 MiB train / 64 KiB test,
3 seeds. J6 asked for 10 MB; the plan notes 4 MiB to confirm a PASS.

Verdict (plan §6 K20)
---------------------
    gain = bpb_P - bpb_Q  (per seed, via harness.paired_gain)
    PASS if mean gain >= target_gain (0.03) and above the noise rule;
    the kill branch if mean gain < kill_gain (0.01);
    INCONCLUSIVE in between (= "keep complex phases", §13-K7).
Thresholds live in k20_thresholds.json (target_gain, kill_gain,
merge_ratio_gate).

Deviations from the literal plan text (all deliberate, all logged)
------------------------------------------------------------------
1. The optional third arm (quaternion mode inside seq_backbone.PhaseBlock)
   is SKIPPED: PhaseBlock has modes plain|int256|z256_ste|kerr, no
   "quat"; adding one would modify the shared causal backbone (K3/K6/K7)
   and is out of scope for K20.
2. Training batches BATCH_CHUNKS=16 chunks (1024 bytes) per optimizer
   step instead of K4's single-chunk batches, so 3 arms x 3 seeds fit
   the plan's ~2 h CPU budget. Both arms get the identical protocol.
3. assert_mixing runs at t=32 and t=100 (within chunks). The arms reset
   state every 64-byte chunk by design, so a t=64 mixing probe would
   straddle a reset boundary and fail for every recurrent arm; the
   within-chunk probes test exactly the order-awareness the plan asks
   about. assert_causal runs at the default t=64. The reset lives in the
   caller's chunk loop (each forward call = one 64-byte chunk, state
   from the identity — like seq_backbone's train/eval helpers); both
   models reject T != SEQ_LEN so the protocol cannot be broken silently.
4. Assertions run on freshly initialised models (architecture-level
   check; training does not remove the state path). Per-byte parameter
   init is randn * 0.1 (V and phi); omega = 0.1 and gamma_logit = 2.2
   (sigmoid ~ 0.9) follow seq_backbone's conventions. The plan does not
   pin init scales.
5. On --smoke the math gate runs on a 1 MiB corpus slice (rates differ
   from the full-corpus gate); the smoke verdict carries no decision
   weight and is written to its own results file.

Pitfalls honoured (plan §6 K20)
-------------------------------
- The Hamilton product is out-of-place (s = qmul(s, q)), so gradients
  flow through it (plan line 319).
- Norm health: max |‖s_t‖ - 1| after a full 64-step chunk is logged
  per seed (plan line 320); exp_quat + unit qmul keep it near fp32
  epsilon. Logged as a health metric, not a verdict gate.
- assert_mixing on both arms (plan line 321); the P arm's e^{i omega}
  is the positional ingredient.
- qmul comes from falsification/su2_phases.py; compare_collision_rates
  is NOT used (it samples random sequences, not corpus 4-grams —
  plan line 307).

Usage
-----
    .venv/bin/python falsification/k20_spinor_core.py [--smoke]

    --smoke    1 seed, 256 KiB train, math gate on a 1 MiB corpus
               slice. Test window stays 64 KiB (same evaluation
               geometry as the full run). Writes
               results/k20_spinor_core_smoke.json — never the
               verdict-bearing full-run file.
"""

from __future__ import annotations

# Threading env BEFORE torch (falsification/threading_utils contract).
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from falsification.threading_utils import setup_threading, set_torch_threads

setup_threading(12)

import argparse
import collections
import json
import math
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

set_torch_threads(12)

from falsification.data import load_corpus, neural_eval_split, set_seed
from falsification.harness import (
    SEEDS,
    SMOKE_TRAIN,
    assert_causal,
    assert_mixing,
    assert_split,
    base_payload,
    count_params,
    decide,
    decide_floor,
    finish,
    paired_gain,
    param_ratio,
    wall_tok_s_by_arm,
)
from falsification.su2_phases import qmul

# ---------------------------------------------------------------------------
# Constants (plan §6 K20)
# ---------------------------------------------------------------------------

TEST_BYTES = 64 * 1024          # 64 KiB held-out tail (plan)
TRAIN_BYTES = 1024 * 1024       # 1 MiB net train (plan)
SMOKE_GATE_BYTES = 1024 * 1024  # 1 MiB corpus slice for the smoke gate
SEQ_LEN = 64                    # chunk reset boundary ("like seq_backbone")
EPOCHS = 2                      # K4 protocol
LR = 0.001                      # K4 protocol
BATCH_CHUNKS = 16               # chunks per optimizer step (deviation 2)
C_Q = 64                        # quaternion channels (plan)
C_P = 149                       # param-matched complex channels (plan)
C_P_REPORT = 64                 # report-only arm (plan line 311)
NORM_TOL = 1e-5                 # plan line 320: ‖s_t‖ - 1 after 64 steps

# Issue #17 (plan 2.3): K20 resets its state every 64 bytes (SEQ_LEN above).
# The long tiers are declared throughput-only with the reset KEPT — removing
# it would change model semantics and is out of #17 scope.
TIERS = ("smoke", "16k", "128k", "1m")
STATE_RESET = 64                # bytes; the per-chunk state reset stays
LONG_TIER_MODE = "throughput_only_reset_kept"

# Param counts recomputed from the plan's formulas (plan-verification):
#   Q:    256*64*3 + 4*64*256 + 256          = 114,944
#   P149: 256*149 + 2*149 + 2*149*256 + 256  = 114,986
#   P64:  256*64  + 2*64  + 2*64*256  + 256  =  49,536
EXPECTED_PARAMS = {"Q": 114_944, "P149": 114_986, "P64": 49_536}

# Book reference rates (plan line 305, C6 on War and Peace) for the log.
BOOK_REFERENCE = {
    "distinct_4grams": 60_985,
    "multiset_share": 0.641,
    "phase_sum_merge": 0.458,
    "su2_8bit_merge": 0.00069,
    "su2_6bit_merge": 0.047,
    "affine_merge": 0.00002,
}

_THR_PATH = Path(__file__).resolve().parent / "k20_thresholds.json"
_THR = json.loads(_THR_PATH.read_text())


# ---------------------------------------------------------------------------
# Part 1 — math gate (C6-faithful, s13_checks.py lines 12-35)
# ---------------------------------------------------------------------------

def math_gate(corpus: bytes, seed: int = 0) -> dict:
    """Merge rates on the corpus's distinct 4-grams.

    Faithful to archive/scratch-grokbot-research/code/s13_checks.py C6:
    one default_rng(seed) stream draws the SU(2) codebook Q first, then
    the Z256 phase table TH; the scalar qmul from su2_phases.py is
    applied to [4, n] component-row arrays (the C6 vectorisation
    trick). Merge rate = 1 - unique_codes / n_grams.
    """
    grams = sorted(set(corpus[i:i + 4] for i in range(len(corpus) - 3)))
    n = len(grams)
    G = np.frombuffer(b"".join(grams), dtype=np.uint8).reshape(-1, 4)

    # Multiset-sharing floor: the rate every position-only code inherits.
    ms = collections.Counter(tuple(sorted(g)) for g in grams)
    shared = sum(1 for g in grams if ms[tuple(sorted(g))] > 1)

    rng = np.random.default_rng(seed)

    # SU(2): one random unit quaternion per byte (drawn first, C6 order).
    Q = rng.normal(size=(256, 4))
    Q /= np.linalg.norm(Q, axis=1, keepdims=True)
    s = Q[G[:, 0]].T                          # [4, n] component rows
    for j in range(1, 4):
        s = qmul(s, Q[G[:, j]].T)             # out-of-place Hamilton product
    norm_drift = float(np.abs(np.linalg.norm(s, axis=0) - 1.0).max())

    rates: dict[str, float] = {}
    for bits in (8, 6):
        sc = 2 ** (bits - 1) - 1              # 127 / 31
        keys = np.round(s.T * sc).astype(np.int16)
        u = len(np.unique(keys, axis=0))
        rates[f"su2_{bits}bit"] = 1.0 - u / n

    # Z256 phase sum (TH drawn after Q — C6 order).
    TH = rng.integers(0, 256, size=(256, 4))
    ph = np.zeros((n, 4), dtype=np.int64)
    for j in range(4):
        ph = (ph + TH[G[:, j]]) % 256
    rates["phase_sum"] = 1.0 - len(np.unique(ph, axis=0)) / n

    # Affine Z256 control: fixed odd multiplier 3 per step (C6 line 34).
    ph = np.zeros((n, 4), dtype=np.int64)
    for j in range(4):
        ph = (3 * ph + TH[G[:, j]]) % 256
    rates["affine"] = 1.0 - len(np.unique(ph, axis=0)) / n

    return {
        "n_grams": n,
        "multiset_rate": shared / n,
        "su2_norm_drift": norm_drift,
        **rates,
    }


# ---------------------------------------------------------------------------
# Part 2 — neural arms
# ---------------------------------------------------------------------------

def qmul_torch(a: torch.Tensor, b: torch.Tensor) -> torch.Tensor:
    """Out-of-place Hamilton product on [..., 4] tensors (plan lines 328-331).

    Mirrors su2_phases.qmul's scalar formula; out-of-place so autograd
    flows through it (plan pitfall line 319).
    """
    w1, x1, y1, z1 = a.unbind(-1)
    w2, x2, y2, z2 = b.unbind(-1)
    return torch.stack((
        w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2,
        w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2,
        w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
        w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2,
    ), -1)


def exp_quat(v: torch.Tensor) -> torch.Tensor:
    """Exponential map [..., 3] -> unit quaternion [..., 4] (plan lines 332-334)."""
    th = v.norm(dim=-1, keepdim=True).clamp_min(1e-8)
    return torch.cat((th.cos(), th.sin() * v / th), -1)


class SpinorCore(nn.Module):
    """Q arm: quaternion-product state, linear readout (plan line 309).

    Chunk protocol: one forward call processes exactly one 64-byte chunk;
    the state starts at the identity per call, so chunks are independent.
    The reset lives in the caller's chunk loop (like seq_backbone's
    train/eval helpers); inputs with T != SEQ_LEN are rejected.
    """

    def __init__(self, n_channels: int = C_Q):
        super().__init__()
        self.n_channels = n_channels
        self.V = nn.Parameter(torch.randn(256, n_channels, 3) * 0.1)
        self.readout = nn.Linear(4 * n_channels, 256)

    def _states(self, x: torch.Tensor) -> torch.Tensor:
        """[B, T] bytes -> [B, T, 4*n_channels] state features."""
        B, T = x.shape
        s = self.V.new_zeros(B, self.n_channels, 4)
        s[..., 0] = 1.0                                     # identity
        feats = []
        for t in range(T):
            s = qmul_torch(s, exp_quat(self.V[x[:, t]]))    # out-of-place
            feats.append(s.reshape(B, -1))
        return torch.stack(feats, dim=1)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        if x.shape[1] != SEQ_LEN:
            raise ValueError(
                f"SpinorCore is a {SEQ_LEN}-byte chunk transducer; got "
                f"T={x.shape[1]}. Chunk longer sequences in the caller "
                f"loop (see seq_backbone.train_backbone).")
        return self.readout(self._states(x))                # [B, T, 256]

    def norm_drift(self, x: torch.Tensor) -> float:
        """Max |‖s_t‖ - 1| over the chunk (plan line 320, health metric)."""
        if x.shape[1] != SEQ_LEN:
            raise ValueError(f"norm_drift expects T={SEQ_LEN}; got T={x.shape[1]}")
        with torch.no_grad():
            s = self.V.new_zeros(x.shape[0], self.n_channels, 4)
            s[..., 0] = 1.0
            for t in range(x.shape[1]):
                s = qmul_torch(s, exp_quat(self.V[x[:, t]]))
            return float((s.norm(dim=-1) - 1.0).abs().max())


class PhaseCore(nn.Module):
    """P arm: driven complex-phase RNN with positional rotation (plan line 310).

    h_t = gamma (*) e^{i omega} (*) h_{t-1} + e^{i phi(x_t)}, held in
    real/imag split (same algebra, no complex autograd):
        re' = gamma * (cos w * re - sin w * im) + cos phi
        im' = gamma * (sin w * re + cos w * im) + sin phi

    Chunk protocol: one forward call processes exactly one 64-byte chunk;
    the state starts at zero per call, so chunks are independent (the
    reset lives in the caller's chunk loop, like seq_backbone's
    train/eval helpers); inputs with T != SEQ_LEN are rejected.
    """

    def __init__(self, n_channels: int = C_P):
        super().__init__()
        self.n_channels = n_channels
        self.phi = nn.Parameter(torch.randn(256, n_channels) * 0.1)
        self.omega = nn.Parameter(torch.full((n_channels,), 0.1))
        self.gamma_logit = nn.Parameter(torch.full((n_channels,), 2.2))
        self.readout = nn.Linear(2 * n_channels, 256)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        B, T = x.shape
        if T != SEQ_LEN:
            raise ValueError(
                f"PhaseCore is a {SEQ_LEN}-byte chunk transducer; got "
                f"T={T}. Chunk longer sequences in the caller loop "
                f"(see seq_backbone.train_backbone).")
        C = self.n_channels
        gamma = torch.sigmoid(self.gamma_logit)             # [C]
        cw = torch.cos(self.omega)                          # [C]
        sw = torch.sin(self.omega)
        re = torch.zeros(B, C, device=x.device)
        im = torch.zeros(B, C, device=x.device)
        feats = []
        for t in range(T):
            p = self.phi[x[:, t]]                           # [B, C]
            cp = torch.cos(p)
            sp = torch.sin(p)
            # Tuple assignment: both updates read the OLD re/im.
            re, im = (gamma * (cw * re - sw * im) + cp,
                      gamma * (sw * re + cw * im) + sp)
            feats.append(torch.cat((re, im), dim=-1))       # [B, 2C]
        return self.readout(torch.stack(feats, dim=1))      # [B, T, 256]


def train_arm(model: nn.Module, train_tokens: np.ndarray, seed: int) -> nn.Module:
    """K4 protocol: Adam, EPOCHS passes, full-chunk cross-entropy.

    Batch = BATCH_CHUNKS consecutive SEQ_LEN chunks (1024 bytes). The
    target of each position is the next byte (y = shift by 1), matching
    k4_hybrid.iterate_chunks; the last batch's +1 target is in range
    because n_batches = (len - 1) // stride.
    """
    set_seed(seed)
    model.train()
    opt = torch.optim.Adam(model.parameters(), lr=LR)
    stride = SEQ_LEN * BATCH_CHUNKS
    n_batches = (len(train_tokens) - 1) // stride
    for _ in range(EPOCHS):
        perm = torch.randperm(n_batches)
        for bi in range(n_batches):
            start = int(perm[bi]) * stride
            x = torch.from_numpy(
                train_tokens[start:start + stride]).view(BATCH_CHUNKS, SEQ_LEN)
            y = torch.from_numpy(
                train_tokens[start + 1:start + 1 + stride]).view(BATCH_CHUNKS, SEQ_LEN)
            opt.zero_grad(set_to_none=True)
            loss = F.cross_entropy(model(x).reshape(-1, 256), y.reshape(-1))
            loss.backward()
            opt.step()
    return model


def eval_arm(model: nn.Module, test_tokens: np.ndarray) -> tuple[float, float, float]:
    """Test bpb + max Q-arm norm drift + health-check seconds.

    Returns (bpb, norm_drift, drift_s). Coverage matches
    k4_hybrid.iterate_chunks: starts in range(0, n - SEQ_LEN, SEQ_LEN).
    bpb = -sum(log p) / (n * ln 2). drift_s is the wall time spent inside
    the spinor health check (model.norm_drift — a diagnostic re-scan of
    the chunk, not inference work); callers subtract it from the arm's
    inference seconds so the check does not count against Q's speed.
    0.0 for non-spinor arms.
    """
    model.eval()
    total_lp = 0.0
    n_tok = 0
    worst_drift = 0.0
    drift_s = 0.0
    is_spinor = isinstance(model, SpinorCore)
    with torch.no_grad():
        for start in range(0, len(test_tokens) - SEQ_LEN, SEQ_LEN):
            x = torch.from_numpy(
                test_tokens[start:start + SEQ_LEN]).unsqueeze(0)
            y = torch.from_numpy(
                test_tokens[start + 1:start + 1 + SEQ_LEN]).unsqueeze(0)
            logits = model(x)                               # [1, 64, 256]
            lp = F.log_softmax(logits[0], dim=-1) \
                .gather(1, y[0].unsqueeze(-1)).squeeze(-1)
            total_lp += float(lp.sum())
            n_tok += SEQ_LEN
            if is_spinor:
                t_drift = time.perf_counter()
                worst_drift = max(worst_drift, model.norm_drift(x))
                drift_s += time.perf_counter() - t_drift
    bpb = -total_lp / (n_tok * math.log(2))
    return bpb, worst_drift, drift_s


def run_arm_assertions(model: nn.Module, data: bytes) -> dict:
    """harness.assert_causal + assert_mixing on a freshly initialised arm.

    Mixing probes use t=32 and t=100 (within chunks): the arms reset
    state every 64-byte chunk by design, so t=64 would straddle a reset
    boundary (deviation 3). Causality uses the default t=64. Raises on
    failure — a broken state algebra is an ERROR, not a verdict.
    """
    def logits_fn(d: bytes):
        arr = np.frombuffer(d, dtype=np.uint8).astype(np.int64)
        out = []
        with torch.no_grad():
            for ci in range(len(arr) // SEQ_LEN):
                x = torch.from_numpy(
                    arr[ci * SEQ_LEN:(ci + 1) * SEQ_LEN]).unsqueeze(0)
                out.append(model(x)[0].numpy())
        return np.concatenate(out, axis=0)

    res: dict[str, str] = {}
    assert_causal(logits_fn, data)                          # default t=64
    res["assert_causal_t64"] = "ok"
    for t in (32, 100):
        assert_mixing(logits_fn, data, t=t)
        res[f"assert_mixing_t{t}"] = "ok"
    return res


def order2_floor_bpb(train_tokens: np.ndarray, test_tokens: np.ndarray,
                     alpha: float = 1.0) -> float:
    """Order-2 byte count-model floor (issue #7 task 3, undertrained guard).

    Predicts the next byte from the previous two bytes counted in
    train_tokens, with Laplace smoothing (alpha) over the 256-symbol
    alphabet; an unseen context falls back to the uniform prior p = 1/256.
    bpb follows the eval_arm convention exactly: -sum(log2 p) / n_scored
    (bits per byte, next-byte target). Context keys pack the two previous
    bytes as 256*t[i] + t[i+1], target t[i+2].

    This is a sanity floor, not a competitor: the neural arms must beat it
    by >= floor_margin bpb or the verdict downgrades (they are undertrained
    and the Q-vs-P comparison is uninformative).
    """
    from collections import Counter
    n_tr = len(train_tokens)
    ctx_tr = train_tokens[:n_tr - 2].astype(np.int64) * 256 \
        + train_tokens[1:n_tr - 1].astype(np.int64)
    tgt_tr = train_tokens[2:n_tr].astype(np.int64)
    pair_counts = Counter(zip(ctx_tr.tolist(), tgt_tr.tolist()))
    ctx_totals = Counter(ctx_tr.tolist())

    n_te = len(test_tokens)
    ctx_te = test_tokens[:n_te - 2].astype(np.int64) * 256 \
        + test_tokens[1:n_te - 1].astype(np.int64)
    tgt_te = test_tokens[2:n_te].astype(np.int64)

    total_cost = 0.0
    n_scored = 0
    for c, t in zip(ctx_te.tolist(), tgt_te.tolist()):
        tot = ctx_totals.get(c, 0)
        if tot == 0:
            p = 1.0 / 256.0                      # unseen context -> uniform
        else:
            p = (pair_counts.get((c, t), 0) + alpha) / (tot + alpha * 256)
        total_cost += -math.log2(p)
        n_scored += 1
    return total_cost / n_scored


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def _sanitize(obj):
    """Replace non-finite floats with None so finish()'s allow_nan=False
    cannot crash on a diverged arm. The verdict is computed from the raw
    gains BEFORE sanitising, so divergence still routes to the kill
    branch with the reason recorded by decide()."""
    if isinstance(obj, float):
        return obj if math.isfinite(obj) else None
    if isinstance(obj, dict):
        return {k: _sanitize(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_sanitize(v) for v in obj]
    return obj


def main() -> None:
    # Issue #17 task 3b guard (declaration only): run_all delivers the
    # requested tier through the FALSIFICATION_TIER env variable (plan
    # section 2.2). K20 declares all four tiers, but its long tiers are
    # throughput-only with the 64-byte state reset KEPT (plan section 2.3),
    # and long-tier execution is not wired in this branch yet, so a request
    # beyond plain smoke is not applicable for now: write the result with
    # tier_status "not_applicable" and exit 3 (INCONCLUSIVE), never 0.
    # The guard runs before any corpus or training work.
    requested = [t.strip() for t in os.environ.get("FALSIFICATION_TIER", "smoke").split(",")]
    requested = [t for t in requested if t] or ["smoke"]
    if requested != ["smoke"]:
        first_long = next((t for t in requested if t != "smoke"), "smoke")
        finish(
            "k20_spinor_core",
            {"test": "k20_spinor_core",
             "requested_tiers": requested,
             "declared_tiers": list(TIERS),
             "state_reset": STATE_RESET},
            "INCONCLUSIVE",
            "K20 long tiers are declared throughput-only with the reset kept "
            "(plan 2.3, state_reset 64); long-tier execution not wired in "
            "this branch — declaration only for now",
            tier=first_long,
            tier_status="not_applicable",
        )
    t0 = time.time()
    ap = argparse.ArgumentParser(description="K20 spinor core vs positional phase")
    ap.add_argument("--smoke", action="store_true",
                    help="1 seed, 256 KiB train, gate on a 1 MiB corpus "
                         "slice; writes k20_spinor_core_smoke.json")
    args = ap.parse_args()

    result_name = "k20_spinor_core_smoke" if args.smoke else "k20_spinor_core"
    seeds = (42,) if args.smoke else tuple(SEEDS)
    train_bytes = SMOKE_TRAIN if args.smoke else TRAIN_BYTES
    target_gain = float(_THR["target_gain"])
    kill_gain = float(_THR["kill_gain"])
    ratio_gate = float(_THR["merge_ratio_gate"])
    floor_margin = float(_THR["floor_margin"])

    corpus = load_corpus(100, 2600, 2701, 1342)
    # In-book contiguous split (issue #7): test = the TEST_BYTES immediately
    # following the net's train slice, never an out-of-book tail.
    train, test = neural_eval_split(corpus, train_bytes, TEST_BYTES)
    frac = assert_split(train, test)
    # neural_eval_split already returns exactly the train slice.
    train_arr = np.frombuffer(train, dtype=np.uint8).astype(np.int64)
    test_arr = np.frombuffer(test, dtype=np.uint8).astype(np.int64)

    print(f"corpus {len(corpus):,} | train slice {len(train_arr):,} "
          f"| test {len(test_arr):,} | overlap {frac:.4f}")

    # ---- Part 1: math gate -------------------------------------------------
    gate_corpus = corpus[:SMOKE_GATE_BYTES] if args.smoke else corpus
    print(f"math gate on {len(gate_corpus):,} bytes ...")
    gate = math_gate(gate_corpus)
    print(f"  distinct 4-grams: {gate['n_grams']:,}")
    for k in ("multiset_rate", "phase_sum", "su2_8bit", "su2_6bit", "affine"):
        print(f"  {k}: {gate[k] * 100:.3f}%")
    print(f"  SU(2) state norm drift (math gate): {gate['su2_norm_drift']:.2e}")

    gate_refuted = gate["su2_8bit"] >= ratio_gate * gate["phase_sum"]
    print(f"  gate: SU(2)-8bit >= {ratio_gate} x phase-sum ? "
          f"{'YES — premise refuted' if gate_refuted else 'no — proceed to arms'}")

    if gate_refuted:
        # Route the gate through the same verdict router as every test
        # (no verdict literals in this module): a non-finite gain dict
        # forces decide()'s kill branch; the reason is replaced with the
        # gate text below.
        gate_gain = {"gains": [float("nan")], "mean": float("nan"),
                     "std": float("inf"), "above_noise": False}
        verdict, _ = decide(gate_gain, target_gain, kill_gain)
        reason = (f"math gate: SU(2)-8bit merge {gate['su2_8bit']:.4f} >= "
                  f"{ratio_gate} x phase-sum merge {gate['phase_sum']:.4f}; "
                  f"order-awareness premise refuted, neural arms skipped")
        elapsed = time.time() - t0
        payload = base_payload(
            result_name,
            "Quaternion-product (spinor) core vs positional complex-phase "
            "core at equal parameters; math gate on corpus 4-gram merge "
            "rates; §13 J6 / §13-K7 (not repo K7)",
            ["§6 K20"],
            list(seeds), train_bytes, TEST_BYTES, corpus=corpus,
        )
        payload |= {
            "net_train_bytes": train_bytes,
            "math_gate": {
                "corpus_bytes": len(gate_corpus),
                "gate_corpus": ("first 1 MiB (smoke slice)" if args.smoke
                                else "full shared corpus"),
                **gate,
            },
            "gate_rule": {
                "refuted_if": "su2_8bit >= merge_ratio_gate * phase_sum",
                "merge_ratio_gate": ratio_gate,
                "gate_refuted": True,
                "neural_arms_skipped": True,
            },
            "book_reference_C6": BOOK_REFERENCE,
            "overlap_fraction": round(frac, 4),
            "smoke": args.smoke,
            "elapsed_s": round(elapsed, 1),
        }
        print(f"\n  {verdict}: {reason}")
        finish(result_name, _sanitize(payload), verdict, reason)

    # ---- Part 2: neural arms ----------------------------------------------
    probe = corpus[:256]                     # 4 chunks; t=100 probe needs >= 101 bytes
    per_seed = []
    # Raw per-arm perf_counter seconds (issue #7 review item 1: never divide by
    # a rounded value). Kept out of the JSON rows -- those carry 1-dp display
    # values -- the wall tok/s block below divides these raw seed means.
    raw_train_s_by_seed: dict = {}
    raw_infer_s_by_seed: dict = {}
    for seed in seeds:
        set_seed(seed)
        models = {
            "Q": SpinorCore(C_Q),
            "P149": PhaseCore(C_P),
            "P64": PhaseCore(C_P_REPORT),
        }
        # Param parity + plan-formula check before any training.
        for name, m in models.items():
            n = count_params(m)
            if n != EXPECTED_PARAMS[name]:
                raise AssertionError(
                    f"{name} params {n} != plan formula {EXPECTED_PARAMS[name]}")
        ratio = param_ratio(models["P149"], models["Q"])
        if abs(ratio - 1.0) > 0.02:
            raise AssertionError(f"param parity broken: P149/Q = {ratio:.4f}")
        # Architecture assertions on fresh models (plan pitfall: mixing).
        assertions = {name: run_arm_assertions(m, probe)
                      for name, m in models.items()}
        # Issue #7 review items 1-2: time EACH arm separately (Q-vs-P speed is
        # a core result), raw perf_counter seconds. The payload divides these
        # raw means into token counts; nothing rounded feeds the throughput math.
        arm_train_s: dict[str, float] = {}
        for name, m in models.items():
            t_arm = time.perf_counter()
            train_arm(m, train_arr, seed)
            arm_train_s[name] = time.perf_counter() - t_arm
        raw_train_s_by_seed[seed] = arm_train_s
        row: dict = {"seed": seed, "params": {k: count_params(m)
                                              for k, m in models.items()},
                     "assertions": assertions,
                     "arm_train_s": {k: round(v, 1)
                                     for k, v in arm_train_s.items()}}
        arm_infer_s: dict[str, float] = {}
        for name, m in models.items():
            t_arm = time.perf_counter()
            bpb, drift, drift_s = eval_arm(m, test_arr)
            # Exclude the spinor health-check time (Q arm only): norm_drift
            # re-scans the chunk as a diagnostic, and counting it against
            # the arm would understate Q's infer tok/s in the Q-vs-P speed
            # comparison (post-review fix; loss/verdict math untouched).
            arm_infer_s[name] = time.perf_counter() - t_arm - drift_s
            row[f"bpb_{name}"] = round(bpb, 4)
            if name == "Q":
                row["q_norm_drift"] = drift
                row["norm_ok"] = bool(drift < NORM_TOL)
        raw_infer_s_by_seed[seed] = arm_infer_s
        row["arm_infer_s"] = {k: round(v, 1) for k, v in arm_infer_s.items()}
        per_seed.append(row)
        print(f"seed {seed}: Q={row['bpb_Q']:.4f} | P149={row['bpb_P149']:.4f} "
              f"| P64={row['bpb_P64']:.4f} "
              f"(Q norm drift {row['q_norm_drift']:.2e})")

    elapsed = time.time() - t0

    def mean(key):
        return sum(r[key] for r in per_seed) / len(per_seed)

    base = [r["bpb_P149"] for r in per_seed]    # control: positional phase
    treat = [r["bpb_Q"] for r in per_seed]      # treatment: spinor core
    gain = paired_gain(base, treat)             # g = bpb_P149 - bpb_Q (>0 = Q is better)
    verdict, reason = decide(gain, target_gain, kill_gain)

    # Floor-arm undertrained guard (issue #7 task 3): a simple order-2 count
    # model is the floor. If Q or P149 does not beat it by >= floor_margin
    # bpb, the neural arms are undertrained and the verdict downgrades
    # (decide_floor keeps the verdict literal in the harness module).
    floor_bpb = order2_floor_bpb(train_arr, test_arr)
    verdict, reason = decide_floor(
        verdict, reason, floor_bpb,
        {"Q": mean("bpb_Q"), "P149": mean("bpb_P149")}, floor_margin)

    print(f"\n{'=' * 70}")
    print("AGGREGATE (seed means)")
    print("=" * 70)
    print(f"  Q (spinor)={mean('bpb_Q'):.4f} | P149 (phase)={mean('bpb_P149'):.4f} "
          f"| P64 (report)={mean('bpb_P64'):.4f}")
    print(f"  gain = bpb_P149 - bpb_Q: mean {gain['mean']:+.4f} "
          f"(above noise: {gain['above_noise']})")
    print(f"  {verdict}: {reason}")

    payload = base_payload(
        result_name,
        "Quaternion-product (spinor) core vs positional complex-phase "
        "core at equal parameters; math gate on corpus 4-gram merge "
        "rates; §13 J6 / §13-K7 (not repo K7)",
        ["§6 K20"],
        list(seeds), train_bytes, TEST_BYTES, corpus=corpus,
    )
    payload |= {
        "net_train_bytes": train_bytes,
        "math_gate": {
            "corpus_bytes": len(gate_corpus),
            "gate_corpus": ("first 1 MiB (smoke slice)" if args.smoke
                            else "full shared corpus"),
            **gate,
        },
        "gate_rule": {
            "refuted_if": "su2_8bit >= merge_ratio_gate * phase_sum",
            "merge_ratio_gate": ratio_gate,
            "gate_refuted": False,
            "neural_arms_skipped": False,
        },
        "book_reference_C6": BOOK_REFERENCE,
        "params": {
            "Q": per_seed[0]["params"]["Q"],
            "P149": per_seed[0]["params"]["P149"],
            "P64": per_seed[0]["params"]["P64"],
            "ratio_P149_over_Q": round(param_ratio(
                per_seed[0]["params"]["P149"],
                per_seed[0]["params"]["Q"]), 6),
            "parity_ok": True,
        },
        "verdict_rule": {
            "gain_formula": "bpb_P149 - bpb_Q per seed",
            "target_gain": target_gain,
            "kill_gain": kill_gain,
            "P64_setting": "reported, not verdict-bearing",
        },
        "protocol": {
            "seq_len": SEQ_LEN,
            "epochs": EPOCHS,
            "lr": LR,
            "batch_chunks": BATCH_CHUNKS,
            "optimizer": "Adam",
            "init": ("per-byte params randn*0.1; omega=0.1; "
                     "gamma_logit=2.2 (sigmoid~0.9, seq_backbone convention)"),
            "assertions": ("fresh-model assert_causal(t=64) + "
                           "assert_mixing(t=32,100), both arms"),
        },
        "mean_bpb_Q": mean("bpb_Q"),
        "mean_bpb_P149": mean("bpb_P149"),
        "mean_bpb_P64": mean("bpb_P64"),
        "gains": gain["gains"],
        "mean_gain": gain["mean"],
        "gain_std": gain["std"],
        "above_noise": gain["above_noise"],
        "q_norm_drift_max": max(r["q_norm_drift"] for r in per_seed),
        "norm_ok": all(r["norm_ok"] for r in per_seed),
        "per_seed": per_seed,
        "overlap_fraction": round(frac, 4),
        "notes": [
            "Optional PhaseBlock quat-mode arm skipped: seq_backbone."
            "PhaseBlock has no quat mode; adding one would modify the "
            "shared causal backbone (K3/K6/K7), out of scope for K20.",
            "Training batches 16 chunks (1024 bytes) per optimizer step "
            "instead of K4's single-chunk batches (CPU budget); both "
            "arms get the identical protocol.",
            "assert_mixing probed at t=32 and t=100 (within chunks): the "
            "arms reset state every 64-byte chunk by design, so t=64 "
            "would straddle a reset boundary for every recurrent arm.",
            "Assertions run on freshly initialised models (architecture "
            "check); training does not remove the state path.",
            "On --smoke the math gate runs on a 1 MiB corpus slice; "
            "smoke rates differ from the full-corpus gate and the smoke "
            "verdict carries no decision weight.",
            "P at C_p=64 is reported per the plan's literal J6 wording "
            "(64 complex channels), not used for the verdict.",
            "Q norm drift is a health metric (plan line 320), not a "
            "verdict gate.",
        ],
        "smoke": args.smoke,
        # Issue #7 review items 1-4: per-arm wall tok/s. Each arm timed
        # separately (item 2); raw perf_counter seed means (item 1); train
        # tokens count all EPOCHS passes (item 3); threads stamped per entry
        # (item 4). A non-positive window -> null via finish()'s sanitizer.
        "wall_tok_s": wall_tok_s_by_arm(
            {arm: sum(raw_train_s_by_seed[s][arm] for s in seeds) / len(seeds)
             for arm in raw_train_s_by_seed[seeds[0]]},
            {arm: sum(raw_infer_s_by_seed[s][arm] for s in seeds) / len(seeds)
             for arm in raw_infer_s_by_seed[seeds[0]]},
            train_tokens=EPOCHS * len(train_arr), infer_tokens=len(test_arr),
            threads=torch.get_num_threads(),
        ),
        "floor": {
            "model": "order-2 byte count model, Laplace alpha=1.0",
            "bpb": round(floor_bpb, 4),
            "margin_bpb": floor_margin,
            "Q_beats_floor": bool(mean("bpb_Q") <= floor_bpb - floor_margin),
            "P149_beats_floor": bool(mean("bpb_P149") <= floor_bpb - floor_margin),
        },
        "elapsed_s": round(elapsed, 1),
    }
    finish(result_name, _sanitize(payload), verdict, reason)


if __name__ == "__main__":
    main()