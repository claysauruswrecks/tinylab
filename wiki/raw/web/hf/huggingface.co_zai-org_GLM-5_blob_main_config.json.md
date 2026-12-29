---
source_url: https://huggingface.co/zai-org/GLM-5/blob/main/config.json
ingested: 2026-12-28
kind: web-capture
title: "config.json · zai-org/GLM-5 at main"
sha256: 3e2a796daa34c4d23c9df972e8edc3bc3ced8b16745ec42cd4bc17281a754186
---
### Run this model with HF Jobs

Run `zai-org/GLM-5` on Hugging Face's managed compute, monitor its progress, and retrieve the results when it's done.

Paste one of these prompts into your coding agent:

#### Fine-tune on my dataset

Use HF Jobs and TRL to fine-tune https://huggingface.co/zai-org/GLM-5. Ask me which dataset to train on, then push the fine-tuned model to a new model repo. Run \`hf jobs --help\` first to learn the CLI.

#### Run batch inference

Use HF Jobs to run batch inference with https://huggingface.co/zai-org/GLM-5 on the inputs in a mounted HF Bucket. Ask me which Bucket to use, then write the outputs back to it and keep each input ID. Run \`hf jobs --help\` first to learn the CLI.

#### Evaluate on a benchmark

Use HF Jobs to evaluate https://huggingface.co/zai-org/GLM-5. Ask me which benchmark to run, then save the scores and the per-example results to a new dataset repo. Run \`hf jobs --help\` first to learn the CLI.

#### Quantize for lower memory use

Use HF Jobs to create a 4-bit version of https://huggingface.co/zai-org/GLM-5. Push it to a new model repo, then reload it from there and report its memory footprint. Run \`hf jobs --help\` first to learn the CLI.

|  | { | 
|  | "architectures": \[ | 
|  | "GlmMoeDsaForCausalLM" | 
|  | \], | 
|  | "attention\_bias": false, | 
|  | "attention\_dropout": 0.0, | 
|  | "dtype": "bfloat16", | 
|  | "eos\_token\_id": \[ | 
|  | 154820, | 
|  | 154827, | 
|  | 154829 | 
|  | \], | 
|  | "ep\_size": 1, | 
|  | "first\_k\_dense\_replace": 3, | 
|  | "hidden\_act": "silu", | 
|  | "head\_dim": 64, | 
|  | "hidden\_size": 6144, | 
|  | "index\_head\_dim": 128, | 
|  | "index\_n\_heads": 32, | 
|  | "index\_topk": 2048, | 
|  | "indexer\_rope\_interleave": true, | 
|  | "initializer\_range": 0.02, | 
|  | "intermediate\_size": 12288, | 
|  | "kv\_lora\_rank": 512, | 
|  | "max\_position\_embeddings": 202752, | 
|  | "moe\_intermediate\_size": 2048, | 
|  | "moe\_layer\_freq": 1, | 
|  | "model\_type": "glm\_moe\_dsa", | 
|  | "n\_group": 1, | 
|  | "n\_routed\_experts": 256, | 
|  | "n\_shared\_experts": 1, | 
|  | "norm\_topk\_prob": true, | 
|  | "num\_attention\_heads": 64, | 
|  | "num\_experts\_per\_tok": 8, | 
|  | "num\_hidden\_layers": 78, | 
|  | "num\_key\_value\_heads": 64, | 
|  | "num\_nextn\_predict\_layers": 1, | 
|  | "pad\_token\_id": 154820, | 
|  | "pretraining\_tp": 1, | 
|  | "q\_lora\_rank": 2048, | 
|  | "qk\_head\_dim": 256, | 
|  | "qk\_nope\_head\_dim": 192, | 
|  | "qk\_rope\_head\_dim": 64, | 
|  | "rms\_norm\_eps": 1e-05, | 
|  | "rope\_interleave": true, | 
|  | "rope\_parameters": { | 
|  | "rope\_theta": 1000000, | 
|  | "rope\_type": "default" | 
|  | }, | 
|  | "routed\_scaling\_factor": 2.5, | 
|  | "scoring\_func": "sigmoid", | 
|  | "tie\_word\_embeddings": false, | 
|  | "topk\_group": 1, | 
|  | "topk\_method": "noaux\_tc", | 
|  | "transformers\_version": "5.0.2.dev0", | 
|  | "use\_cache": true, | 
|  | "v\_head\_dim": 256, | 
|  | "vocab\_size": 154880 | 
|  | } |
