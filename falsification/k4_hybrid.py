#!/usr/bin/env python3
"""K4: Memory + net hybrid — standard model with memory logits.

From the plan (§12 H10):
  Train standard model (d256 l3 w64, ~1M params), add memory
  logits as input to logistic mixer. Compare: memory-only, net-only, hybrid.

Expected: Hybrid ≤ min(memory_bpb, net_bpb) − 0.05 bpb.
Kill: Hybrid > max(memory_bpb, net_bpb) or no improvement over best single.

FIXED per the 2026-12-27 falsification audit. The original version had
four bugs:
  1. Data: one ~450 B block repeated 500x to 2 MB, 50/50 split — the
     test set was a duplicate of training (overlap 1.000).
  2. Last-position-only training: each 64-token chunk trained on its
     final token only (logits = tied_logits(h[:, -1, :])) — 64x less
     supervision than intended. Training and evaluation both used only
     the last position of every chunk.
  3. Off-by-one memory path: the net's logits at position t predict
     token t+1, but the memory path built ctx = idx[t-order : t] and
     predicted token t — the two pathways were blended while
     predicting DIFFERENT targets.
  4. train_sub = train_tokens[:20000] silently discarded most of the
     training data.

Fixed protocol:
  - Real held-out corpus (data.load_corpus): train = first 256 KB,
    test = next 64 KB, disjoint (overlap verified).
  - All T tokens per chunk trained and evaluated (full cross-entropy
    over [B*T, 256] vs targets).
  - Memory path aligned with the net: precomputed mem_logits at
    position t use context tokens[t-order+1 : t+1] and therefore
    predict token t+1, exactly like tied_logits(h)[t]. SimpleMemory
    is fit once on train and never updated, so its logits for the
    whole stream are precomputed once (removes the per-position
    Python loop from every forward pass).
  - Fixed seeds (data.set_seed + torch.manual_seed).

Note: the audit's re-run hit "No module named 'pydantic'" for this
test under run_all.py. Not reproducible in the current .venv (pydantic
2.14.1; tinylab.config and tinylab.model.core import cleanly) — that
was an environment issue on the re-run machine, not a code bug.

Usage:
    uv run python falsification/k4_hybrid.py
"""

from __future__ import annotations

# Set threading BEFORE importing torch (must happen first)
import os

os.environ["OMP_NUM_THREADS"] = "12"
os.environ["MKL_NUM_THREADS"] = "12"
os.environ["OPENBLAS_NUM_THREADS"] = "12"

import json
import math
import sys
import time
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import torch
import torch.nn as nn
import torch.nn.functional as F

# Set PyTorch thread count to use all 12 performance cores
torch.set_num_threads(12)

from tinylab.model.core import Model
from tinylab.config import ModelConfig

from falsification.data import load_corpus, overlap_fraction, set_seed

SEED = 42
TRAIN_BYTES = 256 * 1024
TEST_BYTES = 64 * 1024
SEQ_LEN = 64
EPOCHS = 2
LR = 0.001
MEMORY_ORDER = 4


# ---------------------------------------------------------------------------
# Memory model (simple n-gram for baseline)
# ---------------------------------------------------------------------------

class SimpleMemory:
    """Simple n-gram memory for baseline comparison."""

    def __init__(self, order: int = 4):
        self.order = order
        self.counts: dict = {}
        self.total: dict = {}

    def fit(self, data: bytes) -> None:
        from collections import defaultdict
        self.counts = defaultdict(lambda: defaultdict(int))
        self.total = defaultdict(int)

        for i in range(self.order, len(data)):
            ctx = tuple(data[i - self.order : i])
            nxt = data[i]
            self.counts[ctx][nxt] += 1
            self.total[ctx] += 1

    def predict_logits(self, ctx_bytes: tuple[int, ...]) -> torch.Tensor:
        """Predict log-probs for next byte given context."""
        ctx = tuple(ctx_bytes[-self.order :])
        counts = self.counts.get(ctx, {})
        total = self.total.get(ctx, 0)

        logits = torch.zeros(256)
        if total == 0:
            return logits  # Uniform

        for b in range(256):
            c = counts.get(b, 0)
            p = (c + 1) / (total + 256)
            logits[b] = math.log(p)

        return logits

    def evaluate_bpb(self, data: bytes) -> float:
        """Evaluate bpb on held-out data."""
        total_lp = 0.0
        n_tokens = 0

        for i in range(self.order, len(data)):
            ctx = tuple(data[i - self.order : i])
            nxt = data[i]
            logits = self.predict_logits(ctx)
            p = torch.softmax(logits, dim=0)[nxt].item()
            total_lp += math.log(max(p, 1e-30))
            n_tokens += 1

        return -total_lp / (n_tokens * math.log(2)) if n_tokens > 0 else float("inf")


