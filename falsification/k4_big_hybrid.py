#!/usr/bin/env python3
"""K4-big: hybrid with STRONG count memory — the plan's stop-rule gate.

From the plan (§5 Phase 0b, §7 stop rules):
  K4-big = HashNGramBaseline(order=5) fit on the FULL train split
  (~10.4 MB), neural net on 1 MiB. This gives the count-memory pathway
  far more data than K4's SimpleMemory(order=4) on 256 KiB, so the
  hybrid-vs-best-single comparison is no longer limited by a weak
  memory.

  Rule (plan §5 K4, unchanged): PASS if hybrid <= best_single - 0.05.
  STOP RULE: if K4-big FAILS that bar with this strong memory, the
  count-memory pathway adds < 0.05 bpb over the best single model, so
  the count-memory-dependent later tests (K25, K28, K30, K34) are
  skipped and the work is written up memory-only.

  KILL  if hybrid does not beat the best single at all (improvement <= 0)
  PASS  if mean improvement >= 0.05 (hybrid beats best single by >= 0.05)
  INCONCLUSIVE in between.

Data hygiene: memory fits on train_test_split(corpus, TEST)[0] (the
train side ONLY), the net trains on the first 1 MiB of that same train
side, and both are evaluated on the held-out test tail. The memory
therefore never sees the test bytes (no leakage), while still getting
~10x more training data than the net.

3 seeds (harness.SEEDS). The memory fit and its logits are
seed-independent (HashNGramBaseline is deterministic), so they are
computed once; only the net/hybrid training is re-run per seed.

Long-context tiers (issue #17, plan rev 3): K4-big is the registered
suite reference and the #17 baseline (note N4), so it is the one test
wired for the full ladder. ``--tier`` selects one or more of smoke /
16k / 128k / 1m (CLI wins over the FALSIFICATION_TIER env; an unknown
name is an argparse usage error, exit 2). The smoke tier keeps its exact
today behaviour and output file; every long tier writes
results/k4_big_hybrid__<tier>.json with the tier/provenance stamps.

Usage:
    uv run python falsification/k4_big_hybrid.py                    # smoke
    uv run python falsification/k4_big_hybrid.py --tier 16k         # one tier
    uv run python falsification/k4_big_hybrid.py --tier 16k,128k,1m # ladder
"""

from __future__ import annotations

import argparse
import json
import os
import random
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from falsification.threading_utils import setup_threading, set_torch_threads

setup_threading(12)  # OMP/MKL/OPENBLAS/NUMEXPR=12 + macOS P-core QoS (before torch)

import math

import numpy as np
import torch
import torch.nn.functional as F

set_torch_threads(12)

from falsification import tiers as _tiers
from falsification.data import load_corpus, overlap_fraction, set_seed, train_test_split
from falsification.memory_model import HashNGramBaseline
from falsification.harness import (
    EXIT, PRODUCTION_TIERS, RESULTS, SEEDS, assert_split, base_payload,
    combine_tier_verdicts, finish, write_tier_failure,
)
# Timing hygiene for the rule-6(a) throughput protocol (plan §2.4 rule 6a,
# §2.5 "Timing hygiene"): 1 warm-up + >= 3 timed repeats, median + spread.
# This is the first RUNNER-side import of longctx_metrics — the module was
# built + unit-tested in slice 4 but never wired into a runner (review M1).
from falsification.longctx_metrics import TOK_S_ROUNDED_DP, timed_repeats
# Model-dependent needle/NIAH runner (plan §2.5 metric 6 / M5, review M1).
# longctx_runners imports longctx_metrics only (no cycle back into this
# module); precompute_mem_logits is INJECTED by the caller, so this module
# stays free of any K4-big import. Wiring it here is the second runner-side
# metric import (review M1: the runner must call the metrics, not just tests).
from falsification.longctx_runners import needle_recall_probe

# Reuse K4's audit-fixed hybrid/net/training pieces (they are memory-agnostic:
# the hybrid consumes PRECOMPUTED memory logits, so swapping SimpleMemory for
# HashNGramBaseline only changes how those logits are produced).
from falsification.k4_hybrid import (
    EPOCHS, LR, SEQ_LEN, HybridModel, NetOnly, create_standard_model,
    iterate_chunks, train_and_eval,
)

# One fresh child per tier (run_all.run_phase_in_child): an OOM / timeout /
# crash becomes a recorded INCONCLUSIVE instead of a parent crash whose exit
# code run_all's STATUS_BY_EXIT would misread as KILL, and each tier's peak
# RSS is measured (plan notes N1/N2). run_all has a __main__ guard and no
# module-level side effects, so this import is cycle-safe.
from falsification.run_all import run_phase_in_child

TEST_BYTES = 256 * 1024        # held-out tail (same convention as K0)
NET_TRAIN_BYTES = 1024 * 1024  # net trains on 1 MiB (plan: "net on 1 MiB")
MEMORY_ORDER = 5               # HashNGramBaseline order (plan: "order=5")
PASS_MARGIN = 0.05

# K4-big is the registered suite reference and the #17 baseline (plan Task 3,
# note N4): the one test wired for the full ladder. --tier selects the tiers
# to run (see main()); the smoke tier keeps its exact today behaviour.
TIERS = ("smoke", "16k", "128k", "1m")


