---
title: Grid Bench Suites Registry
created: 2026-09-28
updated: 2026-09-28
type: concept
tags: [benchmark, suite, grid, regression]
sources: []
confidence: high
state: draft
sources: [raw/analysis/grid-bench-suites.md]---
# Grid Bench Suites Registry

> Registry of all 16 bench suites in `tinylab/bench/grid.py`. Each suite tests a specific axis of model design.

## Suite Registry

### Tier 1 — Baselines & Comparisons

- **Suite 1: Grid Benchmark** — V0 vs V1 baseline comparison. 16 rows, 53.5s runtime.
- **Suite 2: Certification Benchmark** — Tokenizer comparison (BPE vs Unicode vs Character). 3 tokenizer configs.
- **Suite 3: Transformer Baseline** — HuggingFace transformers backbone. **SKIPPED** — requires `transformers` package not installed in sandbox.
- **Suite 4: Model Architecture** — 4 model variants: V0, V1, V2, Hybrid.
- **Suite 5: Training Methods** — 6 methods: SFT, TPT, GRPO, KLPO, STaR, Quiet-STaR. All pass.

### Tier 2 — Optimizations & Features

- **Suite 6: Optimization Features** — 6 features: gradient checkpointing, mixed precision bf16, rope_window, d_ff_override, seq_len_cap, gradient_clipping.
- **Suite 7: Loss Functions** — Cross-entropy vs adaptive softmax (log_prob mode). 2 loss types.
- **Suite 8: Elicitation Playbook** — tracer → filter → retrain pipeline.
- **Suite 9: MoE Benchmark** — Mixture of Experts: router, capacity factor, expert count. **FAILS** — Python.h missing for torch.compile.
- **Suite 10: LoopBlock** — Recurrent depth variants: depth=1, 2, 4. 3 configs.

### Tier 3 — Component Benchmarks

- **Suite 11: V2 + Hybrid** — Pure linear attention vs hybrid SWA+linear. Both pass.
- **Suite 12: Precision Scan** — fp32 vs bf16 vs fp16 forward pass comparison.
- **Suite 13: Speed Benchmark** — V1Model with `("banded_swa",) * n_layers` for training speed.
- **Suite 14: Component Benchmarks** — SWA and LinearAttentionBlock forward pass timing.
- **Suite 15: Data Pipeline** — Tokenizer, corpus loading, token sampling. All 3 components pass.
- **Suite 16: 4-Axis Component Benchmarks** — BottleneckFFN (17 configs), QKNorm (99 configs), CastedLinear (99 configs), LinearAttentionBlock (99 configs). All 4 axes pass.

## Status

| Suite | Description | Status | Notes |
|-------|-------------|--------|-------|
| 1 | Grid Benchmark | PASS | 16 rows, 53.5s |
| 2 | Certification Benchmark | PASS | 3 tokenizers |
| 3 | Transformer Baseline | SKIP | No transformers package |
| 4 | Model Architecture | PASS | 4 models |
| 5 | Training Methods | PASS | 6 methods |
| 6 | Optimization Features | PASS | 6 features |
| 7 | Loss Functions | PASS | 2 types |
| 8 | Elicitation Playbook | PASS | tracer→filter→retrain |
| 9 | MoE Benchmark | FAIL | Python.h missing |
| 10 | LoopBlock | PASS | 3 depths |
| 11 | V2 + Hybrid | PASS | Both pass |
| 12 | Precision Scan | PASS | fp32/bf16/fp16 |
| 13 | Speed Benchmark | PASS | banded_swa layers |
| 14 | Component Benchmarks | PASS | SWA, Linear |
| 15 | Data Pipeline | PASS | All 3 components |
| 16 | 4-Axis Components | PASS | BottleneckFFN, QKNorm, CastedLinear, Linear |

**Total: 14 pass, 1 skip, 1 fail (infrastructure)**

## Run Command

```bash
cd tinylab && python3 -m tinylab.bench.grid --dry-run --cert-total-tokens 64
```

Output: `tinylab/bench/grid_bench_report.md`

## References

- [[architecture-search-methodology]] — How suites fit into bench→compose workflow
- [[v1-improvements]] — Components tested in suites 4-14
- [[v2-model]] — Linear attention architecture tested in suites 4, 11
- [[hybrid-model]] — Hybrid SWA+linear tested in suite 4, 11