def precompute_mem_logits(memory: SimpleMemory, tokens: torch.Tensor) -> torch.Tensor:
    """Memory logits for every position, ALIGNED WITH THE NET.

    Position t predicts token t+1 (same target as tied_logits(h)[t]),
    so its context is tokens[t-order+1 : t+1]. Positions t < order-1
    have no full context and get zeros (the memory's unseen-context
    placeholder, which softmax treats as uniform).

    SimpleMemory is fit once and never updated during training, so the
    whole stream's memory logits can be precomputed once instead of in
    a per-position Python loop inside every forward pass.
    """
    n = tokens.shape[0]
    out = torch.zeros(n, 256)
    order = memory.order
    py = tokens.tolist()
    for t in range(order - 1, n):
        ctx = tuple(py[t - order + 1 : t + 1])
        out[t] = memory.predict_logits(ctx)
    return out


# ---------------------------------------------------------------------------
# Models — common forward(idx, mem_logits) interface
# ---------------------------------------------------------------------------

class NetOnly(nn.Module):
    """Standard model, neural pathway only."""

    def __init__(self, std_model: Model):
        super().__init__()
        self.std_model = std_model

    def forward(self, idx: torch.Tensor, mem_logits: torch.Tensor) -> torch.Tensor:
        mask = torch.ones_like(idx)
        h = self.std_model.body(idx, mask)
        return self.std_model.tied_logits(h)


class HybridModel(nn.Module):
    """Standard model with memory logits mixed in.

    The standard model produces logits from the neural pathway.
    Memory produces logits from n-gram statistics (precomputed, and
    ALIGNED: both pathways at position t predict token t+1).
    A learned scalar gate blends them: logits = α * net_logits + (1-α) * mem_logits.
    """

    def __init__(self, std_model: Model, memory: SimpleMemory):
        super().__init__()
        self.std_model = std_model
        self.memory = memory
        # Learned gate (sigmoid output in [0, 1])
        self.gate = nn.Parameter(torch.tensor(0.0))  # sigmoid(0) = 0.5

    def forward(self, idx: torch.Tensor, mem_logits: torch.Tensor) -> torch.Tensor:
        mask = torch.ones_like(idx)
        h = self.std_model.body(idx, mask)
        net_logits = self.std_model.tied_logits(h)  # [B, T, 256]

        alpha = torch.sigmoid(self.gate)
        return alpha * net_logits + (1 - alpha) * mem_logits


# ---------------------------------------------------------------------------
# Training / evaluation
# ---------------------------------------------------------------------------

def create_standard_model() -> Model:
    """Create standard model matching d256 l3 w64 spec."""
    config = ModelConfig(
        d_model=256,
        d_ff=256,
        n_layers=3,
        vocab_size=256,
        d_head=64,
        kv_heads=1,
        q_heads=2,
        window=64,
        layer_types=("swa", "swa", "swa"),
    )
    model = Model(config)
    return model


def iterate_chunks(tokens: torch.Tensor, seq_len: int):
    """Yield (x, y) chunks: x = tokens[s:s+L], y = tokens[s+1:s+L+1]."""
    n = tokens.shape[0]
    for start in range(0, n - seq_len, seq_len):
        x = tokens[start : start + seq_len].unsqueeze(0)
        y = tokens[start + 1 : start + seq_len + 1].unsqueeze(0)
        yield start, x, y


