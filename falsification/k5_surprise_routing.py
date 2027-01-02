#!/usr/bin/env python3
"""K5: Surprise routing — skip the net when memory handles the byte.

Tests whether surprise routing can skip the net for easy bytes.
From §12 H3: the net only needs to think about hard bytes.

From the plan:
  - Run the hybrid at inference
  - For each byte, if the memory's top prediction has p > threshold,
    use memory alone
  - Otherwise, blend memory + net (0.5/0.5)
  - Expected: >=35% skip at <=0.01 bpb loss
  - Kill criterion: If loss >0.03 bpb at 25% skip rate, keep the net
    on every byte

FIXED per the 2026-12-27 falsification audit. The original version had
three bugs:
  1. Data: one ~450 B block repeated 500x to 2 MB, 50/50 split — the
     test set was a duplicate of training (overlap 1.000).
  2. The "net" was SimpleByteNet — a 1-byte MLP with NO recurrence and
     NO attention: every position was predicted from a single embedded
     byte, so it could not be a causal sequence model and the routing
     comparison was meaningless. Per the audit fix, K5 now trains and
     reuses the same causal sequence model as K4 (tinylab Model,
     d256 l3 w64, body + tied logits, all-position supervision).
  3. Off-by-one + truncated memory context (original lines 175/209):
     ctx = test[start + t - min(t, 64) : start + t] ends one token
     BEFORE the target (which is test[start+t+1]) and is truncated at
     the chunk boundary (empty at t=0). Fixed: the memory context for
     target test[i+1] is the last 64 bytes test[i-63 : i+1], crossing
     chunk boundaries, precomputed once per test position.

FIXED per the 2026-12-27 review (second pass):
  4. Vacuous verdict: the absolute-threshold sweep (0.5-0.9 on the
     memory's top next-byte probability) skipped at most 0.076% of
     tokens and 0% above 0.6 — a byte-level count memory is rarely
     that confident on English text. best_config and kill_config were
     both null and the verdict defaulted to PASS without exercising
     skipping at all. Fix: (a) add percentile cuts of the memory
     confidence distribution (p50/p65/p75/p90) that target skip rates
     directly, and (b) a three-way verdict — a run that never reaches
     the 25% skip rate the criteria need is INCONCLUSIVE (exit 2),
     never PASS.

Protocol:
  - Real held-out corpus (data.load_corpus): train = first 256 KB,
    test = next 64 KB, disjoint (overlap verified).
  - Memory: CountMemory (200K contexts/order, orders 0-6) fit on train.
  - Net: causal sequence model trained on train (all positions, 2
    epochs, seq_len 64, lr 0.001) — same recipe as K4's net pathway.
  - Baseline: 0.5/0.5 memory/net mixture at every position.
  - Routing: memory alone when its top probability exceeds the
    threshold, else the 0.5/0.5 mixture. Absolute thresholds 0.5-0.9
    plus percentile cuts p50/p65/p75/p90 of the confidence
    distribution (the absolute family alone skipped ~0% of tokens).
  - Fixed seeds (data.set_seed + torch.manual_seed).

Usage:
    uv run python falsification/k5_surprise_routing.py
"""

from __future__ import annotations

# Set threading BEFORE importing torch (must happen first)
import os

os.environ["OMP_NUM_THREADS"] = "12"
os.environ["MKL_NUM_THREADS"] = "12"
os.environ["OPENBLAS_NUM_THREADS"] = "12"
os.environ["NUMEXPR_NUM_THREADS"] = "12"

import json
import math
import sys
import time
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

# Set PyTorch thread count to use all 12 performance cores
torch.set_num_threads(12)

from tinylab.model.core import Model
from tinylab.config import ModelConfig

from falsification.data import load_corpus, overlap_fraction, set_seed
from falsification.memory_model import CountMemory
from falsification.harness import finish

SEED = 42
TRAIN_BYTES = 256 * 1024
TEST_BYTES = 64 * 1024
SEQ_LEN = 64
EPOCHS = 2
LR = 0.001
MEMORY_CONTEXT = 64  # bytes of context fed to CountMemory.predict
THRESHOLDS = [0.5, 0.6, 0.7, 0.8, 0.9]

# Neural test; long-tier execution not wired in issue #17 — smoke only
# until a later issue adds a long-context variant (plan 2.3).
TIERS = ("smoke",)


def create_standard_model() -> Model:
    """Create the causal sequence model (same spec as K4)."""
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
    return Model(config)