def precompute_mem_logits(mem: HashNGramBaseline, tokens: torch.Tensor) -> torch.Tensor:
    """Memory log-prob logits for every position, ALIGNED WITH THE NET.

    Position t predicts token t+1 (same target as the net's tied_logits),
    using the last `order` bytes tokens[t-order+1 : t+1] as context.
    Positions t < order-1 have no full context and get zeros (uniform).
    """
    n = tokens.shape[0]
    order = mem.order
    out = torch.zeros(n, 256)
    arr = np.frombuffer(tokens.numpy().tobytes(), dtype=np.uint8)
    for t in range(order - 1, n):
        ctx = arr[t - order + 1: t + 1]
        probs = mem.predict(ctx)
        out[t] = torch.log(torch.from_numpy(probs).float())
    return out


def memory_only_bpb(mem: HashNGramBaseline, test: bytes) -> float:
    """HashNGramBaseline bpb on held-out test bytes (K0 evaluation pattern)."""
    td = np.frombuffer(test, dtype=np.uint8)
    order = mem.order
    total_lp = 0.0
    n = 0
    for i in range(order, len(td)):
        total_lp += mem.log_prob(td[i - order: i], int(td[i]))
        n += 1
    return -total_lp / (n * math.log(2)) if n else float("inf")


def count_training_windows(n_bytes: int, seq_len: int) -> int:
    """How many training windows ``iterate_chunks`` yields over ``n_bytes``.

    Mirrors ``k4_hybrid.iterate_chunks`` (yields starts from
    ``range(0, n - seq_len, seq_len)``), so the count is
    ``(n_bytes - 1) // seq_len`` for ``n_bytes >= 1`` and 0 otherwise.
    Pure function so the plan §2.4 rule-6 arithmetic (63 / 7 / 0 windows
    at L = 16k / 128k / 1m for the declared 1 MiB net train) is testable
    without touching the corpus or training anything.
    """
    if seq_len <= 0:
        raise ValueError(f"seq_len must be positive, got {seq_len}")
    if n_bytes <= 0:
        return 0
    return (n_bytes - 1) // seq_len


def tier_in_book_split(corpus: bytes, seq_len: int) -> tuple[bytes, bytes]:
    """In-book Gutenberg split for a long tier (plan §2.4 rule 1).

    train = ``corpus[:NET_TRAIN_BYTES]`` (the declared 1 MiB net train),
    test = the NEXT ``N_EVAL * seq_len + 1`` bytes (N_EVAL held-out windows
    of one context length each, plus one byte so the last window has a
    target). The smoke tier keeps its tail split (``train_test_split``);
    the two splits are NOT comparable, and each result labels its
    ``data_rule`` (plan §2.4 rule 1 / M2 fix).
    """
    test_bytes = _tiers.N_EVAL * seq_len + 1
    train = corpus[:NET_TRAIN_BYTES]
    test = corpus[NET_TRAIN_BYTES:NET_TRAIN_BYTES + test_bytes]
    return train, test


def eval_at_length(model: torch.nn.Module, mem_logits: torch.Tensor,
                   test_tokens: torch.Tensor, seq_len: int) -> dict:
    """Evaluate an ALREADY-TRAINED model at context length ``seq_len``.

    Plan §2.4 rule 6(b) length extrapolation (review M6): the smoke-trained
    model is evaluated at the tier length with NO further training, so the
    quality number is an extrapolation (``trained_at`` < ``seq_len``), never
    a fresh fit at L. Mirrors ``k4_hybrid.train_and_eval``'s evaluation loop
    exactly — all positions of every chunk, full-chunk cross-entropy over
    ``[T, 256]`` — but skips the training loop, so the model is untouched.

    ``mem_logits`` must be aligned with ``test_tokens`` under the same
    convention as ``precompute_mem_logits`` (position t predicts token t+1).
    Returns ``{"bpb", "tokens", "seq_len"}``; ``bpb`` is ``inf`` when the
    test slice yields no full ``seq_len`` window.
    """
    device = next(model.parameters()).device
    total_lp = 0.0
    tokens_eval = 0
    with torch.no_grad():
        for start, x, y in iterate_chunks(test_tokens, seq_len):
            x = x.to(device)
            y = y.to(device)
            mem = mem_logits[start:start + seq_len].unsqueeze(0).to(device)
            logits = model(x, mem)
            log_probs = F.log_softmax(logits.reshape(-1, 256), dim=-1)
            target_lp = log_probs.gather(1, y.reshape(-1, 1)).squeeze(1)
            total_lp += target_lp.sum().item()
            tokens_eval += y.numel()
    bpb = -total_lp / (tokens_eval * math.log(2)) if tokens_eval else float("inf")
    return {"bpb": bpb, "tokens": tokens_eval, "seq_len": seq_len}


