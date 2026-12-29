---
source_url: https://huggingface.co/CohereLabs/command-a-plus-05-2026-w4a4/blob/main/config.json
ingested: 2026-12-28
kind: web-capture
title: "config.json · CohereLabs/command-a-plus-05-2026-w4a4 at main"
sha256: ee9fe22580ebc74b3ce5393a40fde7488fda98504895bddc059580a5ad02b3c6
---
### Run this model with HF Jobs

Run `CohereLabs/command-a-plus-05-2026-w4a4` on Hugging Face's managed compute, monitor its progress, and retrieve the results when it's done.

Paste one of these prompts into your coding agent:

#### Fine-tune on my dataset

Use HF Jobs and TRL to fine-tune https://huggingface.co/CohereLabs/command-a-plus-05-2026-w4a4. Ask me which dataset to train on, then push the fine-tuned model to a new model repo. Run \`hf jobs --help\` first to learn the CLI.

#### Run batch inference

Use HF Jobs to run batch inference with https://huggingface.co/CohereLabs/command-a-plus-05-2026-w4a4 on the inputs in a mounted HF Bucket. Ask me which Bucket to use, then write the outputs back to it and keep each input ID. Run \`hf jobs --help\` first to learn the CLI.

#### Evaluate on a benchmark

Use HF Jobs to evaluate https://huggingface.co/CohereLabs/command-a-plus-05-2026-w4a4. Ask me which benchmark to run, then save the scores and the per-example results to a new dataset repo. Run \`hf jobs --help\` first to learn the CLI.

