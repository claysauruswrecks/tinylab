---
source_url: https://huggingface.co/XiaomiMiMo/MiMo-V2.6-Flash-RL/blob/main/config.json
ingested: 2026-12-28
kind: web-capture
title: "config.json · XiaomiMiMo/MiMo-V2.6-Flash-RL at main"
sha256: e7b5e2fe9f118b04c88397c87a3ea4bc3334282feb2db21171d6907264f6dead
---
### Run this model with HF Jobs

Run `XiaomiMiMo/MiMo-V2.6-Flash-RL` on Hugging Face's managed compute, monitor its progress, and retrieve the results when it's done.

Paste one of these prompts into your coding agent:

#### Fine-tune on my dataset

Use HF Jobs and TRL to fine-tune https://huggingface.co/XiaomiMiMo/MiMo-V2.6-Flash-RL. Ask me which dataset to train on, then push the fine-tuned model to a new model repo. Run \`hf jobs --help\` first to learn the CLI.

#### Run batch inference

Use HF Jobs to run batch inference with https://huggingface.co/XiaomiMiMo/MiMo-V2.6-Flash-RL on the inputs in a mounted HF Bucket. Ask me which Bucket to use, then write the outputs back to it and keep each input ID. Run \`hf jobs --help\` first to learn the CLI.

#### Evaluate on a benchmark

Use HF Jobs to evaluate https://huggingface.co/XiaomiMiMo/MiMo-V2.6-Flash-RL. Ask me which benchmark to run, then save the scores and the per-example results to a new dataset repo. Run \`hf jobs --help\` first to learn the CLI.

#### Quantize for lower memory use

Use HF Jobs to create a 4-bit version of https://huggingface.co/XiaomiMiMo/MiMo-V2.6-Flash-RL. Push it to a new model repo, then reload it from there and report its memory footprint. Run \`hf jobs --help\` first to learn the CLI.

