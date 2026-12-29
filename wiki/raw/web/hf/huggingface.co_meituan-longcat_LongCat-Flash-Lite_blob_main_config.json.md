---
source_url: https://huggingface.co/meituan-longcat/LongCat-Flash-Lite/blob/main/config.json
ingested: 2026-12-28
kind: web-capture
title: "config.json · meituan-longcat/LongCat-Flash-Lite at main"
sha256: e0d4ce97a62ed27ab48146d9fa4bbef779b219d76e760d9cc1ae53a6a7d671a8
---
### Run this model with HF Jobs

Run `meituan-longcat/LongCat-Flash-Lite` on Hugging Face's managed compute, monitor its progress, and retrieve the results when it's done.

Paste one of these prompts into your coding agent:

#### Fine-tune on my dataset

Use HF Jobs to fine-tune https://huggingface.co/meituan-longcat/LongCat-Flash-Lite. Ask me which dataset to train on, then push the fine-tuned model to a new model repo. Run \`hf jobs --help\` first to learn the CLI.

#### Run batch inference

Use HF Jobs to run batch inference with https://huggingface.co/meituan-longcat/LongCat-Flash-Lite on the inputs in a mounted HF Bucket. Ask me which Bucket to use, then write the outputs back to it and keep each input ID. Run \`hf jobs --help\` first to learn the CLI.

#### Evaluate on a benchmark

Use HF Jobs to evaluate https://huggingface.co/meituan-longcat/LongCat-Flash-Lite. Ask me which benchmark to run, then save the scores and the per-example results to a new dataset repo. Run \`hf jobs --help\` first to learn the CLI.

#### Quantize for lower memory use

Use HF Jobs to create a 4-bit version of https://huggingface.co/meituan-longcat/LongCat-Flash-Lite. Push it to a new model repo, then reload it from there and report its memory footprint. Run \`hf jobs --help\` first to learn the CLI.

|  | { | 
|  | "architectures": \[ | 
|  | "LongcatFlashNgramForCausalLM" | 
|  | \], | 
|  | "attention\_bias": false, | 
|  | "attention\_dropout": 0.0, | 
|  | "auto\_map": { | 
|  | "AutoConfig": "configuration\_longcat\_ngram.LongcatFlashNgramConfig", | 
|  | "AutoModel": "modeling\_longcat\_ngram.LongcatFlashNgramModel", | 
|  | "AutoModelForCausalLM": "modeling\_longcat\_ngram.LongcatFlashNgramForCausalLM" | 
|  | }, | 
|  | "vocab\_size": 131072, | 
|  | "hidden\_size": 3072, | 
|  | "ffn\_hidden\_size": 6144, | 
|  | "expert\_ffn\_hidden\_size": 1024, | 
|  | "num\_layers": 14, | 
|  | "num\_attention\_heads": 32, | 
|  | "kv\_lora\_rank": 512, | 
|  | "q\_lora\_rank": 1536, | 
|  | "qk\_rope\_head\_dim": 64, | 
|  | "v\_head\_dim": 128, | 
|  | "qk\_nope\_head\_dim": 128, | 
|  | "mla\_scale\_q\_lora": true, | 
|  | "mla\_scale\_kv\_lora": true, | 
|  | "routed\_scaling\_factor": 6.0, | 
|  | "n\_routed\_experts": 256, | 
|  | "rms\_norm\_eps": 1e-5, | 
|  | "use\_cache": true, | 
|  | "bos\_token\_id": 1, | 
|  | "eos\_token\_id": 2, | 
|  | "rope\_theta": 5000000.0, | 
|  | "max\_position\_embeddings": 327680, | 
|  | "rope\_scaling": { | 
|  | "original\_max\_position\_embeddings": 32768, | 
|  | "rope\_type": "yarn", | 
|  | "factor": 10, | 
|  | "beta\_fast": 32, | 
|  | "beta\_slow": 1, | 
|  | "mscale": 1, | 
|  | "mscale\_all\_dim": 1 | 
|  | }, | 
|  | "zero\_expert\_num": 128, | 
|  | "zero\_expert\_type": "identity", | 
|  | "moe\_topk": 12, | 
|  | "ngram\_vocab\_size\_ratio": 78, | 
|  | "emb\_neighbor\_num": 4, | 
|  | "emb\_split\_num": 4, | 
|  | "torch\_dtype": "bfloat16", | 
|  | "transformers\_version": "4.57.6" | 
|  | } |
