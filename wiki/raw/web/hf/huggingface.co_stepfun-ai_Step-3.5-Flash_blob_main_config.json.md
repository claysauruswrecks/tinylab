---
source_url: https://huggingface.co/stepfun-ai/Step-3.5-Flash/blob/main/config.json
ingested: 2026-12-28
kind: web-capture
title: "config.json · stepfun-ai/Step-3.5-Flash at main"
sha256: cf2937a238cb522f8f6e6e94c6e19ece6bd4528955d6b53329e0e76389978687
---
### Run this model with HF Jobs

Run `stepfun-ai/Step-3.5-Flash` on Hugging Face's managed compute, monitor its progress, and retrieve the results when it's done.

Paste one of these prompts into your coding agent:

#### Fine-tune on my dataset

Use HF Jobs and TRL to fine-tune https://huggingface.co/stepfun-ai/Step-3.5-Flash. Ask me which dataset to train on, then push the fine-tuned model to a new model repo. Run \`hf jobs --help\` first to learn the CLI.

#### Run batch inference

Use HF Jobs to run batch inference with https://huggingface.co/stepfun-ai/Step-3.5-Flash on the inputs in a mounted HF Bucket. Ask me which Bucket to use, then write the outputs back to it and keep each input ID. Run \`hf jobs --help\` first to learn the CLI.

#### Evaluate on a benchmark

Use HF Jobs to evaluate https://huggingface.co/stepfun-ai/Step-3.5-Flash. Ask me which benchmark to run, then save the scores and the per-example results to a new dataset repo. Run \`hf jobs --help\` first to learn the CLI.

#### Quantize for lower memory use

Use HF Jobs to create a 4-bit version of https://huggingface.co/stepfun-ai/Step-3.5-Flash. Push it to a new model repo, then reload it from there and report its memory footprint. Run \`hf jobs --help\` first to learn the CLI.

