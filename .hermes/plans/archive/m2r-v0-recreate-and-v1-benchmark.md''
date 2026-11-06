# M2R v0 Recreation + v1 Benchmark Plan

## Goal

Recreate the M2R v0 architecture from vendor source code, benchmark each component on local CPU hardware, then write M2R v1 with improvements from crash-session notes and verify byte/float equivalence of replaced components.

## Architecture Overview

**M2R v0** — Tiny causal LM built for single-core AMX training
- d_model=256, n_layers=6, layer_types=[swa, lin, swa, lin, swa, lin]
- Sliding-window attention (256-token chunks) + gated linear attention
- Tied embeddings, 131k vocab, GLU MLP (silu(gate)*up)
- ~3.3M active params, 15 MB bf16
- Loss: sampled softmax with negative pool

**Crash-session v1 improvements identified:**
1. SwaAttention: masked-L×L → O(L·W) banded kernel (from post-swa-rewrite profile)
2. LinearAttention: Python for-loop → chunked-scan vectorized (from probe script)
3. QK normalization (from FPRM port notes)
4. CastedLinear: bf16 cast forward for L3 residency
5. Spectral/weight norm on linears for stability
6. L3 residency invariant: model weights <30 MB bf16 (current: 15 MB ✓)

## Task Breakdown

### Phase 1: Repo Scaffolding (DONE - partial)
**Status:** pyproject.toml, .gitignore, m2r/__init__.py, m2r/config.py created

**Remaining:**
- [ ] Create tinylab/model/ directory and __init__.py
- [ ] Create tinylab/data/ directory and __init__.py
- [ ] Create tinylab/bench/ directory and __init__.py
- [ ] Create m2r/tests/ directory and __init__.py

### Phase 2: Recreate v0 Architecture (PENDING)
**Source:** vendor/amx-reasoning-v1-instruct/tinylab/model/torch_model.py (636 lines)

**Components to implement:**
1. **Rope** — Rotary position embedding (half-split, last axis)
2. **SlidingWindowAttention** — Chunks of `window`, attends to self + predecessor
3. **LinearAttention** — Gated linear attention: S_t = a_t S_{t-1} + k_t^T v_t
4. **RMSNorm** + **ScalarRMSNorm** — Normalization layers
5. **Block** — SWA/LIN mixer + GLU MLP, with optional MoE branch
6. **MoEMLP** — Block-routed mixture of experts (skip for v0, n_experts=0)
7. **Model** — Emb + blocks + final norm + tied logits readout
8. **Loss functions** — sampled_loss (importance-corrected), full_loss (exact softmax)
9. **SWA mask** — Additive mask for chunked layout

**Verification:**
- [ ] Build model with v0 config, verify param count matches vendor
- [ ] Forward pass on dummy input [B=2, T=256], verify shapes
- [ ] Run float64 reference test: max_abs_err < 1e-7 against vendor math
- [ ] Compare output against vendor torch_model.py forward on identical input

### Phase 3: Set Up UV Deps + CPU-only DL Lib (PENDING)
**Dependencies from vendor:**
- torch>=2.5 (CPU build, no CUDA)
- pyyaml>=6.0
- safetensors>=0.4
- tokenizers>=0.20

**Setup:**
- [ ] Install uv in sandbox: `uv venv && source .venv/bin/activate`
- [ ] `uv pip install -e ".[dev]"` to install all deps
- [ ] Verify torch CPU build: `torch.__version__`, `torch.cuda.is_available() == False`
- [ ] Download tokenizer from HF: `nvidia/NVIDIA-Nemotron-Nano-9B-v2`

### Phase 4: Tokenizer + Dataset Download Script (PENDING)
**Tokenizer:**
- [ ] Add tokenizer.model and tokenizer.json to .gitignore (already done)
- [ ] Create `scripts/download_tokenizer.py` — downloads from HF, saves to m2r/tokenizer/