def train_and_eval(
    model: nn.Module,
    train_tokens: torch.Tensor,
    test_tokens: torch.Tensor,
    mem_train: torch.Tensor,
    mem_test: torch.Tensor,
    seq_len: int | None = None,
) -> dict:
    """Train on ALL positions of every chunk; evaluate bpb the same way.

    The original trained and evaluated on the last position of each
    chunk only. Full-chunk cross-entropy over [T, 256] vs shifted
    targets gives T times the supervision per batch.

    ``seq_len`` is an OPTIONAL argument (issue #17 task 3c, plan section
    2.4 rule 6): ``None`` (the default) keeps the module constant SEQ_LEN,
    so every existing caller — including the K4-big smoke path — runs
    exactly the code it ran before. Long tiers pass their context length
    here instead of mutating the module constant. The return dict carries
    two ADDITIVE keys (``optimizer_steps``, ``seq_len``); existing callers
    read ``bpb`` only, so their behaviour and output are unchanged.
    """
    device = next(model.parameters()).device
    optimizer = torch.optim.Adam(model.parameters(), lr=LR)
    chunk_len = SEQ_LEN if seq_len is None else int(seq_len)
    steps = 0

    # issue #7 review item 3: time the training loop only (raw perf_counter
    # seconds), so callers can report training throughput without the eval pass
    # bleeding into the denominator. Additive return key; K4/K4-big read bpb
    # only, so their behaviour and output are unchanged.
    train_t0 = time.perf_counter()
    for epoch in range(EPOCHS):
        total_loss = 0.0
        num_batches = 0
        for start, x, y in iterate_chunks(train_tokens, chunk_len):
            x = x.to(device)
            y = y.to(device)
            mem = mem_train[start : start + chunk_len].unsqueeze(0).to(device)

            optimizer.zero_grad()
            logits = model(x, mem)  # [1, T, 256]
            loss = F.cross_entropy(logits.reshape(-1, 256), y.reshape(-1))
            loss.backward()
            optimizer.step()
            total_loss += loss.item()
            num_batches += 1
            steps += 1
    train_s = time.perf_counter() - train_t0

    # Evaluate: all positions of every test chunk.
    total_lp = 0.0
    tokens_eval = 0
    with torch.no_grad():
        for start, x, y in iterate_chunks(test_tokens, chunk_len):
            x = x.to(device)
            y = y.to(device)
            mem = mem_test[start : start + chunk_len].unsqueeze(0).to(device)
            logits = model(x, mem)
            log_probs = F.log_softmax(logits.reshape(-1, 256), dim=-1)
            target_lp = log_probs.gather(1, y.reshape(-1, 1)).squeeze(1)
            total_lp += target_lp.sum().item()
            tokens_eval += y.numel()

    bpb = -total_lp / (tokens_eval * math.log(2)) if tokens_eval else float("inf")
    return {"bpb": bpb, "tokens": tokens_eval, "avg_epoch_loss": total_loss / max(num_batches, 1),
            "train_s": train_s, "optimizer_steps": steps, "seq_len": chunk_len}


def run_k4() -> dict:
    """Run K4: Memory + net hybrid test on real held-out text."""
    corpus = load_corpus(100, 2600, 2701, 1342)
    train = corpus[:TRAIN_BYTES]
    test = corpus[TRAIN_BYTES : TRAIN_BYTES + TEST_BYTES]
    frac = overlap_fraction(train, test)
    print(f"  Train {len(train):,} / test {len(test):,} bytes | "
          f"overlap (32-byte windows): {frac:.4f}")

    train_tokens = torch.tensor(list(train), dtype=torch.long)
    test_tokens = torch.tensor(list(test), dtype=torch.long)
    device = torch.device("cpu")

    results: dict = {}

    # 1. Memory-only baseline
    print("\n  [1/3] Memory-only baseline...")
    memory = SimpleMemory(order=MEMORY_ORDER)
    t0 = time.time()
    memory.fit(train)
    mem_bpb = memory.evaluate_bpb(test)
    print(f"    Memory bpb = {mem_bpb:.4f} ({time.time() - t0:.0f}s)")
    results["memory_only"] = {"bpb": mem_bpb}

    # 2. Net-only baseline (standard model)
    print("\n  [2/3] Net-only baseline (standard model)...")
    t0 = time.time()
    torch.manual_seed(SEED)
    std_model = create_standard_model().to(device)
    n_params = sum(p.numel() for p in std_model.parameters())
    print(f"    Standard model params: {n_params:,}")

    net_model = NetOnly(std_model)
    # Net-only ignores memory logits; pass zeros.
    mem_zeros_train = torch.zeros(train_tokens.shape[0], 256)
    mem_zeros_test = torch.zeros(test_tokens.shape[0], 256)
    net_results = train_and_eval(net_model, train_tokens, test_tokens,
                                 mem_zeros_train, mem_zeros_test)
    net_elapsed = time.time() - t0
    print(f"    Net bpb = {net_results['bpb']:.4f} ({net_elapsed:.1f}s)")
    results["net_only"] = {**net_results, "n_params": n_params}

    # 3. Hybrid
    print("\n  [3/3] Hybrid (standard model + memory)...")
    t0 = time.time()
    # Re-create standard model (fresh init for fair comparison)
    torch.manual_seed(SEED)
    std_model2 = create_standard_model().to(device)
    memory2 = SimpleMemory(order=MEMORY_ORDER)
    memory2.fit(train)

    print("    Precomputing aligned memory logits...")
    mem_train = precompute_mem_logits(memory2, train_tokens)
    mem_test = precompute_mem_logits(memory2, test_tokens)

    hybrid_model = HybridModel(std_model2, memory2).to(device)
    hybrid_results = train_and_eval(hybrid_model, train_tokens, test_tokens,
                                    mem_train, mem_test)
    hybrid_elapsed = time.time() - t0
    gate_alpha = torch.sigmoid(hybrid_model.gate).item()
    print(f"    Hybrid bpb = {hybrid_results['bpb']:.4f} ({hybrid_elapsed:.1f}s, "
          f"learned gate α = {gate_alpha:.3f})")
    results["hybrid"] = {**hybrid_results, "n_params": n_params,
                         "gate_alpha": round(gate_alpha, 4)}

    # Analysis
    best_single = min(mem_bpb, net_results["bpb"])
    improvement = best_single - hybrid_results["bpb"]

    return {
        **results,
        "train_bytes": len(train),
        "test_bytes": len(test),
        "overlap_fraction": round(frac, 4),
        "best_single_bpb": best_single,
        "improvement": improvement,
    }


