---
source_url: https://huggingface.co/baidu/ERNIE-5.5-Flash-Base/blob/main/config.json
ingested: 2026-12-28
kind: web-capture
title: "config.json · baidu/ERNIE-5.5-Flash-Base at main"
sha256: d6227839105602b79cea034d3b50c0bfde06060b46e2ba18195faaedf747f128
---
### Run this model with HF Jobs

Run `baidu/ERNIE-5.5-Flash-Base` on Hugging Face's managed compute, monitor its progress, and retrieve the results when it's done.

Paste one of these prompts into your coding agent:

#### Fine-tune on my dataset

Use HF Jobs and TRL to fine-tune https://huggingface.co/baidu/ERNIE-5.5-Flash-Base. Ask me which dataset to train on, then push the fine-tuned model to a new model repo. Run \`hf jobs --help\` first to learn the CLI.

#### Run batch inference

Use HF Jobs to run batch inference with https://huggingface.co/baidu/ERNIE-5.5-Flash-Base on the inputs in a mounted HF Bucket. Ask me which Bucket to use, then write the outputs back to it and keep each input ID. Run \`hf jobs --help\` first to learn the CLI.

#### Evaluate on a benchmark

Use HF Jobs to evaluate https://huggingface.co/baidu/ERNIE-5.5-Flash-Base. Ask me which benchmark to run, then save the scores and the per-example results to a new dataset repo. Run \`hf jobs --help\` first to learn the CLI.

#### Quantize for lower memory use

Use HF Jobs to create a 4-bit version of https://huggingface.co/baidu/ERNIE-5.5-Flash-Base. Push it to a new model repo, then reload it from there and report its memory footprint. Run \`hf jobs --help\` first to learn the CLI.

