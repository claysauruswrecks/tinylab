---
source_url: https://huggingface.co/Nanbeige/Nanbeige4.1-3B/blob/main/config.json
ingested: 2026-12-28
kind: web-capture
title: "config.json · Nanbeige/Nanbeige4.1-3B at main"
sha256: a0a668ceff5fda8460fe4057d352ecb203e31bfccbb749c159371502460c942f
---
### Run this model with HF Jobs

Run `Nanbeige/Nanbeige4.1-3B` on Hugging Face's managed compute, monitor its progress, and retrieve the results when it's done.

Paste one of these prompts into your coding agent:

#### Fine-tune on my dataset

Use HF Jobs and TRL to fine-tune https://huggingface.co/Nanbeige/Nanbeige4.1-3B. Ask me which dataset to train on, then push the fine-tuned model to a new model repo. Run \`hf jobs --help\` first to learn the CLI.

#### Run batch inference

Use HF Jobs to run batch inference with https://huggingface.co/Nanbeige/Nanbeige4.1-3B on the inputs in a mounted HF Bucket. Ask me which Bucket to use, then write the outputs back to it and keep each input ID. Run \`hf jobs --help\` first to learn the CLI.

#### Evaluate on a benchmark

Use HF Jobs to evaluate https://huggingface.co/Nanbeige/Nanbeige4.1-3B. Ask me which benchmark to run, then save the scores and the per-example results to a new dataset repo. Run \`hf jobs --help\` first to learn the CLI.

#### Quantize for lower memory use

Use HF Jobs to create a 4-bit version of https://huggingface.co/Nanbeige/Nanbeige4.1-3B. Push it to a new model repo, then reload it from there and report its memory footprint. Run \`hf jobs --help\` first to learn the CLI.

|  | { | 
|  | "architectures": \[ | 
|  | "LlamaForCausalLM" | 
|  | \], | 
|  | "attention\_bias": false, | 
|  | "attention\_dropout": 0.0, | 
|  | "bos\_token\_id": 166100, | 
|  | "dtype": "bfloat16", | 
|  | "embd\_pdrop": 0.0, | 
|  | "eos\_token\_id": 166101, | 
|  | "head\_dim": 128, | 
|  | "hidden\_act": "silu", | 
|  | "hidden\_size": 2560, | 
|  | "initializer\_range": 0.02, | 
|  | "intermediate\_size": 10496, | 
|  | "max\_position\_embeddings": 262144, | 
|  | "mlp\_bias": false, | 
|  | "model\_type": "llama", | 
|  | "num\_attention\_heads": 20, | 
|  | "num\_hidden\_layers": 32, | 
|  | "num\_key\_value\_heads": 4, | 
|  | "pad\_token\_id": 0, | 
|  | "pretraining\_tp": 1, | 
|  | "resid\_pdrop": 0.0, | 
|  | "rms\_norm\_eps": 1e-05, | 
|  | "rope\_scaling": null, | 
|  | "rope\_theta": 70000000, | 
|  | "tie\_word\_embeddings": false, | 
|  | "torch\_dtype": "bfloat16", | 
|  | "transformers\_version": "4.51.3", | 
|  | "use\_cache": true, | 
|  | "vocab\_size": 166144 | 
|  | } |
