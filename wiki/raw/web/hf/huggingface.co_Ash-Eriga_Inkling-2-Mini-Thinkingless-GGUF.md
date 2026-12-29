---
source_url: https://huggingface.co/Ash-Eriga/Inkling-2-Mini-Thinkingless-GGUF
ingested: 2026-12-28
kind: web-capture
title: "Ash-Eriga/Inkling-2-Mini-Thinkingless-GGUF"
sha256: 385d99f0b0cabdb141d8ce5f1f0e607978eff715f9c9307bac206a1d5946be80
---
[Collection of models made by me to be thinking less • 5 items • Updated  •  2](https://huggingface.co/collections/Ash-Eriga/thinkingless-models)

# 
		
	
	
		Inkling-2-Mini-Thinkingless (GGUF)

Quantized GGUF exports of **[`Ash-Eriga/Inkling-2-Mini-Thinkingless`](https://huggingface.co/Ash-Eriga/Inkling-2-Mini-Thinkingless)** (the merged, zero-training Weight-Space Programming variant of `thinkingmachines/Inkling-2-Mini`).

In all 12 GGUF quantizations, the 5 Thinkingless rank-1 attention layers (`blk.{0,11,12,16,17}.attn_output.weight`) are kept in exact **BF16** so the weight-space update is preserved without quantization loss.

## 
		
	
	
		Available Files

| File | Quantization | Size | Notes | 
|---|---|---|---|
| `Inkling-2-Mini-Thinkingless-IQ3_XS.gguf` | `IQ3_XS` | `11.25 GiB` | Ultra-compact 3-bit ( `calibration-v6` imatrix, Thinkingless layers in `BF16`) | 
| `Inkling-2-Mini-Thinkingless-Q3_K_S.gguf` | `Q3_K_S` | `11.80 GiB` | Compact 3-bit ( `calibration-v6` imatrix, Thinkingless layers in `BF16`) | 
| `Inkling-2-Mini-Thinkingless-IQ3_M.gguf` | `IQ3_M` | `12.06 GiB` | Balanced 3-bit ( `calibration-v6` imatrix, Thinkingless layers in `BF16`) | 
| `Inkling-2-Mini-Thinkingless-Q3_K_M.gguf` | `Q3_K_M` | `12.83 GiB` | High-quality 3-bit ( `calibration-v6` imatrix, Thinkingless layers in `BF16`) | 
| `Inkling-2-Mini-Thinkingless-IQ4_XS.gguf` | `IQ4_XS` | `13.44 GiB` | Compact 4-bit ( `calibration-v6` imatrix, Thinkingless layers in `BF16`) | 
| `Inkling-2-Mini-Thinkingless-Q4_K_S.gguf` | `Q4_K_S` | `15.01 GiB` | Fast 4-bit ( `calibration-v6` imatrix, Thinkingless layers in `BF16`) | 
| `Inkling-2-Mini-Thinkingless-Q4_K_M.gguf` | `Q4_K_M` | `16.33 GiB` | Recommended general-purpose 4-bit ( `calibration-v6` imatrix, Thinkingless layers in `BF16`) | 
| `Inkling-2-Mini-Thinkingless-NVFP4.gguf` | `NVFP4` | `16.45 GiB` | **Recommended (native):** original `NVFP4` experts (`L0–19`), `Q8_0` elsewhere, Thinkingless layers in `BF16` | 
| `Inkling-2-Mini-Thinkingless-IQ4_NL.gguf` | `IQ4_NL` | `16.45 GiB` | `ggml-org` recipe: `IQ4_NL` experts (`L0–19`), `Q8_0` elsewhere, Thinkingless layers in `BF16` | 
| `Inkling-2-Mini-Thinkingless-Q5_K_M.gguf` | `Q5_K_M` | `18.58 GiB` | High-quality 5-bit ( `calibration-v6` imatrix, Thinkingless layers in `BF16`) | 
| `Inkling-2-Mini-Thinkingless-Q6_K.gguf` | `Q6_K` | `21.92 GiB` | Near-lossless 6-bit ( `calibration-v6` imatrix, Thinkingless layers in `BF16`) | 
| `Inkling-2-Mini-Thinkingless-Q8_0.gguf` | `Q8_0` | `25.94 GiB` | Reference 8-bit (Thinkingless layers in `BF16`) | 
| `mmproj-Inkling-2-Mini-Thinkingless-BF16.gguf` | `BF16` | `612.1 MiB` | Multimodal vision projector (full precision) | 
| `mmproj-Inkling-2-Mini-Thinkingless-Q8_0.gguf` | `Q8_0` | `329.9 MiB` | Multimodal vision projector (8-bit) | 
| `dspark-Inkling-2-Mini-Thinkingless-Q8_0.gguf` | `Q8_0` | `385.4 MiB` | Optional `dspark` speculative decoding draft model | 
| `adapters/thinkingless_lora.gguf` | `F32` LoRA | `106.0 KiB` | Exact rank-1 F32 Thinkingless adapter ( `--lora` on any base Inkling-2-Mini GGUF) | 
| `adapters/thinkingless_control.gguf` | `F32` LoRA | `106.0 KiB` | Norm-matched orthogonal causal control adapter | 

## 
		
	
	
		Usage (`llama.cpp`)

Requires a `llama.cpp` build with `inkling2_loop` support (`b13721` or newer). Reasoning depth is controlled via `reasoning_effort` (`none`, `minimal`, `low`, `medium`, `high` default, `xhigh` / `max`, or `0.0`–`0.99`).

### 
		
	
	
		Quick start (`NVFP4` or `Q4_K_M`)

```bash
llama-server \
  -hf Ash-Eriga/Inkling-2-Mini-Thinkingless-GGUF:NVFP4 \
  --jinja \
  --temp 1.0 --top-p 1.0
```
Or with local files and vision (`mmproj`):

```bash
llama-server \
  -m Inkling-2-Mini-Thinkingless-Q4_K_M.gguf \
  --mmproj mmproj-Inkling-2-Mini-Thinkingless-BF16.gguf \
  --jinja \
  --temp 1.0 --top-p 1.0
```
### 
		
	
	
		Standalone F32 LoRA on any base GGUF

To apply Thinkingless dynamically on top of an unmodified base checkpoint (e.g., `ggml-org/Inkling-2-Mini-GGUF`):

```bash
llama-server \
  -m Inkling-2-Mini-Q8_0.gguf \
  --lora adapters/thinkingless_lora.gguf \
  --jinja \
  --temp 1.0 --top-p 1.0
```
## 
		
	
	
		Calibration Credit

All `imatrix`-calibrated quantizations (`IQ3_XS` through `Q6_K`) used the `calibration-v6` conversational importance matrix (`imatrix.gguf`) from **[`ggml-org/Inkling-2-Mini-GGUF`](https://huggingface.co/ggml-org/Inkling-2-Mini-GGUF)** — credit to **ggml-org**, **bartowski**, **kalomaze**, and **Dampf** for the calibration corpus and `inkling2_loop` support.

See the main model card at **[`Ash-Eriga/Inkling-2-Mini-Thinkingless`](https://huggingface.co/Ash-Eriga/Inkling-2-Mini-Thinkingless)** for full 6-effort GPQA-Diamond (`64k`) and LiveCodeBench v6 benchmarks.

- Downloads last month
  15,468

[Log In](https://huggingface.co/login)to add your hardware

## Model tree for Ash-Eriga/Inkling-2-Mini-Thinkingless-GGUF 

Base model

[thinkingmachines/Inkling-2-Mini-Base](https://huggingface.co/thinkingmachines/Inkling-2-Mini-Base)

[thinkingmachines/Inkling-2-Mini](https://huggingface.co/thinkingmachines/Inkling-2-Mini)

[Ash-Eriga/Inkling-2-Mini-Thinkingless](https://huggingface.co/Ash-Eriga/Inkling-2-Mini-Thinkingless)
