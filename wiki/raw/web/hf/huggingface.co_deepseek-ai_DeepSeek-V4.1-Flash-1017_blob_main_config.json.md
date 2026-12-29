---
source_url: https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1017/blob/main/config.json
ingested: 2026-12-28
kind: web-capture
title: "config.json · deepseek-ai/DeepSeek-V4.1-Flash-1017 at main"
sha256: 676e89b1392d992288cd6a1d9664a6dcc9dc682c81c124f95710eb0e8562ca72
---
### Run this model with HF Jobs

Run `deepseek-ai/DeepSeek-V4.1-Flash-1017` on Hugging Face's managed compute, monitor its progress, and retrieve the results when it's done.

Paste one of these prompts into your coding agent:

#### Fine-tune on my dataset

Use HF Jobs and TRL to fine-tune https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1017. Ask me which dataset to train on, then push the fine-tuned model to a new model repo. Run \`hf jobs --help\` first to learn the CLI.

#### Run batch inference

Use HF Jobs to run batch inference with https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1017 on the inputs in a mounted HF Bucket. Ask me which Bucket to use, then write the outputs back to it and keep each input ID. Run \`hf jobs --help\` first to learn the CLI.

#### Evaluate on a benchmark

Use HF Jobs to evaluate https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1017. Ask me which benchmark to run, then save the scores and the per-example results to a new dataset repo. Run \`hf jobs --help\` first to learn the CLI.

#### Quantize for lower memory use

Use HF Jobs to create a 4-bit version of https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1017. Push it to a new model repo, then reload it from there and report its memory footprint. Run \`hf jobs --help\` first to learn the CLI.

|  | { | 
|  | "architectures": \[ | 
|  | "DeepseekV41ForCausalLM" | 
|  | \], | 
|  | "model\_type": "deepseek\_v41", | 
|  | "dtype": "bfloat16", | 
|  | "transformers\_version": "5.6.0", | 
|  | "bos\_token\_id": 0, | 
|  | "eos\_token\_id": 1, | 
|  | "pad\_token\_id": 2, | 
|  | "image\_token\_id": 129264, | 
|  | "quantization\_config": { | 
|  | "quant\_method": "fp8", | 
|  | "activation\_scheme": "dynamic", | 
|  | "weight\_block\_size": \[ | 
|  | 32, | 
|  | 32 | 
|  | \], | 
|  | "scale\_fmt": "ue8m0", | 
|  | "expert\_dtype": "fp4" | 
|  | }, | 
|  | "text\_config": { | 
|  | "model\_type": "deepseek\_v41\_text", | 
|  | "vocab\_size": 129280, | 
|  | "hidden\_size": 5120, | 
|  | "moe\_intermediate\_size": 2304, | 
|  | "num\_hidden\_layers": 40, | 
|  | "num\_attention\_heads": 64, | 
|  | "num\_key\_value\_heads": 1, | 
|  | "head\_dim": 512, | 
|  | "qk\_rope\_head\_dim": 64, | 
|  | "q\_lora\_rank": 1280, | 
|  | "o\_lora\_rank": 1024, | 
|  | "o\_groups": 8, | 
|  | "hidden\_act": "silu", | 
|  | "swiglu\_limit": 10.0, | 
|  | "rms\_norm\_eps": 1e-20, | 
|  | "attention\_bias": false, | 
|  | "attention\_dropout": 0.0, | 
|  | "initializer\_range": 0.02, | 
|  | "use\_cache": true, | 
|  | "tie\_word\_embeddings": false, | 
|  | "max\_position\_embeddings": 1048576, | 
|  | "rope\_theta": 10000, | 
|  | "rope\_scaling": { | 
|  | "rope\_type": "yarn", | 
|  | "factor": 16, | 
|  | "beta\_fast": 32, | 
|  | "beta\_slow": 1, | 
|  | "original\_max\_position\_embeddings": 65536 | 
|  | }, | 
|  | "n\_routed\_experts": 384, | 
|  | "n\_shared\_experts": 1, | 
|  | "num\_experts\_per\_tok": 6, | 
|  | "scoring\_func": "sqrtsoftplus", | 
|  | "topk\_method": "noaux\_tc", | 
|  | "norm\_topk\_prob": true, | 
|  | "routed\_scaling\_factor": 1.5, | 
|  | "sliding\_window": 128, | 
|  | "compress\_ratios": \[ | 
|  | 0, | 
|  | 0, | 
|  | 2, | 
|  | 2, | 
|  | 2, | 
|  | 2, | 
|  | 2, | 
|  | 2, | 
|  | 2, | 
|  | 2, | 
|  | 2, | 
|  | 2, | 
|  | 2, | 
|  | 2, | 
|  | 2, | 
|  | 2, | 
|  | 2, | 
|  | 2, | 
|  | 2, | 
|  | 2, | 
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
|  | 0, | 
|  | 0, | 
|  | 0 | 
|  | \], | 
|  | "compress\_rope\_theta": 160000, | 
|  | "kv\_source\_layer\_ids": \[ | 
|  | 2, | 
|  | 8, | 
|  | 14, | 
|  | 20 | 
|  | \], | 
|  | "index\_source\_layer\_ids": \[ | 
|  | 2, | 
|  | 8, | 
|  | 14, | 
|  | 20, | 
|  | 24, | 
|  | 28, | 
|  | 32, | 
|  | 36 | 
|  | \], | 
|  | "index\_n\_heads": 32, | 
|  | "index\_head\_dim": 128, | 
|  | "index\_topk": 512, | 
|  | "candidate\_source\_layer\_id": 20, | 
|  | "candidate\_topk\_blocks": 2048, | 
|  | "candidate\_block\_size": 8, | 
|  | "hc\_mult": 4, | 
|  | "hc\_sinkhorn\_iters": 20, | 
|  | "hc\_eps": 1e-06, | 
|  | "engram\_layer\_ids": \[ | 
|  | 1, | 
|  | 14 | 
|  | \], | 
|  | "engram\_num\_embeddings": \[ | 
|  | 384006168, | 
|  | 384016682 | 
|  | \], | 
|  | "engram\_max\_ngram\_size": 4, | 
|  | "engram\_vocab\_size": 16000000, | 
|  | "engram\_n\_heads": 8, | 
|  | "engram\_head\_dim": 256, | 
|  | "engram\_pad\_token\_id": 2, | 
|  | "engram\_compressed\_vocab\_size": 99092, | 
|  | "num\_nextn\_predict\_layers": 3, | 
|  | "dspark\_block\_size": 5, | 
|  | "dspark\_noise\_token\_id": 128799, | 
|  | "dspark\_target\_layer\_ids": \[ | 
|  | 37, | 
|  | 38, | 
|  | 39 | 
|  | \], | 
|  | "dspark\_markov\_rank": 256, | 
|  | "dspark\_n\_routed\_experts": 128, | 
|  | "dspark\_num\_experts\_per\_tok": 3 | 
|  | }, | 
|  | "vision\_config": { | 
|  | "model\_type": "deepseek\_v41\_vision", | 
|  | "num\_hidden\_layers": 32, | 
|  | "hidden\_size": 1024, | 
|  | "num\_attention\_heads": 16, | 
|  | "intermediate\_size": 2816, | 
|  | "patch\_size": 14, | 
|  | "rope\_theta": 10000, | 
|  | "downsample\_ratio": 3, | 
|  | "max\_image\_tokens": 1024, | 
|  | "min\_pixels": 295936, | 
|  | "max\_wh\_ratio": null | 
|  | } | 
|  | } |
