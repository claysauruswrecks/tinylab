---
source_url: https://huggingface.co/inclusionAI/Ling-2.5-1T/blob/main/config.json
ingested: 2026-12-28
kind: web-capture
title: "config.json · inclusionAI/Ling-2.5-1T at main"
sha256: ef06485c186fb300b37313e603f65860bcb7e3be30795dda17d51c93d66db073
---
### Run this model with HF Jobs

Run `inclusionAI/Ling-2.5-1T` on Hugging Face's managed compute, monitor its progress, and retrieve the results when it's done.

Paste one of these prompts into your coding agent:

#### Fine-tune on my dataset

Use HF Jobs and TRL to fine-tune https://huggingface.co/inclusionAI/Ling-2.5-1T. Ask me which dataset to train on, then push the fine-tuned model to a new model repo. Run \`hf jobs --help\` first to learn the CLI.

#### Run batch inference

Use HF Jobs to run batch inference with https://huggingface.co/inclusionAI/Ling-2.5-1T on the inputs in a mounted HF Bucket. Ask me which Bucket to use, then write the outputs back to it and keep each input ID. Run \`hf jobs --help\` first to learn the CLI.

#### Evaluate on a benchmark

Use HF Jobs to evaluate https://huggingface.co/inclusionAI/Ling-2.5-1T. Ask me which benchmark to run, then save the scores and the per-example results to a new dataset repo. Run \`hf jobs --help\` first to learn the CLI.

#### Quantize for lower memory use

Use HF Jobs to create a 4-bit version of https://huggingface.co/inclusionAI/Ling-2.5-1T. Push it to a new model repo, then reload it from there and report its memory footprint. Run \`hf jobs --help\` first to learn the CLI.

|  | { | 
|  | "architectures": \[ | 
|  | "BailingMoeV2\_5ForCausalLM" | 
|  | \], | 
|  | "attention\_dropout": 0.0, | 
|  | "auto\_map": { | 
|  | "AutoConfig": "configuration\_bailing\_moe\_v2\_5.BailingMoeV2\_5Config", | 
|  | "AutoModel": "modeling\_bailing\_moe\_v2\_5.BailingMoeV2\_5Model", | 
|  | "AutoModelForCausalLM": "modeling\_bailing\_moe\_v2\_5.BailingMoeV2\_5ForCausalLM" | 
|  | }, | 
|  | "embedding\_dropout": 0.0, | 
|  | "eos\_token\_id": 156895, | 
|  | "first\_k\_dense\_replace": 4, | 
|  | "group\_norm\_size": 8, | 
|  | "head\_dim": 128, | 
|  | "hidden\_act": "silu", | 
|  | "hidden\_size": 8192, | 
|  | "initializer\_range": 0.02, | 
|  | "intermediate\_size": 18432, | 
|  | "kv\_lora\_rank": 512, | 
|  | "layer\_group\_size": 8, | 
|  | "linear\_silu": false, | 
|  | "max\_position\_embeddings": 131072, | 
|  | "max\_window\_layers": 20, | 
|  | "moe\_intermediate\_size": 2048, | 
|  | "moe\_router\_enable\_expert\_bias": true, | 
|  | "moe\_shared\_expert\_intermediate\_size": 2048, | 
|  | "mtp\_loss\_scaling\_factor": 0, | 
|  | "n\_group": 8, | 
|  | "num\_attention\_heads": 64, | 
|  | "num\_experts": 256, | 
|  | "num\_experts\_per\_tok": 8, | 
|  | "num\_hidden\_layers": 80, | 
|  | "num\_key\_value\_heads": 64, | 
|  | "num\_kv\_heads\_for\_linear\_attn": 64, | 
|  | "num\_nextn\_predict\_layers": 0, | 
|  | "num\_shared\_experts": 1, | 
|  | "output\_dropout": 0.0, | 
|  | "output\_router\_logits": false, | 
|  | "pad\_token\_id": 156892, | 
|  | "partial\_rotary\_factor": 0.5, | 
|  | "q\_lora\_rank": 1536, | 
|  | "qk\_head\_dim": 192, | 
|  | "qk\_nope\_head\_dim": 128, | 
|  | "qk\_rope\_head\_dim": 64, | 
|  | "rms\_norm\_eps": 1e-06, | 
|  | "rope\_interleave": true, | 
|  | "rope\_scaling": null, | 
|  | "rope\_theta": 6000000, | 
|  | "rotary\_dim": 64, | 
|  | "routed\_scaling\_factor": 2.5, | 
|  | "router\_dtype": "fp32", | 
|  | "score\_function": "sigmoid", | 
|  | "scoring\_func": "sigmoid", | 
|  | "seq\_aux": true, | 
|  | "tie\_word\_embeddings": false, | 
|  | "topk\_group": 4, | 
|  | "topk\_method": "noaux\_tc", | 
|  | "transformers\_version": "4.45.0", | 
|  | "use\_bias": false, | 
|  | "use\_cache": true, | 
|  | "use\_qk\_norm": true, | 
|  | "use\_qkv\_bias": false, | 
|  | "v\_head\_dim": 128, | 
|  | "vocab\_size": 157184, | 
|  | "model\_type": "bailing\_hybrid", | 
|  | "torch\_dtype": "bfloat16" | 
|  | } |
