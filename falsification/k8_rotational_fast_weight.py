#!/usr/bin/env python3
"""K8: Rotational fast-weight update vs delta-rule fast-weight update.

From the plan (§12 H7):
  Compare a rotational fast-weight update (Cayley transform, preserves
  orthogonality) against the standard delta-rule update. Expected:
  equivalent bpb and no drift at 4x length. Kill: bpb >0.02 worse at
  training length.

FIXED per the 2026-12-27 falsification audit. The original had:
  1. The rotation arm stored `self.lr` but never used it — the Cayley
     generator was built WITHOUT the learning-rate scale, so the two
     arms did not take comparable update steps. Fixed: the generator is
     now A = 0.5 * lr * (v y^T - y v^T) / B.
  2. `k = v = x[:, t, :]` — key and value were the SAME tensor (a
     degenerate self-association). Fixed: separate learned projections
     W_k, W_v.
  3. `R.data` persisted across chunks/epochs with no reset, so the
     fast-weight state was contaminated by earlier training data.
     Fixed: R is a buffer (fast-weight STATE, not a trained Parameter)
     reset to its init at the start of every sequence/chunk.
  4. The kill used `abs(gap)`, so the rotation arm being BETTER by
     >0.02 bpb also KILLed. Fixed: directional — kill only if the
     rotation arm is WORSE than the delta arm by >0.02 bpb at training
     length (the plan says "bpb >0.02 worse").

Drift is reported for BOTH arms under BOTH metrics (||R^T R - I||
orthogonality violation and ||R - I||) so the comparison is apples-to-
apples; the rotation hypothesis predicts the rotation arm keeps
||R^T R - I|| ~ 0 while the delta arm's grows.

Note (faithfulness): the original initialized the delta arm at 0.1*I and
the rotation arm at I; that asymmetry is kept as-is (the audit did not
flag it) but both drift metrics are reported so it can be inspected.

Usage:
    uv run python falsification/k8_rotational_fast_weight.py
"""

from __future__ import annotations

import os

os.environ["OMP_NUM_THREADS"] = "12"
os.environ["MKL_NUM_THREADS"] = "12"

import json
import math
import sys
import time
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import torch
import torch.nn as nn
import torch.nn.functional as F

from falsification.data import load_corpus, overlap_fraction, set_seed

SEED = 42
D = 64
INNER_LR = 0.01      # fast-weight update step (the "lr" that was unused)
TRAIN_BYTES = 256 * 1024
TEST_BYTES = 64 * 1024
SEQ_LEN = 64
EPOCHS = 2
SLOW_LR = 1e-3
LENGTH_MULT = 4      # evaluate at 4x training length


# ----------------------------------------------------------------------
# Fast-weight modules (R is STATE: a buffer, reset per sequence)
# ----------------------------------------------------------------------
class DeltaRuleFastWeight(nn.Module):
    """Delta-rule fast weight: R <- R + lr * (v - R k) k^T."""

    def __init__(self, d: int, lr: float = INNER_LR):
        super().__init__()
        self.d = d
        self.lr = lr
        self.register_buffer("R", torch.eye(d) * 0.1)

    def reset(self):
        self.R.copy_(torch.eye(self.d, device=self.R.device) * 0.1)

    def forward(self, k: torch.Tensor, v: torch.Tensor) -> torch.Tensor:
        out = k @ self.R.t()                       # retrieve R k  [B, d]
        error = v - out
        self.R.data += self.lr * (error.t() @ k)   # lr * (v - Rk) k^T
        return out