|  | { | 
|  | "add\_full\_attention\_sink\_bias": false, | 
|  | "add\_swa\_attention\_sink\_bias": true, | 
|  | "architectures": \[ | 
|  | "MiMoV2ForCausalLM" | 
|  | \], | 
|  | "attention\_bias": false, | 
|  | "attention\_chunk\_size": 128, | 
|  | "attention\_dropout": 0.0, | 
|  | "attention\_projection\_layout": "fused\_qkv", | 
|  | "attention\_value\_scale": 0.707, | 
|  | "moe\_router\_dtype": "bfloat16", | 
|  | "audio\_config": { | 
|  | "add\_post\_norm": true, | 
|  | "audio\_channels": 20, | 
|  | "audio\_segment\_size": 6000, | 
|  | "group\_size": 4, | 
|  | "input\_full\_attention": true, | 
|  | "input\_local\_attn\_heads": 16, | 
|  | "input\_local\_dim": 1024, | 
|  | "input\_local\_head\_dim": 64, | 
|  | "input\_local\_hidden\_dropout": 0.0, | 
|  | "input\_local\_intermediate\_size": 4096, | 
|  | "input\_local\_layers": 6, | 
|  | "out\_hidden\_size": 4096, | 
|  | "partial\_rotary\_factor": 1.0, | 
|  | "projection\_layers": 2, | 
|  | "rope\_theta": 640000, | 
|  | "speech\_vocab\_size": "1280", | 
|  | "speech\_zeroemb\_idx": "1024" | 
|  | }, | 
|  | "audio\_end\_token\_id": 151674, | 
|  | "audio\_start\_token\_id": 151673, | 
|  | "audio\_token\_id": 151669, | 
|  | "auto\_map": { | 
|  | "AutoConfig": "configuration\_mimo\_v2.MiMoV2Config", | 
|  | "AutoModel": "modeling\_mimo\_v2.MiMoV2Model", | 
|  | "AutoModelForCausalLM": "modeling\_mimo\_v2.MiMoV2ForCausalLM" | 
|  | }, | 
|  | "bos\_token\_id": null, | 
|  | "dtype": "bfloat16", | 
|  | "eos\_token\_id": 151645, | 
|  | "head\_dim": 192, | 
|  | "hidden\_act": "silu", | 
|  | "hidden\_size": 4096, | 
|  | "hybrid\_block\_size": null, | 
|  | "hybrid\_layer\_pattern": \[ | 
|  | 0, | 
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
|  | 0, | 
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
|  | 0, | 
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
|  | 0, | 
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
|  | 0 | 
|  | \], | 
|  | "image\_token\_id": 151655, | 
|  | "initializer\_range": 0.02, | 
|  | "intermediate\_size": 16384, | 
|  | "layernorm\_epsilon": 1e-06, | 
|  | "max\_position\_embeddings": 1048576, | 
|  | "model\_type": "mimo\_v2", | 
|  | "moe\_intermediate\_size": 2048, | 
|  | "moe\_layer\_freq": \[ | 
|  | 0, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1 | 
|  | \], | 
|  | "n\_group": 1, | 
|  | "n\_routed\_experts": 256, | 
|  | "n\_shared\_experts": null, | 
|  | "norm\_topk\_prob": true, | 
|  | "num\_attention\_heads": 64, | 
|  | "num\_experts\_per\_tok": 8, | 
|  | "num\_hidden\_layers": 48, | 
|  | "num\_key\_value\_heads": 4, | 
|  | "num\_nextn\_predict\_layers": 3, | 
|  | "pad\_token\_id": 151643, | 
|  | "partial\_rotary\_factor": 0.334, | 
|  | "processor\_config": { | 
|  | "audio\_avg\_pooler": 2, | 
|  | "audio\_channels": 20, | 
|  | "audio\_end\_token\_id": 151674, | 
|  | "audio\_fmax": null, | 
|  | "audio\_fmin": 0, | 
|  | "audio\_group\_size": 4, | 
|  | "audio\_hop\_length": 240, | 
|  | "audio\_input\_id\_per\_second": 25.0, | 
|  | "audio\_kernel\_size": 3, | 
|  | "audio\_n\_mels": 128, | 
|  | "audio\_nfft": 960, | 
|  | "audio\_sampling\_rate": 24000, | 
|  | "audio\_segment\_size": 6000, | 
|  | "audio\_start\_token\_id": 151673, | 
|  | "audio\_stride\_size": 2, | 
|  | "audio\_token\_id": 151669, | 
|  | "audio\_window\_size": 960, | 
|  | "audio\_zeroemb\_idx": \[ | 
|  | 1024, | 
|  | 1024, | 
|  | 1024, | 
|  | 1024, | 
|  | 1024, | 
|  | 1024, | 
|  | 1024, | 
|  | 1024, | 
|  | 1024, | 
|  | 1024, | 
|  | 1024, | 
|  | 1024, | 
|  | 1024, | 
|  | 1024, | 
|  | 1024, | 
|  | 1024, | 
|  | 1024, | 
|  | 1024, | 
|  | 1024, | 
|  | 1024 | 
|  | \], | 
|  | "fps": 1.0, | 
|  | "image\_max\_pixels": 8388608, | 
|  | "image\_min\_pixels": 8192, | 
|  | "image\_token\_id": 151655, | 
|  | "max\_frames": 3600, | 
|  | "merge\_size": 2, | 
|  | "min\_frames": null, | 
|  | "num\_frames": null, | 
|  | "pad\_token\_id": 151643, | 
|  | "patch\_size": 16, | 
|  | "rope\_type": "rope", | 
|  | "temporal\_compression\_ratio": 1, | 
|  | "temporal\_patch\_size": 2, | 
|  | "use\_per\_grid\_t\_timestamps": false, | 
|  | "use\_video\_timestamps": true, | 
|  | "video\_audio\_interleave\_length": 0.0, | 
|  | "video\_end\_token\_id": 151671, | 
|  | "video\_max\_pixels": 8388608, | 
|  | "video\_min\_pixels": 8192, | 
|  | "video\_process\_num\_threads": 16, | 
|  | "video\_start\_token\_id": 151670, | 
|  | "video\_token\_id": 151656, | 
|  | "video\_tokens\_per\_second": 2, | 
|  | "video\_total\_max\_pixels": 268435456, | 
|  | "vision\_end\_token\_id": 151653, | 
|  | "vision\_start\_token\_id": 151652 | 
|  | }, | 
|  | "quantization\_config": { | 
|  | "activation\_scheme": "dynamic", | 
|  | "fmt": "e4m3", | 
|  | "ignored\_layers": \[ | 
|  | "model.layers.0.self\_attn.o\_proj", | 
|  | "model.layers.1.self\_attn.o\_proj", | 
|  | "model.layers.10.self\_attn.o\_proj", | 
|  | "model.layers.11.self\_attn.o\_proj", | 
|  | "model.layers.12.self\_attn.o\_proj", | 
|  | "model.layers.13.self\_attn.o\_proj", | 
|  | "model.layers.14.self\_attn.o\_proj", | 
|  | "model.layers.15.self\_attn.o\_proj", | 
|  | "model.layers.16.self\_attn.o\_proj", | 
|  | "model.layers.17.self\_attn.o\_proj", | 
|  | "model.layers.18.self\_attn.o\_proj", | 
|  | "model.layers.19.self\_attn.o\_proj", | 
|  | "model.layers.2.self\_attn.o\_proj", | 
|  | "model.layers.20.self\_attn.o\_proj", | 
|  | "model.layers.21.self\_attn.o\_proj", | 
|  | "model.layers.22.self\_attn.o\_proj", | 
|  | "model.layers.23.self\_attn.o\_proj", | 
|  | "model.layers.24.self\_attn.o\_proj", | 
|  | "model.layers.25.self\_attn.o\_proj", | 
|  | "model.layers.26.self\_attn.o\_proj", | 
|  | "model.layers.27.self\_attn.o\_proj", | 
|  | "model.layers.28.self\_attn.o\_proj", | 
|  | "model.layers.29.self\_attn.o\_proj", | 
|  | "model.layers.3.self\_attn.o\_proj", | 
|  | "model.layers.30.self\_attn.o\_proj", | 
|  | "model.layers.31.self\_attn.o\_proj", | 
|  | "model.layers.32.self\_attn.o\_proj", | 
|  | "model.layers.33.self\_attn.o\_proj", | 
|  | "model.layers.34.self\_attn.o\_proj", | 
|  | "model.layers.35.self\_attn.o\_proj", | 
|  | "model.layers.36.self\_attn.o\_proj", | 
|  | "model.layers.37.self\_attn.o\_proj", | 
|  | "model.layers.38.self\_attn.o\_proj", | 
|  | "model.layers.39.self\_attn.o\_proj", | 
|  | "model.layers.4.self\_attn.o\_proj", | 
|  | "model.layers.40.self\_attn.o\_proj", | 
|  | "model.layers.41.self\_attn.o\_proj", | 
|  | "model.layers.42.self\_attn.o\_proj", | 
|  | "model.layers.43.self\_attn.o\_proj", | 
|  | "model.layers.44.self\_attn.o\_proj", | 
|  | "model.layers.45.self\_attn.o\_proj", | 
|  | "model.layers.46.self\_attn.o\_proj", | 
|  | "model.layers.47.self\_attn.o\_proj", | 
|  | "model.layers.5.self\_attn.o\_proj", | 
|  | "model.layers.6.self\_attn.o\_proj", | 
|  | "model.layers.7.self\_attn.o\_proj", | 
|  | "model.layers.8.self\_attn.o\_proj", | 
|  | "model.layers.9.self\_attn.o\_proj", | 
|  | "model.decoder.self\_attn.o\_proj" | 
|  | \], | 
|  | "mxfp4\_block\_size": 32, | 
|  | "quant\_method": "fp8", | 
|  | "store\_dtype": "mxfp4", | 
|  | "weight\_block\_size": \[ | 
|  | 128, | 
|  | 128 | 
|  | \] | 
|  | }, | 
|  | "rope\_parameters": { | 
|  | "partial\_rotary\_factor": 0.334, | 
|  | "rope\_theta": 10000000.0, | 
|  | "rope\_type": "default", | 
|  | "type": "default" | 
|  | }, | 
|  | "rope\_theta": 10000000.0, | 
|  | "routed\_scaling\_factor": null, | 
|  | "scoring\_func": "sigmoid", | 
|  | "sliding\_window": 128, | 
|  | "sliding\_window\_size": 128, | 
|  | "swa\_head\_dim": 192, | 
|  | "swa\_num\_attention\_heads": 64, | 
|  | "swa\_num\_key\_value\_heads": 8, | 
|  | "swa\_rope\_theta": 10000.0, | 
|  | "swa\_v\_head\_dim": 128, | 
|  | "tie\_word\_embeddings": false, | 
|  | "topk\_group": 1, | 
|  | "topk\_method": "noaux\_tc", | 
|  | "transformers\_version": "5.3.0", | 
|  | "use\_cache": true, | 
|  | "v\_head\_dim": 128, | 
|  | "video\_token\_id": 151656, | 
|  | "vision\_config": { | 
|  | "depth": 28, | 
|  | "fullatt\_block\_indexes": \[ | 
|  | 0, | 
|  | 9, | 
|  | 18, | 
|  | 27 | 
|  | \], | 
|  | "hidden\_act": "silu", | 
|  | "hidden\_size": 1280, | 
|  | "in\_chans": 3, | 
|  | "intermediate\_size": 4608, | 
|  | "num\_heads": 32, | 
|  | "num\_key\_value\_heads": 8, | 
|  | "num\_query\_groups": 4, | 
|  | "out\_hidden\_size": 4096, | 
|  | "patch\_size": 16, | 
|  | "spatial\_merge\_size": 2, | 
|  | "spatial\_patch\_size": 16, | 
|  | "temporal\_patch\_size": 2, | 
|  | "tokens\_per\_second": 2, | 
|  | "use\_sink": true, | 
|  | "visual\_token\_window\_size": 64, | 
|  | "vit\_window\_attn\_types": \[ | 
|  | -1, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | -1, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | -1, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 0, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | -1 | 
|  | \], | 
|  | "window\_size": 128 | 
|  | }, | 
|  | "vision\_end\_token\_id": 151653, | 
|  | "vision\_model\_type": "mimovl", | 
|  | "vision\_start\_token\_id": 151652, | 
|  | "vocab\_size": 152576 | 
|  | } |
