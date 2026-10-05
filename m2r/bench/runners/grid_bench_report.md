# Grid Benchmark Report

**Run time:** 2026-10-03 18:43:05 MST
**Wall time:** 27.0s
**Results CSV:** `grid_bench_report.csv`

## Executive Summary

| Suite | Status |
|-------|--------|
| Suite 1 (Grid): | [{'model': 'v0', 'seq_len': 64, 'batch_size': 1, 'forward_ms': 2.019, 'forward_backward_ms': 13.478, 'loss': 10.133124, 'throughput_fwd_tok_s': 31705.0, 'throughput_train_tok_s': 4748.0, 'lps': 10.133124, 'params': 7492448}, {'model': 'v1', 'seq_len': 64, 'batch_size': 1, 'forward_ms': 1.484, 'forward_backward_ms': 11.598, 'loss': 10.456783, 'throughput_fwd_tok_s': 43120.0, 'throughput_train_tok_s': 5518.0, 'lps': 10.456783, 'params': 5134976}, {'model': 'v0', 'seq_len': 64, 'batch_size': 2, 'forward_ms': 2.764, 'forward_backward_ms': 19.719, 'loss': 10.198922, 'throughput_fwd_tok_s': 46311.0, 'throughput_train_tok_s': 6491.0, 'lps': 10.198922, 'params': 7492448}, {'model': 'v1', 'seq_len': 64, 'batch_size': 2, 'forward_ms': 1.965, 'forward_backward_ms': 16.597, 'loss': 10.281189, 'throughput_fwd_tok_s': 65148.0, 'throughput_train_tok_s': 7712.0, 'lps': 10.281189, 'params': 5134976}, {'model': 'v0', 'seq_len': 128, 'batch_size': 1, 'forward_ms': 2.879, 'forward_backward_ms': 19.853, 'loss': 10.17956, 'throughput_fwd_tok_s': 44465.0, 'throughput_train_tok_s': 6447.0, 'lps': 10.17956, 'params': 7492448}, {'model': 'v1', 'seq_len': 128, 'batch_size': 1, 'forward_ms': 2.105, 'forward_backward_ms': 16.839, 'loss': 10.435022, 'throughput_fwd_tok_s': 60805.0, 'throughput_train_tok_s': 7601.0, 'lps': 10.435022, 'params': 5134976}, {'model': 'v0', 'seq_len': 128, 'batch_size': 2, 'forward_ms': 4.488, 'forward_backward_ms': 32.199, 'loss': 10.22584, 'throughput_fwd_tok_s': 57040.0, 'throughput_train_tok_s': 7951.0, 'lps': 10.22584, 'params': 7492448}, {'model': 'v1', 'seq_len': 128, 'batch_size': 2, 'forward_ms': 3.023, 'forward_backward_ms': 29.345, 'loss': 10.320254, 'throughput_fwd_tok_s': 84692.0, 'throughput_train_tok_s': 8724.0, 'lps': 10.320254, 'params': 5134976}, {'model': 'v0', 'seq_len': 256, 'batch_size': 1, 'forward_ms': 4.957, 'forward_backward_ms': 33.554, 'loss': 10.211968, 'throughput_fwd_tok_s': 51642.0, 'throughput_train_tok_s': 7630.0, 'lps': 10.211968, 'params': 7492448}, {'model': 'v1', 'seq_len': 256, 'batch_size': 1, 'forward_ms': 3.494, 'forward_backward_ms': 28.341, 'loss': 10.352692, 'throughput_fwd_tok_s': 73265.0, 'throughput_train_tok_s': 9033.0, 'lps': 10.352692, 'params': 5134976}, {'model': 'v0', 'seq_len': 256, 'batch_size': 2, 'forward_ms': 8.423, 'forward_backward_ms': 59.182, 'loss': 10.22578, 'throughput_fwd_tok_s': 60785.0, 'throughput_train_tok_s': 8651.0, 'lps': 10.22578, 'params': 7492448}, {'model': 'v1', 'seq_len': 256, 'batch_size': 2, 'forward_ms': 5.657, 'forward_backward_ms': 51.126, 'loss': 10.496224, 'throughput_fwd_tok_s': 90500.0, 'throughput_train_tok_s': 10015.0, 'lps': 10.496224, 'params': 5134976}, {'model': 'v0', 'seq_len': 512, 'batch_size': 1, 'forward_ms': 8.975, 'forward_backward_ms': 61.234, 'loss': 10.224422, 'throughput_fwd_tok_s': 57044.0, 'throughput_train_tok_s': 8361.0, 'lps': 10.224422, 'params': 7492448}, {'model': 'v1', 'seq_len': 512, 'batch_size': 1, 'forward_ms': 7.562, 'forward_backward_ms': 54.0, 'loss': 10.551905, 'throughput_fwd_tok_s': 67705.0, 'throughput_train_tok_s': 9481.0, 'lps': 10.551905, 'params': 5134976}, {'model': 'v0', 'seq_len': 512, 'batch_size': 2, 'forward_ms': 18.107, 'forward_backward_ms': 117.104, 'loss': 10.168142, 'throughput_fwd_tok_s': 56552.0, 'throughput_train_tok_s': 8744.0, 'lps': 10.168142, 'params': 7492448}, {'model': 'v1', 'seq_len': 512, 'batch_size': 2, 'forward_ms': 12.962, 'forward_backward_ms': 101.057, 'loss': 10.559078, 'throughput_fwd_tok_s': 78999.0, 'throughput_train_tok_s': 10133.0, 'lps': 10.559078, 'params': 5134976}] |
| Suite 2 (Certification): | ok |
| Suite 3 (BPE): | ok |
| Suite 4 (Model Arch): | ok |
| Suite 5 (Training): | 6 pass 0 fail |
| Suite 6 (Optimization): | ok |
| Suite 7 (Loss): | ok |
| Suite 8 (Elicitation): | ok |
| Suite 9 (MoE Routing): | ok |
| Suite 10 (LoopBlock): | ok |
| Suite 11 (V2+Hybrid): | error |
| Suite 12 (Precision): | ok |
| Suite 13 (Speed): | ok |
| Suite 14 (Components): | ok |
| Suite 15 (Data Pipeline): | ok |
| Suite 16 (4-Axis): | ok |
| Suite 17 (Composed): | ok |
| Suite 18 (Training Grid): | ok |

