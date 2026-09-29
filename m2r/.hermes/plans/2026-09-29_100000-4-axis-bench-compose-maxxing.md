# Phase: 4-Axis Bench/Compose Maxxing

## Phase 0: Source review (already done)
- Read all 9 model files in m2r/model/
- Read full grid.py (25,817 chars) — 17 suites defined
- Read model_bench.py (648 bytes) — currently stub
- Read all 4 compose-bench model specs (29,876 chars from 170000-compose-bench.md)
- Read TEMPLATE_plan.md
- Confirmed 4 missing model files and 2 missing suites

## Phase 1: Implementation (one file per task, copy-paste patches)

### Task 1: Create best_block_model.py
Create BestBlockModel using residual attention + MoE gating + spectral norm (no FFN bottleneck — pure residual block with MoE routing).

**Source files needed:** 
- m2r/m2r/model/best_block_model.py

**Constructor:** BestBlockModel(d_model, n_heads, n_experts, d_ff, n_layers, attn_type, n_heads=8, use_spectral_norm=True, spectral_eps=1e-8)

**Spec for grid bench:** ~300M params, ~2.4 GB, 4096 tokens, 12 layers, MoE with 8 experts, spectral norm on QKV

### Task 2: Create chain_pool_model.py
Create ChainPoolModel using chain attention + linear atention pool + sliding window (multi-stage processing with progressive token compression).

**Source files needed:**
- m2r/m2r/model/chain_pool_model.py

**Constructor:** ChainPoolModel(d_model, n_heads, window_size, n_stages, d_ff, n_layers, use_pool=True)

**Spec for grid bench:** ~150M params, ~1.2 GB, 4096 tokens, 12 layers, 2-stage chain attention with pooling, sliding window=1024

### Task 3: Create spec_router_model.py
Create SpecRouterModel using spectral routing + residual attention + MoE (specialist routing with spectral norm gating).

**Source files needed:**
- m2r/m2r/model/spec_router_model.py

**Constructor:** SpecRouterModel(d_model, n_heads, n_experts, d_ff, n_layers, use_residual=True)

**Spec for grid bench:** ~200M params, ~1.6 GB, 4096 tokens, 12 layers, MoE with 4 experts, spectral routing, residual connections

### Task 4: Create ultra_model.py
Create UltraModel using best-of-all: residual attention + MoE + bottleneck FFN + spectral norm (maximum capacity L3-fit model).

**Source files needed:**
- m2r/m2r/model/ultra_model.py

**Constructor:** UltraModel(d_model, n_heads, n_experts, d_ff, n_layers, use_bottleneck=True, spectral_norm=True, bottleneck_ratio=0.5)

**Spec for grid bench:** ~500M params, ~4.0 GB, 4096 tokens, 12 layers, MoE with 16 experts, bottleneck FFN, spectral norm

### Task 5: Expand grid.py with Suite 18 (composed models grid bench)
Add Suite 18 to grid.py — grid bench for all 4 composed model types with specs/costs. This is the "component menu" — every composed model type with its specs and costs.

**Specs/costs to benchmark:**
- BestBlockModel: ~300M params, ~2.4 GB, attention-only + MoE
- ChainPoolModel: ~150M params, ~1.2 GB, chain attention + pooling
- SpecRouterModel: ~200M params, ~1.6 GB, spectral routing + MoE
- UltraModel: ~500M params, ~4.0 GB, full combo

**Benchmarks run single core pinned.**

### Task 6: Expand model_bench.py (compose bench full test)
Update model_bench.py to run all 4 composed models as compose bench. This is the "model bench" — runs composed models end-to-end.

**Training/compose benches run full cores.**

### Task 7: Update wiki with 4-axis bench/compose maxxing documentation
Add wiki page documenting the 4-axis bench/compose maxxing approach:
- Axis 1: Component diversity (all model types)
- Axis 2: Parameter scale (L3 cache fit)
- Axis 3: Bench mode (single core vs full cores)
- Axis 4: Composition (individual vs composed models)

## Phase 2: Verification
- Dry-run all new suites in grid.py
- Verify model_bench.py runs all 4 composed models
- Wiki page created and linked in index

## Phase 3: Review
- One review pass on all patches
- Commit all work

## Phase 4: Commit
- Commit all files with message describing 4-axis maxxing
