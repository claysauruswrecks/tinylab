---
source_url: https://huggingface.co/InfiX-ai/InfiX-V1-base/blob/main/config.json
ingested: 2026-12-28
kind: web-capture
title: "config.json · InfiX-ai/InfiX-V1-base at main"
sha256: c962f1437d6caf04b123e0c46e5200205cd8e919738f0f1eb32c0d44f40855ff
---
### Run this model with HF Jobs

Run `InfiX-ai/InfiX-V1-base` on Hugging Face's managed compute, monitor its progress, and retrieve the results when it's done.

Paste one of these prompts into your coding agent:

#### Fine-tune on my dataset

Use HF Jobs and TRL to fine-tune https://huggingface.co/InfiX-ai/InfiX-V1-base. Ask me which dataset to train on, then push the fine-tuned model to a new model repo. Run \`hf jobs --help\` first to learn the CLI.

#### Run batch inference

Use HF Jobs to run batch inference with https://huggingface.co/InfiX-ai/InfiX-V1-base on the inputs in a mounted HF Bucket. Ask me which Bucket to use, then write the outputs back to it and keep each input ID. Run \`hf jobs --help\` first to learn the CLI.

#### Evaluate on a benchmark

Use HF Jobs to evaluate https://huggingface.co/InfiX-ai/InfiX-V1-base. Ask me which benchmark to run, then save the scores and the per-example results to a new dataset repo. Run \`hf jobs --help\` first to learn the CLI.

#### Quantize for lower memory use

Use HF Jobs to create a 4-bit version of https://huggingface.co/InfiX-ai/InfiX-V1-base. Push it to a new model repo, then reload it from there and report its memory footprint. Run \`hf jobs --help\` first to learn the CLI.

|  | { | 
|  | "architectures": \[ | 
|  | "InfixV1ForCausalLM" | 
|  | \], | 
|  | "model\_type": "infix\_v1", | 
|  | "torch\_dtype": "bfloat16", | 
|  | "transformers\_version": "4.56.2", | 
|  | "hidden\_size": 4096, | 
|  | "intermediate\_size": 15488, | 
|  | "num\_attention\_heads": 64, | 
|  | "num\_key\_value\_heads": 4, | 
|  | "swa\_num\_attention\_heads": 80, | 
|  | "swa\_num\_key\_value\_heads": 8, | 
|  | "swa\_head\_dim": 192, | 
|  | "swa\_v\_head\_dim": 128, | 
|  | "partial\_rotary\_factor": 0.5, | 
|  | "swa\_partial\_rotary\_factor": 0.334, | 
|  | "v\_head\_dim": 128, | 
|  | "num\_hidden\_layers": 42, | 
|  | "max\_position\_embeddings": 262144, | 
|  | "vocab\_size": 129280, | 
|  | "head\_dim": 128, | 
|  | "rms\_norm\_eps": 1e-05, | 
|  | "rope\_theta": 10000000.0, | 
|  | "swa\_rope\_theta": 50000.0, | 
|  | "n\_routed\_experts": 288, | 
|  | "num\_experts\_per\_tok": 13, | 
|  | "moe\_intermediate\_size": 1408, | 
|  | "shared\_expert\_intermediate\_size": 1408, | 
|  | "first\_k\_dense\_replace": 1, | 
|  | "norm\_topk\_prob": true, | 
|  | "scoring\_func": "sigmoid", | 
|  | "routed\_scaling\_factor": 2.0, | 
|  | "use\_moe\_router\_bias": true, | 
|  | "need\_fp32\_gate": true, | 
|  | "rope\_fp32": true, | 
|  | "moe\_router\_weight\_fp32": true, | 
|  | "layer\_types": \[ | 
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
|  | "full\_attention" | 
|  | \], | 
|  | "sliding\_window": 512, | 
|  | "qk\_layernorm": true, | 
|  | "softmax\_type": "learnable", | 
|  | "tie\_word\_embeddings": false, | 
|  | "bos\_token\_id": 0, | 
|  | "eos\_token\_id": 1, | 
|  | "pad\_token\_id": 2, | 
|  | "swiglu\_limits": \[ | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 16.0, | 
|  | 16.0, | 
|  | 16.0 | 
|  | \], | 
|  | "swiglu\_limits\_shared": \[ | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 16.0 | 
|  | \], | 
|  | "auto\_map": { | 
|  | "AutoConfig": "configuration\_infix\_v1.InfixV1Config", | 
|  | "AutoModelForCausalLM": "modeling\_infix\_v1.InfixV1ForCausalLM" | 
|  | } | 
|  | } |
