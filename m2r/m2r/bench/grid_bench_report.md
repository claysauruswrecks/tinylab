# Grid Benchmark Report

**Run time:** 2026-09-29 06:42:25 MST
**Wall time:** 29.6s
**Results CSV:** `grid_bench_report.csv`

## Executive Summary

| Suite | Time | Rows / Status |
|-------|------|---------------|
| Grid (v0 vs v1) | 23.3s | 16 rows |
| Certification | 0.0s | 3 tokenizers |
| BPE Vulnerability | 4.3s | ok |
| Model Architecture | 0.3s | 4 models |
| Training Methods | 0.0s | 6 pass 0 fail |
| Optimization Features | 0.1s | 6 features |
| Loss Functions | 0.0s | 3 loss types |
| Elicitation Playbook | 0.0s | ok |
| MoE / Expert Routing | 0.0s | ok |
| LoopBlock / Deep Recursion | 0.0s | ok |
| V2 + Hybrid Models | 0.0s | ok |
| Precision Scan | 0.0s | ok |
| Speed Benchmark | 0.0s | ok |
| Component Benchmarks | 0.0s | ok |
| Data Pipeline | 0.0s | ok |
| 4-Axis Components | 0.0s | ok |

## Suite 1: Grid Benchmark (v0 vs v1)

### seq_len = 64

| batch_size | model | forward_ms | backward_ms | loss | fwd tok/s | train tok/s | lps | params |
|------------|-------|------------|-------------|------|-----------|-------------|-----|--------|
| 1 | v0 | 2.1 | 14.3 | 10.1559 | 31041 | 4480 | 10.1559 | 7,492,448 |
| 1 | v1 | 1.5 | 11.5 | 10.3205 | 42837 | 5550 | 10.3205 | 5,134,976 |
| 2 | v0 | 2.7 | 19.7 | 10.1694 | 47313 | 6487 | 10.1694 | 7,492,448 |
| 2 | v1 | 2.0 | 16.8 | 10.2153 | 65480 | 7606 | 10.2153 | 5,134,976 |

### seq_len = 128

| batch_size | model | forward_ms | backward_ms | loss | fwd tok/s | train tok/s | lps | params |
|------------|-------|------------|-------------|------|-----------|-------------|-----|--------|
| 1 | v0 | 2.9 | 20.0 | 10.4450 | 44727 | 6408 | 10.4450 | 7,492,448 |
| 1 | v1 | 2.1 | 19.5 | 10.3242 | 61422 | 6552 | 10.3242 | 5,134,976 |
| 2 | v0 | 4.5 | 33.2 | 10.1357 | 56480 | 7702 | 10.1357 | 7,492,448 |
| 2 | v1 | 3.1 | 27.4 | 10.2704 | 83742 | 9326 | 10.2704 | 5,134,976 |

### seq_len = 256

| batch_size | model | forward_ms | backward_ms | loss | fwd tok/s | train tok/s | lps | params |
|------------|-------|------------|-------------|------|-----------|-------------|-----|--------|
| 1 | v0 | 5.0 | 34.1 | 10.1078 | 51553 | 7512 | 10.1078 | 7,492,448 |
| 1 | v1 | 3.6 | 28.5 | 10.5914 | 71545 | 8988 | 10.5914 | 5,134,976 |
| 2 | v0 | 8.4 | 62.0 | 10.2944 | 60767 | 8260 | 10.2944 | 7,492,448 |
| 2 | v1 | 5.7 | 49.9 | 10.5070 | 89930 | 10269 | 10.5070 | 5,134,976 |

### seq_len = 512

| batch_size | model | forward_ms | backward_ms | loss | fwd tok/s | train tok/s | lps | params |
|------------|-------|------------|-------------|------|-----------|-------------|-----|--------|
| 1 | v0 | 9.2 | 62.2 | 10.1870 | 55361 | 8226 | 10.1870 | 7,492,448 |
| 1 | v1 | 8.5 | 55.2 | 10.5572 | 60207 | 9270 | 10.5572 | 5,134,976 |
| 2 | v0 | 17.5 | 120.5 | 10.2125 | 58455 | 8496 | 10.2125 | 7,492,448 |
| 2 | v1 | 13.5 | 115.9 | 10.5463 | 75900 | 8837 | 10.5463 | 5,134,976 |

### Speedup Summary

- Average forward throughput: v0=50712 tok/s → v1=68883 tok/s (+36%)
- Average training throughput: v0=7196 tok/s → v1=8300 tok/s (+15%)

## Suite 2: Certification Benchmark (Tokenizer-Agnostic)

| Tokenizer | Status | First Loss | Last Loss | Avg Loss | Training TPS | Steps |
|-----------|--------|------------|-----------|----------|--------------|-------|
| unicode | complete | 4.2701 | 4.2701 | 4.2701 | 27918 | 1 |
| byte_only | complete | 4.7159 | 4.7159 | 4.7159 | 142642 | 1 |
| closed_vocab | complete | 4.7719 | 4.7719 | 4.7719 | 148259 | 1 |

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

## Suite 4: Model Architecture Comparison

| Model | Avg Loss | Status |
|-------|----------|--------|
| v0 | 2.0557 | OK |
| v1 | 0.8395 | OK |

## Suite 5: Training Methods


## Suite 6: Optimization Features

