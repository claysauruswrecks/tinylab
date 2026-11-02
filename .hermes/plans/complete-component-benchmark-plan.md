# Complete Component Benchmark Plan

## Goal
Benchmark every model component for throughput and correctness so we know exactly which building blocks are fast, slow, or broken. Every major and minor component must have throughput measurements (latency, tok/s, memory) and the results must feed directly into our creative direction for breakthroughs.

## Background
The current bench suite (bench-speed, bench-layers, bench-v1, bench-all-families) covers only a subset of components. Many specialized components are unmeasured. The goal is to build a complete inventory and benchmark every piece.

## Phase 0: Source Review (before any code)
Read every model file in `m2r/model/` and `m2r/model/v1/` to confirm the complete component list. Verify each component's forward signature, parameters, and dependencies.

### Component Inventory (from source inspection)

#### Core Primitives (shared across all models)
1. **RMSNorm** — per-channel RMS normalization (mlp.py)
2. **ScalarRMSNorm** — single-gain RMSNorm for MoE (mlp.py)
3. **RoPE** — rotary position embedding (rope.py)
4. **TiedReadoutMixin** — emb @ emb.T logit readout (mixin.py)

#### Attention Mechanisms
5. **SlidingWindowAttention (v0)** — chunked SDPA with causal window (swa.py)
6. **BandedSlidingWindowAttention (v1)** — single SDPA call with banded mask (v1/banded_swa.py)
7. **SpectralSWA** — SWA with spectral-normalized QKV (spectral_swa.py)
8. **LinearAttention (v0)** — gated linear attention, chunked parallel scan (lin_attn.py)
9. **VectorizedLinearAttention (v1)** — full-sequence vectorized linear attention (v1/vectorized_lin.py)
10. **PoolAttention** — pooling-based attention (lotus_model.py)
11. **_swa_attention helper** — internal SWA with GQA (swa.py)

#### Feed-Forward Networks
12. **GLU-MLP** — gate × up × down dense FFN (core.py Block)
13. **BottleneckFFN** — bottleneck FFN with latent_dim reduction (v1/bottleneck_ffn.py)
14. **CastedLinear** — bf16-cast linear layer (v1/bottleneck_ffn.py)
15. **MoEMLP** — block-routed mixture of experts (moe.py)
16. **_Gather** — autograd function for MoE expert gathering (moe.py)

#### Normalization
17. **QKNorm** — per-head QK RMSNorm (v1/qk_norm.py)
18. **SpectralNorm** — spectral normalization wrapper (v1/spectral_norm.py)

#### Recurrent / Looping
19. **LoopBlock** — R repetitions of inner block with re-injection (loop_block.py)
20. **DepthSampler** — variable R sampling for stochastic depth (depth_sampler.py)
21. **MoRRouter** — per-token recursion depth routing (mor_router.py)
22. **GRUCell** — gated recurrent unit cell (fast_simcot_model.py, hybrid_model.py)
23. **SlidingWindowCache** — ring buffer for recurrent state (sliding_window_cache.py)
24. **FixedPointState** — fixed-point iteration state (fprm_model.py)
25. **HybridReadout** — hybrid readout (hybrid_v3_model.py)

#### Routing / Composition
26. **SpecRouterBlock** — specification router (spec_router_model.py)
27. **ChainPoolBlock** — chain pooling (chain_pool_model.py)
28. **BestBlock** — best-block selection (best_block_model.py)
29. **UltraBlock** — ultra composition (ultra_model.py)
30. **CompositionModel** — composed attention (composition_model.py)

#### Loss / Readout
31. **AdaptiveSoftmaxHead** — factorized softmax with clusters (adaptive_softmax.py)
32. **Sampled Softmax** — sampled softmax with importance correction (core.py)
33. **Full Softmax** — full vocab softmax (core.py)

