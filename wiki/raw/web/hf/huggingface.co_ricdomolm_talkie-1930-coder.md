---
source_url: https://huggingface.co/ricdomolm/talkie-1930-coder
ingested: 2026-12-28
kind: web-capture
title: "ricdomolm/talkie-1930-coder"
sha256: a6471d2065ff0d3430294f6b561977449c5a38dabf4e7032afaec33d1e0c2465
---
[Fine-tuning the Talkie 13B 1930 model on agentic trajectories • 4 items • Updated  •  4](https://huggingface.co/collections/ricdomolm/1930-coder)

### Run this model with HF Jobs

Run `ricdomolm/talkie-1930-coder` on Hugging Face's managed compute, monitor its progress, and retrieve the results when it's done.

Paste one of these prompts into your coding agent:

#### Fine-tune on my dataset

Use HF Jobs and TRL to fine-tune https://huggingface.co/ricdomolm/talkie-1930-coder. Ask me which dataset to train on, then push the fine-tuned model to a new model repo. Run \`hf jobs --help\` first to learn the CLI.

#### Run batch inference

Use HF Jobs to run batch inference with https://huggingface.co/ricdomolm/talkie-1930-coder on the inputs in a mounted HF Bucket. Ask me which Bucket to use, then write the outputs back to it and keep each input ID. Run \`hf jobs --help\` first to learn the CLI.

#### Evaluate on a benchmark

Use HF Jobs to evaluate https://huggingface.co/ricdomolm/talkie-1930-coder. Ask me which benchmark to run, then save the scores and the per-example results to a new dataset repo. Run \`hf jobs --help\` first to learn the CLI.

#### Quantize for lower memory use

Use HF Jobs to create a 4-bit version of https://huggingface.co/ricdomolm/talkie-1930-coder. Push it to a new model repo, then reload it from there and report its memory footprint. Run \`hf jobs --help\` first to learn the CLI.

# 
		
	
	
		talkie-1930-coder

13B model fine-tuned on agentic software-engineering trajectories from
[SWE-smith](https://github.com/SWE-bench/SWE-smith), starting from the
`talkie-1930` base. Tuned for the
[mini-swe-agent](https://github.com/SWE-bench/mini-swe-agent) interaction
format.

## 
		
	
	
		SWE-bench-Verified-Working-Harbor pass@1

| metric | value | 
|---|---|
| **pass@1** (n=5 independent eval runs) | **4.48% ± 0.69 pp** | 
| per-run resolved (out of 446) | 23, 18, 20, 23, 16 | 

Eval pipeline: vLLM (`--model-impl transformers --max-model-len 32768 --dtype bfloat16`) → mini-swe-agent (`mini-extra swebench`, temperature 0.7,
`max_tokens=4096`), graded with the swebench harness against
`ricdomolm/SWE-bench_Verified-Working-Harbor`.

## 
		
	
	
		Training recipe

| Base model | `talkie-1930-13b-base` | 
| Dataset | `talkie-1930-swe-100k-64k` (100k SWE-smith trajectories, packed at 64k) | 
| Trainer | TRL `SFTTrainer` via `accelerate` (8× A100) | 
| Optimizer | `adamw_torch_fused`, β=(0.9, 0.95), ε=1e-8 | 
| LR | 2e-5, `cosine_with_min_lr`, warmup 3% | 
| Precision | bf16 | 
| Weight decay | 0.1 | 
| Max grad norm | 30 | 
| Max length | 65,536 | 
| Packing | `bfd` + padding-free | 
| Loss | `completion_only_loss=1` (loss only on assistant tokens) | 
| Steps | 2,016 (this is ckpt-2000) | 

## 
		
	
	
		Usage

This model uses custom modeling code (`modeling_talkie.py`,
`configuration_talkie.py`). Load with `trust_remote_code=True`:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer
model = AutoModelForCausalLM.from_pretrained(
    "ricdomolm/talkie-1930-coder",
    trust_remote_code=True,
    torch_dtype="bfloat16",
)
tokenizer = AutoTokenizer.from_pretrained("ricdomolm/talkie-1930-coder")
```
For agentic eval, serve with vLLM and drive with mini-swe-agent:

```bash
vllm serve ricdomolm/talkie-1930-coder \
    --model-impl transformers --max-model-len 32768 --dtype bfloat16
```
## 
		
	
	
		Companion model

[`ricdomolm/talkie-web-coder`](https://huggingface.co/ricdomolm/talkie-web-coder)
— same recipe, same SFT data, but starting from a base model pre-trained
on web-style data. Reaches 5.75% ± 1.04 pp on the same eval (n=3).

- Downloads last month
  30

## Model tree for ricdomolm/talkie-1930-coder 

Base model

[talkie-lm/talkie-1930-13b-base](https://huggingface.co/talkie-lm/talkie-1930-13b-base)
