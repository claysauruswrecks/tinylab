---
source_url: https://huggingface.co/google/gemma-4-26B-A4B-it/blob/main/config.json
ingested: 2026-12-28
kind: web-capture
title: "config.json · google/gemma-4-26B-A4B-it at main"
sha256: 505ee20d268065ad79e4231e27cb53231439d9eecaf5d8a442cf788208d9900b
---
### Run this model with HF Jobs

Run `google/gemma-4-26B-A4B-it` on Hugging Face's managed compute, monitor its progress, and retrieve the results when it's done.

Paste one of these prompts into your coding agent:

#### Fine-tune on my dataset

Use HF Jobs and TRL to fine-tune https://huggingface.co/google/gemma-4-26B-A4B-it. Ask me which dataset to train on, then push the fine-tuned model to a new model repo. Run \`hf jobs --help\` first to learn the CLI.

#### Run batch inference

Use HF Jobs to run batch inference with https://huggingface.co/google/gemma-4-26B-A4B-it on the inputs in a mounted HF Bucket. Ask me which Bucket to use, then write the outputs back to it and keep each input ID. Run \`hf jobs --help\` first to learn the CLI.

#### Evaluate on a benchmark

Use HF Jobs to evaluate https://huggingface.co/google/gemma-4-26B-A4B-it. Ask me which benchmark to run, then save the scores and the per-example results to a new dataset repo. Run \`hf jobs --help\` first to learn the CLI.

#### Quantize for lower memory use

Use HF Jobs to create a 4-bit version of https://huggingface.co/google/gemma-4-26B-A4B-it. Push it to a new model repo, then reload it from there and report its memory footprint. Run \`hf jobs --help\` first to learn the CLI.

