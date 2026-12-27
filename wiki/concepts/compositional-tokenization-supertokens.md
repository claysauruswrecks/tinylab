---
title: Compositional Tokenization, Supertokens, and Structured Multi-Output Prediction
created: 2026-12-27
updated: 2026-12-27
type: concept
tags: [tokenizer, bpe, superbpe, cobpe, supertoken, factorized-tokenization, multi-token-prediction, mtp, sequence-length, bytes-per-position, bpb, sensible, obscurelocal, throughput]
sources: [raw/articles/compositional-tokenization-supertokens-2026.md]
confidence: low
related: [nanochat-speedrun-autoresearch, bpe-adversarial-vulnerabilities, v1-tokenizer-comparison, m2r-tokenizer-system, tokenizer-free-models, littlelearner]
---

# Compositional Tokenization, Supertokens, and Structured Multi-Output Prediction

Survey of sequence-length reduction in autoregressive transformers: **compositional/factorized tokenization** (lexical base + reusable modifiers summed in embedding space) combined with **superword tokens** (cross-whitespace BPE atoms). Written for local agents to retrieve, implement, and ablate the cited methods. Source: ObscureLocal public notes (Dec 2025–2026), https://research.obscurelocal.chatgpt.site/

**Confidence: LOW** — the Sensible experimental line (the novel combination) has **no released training code or head-ordering schedule**; must be reconstructed from the CoBPE paper + MTP literature. The underlying published methods (SuperBPE, CoBPE, MTP) are solid citable work; the *combination* and its numbers are author notes only.

## 1. Core Problem

BPE maps atomic symbols to positions; every prediction step advances one token. A large fraction of positions is high-frequency, low-entropy surface material (function words, punctuation, leading whitespace, capitalization, common collocations). Two complementary strategies reduce predicted positions:

1. **Compositional/factorized tokenization** — surface span = lexical base + small set of reusable modifiers ("side-channel" factors); summed in embedding space on input, predicted in structured order on output. **A few hundred side-channel tokens eliminate 20–30% of positions.**
2. **Superword/multi-word tokens** — atomic vocabulary entries crossing whitespace boundaries (SuperBPE-style curriculum).

Combined: one position per compound, factorized into ordered predictions. **Head ordering is critical** — wrong schedule immediately degrades bpb; once recovered, ~10% residual throughput gains remain after extra head complexity.

Efficiency metric: (positions saved) × (acceptable bpb degradation), not characters-per-token alone.

## 2. Published Prior Work (the checkable layer)

| Method | Idea | Key numbers | Link |
|--------|------|-------------|------|
| **SuperBPE** (Liu et al. 2025) | two-stage BPE: subwords under whitespace, then boundary disabled for multi-word merges | @200k vocab: up to 33% fewer tokens; 8B matched-compute: +4.0% avg downstream (+8.2% MMLU), 27% lower inference compute | arXiv:2503.13423 · superbpe.github.io |
| **CoBPE** (Reif, Kaplan & Schwartz, COLM 2026) | base token + closed modifier inventory (determiners, preps, punctuation, leading-space, capitalization); input = summed embeddings; output = base first, then modifiers conditioned on base | ~30% length drop; 780M/1.3B controlled pretraining: +1.2–1.3 pts on 30-task suite at matched compute | arXiv:2610.05597 · co-bpe.github.io |
| **SupraTok** (Tănase & Pelican 2025) | entropy-guided cross-boundary superwords, PMI candidate selection | 17–31% compression vs BPE | arXiv:2508.11857 |
| **Reasoning supertokens** (2026) | cross-word BPE on model-generated reasoning traces only + embedding fine-tune | compresses structural scaffolding, preserves readability | arXiv:2604.26355 |
| **Factorizer** (Samuel & Øvrelid 2023) | VQ-VAE → discrete triplet of 256-way codes per subword | big embedding-param reduction; not length-focused | arXiv:2306.07764 |
| **MTP** (Gloeckle et al. 2024) | n parallel heads on shared trunk predict next n tokens; aux loss + self-speculative decoding | sample efficiency (esp. code); up to 3× inference speedup | arXiv:2404.19737 |
| **Length-MAX** (Dong & Su 2026) | optimize freq(t)×\|t\| | 14–18% fewer tokens than BPE | arXiv:2511.20849 |
| **Compute-optimal tokenization** (Limisiewicz et al. 2026) | optimal compression rate decreases with scale (byte-measured data) | — | arXiv:2605.01188 |

