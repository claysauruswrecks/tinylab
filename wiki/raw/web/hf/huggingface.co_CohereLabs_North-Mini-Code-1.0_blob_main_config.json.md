---
source_url: https://huggingface.co/CohereLabs/North-Mini-Code-1.0/blob/main/config.json
ingested: 2026-12-28
kind: web-capture
title: "config.json · CohereLabs/North-Mini-Code-1.0 at main"
sha256: b449bf7b6224757303c1cdb7eccf135d677e6230d5137cf716468333d450943f
---
### Run this model with HF Jobs

Run `CohereLabs/North-Mini-Code-1.0` on Hugging Face's managed compute, monitor its progress, and retrieve the results when it's done.

Paste one of these prompts into your coding agent:

#### Fine-tune on my dataset

Use HF Jobs and TRL to fine-tune https://huggingface.co/CohereLabs/North-Mini-Code-1.0. Ask me which dataset to train on, then push the fine-tuned model to a new model repo. Run \`hf jobs --help\` first to learn the CLI.

#### Run batch inference

Use HF Jobs to run batch inference with https://huggingface.co/CohereLabs/North-Mini-Code-1.0 on the inputs in a mounted HF Bucket. Ask me which Bucket to use, then write the outputs back to it and keep each input ID. Run \`hf jobs --help\` first to learn the CLI.

#### Evaluate on a benchmark

Use HF Jobs to evaluate https://huggingface.co/CohereLabs/North-Mini-Code-1.0. Ask me which benchmark to run, then save the scores and the per-example results to a new dataset repo. Run \`hf jobs --help\` first to learn the CLI.

#### Quantize for lower memory use

Use HF Jobs to create a 4-bit version of https://huggingface.co/CohereLabs/North-Mini-Code-1.0. Push it to a new model repo, then reload it from there and report its memory footprint. Run \`hf jobs --help\` first to learn the CLI.

|  | { | 
|  | "architectures": \[ | 
|  | "Cohere2MoeForCausalLM" | 
|  | \], | 
|  | "attention\_bias": false, | 
|  | "attention\_dropout": 0.0, | 
|  | "bos\_token\_id": 2, | 
|  | "dtype": "bfloat16", | 
|  | "eos\_token\_id": 255001, | 
|  | "expert\_selection\_fn": "sigmoid", | 
|  | "first\_k\_dense\_replace": 1, | 
|  | "head\_dim": 128, | 
|  | "hidden\_act": "silu", | 
|  | "hidden\_size": 2048, | 
|  | "initializer\_range": 0.02, | 
|  | "intermediate\_size": 768, | 
|  | "layer\_norm\_eps": 1e-05, | 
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
|  | "sliding\_attention", | 
|  | "full\_attention", | 
|  | "sliding\_attention", | 
|  | "sliding\_attention", | 
|  | "sliding\_attention", | 
|  | "full\_attention", | 
|  | "sliding\_attention", | 
|  | "sliding\_attention", | 
|  | "sliding\_attention", | 
|  | "full\_attention" | 
|  | \], | 
|  | "logit\_scale": 1.0, | 
|  | "max\_position\_embeddings": 500000, | 
|  | "model\_type": "cohere2\_moe", | 
|  | "norm\_topk\_prob": false, | 
|  | "num\_attention\_heads": 32, | 
|  | "num\_experts": 128, | 
|  | "num\_experts\_per\_tok": 8, | 
|  | "num\_hidden\_layers": 49, | 
|  | "num\_key\_value\_heads": 4, | 
|  | "num\_shared\_experts": 0, | 
|  | "pad\_token\_id": 0, | 
|  | "prefix\_dense\_intermediate\_size": 3072, | 
|  | "prefix\_dense\_sliding\_window\_pattern": 1, | 
|  | "rms\_norm\_eps": 1e-06, | 
|  | "rope\_scaling": null, | 
|  | "rope\_theta": 50000, | 
|  | "shared\_expert\_combination\_strategy": "average", | 
|  | "sliding\_window": 4096, | 
|  | "transformers\_version": "5.8.0", | 
|  | "use\_cache": true, | 
|  | "use\_gated\_activation": true, | 
|  | "use\_parallel\_block": true, | 
|  | "use\_parallel\_embedding": false, | 
|  | "use\_qk\_norm": false, | 
|  | "vocab\_size": 262144 | 
|  | } |
