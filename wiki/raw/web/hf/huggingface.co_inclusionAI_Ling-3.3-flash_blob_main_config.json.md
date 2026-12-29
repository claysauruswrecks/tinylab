---
source_url: https://huggingface.co/inclusionAI/Ling-3.3-flash/blob/main/config.json
ingested: 2026-12-28
kind: web-capture
title: "config.json · inclusionAI/Ling-3.3-flash at main"
sha256: 50b4644f850571d1c1efef6108a1cf30abb17c9387c14c49c4dd8c074f3b3248
---
|  | { | 
|  | "model\_type": "bailing\_moe\_v3\_vl", | 
|  | "architectures": \[ | 
|  | "BailingMoeV3VLForConditionalGeneration" | 
|  | \], | 
|  | "transformers\_version": "5.12.1", | 
|  | "tie\_word\_embeddings": false, | 
|  | "norm\_query\_embeds": false, | 
|  | "image\_token\_id": 157157, | 
|  | "video\_token\_id": 156909, | 
|  | "vision\_start\_token\_id": 157158, | 
|  | "vision\_end\_token\_id": 157159, | 
|  | "video\_start\_token\_id": 157160, | 
|  | "video\_end\_token\_id": 157161, | 
|  | "vision\_config": { | 
|  | "model\_type": "qwen3\_moe\_vit", | 
|  | "depth": 27, | 
|  | "hidden\_size": 1152, | 
|  | "hidden\_act": "gelu\_pytorch\_tanh", | 
|  | "intermediate\_size": 4304, | 
|  | "num\_heads": 16, | 
|  | "in\_channels": 3, | 
|  | "patch\_size": 16, | 
|  | "spatial\_merge\_size": 2, | 
|  | "temporal\_patch\_size": 2, | 
|  | "num\_position\_embeddings": 2304, | 
|  | "out\_hidden\_size": 4608, | 
|  | "deepstack\_visual\_indexes": \[\], | 
|  | "initializer\_range": 0.02, | 
|  | "disable\_merger\_proj": true | 
|  | }, | 
|  | "dtype": "bfloat16", | 
|  | "text\_config": { | 
|  | "num\_hidden\_layers": 72, | 
|  | "hidden\_size": 4096, | 
|  | "intermediate\_size": 10240, | 
|  | "eos\_token\_id": 156895, | 
|  | "pad\_token\_id": 156892, | 
|  | "first\_k\_dense\_replace": 4, | 
|  | "max\_position\_embeddings": 1048576, | 
|  | "moe\_intermediate\_size": 1280, | 
|  | "num\_experts\_per\_tok": 8, | 
|  | "num\_attention\_heads": 64, | 
|  | "q\_lora\_rank": 1536, | 
|  | "kv\_lora\_rank": 512, | 
|  | "qk\_nope\_head\_dim": 128, | 
|  | "qk\_rope\_head\_dim": 64, | 
|  | "v\_head\_dim": 128, | 
|  | "num\_experts": 512, | 
|  | "num\_key\_value\_heads": 64, | 
|  | "rope\_theta": 20000000, | 
|  | "rms\_norm\_eps": 1e-06, | 
|  | "head\_dim": 128, | 
|  | "vocab\_size": 157184, | 
|  | "partial\_rotary\_factor": 0.5, | 
|  | "router\_dtype": "fp32", | 
|  | "moe\_router\_enable\_expert\_bias": true, | 
|  | "routed\_scaling\_factor": 2.5, | 
|  | "n\_group": 8, | 
|  | "topk\_group": 4, | 
|  | "use\_qk\_norm": true, | 
|  | "score\_function": "sigmoid", | 
|  | "moe\_shared\_expert\_intermediate\_size": 1280, | 
|  | "layer\_group\_size": \[ | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 0, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 0, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 0, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 0, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 0, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 0, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 0, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 0, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 0 | 
|  | \], | 
|  | "group\_norm\_size": 1, | 
|  | "linear\_silu": true, | 
|  | "rotary\_dim": 64, | 
|  | "use\_mla\_nope": false, | 
|  | "short\_conv\_kernel\_size": 4, | 
|  | "gated\_attention\_proj\_granularity\_type": "head\_wise", | 
|  | "no\_kda\_lora": true, | 
|  | "kda\_safe\_gate": true, | 
|  | "kda\_lower\_bound": -5.0, | 
|  | "norm\_topk\_prob": true, | 
|  | "use\_attention\_residual": false, | 
|  | "attention\_residual\_block\_size": 0, | 
|  | "attn\_res\_split\_attn\_mlp": false, | 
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
|  | 10, | 
|  | 10, | 
|  | 10, | 
|  | 10, | 
|  | 10, | 
|  | 10, | 
|  | 10, | 
|  | 10 | 
|  | \], | 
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
|  | 10, | 
|  | 10, | 
|  | 10, | 
|  | 10, | 
|  | 10, | 
|  | 10, | 
|  | 10, | 
|  | 10 | 
|  | \], | 
|  | "use\_power\_adaptive\_activation": false, | 
|  | "power\_adaptive\_m": 2.5, | 
|  | "use\_latent\_moe": false, | 
|  | "latent\_moe\_scale\_factor": 4.0, | 
|  | "latent\_moe\_route\_on\_latent": false, | 
|  | "index\_n\_heads": 32, | 
|  | "index\_head\_dim": 128, | 
|  | "index\_topk": 2048, | 
|  | "index\_compress\_ratio": 4, | 
|  | "index\_weighted\_pooling": true, | 
|  | "index\_k\_norm\_type": "LayerNorm", | 
|  | "index\_k\_norm\_eps": 1e-06, | 
|  | "indexer\_rope\_interleave": true, | 
|  | "hidden\_act": "silu", | 
|  | "use\_qkv\_bias": false, | 
|  | "use\_bias": false, | 
|  | "embedding\_dropout": 0.0, | 
|  | "attention\_dropout": 0.0, | 
|  | "output\_dropout": 0.0, | 
|  | "num\_nextn\_predict\_layers": 0, | 
|  | "mtp\_loss\_scaling\_factor": 0, | 
|  | "initializer\_range": 0.02, | 
|  | "use\_cache": true, | 
|  | "max\_window\_layers": 20, | 
|  | "num\_shared\_experts": 1, | 
|  | "output\_router\_logits": false, | 
|  | "scoring\_func": "sigmoid", | 
|  | "seq\_aux": true, | 
|  | "topk\_method": "noaux\_tc", | 
|  | "qk\_head\_dim": 192, | 
|  | "rope\_interleave": true, | 
|  | "tie\_word\_embeddings": false, | 
|  | "model\_type": "bailing\_hybrid", | 
|  | "rope\_scaling": null, | 
|  | "mrope\_section": \[ | 
|  | 8, | 
|  | 12, | 
|  | 12 | 
|  | \], | 
|  | "use\_interleaved\_frame\_timestamp": true | 
|  | }, | 
|  | "quantization\_config": { | 
|  | "activation\_scheme": "dynamic", | 
|  | "fmt": "e4m3", | 
|  | "quant\_method": "fp8", | 
|  | "weight\_block\_size": \[ | 
|  | 128, | 
|  | 128 | 
|  | \], | 
|  | "modules\_to\_not\_convert": \[ | 
|  | "model.visual", | 
|  | "linear\_proj", | 
|  | "lm\_head", | 
|  | "model.word\_embeddings", | 
|  | "model.layers.7.attention.indexer", | 
|  | "model.layers.7.attention.kv\_b\_proj", | 
|  | "model.layers.15.attention.indexer", | 
|  | "model.layers.15.attention.kv\_b\_proj", | 
|  | "model.layers.23.attention.indexer", | 
|  | "model.layers.23.attention.kv\_b\_proj", | 
|  | "model.layers.31.attention.indexer", | 
|  | "model.layers.31.attention.kv\_b\_proj", | 
|  | "model.layers.39.attention.indexer", | 
|  | "model.layers.39.attention.kv\_b\_proj", | 
|  | "model.layers.47.attention.indexer", | 
|  | "model.layers.47.attention.kv\_b\_proj", | 
|  | "model.layers.55.attention.indexer", | 
|  | "model.layers.55.attention.kv\_b\_proj", | 
|  | "model.layers.63.attention.indexer", | 
|  | "model.layers.63.attention.kv\_b\_proj", | 
|  | "model.layers.71.attention.indexer", | 
|  | "model.layers.71.attention.kv\_b\_proj", | 
|  | "model.layers.0.attention.b\_proj", | 
|  | "model.layers.0.self\_attn.b\_proj", | 
|  | "model.layers.1.attention.b\_proj", | 
|  | "model.layers.1.self\_attn.b\_proj", | 
|  | "model.layers.10.attention.b\_proj", | 
|  | "model.layers.10.mlp.gate", | 
|  | "model.layers.10.self\_attn.b\_proj", | 
|  | "model.layers.11.attention.b\_proj", | 
|  | "model.layers.11.mlp.gate", | 
|  | "model.layers.11.self\_attn.b\_proj", | 
|  | "model.layers.12.attention.b\_proj", | 
|  | "model.layers.12.mlp.gate", | 
|  | "model.layers.12.self\_attn.b\_proj", | 
|  | "model.layers.13.attention.b\_proj", | 
|  | "model.layers.13.mlp.gate", | 
|  | "model.layers.13.self\_attn.b\_proj", | 
|  | "model.layers.14.attention.b\_proj", | 
|  | "model.layers.14.mlp.gate", | 
|  | "model.layers.14.self\_attn.b\_proj", | 
|  | "model.layers.15.attention.g\_proj", | 
|  | "model.layers.15.mlp.gate", | 
|  | "model.layers.16.attention.b\_proj", | 
|  | "model.layers.16.mlp.gate", | 
|  | "model.layers.16.self\_attn.b\_proj", | 
|  | "model.layers.17.attention.b\_proj", | 
|  | "model.layers.17.mlp.gate", | 
|  | "model.layers.17.self\_attn.b\_proj", | 
|  | "model.layers.18.attention.b\_proj", | 
|  | "model.layers.18.mlp.gate", | 
|  | "model.layers.18.self\_attn.b\_proj", | 
|  | "model.layers.19.attention.b\_proj", | 
|  | "model.layers.19.mlp.gate", | 
|  | "model.layers.19.self\_attn.b\_proj", | 
|  | "model.layers.2.attention.b\_proj", | 
|  | "model.layers.2.self\_attn.b\_proj", | 
|  | "model.layers.20.attention.b\_proj", | 
|  | "model.layers.20.mlp.gate", | 
|  | "model.layers.20.self\_attn.b\_proj", | 
|  | "model.layers.21.attention.b\_proj", | 
|  | "model.layers.21.mlp.gate", | 
|  | "model.layers.21.self\_attn.b\_proj", | 
|  | "model.layers.22.attention.b\_proj", | 
|  | "model.layers.22.mlp.gate", | 
|  | "model.layers.22.self\_attn.b\_proj", | 
|  | "model.layers.23.attention.g\_proj", | 
|  | "model.layers.23.mlp.gate", | 
|  | "model.layers.24.attention.b\_proj", | 
|  | "model.layers.24.mlp.gate", | 
|  | "model.layers.24.self\_attn.b\_proj", | 
|  | "model.layers.25.attention.b\_proj", | 
|  | "model.layers.25.mlp.gate", | 
|  | "model.layers.25.self\_attn.b\_proj", | 
|  | "model.layers.26.attention.b\_proj", | 
|  | "model.layers.26.mlp.gate", | 
|  | "model.layers.26.self\_attn.b\_proj", | 
|  | "model.layers.27.attention.b\_proj", | 
|  | "model.layers.27.mlp.gate", | 
|  | "model.layers.27.self\_attn.b\_proj", | 
|  | "model.layers.28.attention.b\_proj", | 
|  | "model.layers.28.mlp.gate", | 
|  | "model.layers.28.self\_attn.b\_proj", | 
|  | "model.layers.29.attention.b\_proj", | 
|  | "model.layers.29.mlp.gate", | 
|  | "model.layers.29.self\_attn.b\_proj", | 
|  | "model.layers.3.attention.b\_proj", | 
|  | "model.layers.3.self\_attn.b\_proj", | 
|  | "model.layers.30.attention.b\_proj", | 
|  | "model.layers.30.mlp.gate", | 
|  | "model.layers.30.self\_attn.b\_proj", | 
|  | "model.layers.31.attention.g\_proj", | 
|  | "model.layers.31.mlp.gate", | 
|  | "model.layers.32.attention.b\_proj", | 
|  | "model.layers.32.mlp.gate", | 
|  | "model.layers.32.self\_attn.b\_proj", | 
|  | "model.layers.33.attention.b\_proj", | 
|  | "model.layers.33.mlp.gate", | 
|  | "model.layers.33.self\_attn.b\_proj", | 
|  | "model.layers.34.attention.b\_proj", | 
|  | "model.layers.34.mlp.gate", | 
|  | "model.layers.34.self\_attn.b\_proj", | 
|  | "model.layers.35.attention.b\_proj", | 
|  | "model.layers.35.mlp.gate", | 
|  | "model.layers.35.self\_attn.b\_proj", | 
|  | "model.layers.36.attention.b\_proj", | 
|  | "model.layers.36.mlp.gate", | 
|  | "model.layers.36.self\_attn.b\_proj", | 
|  | "model.layers.37.attention.b\_proj", | 
|  | "model.layers.37.mlp.gate", | 
|  | "model.layers.37.self\_attn.b\_proj", | 
|  | "model.layers.38.attention.b\_proj", | 
|  | "model.layers.38.mlp.gate", | 
|  | "model.layers.38.self\_attn.b\_proj", | 
|  | "model.layers.39.attention.g\_proj", | 
|  | "model.layers.39.mlp.gate", | 
|  | "model.layers.4.attention.b\_proj", | 
|  | "model.layers.4.mlp.gate", | 
|  | "model.layers.4.self\_attn.b\_proj", | 
|  | "model.layers.40.attention.b\_proj", | 
|  | "model.layers.40.mlp.gate", | 
|  | "model.layers.40.self\_attn.b\_proj", | 
|  | "model.layers.41.attention.b\_proj", | 
|  | "model.layers.41.mlp.gate", | 
|  | "model.layers.41.self\_attn.b\_proj", | 
|  | "model.layers.42.attention.b\_proj", | 
|  | "model.layers.42.mlp.gate", | 
|  | "model.layers.42.self\_attn.b\_proj", | 
|  | "model.layers.43.attention.b\_proj", | 
|  | "model.layers.43.mlp.gate", | 
|  | "model.layers.43.self\_attn.b\_proj", | 
|  | "model.layers.44.attention.b\_proj", | 
|  | "model.layers.44.mlp.gate", | 
|  | "model.layers.44.self\_attn.b\_proj", | 
|  | "model.layers.45.attention.b\_proj", | 
|  | "model.layers.45.mlp.gate", | 
|  | "model.layers.45.self\_attn.b\_proj", | 
|  | "model.layers.46.attention.b\_proj", | 
|  | "model.layers.46.mlp.gate", | 
|  | "model.layers.46.self\_attn.b\_proj", | 
|  | "model.layers.47.attention.g\_proj", | 
|  | "model.layers.47.mlp.gate", | 
|  | "model.layers.48.attention.b\_proj", | 
|  | "model.layers.48.mlp.gate", | 
|  | "model.layers.48.self\_attn.b\_proj", | 
|  | "model.layers.49.attention.b\_proj", | 
|  | "model.layers.49.mlp.gate", | 
|  | "model.layers.49.self\_attn.b\_proj", | 
|  | "model.layers.5.attention.b\_proj", | 
|  | "model.layers.5.mlp.gate", | 
|  | "model.layers.5.self\_attn.b\_proj", | 
|  | "model.layers.50.attention.b\_proj", | 
|  | "model.layers.50.mlp.gate", | 
|  | "model.layers.50.self\_attn.b\_proj", | 
|  | "model.layers.51.attention.b\_proj", | 
|  | "model.layers.51.mlp.gate", | 
|  | "model.layers.51.self\_attn.b\_proj", | 
|  | "model.layers.52.attention.b\_proj", | 
|  | "model.layers.52.mlp.gate", | 
|  | "model.layers.52.self\_attn.b\_proj", | 
|  | "model.layers.53.attention.b\_proj", | 
|  | "model.layers.53.mlp.gate", | 
|  | "model.layers.53.self\_attn.b\_proj", | 
|  | "model.layers.54.attention.b\_proj", | 
|  | "model.layers.54.mlp.gate", | 
|  | "model.layers.54.self\_attn.b\_proj", | 
|  | "model.layers.55.attention.g\_proj", | 
|  | "model.layers.55.mlp.gate", | 
|  | "model.layers.56.attention.b\_proj", | 
|  | "model.layers.56.mlp.gate", | 
|  | "model.layers.56.self\_attn.b\_proj", | 
|  | "model.layers.57.attention.b\_proj", | 
|  | "model.layers.57.mlp.gate", | 
|  | "model.layers.57.self\_attn.b\_proj", | 
|  | "model.layers.58.attention.b\_proj", | 
|  | "model.layers.58.mlp.gate", | 
|  | "model.layers.58.self\_attn.b\_proj", | 
|  | "model.layers.59.attention.b\_proj", | 
|  | "model.layers.59.mlp.gate", | 
|  | "model.layers.59.self\_attn.b\_proj", | 
|  | "model.layers.6.attention.b\_proj", | 
|  | "model.layers.6.mlp.gate", | 
|  | "model.layers.6.self\_attn.b\_proj", | 
|  | "model.layers.60.attention.b\_proj", | 
|  | "model.layers.60.mlp.gate", | 
|  | "model.layers.60.self\_attn.b\_proj", | 
|  | "model.layers.61.attention.b\_proj", | 
|  | "model.layers.61.mlp.gate", | 
|  | "model.layers.61.self\_attn.b\_proj", | 
|  | "model.layers.62.attention.b\_proj", | 
|  | "model.layers.62.mlp.gate", | 
|  | "model.layers.62.self\_attn.b\_proj", | 
|  | "model.layers.63.attention.g\_proj", | 
|  | "model.layers.63.mlp.gate", | 
|  | "model.layers.64.attention.b\_proj", | 
|  | "model.layers.64.mlp.gate", | 
|  | "model.layers.64.self\_attn.b\_proj", | 
|  | "model.layers.65.attention.b\_proj", | 
|  | "model.layers.65.mlp.gate", | 
|  | "model.layers.65.self\_attn.b\_proj", | 
|  | "model.layers.66.attention.b\_proj", | 
|  | "model.layers.66.mlp.gate", | 
|  | "model.layers.66.self\_attn.b\_proj", | 
|  | "model.layers.67.attention.b\_proj", | 
|  | "model.layers.67.mlp.gate", | 
|  | "model.layers.67.self\_attn.b\_proj", | 
|  | "model.layers.68.attention.b\_proj", | 
|  | "model.layers.68.mlp.gate", | 
|  | "model.layers.68.self\_attn.b\_proj", | 
|  | "model.layers.69.attention.b\_proj", | 
|  | "model.layers.69.mlp.gate", | 
|  | "model.layers.69.self\_attn.b\_proj", | 
|  | "model.layers.7.attention.g\_proj", | 
|  | "model.layers.7.mlp.gate", | 
|  | "model.layers.70.attention.b\_proj", | 
|  | "model.layers.70.mlp.gate", | 
|  | "model.layers.70.self\_attn.b\_proj", | 
|  | "model.layers.71.attention.g\_proj", | 
|  | "model.layers.71.mlp.gate", | 
|  | "model.layers.8.attention.b\_proj", | 
|  | "model.layers.8.mlp.gate", | 
|  | "model.layers.8.self\_attn.b\_proj", | 
|  | "model.layers.9.attention.b\_proj", | 
|  | "model.layers.9.mlp.gate", | 
|  | "model.layers.9.self\_attn.b\_proj", | 
|  | "^model\\.layers\\.\[0-9\]+\\.mlp\\.experts$" | 
|  | \] | 
|  | }, | 
|  | "auto\_map": { | 
|  | "AutoConfig": "configuration\_bailing\_moe\_v3\_3.BailingMoeV3VLConfig", | 
|  | "AutoModelForCausalLM": "modeling\_bailing\_moe\_v3\_3.BailingMoeV3VLForConditionalGeneration" | 
|  | } | 
|  | } | 
|  |  |