class RotationalFastWeight(nn.Module):
    """Rotational fast weight: R <- Cayley(lr * A) R, A = (v y^T - y v^T)/2.

    A is skew-symmetric, so Cayley(lr*A) is orthogonal: R stays a
    rotation (no norm drift). lr now scales the generator (audit fix).
    """

    def __init__(self, d: int, lr: float = INNER_LR):
        super().__init__()
        self.d = d
        self.lr = lr
        self.register_buffer("R", torch.eye(d))

    def reset(self):
        self.R.copy_(torch.eye(self.d, device=self.R.device))

    def _cayley(self, A: torch.Tensor) -> torch.Tensor:
        I = torch.eye(A.shape[0], device=A.device, dtype=A.dtype)
        half_A = A / 2
        try:
            return torch.linalg.solve(I - half_A, I + half_A)
        except RuntimeError:
            return I + A + 0.5 * (A @ A)

    def forward(self, k: torch.Tensor, v: torch.Tensor) -> torch.Tensor:
        y = k @ self.R.t()                         # retrieve R k  [B, d]
        # Skew-symmetric generator, SCALED BY lr (audit fix #1).
        A = 0.5 * self.lr * (v.t() @ y - y.t() @ v) / k.shape[0]
        self.R.data = self._cayley(A) @ self.R.data
        return y


class FastWeightModel(nn.Module):
    """Byte model with fast-weight memory: embed -> W_k/W_v -> fw -> norm
    -> tied readout. R is reset at the start of every sequence."""

    def __init__(self, d: int = D, use_rotation: bool = False):
        super().__init__()
        self.d = d
        self.embed = nn.Embedding(256, d)
        self.w_k = nn.Linear(d, d, bias=False)     # audit fix #2: k != v
        self.w_v = nn.Linear(d, d, bias=False)
        self.fw = RotationalFastWeight(d) if use_rotation else DeltaRuleFastWeight(d)
        self.norm = nn.LayerNorm(d)
        self.readout_weight = nn.Parameter(torch.randn(256, d) * (d ** -0.5))

    def reset_state(self):
        self.fw.reset()

    def forward(self, idx: torch.Tensor) -> torch.Tensor:
        self.reset_state()                         # audit fix #3: per-sequence reset
        x = self.embed(idx)                        # [B, T, d]
        B, T, d = x.shape
        outputs = []
        for t in range(T):
            k = self.w_k(x[:, t, :])               # [B, d]
            v = self.w_v(x[:, t, :])               # [B, d]
            out = self.fw(k, v)                    # [B, d]
            outputs.append(self.norm(out))
        h = torch.stack(outputs, dim=1)            # [B, T, d]
        return h @ self.readout_weight.t()         # [B, T, 256]

    @torch.no_grad()
    def state_drift(self) -> dict:
        R = self.fw.R.data
        I = torch.eye(self.d, device=R.device)
        return {
            "orthogonality_violation": (R.t() @ R - I).norm().item(),  # ||R^T R - I||
            "identity_drift": (R - I).norm().item(),                   # ||R - I||
        }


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
    """bpb on `tokens`, resetting state once per seq_len window."""
    model.eval()
    total_lp, total_tok = 0.0, 0
    for x, y in _batches(tokens, seq_len):
        logits = model(x)
        lp = F.log_softmax(logits, dim=-1).gather(2, y.unsqueeze(-1)).squeeze(-1)
        total_lp += lp.sum().item()
        total_tok += y.numel()
    return -total_lp / (total_tok * math.log(2))


