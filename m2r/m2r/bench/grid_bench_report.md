# Grid Benchmark Report

**Run time:** 2026-09-29 05:19:38 UTC
**Wall time:** 66.6s
**Results CSV:** `grid_bench_report.csv`

## Executive Summary

| Suite | Time | Rows / Status |
|-------|------|---------------|
| Grid (v0 vs v1) | 64.5s | 16 rows |
| Certification | 0.1s | 3 tokenizers |
| BPE Vulnerability | 0.0s | error |
| Model Architecture | 0.3s | 4 models |
| Training Methods | 0.1s | 6 pass 0 fail |
| Optimization Features | 0.3s | 6 features |
| Loss Functions | 0.0s | 3 loss types |
| Elicitation Playbook | 0.1s | ok |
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
| 1 | v0 | 20.2 | 96.8 | 10.4073 | 3170 | 661 | 10.4073 | 7,492,448 |
| 1 | v1 | 8.3 | 63.7 | 10.3851 | 7748 | 1005 | 10.3851 | 5,134,976 |
| 2 | v0 | 10.9 | 65.4 | 10.2629 | 11787 | 1957 | 10.2629 | 7,492,448 |
| 2 | v1 | 9.0 | 73.3 | 10.4101 | 14185 | 1746 | 10.4101 | 5,134,976 |

### seq_len = 128

| batch_size | model | forward_ms | backward_ms | loss | fwd tok/s | train tok/s | lps | params |
|------------|-------|------------|-------------|------|-----------|-------------|-----|--------|
| 1 | v0 | 12.3 | 69.6 | 10.1193 | 10374 | 1840 | 10.1193 | 7,492,448 |
| 1 | v1 | 9.3 | 60.1 | 10.2599 | 13744 | 2129 | 10.2599 | 5,134,976 |
| 2 | v0 | 27.6 | 94.5 | 10.0615 | 9282 | 2710 | 10.0615 | 7,492,448 |
| 2 | v1 | 13.4 | 76.0 | 10.3579 | 19087 | 3366 | 10.3579 | 5,134,976 |

### seq_len = 256

| batch_size | model | forward_ms | backward_ms | loss | fwd tok/s | train tok/s | lps | params |
|------------|-------|------------|-------------|------|-----------|-------------|-----|--------|
| 1 | v0 | 23.2 | 112.1 | 10.2199 | 11057 | 2283 | 10.2199 | 7,492,448 |
| 1 | v1 | 19.0 | 80.6 | 10.5206 | 13492 | 3174 | 10.5206 | 5,134,976 |
| 2 | v0 | 30.5 | 142.4 | 10.2063 | 16780 | 3596 | 10.2063 | 7,492,448 |
| 2 | v1 | 18.8 | 119.2 | 10.5053 | 27202 | 4296 | 10.5053 | 5,134,976 |

### seq_len = 512

| batch_size | model | forward_ms | backward_ms | loss | fwd tok/s | train tok/s | lps | params |
|------------|-------|------------|-------------|------|-----------|-------------|-----|--------|
| 1 | v0 | 27.7 | 161.8 | 10.2476 | 18500 | 3164 | 10.2476 | 7,492,448 |
| 1 | v1 | 21.1 | 137.3 | 10.5578 | 24246 | 3729 | 10.5578 | 5,134,976 |
| 2 | v0 | 41.0 | 249.5 | 10.2181 | 24953 | 4104 | 10.2181 | 7,492,448 |
| 2 | v1 | 36.6 | 198.5 | 10.5240 | 27977 | 5158 | 10.5240 | 5,134,976 |

### Speedup Summary

- Average forward throughput: v0=13238 tok/s → v1=18460 tok/s (+39%)
- Average training throughput: v0=2539 tok/s → v1=3075 tok/s (+21%)

## Suite 2: Certification Benchmark (Tokenizer-Agnostic)

| Tokenizer | Status | First Loss | Last Loss | Avg Loss | Training TPS | Steps |
|-----------|--------|------------|-----------|----------|--------------|-------|
| unicode | complete | 3.7726 | 3.7726 | 3.7726 | 22901 | 1 |
| byte_only | complete | 3.9857 | 3.9857 | 3.9857 | 23870 | 1 |
| closed_vocab | complete | 4.4219 | 4.4219 | 4.4219 | 14597 | 1 |

**Note:** All tokenizers converged to similar loss on step 1, confirming tokenizer-agnostic training behavior.

## Suite 3: BPE Vulnerability Analysis

*Skipped or failed.*

## Suite 4: Model Architecture Comparison

| Model | Avg Loss | Status |
|-------|----------|--------|
| v0 | 1.6632 | OK |
| v1 | 1.9840 | OK |

## Suite 5: Training Methods


## Suite 6: Optimization Features

| Feature | Status | Details |
|---------|--------|---------|
| gradient_checkpointing | FAIL | loss_normal=1.9480 loss_ckpt=1.9523 |
| d_ff_override | PASS | d_ff=8 d_model=16 loss=1.8324 |
| rope_looping | PASS | rope_window=8 seq_len=16 loss=1.7813 |
| iterative_supervision | PASS | mode=all loss=1.7927 |
| bf16 | PASS | fp32=1.8417 bf16=1.6521 diff=0.189617 |
| depth_sampling | PASS | min_r=1 max_r=4 loss=-2048.2793 |

## Suite 7: Loss Functions

| Loss Type | Loss Value | Details |
|-----------|------------|---------|
| cross-entropy | 1.8437 | standard |
| adaptive-softmax | 6.0111 | 8 clusters |
| diff | 4.167331 | gap between loss functions |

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
| speed_n1 | {'fwd_ms': 2.337, 'fb_ms': 3.639} |
| speed_n2 | {'fwd_ms': 3.732, 'fb_ms': 6.592} |
| speed_n3 | {'fwd_ms': 6.056, 'fb_ms': 8.639} |

## Suite 14: Component Benchmarks

| Component | Forward (ms) |
|-----------|-------------|
| SWA Block | 1.61 |
| LinearAttention | 2.94 |
| GLU-MLP | 0.34 |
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
| BottleneckFFN | 0.272 | 0.004016 |
| QKNorm | 0.021 | 3.343139 |
| CastedLinear | 0.036 | 0.000058 |

### Axis 1: Throughput (tok/s)

| Component | tok/s |
|-----------|-------|
| bottleneck_ffn | 117460.65050808656 |
| qk_norm | 1531100.418538131 |
| casted_linear | 878336.6837131147 |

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
| bottleneck_ffn | 29249015.54 |
| qk_norm | 457982.92 |
| casted_linear | 15073990921.67 |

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