**Dataset slices:**
- [ ] Add data/*.parquet to .gitignore (already done)
- [ ] Create `scripts/download_data.py` — downloads LittleCurriculum or MathCAMPS slices
- [ ] Default: download K-5 MathCAMPS (small, ~50MB) for benchmarking

### Phase 5: Benchmark v0 Components (PENDING)
**What to benchmark:**
1. **SwaAttention** — forward time at L=128, 256, 512, 1024, 2048, 4096
2. **LinearAttention** — forward time at same lengths
3. **GLU MLP** — forward time
4. **Full model** — forward + backward time
5. **Memory** — peak RAM usage during full forward

**Hardware info to capture:**
- CPU model, cores, L2/L3 cache size
- torch version, build type (CPU-only)
- OMP_NUM_THREADS, MKL_NUM_THREADS

**Output format:**
```csv
component,length,forward_ms,backward_ms,total_ms,peak_mb
```

**Reference baseline from notes:**
- SwaAttention @ L=4096: now 210ms (v0 masked-L×L), target 13.75ms (v1 banded)
- LinearAttention @ L=4096: ~153ms (16k kernel launches, launch-bound)
- Readout: 38.9% of forward (132ms at L=2048)
- Full model @ L=2048: ~340ms
- Full model @ L=4096: ~1338ms

### Phase 6: Write v1 Improvements (PENDING)
**v1 changes from crash-session notes:**

1. **O(L·W) Banded SWA** (highest impact, ~1.8x at 4k ctx)
   - Replace masked-L×L attention with true banded kernel
   - Reference already exists in vendor (windowed attention op)
   - Expected: 210ms → 13.75ms @ L=4096
   - Removes L3 transient blowout (64MB → 0.5MB at 4k)

2. **Vectorized LinearAttention** (second impact, ~45% of forward)
   - Replace Python for t in range(L) loop with chunked-scan
   - Chunk size = 64 (from vendor CHUNK constant)
   - One masked matmul over chunk axis instead of T/CHUNK sequential dispatches
   - Expected: 4,614 aten::bmm calls/step → ~6

3. **QK Normalization** (stability improvement)
   - From FPRM port: normalize QK dot products before softmax
   - Lands in SWA layers only
   - Hardware-neutral, helps training stability

4. **CastedLinear** (memory optimization)
   - Cast weights to bf16 forward, keep fp32 master weights
   - Matches M2R bf16 pattern, halves weight bytes in L3

**Implementation order:**
1. v0 baseline (Phase 2) — verify first
2. v1-banded-swa — measure impact
3. v1-chunked-lin — measure impact
4. v1-qk-norm — verify byte/float equivalence
5. v1-casted-linear — verify byte/float equivalence

### Phase 7: Verify Byte/Float Equivalence (PENDING)
**For each replaced component:**
- Run identical input through old and new component
- Compute max_abs_err, mean_abs_err
- Target: max_abs_err < 1e-5 (bf16 precision floor)

**Verification checklist:**
- [ ] Banded SWA ≈ masked SWA: max_abs_err < 1e-5
- [ ] Chunked LIN ≈ loop LIN: max_abs_err < 1e-5
- [ ] QK-normalized attention produces reasonable gradients (no NaN/inf)
- [ ] CastedLinear bf16 output ≈ fp32 output: max_abs_err < 1e-3

## File Structure

```
m2r/
├── pyproject.toml          # Project config + deps
├── .gitignore              # Excludes tokenizer, data, checkpoints
├── m2r/
│   ├── __init__.py         # Package init + version
│   ├── config.py           # ModelConfig, DataConfig, OptimConfig, TrainConfig, Config
│   ├── model/
│   │   ├── __init__.py     # Exports: Model, ModelConfig
│   │   ├── rope.py         # Rotary position embedding
│   │   ├── swa.py          # Sliding window attention
│   │   ├── lin_attn.py     # Gated linear attention
│   │   ├── mlp.py          # GLU MLP + RMSNorm
│   │   ├── moe.py          # MoE MLP (skip for v0, n_experts=0)
│   │   └── core.py         # Model class, loss functions, mask
│   ├── data/
│   │   ├── __init__.py     # Exports: Dataset
│   │   └── prepare.py      # Data loading, tokenization
│   └── tokenizer/
│       ├── tokenizer.model # Downloaded BPE tokenizer
│       └── tokenizer.json  # Downloaded JSON tokenizer
├── bench/
│   ├── __init__.py
│   ├── benchmark.py        # Main benchmark runner
│   └── hardware_info.py    # CPU/cache detection
├── tests/
│   ├── __init__.py
│   ├── test_config.py      # Config creation, serialization, validation
│   ├── test_rope.py        # Rope correctness vs reference
│   ├── test_swa.py         # SWA correctness vs vendor
│   ├── test_lin.py         # LIN correctness vs vendor
│   ├── test_model.py       # Full model forward, param count
│   ├── test_loss.py        # Sampled loss, full loss
│   └── test_equiv.py       # Byte/float equivalence for v1 replacements
└── scripts/
    ├── download_tokenizer.py  # HF tokenizer download
    └── download_data.py       # Dataset slice download
```

## Dependencies

```toml
torch>=2.5          # CPU-only build
pyyaml>=6.0         # Config serialization
safetensors>=0.4    # Checkpoint save/load
tokenizers>=0.20    # BPE tokenizer
numpy>=1.26         # Numerical ops (bench)
pytest>=8.0         # Tests
```

## Risk Assessment

| Risk | Likelihood | Mitigation |
|------|-----------|------------|
| torch CPU build slow | Medium | Use MKL/OpenBLAS, OMP_NUM_THREADS=1 for single-core |
| Memory out of bounds on large T | Low | Vendor source handles this; test at 4096 first |
| Byte mismatch on v1 changes | Medium | Float64 reference tests before bf16 comparison |
| Tokenizer download fails | Low | Vendor has one; copy from vendor/amx-reasoning-v1-instruct/ |

## Success Criteria

1. **v0 recreation:** Model builds with matching param count (3.3M), forward pass succeeds, max_abs_err < 1e-7 vs vendor math in float64
2. **Benchmark complete:** All components measured at L=128..4096, CSV output with hardware info
3. **v1 improvements:** Banded SWA + chunked LIN produce correct outputs (max_abs_err < 1e-5), with measurable speedup
4. **Byte equivalence:** All v1 replacements verified numerically equivalent to v0