Also: BLT (byte-level), K-Token Merging, LazyLLM, Probe-and-Skip (post-embedding, complementary).

**CoBPE is the explicit inspiration for the Sensible line.**

## 3. The Sensible Experimental Line (ObscureLocal — author notes, unreleased)

- **Sensible 1.2:** constrained BPE treating leading spaces and decimal-digit forms as positional attributes (CoBPE-inspired)
- Supertoken candidates folded into compositional vocabulary → "vocabulary curve" promising **~22% position elimination with a few hundred side-channel tokens**
- **Initial joint prediction of factorized outputs collapses perplexity**; reorganizing output heads restores performance once correct order found (base first, then modifiers conditioned on base, or empirically determined topological order)
- **Sensible 1.3 operating point:** **5.282 bytes/position** (+33% over matched BPE control), **+11% throughput** vs Sensible 1.2, cost ~0.02 bpb. More aggressive compression → higher ppl penalty AND higher throughput gain; Pareto frontier not fully mapped
- Validation bpb for nearby runs: 1.39–1.40 range, consistent with claimed small degradation

## 4. Implementation Sketch (for local agents)

**Tokenizer:**
1. Train base BPE (or SuperBPE) vocabulary
2. Extract closed modifier inventory (CoBPE inventory or auto-induced)
3. Optionally add high-frequency superword atoms surviving leaf-pruning filter
4. Deterministic left-to-right composition pass attaching eligible modifiers to bases → compound stream (base id + sparse modifier ids)

**Model interface:**
- Input: `e = E_base[b] + Σ_g E_mod^(g)[m^(g)]` over active modifier groups; parameter overhead <0.1% for ~100 English modifiers
- Output: head 0 = base (standard unembedding); subsequent heads predict modifier groups, optionally conditioned on sampled base via bias/small MLP. **Conditioning order must be found by ablation — arbitrary order "immediately tanks perplexity"**

**Training:** primary next-position loss on base; auxiliary weighted CE on modifiers; MTP-style parallel heads for simultaneous future compounds. **bpb computed on reconstructed surface text, not factorized stream** (fair BPE comparison).

**Metrics:** positions saved vs BPE control; validation bpb; throughput under realistic batches; downstream suite at matched FLOPs (CoBPE/SuperBPE protocol).

## 5. Open Questions

- Optimal topological head order vs modifier inventory size
- Interaction with speculative decoding/MTP: can side-channel predictions serve as draft tokens?
- Multilingual generalization of modifier inventory
- Scaling: does bytes-per-position gain hold at 7B–70B, or diminish? (cf. compute-optimal tokenization: optimal compression *decreases* with scale)
- Joint optimization of SuperBPE curriculum + CoBPE modifier attachment

## tinylab Relevance Assessment

### Moderate-to-high relevance to the tokenizer/training program