def main() -> None:
    print("=" * 70)
    print("K4: Memory + net hybrid — standard model with memory logits")
    print("=" * 70)
    set_seed(SEED)
    torch.manual_seed(SEED)

    t0 = time.time()
    results = run_k4()
    elapsed = time.time() - t0

    print(f"\n{'=' * 70}")
    print("RESULTS SUMMARY")
    print("=" * 70)
    print(f"  Memory-only bpb:  {results['memory_only']['bpb']:.4f}")
    print(f"  Net-only bpb:     {results['net_only']['bpb']:.4f}")
    print(f"  Hybrid bpb:       {results['hybrid']['bpb']:.4f}")
    print(f"  Best single:      {results['best_single_bpb']:.4f}")
    print(f"  Improvement:      {results['improvement']:.4f}")
    print(f"  Gate α (memory weight = 1-α): {results['hybrid']['gate_alpha']:.3f}")
    print(f"  Time: {elapsed:.1f}s")

    # Kill criteria (unchanged from the plan):
    # 1. Hybrid > max(memory_bpb, net_bpb) — hybrid is worse than worst single
    # 2. No improvement over best single (improvement <= 0)
    max_single = max(results["memory_only"]["bpb"], results["net_only"]["bpb"])
    kill = results["hybrid"]["bpb"] > max_single or results["improvement"] <= 0

    print(f"\n  Kill criteria:")
    print(f"    Hybrid > worst single: {'PASS' if results['hybrid']['bpb'] <= max_single else 'KILL'}")
    print(f"    Improvement > 0: {'PASS' if results['improvement'] > 0 else 'KILL'}")

    # Save results
    results_dir = Path(__file__).parent / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    results_file = results_dir / "k4_hybrid.json"

    output = {
        "test": "k4_hybrid",
        "description": "Memory + net hybrid — standard model with memory logits (audit-fixed)",
        "seed": SEED,
        "train_bytes": results["train_bytes"],
        "test_bytes": results["test_bytes"],
        "overlap_fraction": results["overlap_fraction"],
        "memory_only_bpb": results["memory_only"]["bpb"],
        "net_only_bpb": results["net_only"]["bpb"],
        "hybrid_bpb": results["hybrid"]["bpb"],
        "best_single_bpb": results["best_single_bpb"],
        "improvement": results["improvement"],
        "gate_alpha": results["hybrid"]["gate_alpha"],
        "n_params": results["net_only"].get("n_params", 0),
        "kill": kill,
        "elapsed_s": elapsed,
    }

    with open(results_file, "w") as f:
        json.dump(output, f, indent=2)
    print(f"\n  Results saved to {results_file}")

    if kill:
        print(f"\n  VERDICT: KILL — Hybrid does not improve over single components.")
        sys.exit(1)
    else:
        print(f"\n  VERDICT: PASS — Hybrid improves by {results['improvement']:.4f} bpb.")
        sys.exit(0)


if __name__ == "__main__":
    main()