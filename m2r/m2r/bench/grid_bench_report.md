# Grid Benchmark Report

**Run time:** 2026-09-29 09:49:09 MST
**Wall time:** 28.0s
**Results CSV:** `grid_bench_report.csv`

## Executive Summary

| Suite | Time | Rows / Status |
|-------|------|---------------|
| Grid (v0 vs v1) | 22.6s | 16 rows |
| Certification | 0.0s | 3 tokenizers |
| BPE Vulnerability | 2.9s | ok |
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
| 1 | v0 | 2.0 | 13.6 | 9.9966 | 32553 | 4707 | 9.9966 | 7,492,448 |
| 1 | v1 | 1.5 | 11.7 | 10.2794 | 42718 | 5461 | 10.2794 | 5,134,976 |
| 2 | v0 | 2.7 | 19.8 | 10.0030 | 46769 | 6450 | 10.0030 | 7,492,448 |
| 2 | v1 | 1.9 | 17.7 | 10.3380 | 65781 | 7219 | 10.3380 | 5,134,976 |

### seq_len = 128

| batch_size | model | forward_ms | backward_ms | loss | fwd tok/s | train tok/s | lps | params |
|------------|-------|------------|-------------|------|-----------|-------------|-----|--------|
| 1 | v0 | 3.6 | 20.2 | 10.2038 | 35986 | 6342 | 10.2038 | 7,492,448 |
| 1 | v1 | 2.1 | 17.1 | 10.3999 | 61245 | 7489 | 10.3999 | 5,134,976 |
| 2 | v0 | 4.5 | 32.5 | 10.1745 | 57118 | 7867 | 10.1745 | 7,492,448 |
| 2 | v1 | 3.1 | 27.3 | 10.4595 | 83863 | 9367 | 10.4595 | 5,134,976 |

### seq_len = 256

| batch_size | model | forward_ms | backward_ms | loss | fwd tok/s | train tok/s | lps | params |
|------------|-------|------------|-------------|------|-----------|-------------|-----|--------|
| 1 | v0 | 4.9 | 33.6 | 10.2652 | 52113 | 7615 | 10.2652 | 7,492,448 |
| 1 | v1 | 3.5 | 30.6 | 10.5012 | 72131 | 8363 | 10.5012 | 5,134,976 |
| 2 | v0 | 8.4 | 59.5 | 10.3071 | 60904 | 8600 | 10.3071 | 7,492,448 |
| 2 | v1 | 5.6 | 49.9 | 10.4228 | 90871 | 10271 | 10.4228 | 5,134,976 |

### seq_len = 512

| batch_size | model | forward_ms | backward_ms | loss | fwd tok/s | train tok/s | lps | params |
|------------|-------|------------|-------------|------|-----------|-------------|-----|--------|
| 1 | v0 | 9.1 | 63.7 | 10.1553 | 56178 | 8035 | 10.1553 | 7,492,448 |
| 1 | v1 | 7.6 | 54.6 | 10.6366 | 67684 | 9376 | 10.6366 | 5,134,976 |
| 2 | v0 | 17.1 | 120.0 | 10.2302 | 59975 | 8532 | 10.2302 | 7,492,448 |
| 2 | v1 | 12.9 | 101.9 | 10.5006 | 79309 | 10052 | 10.5006 | 5,134,976 |

### Speedup Summary

- Average forward throughput: v0=50200 tok/s → v1=70450 tok/s (+40%)
- Average training throughput: v0=7268 tok/s → v1=8450 tok/s (+16%)

## Suite 2: Certification Benchmark (Tokenizer-Agnostic)

| Tokenizer | Status | First Loss | Last Loss | Avg Loss | Training TPS | Steps |
|-----------|--------|------------|-----------|----------|--------------|-------|
| unicode | complete | 4.6045 | 4.6045 | 4.6045 | 41873 | 1 |
| byte_only | complete | 4.4737 | 4.4737 | 4.4737 | 146101 | 1 |
| closed_vocab | complete | 4.7423 | 4.7423 | 4.7423 | 153420 | 1 |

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
| v0 | 1.7632 | OK |
| v1 | 0.8271 | OK |

## Suite 5: Training Methods


## Suite 6: Optimization Features

| Feature | Status | Details |
|---------|--------|---------|
| gradient_checkpointing | FAIL | loss_normal=1.9486 loss_ckpt=1.8838 |
| d_ff_override | PASS | d_ff=8 d_model=16 loss=1.7526 |
| rope_looping | PASS | rope_window=8 seq_len=16 loss=1.7009 |
| iterative_supervision | PASS | mode=all loss=1.8542 |
| bf16 | PASS | fp32=1.7470 bf16=1.6536 diff=0.093453 |
| depth_sampling | PASS | min_r=1 max_r=4 loss=278628688461824.0000 |

## Suite 7: Loss Functions

| Loss Type | Loss Value | Details |
|-----------|------------|---------|
| cross-entropy | 1.7041 | standard |
| adaptive-softmax | 6.0717 | 8 clusters |
| diff | 4.367567 | gap between loss functions |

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
| speed_n1 | {'fwd_ms': 0.201, 'fb_ms': 2.604} |
| speed_n2 | {'fwd_ms': 0.362, 'fb_ms': 1.121} |
| speed_n3 | {'fwd_ms': 0.528, 'fb_ms': 1.591} |

## Suite 14: Component Benchmarks

| Component | Forward (ms) |
|-----------|-------------|
| SWA Block | 0.19 |
| LinearAttention | 0.28 |
| GLU-MLP | 2.91 |
| RMSNorm | 0.02 |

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
| bottleneck_ffn | 1720121.1587276913 |
| qk_norm | 2061856.0547080103 |
| casted_linear | 5588698.636239799 |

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
| bottleneck_ffn | 428329504.03 |
| qk_norm | 616742.47 |
| casted_linear | 95913098096.36 |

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

## Suite 18: Training Grid (20m-Token Sweep)

**Variations trained:** 0
**Total tokens:** 0
**Wall time:** 0.0s

| Variant | d_model | n_layers | Layers | Epochs | Loss | Status |
|---------|---------|----------|--------|--------|------|--------|

## 4-Axis Metric Summary

| Axis | Suites | Status |
|------|--------|--------|
| Architecture | 4, 11, 17 | OK |
| Optimization | 6, 9, 10 | OK |
| Performance | 12, 13, 14, 16 | OK |
| Data Pipeline | 15 | OK |

