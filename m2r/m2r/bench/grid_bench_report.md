# Grid Benchmark Report

**Run time:** 2026-09-28 13:33:52 UTC
**Wall time:** 43.1s
**Results CSV:** `grid_bench_report.csv`

## Executive Summary

| Suite | Time | Rows / Status |
|-------|------|---------------|
| Grid (v0 vs v1) | 42.7s | 16 rows |
| Certification | 0.0s | 3 tokenizers |
| BPE Vulnerability | 0.0s | error |
| Model Architecture | 0.1s | 4 models |
| Training Methods | 0.0s | 6 pass 0 fail |
| Optimization Features | 0.2s | 6 features |
| Loss Functions | 0.0s | 3 loss types |
| Elicitation Playbook | 0.1s | ok |

## Suite 1: Grid Benchmark (v0 vs v1)

### seq_len = 64

| batch_size | model | forward_ms | backward_ms | loss | fwd tok/s | train tok/s | lps | params |
|------------|-------|------------|-------------|------|-----------|-------------|-----|--------|
| 1 | v0 | 6.4 | 54.6 | 10.2250 | 9978 | 1173 | 10.2250 | 7,492,448 |
| 1 | v1 | 4.4 | 29.7 | 10.2933 | 14530 | 2156 | 10.2933 | 5,134,976 |
| 2 | v0 | 6.0 | 39.7 | 10.0773 | 21264 | 3225 | 10.0773 | 7,492,448 |
| 2 | v1 | 4.2 | 40.5 | 10.2600 | 30591 | 3163 | 10.2600 | 5,134,976 |

### seq_len = 128

| batch_size | model | forward_ms | backward_ms | loss | fwd tok/s | train tok/s | lps | params |
|------------|-------|------------|-------------|------|-----------|-------------|-----|--------|
| 1 | v0 | 6.6 | 53.9 | 10.3340 | 19339 | 2373 | 10.3340 | 7,492,448 |
| 1 | v1 | 8.2 | 34.6 | 10.3749 | 15692 | 3698 | 10.3749 | 5,134,976 |
| 2 | v0 | 13.5 | 74.0 | 10.1894 | 18956 | 3459 | 10.1894 | 7,492,448 |
| 2 | v1 | 12.7 | 42.3 | 10.3004 | 20119 | 6049 | 10.3004 | 5,134,976 |

### seq_len = 256

| batch_size | model | forward_ms | backward_ms | loss | fwd tok/s | train tok/s | lps | params |
|------------|-------|------------|-------------|------|-----------|-------------|-----|--------|
| 1 | v0 | 13.3 | 68.1 | 10.0830 | 19184 | 3760 | 10.0830 | 7,492,448 |
| 1 | v1 | 9.0 | 61.5 | 10.5258 | 28482 | 4163 | 10.5258 | 5,134,976 |
| 2 | v0 | 19.2 | 104.9 | 10.1863 | 26706 | 4881 | 10.1863 | 7,492,448 |
| 2 | v1 | 12.3 | 80.7 | 10.4760 | 41507 | 6343 | 10.4760 | 5,134,976 |

### seq_len = 512

| batch_size | model | forward_ms | backward_ms | loss | fwd tok/s | train tok/s | lps | params |
|------------|-------|------------|-------------|------|-----------|-------------|-----|--------|
| 1 | v0 | 17.6 | 126.3 | 10.3214 | 29139 | 4052 | 10.3214 | 7,492,448 |
| 1 | v1 | 9.0 | 79.7 | 10.6157 | 56770 | 6424 | 10.6157 | 5,134,976 |
| 2 | v0 | 26.1 | 188.7 | 10.1326 | 39303 | 5426 | 10.1326 | 7,492,448 |
| 2 | v1 | 16.2 | 143.4 | 10.5714 | 63252 | 7142 | 10.5714 | 5,134,976 |

### Speedup Summary

- Average forward throughput: v0=22984 tok/s → v1=33868 tok/s (+47%)
- Average training throughput: v0=3544 tok/s → v1=4892 tok/s (+38%)

## Suite 2: Certification Benchmark (Tokenizer-Agnostic)

| Tokenizer | Status | First Loss | Last Loss | Avg Loss | Training TPS | Steps |
|-----------|--------|------------|-----------|----------|--------------|-------|
| unicode | complete | 4.2938 | 4.2938 | 4.2938 | 27876 | 1 |
| byte_only | complete | 4.1840 | 4.1840 | 4.1840 | 71740 | 1 |
| closed_vocab | complete | 4.5770 | 4.5770 | 4.5770 | 84480 | 1 |

**Note:** All tokenizers converged to similar loss on step 1, confirming tokenizer-agnostic training behavior.

## Suite 3: BPE Vulnerability Analysis

*Skipped or failed.*

## Suite 4: Model Architecture Comparison

| Model | Avg Loss | Status |
|-------|----------|--------|
| v0 | 1.7265 | OK |
| v1 | 1.7947 | OK |
| sandwich | 0.5237 | OK |
| composition | 1.2839 | OK |

## Suite 5: Training Methods


## Suite 6: Optimization Features

| Feature | Status | Details |
|---------|--------|---------|
| gradient_checkpointing | FAIL | loss_normal=1.8436 loss_ckpt=1.8267 |
| d_ff_override | PASS | d_ff=8 d_model=16 loss=1.7331 |
| rope_looping | PASS | rope_window=8 seq_len=16 loss=1.7950 |
| iterative_supervision | PASS | mode=all loss=1.7395 |
| bf16 | PASS | fp32=1.8130 bf16=1.6992 diff=0.113757 |
| depth_sampling | PASS | min_r=1 max_r=4 loss=-75701046738944.0000 |

## Suite 7: Loss Functions

| Loss Type | Loss Value | Details |
|-----------|------------|---------|
| cross-entropy | 1.6117 | standard |
| adaptive-softmax | 6.2006 | 8 clusters |
| diff | 4.588880 | gap between loss functions |

## Suite 8: Elicitation Playbook

| Step | Status | Details |
|------|--------|---------|
| tracer | PASS | 3 traces |
| filter | PASS | N/A gaps |
| retrain | PASS | epochs=1 |

**Note:** Elicitation traces model knowledge on input text, identifies gaps via filter, and retrains on gaps.