def train_throughput_at_length(model: torch.nn.Module, mem_logits: torch.Tensor,
                               train_tokens: torch.Tensor, seq_len: int,
                               *, warmup: int = 1, steps: int = 3) -> dict:
    """Rule 6(a) throughput protocol: time fixed optimizer steps at length L.

    Plan §2.4 rule 6(a) (review M6 / M1): 1 warm-up + ``steps`` (>= 3) timed
    optimizer steps, each processing one ``seq_len`` window, under the §2.5
    timing hygiene (``longctx_metrics.timed_repeats``). Reports train wall
    tok/s = ``seq_len / median step time``. **No quality claim comes from
    this protocol** — it answers "can we step at L, and how fast", not "is
    the model any good at L" (``quality_claim`` is stamped False).

    The model IS trained by this (weights move), so a caller that needs a
    clean model for the quality protocol must evaluate quality first or pass
    a separate model. Chunk slicing + device moves happen OUTSIDE the timed
    region; only the forward/backward/step is timed. Raises ``ValueError``
    when the train slice yields fewer than ``warmup + steps`` windows.
    """
    if steps < 3:
        raise ValueError("timing hygiene requires >= 3 timed steps")
    device = next(model.parameters()).device
    optimizer = torch.optim.Adam(model.parameters(), lr=LR)
    # Pre-cut + move the chunks we will step on (setup stays OUT of the
    # timed region — rule #11: diagnostics never inflate the throughput).
    chunks = []
    for start, x, y in iterate_chunks(train_tokens, seq_len):
        if len(chunks) >= warmup + steps:
            break
        chunks.append((x.to(device), y.to(device),
                       mem_logits[start:start + seq_len].unsqueeze(0).to(device)))
    if len(chunks) < warmup + steps:
        raise ValueError(
            f"throughput protocol needs >= {warmup + steps} windows at "
            f"seq_len {seq_len}, got {len(chunks)}")
    cursor = {"i": 0}

    def one_step():
        x, y, mem = chunks[cursor["i"]]
        cursor["i"] += 1
        optimizer.zero_grad()
        logits = model(x, mem)
        loss = F.cross_entropy(logits.reshape(-1, 256), y.reshape(-1))
        loss.backward()
        optimizer.step()

    stats = timed_repeats(one_step, warmup=warmup, repeats=steps)
    median_s = stats["median_s"]
    tok_s = round(seq_len / median_s, TOK_S_ROUNDED_DP) if median_s > 0 else None
    return {
        "protocol": "fixed_step_train_throughput",
        "seq_len": seq_len,
        "warmup": stats["warmup"],
        "steps": stats["repeats"],
        "median_step_s": median_s,
        "spread_s": stats["spread_s"],
        "step_times_s": stats["times_s"],
        "tok_s": tok_s,
        "quality_claim": False,  # rule 6a: throughput only, never quality
    }


def _run_smoke() -> None:
    print("=" * 70)
    print(f"K4-big: strong-memory hybrid  (order={MEMORY_ORDER}, "
          f"net={NET_TRAIN_BYTES:,}, seeds={list(SEEDS)})")
    print("=" * 70)

    t0 = time.time()
    corpus = load_corpus(100, 2600, 2701, 1342)
    train, test = train_test_split(corpus, TEST_BYTES)
    frac = overlap_fraction(train, test)
    print(f"  corpus {len(corpus):,} | train {len(train):,} / test {len(test):,} "
          f"| overlap {frac:.4f}")
    if frac > 0.01:
        print("  split hygiene broken — refusing to run")
        sys.exit(2)

    # --- Strong count memory: fit ONCE on the full train side (deterministic) ---
    mem = HashNGramBaseline(order=MEMORY_ORDER)
    t_fit = time.time()
    mem.fit(np.frombuffer(train, dtype=np.uint8))
    print(f"  HashNGramBaseline(order={MEMORY_ORDER}) fit on {len(train):,} B "
          f"({mem.memory_mb():.2f} MiB, {time.time() - t_fit:.0f}s)")

    mem_bpb = memory_only_bpb(mem, test)
    print(f"  Memory-only bpb (on test) = {mem_bpb:.4f}")

    # Net trains on the first 1 MiB of the train side.
    net_train = train[:NET_TRAIN_BYTES]
    net_train_tokens = torch.tensor(list(net_train), dtype=torch.long)
    test_tokens = torch.tensor(list(test), dtype=torch.long)

    # Memory logits for the net's train window + the test window (once).
    t_pre = time.time()
    print("  Precomputing aligned memory logits (net-train + test) ...")
    mem_train_logits = precompute_mem_logits(mem, net_train_tokens)
    mem_test_logits = precompute_mem_logits(mem, test_tokens)
    mem_zeros_train = torch.zeros(net_train_tokens.shape[0], 256)
    mem_zeros_test = torch.zeros(test_tokens.shape[0], 256)
    print(f"    precompute {time.time() - t_pre:.0f}s")

    per_seed = []
    for seed in SEEDS:
        print(f"\n  --- seed {seed} ---")
        set_seed(seed)
        torch.manual_seed(seed)

        # Net-only baseline (1 MiB).
        t_net = time.time()
        torch.manual_seed(seed)
        net_model = NetOnly(create_standard_model())
        net_res = train_and_eval(net_model, net_train_tokens, test_tokens,
                                 mem_zeros_train, mem_zeros_test)
        net_s = time.time() - t_net

        # Hybrid (net 1 MiB + strong memory logits).
        t_hy = time.time()
        torch.manual_seed(seed)
        hybrid_model = HybridModel(create_standard_model(), mem)
        hy_res = train_and_eval(hybrid_model, net_train_tokens, test_tokens,
                                mem_train_logits, mem_test_logits)
        hy_s = time.time() - t_hy
        gate_alpha = torch.sigmoid(hybrid_model.gate).item()

        best_single = min(mem_bpb, net_res["bpb"])
        improvement = best_single - hy_res["bpb"]
        per_seed.append({
            "seed": seed,
            "mem_bpb": mem_bpb,
            "net_bpb": net_res["bpb"],
            "hybrid_bpb": hy_res["bpb"],
            "best_single": best_single,
            "improvement": improvement,
            "gate_alpha": round(gate_alpha, 4),
            "net_s": round(net_s, 1),
            "hybrid_s": round(hy_s, 1),
        })
        print(f"    net={net_res['bpb']:.4f} | hybrid={hy_res['bpb']:.4f} | "
              f"best_single={best_single:.4f} | improvement={improvement:+.4f} "
              f"| gate α={gate_alpha:.3f}")

    elapsed = time.time() - t0

    def mean(key):
        vals = [r[key] for r in per_seed]
        return sum(vals) / len(vals)

    mean_improvement = mean("improvement")
    mean_net = mean("net_bpb")
    mean_hybrid = mean("hybrid_bpb")

    if mean_improvement >= PASS_MARGIN:
        verdict = "PASS"
        reason = f"hybrid beats best single by {mean_improvement:+.4f} >= {PASS_MARGIN}"
    elif mean_improvement <= 0.0:
        verdict = "KILL"
        reason = f"hybrid does not beat best single ({mean_improvement:+.4f} <= 0)"
    else:
        verdict = "INCONCLUSIVE"
        reason = (f"improvement {mean_improvement:+.4f} in (0, {PASS_MARGIN}) — "
                  f"strong memory adds less than the {PASS_MARGIN} bar")

    stop_rule = mean_improvement < PASS_MARGIN
    print(f"\n{'=' * 70}")
    print("AGGREGATE (seed means)")
    print("=" * 70)
    print(f"  memory-only={mem_bpb:.4f} | net={mean_net:.4f} | hybrid={mean_hybrid:.4f}")
    print(f"  mean improvement over best single: {mean_improvement:+.4f} bpb")
    print(f"  PASS if >= {PASS_MARGIN} | KILL if <= 0")
    if stop_rule:
        print(f"  STOP RULE: strong memory adds < {PASS_MARGIN} bpb -> "
              f"skip K25/K28/K30/K34, write up memory-only")

    payload = base_payload(
        "k4_big_hybrid",
        "Hybrid with strong count memory (HashNGramBaseline order=5 on full "
        "train split) + net on 1 MiB; the plan's stop-rule gate (§5 K4)",
        ["§12 H10"],
        list(SEEDS), NET_TRAIN_BYTES, TEST_BYTES, corpus=corpus,
    )
    payload |= {
        "memory_order": MEMORY_ORDER,
        "memory_train_bytes": len(train),
        "memory_mib": round(mem.memory_mb(), 2),
        "net_train_bytes": NET_TRAIN_BYTES,
        "memory_only_bpb": mem_bpb,
        "mean_net_bpb": mean_net,
        "mean_hybrid_bpb": mean_hybrid,
        "mean_improvement": mean_improvement,
        "per_seed": [{k: (round(v, 4) if isinstance(v, float) else v)
                      for k, v in r.items()} for r in per_seed],
        "pass_margin": PASS_MARGIN,
        "stop_rule_triggered": stop_rule,
        "overlap_fraction": round(frac, 4),
        "elapsed_s": round(elapsed, 1),
    }
    finish("k4_big_hybrid", payload, verdict, reason)


