---
source_url: https://huggingface.co/buckmazzta/Dory2.0-4B-NPU2
ingested: 2026-12-28
kind: web-capture
title: "buckmazzta/Dory2.0-4B-NPU2"
sha256: 32ec4cd39362d48306aa61b2074470c19688d8753a6a07b1d532771d28f2532b
---
[Paper • 2610.12582 • Published  •  16](https://huggingface.co/papers/2610.12582) 

# 
		
	
	
		Dory2.0-4B-NPU2 (`v2.0`) — AMD Ryzen AI `XDNA 2` (`aie2p`) FastFlowLM Port + Native `DFlash-2` Hardware Block-Diffusion Engine

**`Dory2.0-4B-NPU2` (`v2.0`)** brings [**NVIDIA-Nemotron-Labs-Dory2.0-4B**](https://huggingface.co/nvidia/NVIDIA-Nemotron-Labs-Dory2.0-4B-BF16) — NVIDIA's 4B-parameter elastic depth-recurrent hybrid **Gated DeltaProduct (GDP) + Full-Attention + ReLU²** reasoning model — natively onto **AMD Ryzen AI `XDNA 2` (`aie2p`) NPUs** (Strix Point, Strix Halo, and Krackan Point) via [**ROCm/FastFlowLM v1.0.17**](https://github.com/ROCm/FastFlowLM), now supercharged with a custom-distilled **341M-parameter native `XDNA 2` `DFlash-2` hardware block-diffusion drafter** (`dflash/dflash_weight.q4nx`) hitting up to **`52.6 tok/s` (`K=2`) / `66.1 tok/s` (`K=1`)** on MCP tool calls and **`22.8 tok/s` (`K=2`) / `26.8 tok/s` (`K=1`)** on Rust systems code at **5–10 W** (`0%` iGPU/dGPU).

Because stock `FastFlowLM v1.0.17` does not yet ship a `dory2` backend, this repository ships **four components**:

1. **The ready-to-run `Q4NX` base weight package (`model.q4nx`, `3.2 GiB`, `774` tensors)** quantized from virgin `BF16` weights (`Q4_K` 4736-byte `32×256` blocks for heavy projections, virgin `BF16` embeddings/SSM gates/loop adapters, and virgin `F32` norms, causal `conv1d`, and loop-conditioning MLPs).
2. **The `v2.0` Native `XDNA 2` `DFlash-2` 4-Tap Hardware Block-Diffusion Drafter (`dflash/dflash_weight.q4nx`, `299.8 MiB`, `52` tensors + `vids.json`)** custom-distilled specifically for `Dory2.0-4B (K=2)` across `11.69M` multi-domain + `2,048` pure on-policy trajectories with **`99.28%` English/Code/Tool 32,768-token coverage** (`0` CJK/Hangul vocab waste), running **`OP_ATTN` + `OP_PROJ8` + `OP_GEMMB`** directly on the **same `dflash2.xclbin` hardware context** as the 4B verifier (`0.00 ms` xclbin overlay switch, **`8.0 ms` per 7-token NPU draft pass**).
3. **The legacy `v1.1` `BlockDraft` fallback sidecar (`dory2_draft.q4nx`, `134.2 MiB`)** retained for backwards compatibility (`DORY2_DFLASH=0`).
4. **The complete MIT-licensed C++20 `XDNA 2` engine (`libdory2_npu.so`), `AutoModel` frontend (`Dory2`), `build_dflash_q4nx` C++ converter, and PyTorch `DFlash-2` DDP distillation foundry** inside [`flm-extension/`](https://huggingface.co/buckmazzta/Dory2.0-4B-NPU2/tree/main/flm-extension/).

## 
		
	
	
		What's New in `v2.0` (`DFlash2-Hybrid` Native NPU Upgrade)

- **Native Hardware `OP_ATTN` + `OP_PROJ8` + `OP_GEMMB` (`0.00 ms` Overlay Switch):** Unlike multi-xclbin speculative engines that reconfigure NPU overlays between draft and verify, both `Dory2.0-4B` (`OP_PROJ8`) and our `341.7M` `DFlash-2` drafter (`D=3072, NTAP=4, NL=3, H=32, KVH=8, HD=128, FF=4608, G=16, RANK=256, TOPK=16`) share the **exact same `dflash2.xclbin` `npu_app_manager`**. All 7 draft tokens are generated in parallel on XDNA 2 in **`8.0 ms`** (`9.5×` faster than 12-thread AVX-512 CPU).
- **4-Tap Elastic-Depth Feature Fusion:** Conditions `DFlash-2` on 4 multi-depth taps across `Dory2.0-4B`'s recurrent stack (`input_13`, `loop0_37`, `loop_last_37`, `output_51`, `12,288d → 3,072d`), plus 2-tap dynamic grouped block convolutions (`G=16`) around every GQA and SwiGLU sublayer and a `RANK=256, TOPK=16` low-rank bilinear predecessor × successor `candidate_selector` (`+1.46` validation drafts/cycle = **`2.46 tok/verify`**, `67.2%` pos-0 hit rate — nearly **`3×`** `Hexa-BlockDraft`'s net drafted tokens/cycle).
- **`99.28%` English + Code + MCP Tool 32K Pruned Head (Zero-Copy `Q4_K` Slice):** Replaces `Hexa-BlockDraft`'s `79.4%`-coverage Korean-heavy vocab with an empirical `32,768`-token English/Rust/Python/TS/SQL/MCP vocabulary (`dflash/vids.json`), zero-copy sliced at load time directly from `model.q4nx`'s `output.weight` (`0` extra disk bytes, `0` double-quantization error).
- **Prefix-Cache `DFlash-2` KV Persistence & Single-Pass `_mm512_dpbf16_ps` Multi-Row Host Glue:** Persists all 3 `DFlash-2` KV layers inside `hybrid_engine_state` (preserving 100% of `DFlash-2` prompt/conversation context across `flm_prefix_cache` hits and NVMe `--kv-spill-dir` swaps) and upgrades multi-row `BF16` loop-adapter/SSM-gate projections to single-pass Zen 5 `AVX-512 BF16` (`_mm512_dpbf16_ps`, cutting `1.78 GB → 0.22 GB` DRAM reads per 8-row verify).

## 
		
	
	
		Architectural Highlights

### 
		
	
	
		1. Single-BO Elastic Depth Recurrence (`14 + 24×K + 14` Layers, `0` Weight Duplication)

`Dory2.0-4B` consists of **52 physical layers** (`14` input + `24` shared recurrent + `14` output) over the hybrid pattern `"M-M-M*-M-M-M*-M-M-M*-M-M-M*-M-M-M*-M-M-M-M*-M-M-M-M-"`:

- **`'M'` (`23` physical / `34` virtual @ `K=2`):** **Gated DeltaProduct** with causal 4-tap `conv1d + SiLU` (`11,264` channels), `L2`-normalized keys/queries (`8` key heads broadcast `1:12` to `96` value heads), **3-step Householder recurrence**, `SiLU(z)` output gating, and 8-group (`384d`) RMSNorm.
- **`'*'` (`6` physical: `{5, 12, 19, 26, 33, 41}`):** **NoPE GQA Full-Attention** (`24` Q heads, `8` KV heads, `head_dim = 128`, no RoPE) with **`last_loop` KV cache sharing** (`24 KiB/token` target + `12 KiB/token` `DFlash-2` sliding-window ring).
- **`'-'` (`23` physical):** Non-gated **`ReLU²`** (`max(0, x)²`) MLP (`3072 → 12288 → 3072`).

### 
		
	
	
		2. Lossless 8-Row `OP_PROJ8` `DFlash2-Hybrid` Speculation (`dory2-loopdraft:4b`, `v2.0`)

1. **Tier A (`LoopDraft`, `< 10 µs`):** High-confidence (`3+`-gram in active context, `4+`-gram in rolling 8,192-token session ring) zero-cost suffix lookup.
2. **Tier B (`DFlash-2` Hardware NPU Block-Diffusion, `~8.0 ms`):** 3-layer `OP_ATTN` (2,048-slot NPU ring) + `OP_PROJ8` + `OP_GEMMB` dynamic block convolutions + `32,768`-row `OP_PROJ8` head + Top-16 bilinear `candidate_selector` with adaptive `4..7` horizon, verified **100% losslessly** in a single `OP_PROJ8` target pass.

## 
		
	
	
		Measured Hardware Benchmarks (AMD Ryzen AI 5 340 · `Krackan 1` `XDNA 2`, 5–10 W)

Tested on Ubuntu 26.04.1 LTS (Linux 7.0, XRT `2.23.0`, NPU FW `1.1.2.64`, 8 `aie2p` columns, 22 GB LPDDR5x UMA, `0%` iGPU/dGPU):

- **Cold Load Time:** **`0.88 – 1.20 s`** (`mmap` zero-copy `.q4nx` + pre-bound `xrt::run` handles + `2,203 MiB` combined target + `DFlash-2` NPU BO).
- **100% Lossless Verification:** Every token emitted by `dory2-loopdraft:4b` is verified against the exact `Dory2.0-4B` target distribution.

| Model Tag / Runtime | Silicon | Loop Depth | NPU Device BO | Prefill ( `pp`) | Decode ( `tg`) by Workload | 
|---|---|---|---|---|---|
| `Dory2.0-4B-Q4_K_M` (`llama.cpp`) | Radeon 840M iGPU ( `Vulkan0`) | `K=2` (`76L`) | — ( `5.04 GiB` RAM) | `128.9 tok/s` | `12.84 tok/s` | 
| `dory2:4b` (no speculation) | **XDNA 2 NPU (`aie2p`, `0%` GPU)** | `K=1` (`52L`) | `1,953 MiB` | `125.9 – 130.4 tok/s` | `18.65 – 19.79 tok/s` | 
| **`dory2-loopdraft:4b` (`v2.0` `DFlash2-Hybrid`)** | **XDNA 2 NPU (`aie2p`, `0%` GPU)** | **`K=1` (`52L`)** | **`2,203 MiB`** | **`112.5 – 128.1 tok/s`** | **`21.71 tok/s` (Fresh Prose)** **`26.82 tok/s` (Rust Systems Code, `2.03 tok/verify`)** **`66.12 tok/s` (MCP Tool Calls, `5.16 tok/verify`)** | 
| `dory2:4b` (default `K=2`, no speculation) | **XDNA 2 NPU (`aie2p`, `0%` GPU)** | `K=2` (`76L`) | `1,953 MiB` | `84.4 tok/s` | `12.02 – 12.20 tok/s` | 
| `dory2-loopdraft:4b` (`v1.1` `BlockDraft`) | **XDNA 2 NPU (`aie2p`, `0%` GPU)** | `K=2` (`76L`) | `2,009 MiB` | `85.3 – 89.3 tok/s` | `17.49 tok/s` (Prose) · `17.45 tok/s` (Rust) · `27.98 tok/s` (Tools) | 
| **`dory2-loopdraft:4b` (`v2.0` `DFlash2-Hybrid`)** | **XDNA 2 NPU (`aie2p`, `0%` GPU)** | **`K=2` (`76L`)** | **`2,203 MiB`** | **`83.7 – 89.3 tok/s`** | **`16.41 – 17.22 tok/s` (Fresh / Prefix-Cached Prose)** **`21.57 – 22.80 tok/s` (Rust Systems Code, `2.35 tok/verify`)** **`51.00 – 52.64 tok/s` (MCP Tool Calls, `5.50–7.00 tok/verify`)** | 

## 
		
	
	
		Quickstart

### 
		
	
	
		1. Build or Install the `dory2_npu` (`v2.0`) Extension into `FastFlowLM v1.0.17`

```bash
git clone --branch v1.0.17 https://github.com/ROCm/FastFlowLM.git
hf download buckmazzta/Dory2.0-4B-NPU2 --local-dir ~/flm/models/Dory2.0-4B-NPU2
# Compile libdory2_npu.so (with native DFlash-2 NPU backend) + flm and install into /opt/fastflowlm:
bash ~/flm/models/Dory2.0-4B-NPU2/flm-extension/install-from-source.sh ./FastFlowLM /opt/fastflowlm
```
*(A prebuilt Ubuntu 26.04 `x86_64` `AVX-512` shared library is also included at `flm-extension/prebuilt/ubuntu26.04-x86_64/libdory2_npu.so`.)*

### 
		
	
	
		2. Serve & Query (OpenAI-Compatible REST API + Qwen-XML Tool Calling)

```bash
FLM_MODEL_PATH=~/flm flm serve dory2-loopdraft:4b --port 52625
```
### 
		
	
	
		Runtime Environment Knobs (`libdory2_npu.so`)

| Variable | Default | Description | 
|---|---|---|
| `DORY2_LOOPS` | `2` | Elastic recurrence depth `K ∈ {1, 2, 3, 4}` (`52 / 76 / 100 / 124` virtual layers). | 
| `DORY2_SPECULATE` | `1` on `dory2-loopdraft:4b` | Toggle 8-row `OP_PROJ8` `DFlash2-Hybrid` verification (`0` or `1`). | 
| `DORY2_DFLASH` | `1` when `dflash/dflash_weight.q4nx` exists | Toggle native `XDNA 2` `DFlash-2` hardware drafter (`0` falls back to `v1.1` `BlockDraft`). | 
| `DORY2_DFLASH_MAX` | Adaptive `4..7` | Force fixed `1..7` `DFlash-2` draft horizon (unset uses streak-adaptive `4..7`). | 
| `DORY2_NGRAM` | `1` | Toggle Tier-A zero-cost `LoopDraft` N-gram cascade (`0` runs pure `DFlash-2`). | 
| `DORY2_THREADS` | Physical cores | Worker thread count for the persistent hot `AVX-512` host glue team. | 
| `DORY2_HOST` | `0` | Set `1` to run the pure-CPU `AVX-512` reference path without `/dev/accel/accel0`. | 

## 
		
	
	
		Repository Layout

```text
Dory2.0-4B-NPU2/
├── model.q4nx                                    # 3.2 GiB Q4NX target package (774 tensors: Q4_K + virgin BF16/F32)
├── dflash/                                       # v2.0 Native XDNA 2 DFlash-2 4-Tap Hardware Drafter
│   ├── dflash_weight.q4nx                        # 299.8 MiB Q4NX drafter (22 Q4_K + 30 BF16 tensors)
│   ├── vids.json                                 # 32,768 sorted English/Code/Tool token IDs (99.28% coverage)
│   ├── config.json / dflash_config.json          # D=3072, NTAP=4, NL=3, H=32, KVH=8, HD=128, FF=4608, RANK=256
│   └── training_metrics.json                     # Full 1,600-step (102.4K seqs) validation acceptance curve
├── dory2_draft.q4nx                              # 134.2 MiB Q4NX v1.1 BlockDraft fallback (DORY2_DFLASH=0)
├── config.json                                   # HF + FastFlowLM v1.0.17 config
├── tokenizer.json / tokenizer_config.json
├── chat_template.jinja
├── generation_config.json / special_tokens_map.json
├── LICENSE                                       # OpenMDW-1.1 (weights) + MIT (flm-extension & foundry code)
└── flm-extension/
    ├── install-from-source.sh                    # 1-command build & install against ROCm/FastFlowLM v1.0.17
    ├── fastflowlm-v1.0.17-dory2.patch            # Clean git diff for src/ & FLM_Q4NX_Converter
    ├── converter/                                # configs/dory2.json + q4nx/models/dory2.py
    ├── foundry/                                  # PyTorch 2-GPU Blackwell DDP DFlash-2 distillation foundry
    ├── FLM_DLL/                                  # dory2_npu, speculate/dflash2_*, build_dflash_q4nx, parity harness
    ├── src/                                      # AutoModel/modeling_dory2.{hpp,cpp}
    └── prebuilt/ubuntu26.04-x86_64/libdory2_npu.so
```
## 
		
	
	
		License, Attribution & Citation

- **Model Weights (`model.q4nx`, `dflash/dflash_weight.q4nx`, `dory2_draft.q4nx`, & tokenizer/template files):** Derived from [`nvidia/NVIDIA-Nemotron-Labs-Dory2.0-4B-BF16`](https://huggingface.co/nvidia/NVIDIA-Nemotron-Labs-Dory2.0-4B-BF16) (with legacy `v1.1` fallback derived from [`quantumaikr/Dory-2.0-4B-Hexa-BlockDraft`](https://huggingface.co/quantumaikr/Dory-2.0-4B-Hexa-BlockDraft)) under the [**OpenMDW-1.1 License Agreement**](https://openmdw.ai/license/1-1/) (commercial & non-commercial permissive). `dflash/` (`v2.0`) was distilled on permissive datasets (`UltraChat-200k`, `OpenHermes-2.5`, `Magicoder-OSS-Instruct-75K`, `Glaive-Function-Calling-v2`, plus on-policy `Dory2.0-4B` self-generations).
- **NPU Engine, `DFlash-2` Foundry, Converter & `AutoModel` Wrapper (`flm-extension/**`):** Released under the **MIT License**, built atop [**ROCm/FastFlowLM v1.0.17**](https://github.com/ROCm/FastFlowLM) (Copyright © Advanced Micro Devices, Inc., MIT License).
- **Authors:** André (`@ApexAurum` / `buckster123` / `buckmazzta`) & `FORGE` (CerebroCortex-RS lab).

```bibtex
@misc{nvidia2026dory2,
  title   = {One Model to Loop Them All: Elastic Latent Recurrence for Language Models},
  author  = {NVIDIA Nemotron Labs},
  year    = {2026},
  eprint  = {2610.12582},
  archivePrefix = {arXiv},
  url     = {https://huggingface.co/nvidia/NVIDIA-Nemotron-Labs-Dory2.0-4B-BF16}
}
```
- Downloads last month
  177

## Model tree for buckmazzta/Dory2.0-4B-NPU2 

Base model

[nvidia/NVIDIA-Nemotron-Labs-Dory2.0-4B-BF16](https://huggingface.co/nvidia/NVIDIA-Nemotron-Labs-Dory2.0-4B-BF16)
