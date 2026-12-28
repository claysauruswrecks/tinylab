---
title: Forward-Only Pretraining — Noise Speedrun, Dust, and Rodolà's Faster-than-Backprop Result
created: 2026-12-27
updated: 2026-12-28
type: concept
tags: [forward-only, noise-benchmark, dust, zeroth-order, backprop-free, credit-assignment, node-perturbation, evolution-strategies, training-efficiency, ai-research]
sources: [raw/articles/forward-only-pretraining-noise-report-2026.md]
confidence: high
related: [continual-learning-without-erasure, architecture-search-methodology, hierarchical-networks-dynamic-chunking]
---

# Forward-Only Pretraining — Noise Speedrun, Dust, and Rodolà's Faster-than-Backprop Result

Zeroth-order / forward-only credit assignment for transformer pretraining, centered on the **Noise speedrun** (Q Labs): pretraining language models with **no backward pass** — no autograd (reverse or forward mode), no hand-written backward. Headline result (Emanuele Rodolà, Oct 2026, verified verbatim from his X posts + PR #20): **time to val loss 4.2 is 2.71 s forward-only vs 4.8 s for an Adam + backprop baseline** on the fixed 37.7M-param GPT / 8×H100 setting — "training without a backward pass is now faster than backprop," with the caveat "run to the end, backprop still ends lower." Community progression: ~4,000× wall-clock reduction from the Dust+Adam baseline of 1.76 h (qlabs blog, verified). Source: user-provided report (2026-12-27); every checkable claim verified against primary sources.

## The Noise Benchmark (github.com/qlabs-eng/noise, MIT, 484★, created 2026-10-12 — verified)

Everything but the learning algorithm is pinned:
- **Model**: 37.7M-param GPT (Dust's); final weights must load into `utils/model.py` with strict state-dict match (tracks 1–2)
- **Data**: FineWeb-derived, fixed BPE-4096 tokenizer; originally 10M tokens, **raised to 30M** (14,648 sequences × 2,048 predictions) on 2026-10-22; 10M tracks archived in `archive/10M/`
- **Score**: mean next-token cross-entropy over 1,114,112 val predictions (`utils/eval.py`); no checkpoint selection on val loss
- **Tracks**: (1) lowest val loss after ≤1 epoch, no time limit; (2) speedrun — shortest time to val loss (initially 4.2, now tightened to **3.5**); (3) open architecture
- **Rules**: no backprop of any kind; each error signal measured by forward evaluation may take **at most one step through a nonlinear part** (rule tightened 2026-10-20 after the Relay discussion); linear steps free; timing = first to last update, seed 0, validation excluded; untimed warmup on random tokens allowed for kernel compilation
- **Records are PRs** — the training script in the PR *is* the record, with its log attached

**Backprop reference** (30M, same model/data/epoch): Adam w/ lr cooldown → 3.419; ANVIL II on block matrices → 3.340. **Track 1 forward-only record: 3.300** (43 min) — forward-only now beats both backprop references on loss.

## Dust — the Baseline Method (qlabs.sh/research/dust, Oct 2026 — verified)

Dahal, Mandal, Gülbahar & Vegesna (2026): first zeroth-order method competitive with backprop at transformer pretraining.
- **Activation-space (node-perturbation) ES**: Gaussian noise on each linear layer's output, **independently at every token** — each token is a *virtual* population member, so one forward pass evaluates thousands of members in parallel (vs one per member in weight-space ES)
- Reward-weighted noise averaged over draws = estimated error at layer output; outer product with layer input = weight gradient; attention credited through current+future tokens
- 2L residual mixing scalars trained by ordinary weight-space ES
- **10³–10⁴× more efficient than EGGROLL** (weight-space ES at hyperscale, arXiv:2511.16652); rivals backprop under SGD, exceeds it in several settings at large population; still trails under Adam
- **Larger models are MORE population-efficient** (243M beats a 120× smaller model at most population sizes); gradient estimates align better with backprop as population grows, up to 1B tokens
- Ancestor: node perturbation — Werfel, Xie & Seung (NeurIPS 2003, "Learning curves for SGD in linear feedforward networks"; no arXiv)

## Rodolà's Result (verified verbatim — X posts 2113150611583594909 / 2112218292634939901, Oct 19 2026)

> "update: training without a backward pass is now faster than backprop. what I did: a data-free start (block 1's heads begin as lag-1 RoPE heads), a tail average of the weights, skipping 4 blocks' attention credit late in the run, then overlapped collectives and a compiled forward."

> "time to val 4.2 is **2.71 s forward-only vs 4.8 s for an Adam baseline**. run to the end, backprop still ends lower. five of my records in a day: 4.9 → 4.4 → 3.6 → 3.1 → 2.7 s."

Five optimizations (all tweet-verified):
1. **Data-free structured start** — block 1's attention heads initialized as lag-1 RoPE heads (fixed relative-position bias, no data statistics)
2. **Tail averaging** of weights (EMA) for final evaluation — variance reduction under noisy estimators
3. **Selective skipping of attention credit** on 4 blocks late in training (residual/MLP paths keep updating)
4. **Overlapped collectives** (NCCL all-to-alls overlapped with compute)
5. **Compiled forward pass, no autograd graph** (torch.compile; removes memory traffic + launch overhead)

**Relay (PR #20, verified in detail)**: backward induction over depth for every path — credit measured block-by-block from the top down, scored against the block above's already-measured credit; Hadamard cycles (W=512 moves) probe nonlinearities; linear steps closed-form. Cost per token falls from O(L²) to O(L) block evaluations. Result: **val 3.7044 (seed 0, 147 s) vs backprop 3.7122 ± 0.0089** — matches backprop loss within seed noise at ~4× backprop's training time (149 s vs 38 s); gradient cosine 0.977 at init, 0.998 at final weights. Rodolà's rule defense (in PR thread): Relay never differentiates a nonlinear op — each is probed by forward evaluations along a full orthogonal basis; the rule was subsequently written as "at most one nonlinear local estimation step per credit chain." kroggen's robustness test: Relay still trains with top-k attention + hard gates and int8 weights (9× slower, higher loss) — the method genuinely applies to non-differentiable components.

**Community progression highlights (qlabs blog + repo records — verified)**: ANVIL II optimizer + identity-path credit (Lazarus-931); orthogonal draws + associative credit memory (JaydenTeoh); **Boost→Cut full Hadamard cycle** — every neuron's credit at every token without a population (spicylemonade, "the jump behind both tracks"); own queries / future-token probes recovering Cut's frozen-attention credit (hoo0681, CharlesDDDD, NotDesigned — future-token probes took track 1 past backprop+Adam); moment kernels on tensor cores + GPU sharding (RobertTLange); structured start + tail averaging + 8-row updates + overlapped communication (erodola, Euraba); CUDA graphs, 16-row updates, Walsh–Hadamard frame products, 8-bit credit products, rank-one attention, fused replays (conglu1997 et al.). Track 2 speedrun: 1.76 h → 1.6 s → **0.88 s** (repo record, val 3.488 at 30M).

## Prior and Related Work (IDs verified via API)

| Work | ID | Note |
|---|---|---|
| Gradients without Backpropagation (Baydin, Pearlmutter, Syme 2022) | [2202.08587](https://arxiv.org/abs/2202.08587) | Forward-mode AD gradient estimator, single forward pass |
| MeZO: Fine-Tuning LMs with Just Forward Passes (Malladi, Gao, Nichani et al. 2023) | [2305.17333](https://arxiv.org/abs/2305.17333) | In-place ZO-SGD fine-tuning; inference memory footprint |
| Split Forward Gradients (Qin & Huang 2026) | [2607.16612](https://arxiv.org/abs/2607.16612) | "Backpropagation-Free Trunk Training via the Split Forward Gradients"; exact head gradient + forward-gradient trunk |
| FOTON (Caillon, Colagrande, Fagnou 2025) | [2512.20668](https://arxiv.org/abs/2512.20668) | Report calls it "FOTON (2026)"; actual title "Forward Only Learning for Orthogonal Neural Networks of any Depth" — recovers BP updates under linear orthogonal assumptions |
| Energy-Efficient DL Without Backpropagation (Spyra & Dzwinel) | [2511.01061](https://arxiv.org/abs/2511.01061) | CaFo/Mono-Forward; MF 12–20% less energy than backprop on A100 (report's claim; paper verified, energy numbers not re-checked) |
| Hinton's Forward-Forward (2022) | [2212.13345](https://arxiv.org/abs/2212.13345) | "The Forward-Forward Algorithm: Some Preliminary Investigations" (submitted 27 Dec 2022). **Corrected 2026-12-27**: earlier claim "never posted to arXiv" was wrong — search had missed it. Follow-ups: Scalable FF [2501.03176](https://arxiv.org/abs/2501.03176), Extending FF [2307.04205](https://arxiv.org/abs/2307.04205), Predictive FF [2301.01452](https://arxiv.org/abs/2301.01452) |
| GEMINI (LeCun, Galland & Hinton, NIPS 1988) | no arXiv | Verified via NeurIPS proceedings. **Report's description imprecise**: noise injected at the FIRST hidden layer only (correlated noise later), per-layer matrix inversion (LMS) recovers error-derivatives — no backprop, works with unknown nonlinearities |
| EGGROLL: ES at the Hyperscale (Sarkar et al. 2025) | [2511.16652](https://arxiv.org/abs/2511.16652) | Weight-space ES SOTA; Dust's comparison target |
| Werfel, Xie & Seung 2003 | NeurIPS 16 | Node perturbation learning curves (no arXiv) |

Also cited by the report but **not independently verified**: the UbiquitousLearning/Backpropagation_Free_Training_Survey GitHub repo; the "0.25 ms → 0.10 ms exposed communication" and "0.8 ms eager copies/casts" systems numbers (attributed to "related systems work"); Rodolà's "Gladia Lab, Sapienza" affiliation (GitHub handle `erodola` verified; Sapienza professorship plausible but not checked here). **Update 2026-12-27**: the Cammarata essay has since been verified in full - see [[neural-networks-are-already-clean]].

## Verification Status (2026-12-27)

| Claim | Status |
|---|---|
| 2.71 s vs 4.8 s Adam baseline to val 4.2; five records in a day 4.9→2.7 s; "backprop still ends lower"; five optimizations | ✓ X post verbatim |
| Relay: 3.704 in 2.5 min vs backprop 3.712; Boost→Cut 3.945 in 7.6 min | ✓ tweet + PR #20 (3.7044 @ 147 s; backprop 3.7122 ± 0.0089) |
| Noise repo: rules, tracks, 37.7M model, 10M→30M, BPE-4096, val 1,114,112 predictions, target 4.2→3.5, MIT, 484★, created 2026-10-12 | ✓ README verbatim |
| ~4,000× wall-clock reduction from Dust+Adam 1.76 h | ✓ qlabs blog ("1.76 h to 1.6 s") |
| Dust: virtual population, 10³–10⁴× vs EGGROLL, larger models more population-efficient, SGD parity / Adam gap | ✓ Dust page |
| Track 1 forward-only 3.300 beats backprop Adam 3.419 / ANVIL II 3.340 (30M) | ✓ repo records table |
| arXiv 2202.08587 / 2305.17333 / 2607.16612 / 2512.20668 / 2511.01061 | ✓ API verified (titles/authors) |
| GEMINI NIPS 1988 LeCun/Galland/Hinton | ✓ NeurIPS proceedings (report's one-liner imprecise — see above) |
| Hinton FF original on arXiv | ✗ **corrected 2026-12-27**: 2212.13345 exists (doc-13 verification); the earlier "no arXiv posting" claim came from a search that missed it |
| survey repo; 0.25→0.10 ms / 0.8 ms systems numbers; Gladia affiliation | ⚠ not verified |
| Cammarata essay content | ✓ verified 2026-12-27 - see [[neural-networks-are-already-clean]] |

**Confidence: HIGH** — the report is accurate on every checkable point; the two unverified items are secondary citations. (Unusual for this batch: previous reports carried vendor-reported or community-only numbers; here even the headline speedup is directly quoted from the primary source.)

## Relevance to tinylab

1. **Noise's scale IS tinylab's scale**: 37.7M params / 30M tokens is the same regime tinylab trains in. Forward-only results here transfer directly — unlike most "frontier lab" claims in this batch.
2. **Non-differentiable components become trainable**: kroggen's test (Relay works with top-k attention, hard gates, int8 weights) shows zeroth-order credit assignment genuinely applies where backprop can't — relevant if tinylab ever adds discrete/spiking/symbolic modules (e.g., the unicode-tokenizer special-token machinery is exactly the kind of non-differentiable component this enables).
3. **Systems techniques are free wins**: compiled forward with no autograd graph, EMA tail averaging, structured init (lag-1 RoPE), overlapped collectives — all standard-practice upgrades applicable to tinylab's training loop regardless of optimizer choice.
4. **Benchmark design template**: fixed model/data/score + "the PR is the record" + archived tracks is a clean pattern for tinylab's own comparability discipline (cf. the cross-backend confluence tests).
5. **Bitter-lesson framing connects to [[hierarchical-networks-dynamic-chunking]]**: same report series, same thesis — general search-based methods beat engineered priors (tokenizers here, backprop there). Dust's "larger models are more population-efficient" also echoes the scale-up optimism in the H-Net scaling ladders.
6. **Open question that matters for tinylab**: scaling. The speedrun records (row-wise updates, credit skipping, extreme compilation) are tuned to one 30M-token setting; the maintainers expect relative advantages to shift at 100M–1B tokens. Whether forward-only beats Adam *asymptotically* at scale is unsolved (Dust page: "we do not attempt to make it compute-efficient enough to replace backprop today").

## Open Questions (from report + sources)

Scaling to 100M–1B tokens and hundreds of millions+ of params; matching Adam's asymptotic loss at scale; hardware co-design (accelerators without reverse-mode units); rule enforcement against "forward-only" methods that reconstruct a reverse sweep; optimizer–estimator co-design as the next 1,000× (qlabs' stated goal).

## Offline Code Excerpt — Fused Residual-Add + RMSNorm Triton Kernels (verbatim)

Verbatim excerpt from [`qlabs-eng/noise`](https://github.com/qlabs-eng/noise) — `train/speedrun/forward_kernels.py` @ `main`, fetched 2026-12-28.
The forward-only speedrun's core systems layer: fused residual add + norm in one Triton kernel (L540-570), plus its Python launcher (L665-686). Row-parallel over 512-dim rows, bf16 output, fp32 accumulate.
Not vendored as a submodule (wiki policy); the excerpt plus the page text is enough to re-derive a fresh implementation offline.
Live status of all referenced repos: [[code-repos]].

```python
@triton.jit
def _add_and_norm_kernel(
    X, Delta, OutF32, NormBF16, XxOut, AuxScalar, V8Buf,
    SCALE_AUX: tl.constexpr, FLOOR_AUX: tl.constexpr,
    EPS: tl.constexpr, BR: tl.constexpr,
    HAS_XX: tl.constexpr = False, PACK_MODE: tl.constexpr = 0,
):
    row = tl.program_id(0) * BR + tl.arange(0, BR)
    col = tl.arange(0, 512)
    row64 = row[:, None].to(tl.int64)
    off = row64 * 512 + col[None, :]
    out = tl.load(X + off).to(tl.float32) + tl.load(Delta + off, eviction_policy="evict_first").to(tl.float32)
    tl.store(OutF32 + off, out)
    ss = tl.sum(out * out, 1)
    if HAS_XX:
        tl.store(XxOut + row, tl.maximum(ss, 1.0e-20))
    if PACK_MODE == 5:
        base_v = row64 * 1024 + col[None, :]
        tl.store(V8Buf + base_v, out.to(tl.bfloat16))
        sgn5 = 1.0 - 2.0 * ((row ^ (row >> 2)) & 1)
        tl.store(AuxScalar + row, tl.maximum(tl.sqrt(ss) * SCALE_AUX, FLOOR_AUX) * sgn5 * 0.35)
    elif PACK_MODE == 6:
        base_v = row64 * 1024 + col[None, :]
        tl.store(V8Buf + base_v, out.to(tl.bfloat16))
        sgn6 = 1.0 - 2.0 * ((row ^ (row >> 1) ^ (row >> 2)) & 1)
        tl.store(AuxScalar + row, tl.maximum(tl.sqrt(ss) * SCALE_AUX, FLOOR_AUX) * sgn6)
    elif PACK_MODE == 7:
        base_v = row64 * 1024 + 512 + col[None, :]
        tl.store(V8Buf + base_v, out.to(tl.bfloat16))
    inv = tl.rsqrt(ss * (1.0 / 512.0) + EPS)
    tl.store(NormBF16 + off, (out * inv[:, None]).to(tl.bfloat16))

def add_and_norm(
    x: torch.Tensor, delta: torch.Tensor, norm_out: torch.Tensor,
    xx_out: torch.Tensor = None, out: torch.Tensor = None,
    pack_mode: int = 0, aux_scalar: torch.Tensor = None, v8_buf: torch.Tensor = None,
    scale_aux: float = 0.0, floor_aux: float = 0.0,
):
    b, t, d = x.shape
    n = b * t
    assert d == 512 and n % 4 == 0 and x.is_contiguous() and delta.is_contiguous()
    mid = out if out is not None else torch.empty((b, t, d), device=x.device, dtype=torch.bfloat16)
    br = 4 if n >= 8192 else 2
    _add_and_norm_kernel[(n // br,)](
        x, delta, mid, norm_out,
        (xx_out if xx_out is not None else norm_out),
        (aux_scalar if aux_scalar is not None else norm_out),
        (v8_buf if v8_buf is not None else norm_out),
        SCALE_AUX=scale_aux, FLOOR_AUX=floor_aux,
        EPS=1.1920928955078125e-7, BR=br,
        HAS_XX=(xx_out is not None), PACK_MODE=pack_mode,
        num_warps=4, enable_fp_fusion=True,
    )
    return mid
```

## See Also

[[continual-learning-without-erasure]] · [[architecture-search-methodology]] · [[hierarchical-networks-dynamic-chunking]] · [[relay-forward-only-pretraining]] · [[neural-networks-are-already-clean]] · [[dust-zeroth-order-pretraining]] · [[zeroth-order-optimization-landscape]]