def _run_tier(tier: str) -> None:
    """Run ONE long tier end to end and finish() (child-process body).

    Module-level so the multiprocessing "spawn" context can pickle it by
    reference. Writes results/k4_big_hybrid__<tier>.json via finish() and
    exits; the parent reads that JSON as the source of truth for the
    verdict (the child's finish() SystemExit is caught by run_all's worker,
    so the child exit code is NOT the verdict channel).

    Protocol (plan §2.4 rule 6, review M6): the DECLARED train data (1 MiB
    net train) at the tier's seq_len yields ``count_training_windows``
    windows. 0 windows means the quality protocol cannot train, so the tier
    is recorded INCONCLUSIVE "untrained" with NO corpus work and NO quality
    number (K4-big @ 1m is the expected 0-window path). Otherwise the
    quality protocol is the SMOKE RECIPE + LENGTH-EXTRAPOLATION (rule 6b):
    train the model at the smoke context length (``SEQ_LEN``), then evaluate
    that SAME in-memory model at the tier length L with NO further training
    (K4-big saves no checkpoints, so train + evaluate happen in one child —
    the owner-ruled plan-consistent recipe). The result is stamped
    ``trained_at=SEQ_LEN`` + ``extrapolated_length=True``; the harness caps
    only the 1m bonus on ``extrapolated`` (harness.py:280), so 16k/128k
    verdicts are unaffected by the label. Separately, the rule-6(a)
    fixed-step throughput protocol times a fixed number of optimizer steps
    at L — throughput only, ``quality_claim=False``, never a quality claim.
    """
    spec = _tiers.TIERS[tier]
    seq_len = spec.context_length  # non-None for every long tier
    t0 = time.time()

    # --- 0-window guard: fires BEFORE any corpus or training work. ---
    windows = count_training_windows(NET_TRAIN_BYTES, seq_len)
    if windows == 0:
        finish(
            "k4_big_hybrid",
            {"test": "k4_big_hybrid",
             "tier_request": tier,
             "seq_len": seq_len,
             "train_bytes_declared": NET_TRAIN_BYTES,
             "training_windows_at_seq_len": 0},
            "INCONCLUSIVE",
            f"0 training windows at seq_len {seq_len} for the declared "
            f"{NET_TRAIN_BYTES:,} train bytes — the quality protocol cannot "
            "train at this tier (plan §2.4 rule 6 guard); no quality number "
            "is produced from 0 steps",
            tier=tier,
            tier_status="untrained",
            data_rule=_tiers.DATA_RULE_GUTENBERG_INBOOK,
            n_eval=_tiers.N_EVAL,
        )

    # --- Data: in-book split (rule 1) + mandatory overlap checks (rule 4). ---
    corpus = load_corpus(100, 2600, 2701, 1342)
    train, test = tier_in_book_split(corpus, seq_len)
    test_bytes_wanted = _tiers.N_EVAL * seq_len + 1
    if len(test) < test_bytes_wanted:
        # Rule 3 safety net: the held-out slice does not fit in one book.
        # The default corpus fits every declared tier, so this is a guard,
        # not a live path; the rule-5 HF fallback is not wired for K4-big.
        finish(
            "k4_big_hybrid",
            {"test": "k4_big_hybrid", "tier_request": tier, "seq_len": seq_len,
             "corpus_bytes": len(corpus),
             "test_bytes_wanted": test_bytes_wanted,
             "test_bytes_available": len(test)},
            "INCONCLUSIVE",
            f"corpus too short for the in-book {test_bytes_wanted:,}-byte "
            f"held-out slice at {tier} (plan §2.4 rule 3); the rule-5 "
            "fallback corpus is not wired for K4-big",
            tier=tier,
            tier_status="not_applicable",
            data_rule=_tiers.DATA_RULE_GUTENBERG_INBOOK,
            n_eval=_tiers.N_EVAL,
        )

    frac32 = assert_split(train, test, window=32, max_overlap=0.01)
    frac256 = overlap_fraction(train, test, window=256)
    if frac256 >= 0.01:
        finish(
            "k4_big_hybrid",
            {"test": "k4_big_hybrid", "tier_request": tier, "seq_len": seq_len,
             "overlap": {"window32": round(frac32, 4),
                         "window256": round(frac256, 4)}},
            "INCONCLUSIVE",
            f"256-byte split overlap {frac256:.4f} >= 0.01 — split hygiene "
            "broken for this tier (plan §2.4 rule 4)",
            tier=tier,
            tier_status="not_applicable",
            data_rule=_tiers.DATA_RULE_GUTENBERG_INBOOK,
            n_eval=_tiers.N_EVAL,
        )
    overlap_record = {"window32": round(frac32, 4), "window256": round(frac256, 4)}
    print(f"  [{tier}] corpus {len(corpus):,} | train {len(train):,} / "
          f"test {len(test):,} | overlap32 {frac32:.4f} / overlap256 {frac256:.4f}")

    # --- Strong count memory: same recipe as smoke (fit on full train side). ---
    mem = HashNGramBaseline(order=MEMORY_ORDER)
    mem.fit(np.frombuffer(train, dtype=np.uint8))
    mem_bpb = memory_only_bpb(mem, test)
    print(f"  [{tier}] memory-only bpb = {mem_bpb:.4f}")

    # --- Net train + aligned memory logits (same recipe, at seq_len). ---
    net_train = train[:NET_TRAIN_BYTES]
    net_train_tokens = torch.tensor(list(net_train), dtype=torch.long)
    test_tokens = torch.tensor(list(test), dtype=torch.long)
    mem_train_logits = precompute_mem_logits(mem, net_train_tokens)
    mem_test_logits = precompute_mem_logits(mem, test_tokens)
    mem_zeros_train = torch.zeros(net_train_tokens.shape[0], 256)
    mem_zeros_test = torch.zeros(test_tokens.shape[0], 256)

    # --- Quality protocol (plan §2.4 rule 6b, review M6): SMOKE RECIPE then
    # LENGTH-EXTRAPOLATION. Train at the smoke context length (SEQ_LEN), then
    # evaluate that SAME in-memory model at the tier length L with NO further
    # training. K4-big saves no checkpoints, so train + eval happen here in
    # one child (owner-ruled, plan-consistent). The quality number is an
    # extrapolation: trained_at=SEQ_LEN < L.
    per_seed = []
    total_steps = 0
    for seed in SEEDS:
        print(f"\n  [{tier}] --- seed {seed} ---")
        set_seed(seed)

        # (1) Train the SMOKE model AT the smoke context length (SEQ_LEN).
        #     train_and_eval also evaluates at SEQ_LEN; we keep only its
        #     optimizer_steps + train_s (the smoke-train cost) and ignore the
        #     smoke bpb — the tier quality number comes from eval at L below.
        torch.manual_seed(seed)
        net_model = NetOnly(create_standard_model())
        net_smoke = train_and_eval(net_model, net_train_tokens, test_tokens,
                                   mem_zeros_train, mem_zeros_test, seq_len=SEQ_LEN)

        torch.manual_seed(seed)
        hybrid_model = HybridModel(create_standard_model(), mem)
        hy_smoke = train_and_eval(hybrid_model, net_train_tokens, test_tokens,
                                  mem_train_logits, mem_test_logits, seq_len=SEQ_LEN)
        steps = net_smoke["optimizer_steps"] + hy_smoke["optimizer_steps"]
        total_steps += steps
        gate_alpha = torch.sigmoid(hybrid_model.gate).item()

        # (2) LENGTH-EXTRAPOLATE: evaluate the smoke-trained models at the
        #     tier length L with no further training (rule 6b). NetOnly
        #     ignores the memory logits; the hybrid consumes the test memory
        #     logits aligned with test_tokens.
        net_at_L = eval_at_length(net_model, mem_zeros_test, test_tokens, seq_len)
        hy_at_L = eval_at_length(hybrid_model, mem_test_logits, test_tokens, seq_len)

        best_single = min(mem_bpb, net_at_L["bpb"])
        improvement = best_single - hy_at_L["bpb"]
        per_seed.append({
            "seed": seed,
            "mem_bpb": mem_bpb,
            "net_bpb": net_at_L["bpb"],
            "hybrid_bpb": hy_at_L["bpb"],
            "best_single": best_single,
            "improvement": improvement,
            "gate_alpha": round(gate_alpha, 4),
            # net_s/hybrid_s are the SMOKE-train loop seconds (train_and_eval
            # "train_s" at SEQ_LEN) — not wall time, not the eval-at-L cost.
            "net_s": round(net_smoke["train_s"], 1),
            "hybrid_s": round(hy_smoke["train_s"], 1),
            "optimizer_steps": steps,
        })
        print(f"    net@L={net_at_L['bpb']:.4f} | hybrid@L={hy_at_L['bpb']:.4f} | "
              f"best_single={best_single:.4f} | improvement={improvement:+.4f} "
              f"| steps={steps} (trained_at={SEQ_LEN})")

    # --- Rule 6(a) throughput protocol: fixed-step timing AT the tier length
    # L (1 warm-up + >=3 timed, §2.5 hygiene). THROUGHPUT ONLY — stamped
    # quality_claim=False, never feeds the quality verdict. A fresh model so
    # the protocol's optimizer steps cannot contaminate the quality model.
    torch.manual_seed(SEEDS[0])
    tp_model = HybridModel(create_standard_model(), mem)
    throughput = train_throughput_at_length(tp_model, mem_train_logits,
                                            net_train_tokens, seq_len)
    print(f"  [{tier}] rule-6a throughput @L={seq_len}: {throughput['tok_s']} tok/s "
          f"(median step {throughput['median_step_s']:.4f}s over "
          f"{throughput['steps']} timed steps)")

    # --- §2.5 metric 6 / M5: needle/NIAH long-range recall probe (review M1:
    # the runner must CALL the metrics, not leave them test-side). K4-big is
    # the declared NEGATIVE control (N4): it trains at the smoke length
    # (SEQ_LEN), so it has no long-range recall of random passkeys and the
    # paired gate is EXPECTED NULL (~0) at every depth. The probe's recall
    # SENSITIVITY is unit-tested separately (the LagCopy recall-detection test
    # in test_longctx_runners.py), not proven by this run. Deterministic
    # filler + seeded rng => reproducible. Uses the smoke-trained quality
    # model (NOT tp_model, which the rule-6(a) protocol optimizer steps
    # contaminated). LONG-TIER ONLY: _run_tier is never reached for smoke
    # (smoke has context_length=None and bypasses this whole path), so the
    # smoke payload stays bit-identical. Runs inside the tier's timed child;
    # the 4x time budget (R1) absorbs its cost.
    needle_filler = np.random.RandomState(SEEDS[0]).randint(
        0, 256, size=seq_len * 2, dtype=np.uint8).tobytes()
    needle = needle_recall_probe(
        hybrid_model, mem, needle_filler, seq_len,
        precompute_mem_logits=precompute_mem_logits,
        n_pairs=3, rng=random.Random(SEEDS[0]), with_positive_control=True,
    )
    print(f"  [{tier}] needle probe @L={seq_len}: paired_bpb="
          f"{needle['paired_bpb']:+.4f} recall={needle['recall']:.3f} "
          f"(negative control N4, expected null)")

    elapsed = time.time() - t0

    def mean(key):
        vals = [r[key] for r in per_seed]
        return sum(vals) / len(vals)

    mean_improvement = mean("improvement")
    mean_net = mean("net_bpb")
    mean_hybrid = mean("hybrid_bpb")

    if mean_improvement >= PASS_MARGIN:
        verdict = "PASS"
        reason = f"[{tier}] hybrid beats best single by {mean_improvement:+.4f} >= {PASS_MARGIN}"
    elif mean_improvement <= 0.0:
        verdict = "KILL"
        reason = f"[{tier}] hybrid does not beat best single ({mean_improvement:+.4f} <= 0)"
    else:
        verdict = "INCONCLUSIVE"
        reason = f"[{tier}] improvement {mean_improvement:+.4f} in (0, {PASS_MARGIN})"

    payload = base_payload(
        "k4_big_hybrid",
        f"K4-big strong-memory hybrid at context length {seq_len} "
        f"(smoke-recipe length-extrapolation protocol, in-book split)",
        ["§12 H10"],
        list(SEEDS), NET_TRAIN_BYTES, len(test), corpus=corpus,
    )
    payload |= {
        "memory_order": MEMORY_ORDER,
        "memory_train_bytes": len(train),
        "memory_mib": round(mem.memory_mb(), 2),
        "net_train_bytes": NET_TRAIN_BYTES,
        "memory_only_bpb": mem_bpb,
        "mean_net_bpb": mean_net,
        "mean_hybrid_bpb": mean_hybrid,
        "mean_improvement": mean_improvement,
        "per_seed": [{k: (round(v, 4) if isinstance(v, float) else v)
                      for k, v in r.items()} for r in per_seed],
        "pass_margin": PASS_MARGIN,
        "stop_rule_triggered": mean_improvement < PASS_MARGIN,
        "train_throughput": throughput,
        "needle": needle,
        "training_windows_at_seq_len": windows,
        "overlap_fraction": round(frac32, 4),
        "elapsed_s": round(elapsed, 1),
    }
    smoke_windows = count_training_windows(NET_TRAIN_BYTES, SEQ_LEN)
    provenance = {
        "protocol": "quality_smoke_length_extrapolation",
        "seq_len": seq_len,                      # tier / eval context length L
        "smoke_seq_len": SEQ_LEN,                # context length the model trained at
        "epochs": EPOCHS,
        "optimizer_steps_per_arm": smoke_windows * EPOCHS,
        "optimizer_steps": total_steps,
        "train_tokens": total_steps * SEQ_LEN,   # trained at SEQ_LEN, not at L
        "train_bytes_declared": NET_TRAIN_BYTES,
        "trained_at": SEQ_LEN,                   # smoke context length (64)
        "extrapolated_length": True,             # evaluated at L, trained at SEQ_LEN
        "data_split": "gutenberg_inbook",
        "book_ids": [100, 2600, 2701, 1342],
        "train_start": 0,
        "train_end": len(train),
        "test_start": NET_TRAIN_BYTES,
        "test_end": NET_TRAIN_BYTES + len(test),
        "note": ("quality protocol = smoke recipe (train at context "
                 f"{SEQ_LEN}) then length extrapolation (evaluate at {seq_len} "
                 "with no further training; plan §2.4 rule 6b, review M6). "
                 "K4-big does not save checkpoints, so the smoke model is "
                 "trained in-memory and evaluated at L within the same child "
                 "(owner-ruled). Throughput is measured separately by the "
                 "rule-6(a) fixed-step protocol (payload train_throughput, "
                 "quality_claim=false). The harness caps 'extrapolated' only "
                 "for the 1m bonus, so 16k/128k verdicts are unaffected."),
    }
    finish(
        "k4_big_hybrid", payload, verdict, reason,
        tier=tier,
        tier_status="ok",
        extrapolated=True,   # quality is length-extrapolated (trained_at=SEQ_LEN < L)
        data_rule=_tiers.DATA_RULE_GUTENBERG_INBOOK,
        n_eval=_tiers.N_EVAL,
        overlap=overlap_record,
        provenance=provenance,
    )


