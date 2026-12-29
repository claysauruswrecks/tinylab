---
source_url: https://huggingface.co/MiniMaxAI/MiniMax-M2.7/blob/main/config.json
ingested: 2026-12-28
kind: web-capture
title: "config.json · MiniMaxAI/MiniMax-M2.7 at main"
sha256: 72374840d66dd19196a29a2e2829557abb5f81a42d17b3eec76daf631c413e33
---
### Run this model with HF Jobs

Run `MiniMaxAI/MiniMax-M2.7` on Hugging Face's managed compute, monitor its progress, and retrieve the results when it's done.

Paste one of these prompts into your coding agent:

#### Fine-tune on my dataset

Use HF Jobs and TRL to fine-tune https://huggingface.co/MiniMaxAI/MiniMax-M2.7. Ask me which dataset to train on, then push the fine-tuned model to a new model repo. Run \`hf jobs --help\` first to learn the CLI.

#### Run batch inference

Use HF Jobs to run batch inference with https://huggingface.co/MiniMaxAI/MiniMax-M2.7 on the inputs in a mounted HF Bucket. Ask me which Bucket to use, then write the outputs back to it and keep each input ID. Run \`hf jobs --help\` first to learn the CLI.

#### Evaluate on a benchmark

Use HF Jobs to evaluate https://huggingface.co/MiniMaxAI/MiniMax-M2.7. Ask me which benchmark to run, then save the scores and the per-example results to a new dataset repo. Run \`hf jobs --help\` first to learn the CLI.

#### Quantize for lower memory use

Use HF Jobs to create a 4-bit version of https://huggingface.co/MiniMaxAI/MiniMax-M2.7. Push it to a new model repo, then reload it from there and report its memory footprint. Run \`hf jobs --help\` first to learn the CLI.

|  | { | 
|  | "architectures": \[ | 
|  | "MiniMaxM2ForCausalLM" | 
|  | \], | 
|  | "attn\_type\_list": \[ | 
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
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1, | 
|  | 1 | 
|  | \], | 
|  | "auto\_map": { | 
|  | "AutoConfig": "configuration\_minimax\_m2.MiniMaxM2Config", | 
|  | "AutoModelForCausalLM": "modeling\_minimax\_m2.MiniMaxM2ForCausalLM" | 
|  | }, | 
|  | "dtype": "bfloat16", | 
|  | "head\_dim": 128, | 
|  | "hidden\_act": "silu", | 
|  | "hidden\_size": 3072, | 
|  | "intermediate\_size": 1536, | 
|  | "max\_position\_embeddings": 204800, | 
|  | "model\_type": "minimax\_m2", | 
|  | "mtp\_transformer\_layers": 1, | 
|  | "num\_attention\_heads": 48, | 
|  | "num\_experts\_per\_tok": 8, | 
|  | "num\_hidden\_layers": 62, | 
|  | "num\_key\_value\_heads": 8, | 
|  | "num\_local\_experts": 256, | 
|  | "num\_mtp\_modules": 3, | 
|  | "qk\_norm\_type": "per\_layer", | 
|  | "quantization\_config": { | 
|  | "activation\_scheme": "dynamic", | 
|  | "fmt": "float8\_e4m3fn", | 
|  | "quant\_method": "fp8", | 
|  | "weight\_block\_size": \[ | 
|  | 128, | 
|  | 128 | 
|  | \], | 
|  | "modules\_to\_not\_convert": \[ | 
|  | "gate", | 
|  | "e\_score\_correction\_bias", | 
|  | "lm\_head" | 
|  | \] | 
|  | }, | 
|  | "rms\_norm\_eps": 1e-06, | 
|  | "rope\_theta": 5000000, | 
|  | "rotary\_dim": 64, | 
|  | "scoring\_func": "sigmoid", | 
|  | "shared\_intermediate\_size": 0, | 
|  | "tie\_word\_embeddings": false, | 
|  | "transformers\_version": "4.46.1", | 
|  | "use\_cache": true, | 
|  | "use\_mtp": true, | 
|  | "use\_qk\_norm": true, | 
|  | "use\_routing\_bias": true, | 
|  | "vocab\_size": 200064 | 
|  | } |
