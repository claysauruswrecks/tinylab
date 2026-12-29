---
source_url: https://huggingface.co/sarvamai/sarvam-30b/blob/main/config.json
ingested: 2026-12-28
kind: web-capture
title: "config.json · sarvamai/sarvam-30b at main"
sha256: 8baef014b6eb7c9ccd05d5763f20b24c14d95b75c6a53a1721c4f82234f5342d
---
### Run this model with HF Jobs

Run `sarvamai/sarvam-30b` on Hugging Face's managed compute, monitor its progress, and retrieve the results when it's done.

Paste one of these prompts into your coding agent:

#### Fine-tune on my dataset

Use HF Jobs and TRL to fine-tune https://huggingface.co/sarvamai/sarvam-30b. Ask me which dataset to train on, then push the fine-tuned model to a new model repo. Run \`hf jobs --help\` first to learn the CLI.

#### Run batch inference

Use HF Jobs to run batch inference with https://huggingface.co/sarvamai/sarvam-30b on the inputs in a mounted HF Bucket. Ask me which Bucket to use, then write the outputs back to it and keep each input ID. Run \`hf jobs --help\` first to learn the CLI.

#### Evaluate on a benchmark

Use HF Jobs to evaluate https://huggingface.co/sarvamai/sarvam-30b. Ask me which benchmark to run, then save the scores and the per-example results to a new dataset repo. Run \`hf jobs --help\` first to learn the CLI.

#### Quantize for lower memory use

Use HF Jobs to create a 4-bit version of https://huggingface.co/sarvamai/sarvam-30b. Push it to a new model repo, then reload it from there and report its memory footprint. Run \`hf jobs --help\` first to learn the CLI.

|  | { | 
|  | "architectures": \[ | 
|  | "SarvamMoEForCausalLM" | 
|  | \], | 
|  | "attention\_dropout": 0.0, | 
|  | "attn\_implementation": null, | 
|  | "auto\_map": { | 
|  | "AutoConfig": "configuration\_sarvam\_moe.SarvamMoEConfig", | 
|  | "AutoModel": "modeling\_sarvam\_moe.SarvamMoEModel", | 
|  | "AutoModelForCausalLM": "modeling\_sarvam\_moe.SarvamMoEForCausalLM" | 
|  | }, | 
|  | "dtype": "float32", | 
|  | "embedding\_dropout": 0.0, | 
|  | "eos\_token\_id": 1, | 
|  | "first\_k\_dense\_replace": 1, | 
|  | "head\_dim": 64, | 
|  | "hidden\_act": "silu", | 
|  | "hidden\_size": 4096, | 
|  | "initializer\_range": 0.006, | 
|  | "intermediate\_size": 8192, | 
|  | "max\_position\_embeddings": 131072, | 
|  | "max\_window\_layers": 19, | 
|  | "model\_type": "sarvam\_moe", | 
|  | "moe\_intermediate\_size": 1024, | 
|  | "moe\_router\_enable\_expert\_bias": true, | 
|  | "moe\_shared\_expert\_intermediate\_size": 1024, | 
|  | "n\_group": 1, | 
|  | "norm\_topk\_prob": true, | 
|  | "num\_attention\_heads": 64, | 
|  | "num\_experts": 128, | 
|  | "num\_experts\_per\_tok": 6, | 
|  | "num\_hidden\_layers": 19, | 
|  | "num\_key\_value\_heads": 4, | 
|  | "num\_shared\_experts": 1, | 
|  | "output\_dropout": 0.0, | 
|  | "output\_router\_logits": false, | 
|  | "pad\_token\_id": 0, | 
|  | "rms\_norm\_eps": 1e-06, | 
|  | "rope\_scaling": null, | 
|  | "rope\_theta": 8000000, | 
|  | "routed\_scaling\_factor": 2.5, | 
|  | "router\_dtype": "fp32", | 
|  | "score\_function": "sigmoid", | 
|  | "tie\_word\_embeddings": false, | 
|  | "topk\_group": 1, | 
|  | "transformers\_version": "4.57.2", | 
|  | "use\_bias": false, | 
|  | "use\_cache": true, | 
|  | "use\_qk\_norm": true, | 
|  | "use\_qkv\_bias": false, | 
|  | "use\_rmsnorm": true, | 
|  | "vocab\_size": 262144 | 
|  | } |