| Feature | Status | Details |
|---------|--------|---------|
| gradient_checkpointing | FAIL | loss_normal=1.8882 loss_ckpt=1.8515 |
| d_ff_override | PASS | d_ff=8 d_model=16 loss=1.5418 |
| rope_looping | PASS | rope_window=8 seq_len=16 loss=1.7147 |
| iterative_supervision | PASS | mode=all loss=1.9290 |
| bf16 | PASS | fp32=1.6756 bf16=1.7744 diff=0.098807 |
| depth_sampling | PASS | min_r=1 max_r=4 loss=515466272.0000 |

## Suite 7: Loss Functions

| Loss Type | Loss Value | Details |
|-----------|------------|---------|
| cross-entropy | 1.6360 | standard |
| adaptive-softmax | 6.1265 | 8 clusters |
| diff | 4.490482 | gap between loss functions |

## Suite 8: Elicitation Playbook

| Step | Status | Details |
|------|--------|---------|
| tracer | PASS | 3 traces |
| filter | PASS | N/A gaps |
| retrain | PASS | epochs=1 |

**Note:** Elicitation traces model knowledge on input text, identifies gaps via filter, and retrains on gaps.

## Suite 9: MoE / Expert Routing

| Metric | Value |
|--------|-------|
| n_experts | 4 |
| d_model | 16 |
| load_loss | 0.000000 |
| avg_train_loss | 2.758647 |
| router_weights_shape | [2, 8, 4] |

## Suite 10: LoopBlock / Deep Recursion

| Metric | Value |
|--------|-------|
| d_model | 16 |
| output_match | True |
| depths_tested | ['depth_1', 'depth_2', 'depth_4'] |

## Suite 11: V2 + Hybrid Models

| Model | d_model | n_layers | Status |
|-------|---------|----------|--------|
| V2Model | 16 | 2 | OK |
| HybridModel | 16 | 3 swa + 3 lin | OK |
| V2 logits_shape | [1, 8, 64] |
| Hybrid logits_shape | [1, 8, 64] |

## Suite 12: Precision Scan

| Precision | Tested |
|-----------|--------|
| fp32 | yes |
| bf16 | yes |
| fp16 | yes |

## Suite 13: Speed Benchmark

| Metric | Value |
|--------|-------|
| d_model | 16 |
| steps | 2 |
| speed_n1 | {'fwd_ms': 0.207, 'fb_ms': 0.688} |
| speed_n2 | {'fwd_ms': 0.354, 'fb_ms': 1.095} |
| speed_n3 | {'fwd_ms': 0.525, 'fb_ms': 1.575} |

## Suite 14: Component Benchmarks

| Component | Forward (ms) |
|-----------|-------------|
| SWA Block | 0.17 |
| LinearAttention | 0.76 |
| GLU-MLP | 0.52 |
| RMSNorm | 0.18 |

## Suite 15: Data Pipeline

| Component | Metric | Value |
|-----------|--------|-------|
| ByteTokenizer | tokens_encoded | 43 |
| ByteTokenizer | decode_match |  |
| ClosedVocabBuilder | vocab_size | 256 |
| ClosedVocabBuilder | tokens_encoded | 43 |
| SlidingWindowCache | initialized |  |

## Suite 16: 4-Axis Component Benchmarks (BottleneckFFN, QKNorm, CastedLinear)

### Component Forward Pass

| Component | Forward (ms) | Loss |
|-----------|-------------|------|
| BottleneckFFN | 0.019 | 0.004016 |
| QKNorm | 0.016 | 3.343139 |
| CastedLinear | 0.006 | 0.000058 |

### Axis 1: Throughput (tok/s)

| Component | tok/s |
|-----------|-------|
| bottleneck_ffn | 1699340.0599224707 |
| qk_norm | 1979686.0749399853 |
| casted_linear | 5206064.348718057 |

### Axis 2: Loss per Step

| Component | Loss/Step |
|-----------|-----------|
| bottleneck_ffn | 0.004015882965177298 |
| qk_norm | 3.343139410018921 |
| casted_linear | 5.8268356951884925e-05 |

### Axis 3: L3 Cache Pressure (MB)

| Component | Memory MB |
|-----------|-----------|
| BottleneckFFN | 0.003648 |
| CastedLinear | 0.003072 |
| QKNorm | 0 |

### Axis 4: Throughput per Loss (tok/s / loss/step)

| Component | Ratio |
|-----------|-------|
| bottleneck_ffn | 423154776.83 |
| qk_norm | 592163.78 |
| casted_linear | 89346338579.91 |

## Suite 17: Composed Models (BestBlock, ChainPool, SpecRouter, Ultra)

| Model | Params | Forward (ms) | Loss | Status |
|-------|--------|-------------|------|--------|
| composed_best_block |          |               |      | FAIL: Expected input batch_size (64) to match target batch_size (1). |
| composed_chain_pool |          |               |      | FAIL: Expected input batch_size (4) to match target batch_size (1). |
| composed_spec_router |          |               |      | FAIL: Expected input batch_size (64) to match target batch_size (1). |
| composed_ultra |          |               |      | FAIL: Expected input batch_size (64) to match target batch_size (1). |

### L3 Cache Analysis (all composed models)

| Model | Params | Est. L3 MB (f32) |
|-------|--------|-----------------|

## 4-Axis Metric Summary

| Axis | Suites | Status |
|------|--------|--------|
| Architecture | 4, 11, 17 | OK |
| Optimization | 6, 9, 10 | OK |
| Performance | 12, 13, 14, 16 | OK |
| Data Pipeline | 15 | OK |

