---
source_url: https://huggingface.co/Ash-Eriga/Qwen4-35B-A3B-Thinkingless
ingested: 2026-12-28
kind: web-capture
title: "Ash-Eriga/Qwen4-35B-A3B-Thinkingless"
sha256: 974ab38f475ab6494a7d2921d0af5602bb72feb3b82a6de136cd1bba3a7963c3
---
[Collection of models made by me to be thinking less • 5 items • Updated  •  2](https://huggingface.co/collections/Ash-Eriga/thinkingless-models)

### Run this model with HF Jobs

Run `Ash-Eriga/Qwen4-35B-A3B-Thinkingless` on Hugging Face's managed compute, monitor its progress, and retrieve the results when it's done.

Paste one of these prompts into your coding agent:

#### Fine-tune on my dataset

Use HF Jobs and TRL to fine-tune https://huggingface.co/Ash-Eriga/Qwen4-35B-A3B-Thinkingless. Ask me which dataset to train on, then push the fine-tuned model to a new model repo. Run \`hf jobs --help\` first to learn the CLI.

#### Run batch inference

Use HF Jobs to run batch inference with https://huggingface.co/Ash-Eriga/Qwen4-35B-A3B-Thinkingless on the inputs in a mounted HF Bucket. Ask me which Bucket to use, then write the outputs back to it and keep each input ID. Run \`hf jobs --help\` first to learn the CLI.

#### Evaluate on a benchmark

Use HF Jobs to evaluate https://huggingface.co/Ash-Eriga/Qwen4-35B-A3B-Thinkingless. Ask me which benchmark to run, then save the scores and the per-example results to a new dataset repo. Run \`hf jobs --help\` first to learn the CLI.

#### Quantize for lower memory use

Use HF Jobs to create a 4-bit version of https://huggingface.co/Ash-Eriga/Qwen4-35B-A3B-Thinkingless. Push it to a new model repo, then reload it from there and report its memory footprint. Run \`hf jobs --help\` first to learn the CLI.

# 
		
	
	
		Qwen4-35B-A3B-Thinkingless

**Qwen4-35B-A3B-Thinkingless** is a faster-reasoning variant of [`Qwen/Qwen4-35B-A3B`](https://huggingface.co/Qwen/Qwen4-35B-A3B) created via **zero-training Weight-Space Programming (WSP)**. The edit is merged directly into the BF16 model weights for drop-in serving — with standalone PEFT and GGUF adapters also included in `adapters/`.

- **Stronger low-token Pareto efficiency:** at `reasoning_effort = high`, Thinkingless reaches **`84.85%`** on GPQA-Diamond (`n = 198`, BF16, `64k` cap) in **`4,423`** mean total tokens — outperforming `Base · low` (`82.32%` at `5,670t`) by `+2.53pp` with `-22.0%` fewer tokens, while cutting `-36.1%` tokens vs `Base · high` (`87.37%` at `6,921t`, `p = 0.359`).
- **Seven layers out of forty. Zero training:** a closed-form rank-1 update across 7 `shared_expert.down_proj` layers (`L = 22, 23, 24, 26, 27, 29, 30`). No SFT, no DPO, no RL.
- **Drop-in model + standalone adapters:** serve `Ash-Eriga/Qwen4-35B-A3B-Thinkingless` directly in `vLLM`, `SGLang`, or `transformers`, or load the optional adapters in `adapters/` on top of base `Qwen4-35B-A3B`.

## 
		
	
	
		Model details

| Property | Specification | 
|---|---|
| **Base model** | [Qwen/Qwen4-35B-A3B](https://huggingface.co/Qwen/Qwen4-35B-A3B) (35B total / 3B active MoE, 40 layers) | 
| **Edit** | Stage-ramped rank-1 WSP on 7 `shared_expert.down_proj` matrices (`L = 22, 23, 24, 26, 27, 29, 30`) · 0 gradient steps | 
| **Recommended effort** | `reasoning_effort = "high"` (`temperature=1.0`, `top_p=0.95`, `top_k=20`) | 
| **License** | [Apache 2.0](https://huggingface.co/Ash-Eriga/LICENSE) | 

## 
		
	
	
		Performance

Evaluated in full **BF16** with paired seeds across all native reasoning efforts (`low`, `high`, `xhigh`).

## 
		
	
	
		Inference

### 
		
	
	
		Merged BF16 (`vLLM` / `Transformers`)

```bash
vllm serve Ash-Eriga/Qwen4-35B-A3B-Thinkingless --dtype bfloat16
```
```python
from transformers import AutoModelForImageTextToText, AutoTokenizer
model_id = "Ash-Eriga/Qwen4-35B-A3B-Thinkingless"
tokenizer = AutoTokenizer.from_pretrained(model_id)
model = AutoModelForImageTextToText.from_pretrained(model_id, dtype="bfloat16", device_map="auto")
```
### 
		
	
	
		Quantized GGUF (`llama.cpp`)

Ready-to-run quantized GGUF checkpoints (`IQ3_XS` through `Q8_0`, plus `mmproj-BF16`) are available at **[Ash-Eriga/Qwen4-35B-A3B-Thinkingless-GGUF](https://huggingface.co/Ash-Eriga/Qwen4-35B-A3B-Thinkingless-GGUF)**:

```bash
llama-server -m Qwen4-35B-A3B-Thinkingless-Q4_K_M.gguf --reasoning-format deepseek
```
### 
		
	
	
		Optional standalone adapters (`adapters/`)

- **`llama.cpp` (GGUF, `72 KB`):**```
llama-server -m Qwen4-35B-A3B-Q4_K_M.gguf \
  --lora-scaled adapters/thinkingless_lora.gguf:2.0 \
  --reasoning-format deepseek
```
- **`transformers` / `peft` (`283 KB`, scale pre-baked):** `PeftModel.from_pretrained(base, "Ash-Eriga/Qwen4-35B-A3B-Thinkingless", subfolder="adapters/peft")`
- **Orthogonal control (`72 KB`):** `adapters/thinkingless_control.gguf` (norm-matched ablation control).

## 
		
	
	
		Method

Thinkingless applies a closed-form rank-1 weight update to 7 `shared_expert.down_proj` matrices (`L = 22, 23, 24, 26, 27, 29, 30`) with zero training. The update is constrained to stay silent during prompt reading, early reasoning, and answer generation, activating only toward the late-stage `</think>` closing direction.

Without a single gradient step, it reaches `84.85%` at `4,423` mean total tokens on GPQA-Diamond — comparable to full-finetune reasoning compression ([`ThinkingCap-Qwen4-35B-A3B`](https://huggingface.co/bottlecapai/ThinkingCap-Qwen4-35B-A3B): `84.22%` at `4,009t`).

## 
		
	
	
		Citation

```bibtex
@misc{eriga2026qwen4thinkingless,
  title  = {Qwen4-35B-A3B-Thinkingless: Zero-Training Weight-Space Programming for Reasoning Efficiency},
  author = {Ash Eriga},
  year   = {2026},
  url    = {https://huggingface.co/Ash-Eriga/Qwen4-35B-A3B-Thinkingless}
}
```
- Downloads last month
  2,236