def _tier_result_path(tier: str):
    """The result file a tier run writes (mirrors harness.finish())."""
    if tier == "smoke":
        return RESULTS / "k4_big_hybrid.json"
    return RESULTS / f"k4_big_hybrid__{tier}.json"


def _tier_entry_from_run(tier: str, path, report: dict) -> dict:
    """Build the combine_tier_verdicts entry for one tier from its run.

    The written JSON is the source of truth for the verdict (the child's
    finish() SystemExit is caught by run_all's worker, so the child exit
    code is not the verdict channel). When no usable JSON exists the child
    died before finish() — OOM, timeout or crash — and the tier is recorded
    INCONCLUSIVE with the child report's status (plan §2.6 rule 5).
    """
    if path.exists():
        try:
            data = json.loads(path.read_text())
        except (json.JSONDecodeError, OSError):
            data = None
        if isinstance(data, dict) and data.get("verdict") in EXIT:
            return {
                "verdict": data["verdict"],
                "tier_status": data.get("tier_status", "ok"),
                "extrapolated": data.get("extrapolated", False),
            }
    status = report.get("tier_status", "ok")
    if status == "ok":
        # Child ran but produced no usable result file: not applicable.
        status = "not_applicable"
    return {"verdict": "INCONCLUSIVE", "tier_status": status, "extrapolated": False}


