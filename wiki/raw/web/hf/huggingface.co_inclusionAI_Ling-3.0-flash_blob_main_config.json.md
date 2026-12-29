---
source_url: https://huggingface.co/inclusionAI/Ling-3.0-flash/blob/main/config.json
ingested: 2026-12-28
kind: web-capture
title: "config.json · inclusionAI/Ling-3.0-flash at main"
sha256: 255270f1641e57c22d91d3457d4ea0d26a175cc4fbf48162271938d40c71dc06
---
|  | { | 
|  | "architectures": \[ | 
|  | "BailingMoeV3ForCausalLM" | 
|  | \], | 
|  | "attention\_dropout": 0.0, | 
|  | "auto\_map": { | 
|  | "AutoConfig": "configuration\_bailing\_moe\_v3.BailingMoeV3Config", | 
|  | "AutoModel": "modeling\_bailing\_moe\_v3.BailingMoeV3Model", | 
|  | "AutoModelForCausalLM": "modeling\_bailing\_moe\_v3.BailingMoeV3ForCausalLM" | 
|  | }, | 
|  | "embedding\_dropout": 0.0, | 
|  | "eos\_token\_id": 156895, | 
|  | "expert\_swiglu\_limit\_list": \[ | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 4, | 
|  | 4, | 
|  | 4, | 
|  | 4, | 
|  | 4, | 
|  | 4, | 
|  | 4 | 
|  | \], | 
|  | "first\_k\_dense\_replace": 2, | 
|  | "gated\_attention\_proj\_granularity\_type": "head\_wise", | 
|  | "group\_norm\_size": 1, | 
|  | "head\_dim": 128, | 
|  | "hidden\_act": "silu", | 
|  | "hidden\_size": 2560, | 
|  | "initializer\_range": 0.02, | 
|  | "intermediate\_size": 6144, | 
|  | "kda\_lower\_bound": -5.0, | 
|  | "kda\_safe\_gate": true, | 
|  | "kv\_lora\_rank": 512, | 
|  | "layer\_group\_size": 6, | 
|  | "linear\_silu": true, | 
|  | "max\_position\_embeddings": 262144, | 
|  | "max\_window\_layers": 20, | 
|  | "moe\_intermediate\_size": 768, | 
|  | "moe\_router\_enable\_expert\_bias": true, | 
|  | "moe\_shared\_expert\_intermediate\_size": 768, | 
|  | "mtp\_loss\_scaling\_factor": 0, | 
|  | "mtp\_use\_kda": false, | 
|  | "n\_group": 8, | 
|  | "no\_kda\_lora": true, | 
|  | "norm\_topk\_prob": true, | 
|  | "num\_attention\_heads": 32, | 
|  | "num\_experts": 512, | 
|  | "num\_experts\_per\_tok": 8, | 
|  | "num\_hidden\_layers": 42, | 
|  | "num\_key\_value\_heads": 32, | 
|  | "num\_kv\_heads\_for\_linear\_attn": 0, | 
|  | "num\_nextn\_predict\_layers": 1, | 
|  | "num\_shared\_experts": 1, | 
|  | "output\_dropout": 0.0, | 
|  | "output\_router\_logits": false, | 
|  | "pad\_token\_id": 156892, | 
|  | "partial\_rotary\_factor": 0.5, | 
|  | "q\_lora\_rank": null, | 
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
|  | "scale\_router\_input": false, | 
|  | "score\_function": "sigmoid", | 
|  | "scoring\_func": "sigmoid", | 
|  | "seq\_aux": true, | 
|  | "share\_expert\_swiglu\_limit\_list": \[ | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 5, | 
|  | 5, | 
|  | 5, | 
|  | 5, | 
|  | 5, | 
|  | 5, | 
|  | 7, | 
|  | 7 | 
|  | \], | 
|  | "short\_conv\_kernel\_size": 4, | 
|  | "tie\_word\_embeddings": false, | 
|  | "topk\_group": 4, | 
|  | "topk\_method": "noaux\_tc", | 
|  | "transformers\_version": "4.45.0", | 
|  | "up\_proj\_norm": false, | 
|  | "use\_bias": false, | 
|  | "use\_cache": true, | 
|  | "use\_kda\_lora": false, | 
|  | "use\_mla\_nope": false, | 
|  | "use\_nGPT": false, | 
|  | "use\_qk\_norm": true, | 
|  | "use\_qkv\_bias": false, | 
|  | "v\_head\_dim": 128, | 
|  | "value\_norm": false, | 
|  | "vocab\_size": 157184, | 
|  | "model\_type": "bailing\_hybrid", | 
|  | "torch\_dtype": "bfloat16" | 
|  | } | 
|  |  |
