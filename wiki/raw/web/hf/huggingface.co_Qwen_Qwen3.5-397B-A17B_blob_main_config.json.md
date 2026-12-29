---
source_url: https://huggingface.co/Qwen/Qwen3.5-397B-A17B/blob/main/config.json
ingested: 2026-12-28
kind: web-capture
title: "config.json · Qwen/Qwen3.5-397B-A17B at main"
sha256: 05fb73fae3aa5cc903c59f14f56c0071996de0ab5f6b1276bb66c9a2a3228f4f
---
### Run this model with HF Jobs

Run `Qwen/Qwen3.5-397B-A17B` on Hugging Face's managed compute, monitor its progress, and retrieve the results when it's done.

Paste one of these prompts into your coding agent:

#### Fine-tune on my dataset

Use HF Jobs and TRL to fine-tune https://huggingface.co/Qwen/Qwen3.5-397B-A17B. Ask me which dataset to train on, then push the fine-tuned model to a new model repo. Run \`hf jobs --help\` first to learn the CLI.

#### Run batch inference

Use HF Jobs to run batch inference with https://huggingface.co/Qwen/Qwen3.5-397B-A17B on the inputs in a mounted HF Bucket. Ask me which Bucket to use, then write the outputs back to it and keep each input ID. Run \`hf jobs --help\` first to learn the CLI.

#### Evaluate on a benchmark

Use HF Jobs to evaluate https://huggingface.co/Qwen/Qwen3.5-397B-A17B. Ask me which benchmark to run, then save the scores and the per-example results to a new dataset repo. Run \`hf jobs --help\` first to learn the CLI.

#### Quantize for lower memory use

Use HF Jobs to create a 4-bit version of https://huggingface.co/Qwen/Qwen3.5-397B-A17B. Push it to a new model repo, then reload it from there and report its memory footprint. Run \`hf jobs --help\` first to learn the CLI.

|  | { | 
|  | "architectures": \[ | 
|  | "Qwen3\_5MoeForConditionalGeneration" | 
|  | \], | 
|  | "image\_token\_id": 248056, | 
|  | "model\_type": "qwen3\_5\_moe", | 
|  | "text\_config": { | 
|  | "attention\_bias": false, | 
|  | "attention\_dropout": 0.0, | 
|  | "attn\_output\_gate": true, | 
|  | "dtype": "bfloat16", | 
|  | "eos\_token\_id": 248044, | 
|  | "full\_attention\_interval": 4, | 
|  | "head\_dim": 256, | 
|  | "hidden\_act": "silu", | 
|  | "hidden\_size": 4096, | 
|  | "initializer\_range": 0.02, | 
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
|  | "linear\_num\_value\_heads": 64, | 
|  | "linear\_value\_head\_dim": 128, | 
|  | "max\_position\_embeddings": 262144, | 
|  | "mlp\_only\_layers": \[\], | 
|  | "model\_type": "qwen3\_5\_moe\_text", | 
|  | "moe\_intermediate\_size": 1024, | 
|  | "mtp\_num\_hidden\_layers": 1, | 
|  | "mtp\_use\_dedicated\_embeddings": false, | 
|  | "num\_attention\_heads": 32, | 
|  | "num\_experts": 512, | 
|  | "num\_experts\_per\_tok": 10, | 
|  | "num\_hidden\_layers": 60, | 
|  | "num\_key\_value\_heads": 2, | 
|  | "rms\_norm\_eps": 1e-06, | 
|  | "router\_aux\_loss\_coef": 0.001, | 
|  | "shared\_expert\_intermediate\_size": 1024, | 
|  | "use\_cache": true, | 
|  | "vocab\_size": 248320, | 
|  | "mamba\_ssm\_dtype": "float32", | 
|  | "rope\_parameters": { | 
|  | "mrope\_interleaved": true, | 
|  | "mrope\_section": \[ | 
|  | 11, | 
|  | 11, | 
|  | 10 | 
|  | \], | 
|  | "rope\_type": "default", | 
|  | "rope\_theta": 10000000, | 
|  | "partial\_rotary\_factor": 0.25 | 
|  | } | 
|  | }, | 
|  | "tie\_word\_embeddings": false, | 
|  | "transformers\_version": "4.57.0.dev0", | 
|  | "video\_token\_id": 248057, | 
|  | "vision\_config": { | 
|  | "deepstack\_visual\_indexes": \[\], | 
|  | "depth": 27, | 
|  | "hidden\_act": "gelu\_pytorch\_tanh", | 
|  | "hidden\_size": 1152, | 
|  | "in\_channels": 3, | 
|  | "initializer\_range": 0.02, | 
|  | "intermediate\_size": 4304, | 
|  | "model\_type": "qwen3\_5\_moe", | 
|  | "num\_heads": 16, | 
|  | "num\_position\_embeddings": 2304, | 
|  | "out\_hidden\_size": 4096, | 
|  | "patch\_size": 16, | 
|  | "spatial\_merge\_size": 2, | 
|  | "temporal\_patch\_size": 2 | 
|  | }, | 
|  | "vision\_end\_token\_id": 248054, | 
|  | "vision\_start\_token\_id": 248053 | 
|  | } |