|  | { | 
|  | "activation\_situ\_beta": 4.0, | 
|  | "activation\_situ\_linear\_beta": 25.0, | 
|  | "add\_full\_attention\_sink\_bias": true, | 
|  | "architectures": \[ | 
|  | "Ernie5\_5\_MoeForCausalLM" | 
|  | \], | 
|  | "attention\_bias": false, | 
|  | "bos\_token\_id": 1, | 
|  | "compress\_ratios": \[ | 
|  | 128, | 
|  | 128, | 
|  | 128, | 
|  | 128, | 
|  | 128, | 
|  | 128, | 
|  | 128, | 
|  | -2, | 
|  | 128, | 
|  | 128, | 
|  | 128, | 
|  | 128, | 
|  | 128, | 
|  | 128, | 
|  | -2, | 
|  | 128, | 
|  | 128, | 
|  | 128, | 
|  | 128, | 
|  | 128, | 
|  | 128, | 
|  | -2, | 
|  | 128, | 
|  | 128, | 
|  | 128, | 
|  | 128, | 
|  | 128, | 
|  | 128, | 
|  | -2, | 
|  | 128, | 
|  | 128, | 
|  | 128, | 
|  | 128, | 
|  | 128, | 
|  | 128, | 
|  | -2, | 
|  | 128, | 
|  | 128, | 
|  | 128, | 
|  | 128, | 
|  | 128, | 
|  | 128, | 
|  | -2, | 
|  | -2 | 
|  | \], | 
|  | "compress\_rope\_theta": 160000.0, | 
|  | "csa\_dense\_mode": true, | 
|  | "enable\_hyper\_connections": true, | 
|  | "eos\_token\_id": 2, | 
|  | "experimental\_attention\_variant": "dsv4\_hybrid", | 
|  | "first\_k\_dense\_replace": 1, | 
|  | "gated\_attn\_act": "sigmoid", | 
|  | "gated\_attn\_use\_q\_lora": true, | 
|  | "gated\_linear\_unit": true, | 
|  | "hc\_eps": 1e-06, | 
|  | "hc\_mult": 4, | 
|  | "hc\_sinkhorn\_iters": 20, | 
|  | "hca\_rope\_type": "yarn", | 
|  | "head\_dim": 512, | 
|  | "hidden\_act": "situ", | 
|  | "hidden\_size": 4096, | 
|  | "hybrid\_mla\_attention": "mqa\_dsa", | 
|  | "hybrid\_mla\_kv\_lora\_rank": 512, | 
|  | "hybrid\_mla\_num\_attention\_heads": 64, | 
|  | "hybrid\_mla\_num\_key\_value\_heads": 64, | 
|  | "hybrid\_mla\_q\_lora\_rank": 1024, | 
|  | "hybrid\_mla\_qk\_nope\_head\_dim": 192, | 
|  | "hybrid\_mla\_qk\_rope\_head\_dim": 64, | 
|  | "hybrid\_mla\_v\_head\_dim": 256, | 
|  | "index\_head\_dim": 128, | 
|  | "index\_n\_heads": 64, | 
|  | "index\_topk": 2048, | 
|  | "intermediate\_size": 14336, | 
|  | "kv\_lora\_rank": 512, | 
|  | "latent\_moe\_use\_norm": true, | 
|  | "max\_position\_embeddings": 1048576, | 
|  | "model\_type": "ernie5\_5\_moe", | 
|  | "moe\_group\_experts": false, | 
|  | "moe\_intermediate\_size": 2048, | 
|  | "moe\_latent\_size": 2048, | 
|  | "moe\_layer\_freq": 1, | 
|  | "moe\_shared\_expert\_gate": false, | 
|  | "moe\_split\_feature\_routing": true, | 
|  | "moe\_token\_dispatcher\_type": "deepep", | 
|  | "mqa\_split\_kv\_b\_proj": true, | 
|  | "mtp\_shared\_last\_layer": true, | 
|  | "multimax": "lm\_head", | 
|  | "n\_group": 1, | 
|  | "n\_routed\_experts": 512, | 
|  | "n\_shared\_experts": 1, | 
|  | "norm\_topk\_prob": true, | 
|  | "num\_attention\_heads": 64, | 
|  | "num\_experts\_per\_tok": 10, | 
|  | "num\_hidden\_layers": 43, | 
|  | "num\_key\_value\_heads": 1, | 
|  | "num\_nextn\_predict\_layers": 1, | 
|  | "o\_groups": 8, | 
|  | "o\_lora\_rank": 1024, | 
|  | "pad\_token\_id": 0, | 
|  | "q\_lora\_rank": 1024, | 
|  | "qk\_nope\_head\_dim": 448, | 
|  | "qk\_norm\_type": "per\_head", | 
|  | "qk\_pos\_emb\_head\_dim": 64, | 
|  | "qk\_rope\_head\_dim": 64, | 
|  | "rms\_norm\_eps": 1e-06, | 
|  | "rope\_interleave": true, | 
|  | "rope\_scaling": { | 
|  | "beta\_fast": 32, | 
|  | "beta\_slow": 1, | 
|  | "factor": 16, | 
|  | "original\_max\_position\_embeddings": 65536, | 
|  | "type": "yarn" | 
|  | }, | 
|  | "rope\_theta": 8000000, | 
|  | "rope\_type": "rope", | 
|  | "rotary\_base": 8000000, | 
|  | "rotary\_percent": 1.0, | 
|  | "routed\_scaling\_factor": 3.0, | 
|  | "routed\_scaling\_factor\_learnable": true, | 
|  | "scoring\_func": "sigmoid", | 
|  | "sliding\_window": 128, | 
|  | "tie\_word\_embeddings": false, | 
|  | "topk\_group": 1, | 
|  | "topk\_method": "noaux\_tc", | 
|  | "torch\_dtype": "bfloat16", | 
|  | "transformers\_version": "4.46.1", | 
|  | "use\_attn\_merger": true, | 
|  | "use\_bias": false, | 
|  | "use\_cache": true, | 
|  | "use\_dense\_mtp": false, | 
|  | "use\_fast\_hadamard": true, | 
|  | "use\_gated\_attn": true, | 
|  | "use\_mla": false, | 
|  | "use\_qk\_norm": true, | 
|  | "use\_vha\_attention": true, | 
|  | "v\_head\_dim": 512, | 
|  | "vocab\_size": 201216, | 
|  | "quantization\_config": { | 
|  | "activation\_scheme": "dynamic", | 
|  | "fmt": "e4m3", | 
|  | "quant\_method": "fp8", | 
|  | "scale\_fmt": "ue8m0", | 
|  | "weight\_block\_size": \[ | 
|  | 128, | 
|  | 128 | 
|  | \] | 
|  | } | 
|  | } |
