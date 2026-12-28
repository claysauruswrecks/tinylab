---
source_url: local ingest (no URL recorded)
ingested: 2026-11-01
sha256: 6a3fcc2a5020244a2b752cf8dd45b685dfe5395107cafde2dcdc157ea10de17d
---
# SWAN: NoPE + SWA-RoPE Interleaving for Length Extrapolation

Source: arXiv 2504.08719 (Apr 2025), published EMNLP 2025 as "SWAN: An Efficient and Scalable Approach for Long-Context Language Modeling" (EMNLP 2025, main track)

Authors: ACL anthology 2025.emnlp-main.123

## Key insight

SWAN interleaves two types of attention layers to achieve robust length extrapolation without long-context training:

- **NoPE layers** (no positional encoding): unrestricted global attention across entire context. Autoregressive NoPE models develop implicit positional awareness through the causal mask alone.
- **SWA-RoPE layers** (sliding window + RoPE): fixed window of 512 tokens with rotary positional encodings. Because inter-token distances are bounded, SWA-RoPE layers never operate at rotation angles outside their trained distribution.

Pattern: 1 NoPE layer followed by 3 SWA-RoPE layers, repeated throughout the network.

## Why it works

SWA-RoPE layers enforce local positional structure with guaranteed bounded rotation angles. NoPE layers integrate information across arbitrary distances. When interleaved, NoPE layers develop more robust position-aware representations than they would in isolation — the SWA-RoPE layers stabilize the implicit positional mechanism that NoPE relies on.

## Results

- Trained on sequences up to 1,024 tokens
- Achieves exceptional NIAH scores at context lengths **16× longer** than training length
- Maintains robust performance at **32× training length** with logarithmic attention scaling
- More computationally efficient than standard Transformer — lower training cost, higher inference throughput
- Existing pretrained models can be adapted with minimal continued training

## Dynamic attention scaling

For NoPE layers at extended lengths, a logarithmic scaling function log_a(a + n) provides an excellent fit to empirically determined optimal scaling factors. This is superior to YaRN scaling for NoPE layers.

Without scaling: NIAH score 0.171 at 8K context. With scaling: NIAH score 0.957 at 8K context.

## Relevance to M2R

M2R's hybrid architecture (3 SWA + 3 Linear layers) already interleaves local and global mechanisms. SWAN formalizes the principle that **interleaving** is key — the NoPE layers in SWAN correspond to M2R's Linear attention layers in function (both provide unrestricted, position-agnostic context integration).

## See Also

- [[architecture-search-methodology]]
- [[sliding-window-attention]]
- [[banded-swa]]
