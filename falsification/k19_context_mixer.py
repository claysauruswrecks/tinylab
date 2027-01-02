#!/usr/bin/env python3
"""K19: context-selected mixer vs K4's scalar gate (plan §6, K19).

Hypothesis under test
---------------------
A mixer whose weight set is chosen by a small context beats K4's single
learned scalar gate by >= 0.01 bpb, with the SAME net and SAME memory.

Arms (all share one frozen net checkpoint per seed and one memory)
------------------------------------------------------------------
A  K4 scalar gate, in log-prob currency:
       logits = alpha * net_logp + (1 - alpha) * blend_logp
   `blend_logp` is HashNGramBaseline.predict()'s adaptive mixture over
   orders 0..5 (the same distribution K4-big fed the gate). alpha is a
   single learned scalar, fit post-hoc on the frozen net's train window.

B  Context-selected log-linear mixer:
       logits = sum_i W[c, i] * logp_i + b[c]
   Inputs (7): the net's log-probs, then the memory's per-order
   distributions for orders 0..5 (each floored at 1e-6, renormalised,
   then logged). Context c = order_hit * 7 + byte_class(last byte),
   where order_hit in 0..5 is the highest memory order whose context
   was seen at least twice, and byte_class in 0..6 is
   {lower, upper, digit, space, newline, punct, other}. 42 contexts,
   42 x 7 weights + 42 biases = 336 parameters. Trained on the frozen
   net (the plan allows "frozen net for speed"); the net is identical
   for arms A/B/C, so the comparison isolates the MIXER, not the net.
   Init: net weight 1, memory weights 0, biases 0 -> arm B starts
   exactly at the net-only solution; gradients flow into every column
   from step 1.

C  Arm B + prequential online SGD at test time: one SGD step on
   (W, b) after each test byte is SCORED (never before). Initialised
   from arm B's fitted weights.

Data (plan §6 K19: "K4-big setup")
----------------------------------
Corpus split with a 64 KiB held-out tail (the plan states 64 KiB for
K19; K4-big itself used 256 KiB — deviation noted in the payload).
Strong memory: HashNGramBaseline(order=5) fit on the FULL train side
(~10.4 MB), deterministic, computed once. Net trains on the first
1 MiB of the train side. Weak-memory setting: a second HashNGramBaseline
fit on the net's own 1 MiB; the weak arms are REPORTED but the verdict
uses the strong setting only.

Verdict (plan §6 K19)
---------------------
    gain = bpb_A - min(bpb_B, bpb_C)   (per seed, via harness.paired_gain)
    PASS if mean gain >= target_gain and above the noise rule;
    KILL if mean gain < kill_gain;
    INCONCLUSIVE in between (= do not port).
Thresholds live in k19_thresholds.json (target_gain, kill_gain).

Deviations from the literal plan text (all deliberate, all logged)
------------------------------------------------------------------
1. Arm A currency. The plan writes "alpha*net_logits + (1-alpha)*mem_logits".
   K4-big implemented that by mixing RAW net logits with memory LOG-PROBS
   (an audit-era alignment choice). K19 puts every arm in log-prob space
   (alpha*net_logp + (1-alpha)*blend_logp) so the A-vs-B/C comparison
   isolates the mixer and is not confounded by logit currency.
2. Arm A's alpha is fit post-hoc on the frozen net (K4-big learned its
   gate jointly with the net during training). This keeps one net
   checkpoint shared by all three arms.
3. Test window is 64 KiB (plan) rather than K4-big's 256 KiB.
4. Mixer memory weights initialise to exactly 0 ("small value" read as
   zero: arm B then starts exactly at the net-only solution).
5. Test-window memory context at the window start uses the actual
   preceding train-side bytes (streaming semantics) instead of K4-big's
   zero-padded slice artifact; affects the first 4 of ~65k positions.

Alignment (K4 audit bug #3, re-verified for K19)
------------------------------------------------
Position t is scored as "predict byte t+1 from bytes <= t". Memory
inputs at t hash the context ending AT t (ctx_hash over arr[..t]),
exactly like K4-big's precompute_mem_logits and the net's tied_logits.
harness.assert_causal was re-run against NetOnly's chunked forward for
this test (causality PASS) and batched-vs-single-chunk forward
equivalence was verified (max diff < 2e-6), so batched net_logp
extraction is safe.

Pitfalls honoured (plan §6 K19)
-------------------------------
- Every p_i floored at 1e-6 and renormalised before log.
- Arm C never sees a target before scoring it (score -> update order).
- Bit-level PAQ mixing (arm D) is the designated fallback if arms B and
  C both come out INCONCLUSIVE; it is NOT implemented here.

Usage
-----
    .venv/bin/python falsification/k19_context_mixer.py [--smoke]
        [--save-ckpt] [--mixer-epochs N]

    --smoke        1 seed, 256 KiB net train, 1 MiB memory fit, fewer
                   mixer epochs. Test window stays 64 KiB (same
                   evaluation geometry as the full run).
    --save-ckpt    save net+mixer weights to results/ckpt/k19_seed<S>.pt
                   (gitignored; the sha256 is recorded in the JSON).
"""

