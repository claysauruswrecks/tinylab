---
source_url: https://huggingface.co/mistralai/NemoChonk-Flash-422B-A24B-Preview/blob/main/params.json
ingested: 2026-12-28
kind: web-capture
title: "params.json · mistralai/NemoChonk-Flash-422B-A24B-Preview at main"
sha256: 5f425883aca39d51f5416735e4b5cbb2ca42fa040c48418cfa0a055561ede19e
---
|  | { | 
|  | "dim": 5632, | 
|  | "n\_layers": 92, | 
|  | "head\_dim": 256, | 
|  | "hidden\_dim": 22528, | 
|  | "n\_heads": 32, | 
|  | "n\_kv\_heads": 1, | 
|  | "rope\_theta": 10000.0, | 
|  | "norm\_eps": 1e-05, | 
|  | "vocab\_size": 262144, | 
|  | "tied\_embeddings": false, | 
|  | "max\_position\_embeddings": 1048576, | 
|  | "ragged\_attention": null, | 
|  | "nope": "nope", | 
|  | "softmax\_tanh\_gating": null, | 
|  | "llama\_4\_scaling": null, | 
|  | "q\_lora\_rank": null, | 
|  | "qk\_rope\_head\_dim": null, | 
|  | "qk\_nope\_head\_dim": null, | 
|  | "kv\_lora\_rank": null, | 
|  | "v\_head\_dim": null, | 
|  | "ssmax\_scaling": false, | 
|  | "lerope": false, | 
|  | "dsa": { | 
|  | "topk": 2048, | 
|  | "n\_heads": 8, | 
|  | "head\_dim": 128, | 
|  | "rope\_head\_dim": 0, | 
|  | "match\_nope": true, | 
|  | "ssmax\_scaling": false, | 
|  | "norm\_eps": 1e-06, | 
|  | "sharing": "off,off,off,off,off,full,off,off,off,off,off,off,full,off,off,off,off,off,off,full,off,off,off,off,off,off,full,off,off,off,off,off,off,full,off,off,off,off,off,off,full,off,off,off,off,off,off,full,off,off,off,off,off,off,off,off,full,off,off,off,off,off,off,full,off,off,off,off,off,off,full,off,off,off,off,off,off,full,off,off,off,off,off,off,full,off,off,off,off,off,off,off", | 
|  | "fp8\_indexer": true, | 
|  | "fp8\_kv\_cache": true | 
|  | }, | 
|  | "yarn": null, | 
|  | "kv\_sharing": null, | 
|  | "moe": { | 
|  | "expert\_parallel": 1, | 
|  | "expert\_model\_parallel": 1, | 
|  | "route\_every\_n": 1, | 
|  | "first\_k\_dense\_replace": 0, | 
|  | "num\_experts": 512, | 
|  | "num\_experts\_per\_tok": 10, | 
|  | "num\_expert\_groups": 1, | 
|  | "num\_expert\_groups\_per\_tok": 1, | 
|  | "routed\_scale": 3.16, | 
|  | "expert\_hidden\_dim": 7168, | 
|  | "num\_shared\_experts": 1, | 
|  | "expert\_latent\_dim": 1536, | 
|  | "expert\_latent\_rms\_norm": true, | 
|  | "shortcut\_moe\_pos1": true, | 
|  | "experts\_fake\_quant": "mxfp4", | 
|  | "renorm\_strategy": "NORMALIZED\_SIGMOID", | 
|  | "use\_load\_balancing\_bias": true, | 
|  | "router\_bias\_space": "logit" | 
|  | }, | 
|  | "vision\_encoder": { | 
|  | "image\_token\_id": 10, | 
|  | "image\_break\_token\_id": 12, | 
|  | "image\_end\_token\_id": 13, | 
|  | "intermediate\_size": 6144, | 
|  | "num\_hidden\_layers": 30, | 
|  | "num\_attention\_heads": 16, | 
|  | "mm\_projector\_id": "patch\_merge", | 
|  | "spatial\_merge\_size": 2, | 
|  | "hidden\_size": 2048, | 
|  | "num\_channels": 3, | 
|  | "image\_size": 1540, | 
|  | "max\_image\_size": 1540, | 
|  | "patch\_size": 14, | 
|  | "rope\_theta": 10000.0, | 
|  | "add\_pre\_mm\_projector\_layer\_norm": true, | 
|  | "adapter\_bias": false, | 
|  | "projector\_gelu\_tanh\_approximate": true | 
|  | }, | 
|  | "mtp": { | 
|  | "n\_layers": 1, | 
|  | "depth": 3, | 
|  | "ragged\_attention": null, | 
|  | "target\_activation\_layers": "-1", | 
|  | "norm\_strategy": "megatron", | 
|  | "dspark": null, | 
|  | "is\_moe": true, | 
|  | "nope": "nope", | 
|  | "dsa": { | 
|  | "topk": 2048, | 
|  | "n\_heads": 8, | 
|  | "head\_dim": 128, | 
|  | "rope\_head\_dim": 0, | 
|  | "match\_nope": true, | 
|  | "ssmax\_scaling": false, | 
|  | "norm\_eps": 1e-06, | 
|  | "sharing": null, | 
|  | "fp8\_indexer": true, | 
|  | "fp8\_kv\_cache": false | 
|  | } | 
|  | }, | 
|  | "hybrid\_layer\_pattern": "M-M-M\*EMEMEM\*EMEMEM\*EMEMEM\*EMEMEM\*EMEMEM\*EMEMEM\*EMEMEMEM\*EMEMEM\*EMEMEM\*EMEMEM\*EMEMEM\*EMEM-M-", | 
|  | "layer\_naming\_convention": "megatron", | 
|  | "ffn\_type": "squared\_relu", | 
|  | "squared\_relu\_tanh\_clamp\_scale": 16.0, | 
|  | "unemb\_logits\_in\_fp32": true, | 
|  | "gdp": { | 
|  | "n\_qk\_heads": 40, | 
|  | "n\_v\_heads": 40, | 
|  | "qk\_head\_dim": 128, | 
|  | "v\_head\_dim": 64, | 
|  | "conv\_kernel\_size": 4, | 
|  | "output\_gate": "mamba2", | 
|  | "decay": { | 
|  | "activation": "softplus", | 
|  | "lower\_bound": -20.0 | 
|  | }, | 
|  | "num\_householder": 3 | 
|  | }, | 
|  | "residual": { | 
|  | "residual\_discount": null, | 
|  | "wide\_residual": { | 
|  | "num\_residuals": 3, | 
|  | "wide\_embedding": false, | 
|  | "write\_init\_scale": 0.01, | 
|  | "retention": { | 
|  | "init": 0.999, | 
|  | "max\_forget": 0.1 | 
|  | } | 
|  | } | 
|  | }, | 
|  | "converted": { | 
|  | "PackMxfp4RoutedExperts": true | 
|  | } | 
|  | } |
