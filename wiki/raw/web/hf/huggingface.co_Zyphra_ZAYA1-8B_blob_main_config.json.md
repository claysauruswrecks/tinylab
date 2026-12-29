---
source_url: https://huggingface.co/Zyphra/ZAYA1-8B/blob/main/config.json
ingested: 2026-12-28
kind: web-capture
title: "config.json · Zyphra/ZAYA1-8B at main"
sha256: c5e8f9bf0f26f4f2781c91e849a8361917c0589004c1f38a55a29a6793ce2ba4
---
|  | { | 
|  | "architectures": \[ | 
|  | "ZayaForCausalLM" | 
|  | \], | 
|  | "attention\_bias": false, | 
|  | "attention\_dropout": 0.0, | 
|  | "bos\_token\_id": 2, | 
|  | "cca\_time0": 2, | 
|  | "cca\_time1": 2, | 
|  | "dtype": "bfloat16", | 
|  | "eos\_token\_id": 106, | 
|  | "head\_dim": 128, | 
|  | "hidden\_act": "silu", | 
|  | "hidden\_size": 2048, | 
|  | "initializer\_range": 0.02, | 
|  | "layer\_types": \[ | 
|  | "hybrid", | 
|  | "hybrid", | 
|  | "hybrid", | 
|  | "hybrid", | 
|  | "hybrid", | 
|  | "hybrid", | 
|  | "hybrid", | 
|  | "hybrid", | 
|  | "hybrid", | 
|  | "hybrid", | 
|  | "hybrid", | 
|  | "hybrid", | 
|  | "hybrid", | 
|  | "hybrid", | 
|  | "hybrid", | 
|  | "hybrid", | 
|  | "hybrid", | 
|  | "hybrid", | 
|  | "hybrid", | 
|  | "hybrid", | 
|  | "hybrid", | 
|  | "hybrid", | 
|  | "hybrid", | 
|  | "hybrid", | 
|  | "hybrid", | 
|  | "hybrid", | 
|  | "hybrid", | 
|  | "hybrid", | 
|  | "hybrid", | 
|  | "hybrid", | 
|  | "hybrid", | 
|  | "hybrid", | 
|  | "hybrid", | 
|  | "hybrid", | 
|  | "hybrid", | 
|  | "hybrid", | 
|  | "hybrid", | 
|  | "hybrid", | 
|  | "hybrid", | 
|  | "hybrid" | 
|  | \], | 
|  | "lm\_head\_bias": false, | 
|  | "max\_position\_embeddings": 131072, | 
|  | "model\_type": "zaya", | 
|  | "moe\_intermediate\_size": 2048, | 
|  | "num\_attention\_heads": 8, | 
|  | "num\_experts": 16, | 
|  | "num\_experts\_per\_tok": 1, | 
|  | "num\_hidden\_layers": 40, | 
|  | "num\_key\_value\_heads": 2, | 
|  | "output\_router\_logits": false, | 
|  | "pad\_token\_id": 0, | 
|  | "partial\_rotary\_factor": 0.5, | 
|  | "rms\_norm\_eps": 1e-05, | 
|  | "rope\_parameters": { | 
|  | "hybrid": { | 
|  | "partial\_rotary\_factor": 0.5, | 
|  | "rope\_theta": 5000000, | 
|  | "rope\_type": "default" | 
|  | }, | 
|  | "hybrid\_sliding": { | 
|  | "partial\_rotary\_factor": 0.5, | 
|  | "rope\_theta": 10000.0, | 
|  | "rope\_type": "default" | 
|  | }, | 
|  | "rope\_type": "default" | 
|  | }, | 
|  | "router\_hidden\_size": 256, | 
|  | "sliding\_window": null, | 
|  | "tie\_word\_embeddings": true, | 
|  | "transformers\_version": "5.10.0.dev0", | 
|  | "use\_cache": true, | 
|  | "vocab\_size": 262272 | 
|  | } |