from __future__ import annotations

# Threading env BEFORE torch (falsification/threading_utils contract).
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from falsification.threading_utils import setup_threading, set_torch_threads

setup_threading(12)

import argparse
import hashlib
import json
import math
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F

set_torch_threads(12)

from falsification.data import load_corpus, neural_eval_split, set_seed
from falsification.harness import (
    SEEDS,
    SMOKE_TRAIN,
    assert_split,
    base_payload,
    decide,
    finish,
    paired_gain,
    wall_tok_s_by_arm,
)
from falsification.k4_hybrid import (
    EPOCHS,
    NetOnly,
    create_standard_model,
    iterate_chunks,
    train_and_eval,
)
from falsification.memory_model import HashNGramBaseline

# ---------------------------------------------------------------------------
# Constants (plan §6 K19)
# ---------------------------------------------------------------------------

TEST_BYTES = 64 * 1024          # held-out tail (plan: "test is 64 KiB")
NET_TRAIN_BYTES = 1024 * 1024   # net trains on 1 MiB
MEMORY_ORDER = 5                # HashNGramBaseline order
SEQ_LEN = 64                    # chunk length, same as K4 training

N_CONTEXTS = 42                 # 6 order_hit values x 7 byte classes
N_CLASSES = 7
N_INPUTS = 7                    # net + orders 0..5
N_ORDERS = MEMORY_ORDER + 1     # 6 per-order distributions

# Neural test; long-tier execution not wired in issue #17 — smoke only
# until a later issue adds a long-context variant (plan 2.3).
# (K19 has no per-64-byte state reset: SEQ_LEN above is a compute chunk
# length; grep 'reset' finds nothing in this module.)
TIERS = ("smoke",)

_THRESH_PATH = Path(__file__).resolve().parent / "k19_thresholds.json"
_CKPT_DIR = Path(__file__).resolve().parent / "results" / "ckpt"

# Loaded at import so every helper can read it; main() may override keys
# (e.g. --mixer-epochs). JSON keeps verdict-adjacent tunables out of source.
_THR = json.loads(_THRESH_PATH.read_text())

# Byte classes of the last observed byte (plan: lower/upper/digit/space/
# newline/punct/other). Built once; index = byte value.
def _build_byte_class() -> np.ndarray:
    cls = np.full(256, 6, dtype=np.int16)  # other
    for b in range(97, 123):
        cls[b] = 0                          # lower
    for b in range(65, 91):
        cls[b] = 1                          # upper
    for b in range(48, 58):
        cls[b] = 2                          # digit
    cls[32] = 3                             # space
    cls[10] = 4                             # newline
    for b in list(range(33, 48)) + list(range(58, 65)) + list(range(91, 97)) + list(range(123, 127)):
        cls[b] = 5                          # punct
    return cls

BYTE_CLASS = _build_byte_class()


# ---------------------------------------------------------------------------
# Memory feature extraction (vectorised replication of HashNGramBaseline)
# ---------------------------------------------------------------------------

