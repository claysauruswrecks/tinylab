---
title: Grid Bench Suites Registry
created: 2026-09-28
updated: 2026-11-06
type: concept
tags: [benchmark, suite, grid, regression]
sources: []
confidence: high
state: draft
sources: [raw/analysis/grid-bench-suites.md]
---
# Grid Bench Suites Registry

> Registry of all 19 runner suites and 7 CLI suites in `tinylab/catalog.py`. Each suite tests a specific axis of model design. Suites are registered in `SUITES` with `kind="runner"` (run by `grid.py`) or `kind="cli"` (standalone scripts).

## Suite Registry

### Tier 1 — Baselines & Comparisons

- **Suite 1: Grid Benchmark** — V0 vs V1 baseline comparison. Grid of seq_len x batch_size. Measures forward/backward throughput, loss, LPS.
- **Suite 2 (removed):** Certification Benchmark — was tokenizer comparison (BPE vs Unicode vs Character). Removed — no module exists.
- **Suite 3: Model Architecture** — 16 model families: V0, V1, V2, Hybrid, Sandwich, Composition, RLT, Coconut, Lotus, Codi, SimCot, FPRM, BestBlock, ChainPool, SpecRouter, Ultra. Measures forward/backward loss + component metrics.
- **Suite 4 (was 5): Training Methods** — STaR, TPT, Quiet-STaR, GRPO, CriticFreeRL. Status: blocked (training modules not yet implemented).

### Tier 2 — Optimizations & Features

- **Suite 5 (was 6): Optimization Features** — gradient checkpointing, rope loop, bf16, depth sampling.
- **Suite 6 (was 7): Loss Functions** — cross-entropy vs adaptive softmax.
- **Suite 7 (was 8): Elicitation Playbook** — tracer → filter → retrain pipeline.
- **Suite 8 (was 9): MoE / Expert Routing** — MoEMLP and MoRRouter load balance.
- **Suite 9 (was 10): LoopBlock** — Recurrent depth variants: depth=1, 2, 4.

### Tier 3 — Component Benchmarks

- **Suite 10 (was 11): V2 + Hybrid** — Pure linear attention vs hybrid SWA+linear.
- **Suite 11 (was 12): Precision Scan** — fp32 vs bf16 vs fp16 forward pass comparison.
- **Suite 12 (was 13): Speed Benchmark** — V1Model forward and backward by layer count.
- **Suite 13 (was 14, removed): Component Benchmarks** — was SWA/LinearAttention forward timing. Removed — redundant with Suites 15 and 16.
- **Suite 14 (was 15): Data Pipeline** — ByteTokenizer, ClosedVocabBuilder, window cache.
- **Suite 15 (was 16): Component Benchmarks (4-Axis)** — 18 components scored on throughput, loss, L3 cache, TPS/LPS ratio. Pareto scoring.
- **Suite 16 (was 17): Composed Models** — BestBlock, ChainPool, SpecRouter, Ultra.
- **Suite 17 (was 20): MoE Routing Quality** — MoE routing balance, entropy, latency.
- **Suite 18 (was 19): Seq Len Scaling** — Inference throughput vs input sequence length (256-4096 tokens).
- **Suite 19 (was 25): Context Window Extension** — YaRN RoPE, NoPEAttention, rope_window overhead.
- **Suite 20 (was 22): LoopBlock Scaling** — Depth, throughput, memory scaling.
- **Suite 21 (was 23): Speed Scaling** — Speed scaling across model sizes.
- **Suite 22 (was 24): All Components** — Full latency sweep via `bench_layers.py`. 20 components.

## CLI Suites (standalone scripts)

- **CLI layers:** v0 component latency
- **CLI speed:** v0 vs v1 training-step timing
- **CLI v1:** v1 component latency and v0 float match
- **CLI v1 model:** V1Model vs v0 full forward and backward
- **CLI tokenizers:** checkpoint compare of BPE and unicode runs
- **CLI model bench:** composed model end-to-end pass
- **CLI variants:** serial CPU compare of v0 and v1 blocks

## Removed Suites

| Suite | Old Label | Reason |
|-------|-----------|--------|
| Suite 2 | Certification | No module exists (`certification.py` not in `suites/`) |
| Suite 3 (old) | BPE Vulnerability | No module exists (`bpe.py` not in `suites/`) |
| Suite 13 (was 14) | Component Benchmarks | Removed 2026-11-06 — redundant with Suites 15 and 16. Its 5 components (SWA, LinearAttention, GLU-MLP, RMSNorm, ScalarRMSNorm) are fully covered by Suite 15 (pareto scoring) and Suite 16 (bench_layers.py sweep). |

## Run Command

```bash
cd tinylab && python3 -m tinylab.bench.runners.grid --dry-run --wall-time 60
```

Output: `tinylab/bench/grid_bench_report.md`

## References

- [[architecture-search-methodology]] — How suites fit into bench→compose workflow
- [[v1-improvements]] — Components tested in suites 3-16
- [[v2-model]] — Linear attention architecture tested in suites 3, 10
- [[hybrid-model]] — Hybrid SWA+linear tested in suites 3, 10
- [[four-axis-benchmarking]] — Pareto scoring methodology
