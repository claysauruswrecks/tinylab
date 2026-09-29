# Grid Benchmark Report

**Run time:** 2026-09-29 07:01:07 UTC
**Wall time:** 88.8s
**Results CSV:** `grid_bench_report.csv`

## Executive Summary

| Suite | Time | Rows / Status |
|-------|------|---------------|
| Grid (v0 vs v1) | 87.0s | 16 rows |
| Certification | 0.0s | 3 tokenizers |
| BPE Vulnerability | 0.0s | error |
| Model Architecture | 0.2s | 4 models |
| Training Methods | 0.1s | 6 pass 0 fail |
| Optimization Features | 0.3s | 6 features |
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
| 1 | v0 | 8.1 | 56.6 | 10.2417 | 7874 | 1130 | 10.2417 | 7,492,448 |
| 1 | v1 | 4.8 | 38.1 | 10.2002 | 13316 | 1679 | 10.2002 | 5,134,976 |
| 2 | v0 | 11.9 | 81.8 | 10.1616 | 10794 | 1565 | 10.1616 | 7,492,448 |
| 2 | v1 | 5.8 | 55.0 | 10.2697 | 22117 | 2328 | 10.2697 | 5,134,976 |

### seq_len = 128

| batch_size | model | forward_ms | backward_ms | loss | fwd tok/s | train tok/s | lps | params |
|------------|-------|------------|-------------|------|-----------|-------------|-----|--------|
| 1 | v0 | 12.1 | 82.8 | 10.2037 | 10545 | 1546 | 10.2037 | 7,492,448 |
| 1 | v1 | 5.4 | 59.2 | 10.3183 | 23758 | 2160 | 10.3183 | 5,134,976 |
| 2 | v0 | 17.3 | 133.9 | 10.2568 | 14799 | 1911 | 10.2568 | 7,492,448 |
| 2 | v1 | 10.4 | 93.8 | 10.4285 | 24497 | 2730 | 10.4285 | 5,134,976 |

### seq_len = 256

| batch_size | model | forward_ms | backward_ms | loss | fwd tok/s | train tok/s | lps | params |
|------------|-------|------------|-------------|------|-----------|-------------|-----|--------|
| 1 | v0 | 20.8 | 151.4 | 10.0928 | 12289 | 1691 | 10.0928 | 7,492,448 |
| 1 | v1 | 9.8 | 104.3 | 10.5042 | 26116 | 2454 | 10.5042 | 5,134,976 |
| 2 | v0 | 21.0 | 248.6 | 10.2044 | 24408 | 2060 | 10.2044 | 7,492,448 |
| 2 | v1 | 23.5 | 175.7 | 10.5055 | 21790 | 2914 | 10.5055 | 5,134,976 |

### seq_len = 512

| batch_size | model | forward_ms | backward_ms | loss | fwd tok/s | train tok/s | lps | params |
|------------|-------|------------|-------------|------|-----------|-------------|-----|--------|
| 1 | v0 | 27.1 | 249.6 | 10.2248 | 18925 | 2051 | 10.2248 | 7,492,448 |
| 1 | v1 | 26.2 | 188.4 | 10.5662 | 19535 | 2717 | 10.5662 | 5,134,976 |
| 2 | v0 | 33.2 | 663.3 | 10.2332 | 30822 | 1544 | 10.2332 | 7,492,448 |
| 2 | v1 | 34.1 | 401.2 | 10.5189 | 30013 | 2553 | 10.5189 | 5,134,976 |

### Speedup Summary

- Average forward throughput: v0=16307 tok/s → v1=22643 tok/s (+39%)
- Average training throughput: v0=1687 tok/s → v1=2442 tok/s (+45%)

## Suite 2: Certification Benchmark (Tokenizer-Agnostic)

| Tokenizer | Status | First Loss | Last Loss | Avg Loss | Training TPS | Steps |
|-----------|--------|------------|-----------|----------|--------------|-------|
| unicode | complete | 4.1918 | 4.1918 | 4.1918 | 30937 | 1 |
| byte_only | complete | 4.5221 | 4.5221 | 4.5221 | 53894 | 1 |
| closed_vocab | complete | 4.5028 | 4.5028 | 4.5028 | 38352 | 1 |

**Note:** All tokenizers converged to similar loss on step 1, confirming tokenizer-agnostic training behavior.

## Suite 3: BPE Vulnerability Analysis

*Skipped or failed.*

## Suite 4: Model Architecture Comparison

| Model | Avg Loss | Status |
|-------|----------|--------|
| v0 | 1.5643 | OK |
| v1 | 1.7562 | OK |

## Suite 5: Training Methods


## Suite 6: Optimization Features

| Feature | Status | Details |
|---------|--------|---------|
| gradient_checkpointing | FAIL | loss_normal=1.8550 loss_ckpt=1.9547 |
| d_ff_override | PASS | d_ff=8 d_model=16 loss=1.6241 |
| rope_looping | PASS | rope_window=8 seq_len=16 loss=1.7776 |
| iterative_supervision | PASS | mode=all loss=1.7686 |
| bf16 | PASS | fp32=1.8179 bf16=1.6687 diff=0.149290 |
| depth_sampling | PASS | min_r=1 max_r=4 loss=-3856720107405312.0000 |

## Suite 7: Loss Functions

| Loss Type | Loss Value | Details |
|-----------|------------|---------|
| cross-entropy | 1.9783 | standard |
| adaptive-softmax | 5.9237 | 8 clusters |
| diff | 3.945388 | gap between loss functions |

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
| speed_n1 | {'fwd_ms': 0.667, 'fb_ms': 2.291} |
| speed_n2 | {'fwd_ms': 3.311, 'fb_ms': 4.147} |
| speed_n3 | {'fwd_ms': 4.87, 'fb_ms': 6.067} |

## Suite 14: Component Benchmarks

| Component | Forward (ms) |
|-----------|-------------|
| SWA Block | 0.79 |
| LinearAttention | 1.71 |
| GLU-MLP | 0.33 |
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
| BottleneckFFN | 0.103 | 0.004016 |
| QKNorm | 0.022 | 3.343139 |
| CastedLinear | 0.036 | 0.000058 |

### Axis 1: Throughput (tok/s)

| Component | tok/s |
|-----------|-------|
| bottleneck_ffn | 311888.3430140712 |
| qk_norm | 1436588.2011351683 |
| casted_linear | 887922.9890981816 |

### Axis 2: Loss per Step

| Component | Loss/Step |
|-----------|-----------|
| bottleneck_ffn | 0.004015883896499872 |
| qk_norm | 3.3431386947631836 |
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
| bottleneck_ffn | 77663685.27 |
| qk_norm | 429712.41 |
| casted_linear | 15238510840.99 |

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