def train_net(net: nn.Module, train_tokens: torch.Tensor, device: torch.device) -> dict:
    """Train the causal sequence model on ALL positions of every chunk."""
    optimizer = torch.optim.Adam(net.parameters(), lr=LR)
    n = train_tokens.shape[0]
    total_loss = 0.0
    num_batches = 0

    for epoch in range(EPOCHS):
        for start in range(0, n - SEQ_LEN, SEQ_LEN):
            x = train_tokens[start : start + SEQ_LEN].unsqueeze(0).to(device)
            y = train_tokens[start + 1 : start + SEQ_LEN + 1].unsqueeze(0).to(device)

            optimizer.zero_grad()
            mask = torch.ones_like(x)
            h = net.body(x, mask)
            logits = net.tied_logits(h)  # [1, T, 256]
            loss = F.cross_entropy(logits.reshape(-1, 256), y.reshape(-1))
            loss.backward()
            optimizer.step()
            total_loss += loss.item()
            num_batches += 1

    return {"avg_loss": total_loss / max(num_batches, 1), "batches": num_batches}


def run_k5() -> dict:
    """Run K5: surprise routing test on real held-out text."""
    corpus = load_corpus(100, 2600, 2701, 1342)
    train = corpus[:TRAIN_BYTES]
    test = corpus[TRAIN_BYTES : TRAIN_BYTES + TEST_BYTES]
    frac = overlap_fraction(train, test)
    print(f"  Train {len(train):,} / test {len(test):,} bytes | "
          f"overlap (32-byte windows): {frac:.4f}")

    train_tokens = torch.tensor(list(train), dtype=torch.long)
    test_tokens = torch.tensor(list(test), dtype=torch.long)
    device = torch.device("cpu")

    # ------------------------------------------------------------------
    # 1. Fit memory (CountMemory, streamed over train)
    # ------------------------------------------------------------------
    print("\n  [1/5] Fitting memory (CountMemory)...")
    t0 = time.time()
    memory = CountMemory(max_contexts=200_000, max_orders=6, smoothing=1.0)
    context: list[int] = []
    for byte in train:
        if context:
            memory.record(context, byte)
        context.append(byte)
        if len(context) > 64:
            context = context[-64:]
    print(f"    Memory fitted in {time.time()-t0:.1f}s | tables = {memory.table_sizes()}")

    # ------------------------------------------------------------------
    # 2. Train the causal sequence model (replaces the 1-byte MLP)
    # ------------------------------------------------------------------
    print("\n  [2/5] Training causal sequence model...")
    t0 = time.time()
    torch.manual_seed(SEED)
    net = create_standard_model().to(device)
    n_params = sum(p.numel() for p in net.parameters())
    train_info = train_net(net, train_tokens, device)
    print(f"    Net trained in {time.time()-t0:.1f}s | params = {n_params:,} | "
          f"avg loss = {train_info['avg_loss']:.4f}")

    # ------------------------------------------------------------------
    # 3. Precompute memory probs per test position (aligned to targets)
    # ------------------------------------------------------------------
    # For anchor position i (predicting test[i+1]), context = the last
    # MEMORY_CONTEXT bytes ending AT i — crossing chunk boundaries, and
    # one token further than the original (which stopped at i-1 and was
    # truncated at the chunk start).
    print("\n  [3/5] Precomputing aligned memory probs...")
    t0 = time.time()
    test_np = np.frombuffer(test, dtype=np.uint8)
    n_anchors = len(test) - 1
    mem_probs = np.zeros((n_anchors, 256), dtype=np.float32)
    for i in range(n_anchors):
        lo = max(0, i - MEMORY_CONTEXT + 1)
        mem_probs[i] = memory.predict(list(test_np[lo : i + 1]))
    print(f"    Memory probs: {n_anchors:,} positions in {time.time()-t0:.1f}s")

    # ------------------------------------------------------------------
    # 4. Baseline hybrid + routing sweep (shared net forward per chunk)
    # ------------------------------------------------------------------
    print("\n  [4/5] Baseline hybrid + routing sweep...")
    t0 = time.time()

    # Net probs per chunk: chunk c covers anchors [c*64, c*64+64);
    # logits[j] predicts target test[c*64 + j + 1] = anchor i = c*64+j.
    n_chunks = (len(test) - 1) // SEQ_LEN  # anchors covered by full chunks
    net_chunk_probs = []
    with torch.no_grad():
        for c in range(n_chunks):
            start = c * SEQ_LEN
            x = test_tokens[start : start + SEQ_LEN].unsqueeze(0).to(device)
            mask = torch.ones_like(x)
            h = net.body(x, mask)
            logits = net.tied_logits(h)
            net_chunk_probs.append(F.softmax(logits[0], dim=-1).cpu().numpy())
    net_probs_all = np.concatenate(net_chunk_probs, axis=0)  # [n_chunks*64, 256]

    # Baseline: 0.5/0.5 mixture at every covered anchor.
    total_lp_hybrid = 0.0
    hybrid_tokens = 0
    for c in range(n_chunks):
        base = c * SEQ_LEN
        for j in range(SEQ_LEN):
            i = base + j  # anchor; target = test[i+1]
            target = int(test_np[i + 1])
            blended = 0.5 * mem_probs[i] + 0.5 * net_probs_all[i]
            total_lp_hybrid += math.log(max(blended[target], 1e-30))
            hybrid_tokens += 1
    hybrid_bpb = -total_lp_hybrid / (hybrid_tokens * math.log(2))
    print(f"    Baseline hybrid bpb: {hybrid_bpb:.4f} ({hybrid_tokens:,} tokens)")

    # Routing sweep — two families of skip rules:
    #  - absolute thresholds on the memory's top next-byte probability
    #    (the plan's literal rule), and
    #  - percentile cuts of that confidence distribution, which target a
    #    skip rate directly.
    # The absolute family alone was vacuous (2026-12-27 review): a
    # byte-level count memory's top probability rarely exceeds 0.5 on
    # English text, so thresholds 0.5-0.9 skipped ~0% of tokens.
    mem_max = mem_probs.max(axis=1)
    percentile_cuts = {q: float(np.percentile(mem_max, q))
                       for q in (50, 65, 75, 90)}
    print(f"    Memory top-prob: median={np.median(mem_max):.4f} "
          f"p90={np.percentile(mem_max, 90):.4f} max={mem_max.max():.4f}")
    for q, cut in percentile_cuts.items():
        print(f"    percentile cut p{q}: {cut:.4f}")

    def evaluate_skip(skip_fn) -> dict:
        total_lp = 0.0
        tokens = 0
        skipped = 0
        for c in range(n_chunks):
            base = c * SEQ_LEN
            for j in range(SEQ_LEN):
                i = base + j
                target = int(test_np[i + 1])
                mp = mem_probs[i]
                if skip_fn(mp):
                    p = mp[target]  # skip the net: memory alone
                    skipped += 1
                else:
                    p = 0.5 * mp[target] + 0.5 * net_probs_all[i][target]
                total_lp += math.log(max(p, 1e-30))
                tokens += 1
        routing_bpb = -total_lp / (tokens * math.log(2))
        skip_rate = skipped / tokens * 100
        return {
            "bpb": routing_bpb,
            "bpb_change": routing_bpb - hybrid_bpb,
            "skip_rate": skip_rate,
            "skipped": skipped,
            "routed": tokens - skipped,
            "tokens": tokens,
        }

    routing_results = {}
    for threshold in THRESHOLDS:
        r = evaluate_skip(lambda mp, t=threshold: mp.max() > t)
        routing_results[f"abs>{threshold:.1f}"] = r
        print(f"    abs>{threshold:.1f}: bpb={r['bpb']:.4f}, "
              f"change={r['bpb_change']:+.4f}, skip={r['skip_rate']:.1f}%")
    for q, cut in percentile_cuts.items():
        r = evaluate_skip(lambda mp, c=cut: mp.max() >= c)
        routing_results[f"p{q}"] = r
        print(f"    p{q} (cut {cut:.4f}): bpb={r['bpb']:.4f}, "
              f"change={r['bpb_change']:+.4f}, skip={r['skip_rate']:.1f}%")

    print(f"    Sweep took {time.time()-t0:.1f}s")

    # ------------------------------------------------------------------
    # 5. Find best routing config
    # ------------------------------------------------------------------
    print("\n  [5/5] Finding best routing configuration...")

    # Acceptance (plan): >=35% skip at <=0.01 bpb loss.
    best_config = None
    for label, r in routing_results.items():
        if r["skip_rate"] >= 35 and r["bpb_change"] <= 0.01:
            if best_config is None or r["bpb_change"] < best_config["bpb_change"]:
                best_config = {**r, "config": label}

    # Kill (plan): >=25% skip at >0.03 bpb loss.
    kill_config = None
    for label, r in routing_results.items():
        if r["skip_rate"] >= 25 and r["bpb_change"] > 0.03:
            kill_config = {**r, "config": label}
            break

    # Vacuity guard (2026-12-27 review fix): the original verdict
    # defaulted to PASS when neither config fired. If no config reached
    # the 25% skip rate the criteria need, the test exercised nothing —
    # that is INCONCLUSIVE (exit 2), never PASS.
    max_skip_rate = max(r["skip_rate"] for r in routing_results.values())
    exercised = max_skip_rate >= 25.0

    if kill_config is not None:
        verdict = "KILL"
    elif best_config is not None:
        verdict = "PASS"
    else:
        verdict = "INCONCLUSIVE"
    print(f"    Max skip rate reached: {max_skip_rate:.1f}% "
          f"({'criteria exercised' if exercised else 'BELOW the 25% the criteria need'})")
    print(f"    Verdict: {verdict}")

    return {
        "train_bytes": len(train),
        "test_bytes": len(test),
        "overlap_fraction": round(frac, 4),
        "n_params": n_params,
        "hybrid_bpb": hybrid_bpb,
        "routing_results": routing_results,
        "best_config": best_config,
        "kill_config": kill_config,
        "max_skip_rate": max_skip_rate,
        "exercised": exercised,
        "verdict": verdict,
    }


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
            "k5_surprise_routing",
            {"test": "k5_surprise_routing",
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
    print("=" * 70)
    print("K5: Surprise routing — skip the net when memory handles it")
    print("=" * 70)
    set_seed(SEED)
    torch.manual_seed(SEED)

    t0 = time.time()
    results = run_k5()
    elapsed = time.time() - t0

    print(f"\n{'=' * 70}")
    print("RESULTS SUMMARY")
    print("=" * 70)
    print(f"  Hybrid baseline bpb: {results['hybrid_bpb']:.4f}")

    best = results["best_config"]
    kill = results["kill_config"]
    verdict = results["verdict"]

    if best:
        print(f"\n  Best routing config (acceptance: >=35% skip, <=0.01 bpb):")
        print(f"    Config:        {best['config']}")
        print(f"    Skip rate:     {best['skip_rate']:.1f}%")
        print(f"    BPB change:    {best['bpb_change']:+.4f}")
    else:
        print(f"\n  No config meets the acceptance criterion "
              f"(>=35% skip at <=0.01 bpb loss).")

    if kill:
        print(f"\n  Kill criterion met (>0.03 bpb at >=25% skip):")
        print(f"    Config:        {kill['config']}")
        print(f"    Skip rate:     {kill['skip_rate']:.1f}%")
        print(f"    BPB change:    {kill['bpb_change']:+.4f}")
    else:
        print(f"  No config meets the kill criterion "
              f"(>0.03 bpb at >=25% skip).")

    print(f"\n  Time: {elapsed:.1f}s")

    # Save results
    results_dir = Path(__file__).parent / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    results_file = results_dir / "k5_surprise_routing.json"

    output = {
        "test": "k5_surprise_routing",
        "description": "Surprise compute routing (audit-fixed: causal net, aligned memory ctx)",
        "seed": SEED,
        "train_bytes": results["train_bytes"],
        "test_bytes": results["test_bytes"],
        "overlap_fraction": results["overlap_fraction"],
        "n_params": results["n_params"],
        "hybrid_bpb": results["hybrid_bpb"],
        "routing_results": {
            str(k): {
                "bpb": v["bpb"],
                "bpb_change": v["bpb_change"],
                "skip_rate": v["skip_rate"],
                "skipped": v["skipped"],
                "routed": v["routed"],
                "tokens": v["tokens"],
            }
            for k, v in results["routing_results"].items()
        },
        "best_config": best,
        "kill_config": kill,
        "max_skip_rate": results["max_skip_rate"],
        "exercised": results["exercised"],
        "verdict": verdict,
        "elapsed_s": elapsed,
    }

    with open(results_file, "w") as f:
        json.dump(output, f, indent=2)
    print(f"\n  Results saved to {results_file}")

    if verdict == "KILL":
        print(f"\n  VERDICT: KILL — routing causes >0.03 bpb loss at >=25% skip.")
        print("  The 'net only thinks about hard bytes' claim fails.")
        sys.exit(1)
    if verdict == "PASS":
        print(f"\n  VERDICT: PASS — {best['skip_rate']:.1f}% skip at "
              f"{best['bpb_change']:+.4f} bpb (<= 0.01 loss).")
        sys.exit(0)
    print("\n  VERDICT: INCONCLUSIVE — no config met the acceptance or kill")
    print(f"  criterion. Max skip rate reached: {results['max_skip_rate']:.1f}%.")
    if not results["exercised"]:
        print("  The sweep never reached the 25% skip rate the criteria need;")
        print("  the original suite would have called this a vacuous PASS.")
    sys.exit(2)


if __name__ == "__main__":
    main()