def iter_features(mem: HashNGramBaseline, full_arr: np.ndarray,
                  corpus_off: int, n_pos: int, chunk: int):
    """Yield per-chunk memory features for window positions [0, n_pos).

    Window position t corresponds to corpus index corpus_off + t and is
    scored as "predict byte t+1 from bytes <= t". For each order o the
    context hash covers corpus bytes [t+1-o, t]; orders whose context is
    truncated (t < o-1) or unseen (count 0) get a uniform placeholder.

    Yields (start, order_hit, contexts, logp_orders, blend_logp) with:
      order_hit   [m] int16      highest order with >= 2 counts (0..5)
      contexts    [m] int16      order_hit * 7 + byte_class(last byte)
      logp_orders [m, 6, 256] f32  per-order log-probs (floored, logged)
      blend_logp  [m, 256] f32     predict()-style adaptive mixture, logged
    """
    vocab = np.arange(256, dtype=np.uint64)
    smooth = float(_THR["smooth"])
    floor = float(_THR["prob_floor"])

    for s in range(0, n_pos, chunk):
        e = min(s + chunk, n_pos)
        m = e - s
        t_corpus = np.arange(s, e, dtype=np.int64) + corpus_off
        pred_idx = t_corpus + 1  # ctx_hash index whose context ends at t_corpus

        order_hit = np.zeros(m, dtype=np.int16)
        logp_orders = np.empty((m, N_ORDERS, 256), dtype=np.float32)
        blend = np.full((m, 256), 1.0 / 256.0, dtype=np.float64)

        for o in range(N_ORDERS):
            kp, cp, kc, cc = mem.tables[o]
            h = mem.ctx_hash(full_arr, pred_idx, o)      # [m] uint64
            n = mem.look(kc, cc, h)                       # [m] float64
            has_ctx = t_corpus >= (o - 1)                 # full context exists
            valid = has_ctx & (n > 0)

            raw = np.full((m, 256), 1.0 / 256.0, dtype=np.float64)
            if valid.any():
                hv = h[valid]
                ph = mem.pair_hash(hv[:, None], vocab[None, :])  # [mv, 256]
                c = mem.look(kp, cp, ph.reshape(-1)).reshape(-1, 256)
                nv = n[valid]
                raw[valid] = (c + smooth) / (nv[:, None] + smooth * 256.0)

            # Per-order input: floor, renormalise, log (plan pitfall).
            p = np.maximum(raw, floor)
            p /= p.sum(axis=1, keepdims=True)
            logp_orders[:, o, :] = np.log(p).astype(np.float32)

            # predict()-style blend recursion: w = n/(n+2), skip unseen.
            w = np.where(valid, n / (n + 2.0), 0.0)[:, None]
            blend = (1.0 - w) * blend + w * raw

            # order_hit: highest order seen >= 2 times (o ascending -> max).
            order_hit = np.where(has_ctx & (n >= 2.0), o, order_hit).astype(np.int16)

        contexts = (order_hit.astype(np.int16) * N_CLASSES
                    + BYTE_CLASS[full_arr[t_corpus]].astype(np.int16))
        blend_p = np.maximum(blend, floor)
        blend_p /= blend_p.sum(axis=1, keepdims=True)
        blend_logp = np.log(blend_p).astype(np.float32)

        yield s, order_hit, contexts, logp_orders, blend_logp


def materialize_features(mem: HashNGramBaseline, full_arr: np.ndarray,
                         corpus_off: int, n_pos: int, chunk: int) -> dict:
    """Materialise the whole window (used for the 64 KiB test window)."""
    out = {
        "order_hit": np.zeros(n_pos, dtype=np.int16),
        "contexts": np.zeros(n_pos, dtype=np.int16),
        "logp_orders": np.empty((n_pos, N_ORDERS, 256), dtype=np.float32),
        "blend_logp": np.empty((n_pos, 256), dtype=np.float32),
    }
    for s, oh, ctx, lo, bl in iter_features(mem, full_arr, corpus_off, n_pos, chunk):
        e = s + oh.shape[0]
        out["order_hit"][s:e] = oh
        out["contexts"][s:e] = ctx
        out["logp_orders"][s:e] = lo
        out["blend_logp"][s:e] = bl
    return out


# ---------------------------------------------------------------------------
# Frozen-net log-prob extraction (batched; equivalence vs single-chunk
# verified: max diff < 2e-6, and NetOnly chunked forward passes
# harness.assert_causal)
# ---------------------------------------------------------------------------

def frozen_net_logp(net: NetOnly, tokens: torch.Tensor,
                    batch_chunks: int) -> tuple[torch.Tensor, int]:
    """log_softmax of NetOnly logits over iterate_chunks-covered positions.

    Returns (logp [n, 256] float32, n_covered). Rows beyond n_covered are
    zero and never read (no full chunk covers them), matching
    train_and_eval's evaluation coverage exactly.
    """
    n = tokens.shape[0]
    out = torch.zeros(n, 256, dtype=torch.float32)
    buf = []
    n_covered = 0
    with torch.no_grad():
        for start, x, y in iterate_chunks(tokens, SEQ_LEN):
            buf.append((start, x[0]))
            if len(buf) == batch_chunks:
                n_covered = _flush_net_logp(net, buf, out)
                buf = []
        if buf:
            n_covered = _flush_net_logp(net, buf, out)
    return out, n_covered


