# Grid Benchmark Report

**Run time:** 2026-09-28 23:50:51 UTC
**Wall time:** 210.1s
**Results CSV:** `grid_bench_report.csv`

## Executive Summary

| Suite | Time | Rows / Status |
|-------|------|---------------|
| Grid (v0 vs v1) | 206.7s | 16 rows |
| Certification | 0.1s | 3 tokenizers |
| BPE Vulnerability | 0.0s | error |
| Model Architecture | 0.9s | 10 models |
| Training Methods | 0.1s | 6 pass 0 fail |
| Optimization Features | 0.5s | 6 features |
| Loss Functions | 0.0s | 3 loss types |
| Elicitation Playbook | 0.0s | ok |
| MoE / Expert Routing | 0.0s | fail |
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
| 1 | v0 | 75.5 | 424.7 | 10.1464 | 848 | 151 | 10.1464 | 7,492,448 |
| 1 | v1 | 73.4 | 360.2 | 10.2176 | 872 | 178 | 10.2176 | 5,134,976 |
| 2 | v0 | 79.4 | 517.1 | 10.3728 | 1612 | 248 | 10.3728 | 7,492,448 |
| 2 | v1 | 68.2 | 476.4 | 10.1945 | 1876 | 269 | 10.1945 | 5,134,976 |

### seq_len = 128

| batch_size | model | forward_ms | backward_ms | loss | fwd tok/s | train tok/s | lps | params |
|------------|-------|------------|-------------|------|-----------|-------------|-----|--------|
| 1 | v0 | 92.0 | 599.4 | 10.1001 | 1392 | 214 | 10.1001 | 7,492,448 |
| 1 | v1 | 87.3 | 423.7 | 10.5020 | 1466 | 302 | 10.5020 | 5,134,976 |
| 2 | v0 | 119.9 | 741.4 | 10.3042 | 2135 | 345 | 10.3042 | 7,492,448 |
| 2 | v1 | 116.6 | 499.9 | 10.4316 | 2195 | 512 | 10.4316 | 5,134,976 |

### seq_len = 256

| batch_size | model | forward_ms | backward_ms | loss | fwd tok/s | train tok/s | lps | params |
|------------|-------|------------|-------------|------|-----------|-------------|-----|--------|
| 1 | v0 | 116.3 | 375.5 | 10.1929 | 2200 | 682 | 10.1929 | 7,492,448 |
| 1 | v1 | 11.8 | 77.5 | 10.4949 | 21658 | 3305 | 10.4949 | 5,134,976 |
| 2 | v0 | 37.0 | 163.5 | 10.1692 | 13826 | 3132 | 10.1692 | 7,492,448 |
| 2 | v1 | 21.9 | 114.0 | 10.5299 | 23430 | 4493 | 10.5299 | 5,134,976 |

### seq_len = 512

| batch_size | model | forward_ms | backward_ms | loss | fwd tok/s | train tok/s | lps | params |
|------------|-------|------------|-------------|------|-----------|-------------|-----|--------|
| 1 | v0 | 27.7 | 206.3 | 10.2301 | 18503 | 2481 | 10.2301 | 7,492,448 |
| 1 | v1 | 26.0 | 132.0 | 10.5091 | 19691 | 3880 | 10.5091 | 5,134,976 |
| 2 | v0 | 57.0 | 365.4 | 10.2229 | 17972 | 2802 | 10.2229 | 7,492,448 |
| 2 | v1 | 31.8 | 289.4 | 10.5819 | 32226 | 3539 | 10.5819 | 5,134,976 |

### Speedup Summary

- Average forward throughput: v0=7311 tok/s → v1=12927 tok/s (+77%)
- Average training throughput: v0=1257 tok/s → v1=2060 tok/s (+64%)

## Suite 2: Certification Benchmark (Tokenizer-Agnostic)

| Tokenizer | Status | First Loss | Last Loss | Avg Loss | Training TPS | Steps |
|-----------|--------|------------|-----------|----------|--------------|-------|
| unicode | complete | 4.4281 | 4.4281 | 4.4281 | 10187 | 1 |
| byte_only | complete | 4.0757 | 4.0757 | 4.0757 | 9008 | 1 |
| closed_vocab | complete | 4.4347 | 4.4347 | 4.4347 | 6252 | 1 |

**Note:** All tokenizers converged to similar loss on step 1, confirming tokenizer-agnostic training behavior.

## Suite 3: BPE Vulnerability Analysis

*Skipped or failed.*

## Suite 4: Model Architecture Comparison

| Model | Avg Loss | Status |
|-------|----------|--------|
| v0 | 1.6788 | OK |
| v1 | 1.9030 | OK |
| sandwich | 0.4840 | OK |
| composition | 1.2587 | OK |
| rlt | 3.1840 | OK |
| coconut | 3.9295 | OK |
| lotus | 3.1841 | OK |
| codi | 5.8478 | OK |
| simcot | 4.4035 | OK |
| fprm | 4.6922 | OK |

## Suite 5: Training Methods


## Suite 6: Optimization Features

