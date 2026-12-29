---
source_url: https://huggingface.co/poolside/Laguna-XS-2.1/blob/main/config.json
ingested: 2026-12-28
kind: web-capture
title: "config.json · poolside/Laguna-XS-2.1 at main"
sha256: eeabc869abe4693c0658ebb70b47dac7322e899aa88274ff73b7f56c2660da2e
---
### Run this model with HF Jobs

Run `poolside/Laguna-XS-2.1` on Hugging Face's managed compute, monitor its progress, and retrieve the results when it's done.

Paste one of these prompts into your coding agent:

#### Fine-tune on my dataset

Use HF Jobs and TRL to fine-tune https://huggingface.co/poolside/Laguna-XS-2.1. Ask me which dataset to train on, then push the fine-tuned model to a new model repo. Run \`hf jobs --help\` first to learn the CLI.

#### Run batch inference

Use HF Jobs to run batch inference with https://huggingface.co/poolside/Laguna-XS-2.1 on the inputs in a mounted HF Bucket. Ask me which Bucket to use, then write the outputs back to it and keep each input ID. Run \`hf jobs --help\` first to learn the CLI.

#### Evaluate on a benchmark

Use HF Jobs to evaluate https://huggingface.co/poolside/Laguna-XS-2.1. Ask me which benchmark to run, then save the scores and the per-example results to a new dataset repo. Run \`hf jobs --help\` first to learn the CLI.

#### Quantize for lower memory use

Use HF Jobs to create a 4-bit version of https://huggingface.co/poolside/Laguna-XS-2.1. Push it to a new model repo, then reload it from there and report its memory footprint. Run \`hf jobs --help\` first to learn the CLI.

