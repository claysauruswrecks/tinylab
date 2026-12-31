#!/usr/bin/env python3
"""K8: Rotational fast-weight update vs a FIXED delta-rule baseline.

From the plan (§12 H7, §5 Phase 0b):
  Compare a rotational fast-weight update (Cayley transform, preserves
  orthogonality) against the delta-rule update. The 2026-12-28 run's
  +0.72 margin was against a BLOWN-UP baseline: the delta arm had no
  beta gate, no key normalization, and updated state via `.data` (no
  gradients), so its state diverged. This revision fixes the baseline
  per plan §5:

    - L2-normalised keys (both arms — same inputs, fair comparison).
    - beta_t = sigmoid(w_beta . x_t) in (0, 1) gate (both arms — the
      rotation arm scales its Cayley generator by beta_t; identical
      parameter budget).
    - Delta update: S <- S + beta_t (v_t - S k_t) k_t^T, S_0 = 0.
    - Gradients flow through the state in BOTH arms: state is carried
      as a local tensor in the forward loop, updated out-of-place
      (no `.data`, no in-place buffer mutation).
    - Drift metrics: delta arm reports ||S|| state-norm drift (a delta
      memory is NOT supposed to be orthogonal — the old orthogonality
      violation metric for it is dropped per plan); rotation arm keeps
      ||R^T R - I|| and ||R - I|| plus state norm.

  Verdict rule (plan §5, three-way):
    gap = bpb_rotational - bpb_delta at training length.
    KILL if gap > +0.02 (rotation worse at training length).
    PASS if gap <= +0.02 AND rotational's 4x-length degradation
          (bpb_4x - bpb_train) is smaller than delta's.
    INCONCLUSIVE otherwise.
  Seed aggregation: rule applied to seed MEANS; per-seed verdicts
  logged alongside.

  This test may flip: the old PASS was against an unstable baseline.

Protocol: train = corpus[:TRAIN_BYTES], test = the 64 KiB right after
train (in-book, disjoint — same slicing as the a9c8e47 runs so the
256 KiB rerun stays comparable). --size 256k reruns the comparability
protocol; default --size 1m is the plan's verdict size; --size 4m is
the port-confirmation size.

Usage:
    uv run python falsification/k8_rotational_fast_weight.py            # verdict: 1 MiB, 3 seeds
    uv run python falsification/k8_rotational_fast_weight.py --size 256k --seeds 3   # comparability
"""

from __future__ import annotations

import argparse
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from falsification.threading_utils import setup_threading, set_torch_threads

setup_threading(12)  # OMP/MKL/OPENBLAS/NUMEXPR=12 + macOS P-core QoS (before torch)

import torch
import torch.nn as nn
import torch.nn.functional as F

set_torch_threads(12)  # intra-op parallelism across the 12 performance cores

from falsification.data import load_corpus, overlap_fraction, set_seed
from falsification.harness import SEEDS, base_payload, finish

D = 64
INNER_LR = 0.01      # fast-weight update step
TEST_BYTES = 64 * 1024
SEQ_LEN = 64
EPOCHS = 2
SLOW_LR = 1e-3
LENGTH_MULT = 4      # evaluate at 4x training length

SIZES = {"256k": 256 * 1024, "1m": 1024 * 1024, "4m": 4 * 1024 * 1024}

# Neural test; long-tier execution not wired in issue #17 — smoke only
# until a later issue adds a long-context variant (plan 2.3).
TIERS = ("smoke",)


# ----------------------------------------------------------------------
# Fast-weight modules: state is carried FUNCTIONALLY (out-of-place) so
# autograd traces through the whole T-step recurrence (plan §5 fix).
# ----------------------------------------------------------------------
class DeltaRuleFastWeight(nn.Module):
    """Fixed delta-rule baseline: S <- S + beta_t (v - S k) k^T, S_0 = 0."""

    def __init__(self, d: int, lr: float = INNER_LR):
        super().__init__()
        self.d = d
        self.lr = lr
        self.w_beta = nn.Linear(d, 1)  # beta gate (plan fix; budget-matched)

    def init_state(self, B: int, device, dtype) -> torch.Tensor:
        return torch.zeros(B, self.d, self.d, device=device, dtype=dtype)

    def step(self, S: torch.Tensor, k: torch.Tensor, v: torch.Tensor,
             x: torch.Tensor):
        """Out-of-place delta update with beta gate; returns (new_S, retrieved)."""
        beta = torch.sigmoid(self.w_beta(x)).squeeze(-1)          # [B]
        retrieved = torch.bmm(S, k.unsqueeze(-1)).squeeze(-1)     # S k  [B, d]
        err = v - retrieved                                       # v - S k
        S = S + beta.view(-1, 1, 1) * torch.einsum("bd,be->bde", err, k)
        return S, retrieved