## Suite 1: Grid Benchmark (v0 vs v1)

### seq_len = 64

| batch_size | model | forward_ms | backward_ms | loss | fwd tok/s | train tok/s | lps | params |
|------------|-------|------------|-------------|------|-----------|-------------|-----|--------|
| 1 | v0 | 2.0 | 13.5 | 10.1331 | 31705 | 4748 | 10.1331 | 7,492,448 |
| 1 | v1 | 1.5 | 11.6 | 10.4568 | 43120 | 5518 | 10.4568 | 5,134,976 |
| 2 | v0 | 2.8 | 19.7 | 10.1989 | 46311 | 6491 | 10.1989 | 7,492,448 |
| 2 | v1 | 2.0 | 16.6 | 10.2812 | 65148 | 7712 | 10.2812 | 5,134,976 |

### seq_len = 128

| batch_size | model | forward_ms | backward_ms | loss | fwd tok/s | train tok/s | lps | params |
|------------|-------|------------|-------------|------|-----------|-------------|-----|--------|
| 1 | v0 | 2.9 | 19.9 | 10.1796 | 44465 | 6447 | 10.1796 | 7,492,448 |
| 1 | v1 | 2.1 | 16.8 | 10.4350 | 60805 | 7601 | 10.4350 | 5,134,976 |
| 2 | v0 | 4.5 | 32.2 | 10.2258 | 57040 | 7951 | 10.2258 | 7,492,448 |
| 2 | v1 | 3.0 | 29.3 | 10.3203 | 84692 | 8724 | 10.3203 | 5,134,976 |

### seq_len = 256