|  | { | 
|  | "architectures": \[ | 
|  | "LagunaForCausalLM" | 
|  | \], | 
|  | "auto\_map": { | 
|  | "AutoConfig": "configuration\_laguna.LagunaConfig", | 
|  | "AutoModelForCausalLM": "modeling\_laguna.LagunaForCausalLM" | 
|  | }, | 
|  | "model\_type": "laguna", | 
|  | "vocab\_size": 100352, | 
|  | "hidden\_size": 2048, | 
|  | "intermediate\_size": 8192, | 
|  | "num\_hidden\_layers": 40, | 
|  | "num\_attention\_heads": 48, | 
|  | "num\_key\_value\_heads": 8, | 
|  | "head\_dim": 128, | 
|  | "max\_position\_embeddings": 262144, | 
|  | "attention\_bias": false, | 
|  | "attention\_dropout": 0.0, | 
|  | "rms\_norm\_eps": 1e-06, | 
|  | "num\_experts": 256, | 
|  | "num\_experts\_per\_tok": 8, | 
|  | "moe\_intermediate\_size": 512, | 
|  | "shared\_expert\_intermediate\_size": 512, | 
|  | "norm\_topk\_prob": true, | 
|  | "router\_aux\_loss\_coef": 0.0, | 
|  | "decoder\_sparse\_step": 1, | 
|  | "mlp\_only\_layers": \[ | 
|  | 0 | 
|  | \], | 
|  | "bos\_token\_id": 2, | 
|  | "eos\_token\_id": \[ | 
|  | 2, | 
|  | 24 | 
|  | \], | 
|  | "pad\_token\_id": 9, | 
|  | "tie\_word\_embeddings": false, | 
|  | "use\_cache": true, | 
|  | "torch\_dtype": "bfloat16", | 
|  | "gating": "per-head", | 
|  | "sliding\_window": 512, | 
|  | "rope\_parameters": { | 
|  | "full\_attention": { | 
|  | "rope\_theta": 500000.0, | 
|  | "rope\_type": "yarn", | 
|  | "factor": 32.0, | 
|  | "original\_max\_position\_embeddings": 8192, | 
|  | "beta\_slow": 1.0, | 
|  | "beta\_fast": 64.0, | 
|  | "attention\_factor": 1.3465735902799727, | 
|  | "partial\_rotary\_factor": 0.5 | 
|  | }, | 
|  | "sliding\_attention": { | 
|  | "rope\_type": "default", | 
|  | "rope\_theta": 10000.0, | 
|  | "partial\_rotary\_factor": 1.0 | 
|  | } | 
|  | }, | 
|  | "layer\_types": \[ | 
|  | "full\_attention", | 
|  | "sliding\_attention", | 
|  | "sliding\_attention", | 
|  | "sliding\_attention", | 
|  | "full\_attention", | 
|  | "sliding\_attention", | 
|  | "sliding\_attention", | 
|  | "sliding\_attention", | 
|  | "full\_attention", | 
|  | "sliding\_attention", | 
|  | "sliding\_attention", | 
|  | "sliding\_attention", | 
|  | "full\_attention", | 
|  | "sliding\_attention", | 
|  | "sliding\_attention", | 
|  | "sliding\_attention", | 
|  | "full\_attention", | 
|  | "sliding\_attention", | 
|  | "sliding\_attention", | 
|  | "sliding\_attention", | 
|  | "full\_attention", | 
|  | "sliding\_attention", | 
|  | "sliding\_attention", | 
|  | "sliding\_attention", | 
|  | "full\_attention", | 
|  | "sliding\_attention", | 
|  | "sliding\_attention", | 
|  | "sliding\_attention", | 
|  | "full\_attention", | 
|  | "sliding\_attention", | 
|  | "sliding\_attention", | 
|  | "sliding\_attention", | 
|  | "full\_attention", | 
|  | "sliding\_attention", | 
|  | "sliding\_attention", | 
|  | "sliding\_attention", | 
|  | "full\_attention", | 
|  | "sliding\_attention", | 
|  | "sliding\_attention", | 
|  | "sliding\_attention" | 
|  | \], | 
|  | "moe\_apply\_router\_weight\_on\_input": false, | 
|  | "mlp\_layer\_types": \[ | 
|  | "dense", | 
|  | "sparse", | 
|  | "sparse", | 
|  | "sparse", | 
|  | "sparse", | 
|  | "sparse", | 
|  | "sparse", | 
|  | "sparse", | 
|  | "sparse", | 
|  | "sparse", | 
|  | "sparse", | 
|  | "sparse", | 
|  | "sparse", | 
|  | "sparse", | 
|  | "sparse", | 
|  | "sparse", | 
|  | "sparse", | 
|  | "sparse", | 
|  | "sparse", | 
|  | "sparse", | 
|  | "sparse", | 
|  | "sparse", | 
|  | "sparse", | 
|  | "sparse", | 
|  | "sparse", | 
|  | "sparse", | 
|  | "sparse", | 
|  | "sparse", | 
|  | "sparse", | 
|  | "sparse", | 
|  | "sparse", | 
|  | "sparse", | 
|  | "sparse", | 
|  | "sparse", | 
|  | "sparse", | 
|  | "sparse", | 
|  | "sparse", | 
|  | "sparse", | 
|  | "sparse", | 
|  | "sparse" | 
|  | \], | 
|  | "gating\_types": \[ | 
|  | "per\_head", | 
|  | "per\_head", | 
|  | "per\_head", | 
|  | "per\_head", | 
|  | "per\_head", | 
|  | "per\_head", | 
|  | "per\_head", | 
|  | "per\_head", | 
|  | "per\_head", | 
|  | "per\_head", | 
|  | "per\_head", | 
|  | "per\_head", | 
|  | "per\_head", | 
|  | "per\_head", | 
|  | "per\_head", | 
|  | "per\_head", | 
|  | "per\_head", | 
|  | "per\_head", | 
|  | "per\_head", | 
|  | "per\_head", | 
|  | "per\_head", | 
|  | "per\_head", | 
|  | "per\_head", | 
|  | "per\_head", | 
|  | "per\_head", | 
|  | "per\_head", | 
|  | "per\_head", | 
|  | "per\_head", | 
|  | "per\_head", | 
|  | "per\_head", | 
|  | "per\_head", | 
|  | "per\_head", | 
|  | "per\_head", | 
|  | "per\_head", | 
|  | "per\_head", | 
|  | "per\_head", | 
|  | "per\_head", | 
|  | "per\_head", | 
|  | "per\_head", | 
|  | "per\_head" | 
|  | \], | 
|  | "moe\_routed\_scaling\_factor": 2.5, | 
|  | "num\_attention\_heads\_per\_layer": \[ | 
|  | 48, | 
|  | 64, | 
|  | 64, | 
|  | 64, | 
|  | 48, | 
|  | 64, | 
|  | 64, | 
|  | 64, | 
|  | 48, | 
|  | 64, | 
|  | 64, | 
|  | 64, | 
|  | 48, | 
|  | 64, | 
|  | 64, | 
|  | 64, | 
|  | 48, | 
|  | 64, | 
|  | 64, | 
|  | 64, | 
|  | 48, | 
|  | 64, | 
|  | 64, | 
|  | 64, | 
|  | 48, | 
|  | 64, | 
|  | 64, | 
|  | 64, | 
|  | 48, | 
|  | 64, | 
|  | 64, | 
|  | 64, | 
|  | 48, | 
|  | 64, | 
|  | 64, | 
|  | 64, | 
|  | 48, | 
|  | 64, | 
|  | 64, | 
|  | 64 | 
|  | \] | 
|  | } |