#### Model-Level Wrappers
34. **V2Model** — pure linear attention model (core.py)
35. **HybridModel** — alternating SWA/LIN (core.py)
36. **SandwichModel** — looped sandwich architecture (sandwich_model.py)
37. **CoconutModel** — latent token coconut (coconut_model.py)
38. **CodiModel** — Codi architecture (codi_model.py)
39. **SimCoTModel** — SimCoT architecture (simcot_model.py)
40. **LotusModel** — Lotus architecture (lotus_model.py)
41. **RLTModel** — RLT architecture (rlt_model.py)
42. **FastSimCoTModel** — GRU-based SimCoT (fast_simcot_model.py)
43. **FastSimCoTV2Model** — GRU-based SimCoT v2 (fast_simcot_v2_model.py)
44. **FPRMModel** — fixed-point recurrent model (fprm_model.py)
45. **BestBlockModel** — best-block model (best_block_model.py)
46. **ChainPoolModel** — chain pool model (chain_pool_model.py)
47. **SpecRouterModel** — spec router model (spec_router_model.py)
48. **UltraModel** — ultra model (ultra_model.py)
49. **CompositionModel** — composition model (composition_model.py)
50. **V1Model** — v1 architecture (v1/core.py)

## Phase 1: Build the Benchmark Harness

### 1.1 Create `bench/suites/bench_components.py`
A single benchmark script that measures every component from the inventory above. Each component gets:
- **Forward latency** — mean/min/max/p95 ms over 100 iterations
- **Backward latency** — mean/min/max/p95 ms over 20 iterations (if applicable)
- **Parameter count** — total params, BF16 size, FP32 size
- **Memory footprint** — peak memory during forward (torch.cuda.max_memory_allocated if GPU, or estimate on CPU)
- **tok/s** — (batch_size × seq_len) / forward_ms × 1000

### 1.2 Create `bench/suites/bench_compile.py`
Measures torch.compile impact on every component and model family:
- For each component: measure with `torch.compile` vs without
- For each model family: measure with compile vs without
- Report speedup ratio per component
- Test both `mode=default` and `mode=reduce-overhead`

### 1.3 Create `bench/suites/bench_seq_scaling.py`
Measures how throughput scales with sequence length for each attention mechanism:
- Seq lengths: [64, 128, 256, 512, 1024, 2048, 4096]
- For each attention type (SWA w64, SWA w128, SWA w256, SWA w512, SWA w1024, LinearAttention)
- Plot/CSV of latency vs seq_len
- Identify the inflection point where attention becomes seq-length bottlenecked

### 1.4 Create `bench/suites/bench_window_sweep.py`
Measures throughput across window sizes for SWA:
- Windows: [32, 64, 128, 256, 512, 1024, 2048]
- For each window: measure forward latency, backward latency, tok/s
- For each model depth: 1l, 2l, 4l, 6l, 12l
- Identify the optimal window for each depth

## Phase 2: Run Component Benchmarks

### 2.1 Primitive benchmarks
Run bench_components.py for each primitive:
- RMSNorm, ScalarRMSNorm, RoPE, TiedReadoutMixin
- These are the building blocks — measure at seq=[64, 128, 256, 512]

### 2.2 Attention benchmarks
Run bench_components.py for each attention mechanism:
- SlidingWindowAttention (v0) — seq=[64, 128, 256, 512], window=[64, 128, 256]
- BandedSlidingWindowAttention (v1) — seq=[64, 128, 256, 512], window=[64, 128, 256]
- SpectralSWA — seq=[64, 128, 256, 512]
- LinearAttention (v0) — seq=[64, 128, 256, 512]
- VectorizedLinearAttention (v1) — seq=[64, 128, 256, 512]
- PoolAttention — seq=[64, 128, 256, 512]

### 2.3 FFN benchmarks
Run bench_components.py for each FFN:
- GLU-MLP — seq=[64, 128, 256, 512]
- BottleneckFFN — seq=[64, 128, 256, 512]
- CastedLinear — seq=[64, 128, 256, 512]
- MoEMLP — seq=[64, 128, 256, 512], n_experts=[8, 64, 256, 1024], k_experts=[1, 2]