|  | { | 
|  | "architectures": \[ | 
|  | "Gemma4ForConditionalGeneration" | 
|  | \], | 
|  | "audio\_config": null, | 
|  | "audio\_token\_id": 258881, | 
|  | "boa\_token\_id": 256000, | 
|  | "boi\_token\_id": 255999, | 
|  | "dtype": "bfloat16", | 
|  | "eoa\_token\_id": 258883, | 
|  | "eoa\_token\_index": 258883, | 
|  | "eoi\_token\_id": 258882, | 
|  | "eos\_token\_id": \[ | 
|  | 1, | 
|  | 106 | 
|  | \], | 
|  | "image\_token\_id": 258880, | 
|  | "initializer\_range": 0.02, | 
|  | "model\_type": "gemma4", | 
|  | "text\_config": { | 
|  | "attention\_bias": false, | 
|  | "attention\_dropout": 0.0, | 
|  | "attention\_k\_eq\_v": true, | 
|  | "bos\_token\_id": 2, | 
|  | "dtype": "bfloat16", | 
|  | "enable\_moe\_block": true, | 
|  | "eos\_token\_id": 1, | 
|  | "final\_logit\_softcapping": 30.0, | 
|  | "global\_head\_dim": 512, | 
|  | "head\_dim": 256, | 
|  | "hidden\_activation": "gelu\_pytorch\_tanh", | 
|  | "hidden\_size": 2816, | 
|  | "hidden\_size\_per\_layer\_input": 0, | 
|  | "initializer\_range": 0.02, | 
|  | "intermediate\_size": 2112, | 
|  | "layer\_types": \[ | 
|  | "sliding\_attention", | 
|  | "sliding\_attention", | 
|  | "sliding\_attention", | 
|  | "sliding\_attention", | 
|  | "sliding\_attention", | 
|  | "full\_attention", | 
|  | "sliding\_attention", | 
|  | "sliding\_attention", | 
|  | "sliding\_attention", | 
|  | "sliding\_attention", | 
|  | "sliding\_attention", | 
|  | "full\_attention", | 
|  | "sliding\_attention", | 
|  | "sliding\_attention", | 
|  | "sliding\_attention", | 
|  | "sliding\_attention", | 
|  | "sliding\_attention", | 
|  | "full\_attention", | 
|  | "sliding\_attention", | 
|  | "sliding\_attention", | 
|  | "sliding\_attention", | 
|  | "sliding\_attention", | 
|  | "sliding\_attention", | 
|  | "full\_attention", | 
|  | "sliding\_attention", | 
|  | "sliding\_attention", | 
|  | "sliding\_attention", | 
|  | "sliding\_attention", | 
|  | "sliding\_attention", | 
|  | "full\_attention" | 
|  | \], | 
|  | "max\_position\_embeddings": 262144, | 
|  | "model\_type": "gemma4\_text", | 
|  | "moe\_intermediate\_size": 704, | 
|  | "num\_attention\_heads": 16, | 
|  | "num\_experts": 128, | 
|  | "num\_global\_key\_value\_heads": 2, | 
|  | "num\_hidden\_layers": 30, | 
|  | "num\_key\_value\_heads": 8, | 
|  | "num\_kv\_shared\_layers": 0, | 
|  | "pad\_token\_id": 0, | 
|  | "rms\_norm\_eps": 1e-06, | 
|  | "rope\_parameters": { | 
|  | "full\_attention": { | 
|  | "partial\_rotary\_factor": 0.25, | 
|  | "rope\_theta": 1000000.0, | 
|  | "rope\_type": "proportional" | 
|  | }, | 
|  | "sliding\_attention": { | 
|  | "rope\_theta": 10000.0, | 
|  | "rope\_type": "default" | 
|  | } | 
|  | }, | 
|  | "sliding\_window": 1024, | 
|  | "tie\_word\_embeddings": true, | 
|  | "top\_k\_experts": 8, | 
|  | "use\_bidirectional\_attention": "vision", | 
|  | "use\_cache": true, | 
|  | "use\_double\_wide\_mlp": false, | 
|  | "vocab\_size": 262144, | 
|  | "vocab\_size\_per\_layer\_input": 262144 | 
|  | }, | 
|  | "tie\_word\_embeddings": true, | 
|  | "transformers\_version": "5.5.0.dev0", | 
|  | "video\_token\_id": 258884, | 
|  | "vision\_config": { | 
|  | "\_name\_or\_path": "", | 
|  | "architectures": null, | 
|  | "attention\_bias": false, | 
|  | "attention\_dropout": 0.0, | 
|  | "chunk\_size\_feed\_forward": 0, | 
|  | "default\_output\_length": 280, | 
|  | "dtype": "bfloat16", | 
|  | "global\_head\_dim": 72, | 
|  | "head\_dim": 72, | 
|  | "hidden\_activation": "gelu\_pytorch\_tanh", | 
|  | "hidden\_size": 1152, | 
|  | "id2label": { | 
|  | "0": "LABEL\_0", | 
|  | "1": "LABEL\_1" | 
|  | }, | 
|  | "initializer\_range": 0.02, | 
|  | "intermediate\_size": 4304, | 
|  | "is\_encoder\_decoder": false, | 
|  | "label2id": { | 
|  | "LABEL\_0": 0, | 
|  | "LABEL\_1": 1 | 
|  | }, | 
|  | "max\_position\_embeddings": 131072, | 
|  | "model\_type": "gemma4\_vision", | 
|  | "num\_attention\_heads": 16, | 
|  | "num\_hidden\_layers": 27, | 
|  | "num\_key\_value\_heads": 16, | 
|  | "output\_attentions": false, | 
|  | "output\_hidden\_states": false, | 
|  | "patch\_size": 16, | 
|  | "pooling\_kernel\_size": 3, | 
|  | "position\_embedding\_size": 10240, | 
|  | "problem\_type": null, | 
|  | "return\_dict": true, | 
|  | "rms\_norm\_eps": 1e-06, | 
|  | "rope\_parameters": { | 
|  | "rope\_theta": 100.0, | 
|  | "rope\_type": "default" | 
|  | }, | 
|  | "standardize": true, | 
|  | "use\_clipped\_linears": false | 
|  | }, | 
|  | "vision\_soft\_tokens\_per\_image": 280 | 
|  | } |
