---
source_url: https://huggingface.co/littlelearner/littlelearner-5b-base
ingested: 2026-12-28
kind: web-capture
title: "littlelearner/littlelearner-5b-base"
sha256: d65811d326948ab065f2890d14b7de8aabb50b6ca3863e1882c8d7dea8dd288a
---
[Paper • 2608.13545 • Published  •  10](https://huggingface.co/papers/2608.13545) 

### Run this model with HF Jobs

Run `littlelearner/littlelearner-5b-base` on Hugging Face's managed compute, monitor its progress, and retrieve the results when it's done.

Paste one of these prompts into your coding agent:

#### Fine-tune on my dataset

Use HF Jobs and TRL to fine-tune https://huggingface.co/littlelearner/littlelearner-5b-base. Ask me which dataset to train on, then push the fine-tuned model to a new model repo. Run \`hf jobs --help\` first to learn the CLI.

#### Run batch inference

Use HF Jobs to run batch inference with https://huggingface.co/littlelearner/littlelearner-5b-base on the inputs in a mounted HF Bucket. Ask me which Bucket to use, then write the outputs back to it and keep each input ID. Run \`hf jobs --help\` first to learn the CLI.

#### Evaluate on a benchmark

Use HF Jobs to evaluate https://huggingface.co/littlelearner/littlelearner-5b-base. Ask me which benchmark to run, then save the scores and the per-example results to a new dataset repo. Run \`hf jobs --help\` first to learn the CLI.

#### Quantize for lower memory use

Use HF Jobs to create a 4-bit version of https://huggingface.co/littlelearner/littlelearner-5b-base. Push it to a new model repo, then reload it from there and report its memory footprint. Run \`hf jobs --help\` first to learn the CLI.

# 
		
	
	
		littlelearner-5b-base

5B K-5-bounded base model (pretraining only).

Part of the [**LittleLearner**](https://arxiv.org/abs/2608.13545) scale-up study (*pedagogically-controlled knowledge exposure*): Qwen3 dense LMs trained on a corpus filtered to U.S. K-5 material (**bounded**) vs an unfiltered FineWeb-Edu corpus (**unbounded**), to measure what an interpretable knowledge boundary costs and grants.

## 
		
	
	
		Model

- **Architecture:** Qwen3 dense (`Qwen3ForCausalLM`).
- **Size:** 5.04B params, hidden 3072, 44 layers, 24 query / 8 KV heads, FFN 9216. **Context:** 4096.
- **Tokenizer:** custom 64k byte-level BPE with per-digit splitting (ChatML special tokens).
- **Pretraining:** 88B tokens on K-5 **LittleCurriculum** (FineWeb-Edu filtered to U.S. grades K-5). WSD schedule, sharded Muon, MXFP8, Megatron-Core on 8xB200.

## 
		
	
	
		Evaluation

- In-domain bits-per-byte (BPB): **0.536**.

## 
		
	
	
		Usage

```python
# transformers (completion)
from transformers import AutoModelForCausalLM, AutoTokenizer
repo = "manueldeprada/littlelearner-5b-bounded-base"
tok = AutoTokenizer.from_pretrained(repo)
model = AutoModelForCausalLM.from_pretrained(repo, dtype="bfloat16", device_map="cuda")
ids = tok("The sum of 2 and 3 is", return_tensors="pt").to(model.device)
print(tok.decode(model.generate(**ids)[0], skip_special_tokens=True))
```
```python
# vLLM
from vllm import LLM
llm = LLM("manueldeprada/littlelearner-5b-bounded-base")
print(llm.generate(["The sum of 2 and 3 is"])[0].outputs[0].text)
```
- Downloads last month
  51