### 2.4 Normalization benchmarks
- QKNorm — seq=[64, 128, 256, 512]
- SpectralNorm — seq=[64, 128, 256, 512]

### 2.5 Recurrent/looping benchmarks
- LoopBlock — seq=[64, 128, 256], R=[2, 4, 8, 16]
- DepthSampler — latency of sampling (negligible but measure)
- MoRRouter — seq=[64, 128, 256, 512]
- GRUCell — seq=[64, 128, 256, 512]
- SlidingWindowCache — append latency, get_all latency
- FixedPointState — convergence iteration count, per-iteration latency

### 2.6 Routing/composition benchmarks
- SpecRouterBlock — seq=[64, 128, 256, 512]
- ChainPoolBlock — seq=[64, 128, 256, 512]
- BestBlock — seq=[64, 128, 256, 512]
- UltraBlock — seq=[64, 128, 256, 512]
- CompositionModel — seq=[64, 128, 256, 512]

### 2.7 Loss/readout benchmarks
- AdaptiveSoftmaxHead — seq=[64, 128, 256, 512], n_clusters=[4, 8, 16]
- Sampled Softmax — seq=[64, 128, 256, 512]
- Full Softmax — seq=[64, 128, 256, 512]

## Phase 3: Run Model-Level Benchmarks

### 3.1 Full model benchmarks (all families)
Run bench_all_families.py with extended seq lengths and compile flags:
- Seq lengths: [64, 128, 256, 512, 1024, 2048]
- For each family: measure with and without torch.compile
- For each family: measure forward-only and forward+backward

### 3.2 Window sweep per family
For SWA-based families (v0, lotus, codi, simcot, sandwich, coconut, rlt, fprm):
- Sweep windows: [32, 64, 128, 256, 512]
- Measure forward tok/s, backward tok/s, inference tok/s

### 3.3 Depth sweep
For all families:
- Measure at 1l, 2l, 4l, 6l, 12l layers
- Track throughput degradation with depth
- Identify which architectures scale best with depth

## Phase 4: Analysis and Creative Direction

### 4.1 Build throughput database
Write all results to `bench/output/component_benchmarks.jsonl` with fields:
- component_name, seq_len, window, n_layers, forward_ms, backward_ms, params, tok_s, compile_flag

### 4.2 Identify bottlenecks
For each component, determine:
- Is it compute-bound or memory-bound? (ratio of fwd_ms to params)
- Does it scale linearly or super-linearly with seq_len?
- Does torch.compile help? By how much?
- What is the optimal window size?

### 4.3 Generate creative hypotheses
Based on the data, generate hypotheses for breakthrough directions:
- Which components have the most room for improvement?
- Are there architectures that combine fast components in novel ways?
- Is there a "sweet spot" window size that maximizes throughput × loss?

## Output Format
All benchmarks write CSV files to `bench/output/`:
- `component_benchmarks.csv` — all component measurements
- `compile_impact.csv` — compile vs no-compile speedups
- `seq_scaling.csv` — latency vs seq_len for each attention type
- `window_sweep.csv` — throughput vs window size
- `depth_scaling.csv` — throughput vs depth for each family
- `model_families.csv` — full model benchmarks for all 16 families

Each CSV has a `component`, `seq_len`, `mean_ms`, `min_ms`, `max_ms`, `p95_ms`, `params`, `tok_s` columns plus component-specific columns.

## Timeline
- Phase 0: 1 hour (source review, confirm inventory)
- Phase 1: 4 hours (build harness scripts)
- Phase 2: 8 hours (run component benchmarks)
- Phase 3: 4 hours (run model-level benchmarks)
- Phase 4: 2 hours (analysis, hypotheses)
Total: ~19 hours of work

## Success Criteria
- Every component in the inventory has at least one benchmark measurement
- torch.compile impact is measured for every attention mechanism
- Window sweep covers [32..2048] for SWA
- Depth sweep covers [1..12] layers for all families
- Results are written to CSV and can be loaded for analysis
- At least 3 creative hypotheses are generated from the data