class RotationalFastWeight(nn.Module):
    """Rotational fast weight: R <- Cayley(lr * beta * A) R, A skew-symmetric.

    A = 0.5 * (v y^T - y v^T) per example (y = R k retrieved), scaled by
    lr and beta_t. Cayley of a skew matrix is orthogonal: R stays a
    rotation (no norm drift). Same w_beta budget as the delta arm.
    """

    def __init__(self, d: int, lr: float = INNER_LR):
        super().__init__()
        self.d = d
        self.lr = lr
        self.w_beta = nn.Linear(d, 1)

    def init_state(self, B: int, device, dtype) -> torch.Tensor:
        eye = torch.eye(self.d, device=device, dtype=dtype)
        return eye.unsqueeze(0).expand(B, -1, -1).contiguous()

    def _cayley(self, A: torch.Tensor) -> torch.Tensor:
        I = torch.eye(A.shape[-1], device=A.device, dtype=A.dtype).expand_as(A)
        half_A = A / 2
        try:
            return torch.linalg.solve(I - half_A, I + half_A)
        except RuntimeError:
            return I + A + 0.5 * (A @ A)

    def step(self, S: torch.Tensor, k: torch.Tensor, v: torch.Tensor,
             x: torch.Tensor):
        """Out-of-place Cayley rotation; returns (new_R, retrieved)."""
        y = torch.bmm(S, k.unsqueeze(-1)).squeeze(-1)             # R k  [B, d]
        beta = torch.sigmoid(self.w_beta(x)).squeeze(-1)          # [B]
        vy = torch.einsum("bd,be->bde", v, y)
        yv = torch.einsum("bd,be->bde", y, v)
        A = 0.5 * self.lr * beta.view(-1, 1, 1) * (vy - yv)       # skew, lr+beta scaled
        R = torch.bmm(self._cayley(A), S)
        return R, y


class FastWeightModel(nn.Module):
    """Byte model with fast-weight memory: embed -> W_k/W_v -> fw -> norm
    -> tied readout. State carried functionally per sequence (no buffers,
    no `.data`), keys L2-normalised (plan §5 fix)."""

    def __init__(self, d: int = D, use_rotation: bool = False):
        super().__init__()
        self.d = d
        self.embed = nn.Embedding(256, d)
        self.w_k = nn.Linear(d, d, bias=False)
        self.w_v = nn.Linear(d, d, bias=False)
        self.fw = RotationalFastWeight(d) if use_rotation else DeltaRuleFastWeight(d)
        self.norm = nn.LayerNorm(d)
        self.readout_weight = nn.Parameter(torch.randn(256, d) * (d ** -0.5))

    def forward(self, idx: torch.Tensor) -> torch.Tensor:
        x = self.embed(idx)                        # [B, T, d]
        B, T, d = x.shape
        state = self.fw.init_state(B, x.device, x.dtype)
        outputs = []
        for t in range(T):
            xt = x[:, t, :]
            k = F.normalize(self.w_k(xt), dim=-1)  # L2-normalised keys (plan fix)
            v = self.w_v(xt)
            state, out = self.fw.step(state, k, v, xt)
            outputs.append(self.norm(out))
        h = torch.stack(outputs, dim=1)            # [B, T, d]
        self._final_state = state.detach()
        return h @ self.readout_weight.t()         # [B, T, 256]

    def state_norm(self) -> float:
        return self._final_state.norm().item()


# ----------------------------------------------------------------------
# Train / eval helpers
# ----------------------------------------------------------------------
def _batches(tokens: torch.Tensor, seq_len: int):
    n = tokens.shape[0]
    for start in range(0, n - seq_len - 1, seq_len):
        chunk = tokens[start:start + seq_len + 1]
        yield chunk[:-1].unsqueeze(0), chunk[1:].unsqueeze(0)


def train_model(model: nn.Module, tokens: torch.Tensor, seq_len: int,
                epochs: int) -> float:
    opt = torch.optim.Adam(model.parameters(), lr=SLOW_LR)
    total, nb = 0.0, 0
    for _ in range(epochs):
        for x, y in _batches(tokens, seq_len):
            opt.zero_grad()
            logits = model(x)
            loss = F.cross_entropy(logits.reshape(-1, 256), y.reshape(-1))
            loss.backward()
            opt.step()
            total += loss.item()
            nb += 1
    return total / max(nb, 1)