def _run_one_tier_child(tier: str, time_budget_s: float | None = None,
                        rss_limit_bytes: int | None = None) -> dict:
    """Run one tier in a fresh child process; return its combine entry.

    Every non-smoke tier (and smoke inside a multi-tier list) goes through
    run_all.run_phase_in_child so an OOM / timeout / crash is recorded as
    INCONCLUSIVE instead of killing the parent with a crash exit code that
    run_all's STATUS_BY_EXIT would misread as KILL (plan notes N1/N2). The
    stale result file is deleted BEFORE the child spawns so a previous run
    can never be misread as this run's result.

    Budgets (plan §2.6 rule 4, review M4): ``time_budget_s`` is passed to
    run_phase_in_child as the child timeout, so a tier that runs past its
    wall-clock budget is killed and recorded INCONCLUSIVE "timeout" instead
    of hanging the parent forever. ``rss_limit_bytes`` is recorded in the
    failure record and backstopped by OS OOM detection (a signal-killed
    child is recorded "oom"); proactive per-tier RSS capping needs a
    watchdog in the child and is a follow-up. ``None`` means "use the
    per-tier default derived from the measured baseline"
    (tiers.tier_time_budget_s / tiers.tier_rss_limit_bytes).

    When a LONG tier's child dies without writing a result, the PARENT
    persists the INCONCLUSIVE record via harness.write_tier_failure (§2.6
    rule 5) BEFORE the entry is built, so the written JSON stays the source
    of truth — the stale file was deleted before the spawn, so without this
    the death would leave no file at all. The smoke tier is excluded: a
    failure write there would clobber the committed smoke baseline
    (results/k4_big_hybrid.json), and the smoke-ONLY path in main() runs
    in-process and never reaches this function.
    """
    path = _tier_result_path(tier)
    path.unlink(missing_ok=True)
    if tier == "smoke":
        # Smoke keeps today's exact behaviour: no timeout, no failure-file
        # write (a failure write would clobber the committed baseline). The
        # smoke-only path in main() bypasses this function entirely.
        report = run_phase_in_child(_run_smoke, args=())
        tb = rl = None
    else:
        tb = (time_budget_s if time_budget_s is not None
              else _tiers.tier_time_budget_s(tier))
        rl = (rss_limit_bytes if rss_limit_bytes is not None
              else _tiers.tier_rss_limit_bytes(tier))
        report = run_phase_in_child(_run_tier, args=(tier,), timeout_s=tb)
    # §2.6 rule 5 / M4: if the child died without writing a result, persist
    # the INCONCLUSIVE record from the PARENT before building the entry.
    if tier != "smoke" and not path.exists():
        fail_status = report.get("tier_status", "not_applicable")
        if fail_status == "ok":
            # Child exited on its own but never reached finish() (a crash):
            # not a timeout/OOM, so record not_applicable — the same mapping
            # _tier_entry_from_run uses.
            fail_status = "not_applicable"
        reason = (report.get("error")
                  or f"child died without a result (tier_status={fail_status})")
        budget = {
            "time_budget_s": tb,
            "rss_limit_bytes": rl,
            "time_budget_multiplier": _tiers.TIME_BUDGET_MULTIPLIER,
            "rss_limit_multiplier": _tiers.RSS_LIMIT_MULTIPLIER,
            "time_budget_overridden": time_budget_s is not None,
            "rss_limit_overridden": rss_limit_bytes is not None,
        }
        write_tier_failure(
            "k4_big_hybrid", tier, fail_status, reason,
            path=path,
            data_rule=_tiers.DATA_RULE_GUTENBERG_INBOOK,
            n_eval=_tiers.N_EVAL, budget=budget, report=report,
        )
    entry = _tier_entry_from_run(tier, path, report)
    rss = report["peak_rss_bytes"]
    rss_mb = f"{rss / (1024 * 1024):.0f} MiB" if rss else "n/a"
    print(f"  [{tier}] {entry['verdict']} (tier_status={entry['tier_status']}, "
          f"child exit={report['exitcode']}, peak RSS {rss_mb})")
    if report["error"]:
        print(f"  [{tier}] child report: {report['error']}")
    return entry


