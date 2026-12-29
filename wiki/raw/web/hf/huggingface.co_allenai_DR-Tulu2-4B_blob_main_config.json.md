---
source_url: https://huggingface.co/allenai/DR-Tulu2-4B/blob/main/config.json
ingested: 2026-12-28
kind: web-capture
title: "config.json · allenai/DR-Tulu2-4B at main"
sha256: ede1df3125f290404190d10c442ed327d3ff0d6cb7ac29301f2e36fd68f4c6ef
---
### Run this model with HF Jobs

Run `allenai/DR-Tulu2-4B` on Hugging Face's managed compute, monitor its progress, and retrieve the results when it's done.

Paste one of these prompts into your coding agent:

#### Fine-tune on my dataset

Use HF Jobs and TRL to fine-tune https://huggingface.co/allenai/DR-Tulu2-4B. Ask me which dataset to train on, then push the fine-tuned model to a new model repo. Run \`hf jobs --help\` first to learn the CLI.

#### Run batch inference

Use HF Jobs to run batch inference with https://huggingface.co/allenai/DR-Tulu2-4B on the inputs in a mounted HF Bucket. Ask me which Bucket to use, then write the outputs back to it and keep each input ID. Run \`hf jobs --help\` first to learn the CLI.

#### Evaluate on a benchmark

Use HF Jobs to evaluate https://huggingface.co/allenai/DR-Tulu2-4B. Ask me which benchmark to run, then save the scores and the per-example results to a new dataset repo. Run \`hf jobs --help\` first to learn the CLI.

#### Quantize for lower memory use

Use HF Jobs to create a 4-bit version of https://huggingface.co/allenai/DR-Tulu2-4B. Push it to a new model repo, then reload it from there and report its memory footprint. Run \`hf jobs --help\` first to learn the CLI.

|  | { | 
|  | "architectures": \[ | 
|  | "Qwen3\_5ForConditionalGeneration" | 
|  | \], | 
|  | "fp8": false, | 
|  | "image\_token\_id": 248056, | 
|  | "model\_type": "qwen3\_5", | 
|  | "pad\_token\_id": 248044, | 
|  | "text\_config": { | 
|  | "attention\_bias": false, | 
|  | "attention\_dropout": 0.0, | 
|  | "attn\_output\_gate": true, | 
|  | "bos\_token\_id": null, | 
|  | "dtype": "bfloat16", | 
|  | "eos\_token\_id": 248044, | 
|  | "full\_attention\_interval": 4, | 
|  | "head\_dim": 256, | 
|  | "hidden\_act": "silu", | 
|  | "hidden\_size": 2560, | 
|  | "initializer\_range": 0.02, | 
|  | "intermediate\_size": 9216, | 
|  | "layer\_types": \[ | 
|  | "linear\_attention", | 
|  | "linear\_attention", | 
|  | "linear\_attention", | 
|  | "full\_attention", | 
|  | "linear\_attention", | 
|  | "linear\_attention", | 
|  | "linear\_attention", | 
|  | "full\_attention", | 
|  | "linear\_attention", | 
|  | "linear\_attention", | 
|  | "linear\_attention", | 
|  | "full\_attention", | 
|  | "linear\_attention", | 
|  | "linear\_attention", | 
|  | "linear\_attention", | 
|  | "full\_attention", | 
|  | "linear\_attention", | 
|  | "linear\_attention", | 
|  | "linear\_attention", | 
|  | "full\_attention", | 
|  | "linear\_attention", | 
|  | "linear\_attention", | 
|  | "linear\_attention", | 
|  | "full\_attention", | 
|  | "linear\_attention", | 
|  | "linear\_attention", | 
|  | "linear\_attention", | 
|  | "full\_attention", | 
|  | "linear\_attention", | 
|  | "linear\_attention", | 
|  | "linear\_attention", | 
|  | "full\_attention" | 
|  | \], | 
|  | "linear\_conv\_kernel\_dim": 4, | 
|  | "linear\_key\_head\_dim": 128, | 
|  | "linear\_num\_key\_heads": 16, | 
|  | "linear\_num\_value\_heads": 32, | 
|  | "linear\_value\_head\_dim": 128, | 
|  | "mamba\_ssm\_dtype": "float32", | 
|  | "max\_position\_embeddings": 262144, | 
|  | "mlp\_only\_layers": \[\], | 
|  | "model\_type": "qwen3\_5\_text", | 
|  | "mtp\_num\_hidden\_layers": 1, | 
|  | "mtp\_use\_dedicated\_embeddings": false, | 
|  | "num\_attention\_heads": 16, | 
|  | "num\_hidden\_layers": 32, | 
|  | "num\_key\_value\_heads": 4, | 
|  | "pad\_token\_id": null, | 
|  | "partial\_rotary\_factor": 0.25, | 
|  | "rms\_norm\_eps": 1e-06, | 
|  | "rope\_parameters": { | 
|  | "mrope\_interleaved": true, | 
|  | "mrope\_section": \[ | 
|  | 11, | 
|  | 11, | 
|  | 10 | 
|  | \], | 
|  | "partial\_rotary\_factor": 0.25, | 
|  | "rope\_theta": 10000000, | 
|  | "rope\_type": "default" | 
|  | }, | 
|  | "tie\_word\_embeddings": true, | 
|  | "use\_cache": false, | 
|  | "vocab\_size": 248320 | 
|  | }, | 
|  | "tie\_word\_embeddings": true, | 
|  | "transformers\_version": "5.6.2", | 
|  | "use\_cache": false, | 
|  | "use\_grouped\_mm": true, | 
|  | "video\_token\_id": 248057, | 
|  | "vision\_config": { | 
|  | "deepstack\_visual\_indexes": \[\], | 
|  | "depth": 24, | 
|  | "dtype": "bfloat16", | 
|  | "hidden\_act": "gelu\_pytorch\_tanh", | 
|  | "hidden\_size": 1024, | 
|  | "in\_channels": 3, | 
|  | "initializer\_range": 0.02, | 
|  | "intermediate\_size": 4096, | 
|  | "model\_type": "qwen3\_5\_vision", | 
|  | "num\_heads": 16, | 
|  | "num\_position\_embeddings": 2304, | 
|  | "out\_hidden\_size": 2560, | 
|  | "patch\_size": 16, | 
|  | "spatial\_merge\_size": 2, | 
|  | "temporal\_patch\_size": 2 | 
|  | }, | 
|  | "vision\_end\_token\_id": 248054, | 
|  | "vision\_start\_token\_id": 248053 | 
|  | } |