@torch.no_grad()
def eval_bpb(model: nn.Module, tokens: torch.Tensor, seq_len: int) -> float:
    """bpb on `tokens`: seq_len windows, state reset per window (as trained)."""
    model.eval()
    total_lp, total_tok = 0.0, 0
    for start in range(0, tokens.shape[0] - seq_len - 1, seq_len):
        chunk = tokens[start:start + seq_len + 1]
        x, y = chunk[:-1].unsqueeze(0), chunk[1:].unsqueeze(0)
        logits = model(x)
        lp = F.log_softmax(logits, dim=-1).gather(2, y.unsqueeze(-1)).squeeze(-1)
        total_lp += lp.sum().item()
        total_tok += y.numel()
    return -total_lp / (total_tok * math.log(2))


@torch.no_grad()
def eval_bpb_long(model: nn.Module, tokens: torch.Tensor, eval_len: int) -> float:
    """bpb on ONE long sequence of eval_len tokens (4x-length check)."""
    model.eval()
    seq = tokens[:eval_len + 1]
    logits = model(seq[:-1].unsqueeze(0))
    y = seq[1:].unsqueeze(0)
    lp = F.log_softmax(logits, dim=-1).gather(2, y.unsqueeze(-1)).squeeze(-1)
    return -lp.sum().item() / (y.numel() * math.log(2))


def run_seed(seed: int, train_bytes: int, eval_len: int, corpus: bytes) -> dict:
    """Train both arms on one seed; evaluate at train length and 4x length."""
    set_seed(seed)
    train = corpus[:train_bytes]
    test = corpus[train_bytes:train_bytes + TEST_BYTES]
    long_eval = corpus[train_bytes:train_bytes + eval_len + 1]
    train_tokens = torch.tensor(list(train), dtype=torch.long)
    test_tokens = torch.tensor(list(test), dtype=torch.long)
    long_tokens = torch.tensor(list(long_eval), dtype=torch.long)

    row = {"seed": seed, "overlap_fraction": round(overlap_fraction(train, test), 4)}
    for name, use_rot in (("delta", False), ("rotational", True)):
        ta = time.time()
        torch.manual_seed(seed)
        model = FastWeightModel(d=D, use_rotation=use_rot)
        loss = train_model(model, train_tokens, SEQ_LEN, EPOCHS)
        bpb_train_len = eval_bpb(model, test_tokens, SEQ_LEN)
        bpb_4x = eval_bpb_long(model, long_tokens, eval_len)
        state = model._final_state
        row[f"{name}_bpb_train"] = bpb_train_len
        row[f"{name}_bpb_4x"] = bpb_4x
        row[f"{name}_degradation"] = bpb_4x - bpb_train_len
        row[f"{name}_state_norm"] = state.norm().item()
        row[f"{name}_loss"] = loss
        row[f"{name}_train_s"] = round(time.time() - ta, 1)
        if name == "rotational":
            I = torch.eye(D, device=state.device, dtype=state.dtype)
            row["rot_orthogonality_violation"] = (state.transpose(-1, -2) @ state - I).norm().item()
            row["rot_identity_drift"] = (state - I).norm().item()
        del model, state  # free before the next arm
    return row


