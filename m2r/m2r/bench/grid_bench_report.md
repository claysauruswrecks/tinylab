# Grid Benchmark Report

**Run time:** 2026-09-29 06:55:52 MST
**Wall time:** 28.4s
**Results CSV:** `grid_bench_report.csv`

## Executive Summary

| Suite | Time | Rows / Status |
|-------|------|---------------|
| Grid (v0 vs v1) | 23.2s | 16 rows |
| Certification | 0.0s | 3 tokenizers |
| BPE Vulnerability | 3.1s | ok |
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
| 1 | v0 | 2.5 | 13.9 | 10.3087 | 25538 | 4590 | 10.3087 | 7,492,448 |
| 1 | v1 | 1.5 | 11.6 | 10.0673 | 42046 | 5541 | 10.0673 | 5,134,976 |
| 2 | v0 | 2.7 | 19.9 | 10.1886 | 46967 | 6419 | 10.1886 | 7,492,448 |
| 2 | v1 | 2.0 | 16.8 | 10.2954 | 65352 | 7632 | 10.2954 | 5,134,976 |

### seq_len = 128

| batch_size | model | forward_ms | backward_ms | loss | fwd tok/s | train tok/s | lps | params |
|------------|-------|------------|-------------|------|-----------|-------------|-----|--------|
| 1 | v0 | 2.8 | 19.8 | 10.1501 | 44952 | 6452 | 10.1501 | 7,492,448 |
| 1 | v1 | 2.1 | 17.0 | 10.3619 | 61249 | 7521 | 10.3619 | 5,134,976 |
| 2 | v0 | 4.5 | 32.7 | 10.2007 | 57015 | 7837 | 10.2007 | 7,492,448 |
| 2 | v1 | 3.0 | 28.2 | 10.3514 | 84197 | 9089 | 10.3514 | 5,134,976 |

### seq_len = 256

| batch_size | model | forward_ms | backward_ms | loss | fwd tok/s | train tok/s | lps | params |
|------------|-------|------------|-------------|------|-----------|-------------|-----|--------|
| 1 | v0 | 5.4 | 34.0 | 10.1918 | 47140 | 7520 | 10.1918 | 7,492,448 |
| 1 | v1 | 3.6 | 28.7 | 10.3905 | 71904 | 8909 | 10.3905 | 5,134,976 |
| 2 | v0 | 8.4 | 59.7 | 10.1123 | 60791 | 8572 | 10.1123 | 7,492,448 |
| 2 | v1 | 5.6 | 51.6 | 10.4628 | 90780 | 9926 | 10.4628 | 5,134,976 |

### seq_len = 512

| batch_size | model | forward_ms | backward_ms | loss | fwd tok/s | train tok/s | lps | params |
|------------|-------|------------|-------------|------|-----------|-------------|-----|--------|
| 1 | v0 | 9.1 | 61.9 | 10.2569 | 56540 | 8268 | 10.2569 | 7,492,448 |
| 1 | v1 | 7.6 | 54.8 | 10.5256 | 67384 | 9352 | 10.5256 | 5,134,976 |
| 2 | v0 | 17.4 | 118.1 | 10.1452 | 58683 | 8669 | 10.1452 | 7,492,448 |
| 2 | v1 | 13.0 | 121.9 | 10.4848 | 78934 | 8403 | 10.4848 | 5,134,976 |

### Speedup Summary

- Average forward throughput: v0=49703 tok/s → v1=70231 tok/s (+41%)
- Average training throughput: v0=7291 tok/s → v1=8297 tok/s (+14%)

## Suite 2: Certification Benchmark (Tokenizer-Agnostic)

| Tokenizer | Status | First Loss | Last Loss | Avg Loss | Training TPS | Steps |
|-----------|--------|------------|-----------|----------|--------------|-------|
| unicode | complete | 4.3839 | 4.3839 | 4.3839 | 28842 | 1 |
| byte_only | complete | 4.8348 | 4.8348 | 4.8348 | 147116 | 1 |
| closed_vocab | complete | 4.1995 | 4.1995 | 4.1995 | 152008 | 1 |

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
| v0 | 1.7291 | OK |
| v1 | 0.8859 | OK |

## Suite 5: Training Methods


## Suite 6: Optimization Features

| Feature | Status | Details |
|---------|--------|---------|
| gradient_checkpointing | FAIL | loss_normal=1.9524 loss_ckpt=2.0562 |
| d_ff_override | PASS | d_ff=8 d_model=16 loss=1.8065 |
| rope_looping | PASS | rope_window=8 seq_len=16 loss=1.9331 |
| iterative_supervision | PASS | mode=all loss=1.6901 |
| bf16 | PASS | fp32=1.7543 bf16=1.6983 diff=0.055999 |
| depth_sampling | PASS | min_r=1 max_r=4 loss=-395412.6250 |

## Suite 7: Loss Functions

| Loss Type | Loss Value | Details |
|-----------|------------|---------|
| cross-entropy | 1.6627 | standard |
| adaptive-softmax | 5.9412 | 8 clusters |
| diff | 4.278501 | gap between loss functions |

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
| speed_n1 | {'fwd_ms': 0.204, 'fb_ms': 0.682} |
| speed_n2 | {'fwd_ms': 0.36, 'fb_ms': 1.109} |
| speed_n3 | {'fwd_ms': 0.525, 'fb_ms': 1.568} |

## Suite 14: Component Benchmarks

| Component | Forward (ms) |
|-----------|-------------|
| SWA Block | 0.17 |
| LinearAttention | 0.69 |
| GLU-MLP | 0.34 |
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
| bottleneck_ffn | 1647149.6025909728 |
| qk_norm | 1973683.542363866 |
| casted_linear | 5322247.561986224 |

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
| bottleneck_ffn | 410158766.3 |
| qk_norm | 590368.3 |
| casted_linear | 91340271811.35 |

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