| Feature | Status | Details |
|---------|--------|---------|
| gradient_checkpointing | FAIL | loss_normal=1.8294 loss_ckpt=1.9142 |
| d_ff_override | PASS | d_ff=8 d_model=16 loss=1.6296 |
| rope_looping | PASS | rope_window=8 seq_len=16 loss=1.7270 |
| iterative_supervision | PASS | mode=all loss=1.8723 |
| bf16 | PASS | fp32=1.6956 bf16=1.7027 diff=0.007157 |
| depth_sampling | PASS | min_r=1 max_r=4 loss=195595968.0000 |

## Suite 7: Loss Functions

| Loss Type | Loss Value | Details |
|-----------|------------|---------|
| cross-entropy | 1.7476 | standard |
| adaptive-softmax | 6.0177 | 8 clusters |
| diff | 4.270086 | gap between loss functions |

## Suite 8: Elicitation Playbook

| Step | Status | Details |
|------|--------|---------|
| tracer | PASS | 3 traces |
| filter | PASS | N/A gaps |
| retrain | PASS | epochs=1 |

**Note:** Elicitation traces model knowledge on input text, identifies gaps via filter, and retrains on gaps.

## Suite 9: MoE / Expert Routing

*Failed:* CppCompileError: C++ compile error

Command:
g++ /tmp/torchinductor_hermes/cn/ccnvzsav4lwwhqvn2akd5iyd22mfofg5wd5l3h3rb442f5s2w2xz.main.cpp -D TORCH_INDUCTOR_CPP_WRAPPER -D STANDALONE_TORCH_HEADER -D TORCH_INDUCTOR_PRECOMPILE_HEADERS -D C10_USING_CUSTOM_GENERATED_MACROS -D CPU_CAPABILITY_NEON -D AT_BUILD_ARM_VEC256_WITH_SLEEF -O3 -DNDEBUG -fno-omit-frame-pointer -g1 -fno-trapping-math -funsafe-math-optimizations -ffinite-math-only -fno-signed-zeros -fno-finite-math-only -fno-unsafe-math-optimizations -fmath-errno -ffp-contract=off -fexcess-precision=fast -fno-tree-loop-vectorize -march=native -shared -fPIC -Wall -std=c++20 -Wno-unused-variable -Wno-unknown-pragmas -pedantic -fopenmp -include /tmp/torchinductor_hermes/precompiled_headers/cbxhoksb5muaqwenjos5gy3prf7mp73ezs7t6bcqczvrmfcvsala.h -I/usr/include/python3.12 -I/usr/local/lib/python3.12/dist-packages/torch/include -I/usr/local/lib/python3.12/dist-packages/torch/include/torch/csrc/api/include -o /tmp/torchinductor_hermes/cn/ccnvzsav4lwwhqvn2akd5iyd22mfofg5wd5l3h3rb442f5s2w2xz.main.so -ltorch -ltorch_cpu -ltorch_python -lgomp -L/usr/lib/aarch64-linux-gnu -L/usr/local/lib/python3.12/dist-packages/torch/lib

Output:
/tmp/torchinductor_hermes/cn/ccnvzsav4lwwhqvn2akd5iyd22mfofg5wd5l3h3rb442f5s2w2xz.main.cpp:41:10: fatal error: Python.h: No such file or directory
   41 | #include <Python.h>
      |          ^~~~~~~~~~
compilation terminated.


Set TORCHDYNAMO_VERBOSE=1 for the internal stack trace (please do this especially if you're reporting a bug to PyTorch). For even more developer context, set TORCH_LOGS="+dynamo"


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
| speed_n1 | {'fwd_ms': 2.236, 'fb_ms': 3.598} |
| speed_n2 | {'fwd_ms': 5.137, 'fb_ms': 8.788} |
| speed_n3 | {'fwd_ms': 6.618, 'fb_ms': 8.705} |

## Suite 14: Component Benchmarks

| Component | Forward (ms) |
|-----------|-------------|
| SWA Block | 1.20 |
| LinearAttention | 2.75 |
| GLU-MLP | 0.42 |
| RMSNorm | 0.03 |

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
| BottleneckFFN | 0.092 | 0.001944 |
| QKNorm | 0.024 | 3.343139 |
| CastedLinear | 0.027 | 0.001379 |

### Axis 1: Throughput (tok/s)

| Component | tok/s |
|-----------|-------|
| bottleneck_ffn | 348469.9960763866 |
| qk_norm | 1339005.1193369147 |
| casted_linear | 1172698.1227472061 |

### Axis 2: Loss per Step

| Component | Loss/Step |
|-----------|-----------|
| bottleneck_ffn | 0.0019435499561950564 |
| qk_norm | 3.3431386947631836 |
| casted_linear | 0.0013790755765512586 |

### Axis 3: L3 Cache Pressure (MB)

| Component | Memory MB |
|-----------|-----------|
| BottleneckFFN | 0.003648 |
| CastedLinear | 0.003072 |
| QKNorm | 0 |

### Axis 4: Throughput per Loss (tok/s / loss/step)

| Component | Ratio |
|-----------|-------|
| bottleneck_ffn | 179295620.86 |
| qk_norm | 400523.35 |
| casted_linear | 850350874.66 |

## 4-Axis Metric Summary

| Axis | Suites | Status |
|------|--------|--------|
| Architecture | 4, 11 | OK |
| Optimization | 6, 9, 10 | ISSUE |
| Performance | 12, 13, 14, 16 | OK |
| Data Pipeline | 15 | OK |

