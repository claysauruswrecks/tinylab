---
title: No Positional Encoding (NoPE)
created: 2026-12-28
updated: 2026-12-28
type: concept
tags: [architecture, attention, transformer, context-window]
sources: [raw/articles/swan-nope-swa-interleaving.md, concepts/context-window-extension.md]
related: [context-window-extension, sliding-window-attention, yarn-rope-extension, swan-architecture]
confidence: high
state: current
---

# No Positional Encoding (NoPE)

## Overview

NoPE (No Positional Encoding) removes explicit positional encodings (RoPE, ALiBi, learned embeddings) from attention layers. The surprising result: an autoregressive NoPE model still learns to use position, because the **causal attention mask alone** injects positional structure. The model develops *implicit* positional awareness from the mask geometry.

## Why the causal mask gives position

In a causal decoder, token `i` can only attend to tokens `j <= i`. This asymmetric visibility is itself a positional signal: the number of visible tokens grows with position, so attention patterns become position-dependent even with zero explicit encoding. NoPE layers therefore learn implicit position from the mask, not from an injected signal.

## SWAN: interleaving NoPE with SWA-RoPE

The SWAN paper (arXiv:2504.08719, EMNLP 2025) shows the robust recipe is **interleaving**, not replacing:

- **NoPE layers** — unrestricted global attention across the whole context. Develop implicit positional awareness through the causal mask.
- **SWA-RoPE layers** — sliding window (512 tokens) + rotary embeddings. Because inter-token distances are bounded, these layers never see rotation angles outside their trained distribution.

Pattern: **1 NoPE layer followed by 3 SWA-RoPE layers**, repeated through the network.

Why it works: SWA-RoPE layers enforce local positional structure with guaranteed bounded rotation angles; NoPE layers integrate information across arbitrary distances. The SWA-RoPE layers *stabilize* the implicit positional mechanism that NoPE relies on.

## Results

- Trained on sequences up to 1,024 tokens.
- Exceptional NIAH scores at **16×** the training length; robust at **32×** with logarithmic attention scaling.
- Lower training cost and higher inference throughput than a standard Transformer.
- Existing pretrained models adapt with minimal continued training.

## Dynamic attention scaling for NoPE

For NoPE layers at extended lengths, a logarithmic scaling function `log_a(a + n)` fits the empirically optimal scaling factors. This beats YaRN scaling for NoPE layers.

| Scaling | NIAH @ 8K context |
|---------|-------------------|
| none    | 0.171 |
| `log_a(a+n)` | 0.957 |

## Relevance to M2R

M2R's hybrid architecture (3 SWA + 3 Linear layers) already interleaves local and global mechanisms. SWAN formalizes the principle that **interleaving** is the key: the NoPE layers correspond functionally to M2R's Linear attention layers — both provide unrestricted, position-agnostic context integration.

## Deriving an implementation

A NoPE attention layer is a standard causal attention block with the RoPE/positional term removed:

```python
# NoPE: no rotary or additive positional term anywhere in attention.
def nope_attention(q, k, v, causal_mask):
    # q, k, v: [B, H, T, d_head] — used raw, no positional rotation
    scores = (q @ k.transpose(-1, -2)) / (q.shape[-1] ** 0.5)
    scores = scores + causal_mask          # mask is the only position signal
    attn = scores.softmax(dim=-1)
    return attn @ v
```

For SWAN-style interleaving, apply RoPE only on the SWA layers and skip it on the NoPE layers:

```python
for i, block in enumerate(layers):
    use_rope = (i % 4 != 0)   # 1 NoPE + 3 SWA-RoPE pattern
    block(x, rope=use_rope, window=512 if use_rope else None)
```

## See Also

- [[context-window-extension]] — the full menu of RoPE rescaling and extension methods
- [[yarn-rope-extension]] — the competing RoPE-based extension method
- [[sliding-window-attention]] — the bounded-window local attention used in SWA-RoPE layers
- [[swan-architecture]] — SWAN hybrid architecture details