|  | { | 
|  | "alignment\_activation\_fn": "swiglu", | 
|  | "alignment\_intermediate\_size": 12288, | 
|  | "architectures": \[ | 
|  | "Cohere2VisionForConditionalGeneration" | 
|  | \], | 
|  | "downsample\_factor": 2, | 
|  | "dtype": "bfloat16", | 
|  | "enable\_adapter\_layer\_norm": false, | 
|  | "image\_token": 255031, | 
|  | "image\_token\_id": 255031, | 
|  | "max\_splits\_per\_img": 12, | 
|  | "model\_type": "cohere2\_vision", | 
|  | "text\_config": { | 
|  | "\_sliding\_window\_pattern": 4, | 
|  | "architectures": \[ | 
|  | "Cohere2MoeForCausalLM" | 
|  | \], | 
|  | "attention\_bias": false, | 
|  | "attention\_dropout": 0.0, | 
|  | "bos\_token\_id": 2, | 
|  | "expert\_selection\_fn": "sigmoid", | 
|  | "first\_k\_dense\_replace": 0, | 
|  | "head\_dim": 128, | 
|  | "hidden\_act": "silu", | 
|  | "hidden\_size": 4096, | 
|  | "initializer\_range": 0.02, | 
|  | "intermediate\_size": 4096, | 
|  | "layer\_norm\_eps": 1e-05, | 
|  | "layer\_switch": 4, | 
|  | "layer\_types": \[ | 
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
|  | "max\_position\_embeddings": 200000, | 
|  | "model\_type": "cohere2\_moe", | 
|  | "norm\_topk\_prob": true, | 
|  | "norm\_type": "layer\_norm", | 
|  | "num\_attention\_heads": 128, | 
|  | "num\_experts": 128, | 
|  | "num\_experts\_per\_tok": 8, | 
|  | "num\_hidden\_layers": 32, | 
|  | "num\_key\_value\_heads": 8, | 
|  | "num\_shared\_experts": 4, | 
|  | "order\_of\_interleaved\_layers": "local\_attn\_first", | 
|  | "position\_embedding\_type": "rope\_gptj", | 
|  | "prefix\_dense\_intermediate\_size": 16384, | 
|  | "prefix\_dense\_sliding\_window\_pattern": 1, | 
|  | "rms\_norm\_eps": null, | 
|  | "rope\_scaling": null, | 
|  | "rope\_theta": 50000, | 
|  | "rotary\_pct": 1.0, | 
|  | "shared\_expert\_combination\_strategy": "average", | 
|  | "sliding\_window": 4096, | 
|  | "transformer\_block\_type": "parallel", | 
|  | "use\_cache": true, | 
|  | "use\_embedding\_sharing": true, | 
|  | "use\_gated\_activation": true, | 
|  | "use\_parallel\_embedding": false, | 
|  | "use\_qk\_norm": false, | 
|  | "vocab\_size": 262144 | 
|  | }, | 
|  | "transformers\_version": "4.56.2.4", | 
|  | "vision\_config": { | 
|  | "attention\_dropout": 0.0, | 
|  | "hidden\_act": "gelu\_pytorch\_tanh", | 
|  | "hidden\_size": 1152, | 
|  | "image\_size": 512, | 
|  | "intermediate\_size": 4304, | 
|  | "layer\_norm\_eps": 1e-06, | 
|  | "model\_type": "siglip\_vision\_model", | 
|  | "num\_attention\_heads": 16, | 
|  | "num\_channels": 3, | 
|  | "num\_hidden\_layers": 27, | 
|  | "patch\_size": 16, | 
|  | "vision\_use\_head": false | 
|  | }, | 
|  | "vision\_feature\_layer": -1, | 
|  | "vision\_feature\_select\_strategy": "full", | 
|  | "quantization\_config": { | 
|  | "config\_groups": { | 
|  | "group\_0": { | 
|  | "targets": \[ | 
|  | "Linear" | 
|  | \], | 
|  | "weights": { | 
|  | "num\_bits": 4, | 
|  | "type": "float", | 
|  | "symmetric": true, | 
|  | "group\_size": 16, | 
|  | "strategy": "tensor\_group", | 
|  | "block\_structure": null, | 
|  | "dynamic": false, | 
|  | "actorder": null, | 
|  | "scale\_dtype": "torch.float8\_e4m3fn", | 
|  | "zp\_dtype": null, | 
|  | "observer": "memoryless\_minmax", | 
|  | "observer\_kwargs": {} | 
|  | }, | 
|  | "input\_activations": { | 
|  | "num\_bits": 4, | 
|  | "type": "float", | 
|  | "symmetric": true, | 
|  | "group\_size": 16, | 
|  | "strategy": "tensor\_group", | 
|  | "block\_structure": null, | 
|  | "dynamic": "local", | 
|  | "actorder": null, | 
|  | "scale\_dtype": null, | 
|  | "zp\_dtype": null, | 
|  | "observer": "static\_minmax", | 
|  | "observer\_kwargs": {} | 
|  | }, | 
|  | "output\_activations": null | 
|  | } | 
|  | }, | 
|  | "kv\_cache\_scheme": null, | 
|  | "format": "nvfp4-pack-quantized", | 
|  | "quantization\_status": "compressed", | 
|  | "global\_compression\_ratio": null, | 
|  | "ignore": \[ | 
|  | "model.language\_model.layers.0.mlp.gate", | 
|  | "model.language\_model.layers.0.self\_attn.k\_proj", | 
|  | "model.language\_model.layers.0.self\_attn.o\_proj", | 
|  | "model.language\_model.layers.0.self\_attn.q\_proj", | 
|  | "model.language\_model.layers.0.self\_attn.v\_proj", | 
|  | "model.language\_model.layers.1.mlp.gate", | 
|  | "model.language\_model.layers.1.self\_attn.k\_proj", | 
|  | "model.language\_model.layers.1.self\_attn.o\_proj", | 
|  | "model.language\_model.layers.1.self\_attn.q\_proj", | 
|  | "model.language\_model.layers.1.self\_attn.v\_proj", | 
|  | "model.language\_model.layers.10.mlp.gate", | 
|  | "model.language\_model.layers.10.self\_attn.k\_proj", | 
|  | "model.language\_model.layers.10.self\_attn.o\_proj", | 
|  | "model.language\_model.layers.10.self\_attn.q\_proj", | 
|  | "model.language\_model.layers.10.self\_attn.v\_proj", | 
|  | "model.language\_model.layers.11.mlp.gate", | 
|  | "model.language\_model.layers.11.self\_attn.k\_proj", | 
|  | "model.language\_model.layers.11.self\_attn.o\_proj", | 
|  | "model.language\_model.layers.11.self\_attn.q\_proj", | 
|  | "model.language\_model.layers.11.self\_attn.v\_proj", | 
|  | "model.language\_model.layers.12.mlp.gate", | 
|  | "model.language\_model.layers.12.self\_attn.k\_proj", | 
|  | "model.language\_model.layers.12.self\_attn.o\_proj", | 
|  | "model.language\_model.layers.12.self\_attn.q\_proj", | 
|  | "model.language\_model.layers.12.self\_attn.v\_proj", | 
|  | "model.language\_model.layers.13.mlp.gate", | 
|  | "model.language\_model.layers.13.self\_attn.k\_proj", | 
|  | "model.language\_model.layers.13.self\_attn.o\_proj", | 
|  | "model.language\_model.layers.13.self\_attn.q\_proj", | 
|  | "model.language\_model.layers.13.self\_attn.v\_proj", | 
|  | "model.language\_model.layers.14.mlp.gate", | 
|  | "model.language\_model.layers.14.self\_attn.k\_proj", | 
|  | "model.language\_model.layers.14.self\_attn.o\_proj", | 
|  | "model.language\_model.layers.14.self\_attn.q\_proj", | 
|  | "model.language\_model.layers.14.self\_attn.v\_proj", | 
|  | "model.language\_model.layers.15.mlp.gate", | 
|  | "model.language\_model.layers.15.self\_attn.k\_proj", | 
|  | "model.language\_model.layers.15.self\_attn.o\_proj", | 
|  | "model.language\_model.layers.15.self\_attn.q\_proj", | 
|  | "model.language\_model.layers.15.self\_attn.v\_proj", | 
|  | "model.language\_model.layers.16.mlp.gate", | 
|  | "model.language\_model.layers.16.self\_attn.k\_proj", | 
|  | "model.language\_model.layers.16.self\_attn.o\_proj", | 
|  | "model.language\_model.layers.16.self\_attn.q\_proj", | 
|  | "model.language\_model.layers.16.self\_attn.v\_proj", | 
|  | "model.language\_model.layers.17.mlp.gate", | 
|  | "model.language\_model.layers.17.self\_attn.k\_proj", | 
|  | "model.language\_model.layers.17.self\_attn.o\_proj", | 
|  | "model.language\_model.layers.17.self\_attn.q\_proj", | 
|  | "model.language\_model.layers.17.self\_attn.v\_proj", | 
|  | "model.language\_model.layers.18.mlp.gate", | 
|  | "model.language\_model.layers.18.self\_attn.k\_proj", | 
|  | "model.language\_model.layers.18.self\_attn.o\_proj", | 
|  | "model.language\_model.layers.18.self\_attn.q\_proj", | 
|  | "model.language\_model.layers.18.self\_attn.v\_proj", | 
|  | "model.language\_model.layers.19.mlp.gate", | 
|  | "model.language\_model.layers.19.self\_attn.k\_proj", | 
|  | "model.language\_model.layers.19.self\_attn.o\_proj", | 
|  | "model.language\_model.layers.19.self\_attn.q\_proj", | 
|  | "model.language\_model.layers.19.self\_attn.v\_proj", | 
|  | "model.language\_model.layers.2.mlp.gate", | 
|  | "model.language\_model.layers.2.self\_attn.k\_proj", | 
|  | "model.language\_model.layers.2.self\_attn.o\_proj", | 
|  | "model.language\_model.layers.2.self\_attn.q\_proj", | 
|  | "model.language\_model.layers.2.self\_attn.v\_proj", | 
|  | "model.language\_model.layers.20.mlp.gate", | 
|  | "model.language\_model.layers.20.self\_attn.k\_proj", | 
|  | "model.language\_model.layers.20.self\_attn.o\_proj", | 
|  | "model.language\_model.layers.20.self\_attn.q\_proj", | 
|  | "model.language\_model.layers.20.self\_attn.v\_proj", | 
|  | "model.language\_model.layers.21.mlp.gate", | 
|  | "model.language\_model.layers.21.self\_attn.k\_proj", | 
|  | "model.language\_model.layers.21.self\_attn.o\_proj", | 
|  | "model.language\_model.layers.21.self\_attn.q\_proj", | 
|  | "model.language\_model.layers.21.self\_attn.v\_proj", | 
|  | "model.language\_model.layers.22.mlp.gate", | 
|  | "model.language\_model.layers.22.self\_attn.k\_proj", | 
|  | "model.language\_model.layers.22.self\_attn.o\_proj", | 
|  | "model.language\_model.layers.22.self\_attn.q\_proj", | 
|  | "model.language\_model.layers.22.self\_attn.v\_proj", | 
|  | "model.language\_model.layers.23.mlp.gate", | 
|  | "model.language\_model.layers.23.self\_attn.k\_proj", | 
|  | "model.language\_model.layers.23.self\_attn.o\_proj", | 
|  | "model.language\_model.layers.23.self\_attn.q\_proj", | 
|  | "model.language\_model.layers.23.self\_attn.v\_proj", | 
|  | "model.language\_model.layers.24.mlp.gate", | 
|  | "model.language\_model.layers.24.self\_attn.k\_proj", | 
|  | "model.language\_model.layers.24.self\_attn.o\_proj", | 
|  | "model.language\_model.layers.24.self\_attn.q\_proj", | 
|  | "model.language\_model.layers.24.self\_attn.v\_proj", | 
|  | "model.language\_model.layers.25.mlp.gate", | 
|  | "model.language\_model.layers.25.self\_attn.k\_proj", | 
|  | "model.language\_model.layers.25.self\_attn.o\_proj", | 
|  | "model.language\_model.layers.25.self\_attn.q\_proj", | 
|  | "model.language\_model.layers.25.self\_attn.v\_proj", | 
|  | "model.language\_model.layers.26.mlp.gate", | 
|  | "model.language\_model.layers.26.self\_attn.k\_proj", | 
|  | "model.language\_model.layers.26.self\_attn.o\_proj", | 
|  | "model.language\_model.layers.26.self\_attn.q\_proj", | 
|  | "model.language\_model.layers.26.self\_attn.v\_proj", | 
|  | "model.language\_model.layers.27.mlp.gate", | 
|  | "model.language\_model.layers.27.self\_attn.k\_proj", | 
|  | "model.language\_model.layers.27.self\_attn.o\_proj", | 
|  | "model.language\_model.layers.27.self\_attn.q\_proj", | 
|  | "model.language\_model.layers.27.self\_attn.v\_proj", | 
|  | "model.language\_model.layers.28.mlp.gate", | 
|  | "model.language\_model.layers.28.self\_attn.k\_proj", | 
|  | "model.language\_model.layers.28.self\_attn.o\_proj", | 
|  | "model.language\_model.layers.28.self\_attn.q\_proj", | 
|  | "model.language\_model.layers.28.self\_attn.v\_proj", | 
|  | "model.language\_model.layers.29.mlp.gate", | 
|  | "model.language\_model.layers.29.self\_attn.k\_proj", | 
|  | "model.language\_model.layers.29.self\_attn.o\_proj", | 
|  | "model.language\_model.layers.29.self\_attn.q\_proj", | 
|  | "model.language\_model.layers.29.self\_attn.v\_proj", | 
|  | "model.language\_model.layers.3.mlp.gate", | 
|  | "model.language\_model.layers.3.self\_attn.k\_proj", | 
|  | "model.language\_model.layers.3.self\_attn.o\_proj", | 
|  | "model.language\_model.layers.3.self\_attn.q\_proj", | 
|  | "model.language\_model.layers.3.self\_attn.v\_proj", | 
|  | "model.language\_model.layers.30.mlp.gate", | 
|  | "model.language\_model.layers.30.self\_attn.k\_proj", | 
|  | "model.language\_model.layers.30.self\_attn.o\_proj", | 
|  | "model.language\_model.layers.30.self\_attn.q\_proj", | 
|  | "model.language\_model.layers.30.self\_attn.v\_proj", | 
|  | "model.language\_model.layers.31.mlp.gate", | 
|  | "model.language\_model.layers.31.self\_attn.k\_proj", | 
|  | "model.language\_model.layers.31.self\_attn.o\_proj", | 
|  | "model.language\_model.layers.31.self\_attn.q\_proj", | 
|  | "model.language\_model.layers.31.self\_attn.v\_proj", | 
|  | "model.language\_model.layers.4.mlp.gate", | 
|  | "model.language\_model.layers.4.self\_attn.k\_proj", | 
|  | "model.language\_model.layers.4.self\_attn.o\_proj", | 
|  | "model.language\_model.layers.4.self\_attn.q\_proj", | 
|  | "model.language\_model.layers.4.self\_attn.v\_proj", | 
|  | "model.language\_model.layers.5.mlp.gate", | 
|  | "model.language\_model.layers.5.self\_attn.k\_proj", | 
|  | "model.language\_model.layers.5.self\_attn.o\_proj", | 
|  | "model.language\_model.layers.5.self\_attn.q\_proj", | 
|  | "model.language\_model.layers.5.self\_attn.v\_proj", | 
|  | "model.language\_model.layers.6.mlp.gate", | 
|  | "model.language\_model.layers.6.self\_attn.k\_proj", | 
|  | "model.language\_model.layers.6.self\_attn.o\_proj", | 
|  | "model.language\_model.layers.6.self\_attn.q\_proj", | 
|  | "model.language\_model.layers.6.self\_attn.v\_proj", | 
|  | "model.language\_model.layers.7.mlp.gate", | 
|  | "model.language\_model.layers.7.self\_attn.k\_proj", | 
|  | "model.language\_model.layers.7.self\_attn.o\_proj", | 
|  | "model.language\_model.layers.7.self\_attn.q\_proj", | 
|  | "model.language\_model.layers.7.self\_attn.v\_proj", | 
|  | "model.language\_model.layers.8.mlp.gate", | 
|  | "model.language\_model.layers.8.self\_attn.k\_proj", | 
|  | "model.language\_model.layers.8.self\_attn.o\_proj", | 
|  | "model.language\_model.layers.8.self\_attn.q\_proj", | 
|  | "model.language\_model.layers.8.self\_attn.v\_proj", | 
|  | "model.language\_model.layers.9.mlp.gate", | 
|  | "model.language\_model.layers.9.self\_attn.k\_proj", | 
|  | "model.language\_model.layers.9.self\_attn.o\_proj", | 
|  | "model.language\_model.layers.9.self\_attn.q\_proj", | 
|  | "model.language\_model.layers.9.self\_attn.v\_proj", | 
|  | "model.multi\_modal\_projector.linear\_1", | 
|  | "model.multi\_modal\_projector.linear\_2", | 
|  | "model.vision\_tower.vision\_model.embeddings.patch\_embedding", | 
|  | "model.vision\_tower.vision\_model.embeddings.position\_embedding", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.0.layer\_norm1", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.0.layer\_norm2", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.0.mlp.fc1", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.0.mlp.fc2", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.0.self\_attn.k\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.0.self\_attn.out\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.0.self\_attn.q\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.0.self\_attn.v\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.1.layer\_norm1", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.1.layer\_norm2", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.1.mlp.fc1", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.1.mlp.fc2", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.1.self\_attn.k\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.1.self\_attn.out\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.1.self\_attn.q\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.1.self\_attn.v\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.10.layer\_norm1", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.10.layer\_norm2", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.10.mlp.fc1", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.10.mlp.fc2", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.10.self\_attn.k\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.10.self\_attn.out\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.10.self\_attn.q\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.10.self\_attn.v\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.11.layer\_norm1", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.11.layer\_norm2", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.11.mlp.fc1", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.11.mlp.fc2", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.11.self\_attn.k\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.11.self\_attn.out\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.11.self\_attn.q\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.11.self\_attn.v\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.12.layer\_norm1", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.12.layer\_norm2", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.12.mlp.fc1", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.12.mlp.fc2", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.12.self\_attn.k\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.12.self\_attn.out\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.12.self\_attn.q\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.12.self\_attn.v\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.13.layer\_norm1", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.13.layer\_norm2", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.13.mlp.fc1", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.13.mlp.fc2", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.13.self\_attn.k\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.13.self\_attn.out\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.13.self\_attn.q\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.13.self\_attn.v\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.14.layer\_norm1", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.14.layer\_norm2", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.14.mlp.fc1", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.14.mlp.fc2", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.14.self\_attn.k\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.14.self\_attn.out\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.14.self\_attn.q\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.14.self\_attn.v\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.15.layer\_norm1", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.15.layer\_norm2", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.15.mlp.fc1", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.15.mlp.fc2", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.15.self\_attn.k\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.15.self\_attn.out\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.15.self\_attn.q\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.15.self\_attn.v\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.16.layer\_norm1", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.16.layer\_norm2", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.16.mlp.fc1", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.16.mlp.fc2", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.16.self\_attn.k\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.16.self\_attn.out\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.16.self\_attn.q\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.16.self\_attn.v\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.17.layer\_norm1", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.17.layer\_norm2", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.17.mlp.fc1", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.17.mlp.fc2", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.17.self\_attn.k\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.17.self\_attn.out\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.17.self\_attn.q\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.17.self\_attn.v\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.18.layer\_norm1", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.18.layer\_norm2", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.18.mlp.fc1", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.18.mlp.fc2", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.18.self\_attn.k\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.18.self\_attn.out\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.18.self\_attn.q\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.18.self\_attn.v\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.19.layer\_norm1", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.19.layer\_norm2", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.19.mlp.fc1", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.19.mlp.fc2", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.19.self\_attn.k\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.19.self\_attn.out\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.19.self\_attn.q\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.19.self\_attn.v\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.2.layer\_norm1", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.2.layer\_norm2", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.2.mlp.fc1", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.2.mlp.fc2", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.2.self\_attn.k\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.2.self\_attn.out\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.2.self\_attn.q\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.2.self\_attn.v\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.20.layer\_norm1", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.20.layer\_norm2", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.20.mlp.fc1", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.20.mlp.fc2", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.20.self\_attn.k\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.20.self\_attn.out\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.20.self\_attn.q\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.20.self\_attn.v\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.21.layer\_norm1", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.21.layer\_norm2", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.21.mlp.fc1", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.21.mlp.fc2", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.21.self\_attn.k\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.21.self\_attn.out\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.21.self\_attn.q\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.21.self\_attn.v\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.22.layer\_norm1", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.22.layer\_norm2", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.22.mlp.fc1", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.22.mlp.fc2", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.22.self\_attn.k\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.22.self\_attn.out\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.22.self\_attn.q\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.22.self\_attn.v\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.23.layer\_norm1", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.23.layer\_norm2", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.23.mlp.fc1", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.23.mlp.fc2", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.23.self\_attn.k\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.23.self\_attn.out\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.23.self\_attn.q\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.23.self\_attn.v\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.24.layer\_norm1", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.24.layer\_norm2", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.24.mlp.fc1", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.24.mlp.fc2", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.24.self\_attn.k\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.24.self\_attn.out\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.24.self\_attn.q\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.24.self\_attn.v\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.25.layer\_norm1", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.25.layer\_norm2", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.25.mlp.fc1", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.25.mlp.fc2", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.25.self\_attn.k\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.25.self\_attn.out\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.25.self\_attn.q\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.25.self\_attn.v\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.26.layer\_norm1", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.26.layer\_norm2", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.26.mlp.fc1", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.26.mlp.fc2", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.26.self\_attn.k\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.26.self\_attn.out\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.26.self\_attn.q\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.26.self\_attn.v\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.3.layer\_norm1", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.3.layer\_norm2", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.3.mlp.fc1", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.3.mlp.fc2", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.3.self\_attn.k\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.3.self\_attn.out\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.3.self\_attn.q\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.3.self\_attn.v\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.4.layer\_norm1", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.4.layer\_norm2", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.4.mlp.fc1", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.4.mlp.fc2", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.4.self\_attn.k\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.4.self\_attn.out\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.4.self\_attn.q\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.4.self\_attn.v\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.5.layer\_norm1", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.5.layer\_norm2", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.5.mlp.fc1", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.5.mlp.fc2", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.5.self\_attn.k\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.5.self\_attn.out\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.5.self\_attn.q\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.5.self\_attn.v\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.6.layer\_norm1", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.6.layer\_norm2", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.6.mlp.fc1", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.6.mlp.fc2", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.6.self\_attn.k\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.6.self\_attn.out\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.6.self\_attn.q\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.6.self\_attn.v\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.7.layer\_norm1", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.7.layer\_norm2", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.7.mlp.fc1", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.7.mlp.fc2", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.7.self\_attn.k\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.7.self\_attn.out\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.7.self\_attn.q\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.7.self\_attn.v\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.8.layer\_norm1", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.8.layer\_norm2", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.8.mlp.fc1", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.8.mlp.fc2", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.8.self\_attn.k\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.8.self\_attn.out\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.8.self\_attn.q\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.8.self\_attn.v\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.9.layer\_norm1", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.9.layer\_norm2", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.9.mlp.fc1", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.9.mlp.fc2", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.9.self\_attn.k\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.9.self\_attn.out\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.9.self\_attn.q\_proj", | 
|  | "model.vision\_tower.vision\_model.encoder.layers.9.self\_attn.v\_proj", | 
|  | "model.vision\_tower.vision\_model.post\_layernorm" | 
|  | \], | 
|  | "version": "0.15.1.dev6+g077e752", | 
|  | "quant\_method": "compressed-tensors", | 
|  | "sparsity\_config": {}, | 
|  | "transform\_config": {} | 
|  | } | 
|  | } |