1. **Directly adjacent to tinylab's tokenizer work.** The user's standing convention: "Unicode tokenizer only gets special tokens; BPE stays unchanged to match the original paper." The Sensible/CoBPE line is exactly the kind of *controlled* BPE modification that convention guards against — but note the difference: CoBPE/SuperBPE change the **vocabulary and position count**, not the tokenization of the base alphabet. Any tinylab adoption would need the same discipline: base BPE untouched, modifiers as a separate side-channel layer.
2. **bpb-as-currency discipline matches nanochat.** [[nanochat-speedrun-autoresearch]] uses `val_bpb` as its primary vocabulary-size-invariant metric — the Sensible line's 5.282 bytes/position + ~0.02 bpb cost is the same accounting. The efficiency metric "(positions saved) × (acceptable bpb degradation)" is directly usable as a tinylab eval criterion.
3. **Head-ordering sensitivity is a training-stability lesson.** The perplexity collapse under wrong factorized-head order parallels known multi-head/auxiliary-loss ordering pitfalls; any tinylab experiment with auxiliary prediction heads should ablate order before scaling.
4. **Throughput lever for local training:** +11% throughput at ~0.02 bpb cost is a real Pareto point for compute-bound local runs (M4 Max training experiments); 20–30% position elimination compounds with attention's quadratic cost on long sequences.
5. **Reasoning-supertoken variant (arXiv:2604.26355)** is the cheapest entry point: cross-word BPE applied *only* to generated reasoning traces + embedding fine-tune — compatible with tinylab's reasoning-trace logging without touching the base tokenizer.
6. **Connection to [[bpe-tokenizer-adversarial-vulnerabilities]]** (raw article): compositional tokenization changes the surface-form mapping, which changes the adversarial surface; any adoption should re-run the vulnerability checks.

### Validation Recommendations

1. Reproduce CoBPE composition pass from the paper (arXiv:2610.05597) on a small BPE; measure position reduction on tinylab corpora
2. Reproduce SuperBPE curriculum (arXiv:2503.13423) at small scale; compare token compression on tinylab training mix
3. Build the modifier-inventory + head-order ablation harness *before* any model change; verify the "wrong order tanks ppl" claim locally
4. Trial the reasoning-supertoken variant on tinylab reasoning traces (lowest-risk entry point)
5. Measure bytes/position and bpb on reconstructed surface text (fair-comparison protocol) before/after

### Caveats

- Sensible 1.2/1.3 numbers are author notes; no code, no head-ordering schedule, Pareto frontier unmapped
- The "22% position elimination" vocabulary curve is a promise, not a measured result in the note
- Scaling behavior unknown; compute-optimal tokenization literature suggests gains may shrink at scale
- Multilingual behavior of the modifier inventory untested (tinylab corpora are English-heavy but not exclusively)

## Cross-References

- [[nanochat-speedrun-autoresearch]] — val_bpb metric discipline; same efficiency accounting
- [[bpe-adversarial-vulnerabilities]] — adversarial surface changes with compositional tokenization
- [[v1-tokenizer-comparison]] — tinylab tokenizer comparison baseline
- [[m2r-tokenizer-system]] — tinylab's m2r tokenizer system (integration target if adopting compositional layer)
- [[tokenizer-free-models]] — the opposite direction: skip tokenization entirely
- [[littlelearner]] — pretraining-filter ceiling results; tokenizer compression is a different axis (positions, not knowledge)

## References

1. Sennrich et al. 2016, BPE — https://aclanthology.org/P16-1162/
2. Liu et al. 2025, SuperBPE — https://arxiv.org/abs/2503.13423 — https://superbpe.github.io/
3. Reif, Kaplan & Schwartz, COLM 2026, CoBPE — https://arxiv.org/abs/2610.05597 — https://co-bpe.github.io/
4. Samuel & Øvrelid 2023, Factorizer — https://arxiv.org/abs/2306.07764
5. Gloeckle et al. 2024, MTP — https://arxiv.org/abs/2404.19737
6. Tănase & Pelican 2025, SupraTok — https://arxiv.org/abs/2508.11857
7. Dong & Su 2026, Length-MAX — https://arxiv.org/abs/2511.20849
8. Limisiewicz et al. 2026, Compute Optimal Tokenization — https://arxiv.org/abs/2605.01188
9. Reasoning supertokens 2026 — https://arxiv.org/abs/2604.26355
10. ObscureLocal Sensible notes — https://research.obscurelocal.chatgpt.site/