def main() -> None:
    # Issue #17 task 3b guard: run_all delivers the requested tier through
    # the FALSIFICATION_TIER env variable (plan section 2.2). This test
    # declares smoke only (TIERS above), so a request for any other tier
    # is not applicable: write the result with tier_status "not_applicable"
    # and exit 3 (INCONCLUSIVE), never 0 (plan section 2.3). The guard runs
    # before any corpus or training work.
    requested = [t.strip() for t in os.environ.get("FALSIFICATION_TIER", "smoke").split(",")]
    requested = [t for t in requested if t] or ["smoke"]
    if requested != ["smoke"]:
        first_long = next((t for t in requested if t != "smoke"), "smoke")
        finish(
            "k8_rotational_fast_weight",
            {"test": "k8_rotational_fast_weight",
             "requested_tiers": requested,
             "declared_tiers": list(TIERS)},
            "INCONCLUSIVE",
            "requested tier(s) " + ",".join(requested) + " are not declared "
            "by this test; neural test — long-tier execution not wired in "
            "issue #17, smoke only until a later issue adds a long-context "
            "variant (plan 2.3)",
            tier=first_long,
            tier_status="not_applicable",
        )
    parser = argparse.ArgumentParser(description="K8 rotational vs delta fast weight")
    parser.add_argument("--size", choices=sorted(SIZES), default="1m",
                        help="train size: 256k (comparability), 1m (verdict), 4m (confirm)")
    parser.add_argument("--seeds", type=int, default=len(SEEDS),
                        help="number of seeds (default 3)")
    args = parser.parse_args()
    train_bytes = SIZES[args.size]
    seeds = list(SEEDS[: args.seeds])

    print("=" * 70)
    print(f"K8: Rotational vs delta-rule fast weight  (size={args.size}, seeds={seeds})")
    print("=" * 70)

    corpus = load_corpus(100, 2600, 2701, 1342)
    t0 = time.time()

    per_seed = []
    eval_len = SEQ_LEN * LENGTH_MULT
    for seed in seeds:
        print(f"\n  --- seed {seed} ---")
        row = run_seed(seed, train_bytes, eval_len, corpus)
        per_seed.append(row)
        print(f"    delta: bpb@{SEQ_LEN}={row['delta_bpb_train']:.4f} "
              f"bpb@{eval_len}={row['delta_bpb_4x']:.4f} ||S||={row['delta_state_norm']:.2f}")
        print(f"    rot:   bpb@{SEQ_LEN}={row['rotational_bpb_train']:.4f} "
              f"bpb@{eval_len}={row['rotational_bpb_4x']:.4f} "
              f"||R^T R - I||={row['rot_orthogonality_violation']:.4f}")

    elapsed = time.time() - t0

    # Aggregate over seeds; apply the plan's rule to the means
    def mean(key):
        vals = [r[key] for r in per_seed]
        return sum(vals) / len(vals)

    mean_gap = mean("rotational_bpb_train") - mean("delta_bpb_train")
    mean_deg_rot = mean("rotational_degradation")
    mean_deg_delta = mean("delta_degradation")

    print(f"\n{'=' * 70}")
    print("AGGREGATE (seed means)")
    print("=" * 70)
    print(f"  delta:      bpb@{SEQ_LEN}={mean('delta_bpb_train'):.4f}  "
          f"4x degradation={mean_deg_delta:+.4f}")
    print(f"  rotational: bpb@{SEQ_LEN}={mean('rotational_bpb_train'):.4f}  "
          f"4x degradation={mean_deg_rot:+.4f}")
    print(f"  gap (rotational - delta): {mean_gap:+.4f} bpb")

    thresholds = {"kill_gap": 0.02, "pass_gap": 0.02}
    if mean_gap > 0.02:
        verdict, reason = "KILL", (
            f"rotation worse than fixed delta baseline by {mean_gap:+.4f} bpb "
            f"(> +0.02) at training length")
    elif mean_gap <= 0.02 and mean_deg_rot < mean_deg_delta:
        verdict, reason = "PASS", (
            f"within 0.02 bpb ({mean_gap:+.4f}) and smaller 4x-length "
            f"degradation ({mean_deg_rot:+.4f} < {mean_deg_delta:+.4f})")
    else:
        verdict, reason = "INCONCLUSIVE", (
            f"gap {mean_gap:+.4f} within 0.02 but 4x degradation not smaller "
            f"({mean_deg_rot:+.4f} vs {mean_deg_delta:+.4f})")

    payload = base_payload(
        "k8_rotational_fast_weight",
        "rotational (Cayley) vs FIXED beta-gated delta-rule fast weight "
        "(plan §5 baseline fix; gradients through state, both arms)",
        ["§12 H7"],
        seeds, train_bytes, TEST_BYTES, corpus=corpus,
    )
    payload |= {
        "size": args.size,
        "per_seed": per_seed,
        "mean_gap_rotational_minus_delta": mean_gap,
        "mean_degradation_rotational": mean_deg_rot,
        "mean_degradation_delta": mean_deg_delta,
        "mean_delta_state_norm": mean("delta_state_norm"),
        "mean_rot_orthogonality_violation": mean("rot_orthogonality_violation"),
        "thresholds": thresholds,
        "note": ("delta-arm orthogonality metric dropped per plan (a delta "
                 "memory is not supposed to be orthogonal); ||S|| drift "
                 "reported instead. Saturating/bounded feedback not applicable "
                 "here; delta stability comes from L2-normalised keys + beta "
                 "gate + S_0=0."),
        "elapsed_s": elapsed,
    }
    finish("k8_rotational_fast_weight", payload, verdict, reason)


if __name__ == "__main__":
    main()