|  | { | 
|  | "architectures": \[ | 
|  | "Step3p5ForCausalLM" | 
|  | \], | 
|  | "model\_type": "step3p5", | 
|  | "auto\_map": { | 
|  | "AutoConfig": "configuration\_step3p5.Step3p5Config", | 
|  | "AutoModelForCausalLM": "modeling\_step3p5.Step3p5ForCausalLM" | 
|  | }, | 
|  | "rope\_scaling": { | 
|  | "rope\_type": "llama3", | 
|  | "factor": 2.0, | 
|  | "original\_max\_position\_embeddings": 131072, | 
|  | "low\_freq\_factor": 1.0, | 
|  | "high\_freq\_factor": 32.0 | 
|  | }, | 
|  | "yarn\_only\_types": \["full\_attention"\], | 
|  | "hidden\_size": 4096, | 
|  | "intermediate\_size": 11264, | 
|  | "num\_hidden\_layers": 45, | 
|  | "max\_seq\_len": 262144, | 
|  | "vocab\_size": 128896, | 
|  | "torch\_dtype": "bfloat16", | 
|  | "use\_qk\_norm": true, | 
|  | "moe\_layers\_enum": "3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31,32,33,34,35,36,37,38,39,40,41,42,43,44", | 
|  | "num\_attention\_heads": 64, | 
|  | "num\_attention\_groups": 8, | 
|  | "head\_dim": 128, | 
|  | "use\_moe": true, | 
|  | "moe\_num\_experts": 288, | 
|  | "moe\_top\_k": 8, | 
|  | "moe\_intermediate\_size": 1280, | 
|  | "share\_expert\_dim": 1280, | 
|  | "moe\_layer\_offset": 0, | 
|  | "moe\_every\_n\_layer": 1, | 
|  | "norm\_expert\_weight": true, | 
|  | "moe\_router\_activation": "sigmoid", | 
|  | "moe\_router\_scaling\_factor": 3.0, | 
|  | "att\_impl\_type": "GQA", | 
|  | "tie\_word\_embeddings": false, | 
|  | "rope\_theta": \[ | 
|  | 5000000.0, | 
|  | 10000.0, | 
|  | 10000.0, | 
|  | 10000.0, | 
|  | 5000000.0, | 
|  | 10000.0, | 
|  | 10000.0, | 
|  | 10000.0, | 
|  | 5000000.0, | 
|  | 10000.0, | 
|  | 10000.0, | 
|  | 10000.0, | 
|  | 5000000.0, | 
|  | 10000.0, | 
|  | 10000.0, | 
|  | 10000.0, | 
|  | 5000000.0, | 
|  | 10000.0, | 
|  | 10000.0, | 
|  | 10000.0, | 
|  | 5000000.0, | 
|  | 10000.0, | 
|  | 10000.0, | 
|  | 10000.0, | 
|  | 5000000.0, | 
|  | 10000.0, | 
|  | 10000.0, | 
|  | 10000.0, | 
|  | 5000000.0, | 
|  | 10000.0, | 
|  | 10000.0, | 
|  | 10000.0, | 
|  | 5000000.0, | 
|  | 10000.0, | 
|  | 10000.0, | 
|  | 10000.0, | 
|  | 5000000.0, | 
|  | 10000.0, | 
|  | 10000.0, | 
|  | 10000.0, | 
|  | 5000000.0, | 
|  | 10000.0, | 
|  | 10000.0, | 
|  | 10000.0, | 
|  | 5000000.0, | 
|  | 10000.0, | 
|  | 10000.0, | 
|  | 10000.0 | 
|  | \], | 
|  | "use\_head\_wise\_attn\_gate": true, | 
|  | "sliding\_window": 512, | 
|  | "use\_moe\_router\_bias": true, | 
|  | "need\_fp32\_gate": true, | 
|  | "sink": false, | 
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
|  | "sliding\_attention", | 
|  | "sliding\_attention", | 
|  | "sliding\_attention", | 
|  | "full\_attention", | 
|  | "sliding\_attention", | 
|  | "sliding\_attention", | 
|  | "sliding\_attention" | 
|  | \], | 
|  | "use\_rope\_layers": \[\], | 
|  | "num\_nextn\_predict\_layers": 3, | 
|  | "partial\_rotary\_factors": \[ | 
|  | 0.5, | 
|  | 1.0, | 
|  | 1.0, | 
|  | 1.0, | 
|  | 0.5, | 
|  | 1.0, | 
|  | 1.0, | 
|  | 1.0, | 
|  | 0.5, | 
|  | 1.0, | 
|  | 1.0, | 
|  | 1.0, | 
|  | 0.5, | 
|  | 1.0, | 
|  | 1.0, | 
|  | 1.0, | 
|  | 0.5, | 
|  | 1.0, | 
|  | 1.0, | 
|  | 1.0, | 
|  | 0.5, | 
|  | 1.0, | 
|  | 1.0, | 
|  | 1.0, | 
|  | 0.5, | 
|  | 1.0, | 
|  | 1.0, | 
|  | 1.0, | 
|  | 0.5, | 
|  | 1.0, | 
|  | 1.0, | 
|  | 1.0, | 
|  | 0.5, | 
|  | 1.0, | 
|  | 1.0, | 
|  | 1.0, | 
|  | 0.5, | 
|  | 1.0, | 
|  | 1.0, | 
|  | 1.0, | 
|  | 0.5, | 
|  | 1.0, | 
|  | 1.0, | 
|  | 1.0, | 
|  | 0.5, | 
|  | 1.0, | 
|  | 1.0, | 
|  | 1.0 | 
|  | \], | 
|  | "eos\_token\_id": \[ | 
|  | 1, | 
|  | 2, | 
|  | 128007 | 
|  | \], | 
|  | "bos\_token\_id": 0, | 
|  | "attention\_other\_setting": { | 
|  | "attention\_type": "sliding\_attention", | 
|  | "num\_attention\_heads": 96, | 
|  | "num\_attention\_groups": 8, | 
|  | "head\_dim": 128, | 
|  | "true\_head\_dim": 128 | 
|  | }, | 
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
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 7, | 
|  | 7, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0 | 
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
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 16, | 
|  | 0.0, | 
|  | 0.0, | 
|  | 0.0 | 
|  | \], | 
|  | "zero\_centered": true, | 
|  | "max\_position\_embeddings": 262144 | 
|  | } |