def _flush_net_logp(net: NetOnly, buf: list, out: torch.Tensor) -> int:
    xs = torch.stack([b[1] for b in buf])                    # [B, 64]
    logits = net(xs, torch.zeros(xs.shape[0], SEQ_LEN, 256))  # [B, 64, 256]
    logp = F.log_softmax(logits.float(), dim=-1)
    for i, (start, _) in enumerate(buf):
        out[start:start + SEQ_LEN] = logp[i]
    return buf[-1][0] + SEQ_LEN


# ---------------------------------------------------------------------------
# Mixing helpers
# ---------------------------------------------------------------------------

def mix_inputs(net_logp: torch.Tensor, logp_orders: np.ndarray) -> torch.Tensor:
    """[m, 256, 7] with columns [net, o0, o1, o2, o3, o4, o5]."""
    lo = torch.from_numpy(logp_orders).permute(0, 2, 1)      # [m, 256, 6]
    return torch.cat([net_logp.unsqueeze(-1), lo], dim=-1)


def mix_context(logits_fn_inputs: torch.Tensor, contexts: torch.Tensor,
                W: torch.Tensor, b: torch.Tensor) -> torch.Tensor:
    """logits = sum_i W[c, i] * inp_i + b[c]  (plan §6 K19 code shape)."""
    weighted = (logits_fn_inputs * W[contexts].unsqueeze(-2)).sum(-1)
    return weighted + b[contexts].unsqueeze(-1)


# ---------------------------------------------------------------------------
# Arm A: scalar gate (log-prob currency), alpha fit post-hoc
# ---------------------------------------------------------------------------

def fit_gate(make_feats, net_logp: torch.Tensor, targets: torch.Tensor,
             n_covered: int) -> float:
    """Fit one scalar gate alpha = sigmoid(g) on the frozen net's train window.

    make_feats() must return a FRESH generator per epoch: a generator is
    exhausted after one pass over the train window.
    """
    g = torch.zeros((), requires_grad=True)
    opt = torch.optim.Adam([g], lr=float(_THR["gate_lr"]))
    for _ in range(int(_THR["gate_epochs"])):
        for s, _oh, _ctx, _lo, blend in make_feats():
            e = min(s + blend.shape[0], n_covered)
            if e <= s:
                continue
            sl = slice(s, e)
            net_lp = net_logp[sl]
            bl = torch.from_numpy(blend[: e - s])
            alpha = torch.sigmoid(g)
            logits = alpha * net_lp + (1.0 - alpha) * bl
            loss = F.cross_entropy(logits, targets[sl])
            loss.backward()
            opt.step()
            opt.zero_grad()
    return float(torch.sigmoid(g).item())


def eval_gate(feats, net_logp: torch.Tensor, targets: torch.Tensor,
              alpha: float) -> float:
    """Gate bpb on a materialised window (feats = dict of full arrays)."""
    total_lp = 0.0
    n_tokens = 0
    bl = torch.from_numpy(feats["blend_logp"])
    with torch.no_grad():
        # Chunk starts must reproduce iterate_chunks coverage exactly:
        # range(0, n_covered, SEQ_LEN) yields the same (start, x, y) chunks
        # the net baseline was evaluated on (n_covered is a multiple of SEQ_LEN).
        for s in range(0, targets.shape[0], SEQ_LEN):
            e = s + SEQ_LEN
            logits = alpha * net_logp[s:e] + (1.0 - alpha) * bl[s:e]
            lp = F.log_softmax(logits, dim=-1)
            total_lp += lp.gather(1, targets[s:e].unsqueeze(1)).squeeze(1).sum().item()
            n_tokens += SEQ_LEN
    return -total_lp / (n_tokens * math.log(2)) if n_tokens else float("inf")


# ---------------------------------------------------------------------------
# Arm B: context-selected mixer, fit on the frozen net
# ---------------------------------------------------------------------------

def fit_mixer(make_feats, net_logp: torch.Tensor, targets: torch.Tensor,
              n_covered: int, epochs: int) -> tuple[torch.Tensor, torch.Tensor]:
    """Fit W [42, 7] and b [42] on chunked train-window features.

    make_feats() must return a FRESH generator per epoch.
    """
    W = torch.zeros(N_CONTEXTS, N_INPUTS)
    W[:, 0] = 1.0  # net input; memory inputs start at 0 -> net-only start
    b = torch.zeros(N_CONTEXTS)
    W.requires_grad_(True)
    b.requires_grad_(True)
    opt = torch.optim.Adam([W, b], lr=float(_THR["mixer_lr"]))

    for _ in range(epochs):
        for s, _oh, ctx_np, lo_np, _bl in make_feats():
            e = min(s + lo_np.shape[0], n_covered)
            m = e - s
            if m <= 0:
                continue
            sl = slice(s, e)
            inp = mix_inputs(net_logp[sl], lo_np[:m])
            ctx = torch.from_numpy(ctx_np[:m].astype(np.int64))
            logits = mix_context(inp, ctx, W, b)
            loss = F.cross_entropy(logits, targets[sl])
            loss.backward()
            opt.step()
            opt.zero_grad()
    return W.detach(), b.detach()


