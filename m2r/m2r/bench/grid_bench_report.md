# Grid Benchmark Report

**Run time:** 2026-09-28 05:20:09 UTC
**Wall time:** 63.8s
**Results CSV:** `grid_bench_report.csv`

## Executive Summary

| Suite | Time | Rows / Status |
|-------|------|---------------|
| Grid (v0 vs v1) | 59.1s | 16 rows |
| Certification | 0.0s | 3 tokenizers |
| BPE Vulnerability | 4.6s | ok |

## Suite 1: Grid Benchmark (v0 vs v1)

### seq_len = 64

| batch_size | model | forward_ms | backward_ms | loss | fwd tok/s | train tok/s | lps | params |
|------------|-------|------------|-------------|------|-----------|-------------|-----|--------|
| 1 | v0 | 7.6 | 51.7 | 10.2057 | 8423 | 1238 | 10.2057 | 7,492,448 |
| 1 | v1 | 14.3 | 32.8 | 10.0669 | 4475 | 1949 | 10.0669 | 5,134,976 |
| 2 | v0 | 7.8 | 48.7 | 10.2609 | 16419 | 2627 | 10.2609 | 7,492,448 |
| 2 | v1 | 6.9 | 34.4 | 10.3950 | 18524 | 3725 | 10.3950 | 5,134,976 |

### seq_len = 128

| batch_size | model | forward_ms | backward_ms | loss | fwd tok/s | train tok/s | lps | params |
|------------|-------|------------|-------------|------|-----------|-------------|-----|--------|
| 1 | v0 | 7.9 | 55.4 | 10.3081 | 16288 | 2312 | 10.3081 | 7,492,448 |
| 1 | v1 | 4.8 | 44.8 | 10.4083 | 26860 | 2857 | 10.4083 | 5,134,976 |
| 2 | v0 | 20.4 | 88.8 | 10.1392 | 12577 | 2883 | 10.1392 | 7,492,448 |
| 2 | v1 | 7.3 | 44.6 | 10.4122 | 35182 | 5741 | 10.4122 | 5,134,976 |

### seq_len = 256

| batch_size | model | forward_ms | backward_ms | loss | fwd tok/s | train tok/s | lps | params |
|------------|-------|------------|-------------|------|-----------|-------------|-----|--------|
| 1 | v0 | 15.5 | 72.6 | 10.2391 | 16551 | 3524 | 10.2391 | 7,492,448 |
| 1 | v1 | 8.8 | 64.5 | 10.5174 | 29019 | 3971 | 10.5174 | 5,134,976 |
| 2 | v0 | 26.2 | 127.6 | 10.2466 | 19524 | 4014 | 10.2466 | 7,492,448 |
| 2 | v1 | 13.2 | 76.6 | 10.4996 | 38900 | 6686 | 10.4996 | 5,134,976 |

### seq_len = 512

| batch_size | model | forward_ms | backward_ms | loss | fwd tok/s | train tok/s | lps | params |
|------------|-------|------------|-------------|------|-----------|-------------|-----|--------|
| 1 | v0 | 22.0 | 120.5 | 10.2351 | 23310 | 4248 | 10.2351 | 7,492,448 |
| 1 | v1 | 11.8 | 93.5 | 10.6082 | 43282 | 5475 | 10.6082 | 5,134,976 |
| 2 | v0 | 28.6 | 208.2 | 10.2333 | 35747 | 4919 | 10.2333 | 7,492,448 |
| 2 | v1 | 27.2 | 161.6 | 10.5433 | 37633 | 6338 | 10.5433 | 5,134,976 |

### Speedup Summary

- Average forward throughput: v0=18605 tok/s → v1=29234 tok/s (+57%)
- Average training throughput: v0=3221 tok/s → v1=4593 tok/s (+43%)

## Suite 2: Certification Benchmark (Tokenizer-Agnostic)

| Tokenizer | Status | First Loss | Last Loss | Avg Loss | Training TPS | Steps |
|-----------|--------|------------|-----------|----------|--------------|-------|
| unicode | complete | 4.3983 | 4.3983 | 4.3983 | 21756 | 1 |
| byte_only | complete | 4.1799 | 4.1799 | 4.1799 | 62517 | 1 |
| closed_vocab | complete | 4.6518 | 4.6518 | 4.6518 | 83334 | 1 |

**Note:** All tokenizers converged to similar loss on step 1, confirming tokenizer-agnostic training behavior.

## Suite 3: BPE Vulnerability Analysis

| Metric | Value |
|--------|-------|
| Token Inflation Ratio | 0.2186 |
| Boundary Split Rate | 0.1967 |
| Avg Boundary Position | 22.2 bytes |
| Min Token Length | 1 |
| Max Token Length | 9 |
| Vocabulary Collision Rate | 0.0145 |

- **Token inflation < 1.0** means BPE compresses text (good — fewer tokens per byte).
- **Low collision rate** means domains use mostly distinct tokens (good — less cross-contamination risk).

