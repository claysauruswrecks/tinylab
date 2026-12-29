---
source_url: https://huggingface.co/domyn/Domyn-Edge-Base/blob/main/config.json
ingested: 2026-12-28
kind: web-capture
title: "config.json · domyn/Domyn-Edge-Base at main"
sha256: d759e1b054d40f80ae46f1b77563f9ef412d942e2b5ef568849512cdd99e1e7a
---
### Run this model with HF Jobs

Run `domyn/Domyn-Edge-Base` on Hugging Face's managed compute, monitor its progress, and retrieve the results when it's done.

Paste one of these prompts into your coding agent:

#### Fine-tune on my dataset

Use HF Jobs and TRL to fine-tune https://huggingface.co/domyn/Domyn-Edge-Base. Ask me which dataset to train on, then push the fine-tuned model to a new model repo. Run \`hf jobs --help\` first to learn the CLI.

#### Run batch inference

Use HF Jobs to run batch inference with https://huggingface.co/domyn/Domyn-Edge-Base on the inputs in a mounted HF Bucket. Ask me which Bucket to use, then write the outputs back to it and keep each input ID. Run \`hf jobs --help\` first to learn the CLI.

#### Evaluate on a benchmark

Use HF Jobs to evaluate https://huggingface.co/domyn/Domyn-Edge-Base. Ask me which benchmark to run, then save the scores and the per-example results to a new dataset repo. Run \`hf jobs --help\` first to learn the CLI.

#### Quantize for lower memory use

Use HF Jobs to create a 4-bit version of https://huggingface.co/domyn/Domyn-Edge-Base. Push it to a new model repo, then reload it from there and report its memory footprint. Run \`hf jobs --help\` first to learn the CLI.

