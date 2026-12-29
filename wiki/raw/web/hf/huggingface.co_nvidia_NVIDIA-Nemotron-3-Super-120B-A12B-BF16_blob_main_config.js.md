---
source_url: https://huggingface.co/nvidia/NVIDIA-Nemotron-3-Super-120B-A12B-BF16/blob/main/config.json
ingested: 2026-12-28
kind: web-capture
title: "config.json · nvidia/NVIDIA-Nemotron-3-Super-120B-A12B-BF16 at main"
sha256: 8ca832bba969906b68ae4cacf43e84a18543c26d0c109e45b7c05ec859e24ed0
---
### Run this model with HF Jobs

Run `nvidia/NVIDIA-Nemotron-3-Super-120B-A12B-BF16` on Hugging Face's managed compute, monitor its progress, and retrieve the results when it's done.

Paste one of these prompts into your coding agent:

#### Fine-tune on my dataset

Use HF Jobs and TRL to fine-tune https://huggingface.co/nvidia/NVIDIA-Nemotron-3-Super-120B-A12B-BF16. Ask me which dataset to train on, then push the fine-tuned model to a new model repo. Run \`hf jobs --help\` first to learn the CLI.

#### Run batch inference

Use HF Jobs to run batch inference with https://huggingface.co/nvidia/NVIDIA-Nemotron-3-Super-120B-A12B-BF16 on the inputs in a mounted HF Bucket. Ask me which Bucket to use, then write the outputs back to it and keep each input ID. Run \`hf jobs --help\` first to learn the CLI.

#### Evaluate on a benchmark

Use HF Jobs to evaluate https://huggingface.co/nvidia/NVIDIA-Nemotron-3-Super-120B-A12B-BF16. Ask me which benchmark to run, then save the scores and the per-example results to a new dataset repo. Run \`hf jobs --help\` first to learn the CLI.

#### Quantize for lower memory use

Use HF Jobs to create a 4-bit version of https://huggingface.co/nvidia/NVIDIA-Nemotron-3-Super-120B-A12B-BF16. Push it to a new model repo, then reload it from there and report its memory footprint. Run \`hf jobs --help\` first to learn the CLI.

|  | { | 
|  | "architectures": \[ | 
|  | "NemotronHForCausalLM" | 
|  | \], | 
|  | "attention\_bias": false, | 
|  | "attention\_dropout": 0.0, | 
|  | "auto\_map": { | 
|  | "AutoConfig": "configuration\_nemotron\_h.NemotronHConfig", | 
|  | "AutoModelForCausalLM": "modeling\_nemotron\_h.NemotronHForCausalLM" | 
|  | }, | 
|  | "bos\_token\_id": 1, | 
|  | "chunk\_size": 128, | 
|  | "conv\_kernel": 4, | 
|  | "dtype": "bfloat16", | 
|  | "eos\_token\_id": 2, | 
|  | "expand": 2, | 
|  | "head\_dim": 128, | 
|  | "hidden\_dropout": 0.0, | 
|  | "hidden\_size": 4096, | 
|  | "hybrid\_override\_pattern": "MEMEMEM\*EMEMEMEM\*EMEMEMEM\*EMEMEMEMEM\*EMEMEMEMEM\*EMEMEMEMEM\*EMEMEMEMEM\*EMEMEMEM\*EMEMEMEME", | 
|  | "initializer\_range": 0.02, | 
|  | "intermediate\_size": 2688, | 
|  | "layer\_norm\_epsilon": 1e-05, | 
|  | "mamba\_head\_dim": 64, | 
|  | "mamba\_hidden\_act": "silu", | 
|  | "mamba\_num\_heads": 128, | 
|  | "mamba\_proj\_bias": false, | 
|  | "mamba\_ssm\_cache\_dtype": "float32", | 
|  | "max\_position\_embeddings": 262144, | 
|  | "mlp\_bias": false, | 
|  | "mlp\_hidden\_act": "relu2", | 
|  | "model\_type": "nemotron\_h", | 
|  | "moe\_intermediate\_size": 2688, | 
|  | "moe\_latent\_size": 1024, | 
|  | "moe\_shared\_expert\_intermediate\_size": 5376, | 
|  | "moe\_shared\_expert\_overlap": false, | 
|  | "mtp\_hybrid\_override\_pattern": "\*E", | 
|  | "n\_group": 1, | 
|  | "n\_groups": 8, | 
|  | "n\_routed\_experts": 512, | 
|  | "n\_shared\_experts": 1, | 
|  | "norm\_eps": 1e-05, | 
|  | "norm\_topk\_prob": true, | 
|  | "num\_attention\_heads": 32, | 
|  | "num\_experts\_per\_tok": 22, | 
|  | "num\_hidden\_layers": 88, | 
|  | "num\_key\_value\_heads": 2, | 
|  | "num\_logits\_to\_keep": 1, | 
|  | "num\_nextn\_predict\_layers": 1, | 
|  | "pad\_token\_id": 0, | 
|  | "partial\_rotary\_factor": 1.0, | 
|  | "rescale\_prenorm\_residual": true, | 
|  | "residual\_in\_fp32": false, | 
|  | "rope\_theta": 10000, | 
|  | "routed\_scaling\_factor": 5.0, | 
|  | "sliding\_window": null, | 
|  | "ssm\_state\_size": 128, | 
|  | "tie\_word\_embeddings": false, | 
|  | "time\_step\_floor": 0.0001, | 
|  | "time\_step\_max": 0.1, | 
|  | "time\_step\_min": 0.001, | 
|  | "topk\_group": 1, | 
|  | "transformers\_version": "4.57.6", | 
|  | "use\_bias": false, | 
|  | "use\_cache": true, | 
|  | "use\_conv\_bias": true, | 
|  | "use\_mamba\_kernels": true, | 
|  | "vocab\_size": 131072 | 
|  | } |