def _run_multi_tier(requested: list[str], time_budget_s: float | None = None,
                    rss_limit_bytes: int | None = None) -> None:
    """Run a multi-tier request: one child per tier, then combine (§2.7).

    ``time_budget_s`` / ``rss_limit_bytes`` are the CLI overrides (None =
    each tier's default from its measured baseline, plan §2.6 rule 4); they
    are passed straight to _run_one_tier_child, which resolves the default.

    Exits with combine_tier_verdicts' exit_code (production verdict from
    16k + 128k; the 1m bonus is reported separately and never changes it).
    """
    tier_results: dict[str, dict] = {}
    for tier in requested:
        tier_results[tier] = _run_one_tier_child(
            tier, time_budget_s=time_budget_s, rss_limit_bytes=rss_limit_bytes)

    combined = combine_tier_verdicts(tier_results)
    print(f"\n  PRODUCTION ({'+'.join(PRODUCTION_TIERS)}): "
          f"{combined['production_verdict']}")
    print(f"  {combined['production_reason']}")
    if combined["bonus_1m"] is not None:
        print(f"  {combined['bonus_1m']['note']}")
    sys.exit(combined["exit_code"])


def main() -> None:
    parser = argparse.ArgumentParser(
        description="K4-big hybrid falsification test (issue #17 long-context tiers)")
    parser.add_argument(
        "--tier", default=None,
        help="comma-separated tier list (smoke,16k,128k,1m); CLI wins over "
             "the FALSIFICATION_TIER env, default smoke")
    parser.add_argument(
        "--time-budget-s", type=float, default=None,
        help="wall-clock budget per tier in seconds; default = 4x the tier's "
             "measured baseline wall time (plan §2.6 rule 4). Enforced as the "
             "child-process timeout; a timeout is recorded INCONCLUSIVE")
    parser.add_argument(
        "--rss-limit-bytes", type=int, default=None,
        help="peak-RSS limit per tier in bytes; default = 2x the tier's "
             "measured baseline peak RSS (plan §2.6 rule 4). Recorded in the "
             "result; enforced via OS OOM detection (proactive per-tier "
             "capping is a follow-up)")
    args = parser.parse_args()
    try:
        resolved = _tiers.resolve_tier(args.tier, os.environ.get("FALSIFICATION_TIER"))
    except ValueError as exc:
        parser.error(str(exc))  # unknown tier -> usage error, exit 2 (plan §2.2)
    requested = [t for t in resolved.split(",") if t]
    # De-duplicate, preserve order.
    seen = set()
    requested = [t for t in requested if not (t in seen or seen.add(t))]

    if requested == ["smoke"]:
        # Smoke keeps its exact today behaviour: in-process, same output file.
        _run_smoke()
        return
    if len(requested) == 1:
        # A single long tier is a probe, not a production verdict: exit with
        # the tier's OWN verdict code (still run in a child for OOM safety).
        tier = requested[0]
        entry = _run_one_tier_child(
            tier, time_budget_s=args.time_budget_s,
            rss_limit_bytes=args.rss_limit_bytes)
        sys.exit(EXIT[entry["verdict"]])
    _run_multi_tier(requested, time_budget_s=args.time_budget_s,
                    rss_limit_bytes=args.rss_limit_bytes)


if __name__ == "__main__":
    main()