|  | { | 
|  | "architectures": \[ | 
|  | "DomynEdgeForCausalLM" | 
|  | \], | 
|  | "attention\_dropout": 0.0, | 
|  | "auto\_map": { | 
|  | "AutoConfig": "configuration\_domynedge.DomynEdgeConfig", | 
|  | "AutoModel": "modeling\_domynedge.DomynEdgeModel", | 
|  | "AutoModelForCausalLM": "modeling\_domynedge.DomynEdgeForCausalLM" | 
|  | }, | 
|  | "dtype": "bfloat16", | 
|  | "hidden\_act": "silu", | 
|  | "hidden\_size": 2560, | 
|  | "intermediate\_size": 9728, | 
|  | "max\_position\_embeddings": 262144, | 
|  | "model\_type": "domynedge", | 
|  | "num\_attention\_heads": 32, | 
|  | "num\_hidden\_layers": 36, | 
|  | "num\_key\_value\_heads": 8, | 
|  | "rms\_norm\_eps": 1e-06, | 
|  | "position\_layers": \[ | 
|  | "nope", | 
|  | "nope", | 
|  | "rope", | 
|  | "rope", | 
|  | "rope", | 
|  | "nope", | 
|  | "rope", | 
|  | "rope", | 
|  | "rope", | 
|  | "nope", | 
|  | "rope", | 
|  | "rope", | 
|  | "rope", | 
|  | "nope", | 
|  | "rope", | 
|  | "rope", | 
|  | "rope", | 
|  | "nope", | 
|  | "rope", | 
|  | "rope", | 
|  | "rope", | 
|  | "nope", | 
|  | "rope", | 
|  | "rope", | 
|  | "rope", | 
|  | "nope", | 
|  | "rope", | 
|  | "rope", | 
|  | "rope", | 
|  | "nope", | 
|  | "rope", | 
|  | "rope", | 
|  | "rope", | 
|  | "nope", | 
|  | "nope", | 
|  | "nope" | 
|  | \], | 
|  | "window\_sizes": \[ | 
|  | \[ | 
|  | -1, | 
|  | 0 | 
|  | \], | 
|  | \[ | 
|  | -1, | 
|  | 0 | 
|  | \], | 
|  | \[ | 
|  | 1024, | 
|  | 0 | 
|  | \], | 
|  | \[ | 
|  | 1024, | 
|  | 0 | 
|  | \], | 
|  | \[ | 
|  | 1024, | 
|  | 0 | 
|  | \], | 
|  | \[ | 
|  | -1, | 
|  | 0 | 
|  | \], | 
|  | \[ | 
|  | 1024, | 
|  | 0 | 
|  | \], | 
|  | \[ | 
|  | 1024, | 
|  | 0 | 
|  | \], | 
|  | \[ | 
|  | 1024, | 
|  | 0 | 
|  | \], | 
|  | \[ | 
|  | -1, | 
|  | 0 | 
|  | \], | 
|  | \[ | 
|  | 1024, | 
|  | 0 | 
|  | \], | 
|  | \[ | 
|  | 1024, | 
|  | 0 | 
|  | \], | 
|  | \[ | 
|  | 1024, | 
|  | 0 | 
|  | \], | 
|  | \[ | 
|  | -1, | 
|  | 0 | 
|  | \], | 
|  | \[ | 
|  | 1024, | 
|  | 0 | 
|  | \], | 
|  | \[ | 
|  | 1024, | 
|  | 0 | 
|  | \], | 
|  | \[ | 
|  | 1024, | 
|  | 0 | 
|  | \], | 
|  | \[ | 
|  | -1, | 
|  | 0 | 
|  | \], | 
|  | \[ | 
|  | 1024, | 
|  | 0 | 
|  | \], | 
|  | \[ | 
|  | 1024, | 
|  | 0 | 
|  | \], | 
|  | \[ | 
|  | 1024, | 
|  | 0 | 
|  | \], | 
|  | \[ | 
|  | -1, | 
|  | 0 | 
|  | \], | 
|  | \[ | 
|  | 1024, | 
|  | 0 | 
|  | \], | 
|  | \[ | 
|  | 1024, | 
|  | 0 | 
|  | \], | 
|  | \[ | 
|  | 1024, | 
|  | 0 | 
|  | \], | 
|  | \[ | 
|  | -1, | 
|  | 0 | 
|  | \], | 
|  | \[ | 
|  | 1024, | 
|  | 0 | 
|  | \], | 
|  | \[ | 
|  | 1024, | 
|  | 0 | 
|  | \], | 
|  | \[ | 
|  | 1024, | 
|  | 0 | 
|  | \], | 
|  | \[ | 
|  | -1, | 
|  | 0 | 
|  | \], | 
|  | \[ | 
|  | 1024, | 
|  | 0 | 
|  | \], | 
|  | \[ | 
|  | 1024, | 
|  | 0 | 
|  | \], | 
|  | \[ | 
|  | 1024, | 
|  | 0 | 
|  | \], | 
|  | \[ | 
|  | -1, | 
|  | 0 | 
|  | \], | 
|  | \[ | 
|  | -1, | 
|  | 0 | 
|  | \], | 
|  | \[ | 
|  | -1, | 
|  | 0 | 
|  | \] | 
|  | \], | 
|  | "layer\_types": \[ | 
|  | "full\_attention", | 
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
|  | "full\_attention", | 
|  | "full\_attention" | 
|  | \], | 
|  | "sliding\_window": 1025, | 
|  | "head\_sizes": \[ | 
|  | 256, | 
|  | 256, | 
|  | 64, | 
|  | 64, | 
|  | 64, | 
|  | 256, | 
|  | 64, | 
|  | 64, | 
|  | 64, | 
|  | 256, | 
|  | 64, | 
|  | 64, | 
|  | 64, | 
|  | 256, | 
|  | 64, | 
|  | 64, | 
|  | 64, | 
|  | 256, | 
|  | 64, | 
|  | 64, | 
|  | 64, | 
|  | 256, | 
|  | 64, | 
|  | 64, | 
|  | 64, | 
|  | 256, | 
|  | 64, | 
|  | 64, | 
|  | 64, | 
|  | 256, | 
|  | 64, | 
|  | 64, | 
|  | 64, | 
|  | 256, | 
|  | 256, | 
|  | 256 | 
|  | \], | 
|  | "tie\_word\_embeddings": true, | 
|  | "transformers\_version": "5.8.1", | 
|  | "use\_cache": true, | 
|  | "vocab\_size": 115272, | 
|  | "rope\_parameters": { | 
|  | "rope\_type": "default", | 
|  | "rope\_theta": 10000.0 | 
|  | } | 
|  | } |
