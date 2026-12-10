# TinyLab Flagship Model — Architecture Diagrams

## Model Overview

- **Model Class**: `Model` (V0-style causal LM with mixed SWA/LinAttention blocks)
- **Parameters**: 7,492,448 total
- **Architecture**: d_model=256, n_layers=6, vocab_size=16,384
- **Layer Types**: `('lin', 'swa', 'swa', 'lin', 'swa', 'lin')` — alternating linear attention and sliding window attention
- **Heads**: q_heads=2, d_head=32, kv_heads=1 (GQA enabled)
- **Window**: 256 tokens (sliding window for SWA blocks)
- **FFN**: d_ff=640, GELU activation, FusedGLUMLP (SiLU-gated linear unit)
- **Chunk Size**: 64 (SSD intra-chunk size, used in SWA blocks)
- **RMS Norm**: eps=1e-6 (pre-normalization in each block)
- **Positional Encoding**: RoPE (base=10,000), no YaRN extension
- **Readout**: Tied embedding (W_OV = I), sampled softmax loss
- **No MoE, No LoGo, No NoPE** (all disabled in this config)

## Parameter Breakdown

| Component | Params | % of Total |
|-----------|--------|------------|
| Embedding (16,384 × 256) | 4,194,304 | 56.0% |
| Final RMSNorm | 256 | <0.1% |
| Block 0 (lin) | 558,112 | 7.4% |
| Block 1 (swa) | 541,184 | 7.2% |
| Block 2 (swa) | 541,184 | 7.2% |
| Block 3 (lin) | 558,112 | 7.4% |
| Block 4 (swa) | 541,184 | 7.2% |
| Block 5 (lin) | 558,112 | 7.4% |
| **Total** | **7,492,448** | **100%** |

### Per-Block Breakdown

All blocks share the same architecture:
```
Block:
  n1: RMSNorm(d_model=256)
  Mixer: SWA or LinAttention
  n2: RMSNorm(d_model=256)
  MLP: FusedGLUMLP (256 → 640 → 256)
  Residual: x + Mixer(x) + MLP(x)
```

- **SWA Mixer**: 49,152 params (4 linear layers: wq 8,192 + wk 8,192 + wv 8,192 + wo 24,576)
- **LinAttention Mixer**: 66,080 params (wq 8,192 + wk 8,192 + wv 8,192 + wg 256 + wo 24,576 + no_weight 32)
- **FusedGLUMLP**: 491,520 params (gate 163,840 + up 163,840 + down 163,840)
- **Norms**: 512 params (256 × 2 for n1 and n2)

## Data Flow

```
Input Tokens [B, T]
    ↓
Embedding [B, T, d_model=256]
    ↓
Block 0 (lin) ── LinearAttention + FusedGLUMLP
    ↓
Block 1 (swa) ── SlidingWindowAttention + FusedGLUMLP
    ↓
Block 2 (swa) ── SlidingWindowAttention + FusedGLUMLP
    ↓
Block 3 (lin) ── LinearAttention + FusedGLUMLP
    ↓
Block 4 (swa) ── SlidingWindowAttention + FusedGLUMLP
    ↓
Block 5 (lin) ── LinearAttention + FusedGLUMLP
    ↓
Final RMSNorm [B, T, 256]
    ↓
Tied Logits [B, T, vocab=16,384] (hidden @ emb.T)
    ↓
Sampled Softmax Loss (128 negatives)
```

## Block Types

### LinearAttentionBlock (blocks 0, 3, 5)

- **Complexity**: O(T) — linear in sequence length
- **Mechanism**: Chunked prefix-scan attention with per-head decay
- **Features**:
  - Learned positional embedding (if max_seq_len provided)
  - Gate with layer scale (prevents saturation)
  - Document isolation (resets decay at document boundaries)
  - Per-head output normalization
- **Projections**: Q, K, V (all d_state=32), G (per-head decay)

### SlidingWindowAttention (blocks 1, 2, 4)

- **Complexity**: O(T × W) where W=256 (window size)
- **Mechanism**: Chunked attention, each chunk attends to itself + predecessor
- **Features**:
  - Grouped Query Attention (GQA): 2 query heads, 1 KV head
  - RoPE positional encoding (base=10,000)
  - Document isolation (BOS-based document boundaries)
  - Causal masking within chunks
- **Projections**: Q (64), K (32), V (32), O (256)

### FusedGLUMLP (all blocks)

- **Architecture**: SiLU-gated linear unit
- **Projections**: 
  - gate: Linear(256, 640) — bias=False
  - up: Linear(256, 640) — bias=False
  - down: Linear(640, 256) — bias=False
- **Activation**: SiLU (gate) × up (elementwise) → down

## Loss Functions

### Sampled Softmax (default)

- **Pool**: 128 negative examples
- **Importance Correction**: log q correction on negatives only
- **Target Removal**: Analytical removal if target in pool
- **MoE Aux Loss**: balance_coef=0.01 (disabled in this config)

### Full Softmax (validation)

- Scores all 16,384 vocabulary tokens
- Too slow for training, used for evaluation

## Key Design Decisions

1. **Mixed Attention**: Alternating LinAttention (speed) and SWA (learning capacity)
2. **Tied Embeddings**: Output logits share embedding weights, reducing params by 50%
3. **Pre-Normalization**: RMSNorm before each mixer and MLP (modern standard)
4. **GQA**: Reduces KV cache memory and compute vs full attention
5. **Fused Projections**: Gate+up combined for MLP efficiency
6. **Chunked Layout**: SWA processes in chunks of 256, SSD intra-chunk size=64
7. **Document Isolation**: Built-in multi-document support via BOS token

## Generated Diagrams

| Diagram | File | Size | Description |
|---------|------|------|-------------|
| Full Model | `tinylab/model/architecture_diagram.svg` | 380K | Complete model from input to output |
| SWA Block | `tinylab/model/block_swa_diagram.svg` | 67K | Detailed SlidingWindowAttention block |
| Lin Block | `tinylab/model/block_lin_diagram.svg` | 55K | Detailed LinearAttention block |
| MLP | `tinylab/model/mlp_diagram.svg` | 4.3K | FusedGLUMLP component |
| SSD | `tinylab/model/ssd_diagram.svg` | 63K | SSD layer (Mamba-2 chunkwise) |
| RMSNorm | `tinylab/model/norm_diagram.svg` | 2.5K | RMSNorm component |

## Installation

```bash
uv add git+https://github.com/raimbekovm/torchdiagram
```

## Notes

- The model uses `torch.fx` tracing via `torchdiagram` for diagram generation
- Diagrams show actual data flow from traced forward pass, not manual descriptions
- Residual connections, parallel branches, and functional ops are all captured
- For LoGoAttention diagrams (with SSD local/global branches), set `logo=True` in config
- For NoPE layers, set `nope_layers > 0` in config
