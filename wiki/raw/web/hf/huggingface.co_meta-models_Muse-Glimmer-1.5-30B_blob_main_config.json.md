---
source_url: https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B/blob/main/config.json
ingested: 2026-12-28
kind: web-capture
title: "config.json · meta-models/Muse-Glimmer-1.5-30B at main"
sha256: 61fd967eb16a285805100360da6c08f1ec6a81b0a17cf7d4c07cc4c4a94c85e9
---
### Run this model with HF Jobs

Run `meta-models/Muse-Glimmer-1.5-30B` on Hugging Face's managed compute, monitor its progress, and retrieve the results when it's done.

Paste one of these prompts into your coding agent:

#### Fine-tune on my dataset

Use HF Jobs and TRL to fine-tune https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B. Ask me which dataset to train on, then push the fine-tuned model to a new model repo. Run \`hf jobs --help\` first to learn the CLI.

#### Run batch inference

Use HF Jobs to run batch inference with https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B on the inputs in a mounted HF Bucket. Ask me which Bucket to use, then write the outputs back to it and keep each input ID. Run \`hf jobs --help\` first to learn the CLI.

#### Evaluate on a benchmark

Use HF Jobs to evaluate https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B. Ask me which benchmark to run, then save the scores and the per-example results to a new dataset repo. Run \`hf jobs --help\` first to learn the CLI.

#### Quantize for lower memory use

Use HF Jobs to create a 4-bit version of https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B. Push it to a new model repo, then reload it from there and report its memory footprint. Run \`hf jobs --help\` first to learn the CLI.

|  | { | 
|  | "architectures": \[ | 
|  | "MuseGlimmerForConditionalGeneration" | 
|  | \], | 
|  | "dtype": "bfloat16", | 
|  | "image\_token\_id": 200092, | 
|  | "model\_type": "muse\_glimmer", | 
|  | "out\_hidden\_size": 6144, | 
|  | "projector\_hidden\_act": "gelu", | 
|  | "projector\_hidden\_size": 4096, | 
|  | "text\_config": { | 
|  | "attention\_bias": false, | 
|  | "attention\_dropout": 0.0, | 
|  | "bos\_token\_id": 200000, | 
|  | "eos\_token\_id": 200001, | 
|  | "final\_logit\_softcapping": 20.0, | 
|  | "head\_dim": 128, | 
|  | "hidden\_activation": "silu", | 
|  | "hidden\_size": 6656, | 
|  | "initializer\_range": 0.02, | 
|  | "intermediate\_size": 19968, | 
|  | "layer\_rope\_theta": \[ | 
|  | 500000.0, | 
|  | 500000.0, | 
|  | 500000.0, | 
|  | 0, | 
|  | 500000.0, | 
|  | 500000.0, | 
|  | 500000.0, | 
|  | 0, | 
|  | 500000.0, | 
|  | 500000.0, | 
|  | 500000.0, | 
|  | 0, | 
|  | 500000.0, | 
|  | 500000.0, | 
|  | 500000.0, | 
|  | 0, | 
|  | 500000.0, | 
|  | 500000.0, | 
|  | 500000.0, | 
|  | 0, | 
|  | 500000.0, | 
|  | 500000.0, | 
|  | 500000.0, | 
|  | 0, | 
|  | 500000.0, | 
|  | 500000.0, | 
|  | 500000.0, | 
|  | 0, | 
|  | 500000.0, | 
|  | 500000.0, | 
|  | 500000.0, | 
|  | 0, | 
|  | 500000.0, | 
|  | 500000.0, | 
|  | 500000.0, | 
|  | 0, | 
|  | 500000.0, | 
|  | 500000.0, | 
|  | 500000.0, | 
|  | 0, | 
|  | 500000.0, | 
|  | 500000.0, | 
|  | 500000.0, | 
|  | 0, | 
|  | 500000.0, | 
|  | 500000.0, | 
|  | 500000.0, | 
|  | 0, | 
|  | 500000.0, | 
|  | 500000.0, | 
|  | 500000.0, | 
|  | 0 | 
|  | \], | 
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
|  | "max\_position\_embeddings": 1048576, | 
|  | "model\_type": "muse\_glimmer\_text", | 
|  | "num\_attention\_heads": 32, | 
|  | "num\_hidden\_layers": 52, | 
|  | "num\_key\_value\_heads": 2, | 
|  | "output\_multiplier": 0.19611613513818404, | 
|  | "pad\_token\_id": 200018, | 
|  | "post\_norm\_eps": 1e-08, | 
|  | "qk\_scale\_factor": 3.87, | 
|  | "rms\_norm\_eps": 1e-05, | 
|  | "rope\_parameters": { | 
|  | "rope\_theta": 500000.0, | 
|  | "rope\_type": "default" | 
|  | }, | 
|  | "sliding\_window": 2048, | 
|  | "tie\_word\_embeddings": false, | 
|  | "use\_cache": true, | 
|  | "vocab\_size": 202048 | 
|  | }, | 
|  | "transformers\_version": "5.15.0.dev0", | 
|  | "video\_token\_id": 200091, | 
|  | "vision\_config": { | 
|  | "hidden\_act": "gelu", | 
|  | "hidden\_size": 1536, | 
|  | "intermediate\_size": 8960, | 
|  | "layer\_norm\_eps": 1e-05, | 
|  | "layer\_types": \[ | 
|  | "window\_attention", | 
|  | "window\_attention", | 
|  | "window\_attention", | 
|  | "full\_attention", | 
|  | "window\_attention", | 
|  | "window\_attention", | 
|  | "window\_attention", | 
|  | "full\_attention", | 
|  | "window\_attention", | 
|  | "window\_attention", | 
|  | "window\_attention", | 
|  | "full\_attention", | 
|  | "window\_attention", | 
|  | "window\_attention", | 
|  | "window\_attention", | 
|  | "full\_attention", | 
|  | "window\_attention", | 
|  | "window\_attention", | 
|  | "window\_attention", | 
|  | "full\_attention", | 
|  | "window\_attention", | 
|  | "window\_attention", | 
|  | "window\_attention", | 
|  | "full\_attention", | 
|  | "window\_attention", | 
|  | "window\_attention", | 
|  | "window\_attention", | 
|  | "full\_attention", | 
|  | "window\_attention", | 
|  | "window\_attention", | 
|  | "window\_attention", | 
|  | "full\_attention", | 
|  | "window\_attention", | 
|  | "window\_attention", | 
|  | "window\_attention", | 
|  | "full\_attention", | 
|  | "window\_attention", | 
|  | "window\_attention", | 
|  | "window\_attention", | 
|  | "full\_attention", | 
|  | "window\_attention", | 
|  | "window\_attention", | 
|  | "window\_attention", | 
|  | "full\_attention", | 
|  | "window\_attention", | 
|  | "window\_attention", | 
|  | "window\_attention", | 
|  | "full\_attention", | 
|  | "window\_attention", | 
|  | "full\_attention" | 
|  | \], | 
|  | "max\_position\_embeddings": 1024, | 
|  | "merge\_size": 2, | 
|  | "model\_type": "muse\_glimmer\_vision", | 
|  | "num\_attention\_heads": 16, | 
|  | "num\_hidden\_layers": 50, | 
|  | "patch\_size": 14, | 
|  | "patch\_temporal": 2, | 
|  | "pos\_emb\_height": 32, | 
|  | "pos\_emb\_width": 32, | 
|  | "rope\_parameters": { | 
|  | "rope\_theta": 10000.0, | 
|  | "rope\_type": "default" | 
|  | }, | 
|  | "use\_ij\_pos\_encoding": true, | 
|  | "video\_compression\_ratio": 4 | 
|  | } | 
|  | } |
