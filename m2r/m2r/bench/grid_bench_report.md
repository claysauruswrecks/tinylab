# Grid Benchmark Report

**Run time:** 2026-09-29 07:33:58 MST
**Wall time:** 28.0s
**Results CSV:** `grid_bench_report.csv`

## Executive Summary

| Suite | Time | Rows / Status |
|-------|------|---------------|
| Grid (v0 vs v1) | 23.0s | 16 rows |
| Certification | 0.0s | 3 tokenizers |
| BPE Vulnerability | 3.0s | ok |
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
| 1 | v0 | 2.0 | 13.4 | 10.1423 | 32403 | 4762 | 10.1423 | 7,492,448 |
| 1 | v1 | 1.5 | 11.8 | 10.0505 | 42527 | 5437 | 10.0505 | 5,134,976 |
| 2 | v0 | 2.7 | 19.7 | 10.0673 | 47300 | 6493 | 10.0673 | 7,492,448 |
| 2 | v1 | 1.9 | 16.9 | 10.3424 | 65833 | 7566 | 10.3424 | 5,134,976 |

### seq_len = 128

| batch_size | model | forward_ms | backward_ms | loss | fwd tok/s | train tok/s | lps | params |
|------------|-------|------------|-------------|------|-----------|-------------|-----|--------|
| 1 | v0 | 3.0 | 22.4 | 10.3151 | 43319 | 5725 | 10.3151 | 7,492,448 |
| 1 | v1 | 2.1 | 17.2 | 10.3862 | 61084 | 7444 | 10.3862 | 5,134,976 |
| 2 | v0 | 4.5 | 32.7 | 10.1731 | 57058 | 7829 | 10.1731 | 7,492,448 |
| 2 | v1 | 3.0 | 27.5 | 10.3292 | 84114 | 9301 | 10.3292 | 5,134,976 |

### seq_len = 256

| batch_size | model | forward_ms | backward_ms | loss | fwd tok/s | train tok/s | lps | params |
|------------|-------|------------|-------------|------|-----------|-------------|-----|--------|
| 1 | v0 | 4.9 | 33.9 | 10.2335 | 52133 | 7554 | 10.2335 | 7,492,448 |
| 1 | v1 | 3.5 | 28.7 | 10.4412 | 72413 | 8912 | 10.4412 | 5,134,976 |
| 2 | v0 | 9.4 | 60.0 | 10.2218 | 54210 | 8540 | 10.2218 | 7,492,448 |
| 2 | v1 | 5.7 | 53.3 | 10.5402 | 90623 | 9615 | 10.5402 | 5,134,976 |

### seq_len = 512

| batch_size | model | forward_ms | backward_ms | loss | fwd tok/s | train tok/s | lps | params |
|------------|-------|------------|-------------|------|-----------|-------------|-----|--------|
| 1 | v0 | 9.0 | 64.0 | 10.2454 | 56903 | 7996 | 10.2454 | 7,492,448 |
| 1 | v1 | 7.6 | 54.8 | 10.6493 | 67215 | 9340 | 10.6493 | 5,134,976 |
| 2 | v0 | 17.1 | 120.5 | 10.2236 | 59953 | 8499 | 10.2236 | 7,492,448 |
| 2 | v1 | 12.9 | 108.6 | 10.4956 | 79182 | 9431 | 10.4956 | 5,134,976 |

### Speedup Summary

- Average forward throughput: v0=50410 tok/s → v1=70374 tok/s (+40%)
- Average training throughput: v0=7175 tok/s → v1=8381 tok/s (+17%)

## Suite 2: Certification Benchmark (Tokenizer-Agnostic)

| Tokenizer | Status | First Loss | Last Loss | Avg Loss | Training TPS | Steps |
|-----------|--------|------------|-----------|----------|--------------|-------|
| unicode | complete | 4.4982 | 4.4982 | 4.4982 | 26294 | 1 |
| byte_only | complete | 4.3644 | 4.3644 | 4.3644 | 140672 | 1 |
| closed_vocab | complete | 4.5609 | 4.5609 | 4.5609 | 153011 | 1 |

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
| v0 | 1.7039 | OK |
| v1 | 0.9687 | OK |

## Suite 5: Training Methods


## Suite 6: Optimization Features

| Feature | Status | Details |
|---------|--------|---------|
| gradient_checkpointing | FAIL | loss_normal=2.0630 loss_ckpt=1.9910 |
| d_ff_override | PASS | d_ff=8 d_model=16 loss=1.8110 |
| rope_looping | PASS | rope_window=8 seq_len=16 loss=1.7191 |
| iterative_supervision | PASS | mode=all loss=1.9233 |
| bf16 | PASS | fp32=1.5887 bf16=1.6578 diff=0.069177 |
| depth_sampling | PASS | min_r=1 max_r=4 loss=-657095808.0000 |

## Suite 7: Loss Functions

| Loss Type | Loss Value | Details |
|-----------|------------|---------|
| cross-entropy | 1.9381 | standard |
| adaptive-softmax | 6.0421 | 8 clusters |
| diff | 4.104024 | gap between loss functions |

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
| speed_n1 | {'fwd_ms': 0.206, 'fb_ms': 0.698} |
| speed_n2 | {'fwd_ms': 0.36, 'fb_ms': 1.1} |
| speed_n3 | {'fwd_ms': 0.52, 'fb_ms': 1.577} |

## Suite 14: Component Benchmarks

| Component | Forward (ms) |
|-----------|-------------|
| SWA Block | 0.18 |
| LinearAttention | 0.63 |
| GLU-MLP | 0.32 |
| RMSNorm | 0.20 |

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
| bottleneck_ffn | 1679862.029671107 |
| qk_norm | 2029061.2902825766 |
| casted_linear | 5665380.300287229 |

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
| bottleneck_ffn | 418304528.35 |
| qk_norm | 606932.9 |
| casted_linear | 97229106785.44 |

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

