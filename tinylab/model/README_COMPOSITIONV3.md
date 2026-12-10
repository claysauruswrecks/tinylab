# CompositionV3 — Architecture Diagrams & Documentation

## Model Overview

- **Model Class**: `CompositionModel` (Sandwich + DeepLoop composition)
- **Total Parameters**: 1,198,278
- **Configuration**: `composition-d256-l3-r3-w128-optimized-smoketest-light.yaml`
- **Architecture**: d_model=256, n_layers=5, n_rounds=2, vocab_size=256
- **Attention**: LoGoAttention (local SSD + global SSD) with cross-block weight tying
- **Heads**: q_heads=2, d_head=64, kv_heads=1 (GQA)
- **SSD**: Mamba-3 (MIMO rank=2, trapezoidal discretization, BC norm)
- **FFN**: d_ff=128, FusedGLUMLP (SiLU-gated)
- **Chunk Size**: 128 (both local and global SSD)
- **Positional Encoding**: RoPE (base=262144), cyclic window
- **Readout**: Tied embedding (hidden @ emb.T)
- **Cross-Block Weight Tying**: Single SSD instance shared across all 5 blocks

## Data Flow

```
Input Tokens [B, T]
    ↓
Embedding [B, T, d_model=256]
    ↓
Block 0 (anchor, logo_mode='full')
    ├─ Local SWA (window=128)
    ├─ Global SSD (chunk=128)
    ├─ Learned Gate (sigmoid MLP)
    ├─ Hymba Blending (β1, β2 per head)
    └─ Global→Local KV Augmentation
    ↓
Block 1 (looped, logo_mode='local')
    └─ Local SSD only (chunk=128)
    ↓
Block 2 (looped, logo_mode='local')
    └─ Local SSD only (chunk=128)
    ↓
Block 3 (looped, logo_mode='local')
    └─ Local SSD only (chunk=128)
    ↓
Block 4 (looped, logo_mode='local')
    └─ Local SSD only (chunk=128)
    ↓
DeepLoop Residual: x = RMSNorm(alpha * x + block_out)
    alpha = (2N)^-0.0125 = 0.965936 (N = 4*2 = 8)
    ↓
Re-inject (rounds 1+): SSD cross-attention from layer0 → current round
    ↓
Final RMSNorm [B, T, 256]
    ↓
Tied Logits [B, T, vocab=256] (hidden @ emb.T)
    ↓
Cross-Entropy Loss
```

## Parameter Breakdown

| Component | Params | % of Total |
|-----------|--------|------------|
| Embedding (256 × 256) | 65,536 | 5.5% |
| Final RMSNorm | 256 | <0.1% |
| Block 0 (anchor, full LoGo) | 440,773 | 36.8% |
| Block 1 (looped, local SSD) | 292,416 | 24.4% |
| Block 2 (looped, local SSD) | 292,416 | 24.4% |
| Block 3 (looped, local SSD) | 292,416 | 24.4% |
| Block 4 (looped, local SSD) | 292,416 | 24.4% |
| Re-inject cross-attn | 262,145 | 21.9% |
| **Total** | **1,198,278** | **100%** |

### Block 0 (Anchor) Breakdown

| Sub-component | Params | Description |
|---------------|--------|-------------|
| Local SWA | 98,304 | wq(8K)+wk(4K)+wv(4K)+wo(8K) |
| Global SSD | 180,736 | in_proj(148K)+out_proj(32K), shared |
| SSD Norms | 960 | 5 instances × 192 params each |
| Gate MLP | 17,025 | LayerNorm(256) + Linear(256→64) + Linear(64→1) |
| ContextNorm | 4 | Per-head gains (2 branches × 2 heads) |
| Blend (β1,β2) | 256 | Per-channel Hymba blending (2×2×64) |
| Global→Local K/V | 32,768 | Linear(256→64) × 2 |
| FusedGLUMLP | 98,304 | w_gu(64K)+w3(32K) |
| RMSNorms | 512 | n1(256) + n2(256) |
| **Block 0 Total** | **440,773** | |