def eval_mixer(feats: dict, net_logp: torch.Tensor, targets: torch.Tensor,
               W: torch.Tensor, b: torch.Tensor) -> float:
    """Mixer bpb on a materialised window."""
    total_lp = 0.0
    n_tokens = 0
    with torch.no_grad():
        for s in range(0, targets.shape[0], SEQ_LEN):
            e = s + SEQ_LEN
            inp = mix_inputs(net_logp[s:e], feats["logp_orders"][s:e])
            ctx = torch.from_numpy(feats["contexts"][s:e].astype(np.int64))
            logits = mix_context(inp, ctx, W, b)
            lp = F.log_softmax(logits, dim=-1)
            total_lp += lp.gather(1, targets[s:e].unsqueeze(1)).squeeze(1).sum().item()
            n_tokens += SEQ_LEN
    return -total_lp / (n_tokens * math.log(2)) if n_tokens else float("inf")


# ---------------------------------------------------------------------------
# Arm C: arm B + prequential online SGD (score, then update)
# ---------------------------------------------------------------------------

def online_mixer(feats: dict, net_logp: torch.Tensor,
                 targets: torch.Tensor, W0: torch.Tensor,
                 b0: torch.Tensor) -> float:
    """Prequential evaluation: score each byte, THEN take one SGD step."""
    W = W0.clone().requires_grad_(True)
    b = b0.clone().requires_grad_(True)
    opt = torch.optim.SGD([W, b], lr=float(_THR["online_lr"]))

    total_lp = 0.0
    n_tokens = 0
    for s in range(0, targets.shape[0], SEQ_LEN):
        e = s + SEQ_LEN
        for t in range(s, e):
            inp = mix_inputs(net_logp[t:t + 1], feats["logp_orders"][t:t + 1])[0]
            c = int(feats["contexts"][t])
            logits = (inp * W[c]).sum(-1) + b[c]          # [256]
            logp = F.log_softmax(logits, dim=-1)
            score = logp[targets[t]]                       # SCORE first
            total_lp += score.item()
            n_tokens += 1
            loss = -score                                  # THEN update
            loss.backward()
            opt.step()
            opt.zero_grad()
    return -total_lp / (n_tokens * math.log(2)) if n_tokens else float("inf")


# ---------------------------------------------------------------------------
# Per-seed driver
# ---------------------------------------------------------------------------

