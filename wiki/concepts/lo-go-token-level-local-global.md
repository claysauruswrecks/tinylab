---
title: LoGo — Token-Level Dynamic Local-Global Attention
created: 2026-11-01
updated: 2026-11-10
type: concept
tags: [swa, dynamic-routing, token-level-gating, icml-2026, local-global, bytedance-2026]
sources: [raw/articles/lo-go-token-level-local-global.md]
related: ["l2a-conditional-memory-access", "switch-attention", "m2r-architecture", "gated-deltanet-2", "mini-cpm-sala", "simplified-sparse-attention-gist-tokens", "intra-interleaved-sparse-attention"]
state: current
---
---
# LoGo — Token-Level Dynamic Local-Global Attention

Token-level dynamic local-global attention using attention span as a proxy for budget allocation. ByteDance Seed / CASIA, 2026.

## Architecture

Each LoGo layer contains coupled local and global branches:
1. **Local branch:** SWA for all tokens (restricted context window).
2. **Global branch:** Learned gate activates full-context attention only for tokens needing long-range info.
3. **Threshold-based budget controller:** Maintains target global ratio without auxiliary losses.
4. **Progressive masking schedule (P-mask):** Delays sparse routing until gate has learned meaningful preferences.

Query-sparse Triton kernels convert reduced global-attention computation into practical speedups.

## Complexity

If $m$ queries take the global branch over $N$ keys, work is proportional to $mN$. If selected fraction is fixed ($m = \rho N$), this is $O(\rho N^2)$ — cheaper than full attention but not asymptotically subquadratic. LoGo sparsifies global queries while preserving full KV states.

## Results

- **Scaling:** 200M → 3.3B parameters, matches/improves standard Transformers on LM.
- **Matched-budget:** 1.5B comparison — best LM results, competitive on short-context recall, clear long-range retrieval gains.
- **Kernel benchmarks:** Near-proportional speedups at long sequence lengths.
- **Span allocation patterns:** Learns interpretable routing — sentence starts and long-range repetition trigger more global span; fixed expressions and sequence beginnings use local.

## Source

arXiv 2608.29539, September 2026. Authors: Yuqi Pan, Zheng Li, Bohao Tang, Zhen Qin, Guoqi Li (ByteDance Seed / CASIA).

## Relevance to M2R

Validates dynamic per-token routing for attention span. Key insight: the question shifts from "how many times should this token apply a local block?" to "does this token need a long-range read?" Suggests replacing M2R's fixed SWA/Linear layer boundary with learned token-level gating based on long-range dependency needs.

## Tradeoffs vs Alternatives

- **vs Gated DeltaNet-2:** LoGo uses softmax global attention (exact, full KV cache); DeltaNet-2 uses recurrent state (bounded memory, linear scaling). LoGo is more precise but more expensive.
- **vs MiniCPM-SALA:** LoGo is per-token dynamic; SALA is per-layer static (75/25 ratio). SALA's transformer-to-hybrid paradigm is transferable; LoGo requires training from scratch with coupled branches.
- **vs SSA/Gist Tokens:** LoGo routes at decode time; SSA pretrains gist tokens for selective unfolding. SSA needs no arch changes; LoGo needs arch changes but provides exact full-context access.

## Implementation in tinylab

- **Gate MLP:** `LayerNorm → Linear → LeakyReLU(0.1) → Linear → sigmoid` — switched from ReLU on 2026-12-07 to preserve negative gate scores and prevent dead gates
- **Local branch:** SSD mode (configurable to SWA)
- **Global branch:** SSD mode
- **Blend:** Learnable gate controls local/global mix

## See Also

- [[activation-function-selection]] — why LeakyReLU(0.1) in gate MLPs
- [[architecture-search-methodology]]
- [[sliding-window-attention]]
- [[banded-swa]]