### Block 1-4 (Looped) Breakdown (identical)

| Sub-component | Params | Description |
|---------------|--------|-------------|
| Local SSD | 180,736 | in_proj(148K)+out_proj(32K), shared |
| SSD Norms | 384 | 2 instances × 192 params each |
| FusedGLUMLP | 98,304 | w_gu(64K)+w3(32K) |
| RMSNorms | 512 | n1(256) + n2(256) |
| **Block N Total** | **292,416** | |

### Re-inject Cross-Attention Breakdown

| Component | Params | Description |
|-----------|--------|-------------|
| wq | 65,536 | Linear(256→256) |
| wk | 65,536 | Linear(256→256) |
| wv | 65,536 | Linear(256→256) |
| wo | 65,536 | Linear(256→256) |
| Gate | 1 | Scalar (sigmoid) |
| **Total** | **262,145** | |

## Key Design Decisions

1. **Cross-Block Weight Tying**: All 5 blocks share a single SSD instance (`_global_ssd`). The `in_proj`, `out_proj`, and `readout_proj` weights are the same tensor object across all blocks. This reduces unique params by ~720K.

2. **Mamba-3 Alignment**: MIMO rank=2 (not SISO), trapezoidal discretization, and BC normalization — matching the ICLR 2026 Mamba-3 paper.

3. **Anchor + Loop Structure**: Layer 0 is the anchor (never looped), with full LoGo (gate + SWA + SSD + blending). Layers 1-4 are looped (n_rounds=2), with simplified local SSD only.

4. **DeepLoop Residual**: After each block, `x = RMSNorm(alpha * x + block_out)` where alpha = (2N)^-0.0125 ≈ 0.966. This preserves gradient flow through the looped depth.

5. **Attention Injection**: After each round (rounds 1+), cross-attention from layer0 output to current round's x. Uses the same shared SSD (`_chunkwise_cross_forward`) for O(T) efficiency.

6. **RoPE Base 262144**: Very large base (2^18) for long-context extrapolation to 131K tokens.

7. **Small Vocab**: 256 tokens (Unicode tokenizer), matching the small model size.

8. **FusedGLUMLP**: SiLU-gated linear unit with tied gate/up projections. d_ff=128 (not 640).

## Generated Diagrams

| Diagram | File | Size | Description |
|---------|------|------|-------------|
| Full Model | `tinylab/model/compositionv3_architecture.svg` | 981K | Complete model from input to output |
| Block 0 (anchor) | `tinylab/model/compositionv3_block0_full_mixer.svg` | 226K | LoGoAttention full (gate + SWA + SSD + blend) |
| Block 1 (looped) | `tinylab/model/compositionv3_block1_local_mixer.svg` | 74K | LoGoAttention local (SSD only) |
| Full Block | `tinylab/model/compositionv3_full_block.svg` | 81K | Block (mixer + MLP + norms) |
| SSD | `tinylab/model/compositionv3_ssd.svg` | 74K | SSD component (Mamba-3 chunkwise) |
| FusedGLUMLP | `tinylab/model/compositionv3_mlp.svg` | 4.4K | FusedGLUMLP component |
| Re-inject | `tinylab/model/compositionv3_reinject.svg` | 74K | Re-inject cross-attention |

## Installation

```bash
uv add git+https://github.com/raimbekovm/torchdiagram
```

## Notes

- Diagrams generated using `torchdiagram` via `torch.fx` tracing
- Cross-block weight tying means the SSD in_proj/out_proj are shared across all 5 blocks
- Block 0 (anchor) has full LoGo with local SWA + global SSD + gate + blend + global→local KV augmentation
- Blocks 1-4 (looped) have simplified local SSD only (no gate, no blend, no SWA)
- Re-inject uses the same shared SSD via `_chunkwise_cross_forward` for O(T) cross-sequence mixing
