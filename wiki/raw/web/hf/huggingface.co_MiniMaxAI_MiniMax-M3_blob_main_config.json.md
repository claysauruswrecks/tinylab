---
source_url: https://huggingface.co/MiniMaxAI/MiniMax-M3/blob/main/config.json
ingested: 2026-12-28
kind: web-capture
title: "config.json · MiniMaxAI/MiniMax-M3 at main"
sha256: a459de727bd5c3500145e8a9e4744a840939334c5cebc10d4f976bd614933b9d
---
### Run this model with HF Jobs

Run `MiniMaxAI/MiniMax-M3` on Hugging Face's managed compute, monitor its progress, and retrieve the results when it's done.

Paste one of these prompts into your coding agent:

#### Fine-tune on my dataset

Use HF Jobs and TRL to fine-tune https://huggingface.co/MiniMaxAI/MiniMax-M3. Ask me which dataset to train on, then push the fine-tuned model to a new model repo. Run \`hf jobs --help\` first to learn the CLI.

#### Run batch inference

Use HF Jobs to run batch inference with https://huggingface.co/MiniMaxAI/MiniMax-M3 on the inputs in a mounted HF Bucket. Ask me which Bucket to use, then write the outputs back to it and keep each input ID. Run \`hf jobs --help\` first to learn the CLI.

#### Evaluate on a benchmark

Use HF Jobs to evaluate https://huggingface.co/MiniMaxAI/MiniMax-M3. Ask me which benchmark to run, then save the scores and the per-example results to a new dataset repo. Run \`hf jobs --help\` first to learn the CLI.

#### Quantize for lower memory use

Use HF Jobs to create a 4-bit version of https://huggingface.co/MiniMaxAI/MiniMax-M3. Push it to a new model repo, then reload it from there and report its memory footprint. Run \`hf jobs --help\` first to learn the CLI.

|  | { | 
|  | "architectures": \[ | 
|  | "MiniMaxM3SparseForConditionalGeneration" | 
|  | \], | 
|  | "auto\_map": { | 
|  | "AutoConfig": "configuration\_minimax\_m3\_vl.MiniMaxM3VLConfig" | 
|  | }, | 
|  | "model\_type": "minimax\_m3\_vl", | 
|  | "text\_config": { | 
|  | "hidden\_size": 6144, | 
|  | "intermediate\_size": 3072, | 
|  | "num\_hidden\_layers": 60, | 
|  | "num\_attention\_heads": 64, | 
|  | "num\_key\_value\_heads": 4, | 
|  | "head\_dim": 128, | 
|  | "vocab\_size": 200064, | 
|  | "max\_position\_embeddings": 1048576, | 
|  | "rms\_norm\_eps": 1e-06, | 
|  | "use\_gemma\_norm": true, | 
|  | "attention\_output\_gate": false, | 
|  | "rope\_theta": 5000000, | 
|  | "rotary\_dim": 64, | 
|  | "partial\_rotary\_factor": 0.5, | 
|  | "hidden\_act": "swigluoai", | 
|  | "use\_qk\_norm": true, | 
|  | "tie\_word\_embeddings": false, | 
|  | "dense\_intermediate\_size": 12288, | 
|  | "shared\_intermediate\_size": 3072, | 
|  | "num\_local\_experts": 128, | 
|  | "num\_experts\_per\_tok": 4, | 
|  | "n\_shared\_experts": 1, | 
|  | "scoring\_func": "sigmoid", | 
|  | "use\_routing\_bias": true, | 
|  | "moe\_layer\_freq": \[ | 
|  | 0, | 
|  | 0, | 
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
|  | "qk\_norm\_type": "per\_head", | 
|  | "num\_mtp\_modules": 7, | 
|  | "num\_nextn\_predict\_layers": 1, | 
|  | "swiglu\_alpha": 1.702, | 
|  | "swiglu\_limit": 7.0, | 
|  | "routed\_scaling\_factor": 2.0, | 
|  | "sparse\_attention\_config": { | 
|  | "use\_sparse\_attention": true, | 
|  | "sparse\_index\_dim": 128, | 
|  | "sparse\_num\_index\_heads": 4, | 
|  | "sparse\_topk\_blocks": 16, | 
|  | "sparse\_block\_size": 128, | 
|  | "sparse\_disable\_index\_value": \[ | 
|  | 0, | 
|  | 0, | 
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
|  | "sparse\_score\_type": "max", | 
|  | "sparse\_init\_block": 0, | 
|  | "sparse\_local\_block": 1, | 
|  | "sparse\_attention\_freq": \[ | 
|  | 0, | 
|  | 0, | 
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
|  | \] | 
|  | }, | 
|  | "architectures": \[ | 
|  | "MiniMaxM3SparseForCausalLM" | 
|  | \] | 
|  | }, | 
|  | "vision\_config": { | 
|  | "hidden\_size": 1280, | 
|  | "num\_attention\_heads": 16, | 
|  | "num\_hidden\_layers": 32, | 
|  | "intermediate\_size": 5120, | 
|  | "patch\_size": 14, | 
|  | "image\_size": 2016, | 
|  | "projection\_dim": 6144, | 
|  | "position\_embedding\_type": "rope", | 
|  | "rope\_mode": "3d", | 
|  | "rope\_theta": 10000.0, | 
|  | "attention\_dropout": 0.0, | 
|  | "hidden\_act": "gelu", | 
|  | "initializer\_factor": 1.0, | 
|  | "initializer\_range": 0.02, | 
|  | "layer\_norm\_eps": 1e-05, | 
|  | "model\_type": "clip\_vision\_model", | 
|  | "num\_channels": 3, | 
|  | "vocab\_size": 32000, | 
|  | "img\_token\_compression\_config": { | 
|  | "image\_token\_compression\_method": "patch\_merge", | 
|  | "spatial\_merge\_size": 2, | 
|  | "temporal\_patch\_size": 2 | 
|  | }, | 
|  | "vision\_segment\_max\_frames": 4 | 
|  | }, | 
|  | "img\_token\_compression\_config": { | 
|  | "image\_token\_compression\_method": "patch\_merge", | 
|  | "spatial\_merge\_size": 2, | 
|  | "temporal\_patch\_size": 2 | 
|  | }, | 
|  | "image\_grid\_pinpoints": "\[(336, 336), (336, 672), (336, 1008), (336, 1344), (336, 1680), (336, 2016), (672, 336), (672, 672), (672, 1008), (672, 1344), (672, 1680), (672, 2016), (1008, 336), (1008, 672), (1008, 1008), (1008, 1344), (1008, 1680), (1008, 2016), (1344, 336), (1344, 672), (1344, 1008), (1344, 1344), (1344, 1680), (1344, 2016), (1680, 336), (1680, 672), (1680, 1008), (1680, 1344), (1680, 1680), (1680, 2016), (2016, 336), (2016, 672), (2016, 1008), (2016, 1344), (2016, 1680), (2016, 2016)\]", | 
|  | "image\_seq\_length": 576, | 
|  | "image\_token\_index": 200025, | 
|  | "video\_token\_index": 200026, | 
|  | "multimodal\_projector\_bias": true, | 
|  | "num\_reward\_heads": 0, | 
|  | "process\_image\_mode": "dynamic\_res", | 
|  | "projector\_hidden\_act": "gelu", | 
|  | "vision\_feature\_layer": -1, | 
|  | "vision\_feature\_select\_strategy": "full", | 
|  | "torch\_dtype": "bfloat16", | 
|  | "transformers\_version": "4.52.4", | 
|  | "projector\_hidden\_size": 6144 | 
|  | } |