def main() -> None:
    print("=" * 70)
    print("K8: Rotational vs delta-rule fast-weight update")
    print("=" * 70)
    set_seed(SEED)
    torch.manual_seed(SEED)

    corpus = load_corpus(100, 2600, 2701, 1342)
    train = corpus[:TRAIN_BYTES]
    test = corpus[TRAIN_BYTES:TRAIN_BYTES + TEST_BYTES]
    frac = overlap_fraction(train, test)
    print(f"  Train {len(train):,} / test {len(test):,} bytes | "
          f"overlap (32-byte windows): {frac:.4f}")

    train_tokens = torch.tensor(list(train), dtype=torch.long)
    test_tokens = torch.tensor(list(test), dtype=torch.long)

    t0 = time.time()
    arms = {}
    for name, use_rot in (("delta", False), ("rotational", True)):
        print(f"\n  Training {name} arm...")
        ta = time.time()
        torch.manual_seed(SEED)
        model = FastWeightModel(d=D, use_rotation=use_rot)
        loss = train_model(model, train_tokens, SEQ_LEN, EPOCHS)
        bpb_train_len = eval_bpb(model, test_tokens, SEQ_LEN)
        arms[name] = {
            "model": model,
            "avg_loss": loss,
            "bpb_train_len": bpb_train_len,
            "train_s": round(time.time() - ta, 1),
        }
        print(f"    {name}: loss={loss:.3f} | bpb@{SEQ_LEN}={bpb_train_len:.4f} | "
              f"{arms[name]['train_s']}s")

    # Directional gap (audit fix #4): rotation WORSE than delta by >0.02 -> kill.
    gap = arms["rotational"]["bpb_train_len"] - arms["delta"]["bpb_train_len"]
    kill = gap > 0.02

    # 4x-length stability check: one long sequence per arm, report bpb + drift.
    eval_len = SEQ_LEN * LENGTH_MULT
    print(f"\n  Evaluating at {LENGTH_MULT}x length ({eval_len} tokens)...")
    for name in ("delta", "rotational"):
        model = arms[name]["model"]
        long_seq = test_tokens[:eval_len + 1]
        with torch.no_grad():
            model.reset_state()
            logits = model(long_seq[:-1].unsqueeze(0))
            y = long_seq[1:].unsqueeze(0)
            lp = F.log_softmax(logits, dim=-1).gather(2, y.unsqueeze(-1)).squeeze(-1)
            bpb_long = -lp.sum().item() / (y.numel() * math.log(2))
        drift = model.state_drift()
        arms[name]["bpb_4x"] = bpb_long
        arms[name]["drift"] = drift
        print(f"    {name}: bpb@{eval_len}={bpb_long:.4f} | "
              f"||R^T R - I||={drift['orthogonality_violation']:.4f} | "
              f"||R - I||={drift['identity_drift']:.4f}")

    elapsed = time.time() - t0

    print(f"\n{'=' * 70}")
    print("RESULTS SUMMARY")
    print("=" * 70)
    print(f"  Delta:      bpb@{SEQ_LEN}={arms['delta']['bpb_train_len']:.4f}")
    print(f"  Rotational: bpb@{SEQ_LEN}={arms['rotational']['bpb_train_len']:.4f}")
    print(f"  Gap (rotational - delta): {gap:+.4f} bpb "
          f"({'rotation WORSE' if gap > 0 else 'rotation better/equal'})")
    print(f"  Kill criterion (rotation worse by >0.02 at train length): "
          f"{'PASS' if not kill else 'KILL'}")
    print(f"\n  Time: {elapsed:.1f}s")

    results_dir = Path(__file__).parent / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    output = {
        "test": "k8_rotational_fast_weight",
        "description": "Rotational (Cayley) vs delta-rule fast weight (audit-fixed)",
        "seed": SEED,
        "delta_bpb": arms["delta"]["bpb_train_len"],
        "rotational_bpb": arms["rotational"]["bpb_train_len"],
        "gap": gap,
        "delta_bpb_4x": arms["delta"]["bpb_4x"],
        "rotational_bpb_4x": arms["rotational"]["bpb_4x"],
        "delta_drift": arms["delta"]["drift"],
        "rotational_drift": arms["rotational"]["drift"],
        "overlap_fraction": round(frac, 4),
        "kill": kill,
        "elapsed_s": round(elapsed, 1),
    }
    results_file = results_dir / "k8_rotational_fast_weight.json"
    with open(results_file, "w") as f:
        json.dump(output, f, indent=2)
    print(f"\n  Results saved to {results_file}")

    if kill:
        print(f"\n  VERDICT: KILL — rotational fast weight is {gap:+.4f} bpb "
              f"worse than delta (> 0.02) at training length.")
        sys.exit(1)
    else:
        print(f"\n  VERDICT: PASS — rotational fast weight is within 0.02 bpb "
              f"of delta ({gap:+.4f}).")
        sys.exit(0)


if __name__ == "__main__":
    main()