| batch_size | model | forward_ms | backward_ms | loss | fwd tok/s | train tok/s | lps | params |
|------------|-------|------------|-------------|------|-----------|-------------|-----|--------|
| 1 | v0 | 5.0 | 33.6 | 10.2120 | 51642 | 7630 | 10.2120 | 7,492,448 |
| 1 | v1 | 3.5 | 28.3 | 10.3527 | 73265 | 9033 | 10.3527 | 5,134,976 |
| 2 | v0 | 8.4 | 59.2 | 10.2258 | 60785 | 8651 | 10.2258 | 7,492,448 |
| 2 | v1 | 5.7 | 51.1 | 10.4962 | 90500 | 10015 | 10.4962 | 5,134,976 |

### seq_len = 512

| batch_size | model | forward_ms | backward_ms | loss | fwd tok/s | train tok/s | lps | params |
|------------|-------|------------|-------------|------|-----------|-------------|-----|--------|
| 1 | v0 | 9.0 | 61.2 | 10.2244 | 57044 | 8361 | 10.2244 | 7,492,448 |
| 1 | v1 | 7.6 | 54.0 | 10.5519 | 67705 | 9481 | 10.5519 | 5,134,976 |
| 2 | v0 | 18.1 | 117.1 | 10.1681 | 56552 | 8744 | 10.1681 | 7,492,448 |
| 2 | v1 | 13.0 | 101.1 | 10.5591 | 78999 | 10133 | 10.5591 | 5,134,976 |

### Speedup Summary

- Average forward throughput: v0=50693 tok/s -> v1=70529 tok/s (+39%)
- Average training throughput: v0=7378 tok/s -> v1=8527 tok/s (+16%)

## Suite 2: Certification Benchmark (Tokenizer-Agnostic)

| Tokenizer | Status | First Loss | Last Loss | Avg Loss | Training TPS | Steps |
|-----------|--------|------------|-----------|----------|--------------|-------|
| unicode | complete | 4.3350 | 4.3350 | 4.3350 | 122986 | 1 |
| amx_bpe | skip |  |  |  |  |  |
| byte_only | complete | 4.1317 | 4.1317 | 4.1317 | 135113 | 1 |
| closed_vocab | complete | 4.1889 | 4.1889 | 4.1889 | 147859 | 1 |

## Suite 3: BPE Vulnerability Analysis

| Metric | Value |
|--------|-------|
| Token Inflation Ratio | 0.2186 |
| Boundary Split Rate | 0.1967 |
| Avg Boundary Position | 22.2 bytes |
| Vocabulary Collision Rate | 0.0145 |

## Suite 4: Model Architecture Comparison

| Model | Avg Loss | Status |
|-------|----------|--------|
| v0 | 1.7800 | OK |
| v1 | 0.8265 | OK |

## Suite 5: Training Methods

| Trainer | Status | Details |
|---------|--------|---------|
| star_trainer | PASS | traces_generated=2 |
| tpt_trainer | PASS | traces_generated=2, traces_pruned=2 |
| quiet_star_trainer | PASS | traces_generated=2 |
| grpo_trainer | PASS | loss=-0.08793208748102188, mean_reward=1.0, num_traces=2 |
| critic_free_rl_trainer | PASS | loss=-0.033831264823675156, mean_reward=1.0, kl_penalty=-0.33831262588500977 |
| score_center | PASS | final_mean=1.099, final_std=0.5396, count=5 |


## Suite 6: Optimization Features

| Feature | Status | Details |
|---------|--------|---------|
| gradient_checkpointing | FAIL | loss_normal=1.7894 loss_ckpt=1.9120 |
| d_ff_override | PASS | d_ff=8 d_model=16 loss=1.6545 |
| rope_looping | PASS | rope_window=8 seq_len=16 loss=1.7173 |
| iterative_supervision | PASS | mode=all loss=1.7750 |
| bf16 | PASS | fp32=1.5713 bf16=1.7338 diff=0.162491 |
| depth_sampling | PASS | min_r=1 max_r=4 loss=1846363.5000 |

## Suite 7: Loss Functions

| Loss Type | Loss Value | Details |
|-----------|------------|---------|
| cross-entropy | 1.6977 | standard |
| adaptive-softmax | 6.1037 | 8 clusters |
| diff | 4.406003 | gap between loss functions |

## Suite 8: Elicitation Playbook

