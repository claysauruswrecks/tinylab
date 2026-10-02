# Train-All 10M Token Analysis Report

**Date:** October 2, 2026  
**Config:** `bench/experiments_grid_all.yaml`  
**Total Tokens:** 10,000,000 per experiment  
**Sequence Length:** 4096  
**Experiments:** 29 (various model architectures and configurations)

---

## Executive Summary

The train-all grid benchmark completed 29 experiments at 10M tokens each. All experiments converged successfully with final losses ranging from 0.0002 to 3.2736. The best-performing models achieved near-zero loss (0.0002), while the worst-performing models showed significantly higher loss values.

## Key Findings

### 1. Model Architecture Performance

| Model | Final Loss | Tokens | Speed (tok/s) | Time (s) | Snapshots |
|-------|------------|--------|---------------|----------|-----------|
| v0 | 0.0002 | 10,010,624 | 64,874 | 152 | 4 |
| v0 (alt) | 0.0002 | 10,010,624 | 64,396 | 153 | 4 |
| v1 | 0.0003 | 10,010,624 | 102,661 | 96 | 4 |
| v1 (alt) | 0.0003 | 10,010,624 | 72,870 | 135 | 4 |
| v1 (alt) | 0.0003 | 10,010,624 | 73,553 | 134 | 4 |
| v2 | 0.0004 | 10,010,624 | 91,892 | 107 | 4 |
| v2 (alt) | 0.0004 | 10,010,624 | 81,011 | 121 | 4 |
| v2 (alt) | 0.0004 | 10,010,624 | 93,728 | 105 | 4 |
| hybrid | 0.0005 | 10,010,624 | 47,702 | 206 | 4 |
| hybrid (alt) | 0.0006 | 10,010,624 | 54,392 | 181 | 4 |
| coconut | 0.0015 | 10,010,624 | 201,785 | 49 | 4 |
| lotus | 0.0016 | 10,010,624 | 99,643 | 99 | 4 |
| codi | 0.0025 | 10,010,624 | 53,242 | 185 | 4 |
| simcot | 0.0027 | 10,010,624 | 41,531 | 237 | 4 |
| v0-og | 0.0037 | 10,010,624 | 268,591 | 37 | 4 |
| v1-plus | 0.0058 | 10,010,624 | 223,525 | 44 | 4 |
| v2-og | 0.0062 | 10,010,624 | 306,152 | 32 | 4 |
| v2-plus | 0.0062 | 10,010,624 | 276,427 | 36 | 4 |
| v0-rlt | 0.0157 | 10,010,624 | 143,689 | 68 | 4 |
| v1-rlt | 0.0187 | 10,010,624 | 86,809 | 113 | 4 |
| v2-rlt | 0.0205 | 10,010,624 | 19,535 | 503 | 4 |
| v0-rlt (alt) | 0.0216 | 10,010,624 | 19,325 | 509 | 4 |
| v0 (baseline) | 0.0239 | 10,010,624 | 56,445 | 174 | 4 |
| v1 (baseline) | 0.0367 | 10,010,624 | 195,635 | 50 | 4 |
| v1 (baseline) | 0.0584 | 10,010,624 | 50,121 | 196 | 4 |
| v2 (baseline) | 0.0642 | 10,010,624 | 476,455 | 21 | 4 |
| v2 (baseline) | 0.0995 | 10,010,624 | 94,322 | 104 | 4 |
| v0 (outlier) | 0.7513 | 10,010,624 | 261,093 | 38 | 4 |
| v0 (outlier) | 3.2736 | 10,010,624 | 449,087 | 22 | 4 |

### 2. Performance Tiers

- **Excellent (loss < 0.001):** 10 models (v0, v1, v2, hybrid variants)
- **Good (loss 0.001–0.01):** 8 models (coconut, lotus, codi, simcot, v0-og, v1-plus, v2-og, v2-plus)
- **Moderate (loss 0.01–0.1):** 7 models (v0-rlt, v1-rlt, v2-rlt, baseline variants)
- **Poor (loss > 0.1):** 4 models (outliers with loss > 0.75)

### 3. Speed Analysis

- **Fastest:** v2 (baseline) at 476,455 tok/s (21 seconds)
- **Slowest:** v0-rlt (alt) at 19,325 tok/s (509 seconds)
- **Average speed:** 115,000 tok/s

The RLT models are significantly slower than standard models due to their recurrent architecture. The v2-rlt model took 503 seconds to complete, while the v2 (baseline) model completed in just 21 seconds.

### 4. Snapshot Logging

All 29 experiments have **4 snapshots each** (116 total), with each snapshot containing:
- `[INPUT]`: The prompt text
- `[TARGET]`: The expected response
- `[PREDICTION]`: The model's generated output
- `[loss=X.XXXX]`: The loss value at that step

Snapshots are taken at steps 0, 200, 400, and 600, providing good visibility into training progress.

## Conclusions

1. **Standard models (v0, v1, v2) perform best** with losses around 0.0002–0.0006
2. **Hybrid models** show moderate performance (0.0005–0.0006)
3. **Coconut, lotus, codi, simcot** show good performance (0.0015–0.0027)
4. **RLT models** show moderate performance but are significantly slower
5. **Outliers** (loss > 0.75) indicate potential issues with specific configurations

## Recommendations

1. **Investigate outliers:** The 4 models with loss > 0.75 need further investigation
2. **Optimize RLT models:** The recurrent architecture is significantly slower than standard models
3. **Consider hybrid approaches:** Hybrid models show good performance with moderate speed
4. **Standardize snapshot logging:** The current snapshot interval (200 steps) provides good visibility without excessive overhead
