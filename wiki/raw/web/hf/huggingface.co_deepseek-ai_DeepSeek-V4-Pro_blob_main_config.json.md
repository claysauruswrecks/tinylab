---
source_url: https://huggingface.co/deepseek-ai/DeepSeek-V4-Pro/blob/main/config.json
ingested: 2026-12-28
kind: web-capture
title: "config.json · deepseek-ai/DeepSeek-V4-Pro at main"
sha256: 6f149ef16e52414702825a894deef1791842071e4306b62ee02f1bbe4cec84d5
---
### Run this model with HF Jobs

Run `deepseek-ai/DeepSeek-V4-Pro` on Hugging Face's managed compute, monitor its progress, and retrieve the results when it's done.

Paste one of these prompts into your coding agent:

#### Fine-tune on my dataset

Use HF Jobs and TRL to fine-tune https://huggingface.co/deepseek-ai/DeepSeek-V4-Pro. Ask me which dataset to train on, then push the fine-tuned model to a new model repo. Run \`hf jobs --help\` first to learn the CLI.

#### Run batch inference

Use HF Jobs to run batch inference with https://huggingface.co/deepseek-ai/DeepSeek-V4-Pro on the inputs in a mounted HF Bucket. Ask me which Bucket to use, then write the outputs back to it and keep each input ID. Run \`hf jobs --help\` first to learn the CLI.

#### Evaluate on a benchmark

Use HF Jobs to evaluate https://huggingface.co/deepseek-ai/DeepSeek-V4-Pro. Ask me which benchmark to run, then save the scores and the per-example results to a new dataset repo. Run \`hf jobs --help\` first to learn the CLI.

#### Quantize for lower memory use

Use HF Jobs to create a 4-bit version of https://huggingface.co/deepseek-ai/DeepSeek-V4-Pro. Push it to a new model repo, then reload it from there and report its memory footprint. Run \`hf jobs --help\` first to learn the CLI.

|  | { | 
|  | "architectures": \[ | 
|  | "DeepseekV4ForCausalLM" | 
|  | \], | 
|  | "attention\_bias": false, | 
|  | "attention\_dropout": 0.0, | 
|  | "bos\_token\_id": 0, | 
|  | "eos\_token\_id": 1, | 
|  | "expert\_dtype": "fp4", | 
|  | "hc\_eps": 1e-06, | 
|  | "hc\_mult": 4, | 
|  | "hc\_sinkhorn\_iters": 20, | 
|  | "head\_dim": 512, | 
|  | "hidden\_act": "silu", | 
|  | "hidden\_size": 7168, | 
|  | "index\_head\_dim": 128, | 
|  | "index\_n\_heads": 64, | 
|  | "index\_topk": 1024, | 
|  | "initializer\_range": 0.02, | 
|  | "max\_position\_embeddings": 1048576, | 
|  | "model\_type": "deepseek\_v4", | 
|  | "moe\_intermediate\_size": 3072, | 
|  | "n\_routed\_experts": 384, | 
|  | "n\_shared\_experts": 1, | 
|  | "norm\_topk\_prob": true, | 
|  | "num\_attention\_heads": 128, | 
|  | "num\_experts\_per\_tok": 6, | 
|  | "num\_hidden\_layers": 61, | 
|  | "num\_hash\_layers": 3, | 
|  | "num\_key\_value\_heads": 1, | 
|  | "num\_nextn\_predict\_layers": 1, | 
|  | "o\_groups": 16, | 
|  | "o\_lora\_rank": 1024, | 
|  | "q\_lora\_rank": 1536, | 
|  | "qk\_rope\_head\_dim": 64, | 
|  | "quantization\_config": { | 
|  | "activation\_scheme": "dynamic", | 
|  | "fmt": "e4m3", | 
|  | "quant\_method": "fp8", | 
|  | "scale\_fmt": "ue8m0", | 
|  | "weight\_block\_size": \[ | 
|  | 128, | 
|  | 128 | 
|  | \] | 
|  | }, | 
|  | "rms\_norm\_eps": 1e-06, | 
|  | "rope\_scaling": { | 
|  | "beta\_fast": 32, | 
|  | "beta\_slow": 1, | 
|  | "factor": 16, | 
|  | "original\_max\_position\_embeddings": 65536, | 
|  | "type": "yarn" | 
|  | }, | 
|  | "rope\_theta": 10000, | 
|  | "routed\_scaling\_factor": 2.5, | 
|  | "scoring\_func": "sqrtsoftplus", | 
|  | "sliding\_window": 128, | 
|  | "swiglu\_limit": 10.0, | 
|  | "tie\_word\_embeddings": false, | 
|  | "topk\_method": "noaux\_tc", | 
|  | "torch\_dtype": "bfloat16", | 
|  | "transformers\_version": "4.57.1", | 
|  | "use\_cache": true, | 
|  | "vocab\_size": 129280, | 
|  | "compress\_rope\_theta": 160000, | 
|  | "compress\_ratios": \[128, 128, 4, 128, 4, 128, 4, 128, 4, 128, 4, 128, 4, 128, 4, 128, 4, 128, 4, 128, 4, 128, 4, 128, 4, 128, 4, 128, 4, 128, 4, 128, 4, 128, 4, 128, 4, 128, 4, 128, 4, 128, 4, 128, 4, 128, 4, 128, 4, 128, 4, 128, 4, 128, 4, 128, 4, 128, 4, 128, 4, 0\] | 
|  | } |
