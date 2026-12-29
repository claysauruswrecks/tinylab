---
source_url: https://huggingface.co/XiaomiMiMo/MiMo-V2.5-Pro/blob/main/config.json
ingested: 2026-12-28
kind: web-capture
title: "config.json · XiaomiMiMo/MiMo-V2.5-Pro at main"
sha256: 0d2adbedeabde9a20c4ad92819564d845ac1e6c0129bf6c129f85161fbe8c77e
---
### Run this model with HF Jobs

Run `XiaomiMiMo/MiMo-V2.5-Pro` on Hugging Face's managed compute, monitor its progress, and retrieve the results when it's done.

Paste one of these prompts into your coding agent:

#### Fine-tune on my dataset

Use HF Jobs and TRL to fine-tune https://huggingface.co/XiaomiMiMo/MiMo-V2.5-Pro. Ask me which dataset to train on, then push the fine-tuned model to a new model repo. Run \`hf jobs --help\` first to learn the CLI.

#### Run batch inference

Use HF Jobs to run batch inference with https://huggingface.co/XiaomiMiMo/MiMo-V2.5-Pro on the inputs in a mounted HF Bucket. Ask me which Bucket to use, then write the outputs back to it and keep each input ID. Run \`hf jobs --help\` first to learn the CLI.

#### Evaluate on a benchmark

Use HF Jobs to evaluate https://huggingface.co/XiaomiMiMo/MiMo-V2.5-Pro. Ask me which benchmark to run, then save the scores and the per-example results to a new dataset repo. Run \`hf jobs --help\` first to learn the CLI.

#### Quantize for lower memory use

Use HF Jobs to create a 4-bit version of https://huggingface.co/XiaomiMiMo/MiMo-V2.5-Pro. Push it to a new model repo, then reload it from there and report its memory footprint. Run \`hf jobs --help\` first to learn the CLI.

