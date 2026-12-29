---
source_url: https://huggingface.co/amd/Instella-MoE-16B-A3B-Base/blob/main/config.json
ingested: 2026-12-28
kind: web-capture
title: "config.json · amd/Instella-MoE-16B-A3B-Base at main"
sha256: d00215758eb310a9ab5b8afb952faebe5dc9321bd6fd38cbc15ab0dc2609f403
---
### Run this model with HF Jobs

Run `amd/Instella-MoE-16B-A3B-Base` on Hugging Face's managed compute, monitor its progress, and retrieve the results when it's done.

Paste one of these prompts into your coding agent:

#### Fine-tune on my dataset

Use HF Jobs and TRL to fine-tune https://huggingface.co/amd/Instella-MoE-16B-A3B-Base. Ask me which dataset to train on, then push the fine-tuned model to a new model repo. Run \`hf jobs --help\` first to learn the CLI.

#### Run batch inference

Use HF Jobs to run batch inference with https://huggingface.co/amd/Instella-MoE-16B-A3B-Base on the inputs in a mounted HF Bucket. Ask me which Bucket to use, then write the outputs back to it and keep each input ID. Run \`hf jobs --help\` first to learn the CLI.

#### Evaluate on a benchmark

Use HF Jobs to evaluate https://huggingface.co/amd/Instella-MoE-16B-A3B-Base. Ask me which benchmark to run, then save the scores and the per-example results to a new dataset repo. Run \`hf jobs --help\` first to learn the CLI.

#### Quantize for lower memory use

Use HF Jobs to create a 4-bit version of https://huggingface.co/amd/Instella-MoE-16B-A3B-Base. Push it to a new model repo, then reload it from there and report its memory footprint. Run \`hf jobs --help\` first to learn the CLI.

|  | { | 
|  | "architectures": \[ | 
|  | "InstellaMoEForCausalLM" | 
|  | \], | 
|  | "attention\_bias": false, | 
|  | "farskip": true, | 
|  | "attention\_dropout": 0.0, | 
|  | "auto\_map": { | 
|  | "AutoConfig": "configuration\_instella\_moe.InstellaMoEConfig", | 
|  | "AutoModel": "modeling\_instella\_moe.InstellaMoEModel", | 
|  | "AutoModelForCausalLM": "modeling\_instella\_moe.InstellaMoEForCausalLM" | 
|  | }, | 
|  | "aux\_loss\_alpha": 0.001, | 
|  | "bos\_token\_id": 0, | 
|  | "eos\_token\_id": 1, | 
|  | "ep\_size": 1, | 
|  | "first\_k\_dense\_replace": 1, | 
|  | "gated\_attention": true, | 
|  | "hidden\_act": "silu", | 
|  | "hidden\_size": 2048, | 
|  | "initializer\_range": 0.02, | 
|  | "intermediate\_size": 10944, | 
|  | "kv\_lora\_rank": 512, | 
|  | "qk\_layernorm": true, | 
|  | "max\_position\_embeddings": 65536, | 
|  | "model\_type": "deepseek\_v3", | 
|  | "moe\_intermediate\_size": 1408, | 
|  | "moe\_layer\_freq": 1, | 
|  | "n\_group": 1, | 
|  | "n\_routed\_experts": 64, | 
|  | "n\_shared\_experts": 2, | 
|  | "norm\_topk\_prob": true, | 
|  | "num\_attention\_heads": 16, | 
|  | "num\_experts\_per\_tok": 6, | 
|  | "num\_hidden\_layers": 27, | 
|  | "num\_key\_value\_heads": 16, | 
|  | "num\_nextn\_predict\_layers": 1, | 
|  | "q\_lora\_rank": null, | 
|  | "pretraining\_tp": 1, | 
|  | "qk\_head\_dim": 128, | 
|  | "qk\_nope\_head\_dim": 96, | 
|  | "qk\_rope\_head\_dim": 32, | 
|  | "rope\_interleave": true, | 
|  | "rms\_norm\_eps": 1e-06, | 
|  | "rope\_scaling": { | 
|  | "beta\_fast": 32, | 
|  | "beta\_slow": 1, | 
|  | "factor": 40, | 
|  | "mscale": 1.0, | 
|  | "mscale\_all\_dim": 1.0, | 
|  | "original\_max\_position\_embeddings": 4096, | 
|  | "type": "yarn" | 
|  | }, | 
|  | "rope\_theta": 8000000, | 
|  | "routed\_scaling\_factor": 2.5, | 
|  | "scoring\_func": "sigmoid", | 
|  | "seq\_aux": true, | 
|  | "tie\_word\_embeddings": false, | 
|  | "topk\_group": 1, | 
|  | "topk\_method": "noaux\_tc", | 
|  | "torch\_dtype": "bfloat16", | 
|  | "transformers\_version": "4.57.1", | 
|  | "use\_cache": true, | 
|  | "v\_head\_dim": 128, | 
|  | "vocab\_size": 128896 | 
|  | } |
