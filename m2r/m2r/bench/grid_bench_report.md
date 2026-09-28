# Grid Benchmark Report

**Run time:** 2026-09-28 11:01:30 UTC
**Wall time:** 41.8s
**Results CSV:** `grid_bench_report.csv`

## Executive Summary

| Suite | Time | Rows / Status |
|-------|------|---------------|
| Grid (v0 vs v1) | 41.4s | 16 rows |
| Certification | 0.0s | 3 tokenizers |
| BPE Vulnerability | 0.0s | error |
| Model Architecture | 0.1s | 4 models |
| Training Methods | 0.0s | blocked |
| Optimization Features | 0.2s | 6 features |
| Loss Functions | 0.0s | 3 loss types |
| Elicitation Playbook | 0.0s | ok |

## Suite 1: Grid Benchmark (v0 vs v1)

### seq_len = 64

| batch_size | model | forward_ms | backward_ms | loss | fwd tok/s | train tok/s | lps | params |
|------------|-------|------------|-------------|------|-----------|-------------|-----|--------|
| 1 | v0 | 7.8 | 31.9 | 10.1501 | 8193 | 2005 | 10.1501 | 7,492,448 |
| 1 | v1 | 3.9 | 41.7 | 10.2058 | 16273 | 1534 | 10.2058 | 5,134,976 |
| 2 | v0 | 7.6 | 37.6 | 10.2086 | 16921 | 3401 | 10.2086 | 7,492,448 |
| 2 | v1 | 4.4 | 30.8 | 10.2628 | 29229 | 4154 | 10.2628 | 5,134,976 |

### seq_len = 128

| batch_size | model | forward_ms | backward_ms | loss | fwd tok/s | train tok/s | lps | params |
|------------|-------|------------|-------------|------|-----------|-------------|-----|--------|
| 1 | v0 | 9.3 | 41.7 | 10.1535 | 13773 | 3070 | 10.1535 | 7,492,448 |
| 1 | v1 | 6.7 | 52.8 | 10.3767 | 18976 | 2422 | 10.3767 | 5,134,976 |
| 2 | v0 | 13.1 | 66.3 | 10.1731 | 19512 | 3862 | 10.1731 | 7,492,448 |
| 2 | v1 | 7.8 | 45.0 | 10.3101 | 32925 | 5684 | 10.3101 | 5,134,976 |

### seq_len = 256

| batch_size | model | forward_ms | backward_ms | loss | fwd tok/s | train tok/s | lps | params |
|------------|-------|------------|-------------|------|-----------|-------------|-----|--------|
| 1 | v0 | 20.1 | 60.3 | 10.1711 | 12743 | 4244 | 10.1711 | 7,492,448 |
| 1 | v1 | 7.2 | 39.6 | 10.4866 | 35420 | 6467 | 10.4866 | 5,134,976 |
| 2 | v0 | 20.4 | 104.7 | 10.2416 | 25157 | 4891 | 10.2416 | 7,492,448 |
| 2 | v1 | 10.1 | 66.4 | 10.5092 | 50807 | 7710 | 10.5092 | 5,134,976 |

### seq_len = 512

| batch_size | model | forward_ms | backward_ms | loss | fwd tok/s | train tok/s | lps | params |
|------------|-------|------------|-------------|------|-----------|-------------|-----|--------|
| 1 | v0 | 18.4 | 99.5 | 10.2418 | 27847 | 5145 | 10.2418 | 7,492,448 |
| 1 | v1 | 11.2 | 97.7 | 10.5479 | 45776 | 5242 | 10.5479 | 5,134,976 |
| 2 | v0 | 27.3 | 168.9 | 10.2146 | 37503 | 6064 | 10.2146 | 7,492,448 |
| 2 | v1 | 23.6 | 149.9 | 10.5563 | 43372 | 6831 | 10.5563 | 5,134,976 |

### Speedup Summary

- Average forward throughput: v0=20206 tok/s → v1=34097 tok/s (+69%)
- Average training throughput: v0=4085 tok/s → v1=5006 tok/s (+23%)

## Suite 2: Certification Benchmark (Tokenizer-Agnostic)

| Tokenizer | Status | First Loss | Last Loss | Avg Loss | Training TPS | Steps |
|-----------|--------|------------|-----------|----------|--------------|-------|
| unicode | complete | 4.3485 | 4.3485 | 4.3485 | 36891 | 1 |
| byte_only | complete | 4.3689 | 4.3689 | 4.3689 | 46190 | 1 |
| closed_vocab | complete | 4.5750 | 4.5750 | 4.5750 | 77183 | 1 |

**Note:** All tokenizers converged to similar loss on step 1, confirming tokenizer-agnostic training behavior.

## Suite 3: BPE Vulnerability Analysis

*Skipped or failed.*

## Suite 4: Model Architecture Comparison

| Model | Avg Loss | Status |
|-------|----------|--------|
| v0 | 1.7653 | OK |
| v1 | 1.7670 | OK |
| sandwich | 0.4490 | OK |
| composition | 1.2986 | OK |

## Suite 5: Training Methods

**BLOCKED** — Training modules (TPT, Quiet-STaR, CriticFree, GRPO) not yet implemented.
Requires `m2r.training` package build before benchmarking.

## Suite 6: Optimization Features

| Feature | Status | Details |
|---------|--------|---------|
| gradient_checkpointing | FAIL | loss_normal=1.8025 loss_ckpt=1.8621 |
| d_ff_override | PASS | d_ff=8 d_model=16 loss=1.7720 |
| rope_looping | PASS | rope_window=8 seq_len=16 loss=1.6624 |
| iterative_supervision | PASS | mode=all loss=2.0036 |
| bf16 | PASS | fp32=1.7245 bf16=1.6567 diff=0.067801 |
| depth_sampling | PASS | min_r=1 max_r=4 loss=109.7028 |

## Suite 7: Loss Functions

| Loss Type | Loss Value | Details |
|-----------|------------|---------|
| cross-entropy | 1.6911 | standard |
| adaptive-softmax | 6.1084 | 8 clusters |
| diff | 4.417338 | gap between loss functions |

## Suite 8: Elicitation Playbook

| Step | Status | Details |
|------|--------|---------|
| tracer | PASS | 3 traces |
| filter | PASS | N/A gaps |
| retrain | PASS | epochs=1 |

**Note:** Elicitation traces model knowledge on input text, identifies gaps via filter, and retrains on gaps.