| Step | Status | Details |
|------|--------|---------|
| tracer | PASS | 3 traces |
| filter | PASS | 1 kept |
| retrain | PASS | epochs=1 |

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
| speed_n1 | {'fwd_ms': 0.198, 'fb_ms': 0.631} |
| speed_n2 | {'fwd_ms': 0.353, 'fb_ms': 1.098} |
| speed_n3 | {'fwd_ms': 0.517, 'fb_ms': 1.573} |

## Suite 14: Component Benchmarks

| Component | Forward (ms) |
|-----------|-------------|
| SWA Block | 0.17 |
| LinearAttention | 0.23 |
| GLU-MLP | 0.04 |
| RMSNorm | 0.02 |

## Suite 15: Data Pipeline

| Component | Metric | Value |
|-----------|--------|-------|
| ByteTokenizer | tokens_encoded | 43 |
| ClosedVocabBuilder | vocab_size | 256 |
| ClosedVocabBuilder | tokens_encoded | 43 |

## Suite 16: 4-Axis Component Benchmarks

### Component Forward Pass

| Component | Forward (ms) | Loss |
|-----------|-------------|------|
| BottleneckFFN | 0.019 | 0.004016 |
| QKNorm | 0.016 | 3.343139 |
| CastedLinear | 0.006 | 0.000058 |

### Axis 1: Throughput (tok/s)

| Component | tok/s |
|-----------|-------|
| bottleneck_ffn | 1698964.882830608 |
| qk_norm | 2050624.942139231 |
| casted_linear | 5470869.051300137 |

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
| bottleneck_ffn | 423061353.52 |
| qk_norm | 613383.02 |
| casted_linear | 93890909877.86 |

## Suite 17: Composed Models

| Model | Params | Forward (ms) | Loss | Status |
|-------|--------|-------------|------|--------|
| composed_v0 |          |               |      | FAIL: Module [Model] is missing the required "forward" function |
| composed_v1 |          |               |      | FAIL: V1Model.forward() missing 1 required positional argument: 'mask' |
| composed_v2 |          |               |      | FAIL: Module [V2Model] is missing the required "forward" function |
| composed_hybrid |          |               |      | FAIL: Module [HybridModel] is missing the required "forward" function |
| composed_sandwich |          |               |      | FAIL: SandwichModel.forward() missing 1 required positional argument: 'mask' |
| composed_composition |          |               |      | FAIL: CompositionModel.forward() missing 1 required positional argument: 'mask' |
| composed_rlt |          |               |      | FAIL: RLTModel.forward() missing 1 required positional argument: 'mask' |
| composed_coconut |          |               |      | FAIL: CoconutModel.forward() missing 1 required positional argument: 'mask' |
| composed_lotus |          |               |      | FAIL: Module [LotusModel] is missing the required "forward" function |
| composed_codi |          |               |      | FAIL: CodiModel.forward() missing 1 required positional argument: 'mask' |
| composed_simcot |          |               |      | FAIL: SimCoTModel.forward() missing 1 required positional argument: 'mask' |
| composed_fprm |          |               |      | FAIL: FPRMModel.forward() missing 1 required positional argument: 'mask' |
| composed_best_block |          |               |      | FAIL: Expected input batch_size (32) to match target batch_size (1). |
| composed_chain_pool |          |               |      | FAIL: Expected input batch_size (2) to match target batch_size (1). |
| composed_spec_router |          |               |      | FAIL: Expected input batch_size (32) to match target batch_size (1). |
| composed_ultra |          |               |      | FAIL: Expected input batch_size (32) to match target batch_size (1). |

## Suite 18: Training Grid (20m-Token Sweep)

**Variations trained:** 6

| Variant | Status | N Params | Initial Loss | Final Loss | Wall Time |
|---------|--------|----------|--------------|------------|-----------|
| v0-small | OK | 139,424 | 2.114 | 2.114 | 0.1s |
| v1-small | OK | 18,304 | 1.386 | 1.386 | 0.1s |
| v1-medium | OK | 70,720 | 0.928 | 0.928 | 0.2s |
| ultra-small | OK | 23,136 | 0.806 | 0.806 | 0.5s |
| best_block-small | OK | 22,880 | 0.804 | 0.804 | 0.6s |
| composition-small | OK | 71,842 | 0.830 | 0.830 | 0.1s |