|  | { | 
|  | "architectures": \[ | 
|  | "MiMoV2ForCausalLM" | 
|  | \], | 
|  | "auto\_map": { | 
|  | "AutoConfig": "configuration\_mimo\_v2.MiMoV2Config", | 
|  | "AutoModel": "modeling\_mimo\_v2.MiMoV2Model", | 
|  | "AutoModelForCausalLM": "modeling\_mimo\_v2.MiMoV2ForCausalLM" | 
|  | }, | 
|  | "quantization\_config": { | 
|  | "activation\_scheme": "dynamic", | 
|  | "fmt": "e4m3", | 
|  | "quant\_method": "fp8", | 
|  | "weight\_block\_size": \[ | 
|  | 128, | 
|  | 128 | 
|  | \], | 
|  | "ignored\_layers": \[ | 
|  | "model.layers.0.self\_attn.o\_proj", | 
|  | "model.layers.1.self\_attn.o\_proj", | 
|  | "model.layers.2.self\_attn.o\_proj", | 
|  | "model.layers.3.self\_attn.o\_proj", | 
|  | "model.layers.4.self\_attn.o\_proj", | 
|  | "model.layers.5.self\_attn.o\_proj", | 
|  | "model.layers.6.self\_attn.o\_proj", | 
|  | "model.layers.7.self\_attn.o\_proj", | 
|  | "model.layers.8.self\_attn.o\_proj", | 
|  | "model.layers.9.self\_attn.o\_proj", | 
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
|  | "model.layers.40.self\_attn.o\_proj", | 
|  | "model.layers.41.self\_attn.o\_proj", | 
|  | "model.layers.42.self\_attn.o\_proj", | 
|  | "model.layers.43.self\_attn.o\_proj", | 
|  | "model.layers.44.self\_attn.o\_proj", | 
|  | "model.layers.45.self\_attn.o\_proj", | 
|  | "model.layers.46.self\_attn.o\_proj", | 
|  | "model.layers.47.self\_attn.o\_proj", | 
|  | "model.layers.48.self\_attn.o\_proj", | 
|  | "model.layers.49.self\_attn.o\_proj", | 
|  | "model.layers.50.self\_attn.o\_proj", | 
|  | "model.layers.51.self\_attn.o\_proj", | 
|  | "model.layers.52.self\_attn.o\_proj", | 
|  | "model.layers.53.self\_attn.o\_proj", | 
|  | "model.layers.54.self\_attn.o\_proj", | 
|  | "model.layers.55.self\_attn.o\_proj", | 
|  | "model.layers.56.self\_attn.o\_proj", | 
|  | "model.layers.57.self\_attn.o\_proj", | 
|  | "model.layers.58.self\_attn.o\_proj", | 
|  | "model.layers.59.self\_attn.o\_proj", | 
|  | "model.layers.60.self\_attn.o\_proj", | 
|  | "model.layers.61.self\_attn.o\_proj", | 
|  | "model.layers.62.self\_attn.o\_proj", | 
|  | "model.layers.63.self\_attn.o\_proj", | 
|  | "model.layers.64.self\_attn.o\_proj", | 
|  | "model.layers.65.self\_attn.o\_proj", | 
|  | "model.layers.66.self\_attn.o\_proj", | 
|  | "model.layers.67.self\_attn.o\_proj", | 
|  | "model.layers.68.self\_attn.o\_proj", | 
|  | "model.layers.69.self\_attn.o\_proj", | 
|  | "model.decoder.self\_attn.o\_proj" | 
|  | \] | 
|  | }, | 
|  | "add\_full\_attention\_sink\_bias": false, | 
|  | "add\_swa\_attention\_sink\_bias": true, | 
|  | "attention\_bias": false, | 
|  | "attention\_chunk\_size": 128, | 
|  | "attention\_dropout": 0.0, | 
|  | "attention\_projection\_layout": "fused\_qkv", | 
|  | "attention\_value\_scale": 0.612, | 
|  | "head\_dim": 192, | 
|  | "hidden\_act": "silu", | 
|  | "hidden\_size": 6144, | 
|  | "hybrid\_layer\_pattern": \[ | 
|  | 0, 1, 1, 1, 1, 1, 1, | 
|  | 0, 1, 1, 1, 1, 1, 1, 1, | 
|  | 0, 1, 1, 1, 1, 1, 1, 1, | 
|  | 0, 1, 1, 1, 1, 1, 1, 1, | 
|  | 0, 1, 1, 1, 1, 1, 1, 1, | 
|  | 0, 1, 1, 1, 1, 1, 1, 1, | 
|  | 0, 1, 1, 1, 1, 1, 1, 1, | 
|  | 0, 1, 1, 1, 1, 1, 1, | 
|  | 0, 1, 1, 1, 1, 1, 1, | 
|  | 0 | 
|  | \], | 
|  | "initializer\_range": 0.02, | 
|  | "intermediate\_size": 16384, | 
|  | "layernorm\_epsilon": 1e-05, | 
|  | "max\_position\_embeddings": 1048576, | 
|  | "model\_type": "mimo\_v2", | 
|  | "moe\_intermediate\_size": 2048, | 
|  | "moe\_layer\_freq": \[ | 
|  | 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, | 
|  | 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, | 
|  | 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, | 
|  | 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, | 
|  | 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, | 
|  | 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, | 
|  | 1, 1, 1, 1, 1, 1, 1, 1, 1, 1 | 
|  | \], | 
|  | "n\_group": 1, | 
|  | "n\_routed\_experts": 384, | 
|  | "n\_shared\_experts": null, | 
|  | "norm\_topk\_prob": true, | 
|  | "num\_attention\_heads": 128, | 
|  | "num\_experts\_per\_tok": 8, | 
|  | "num\_hidden\_layers": 70, | 
|  | "num\_key\_value\_heads": 8, | 
|  | "partial\_rotary\_factor": 0.334, | 
|  | "rope\_theta": 10000000, | 
|  | "routed\_scaling\_factor": null, | 
|  | "scoring\_func": "sigmoid", | 
|  | "sliding\_window": 128, | 
|  | "sliding\_window\_size": 128, | 
|  | "swa\_head\_dim": 192, | 
|  | "swa\_num\_attention\_heads": 128, | 
|  | "swa\_num\_key\_value\_heads": 8, | 
|  | "swa\_rope\_theta": 10000, | 
|  | "swa\_v\_head\_dim": 128, | 
|  | "tie\_word\_embeddings": false, | 
|  | "topk\_group": 1, | 
|  | "topk\_method": "noaux\_tc", | 
|  | "torch\_dtype": "bfloat16", | 
|  | "transformers\_version": "4.57.1", | 
|  | "use\_cache": true, | 
|  | "v\_head\_dim": 128, | 
|  | "vocab\_size": 152576 | 
|  | } |