def run_seed(seed: int, cfg, full_arr: np.ndarray,
             mem_strong: HashNGramBaseline,
             mem_weak: HashNGramBaseline,
             test_feats_strong: dict, test_feats_weak: dict,
             net_train_tokens: torch.Tensor,
             test_tokens: torch.Tensor) -> dict:
    """Train the net for one seed, then run arms A/B/C (strong + weak)."""
    set_seed(seed)
    torch.manual_seed(seed)

    # --- Net-only training (same protocol as K4-big: zeros mem logits) ---
    # issue #7 review item 3: train_and_eval returns the training-only wall
    # time (train_s, raw perf_counter seconds), so net_s no longer includes the
    # eval pass or the model build. The payload multiplies the token count by
    # EPOCHS to match what the net actually processed.
    torch.manual_seed(seed)
    net_model = NetOnly(create_standard_model())
    zeros_train = torch.zeros(net_train_tokens.shape[0], 256)
    zeros_test = torch.zeros(test_tokens.shape[0], 256)
    net_res = train_and_eval(net_model, net_train_tokens, test_tokens,
                             zeros_train, zeros_test)
    net_s = net_res["train_s"]
    net_model.eval()

    ckpt_sha = None
    if cfg.save_ckpt:
        _CKPT_DIR.mkdir(parents=True, exist_ok=True)
        ckpt_path = _CKPT_DIR / f"k19_seed{seed}.pt"
        torch.save({"net": net_model.state_dict(), "seed": seed}, ckpt_path)
        ckpt_sha = hashlib.sha256(ckpt_path.read_bytes()).hexdigest()

    # --- Frozen-net log-probs (batched; covered positions only) ---
    net_logp_train, n_covered_train = frozen_net_logp(
        net_model, net_train_tokens, int(cfg.net_batch_chunks))
    # issue #7 review item 1: perf_counter, keep RAW seconds (no rounding
    # before the throughput division in the payload).
    t_inf = time.perf_counter()
    net_logp_test, n_covered_test = frozen_net_logp(
        net_model, test_tokens, int(cfg.net_batch_chunks))
    inf_s = time.perf_counter() - t_inf  # test-window net inference

    targets_train = net_train_tokens[1:1 + n_covered_train]
    targets_test = test_tokens[1:1 + n_covered_test]

    # Raw perf_counter seconds (issue #7 review item 1): the payload divides
    # these into token counts. per_seed rounds them to 4 dp for display only;
    # the throughput math never sees a rounded value.
    result = {"seed": seed, "net_bpb": net_res["bpb"], "net_s": net_s,
              "inf_s": inf_s, "ckpt_sha256": ckpt_sha}

    for tag, mem, test_feats in (
        ("strong", mem_strong, test_feats_strong),
        ("weak", mem_weak, test_feats_weak),
    ):
        t_mix = time.time()
        # Train-window features streamed chunk-wise (memory fit differs by
        # tag; the net and its log-probs are shared). make_feats must hand
        # out a FRESH generator each epoch — fits iterate epochs.
        make_feats = (lambda m=mem: iter_features(
            m, full_arr, 0, n_covered_train, int(cfg.feature_chunk)))

        alpha = fit_gate(make_feats, net_logp_train, targets_train,
                         n_covered_train)
        bpb_A = eval_gate(test_feats, net_logp_test[:n_covered_test],
                          targets_test, alpha)

        W, b = fit_mixer(make_feats, net_logp_train, targets_train,
                         n_covered_train, int(cfg.mixer_epochs))
        bpb_B = eval_mixer(test_feats, net_logp_test[:n_covered_test],
                           targets_test, W, b)

        bpb_C = online_mixer(test_feats, net_logp_test[:n_covered_test],
                             targets_test, W, b)
        mix_s = time.time() - t_mix

        if tag == "strong":
            result.update({
                "gate_alpha": round(alpha, 4),
                "bpb_A": bpb_A, "bpb_B": bpb_B, "bpb_C": bpb_C,
                "mixer_s": round(mix_s, 1),
            })
        else:
            result["weak"] = {
                "gate_alpha": round(alpha, 4),
                "bpb_A": round(bpb_A, 4),
                "bpb_B": round(bpb_B, 4),
                "bpb_C": round(bpb_C, 4),
            }

    return result


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def _sanitize(obj):
    """Replace non-finite floats with None so finish()'s allow_nan=False
    cannot crash on a diverged arm. The verdict is computed from the raw
    gains BEFORE sanitising, so divergence still routes to KILL with the
    reason recorded by decide()."""
    if isinstance(obj, float):
        return obj if math.isfinite(obj) else None
    if isinstance(obj, dict):
        return {k: _sanitize(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_sanitize(v) for v in obj]
    return obj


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
            "k19_context_mixer",
            {"test": "k19_context_mixer",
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
    ap = argparse.ArgumentParser(description="K19 context-selected mixer")
    ap.add_argument("--smoke", action="store_true",
                    help="1 seed, small train/memory, fewer epochs")
    ap.add_argument("--save-ckpt", action="store_true",
                    help="save net+mixer checkpoints under results/ckpt/")
    ap.add_argument("--mixer-epochs", type=int, default=None,
                    help="override mixer epochs from k19_thresholds.json")
    args = ap.parse_args()

    if args.mixer_epochs is not None:
        _THR["mixer_epochs"] = args.mixer_epochs

    seeds = (42,) if args.smoke else tuple(SEEDS)
    net_train_bytes = SMOKE_TRAIN if args.smoke else NET_TRAIN_BYTES
    mem_fit_bytes = 1024 * 1024 if args.smoke else None  # None = full train

    target_gain = float(_THR["target_gain"])
    kill_gain = float(_THR["kill_gain"])

    class Cfg:
        pass
    cfg = Cfg()
    cfg.save_ckpt = args.save_ckpt
    cfg.feature_chunk = int(_THR["feature_chunk"])
    cfg.net_batch_chunks = int(_THR["net_batch_chunks"])
    cfg.mixer_epochs = int(_THR["mixer_epochs"])

    print("=" * 70)
    print(f"K19: context-selected mixer vs scalar gate  (seeds={list(seeds)}, "
          f"smoke={args.smoke})")
    print("=" * 70)

    t0 = time.time()
    corpus = load_corpus(100, 2600, 2701, 1342)
    # In-book contiguous split (issue #7): the test slice is the TEST_BYTES
    # immediately following the net's train slice — never an out-of-book tail.
    # The memory arm fits on this same slice, so it cannot see the test bytes.
    train, test = neural_eval_split(corpus, net_train_bytes, TEST_BYTES)
    frac = assert_split(train, test)
    print(f"  corpus {len(corpus):,} | train {len(train):,} / test {len(test):,} "
          f"| overlap {frac:.4f}")

    full_arr = np.frombuffer(corpus, dtype=np.uint8)
    # neural_eval_split already returns exactly the net's train slice.
    net_train = train
    net_train_tokens = torch.tensor(list(net_train), dtype=torch.long)
    test_tokens = torch.tensor(list(test), dtype=torch.long)

    # Strong memory: the in-book train slice (issue #7 — the memory fits on
    # exactly what the net saw, so it cannot leak the held-out test bytes or a
    # different book). Deterministic, fit once. mem_fit_bytes is the smoke
    # shrink; a no-op now that train is already the net's slice.
    mem_fit_src = train[:mem_fit_bytes] if mem_fit_bytes else train
    t_fit = time.time()
    mem_strong = HashNGramBaseline(order=MEMORY_ORDER)
    mem_strong.fit(np.frombuffer(mem_fit_src, dtype=np.uint8))
    print(f"  strong memory fit: {len(mem_fit_src):,} B "
          f"({mem_strong.memory_mb():.2f} MiB, {time.time() - t_fit:.0f}s)")

    # Weak memory: the net's own training bytes (report-only setting).
    t_fit = time.time()
    mem_weak = HashNGramBaseline(order=MEMORY_ORDER)
    mem_weak.fit(np.frombuffer(net_train, dtype=np.uint8))
    print(f"  weak memory fit: {len(net_train):,} B ({mem_weak.memory_mb():.2f} MiB, "
          f"{time.time() - t_fit:.0f}s)")

    # Test-window features (materialised once per memory; 64 KiB window).
    t_feat = time.time()
    test_feats_strong = materialize_features(mem_strong, full_arr, len(train),
                                             len(test), int(cfg.feature_chunk))
    test_feats_weak = materialize_features(mem_weak, full_arr, len(train),
                                           len(test), int(cfg.feature_chunk))
    print(f"  test-window features: {time.time() - t_feat:.0f}s")

    per_seed = []
    for seed in seeds:
        print(f"\n  --- seed {seed} ---")
        r = run_seed(seed, cfg, full_arr,
                     mem_strong, mem_weak, test_feats_strong, test_feats_weak,
                     net_train_tokens, test_tokens)
        per_seed.append(r)
        print(f"    net={r['net_bpb']:.4f} | A={r['bpb_A']:.4f} "
              f"(alpha={r['gate_alpha']:.3f}) | B={r['bpb_B']:.4f} | C={r['bpb_C']:.4f}")
        w = r["weak"]
        print(f"    weak: A={w['bpb_A']:.4f} | B={w['bpb_B']:.4f} | C={w['bpb_C']:.4f}")

    elapsed = time.time() - t0

    def mean(key):
        return sum(r[key] for r in per_seed) / len(per_seed)

    def weak_mean(key):
        return sum(r["weak"][key] for r in per_seed) / len(per_seed)

    mean_A = mean("bpb_A")
    mean_B = mean("bpb_B")
    mean_C = mean("bpb_C")

    base = [r["bpb_A"] for r in per_seed]
    treat = [min(r["bpb_B"], r["bpb_C"]) for r in per_seed]
    gain = paired_gain(base, treat)
    verdict, reason = decide(gain, target_gain, kill_gain)

    weak_base = [r["weak"]["bpb_A"] for r in per_seed]
    weak_treat = [min(r["weak"]["bpb_B"], r["weak"]["bpb_C"]) for r in per_seed]
    weak_gain = paired_gain(weak_base, weak_treat)

    print(f"\n{'=' * 70}")
    print("AGGREGATE (seed means)")
    print("=" * 70)
    print(f"  A (scalar gate)={mean_A:.4f} | B (context mixer)={mean_B:.4f} "
          f"| C (online)={mean_C:.4f}")
    print(f"  gain = bpb_A - min(bpb_B, bpb_C): mean {gain['mean']:+.4f} "
          f"(above noise: {gain['above_noise']})")
    print(f"  weak memory: gain mean {weak_gain['mean']:+.4f} (report only)")
    print(f"  {verdict}: {reason}")

    # Smoke writes to its own results file so it can never overwrite (or be
    # mistaken for) the verdict-bearing full-run JSON.
    result_name = "k19_context_mixer_smoke" if args.smoke else "k19_context_mixer"
    payload = base_payload(
        result_name,
        "Context-selected PAQ-style mixer (42 contexts x 7 inputs) vs K4's "
        "scalar gate on a frozen shared net; strong + weak count memory",
        ["§6 K19"],
        list(seeds), net_train_bytes, TEST_BYTES, corpus=corpus,
    )
    payload |= {
        "memory_order": MEMORY_ORDER,
        "memory_train_bytes": len(mem_fit_src),
        "memory_mib": round(mem_strong.memory_mb(), 2),
        "weak_memory_train_bytes": len(net_train),
        "weak_memory_mib": round(mem_weak.memory_mb(), 2),
        "net_train_bytes": net_train_bytes,
        "mixer": {
            "n_contexts": N_CONTEXTS,
            "n_inputs": N_INPUTS,
            "n_params": N_CONTEXTS * (N_INPUTS + 1),
            "init": "net weight 1, memory weights 0, biases 0 (net-only start)",
            "mixer_lr": float(_THR["mixer_lr"]),
            "mixer_epochs": int(_THR["mixer_epochs"]),
            "gate_lr": float(_THR["gate_lr"]),
            "gate_epochs": int(_THR["gate_epochs"]),
            "online_lr": float(_THR["online_lr"]),
        },
        "verdict_rule": {
            "gain_formula": "bpb_A - min(bpb_B, bpb_C) per seed",
            "target_gain": target_gain,
            "kill_gain": kill_gain,
            "weak_setting": "reported, not verdict-bearing",
        },
        "mean_bpb_A": mean_A,
        "mean_bpb_B": mean_B,
        "mean_bpb_C": mean_C,
        "mean_net_bpb": mean("net_bpb"),
        "mean_gate_alpha": mean("gate_alpha"),
        "gains": gain["gains"],
        "mean_gain": gain["mean"],
        "gain_std": gain["std"],
        "above_noise": gain["above_noise"],
        "weak": {
            "mean_bpb_A": weak_mean("bpb_A"),
            "mean_bpb_B": weak_mean("bpb_B"),
            "mean_bpb_C": weak_mean("bpb_C"),
            "mean_gain": weak_gain["mean"],
        },
        "per_seed": [{k: (round(v, 4) if isinstance(v, float) else v)
                      for k, v in r.items() if k != "weak"} | {"weak": r["weak"]}
                     for r in per_seed],
        "overlap_fraction": round(frac, 4),
        "notes": [
            "Arm A uses log-prob currency (alpha*net_logp + (1-alpha)*blend_logp); "
            "K4-big mixed raw net logits with memory log-probs. All K19 arms share "
            "log-prob currency so the comparison isolates the mixer.",
            "Arm A's gate is fit post-hoc on the frozen net (K4-big learned its "
            "gate jointly during training).",
            "Test window is 64 KiB per plan §6 K19 (K4-big used 256 KiB).",
            "Mixer memory weights init to exactly 0 so arm B starts exactly at "
            "the net-only solution.",
            "Test-window memory context at the window start uses actual "
            "train-side bytes (streaming semantics), not K4-big's zero padding; "
            "affects the first 4 of ~65k positions.",
            "NetOnly chunked forward re-verified causal (harness.assert_causal) "
            "and batched-vs-single-chunk equivalence checked (<2e-6).",
            "Gate/mixer fit on the train window uses in-sample memory "
            "features (K4-big setup); test evaluation is out-of-sample. "
            "Conditions are identical across arms A/B/C.",
        ],
        "smoke": args.smoke,
        # Issue #7 review items 1-4: per-arm wall tok/s. Raw perf_counter seed
        # means (item 1); train tokens include EPOCHS (item 3); threads stamped
        # per entry (item 4). Single "net" arm: train = net-train slice x EPOCHS
        # / training-only seconds, infer = test slice / test-window net forward
        # seconds. A non-positive phase -> null via finish()'s sanitizer.
        "wall_tok_s": wall_tok_s_by_arm(
            {"net": mean("net_s")}, {"net": mean("inf_s")},
            train_tokens=EPOCHS * len(net_train), infer_tokens=len(test),
            threads=torch.get_num_threads(),
        ),
        "elapsed_s": round(elapsed, 1),
    }
    finish(result_name, _sanitize(payload), verdict, reason)


if __name__ == "__main__":
    main()
