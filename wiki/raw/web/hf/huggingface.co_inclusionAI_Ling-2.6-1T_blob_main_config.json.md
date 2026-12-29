---
source_url: https://huggingface.co/inclusionAI/Ling-2.6-1T/blob/main/config.json
ingested: 2026-12-28
kind: web-capture
title: "config.json · inclusionAI/Ling-2.6-1T at main"
sha256: a2c91d2ae17c3b9682a174128336bc0c74088289a118a21a0c2c588be1888e86
---
### Run this model with HF Jobs

Run `inclusionAI/Ling-2.6-1T` on Hugging Face's managed compute, monitor its progress, and retrieve the results when it's done.

Paste one of these prompts into your coding agent:

#### Fine-tune on my dataset

Use HF Jobs and TRL to fine-tune https://huggingface.co/inclusionAI/Ling-2.6-1T. Ask me which dataset to train on, then push the fine-tuned model to a new model repo. Run \`hf jobs --help\` first to learn the CLI.

#### Run batch inference

Use HF Jobs to run batch inference with https://huggingface.co/inclusionAI/Ling-2.6-1T on the inputs in a mounted HF Bucket. Ask me which Bucket to use, then write the outputs back to it and keep each input ID. Run \`hf jobs --help\` first to learn the CLI.

#### Evaluate on a benchmark

Use HF Jobs to evaluate https://huggingface.co/inclusionAI/Ling-2.6-1T. Ask me which benchmark to run, then save the scores and the per-example results to a new dataset repo. Run \`hf jobs --help\` first to learn the CLI.

#### Quantize for lower memory use

Use HF Jobs to create a 4-bit version of https://huggingface.co/inclusionAI/Ling-2.6-1T. Push it to a new model repo, then reload it from there and report its memory footprint. Run \`hf jobs --help\` first to learn the CLI.

|  | { | 
|  | "architectures": \[ | 
|  | "BailingMoeV2\_5ForCausalLM" | 
|  | \], | 
|  | "attention\_dropout": 0.0, | 
|  | "auto\_map": { | 
|  | "AutoConfig": "configuration\_bailing\_moe\_v2\_5.BailingMoeV2\_5Config", | 
|  | "AutoModel": "modeling\_bailing\_moe\_v2\_5.BailingMoeV2\_5Model", | 
|  | "AutoModelForCausalLM": "modeling\_bailing\_moe\_v2\_5.BailingMoeV2\_5ForCausalLM" | 
|  | }, | 
|  | "embedding\_dropout": 0.0, | 
|  | "eos\_token\_id": 156895, | 
|  | "first\_k\_dense\_replace": 4, | 
|  | "group\_norm\_size": 8, | 
|  | "head\_dim": 128, | 
|  | "hidden\_act": "silu", | 
|  | "hidden\_size": 8192, | 
|  | "initializer\_range": 0.02, | 
|  | "intermediate\_size": 18432, | 
|  | "kv\_lora\_rank": 512, | 
|  | "layer\_group\_size": 8, | 
|  | "linear\_silu": false, | 
|  | "max\_position\_embeddings": 262144, | 
|  | "max\_window\_layers": 20, | 
|  | "model\_type": "bailing\_hybrid", | 
|  | "moe\_intermediate\_size": 2048, | 
|  | "moe\_router\_enable\_expert\_bias": true, | 
|  | "moe\_shared\_expert\_intermediate\_size": 2048, | 
|  | "mtp\_loss\_scaling\_factor": 0, | 
|  | "n\_group": 8, | 
|  | "num\_attention\_heads": 64, | 
|  | "num\_experts": 256, | 
|  | "num\_experts\_per\_tok": 8, | 
|  | "num\_hidden\_layers": 80, | 
|  | "num\_key\_value\_heads": 64, | 
|  | "num\_kv\_heads\_for\_linear\_attn": 64, | 
|  | "num\_nextn\_predict\_layers": 1, | 
|  | "num\_shared\_experts": 1, | 
|  | "output\_dropout": 0.0, | 
|  | "output\_router\_logits": false, | 
|  | "pad\_token\_id": 156892, | 
|  | "partial\_rotary\_factor": 0.5, | 
|  | "q\_lora\_rank": 1536, | 
|  | "qk\_head\_dim": 192, | 
|  | "qk\_nope\_head\_dim": 128, | 
|  | "qk\_rope\_head\_dim": 64, | 
|  | "quantization\_config": { | 
|  | "config\_groups": { | 
|  | "FP8\_DYNAMIC": { | 
|  | "format": "float-quantized", | 
|  | "input\_activations": { | 
|  | "actorder": null, | 
|  | "block\_structure": null, | 
|  | "dynamic": true, | 
|  | "group\_size": null, | 
|  | "num\_bits": 8, | 
|  | "observer": null, | 
|  | "observer\_kwargs": {}, | 
|  | "strategy": "token", | 
|  | "symmetric": true, | 
|  | "type": "float" | 
|  | }, | 
|  | "output\_activations": null, | 
|  | "targets": \[ | 
|  | "Linear" | 
|  | \], | 
|  | "weights": { | 
|  | "actorder": null, | 
|  | "block\_structure": null, | 
|  | "dynamic": false, | 
|  | "group\_size": null, | 
|  | "num\_bits": 8, | 
|  | "observer": "static\_minmax", | 
|  | "observer\_kwargs": {}, | 
|  | "strategy": "channel", | 
|  | "symmetric": true, | 
|  | "type": "float" | 
|  | } | 
|  | } | 
|  | }, | 
|  | "format": "float-quantized", | 
|  | "global\_compression\_ratio": null, | 
|  | "ignore": \[ | 
|  | "model.layers.74.mlp.gate", | 
|  | "model.layers.75.mlp.gate", | 
|  | "model.layers.76.mlp.gate", | 
|  | "model.layers.77.mlp.gate", | 
|  | "model.layers.10.mlp.gate", | 
|  | "model.layers.11.mlp.gate", | 
|  | "model.layers.12.mlp.gate", | 
|  | "model.layers.13.mlp.gate", | 
|  | "model.layers.14.mlp.gate", | 
|  | "model.layers.15.mlp.gate", | 
|  | "model.layers.16.mlp.gate", | 
|  | "model.layers.17.mlp.gate", | 
|  | "model.layers.34.mlp.gate", | 
|  | "model.layers.35.mlp.gate", | 
|  | "model.layers.36.mlp.gate", | 
|  | "model.layers.37.mlp.gate", | 
|  | "model.layers.38.mlp.gate", | 
|  | "model.layers.39.mlp.gate", | 
|  | "model.layers.40.mlp.gate", | 
|  | "model.layers.41.mlp.gate", | 
|  | "model.layers.66.mlp.gate", | 
|  | "model.layers.67.mlp.gate", | 
|  | "model.layers.68.mlp.gate", | 
|  | "model.layers.69.mlp.gate", | 
|  | "model.layers.4.mlp.gate", | 
|  | "model.layers.5.mlp.gate", | 
|  | "model.word\_embeddings", | 
|  | "model.layers.6.mlp.gate", | 
|  | "model.layers.7.mlp.gate", | 
|  | "model.layers.8.mlp.gate", | 
|  | "model.layers.9.mlp.gate", | 
|  | "model.layers.70.mlp.gate", | 
|  | "model.layers.71.mlp.gate", | 
|  | "model.layers.72.mlp.gate", | 
|  | "model.layers.73.mlp.gate", | 
|  | "model.layers.30.mlp.gate", | 
|  | "model.layers.31.mlp.gate", | 
|  | "model.layers.32.mlp.gate", | 
|  | "model.layers.33.mlp.gate", | 
|  | "model.layers.26.mlp.gate", | 
|  | "model.layers.27.mlp.gate", | 
|  | "model.layers.28.mlp.gate", | 
|  | "model.layers.29.mlp.gate", | 
|  | "model.layers.58.mlp.gate", | 
|  | "model.layers.59.mlp.gate", | 
|  | "model.layers.60.mlp.gate", | 
|  | "model.layers.61.mlp.gate", | 
|  | "model.layers.50.mlp.gate", | 
|  | "model.layers.51.mlp.gate", | 
|  | "model.layers.52.mlp.gate", | 
|  | "model.layers.53.mlp.gate", | 
|  | "lm\_head", | 
|  | "model.layers.78.mlp.gate", | 
|  | "model.layers.79.mlp.gate", | 
|  | "model.layers.18.mlp.gate", | 
|  | "model.layers.19.mlp.gate", | 
|  | "model.layers.20.mlp.gate", | 
|  | "model.layers.21.mlp.gate", | 
|  | "model.layers.54.mlp.gate", | 
|  | "model.layers.55.mlp.gate", | 
|  | "model.layers.56.mlp.gate", | 
|  | "model.layers.57.mlp.gate", | 
|  | "model.layers.62.mlp.gate", | 
|  | "model.layers.63.mlp.gate", | 
|  | "model.layers.64.mlp.gate", | 
|  | "model.layers.65.mlp.gate", | 
|  | "model.layers.22.mlp.gate", | 
|  | "model.layers.23.mlp.gate", | 
|  | "model.layers.24.mlp.gate", | 
|  | "model.layers.25.mlp.gate", | 
|  | "model.layers.46.mlp.gate", | 
|  | "model.layers.47.mlp.gate", | 
|  | "model.layers.48.mlp.gate", | 
|  | "model.layers.49.mlp.gate", | 
|  | "model.layers.42.mlp.gate", | 
|  | "model.layers.43.mlp.gate", | 
|  | "model.layers.44.mlp.gate", | 
|  | "model.layers.45.mlp.gate", | 
|  | "model.layers.80.attention.dense", | 
|  | "model.layers.80.attention.kv\_a\_proj\_with\_mqa", | 
|  | "model.layers.80.attention.kv\_b\_proj", | 
|  | "model.layers.80.attention.q\_a\_proj", | 
|  | "model.layers.80.attention.q\_b\_proj", | 
|  | "model.layers.80.eh\_proj", | 
|  | "model.layers.80.mlp.gate", | 
|  | "model.layers.80.mlp.shared\_experts.down\_proj", | 
|  | "model.layers.80.mlp.shared\_experts.gate\_proj", | 
|  | "model.layers.80.mlp.shared\_experts.up\_proj", | 
|  | "model.layers.80.mlp.experts.0.gate\_proj", | 
|  | "model.layers.80.mlp.experts.0.up\_proj", | 
|  | "model.layers.80.mlp.experts.1.gate\_proj", | 
|  | "model.layers.80.mlp.experts.1.up\_proj", | 
|  | "model.layers.80.mlp.experts.10.gate\_proj", | 
|  | "model.layers.80.mlp.experts.10.up\_proj", | 
|  | "model.layers.80.mlp.experts.100.gate\_proj", | 
|  | "model.layers.80.mlp.experts.100.up\_proj", | 
|  | "model.layers.80.mlp.experts.101.gate\_proj", | 
|  | "model.layers.80.mlp.experts.101.up\_proj", | 
|  | "model.layers.80.mlp.experts.102.gate\_proj", | 
|  | "model.layers.80.mlp.experts.102.up\_proj", | 
|  | "model.layers.80.mlp.experts.103.gate\_proj", | 
|  | "model.layers.80.mlp.experts.103.up\_proj", | 
|  | "model.layers.80.mlp.experts.104.gate\_proj", | 
|  | "model.layers.80.mlp.experts.104.up\_proj", | 
|  | "model.layers.80.mlp.experts.105.gate\_proj", | 
|  | "model.layers.80.mlp.experts.105.up\_proj", | 
|  | "model.layers.80.mlp.experts.106.gate\_proj", | 
|  | "model.layers.80.mlp.experts.106.up\_proj", | 
|  | "model.layers.80.mlp.experts.107.gate\_proj", | 
|  | "model.layers.80.mlp.experts.107.up\_proj", | 
|  | "model.layers.80.mlp.experts.108.gate\_proj", | 
|  | "model.layers.80.mlp.experts.108.up\_proj", | 
|  | "model.layers.80.mlp.experts.109.gate\_proj", | 
|  | "model.layers.80.mlp.experts.109.up\_proj", | 
|  | "model.layers.80.mlp.experts.11.gate\_proj", | 
|  | "model.layers.80.mlp.experts.11.up\_proj", | 
|  | "model.layers.80.mlp.experts.110.gate\_proj", | 
|  | "model.layers.80.mlp.experts.110.up\_proj", | 
|  | "model.layers.80.mlp.experts.111.gate\_proj", | 
|  | "model.layers.80.mlp.experts.111.up\_proj", | 
|  | "model.layers.80.mlp.experts.112.gate\_proj", | 
|  | "model.layers.80.mlp.experts.112.up\_proj", | 
|  | "model.layers.80.mlp.experts.113.gate\_proj", | 
|  | "model.layers.80.mlp.experts.113.up\_proj", | 
|  | "model.layers.80.mlp.experts.114.gate\_proj", | 
|  | "model.layers.80.mlp.experts.114.up\_proj", | 
|  | "model.layers.80.mlp.experts.115.gate\_proj", | 
|  | "model.layers.80.mlp.experts.115.up\_proj", | 
|  | "model.layers.80.mlp.experts.116.gate\_proj", | 
|  | "model.layers.80.mlp.experts.116.up\_proj", | 
|  | "model.layers.80.mlp.experts.117.gate\_proj", | 
|  | "model.layers.80.mlp.experts.117.up\_proj", | 
|  | "model.layers.80.mlp.experts.118.gate\_proj", | 
|  | "model.layers.80.mlp.experts.118.up\_proj", | 
|  | "model.layers.80.mlp.experts.119.gate\_proj", | 
|  | "model.layers.80.mlp.experts.119.up\_proj", | 
|  | "model.layers.80.mlp.experts.12.gate\_proj", | 
|  | "model.layers.80.mlp.experts.12.up\_proj", | 
|  | "model.layers.80.mlp.experts.120.gate\_proj", | 
|  | "model.layers.80.mlp.experts.120.up\_proj", | 
|  | "model.layers.80.mlp.experts.121.gate\_proj", | 
|  | "model.layers.80.mlp.experts.121.up\_proj", | 
|  | "model.layers.80.mlp.experts.122.gate\_proj", | 
|  | "model.layers.80.mlp.experts.122.up\_proj", | 
|  | "model.layers.80.mlp.experts.123.gate\_proj", | 
|  | "model.layers.80.mlp.experts.123.up\_proj", | 
|  | "model.layers.80.mlp.experts.124.gate\_proj", | 
|  | "model.layers.80.mlp.experts.124.up\_proj", | 
|  | "model.layers.80.mlp.experts.125.gate\_proj", | 
|  | "model.layers.80.mlp.experts.125.up\_proj", | 
|  | "model.layers.80.mlp.experts.126.gate\_proj", | 
|  | "model.layers.80.mlp.experts.126.up\_proj", | 
|  | "model.layers.80.mlp.experts.127.gate\_proj", | 
|  | "model.layers.80.mlp.experts.127.up\_proj", | 
|  | "model.layers.80.mlp.experts.128.gate\_proj", | 
|  | "model.layers.80.mlp.experts.128.up\_proj", | 
|  | "model.layers.80.mlp.experts.129.gate\_proj", | 
|  | "model.layers.80.mlp.experts.129.up\_proj", | 
|  | "model.layers.80.mlp.experts.13.gate\_proj", | 
|  | "model.layers.80.mlp.experts.13.up\_proj", | 
|  | "model.layers.80.mlp.experts.130.gate\_proj", | 
|  | "model.layers.80.mlp.experts.130.up\_proj", | 
|  | "model.layers.80.mlp.experts.131.gate\_proj", | 
|  | "model.layers.80.mlp.experts.131.up\_proj", | 
|  | "model.layers.80.mlp.experts.132.gate\_proj", | 
|  | "model.layers.80.mlp.experts.132.up\_proj", | 
|  | "model.layers.80.mlp.experts.133.gate\_proj", | 
|  | "model.layers.80.mlp.experts.133.up\_proj", | 
|  | "model.layers.80.mlp.experts.134.gate\_proj", | 
|  | "model.layers.80.mlp.experts.134.up\_proj", | 
|  | "model.layers.80.mlp.experts.135.gate\_proj", | 
|  | "model.layers.80.mlp.experts.135.up\_proj", | 
|  | "model.layers.80.mlp.experts.136.gate\_proj", | 
|  | "model.layers.80.mlp.experts.136.up\_proj", | 
|  | "model.layers.80.mlp.experts.137.gate\_proj", | 
|  | "model.layers.80.mlp.experts.137.up\_proj", | 
|  | "model.layers.80.mlp.experts.138.gate\_proj", | 
|  | "model.layers.80.mlp.experts.138.up\_proj", | 
|  | "model.layers.80.mlp.experts.139.gate\_proj", | 
|  | "model.layers.80.mlp.experts.139.up\_proj", | 
|  | "model.layers.80.mlp.experts.14.gate\_proj", | 
|  | "model.layers.80.mlp.experts.14.up\_proj", | 
|  | "model.layers.80.mlp.experts.140.gate\_proj", | 
|  | "model.layers.80.mlp.experts.140.up\_proj", | 
|  | "model.layers.80.mlp.experts.141.gate\_proj", | 
|  | "model.layers.80.mlp.experts.141.up\_proj", | 
|  | "model.layers.80.mlp.experts.142.gate\_proj", | 
|  | "model.layers.80.mlp.experts.142.up\_proj", | 
|  | "model.layers.80.mlp.experts.143.gate\_proj", | 
|  | "model.layers.80.mlp.experts.143.up\_proj", | 
|  | "model.layers.80.mlp.experts.144.gate\_proj", | 
|  | "model.layers.80.mlp.experts.144.up\_proj", | 
|  | "model.layers.80.mlp.experts.145.gate\_proj", | 
|  | "model.layers.80.mlp.experts.145.up\_proj", | 
|  | "model.layers.80.mlp.experts.146.gate\_proj", | 
|  | "model.layers.80.mlp.experts.146.up\_proj", | 
|  | "model.layers.80.mlp.experts.147.gate\_proj", | 
|  | "model.layers.80.mlp.experts.147.up\_proj", | 
|  | "model.layers.80.mlp.experts.148.gate\_proj", | 
|  | "model.layers.80.mlp.experts.148.up\_proj", | 
|  | "model.layers.80.mlp.experts.149.gate\_proj", | 
|  | "model.layers.80.mlp.experts.149.up\_proj", | 
|  | "model.layers.80.mlp.experts.15.gate\_proj", | 
|  | "model.layers.80.mlp.experts.15.up\_proj", | 
|  | "model.layers.80.mlp.experts.150.gate\_proj", | 
|  | "model.layers.80.mlp.experts.150.up\_proj", | 
|  | "model.layers.80.mlp.experts.151.gate\_proj", | 
|  | "model.layers.80.mlp.experts.151.up\_proj", | 
|  | "model.layers.80.mlp.experts.152.gate\_proj", | 
|  | "model.layers.80.mlp.experts.152.up\_proj", | 
|  | "model.layers.80.mlp.experts.153.gate\_proj", | 
|  | "model.layers.80.mlp.experts.153.up\_proj", | 
|  | "model.layers.80.mlp.experts.154.gate\_proj", | 
|  | "model.layers.80.mlp.experts.154.up\_proj", | 
|  | "model.layers.80.mlp.experts.155.gate\_proj", | 
|  | "model.layers.80.mlp.experts.155.up\_proj", | 
|  | "model.layers.80.mlp.experts.156.gate\_proj", | 
|  | "model.layers.80.mlp.experts.156.up\_proj", | 
|  | "model.layers.80.mlp.experts.157.gate\_proj", | 
|  | "model.layers.80.mlp.experts.157.up\_proj", | 
|  | "model.layers.80.mlp.experts.158.gate\_proj", | 
|  | "model.layers.80.mlp.experts.158.up\_proj", | 
|  | "model.layers.80.mlp.experts.159.gate\_proj", | 
|  | "model.layers.80.mlp.experts.159.up\_proj", | 
|  | "model.layers.80.mlp.experts.16.gate\_proj", | 
|  | "model.layers.80.mlp.experts.16.up\_proj", | 
|  | "model.layers.80.mlp.experts.160.gate\_proj", | 
|  | "model.layers.80.mlp.experts.160.up\_proj", | 
|  | "model.layers.80.mlp.experts.161.gate\_proj", | 
|  | "model.layers.80.mlp.experts.161.up\_proj", | 
|  | "model.layers.80.mlp.experts.162.gate\_proj", | 
|  | "model.layers.80.mlp.experts.162.up\_proj", | 
|  | "model.layers.80.mlp.experts.163.gate\_proj", | 
|  | "model.layers.80.mlp.experts.163.up\_proj", | 
|  | "model.layers.80.mlp.experts.164.gate\_proj", | 
|  | "model.layers.80.mlp.experts.164.up\_proj", | 
|  | "model.layers.80.mlp.experts.165.gate\_proj", | 
|  | "model.layers.80.mlp.experts.165.up\_proj", | 
|  | "model.layers.80.mlp.experts.166.gate\_proj", | 
|  | "model.layers.80.mlp.experts.166.up\_proj", | 
|  | "model.layers.80.mlp.experts.167.gate\_proj", | 
|  | "model.layers.80.mlp.experts.167.up\_proj", | 
|  | "model.layers.80.mlp.experts.168.gate\_proj", | 
|  | "model.layers.80.mlp.experts.168.up\_proj", | 
|  | "model.layers.80.mlp.experts.169.gate\_proj", | 
|  | "model.layers.80.mlp.experts.169.up\_proj", | 
|  | "model.layers.80.mlp.experts.17.gate\_proj", | 
|  | "model.layers.80.mlp.experts.17.up\_proj", | 
|  | "model.layers.80.mlp.experts.170.gate\_proj", | 
|  | "model.layers.80.mlp.experts.170.up\_proj", | 
|  | "model.layers.80.mlp.experts.171.gate\_proj", | 
|  | "model.layers.80.mlp.experts.171.up\_proj", | 
|  | "model.layers.80.mlp.experts.172.gate\_proj", | 
|  | "model.layers.80.mlp.experts.172.up\_proj", | 
|  | "model.layers.80.mlp.experts.173.gate\_proj", | 
|  | "model.layers.80.mlp.experts.173.up\_proj", | 
|  | "model.layers.80.mlp.experts.174.gate\_proj", | 
|  | "model.layers.80.mlp.experts.174.up\_proj", | 
|  | "model.layers.80.mlp.experts.175.gate\_proj", | 
|  | "model.layers.80.mlp.experts.175.up\_proj", | 
|  | "model.layers.80.mlp.experts.176.gate\_proj", | 
|  | "model.layers.80.mlp.experts.176.up\_proj", | 
|  | "model.layers.80.mlp.experts.177.gate\_proj", | 
|  | "model.layers.80.mlp.experts.177.up\_proj", | 
|  | "model.layers.80.mlp.experts.178.gate\_proj", | 
|  | "model.layers.80.mlp.experts.178.up\_proj", | 
|  | "model.layers.80.mlp.experts.179.gate\_proj", | 
|  | "model.layers.80.mlp.experts.179.up\_proj", | 
|  | "model.layers.80.mlp.experts.18.gate\_proj", | 
|  | "model.layers.80.mlp.experts.18.up\_proj", | 
|  | "model.layers.80.mlp.experts.180.gate\_proj", | 
|  | "model.layers.80.mlp.experts.180.up\_proj", | 
|  | "model.layers.80.mlp.experts.181.gate\_proj", | 
|  | "model.layers.80.mlp.experts.181.up\_proj", | 
|  | "model.layers.80.mlp.experts.182.gate\_proj", | 
|  | "model.layers.80.mlp.experts.182.up\_proj", | 
|  | "model.layers.80.mlp.experts.183.gate\_proj", | 
|  | "model.layers.80.mlp.experts.183.up\_proj", | 
|  | "model.layers.80.mlp.experts.184.gate\_proj", | 
|  | "model.layers.80.mlp.experts.184.up\_proj", | 
|  | "model.layers.80.mlp.experts.185.gate\_proj", | 
|  | "model.layers.80.mlp.experts.185.up\_proj", | 
|  | "model.layers.80.mlp.experts.186.gate\_proj", | 
|  | "model.layers.80.mlp.experts.186.up\_proj", | 
|  | "model.layers.80.mlp.experts.187.gate\_proj", | 
|  | "model.layers.80.mlp.experts.187.up\_proj", | 
|  | "model.layers.80.mlp.experts.188.gate\_proj", | 
|  | "model.layers.80.mlp.experts.188.up\_proj", | 
|  | "model.layers.80.mlp.experts.189.gate\_proj", | 
|  | "model.layers.80.mlp.experts.189.up\_proj", | 
|  | "model.layers.80.mlp.experts.19.gate\_proj", | 
|  | "model.layers.80.mlp.experts.19.up\_proj", | 
|  | "model.layers.80.mlp.experts.190.gate\_proj", | 
|  | "model.layers.80.mlp.experts.190.up\_proj", | 
|  | "model.layers.80.mlp.experts.191.gate\_proj", | 
|  | "model.layers.80.mlp.experts.191.up\_proj", | 
|  | "model.layers.80.mlp.experts.192.gate\_proj", | 
|  | "model.layers.80.mlp.experts.192.up\_proj", | 
|  | "model.layers.80.mlp.experts.193.gate\_proj", | 
|  | "model.layers.80.mlp.experts.193.up\_proj", | 
|  | "model.layers.80.mlp.experts.194.gate\_proj", | 
|  | "model.layers.80.mlp.experts.194.up\_proj", | 
|  | "model.layers.80.mlp.experts.195.gate\_proj", | 
|  | "model.layers.80.mlp.experts.195.up\_proj", | 
|  | "model.layers.80.mlp.experts.196.gate\_proj", | 
|  | "model.layers.80.mlp.experts.196.up\_proj", | 
|  | "model.layers.80.mlp.experts.197.gate\_proj", | 
|  | "model.layers.80.mlp.experts.197.up\_proj", | 
|  | "model.layers.80.mlp.experts.198.gate\_proj", | 
|  | "model.layers.80.mlp.experts.198.up\_proj", | 
|  | "model.layers.80.mlp.experts.199.gate\_proj", | 
|  | "model.layers.80.mlp.experts.199.up\_proj", | 
|  | "model.layers.80.mlp.experts.2.gate\_proj", | 
|  | "model.layers.80.mlp.experts.2.up\_proj", | 
|  | "model.layers.80.mlp.experts.20.gate\_proj", | 
|  | "model.layers.80.mlp.experts.20.up\_proj", | 
|  | "model.layers.80.mlp.experts.200.gate\_proj", | 
|  | "model.layers.80.mlp.experts.200.up\_proj", | 
|  | "model.layers.80.mlp.experts.201.gate\_proj", | 
|  | "model.layers.80.mlp.experts.201.up\_proj", | 
|  | "model.layers.80.mlp.experts.202.gate\_proj", | 
|  | "model.layers.80.mlp.experts.202.up\_proj", | 
|  | "model.layers.80.mlp.experts.203.gate\_proj", | 
|  | "model.layers.80.mlp.experts.203.up\_proj", | 
|  | "model.layers.80.mlp.experts.204.gate\_proj", | 
|  | "model.layers.80.mlp.experts.204.up\_proj", | 
|  | "model.layers.80.mlp.experts.205.gate\_proj", | 
|  | "model.layers.80.mlp.experts.205.up\_proj", | 
|  | "model.layers.80.mlp.experts.206.gate\_proj", | 
|  | "model.layers.80.mlp.experts.206.up\_proj", | 
|  | "model.layers.80.mlp.experts.207.gate\_proj", | 
|  | "model.layers.80.mlp.experts.207.up\_proj", | 
|  | "model.layers.80.mlp.experts.208.gate\_proj", | 
|  | "model.layers.80.mlp.experts.208.up\_proj", | 
|  | "model.layers.80.mlp.experts.209.gate\_proj", | 
|  | "model.layers.80.mlp.experts.209.up\_proj", | 
|  | "model.layers.80.mlp.experts.21.gate\_proj", | 
|  | "model.layers.80.mlp.experts.21.up\_proj", | 
|  | "model.layers.80.mlp.experts.210.gate\_proj", | 
|  | "model.layers.80.mlp.experts.210.up\_proj", | 
|  | "model.layers.80.mlp.experts.211.gate\_proj", | 
|  | "model.layers.80.mlp.experts.211.up\_proj", | 
|  | "model.layers.80.mlp.experts.212.gate\_proj", | 
|  | "model.layers.80.mlp.experts.212.up\_proj", | 
|  | "model.layers.80.mlp.experts.213.gate\_proj", | 
|  | "model.layers.80.mlp.experts.213.up\_proj", | 
|  | "model.layers.80.mlp.experts.214.gate\_proj", | 
|  | "model.layers.80.mlp.experts.214.up\_proj", | 
|  | "model.layers.80.mlp.experts.215.gate\_proj", | 
|  | "model.layers.80.mlp.experts.215.up\_proj", | 
|  | "model.layers.80.mlp.experts.216.gate\_proj", | 
|  | "model.layers.80.mlp.experts.216.up\_proj", | 
|  | "model.layers.80.mlp.experts.217.gate\_proj", | 
|  | "model.layers.80.mlp.experts.217.up\_proj", | 
|  | "model.layers.80.mlp.experts.218.gate\_proj", | 
|  | "model.layers.80.mlp.experts.218.up\_proj", | 
|  | "model.layers.80.mlp.experts.219.gate\_proj", | 
|  | "model.layers.80.mlp.experts.219.up\_proj", | 
|  | "model.layers.80.mlp.experts.22.gate\_proj", | 
|  | "model.layers.80.mlp.experts.22.up\_proj", | 
|  | "model.layers.80.mlp.experts.220.gate\_proj", | 
|  | "model.layers.80.mlp.experts.220.up\_proj", | 
|  | "model.layers.80.mlp.experts.221.gate\_proj", | 
|  | "model.layers.80.mlp.experts.221.up\_proj", | 
|  | "model.layers.80.mlp.experts.222.gate\_proj", | 
|  | "model.layers.80.mlp.experts.222.up\_proj", | 
|  | "model.layers.80.mlp.experts.223.gate\_proj", | 
|  | "model.layers.80.mlp.experts.223.up\_proj", | 
|  | "model.layers.80.mlp.experts.224.gate\_proj", | 
|  | "model.layers.80.mlp.experts.224.up\_proj", | 
|  | "model.layers.80.mlp.experts.225.gate\_proj", | 
|  | "model.layers.80.mlp.experts.225.up\_proj", | 
|  | "model.layers.80.mlp.experts.226.gate\_proj", | 
|  | "model.layers.80.mlp.experts.226.up\_proj", | 
|  | "model.layers.80.mlp.experts.227.gate\_proj", | 
|  | "model.layers.80.mlp.experts.227.up\_proj", | 
|  | "model.layers.80.mlp.experts.228.gate\_proj", | 
|  | "model.layers.80.mlp.experts.228.up\_proj", | 
|  | "model.layers.80.mlp.experts.229.gate\_proj", | 
|  | "model.layers.80.mlp.experts.229.up\_proj", | 
|  | "model.layers.80.mlp.experts.23.gate\_proj", | 
|  | "model.layers.80.mlp.experts.23.up\_proj", | 
|  | "model.layers.80.mlp.experts.230.gate\_proj", | 
|  | "model.layers.80.mlp.experts.230.up\_proj", | 
|  | "model.layers.80.mlp.experts.231.gate\_proj", | 
|  | "model.layers.80.mlp.experts.231.up\_proj", | 
|  | "model.layers.80.mlp.experts.232.gate\_proj", | 
|  | "model.layers.80.mlp.experts.232.up\_proj", | 
|  | "model.layers.80.mlp.experts.233.gate\_proj", | 
|  | "model.layers.80.mlp.experts.233.up\_proj", | 
|  | "model.layers.80.mlp.experts.234.gate\_proj", | 
|  | "model.layers.80.mlp.experts.234.up\_proj", | 
|  | "model.layers.80.mlp.experts.235.gate\_proj", | 
|  | "model.layers.80.mlp.experts.235.up\_proj", | 
|  | "model.layers.80.mlp.experts.236.gate\_proj", | 
|  | "model.layers.80.mlp.experts.236.up\_proj", | 
|  | "model.layers.80.mlp.experts.237.gate\_proj", | 
|  | "model.layers.80.mlp.experts.237.up\_proj", | 
|  | "model.layers.80.mlp.experts.238.gate\_proj", | 
|  | "model.layers.80.mlp.experts.238.up\_proj", | 
|  | "model.layers.80.mlp.experts.239.gate\_proj", | 
|  | "model.layers.80.mlp.experts.239.up\_proj", | 
|  | "model.layers.80.mlp.experts.24.gate\_proj", | 
|  | "model.layers.80.mlp.experts.24.up\_proj", | 
|  | "model.layers.80.mlp.experts.240.gate\_proj", | 
|  | "model.layers.80.mlp.experts.240.up\_proj", | 
|  | "model.layers.80.mlp.experts.241.gate\_proj", | 
|  | "model.layers.80.mlp.experts.241.up\_proj", | 
|  | "model.layers.80.mlp.experts.242.gate\_proj", | 
|  | "model.layers.80.mlp.experts.242.up\_proj", | 
|  | "model.layers.80.mlp.experts.243.gate\_proj", | 
|  | "model.layers.80.mlp.experts.243.up\_proj", | 
|  | "model.layers.80.mlp.experts.244.gate\_proj", | 
|  | "model.layers.80.mlp.experts.244.up\_proj", | 
|  | "model.layers.80.mlp.experts.245.gate\_proj", | 
|  | "model.layers.80.mlp.experts.245.up\_proj", | 
|  | "model.layers.80.mlp.experts.246.gate\_proj", | 
|  | "model.layers.80.mlp.experts.246.up\_proj", | 
|  | "model.layers.80.mlp.experts.247.gate\_proj", | 
|  | "model.layers.80.mlp.experts.247.up\_proj", | 
|  | "model.layers.80.mlp.experts.248.gate\_proj", | 
|  | "model.layers.80.mlp.experts.248.up\_proj", | 
|  | "model.layers.80.mlp.experts.249.gate\_proj", | 
|  | "model.layers.80.mlp.experts.249.up\_proj", | 
|  | "model.layers.80.mlp.experts.25.gate\_proj", | 
|  | "model.layers.80.mlp.experts.25.up\_proj", | 
|  | "model.layers.80.mlp.experts.250.gate\_proj", | 
|  | "model.layers.80.mlp.experts.250.up\_proj", | 
|  | "model.layers.80.mlp.experts.251.gate\_proj", | 
|  | "model.layers.80.mlp.experts.251.up\_proj", | 
|  | "model.layers.80.mlp.experts.252.gate\_proj", | 
|  | "model.layers.80.mlp.experts.252.up\_proj", | 
|  | "model.layers.80.mlp.experts.253.gate\_proj", | 
|  | "model.layers.80.mlp.experts.253.up\_proj", | 
|  | "model.layers.80.mlp.experts.254.gate\_proj", | 
|  | "model.layers.80.mlp.experts.254.up\_proj", | 
|  | "model.layers.80.mlp.experts.255.gate\_proj", | 
|  | "model.layers.80.mlp.experts.255.up\_proj", | 
|  | "model.layers.80.mlp.experts.26.gate\_proj", | 
|  | "model.layers.80.mlp.experts.26.up\_proj", | 
|  | "model.layers.80.mlp.experts.27.gate\_proj", | 
|  | "model.layers.80.mlp.experts.27.up\_proj", | 
|  | "model.layers.80.mlp.experts.28.gate\_proj", | 
|  | "model.layers.80.mlp.experts.28.up\_proj", | 
|  | "model.layers.80.mlp.experts.29.gate\_proj", | 
|  | "model.layers.80.mlp.experts.29.up\_proj", | 
|  | "model.layers.80.mlp.experts.3.gate\_proj", | 
|  | "model.layers.80.mlp.experts.3.up\_proj", | 
|  | "model.layers.80.mlp.experts.30.gate\_proj", | 
|  | "model.layers.80.mlp.experts.30.up\_proj", | 
|  | "model.layers.80.mlp.experts.31.gate\_proj", | 
|  | "model.layers.80.mlp.experts.31.up\_proj", | 
|  | "model.layers.80.mlp.experts.32.gate\_proj", | 
|  | "model.layers.80.mlp.experts.32.up\_proj", | 
|  | "model.layers.80.mlp.experts.33.gate\_proj", | 
|  | "model.layers.80.mlp.experts.33.up\_proj", | 
|  | "model.layers.80.mlp.experts.34.gate\_proj", | 
|  | "model.layers.80.mlp.experts.34.up\_proj", | 
|  | "model.layers.80.mlp.experts.35.gate\_proj", | 
|  | "model.layers.80.mlp.experts.35.up\_proj", | 
|  | "model.layers.80.mlp.experts.36.gate\_proj", | 
|  | "model.layers.80.mlp.experts.36.up\_proj", | 
|  | "model.layers.80.mlp.experts.37.gate\_proj", | 
|  | "model.layers.80.mlp.experts.37.up\_proj", | 
|  | "model.layers.80.mlp.experts.38.gate\_proj", | 
|  | "model.layers.80.mlp.experts.38.up\_proj", | 
|  | "model.layers.80.mlp.experts.39.gate\_proj", | 
|  | "model.layers.80.mlp.experts.39.up\_proj", | 
|  | "model.layers.80.mlp.experts.4.gate\_proj", | 
|  | "model.layers.80.mlp.experts.4.up\_proj", | 
|  | "model.layers.80.mlp.experts.40.gate\_proj", | 
|  | "model.layers.80.mlp.experts.40.up\_proj", | 
|  | "model.layers.80.mlp.experts.41.gate\_proj", | 
|  | "model.layers.80.mlp.experts.41.up\_proj", | 
|  | "model.layers.80.mlp.experts.42.gate\_proj", | 
|  | "model.layers.80.mlp.experts.42.up\_proj", | 
|  | "model.layers.80.mlp.experts.43.gate\_proj", | 
|  | "model.layers.80.mlp.experts.43.up\_proj", | 
|  | "model.layers.80.mlp.experts.44.gate\_proj", | 
|  | "model.layers.80.mlp.experts.44.up\_proj", | 
|  | "model.layers.80.mlp.experts.45.gate\_proj", | 
|  | "model.layers.80.mlp.experts.45.up\_proj", | 
|  | "model.layers.80.mlp.experts.46.gate\_proj", | 
|  | "model.layers.80.mlp.experts.46.up\_proj", | 
|  | "model.layers.80.mlp.experts.47.gate\_proj", | 
|  | "model.layers.80.mlp.experts.47.up\_proj", | 
|  | "model.layers.80.mlp.experts.48.gate\_proj", | 
|  | "model.layers.80.mlp.experts.48.up\_proj", | 
|  | "model.layers.80.mlp.experts.49.gate\_proj", | 
|  | "model.layers.80.mlp.experts.49.up\_proj", | 
|  | "model.layers.80.mlp.experts.5.gate\_proj", | 
|  | "model.layers.80.mlp.experts.5.up\_proj", | 
|  | "model.layers.80.mlp.experts.50.gate\_proj", | 
|  | "model.layers.80.mlp.experts.50.up\_proj", | 
|  | "model.layers.80.mlp.experts.51.gate\_proj", | 
|  | "model.layers.80.mlp.experts.51.up\_proj", | 
|  | "model.layers.80.mlp.experts.52.gate\_proj", | 
|  | "model.layers.80.mlp.experts.52.up\_proj", | 
|  | "model.layers.80.mlp.experts.53.gate\_proj", | 
|  | "model.layers.80.mlp.experts.53.up\_proj", | 
|  | "model.layers.80.mlp.experts.54.gate\_proj", | 
|  | "model.layers.80.mlp.experts.54.up\_proj", | 
|  | "model.layers.80.mlp.experts.55.gate\_proj", | 
|  | "model.layers.80.mlp.experts.55.up\_proj", | 
|  | "model.layers.80.mlp.experts.56.gate\_proj", | 
|  | "model.layers.80.mlp.experts.56.up\_proj", | 
|  | "model.layers.80.mlp.experts.57.gate\_proj", | 
|  | "model.layers.80.mlp.experts.57.up\_proj", | 
|  | "model.layers.80.mlp.experts.58.gate\_proj", | 
|  | "model.layers.80.mlp.experts.58.up\_proj", | 
|  | "model.layers.80.mlp.experts.59.gate\_proj", | 
|  | "model.layers.80.mlp.experts.59.up\_proj", | 
|  | "model.layers.80.mlp.experts.6.gate\_proj", | 
|  | "model.layers.80.mlp.experts.6.up\_proj", | 
|  | "model.layers.80.mlp.experts.60.gate\_proj", | 
|  | "model.layers.80.mlp.experts.60.up\_proj", | 
|  | "model.layers.80.mlp.experts.61.gate\_proj", | 
|  | "model.layers.80.mlp.experts.61.up\_proj", | 
|  | "model.layers.80.mlp.experts.62.gate\_proj", | 
|  | "model.layers.80.mlp.experts.62.up\_proj", | 
|  | "model.layers.80.mlp.experts.63.gate\_proj", | 
|  | "model.layers.80.mlp.experts.63.up\_proj", | 
|  | "model.layers.80.mlp.experts.64.gate\_proj", | 
|  | "model.layers.80.mlp.experts.64.up\_proj", | 
|  | "model.layers.80.mlp.experts.65.gate\_proj", | 
|  | "model.layers.80.mlp.experts.65.up\_proj", | 
|  | "model.layers.80.mlp.experts.66.gate\_proj", | 
|  | "model.layers.80.mlp.experts.66.up\_proj", | 
|  | "model.layers.80.mlp.experts.67.gate\_proj", | 
|  | "model.layers.80.mlp.experts.67.up\_proj", | 
|  | "model.layers.80.mlp.experts.68.gate\_proj", | 
|  | "model.layers.80.mlp.experts.68.up\_proj", | 
|  | "model.layers.80.mlp.experts.69.gate\_proj", | 
|  | "model.layers.80.mlp.experts.69.up\_proj", | 
|  | "model.layers.80.mlp.experts.7.gate\_proj", | 
|  | "model.layers.80.mlp.experts.7.up\_proj", | 
|  | "model.layers.80.mlp.experts.70.gate\_proj", | 
|  | "model.layers.80.mlp.experts.70.up\_proj", | 
|  | "model.layers.80.mlp.experts.71.gate\_proj", | 
|  | "model.layers.80.mlp.experts.71.up\_proj", | 
|  | "model.layers.80.mlp.experts.72.gate\_proj", | 
|  | "model.layers.80.mlp.experts.72.up\_proj", | 
|  | "model.layers.80.mlp.experts.73.gate\_proj", | 
|  | "model.layers.80.mlp.experts.73.up\_proj", | 
|  | "model.layers.80.mlp.experts.74.gate\_proj", | 
|  | "model.layers.80.mlp.experts.74.up\_proj", | 
|  | "model.layers.80.mlp.experts.75.gate\_proj", | 
|  | "model.layers.80.mlp.experts.75.up\_proj", | 
|  | "model.layers.80.mlp.experts.76.gate\_proj", | 
|  | "model.layers.80.mlp.experts.76.up\_proj", | 
|  | "model.layers.80.mlp.experts.77.gate\_proj", | 
|  | "model.layers.80.mlp.experts.77.up\_proj", | 
|  | "model.layers.80.mlp.experts.78.gate\_proj", | 
|  | "model.layers.80.mlp.experts.78.up\_proj", | 
|  | "model.layers.80.mlp.experts.79.gate\_proj", | 
|  | "model.layers.80.mlp.experts.79.up\_proj", | 
|  | "model.layers.80.mlp.experts.8.gate\_proj", | 
|  | "model.layers.80.mlp.experts.8.up\_proj", | 
|  | "model.layers.80.mlp.experts.80.gate\_proj", | 
|  | "model.layers.80.mlp.experts.80.up\_proj", | 
|  | "model.layers.80.mlp.experts.81.gate\_proj", | 
|  | "model.layers.80.mlp.experts.81.up\_proj", | 
|  | "model.layers.80.mlp.experts.82.gate\_proj", | 
|  | "model.layers.80.mlp.experts.82.up\_proj", | 
|  | "model.layers.80.mlp.experts.83.gate\_proj", | 
|  | "model.layers.80.mlp.experts.83.up\_proj", | 
|  | "model.layers.80.mlp.experts.84.gate\_proj", | 
|  | "model.layers.80.mlp.experts.84.up\_proj", | 
|  | "model.layers.80.mlp.experts.85.gate\_proj", | 
|  | "model.layers.80.mlp.experts.85.up\_proj", | 
|  | "model.layers.80.mlp.experts.86.gate\_proj", | 
|  | "model.layers.80.mlp.experts.86.up\_proj", | 
|  | "model.layers.80.mlp.experts.87.gate\_proj", | 
|  | "model.layers.80.mlp.experts.87.up\_proj", | 
|  | "model.layers.80.mlp.experts.88.gate\_proj", | 
|  | "model.layers.80.mlp.experts.88.up\_proj", | 
|  | "model.layers.80.mlp.experts.89.gate\_proj", | 
|  | "model.layers.80.mlp.experts.89.up\_proj", | 
|  | "model.layers.80.mlp.experts.9.gate\_proj", | 
|  | "model.layers.80.mlp.experts.9.up\_proj", | 
|  | "model.layers.80.mlp.experts.90.gate\_proj", | 
|  | "model.layers.80.mlp.experts.90.up\_proj", | 
|  | "model.layers.80.mlp.experts.91.gate\_proj", | 
|  | "model.layers.80.mlp.experts.91.up\_proj", | 
|  | "model.layers.80.mlp.experts.92.gate\_proj", | 
|  | "model.layers.80.mlp.experts.92.up\_proj", | 
|  | "model.layers.80.mlp.experts.93.gate\_proj", | 
|  | "model.layers.80.mlp.experts.93.up\_proj", | 
|  | "model.layers.80.mlp.experts.94.gate\_proj", | 
|  | "model.layers.80.mlp.experts.94.up\_proj", | 
|  | "model.layers.80.mlp.experts.95.gate\_proj", | 
|  | "model.layers.80.mlp.experts.95.up\_proj", | 
|  | "model.layers.80.mlp.experts.96.gate\_proj", | 
|  | "model.layers.80.mlp.experts.96.up\_proj", | 
|  | "model.layers.80.mlp.experts.97.gate\_proj", | 
|  | "model.layers.80.mlp.experts.97.up\_proj", | 
|  | "model.layers.80.mlp.experts.98.gate\_proj", | 
|  | "model.layers.80.mlp.experts.98.up\_proj", | 
|  | "model.layers.80.mlp.experts.99.gate\_proj", | 
|  | "model.layers.80.mlp.experts.99.up\_proj", | 
|  | "model.layers.80.mlp.experts.0.down\_proj", | 
|  | "model.layers.80.mlp.experts.1.down\_proj", | 
|  | "model.layers.80.mlp.experts.10.down\_proj", | 
|  | "model.layers.80.mlp.experts.100.down\_proj", | 
|  | "model.layers.80.mlp.experts.101.down\_proj", | 
|  | "model.layers.80.mlp.experts.102.down\_proj", | 
|  | "model.layers.80.mlp.experts.103.down\_proj", | 
|  | "model.layers.80.mlp.experts.104.down\_proj", | 
|  | "model.layers.80.mlp.experts.105.down\_proj", | 
|  | "model.layers.80.mlp.experts.106.down\_proj", | 
|  | "model.layers.80.mlp.experts.107.down\_proj", | 
|  | "model.layers.80.mlp.experts.108.down\_proj", | 
|  | "model.layers.80.mlp.experts.109.down\_proj", | 
|  | "model.layers.80.mlp.experts.11.down\_proj", | 
|  | "model.layers.80.mlp.experts.110.down\_proj", | 
|  | "model.layers.80.mlp.experts.111.down\_proj", | 
|  | "model.layers.80.mlp.experts.112.down\_proj", | 
|  | "model.layers.80.mlp.experts.113.down\_proj", | 
|  | "model.layers.80.mlp.experts.114.down\_proj", | 
|  | "model.layers.80.mlp.experts.115.down\_proj", | 
|  | "model.layers.80.mlp.experts.116.down\_proj", | 
|  | "model.layers.80.mlp.experts.117.down\_proj", | 
|  | "model.layers.80.mlp.experts.118.down\_proj", | 
|  | "model.layers.80.mlp.experts.119.down\_proj", | 
|  | "model.layers.80.mlp.experts.12.down\_proj", | 
|  | "model.layers.80.mlp.experts.120.down\_proj", | 
|  | "model.layers.80.mlp.experts.121.down\_proj", | 
|  | "model.layers.80.mlp.experts.122.down\_proj", | 
|  | "model.layers.80.mlp.experts.123.down\_proj", | 
|  | "model.layers.80.mlp.experts.124.down\_proj", | 
|  | "model.layers.80.mlp.experts.125.down\_proj", | 
|  | "model.layers.80.mlp.experts.126.down\_proj", | 
|  | "model.layers.80.mlp.experts.127.down\_proj", | 
|  | "model.layers.80.mlp.experts.128.down\_proj", | 
|  | "model.layers.80.mlp.experts.129.down\_proj", | 
|  | "model.layers.80.mlp.experts.13.down\_proj", | 
|  | "model.layers.80.mlp.experts.130.down\_proj", | 
|  | "model.layers.80.mlp.experts.131.down\_proj", | 
|  | "model.layers.80.mlp.experts.132.down\_proj", | 
|  | "model.layers.80.mlp.experts.133.down\_proj", | 
|  | "model.layers.80.mlp.experts.134.down\_proj", | 
|  | "model.layers.80.mlp.experts.135.down\_proj", | 
|  | "model.layers.80.mlp.experts.136.down\_proj", | 
|  | "model.layers.80.mlp.experts.137.down\_proj", | 
|  | "model.layers.80.mlp.experts.138.down\_proj", | 
|  | "model.layers.80.mlp.experts.139.down\_proj", | 
|  | "model.layers.80.mlp.experts.14.down\_proj", | 
|  | "model.layers.80.mlp.experts.140.down\_proj", | 
|  | "model.layers.80.mlp.experts.141.down\_proj", | 
|  | "model.layers.80.mlp.experts.142.down\_proj", | 
|  | "model.layers.80.mlp.experts.143.down\_proj", | 
|  | "model.layers.80.mlp.experts.144.down\_proj", | 
|  | "model.layers.80.mlp.experts.145.down\_proj", | 
|  | "model.layers.80.mlp.experts.146.down\_proj", | 
|  | "model.layers.80.mlp.experts.147.down\_proj", | 
|  | "model.layers.80.mlp.experts.148.down\_proj", | 
|  | "model.layers.80.mlp.experts.149.down\_proj", | 
|  | "model.layers.80.mlp.experts.15.down\_proj", | 
|  | "model.layers.80.mlp.experts.150.down\_proj", | 
|  | "model.layers.80.mlp.experts.151.down\_proj", | 
|  | "model.layers.80.mlp.experts.152.down\_proj", | 
|  | "model.layers.80.mlp.experts.153.down\_proj", | 
|  | "model.layers.80.mlp.experts.154.down\_proj", | 
|  | "model.layers.80.mlp.experts.155.down\_proj", | 
|  | "model.layers.80.mlp.experts.156.down\_proj", | 
|  | "model.layers.80.mlp.experts.157.down\_proj", | 
|  | "model.layers.80.mlp.experts.158.down\_proj", | 
|  | "model.layers.80.mlp.experts.159.down\_proj", | 
|  | "model.layers.80.mlp.experts.16.down\_proj", | 
|  | "model.layers.80.mlp.experts.160.down\_proj", | 
|  | "model.layers.80.mlp.experts.161.down\_proj", | 
|  | "model.layers.80.mlp.experts.162.down\_proj", | 
|  | "model.layers.80.mlp.experts.163.down\_proj", | 
|  | "model.layers.80.mlp.experts.164.down\_proj", | 
|  | "model.layers.80.mlp.experts.165.down\_proj", | 
|  | "model.layers.80.mlp.experts.166.down\_proj", | 
|  | "model.layers.80.mlp.experts.167.down\_proj", | 
|  | "model.layers.80.mlp.experts.168.down\_proj", | 
|  | "model.layers.80.mlp.experts.169.down\_proj", | 
|  | "model.layers.80.mlp.experts.17.down\_proj", | 
|  | "model.layers.80.mlp.experts.170.down\_proj", | 
|  | "model.layers.80.mlp.experts.171.down\_proj", | 
|  | "model.layers.80.mlp.experts.172.down\_proj", | 
|  | "model.layers.80.mlp.experts.173.down\_proj", | 
|  | "model.layers.80.mlp.experts.174.down\_proj", | 
|  | "model.layers.80.mlp.experts.175.down\_proj", | 
|  | "model.layers.80.mlp.experts.176.down\_proj", | 
|  | "model.layers.80.mlp.experts.177.down\_proj", | 
|  | "model.layers.80.mlp.experts.178.down\_proj", | 
|  | "model.layers.80.mlp.experts.179.down\_proj", | 
|  | "model.layers.80.mlp.experts.18.down\_proj", | 
|  | "model.layers.80.mlp.experts.180.down\_proj", | 
|  | "model.layers.80.mlp.experts.181.down\_proj", | 
|  | "model.layers.80.mlp.experts.182.down\_proj", | 
|  | "model.layers.80.mlp.experts.183.down\_proj", | 
|  | "model.layers.80.mlp.experts.184.down\_proj", | 
|  | "model.layers.80.mlp.experts.185.down\_proj", | 
|  | "model.layers.80.mlp.experts.186.down\_proj", | 
|  | "model.layers.80.mlp.experts.187.down\_proj", | 
|  | "model.layers.80.mlp.experts.188.down\_proj", | 
|  | "model.layers.80.mlp.experts.189.down\_proj", | 
|  | "model.layers.80.mlp.experts.19.down\_proj", | 
|  | "model.layers.80.mlp.experts.190.down\_proj", | 
|  | "model.layers.80.mlp.experts.191.down\_proj", | 
|  | "model.layers.80.mlp.experts.192.down\_proj", | 
|  | "model.layers.80.mlp.experts.193.down\_proj", | 
|  | "model.layers.80.mlp.experts.194.down\_proj", | 
|  | "model.layers.80.mlp.experts.195.down\_proj", | 
|  | "model.layers.80.mlp.experts.196.down\_proj", | 
|  | "model.layers.80.mlp.experts.197.down\_proj", | 
|  | "model.layers.80.mlp.experts.198.down\_proj", | 
|  | "model.layers.80.mlp.experts.199.down\_proj", | 
|  | "model.layers.80.mlp.experts.2.down\_proj", | 
|  | "model.layers.80.mlp.experts.20.down\_proj", | 
|  | "model.layers.80.mlp.experts.200.down\_proj", | 
|  | "model.layers.80.mlp.experts.201.down\_proj", | 
|  | "model.layers.80.mlp.experts.202.down\_proj", | 
|  | "model.layers.80.mlp.experts.203.down\_proj", | 
|  | "model.layers.80.mlp.experts.204.down\_proj", | 
|  | "model.layers.80.mlp.experts.205.down\_proj", | 
|  | "model.layers.80.mlp.experts.206.down\_proj", | 
|  | "model.layers.80.mlp.experts.207.down\_proj", | 
|  | "model.layers.80.mlp.experts.208.down\_proj", | 
|  | "model.layers.80.mlp.experts.209.down\_proj", | 
|  | "model.layers.80.mlp.experts.21.down\_proj", | 
|  | "model.layers.80.mlp.experts.210.down\_proj", | 
|  | "model.layers.80.mlp.experts.211.down\_proj", | 
|  | "model.layers.80.mlp.experts.212.down\_proj", | 
|  | "model.layers.80.mlp.experts.213.down\_proj", | 
|  | "model.layers.80.mlp.experts.214.down\_proj", | 
|  | "model.layers.80.mlp.experts.215.down\_proj", | 
|  | "model.layers.80.mlp.experts.216.down\_proj", | 
|  | "model.layers.80.mlp.experts.217.down\_proj", | 
|  | "model.layers.80.mlp.experts.218.down\_proj", | 
|  | "model.layers.80.mlp.experts.219.down\_proj", | 
|  | "model.layers.80.mlp.experts.22.down\_proj", | 
|  | "model.layers.80.mlp.experts.220.down\_proj", | 
|  | "model.layers.80.mlp.experts.221.down\_proj", | 
|  | "model.layers.80.mlp.experts.222.down\_proj", | 
|  | "model.layers.80.mlp.experts.223.down\_proj", | 
|  | "model.layers.80.mlp.experts.224.down\_proj", | 
|  | "model.layers.80.mlp.experts.225.down\_proj", | 
|  | "model.layers.80.mlp.experts.226.down\_proj", | 
|  | "model.layers.80.mlp.experts.227.down\_proj", | 
|  | "model.layers.80.mlp.experts.228.down\_proj", | 
|  | "model.layers.80.mlp.experts.229.down\_proj", | 
|  | "model.layers.80.mlp.experts.23.down\_proj", | 
|  | "model.layers.80.mlp.experts.230.down\_proj", | 
|  | "model.layers.80.mlp.experts.231.down\_proj", | 
|  | "model.layers.80.mlp.experts.232.down\_proj", | 
|  | "model.layers.80.mlp.experts.233.down\_proj", | 
|  | "model.layers.80.mlp.experts.234.down\_proj", | 
|  | "model.layers.80.mlp.experts.235.down\_proj", | 
|  | "model.layers.80.mlp.experts.236.down\_proj", | 
|  | "model.layers.80.mlp.experts.237.down\_proj", | 
|  | "model.layers.80.mlp.experts.238.down\_proj", | 
|  | "model.layers.80.mlp.experts.239.down\_proj", | 
|  | "model.layers.80.mlp.experts.24.down\_proj", | 
|  | "model.layers.80.mlp.experts.240.down\_proj", | 
|  | "model.layers.80.mlp.experts.241.down\_proj", | 
|  | "model.layers.80.mlp.experts.242.down\_proj", | 
|  | "model.layers.80.mlp.experts.243.down\_proj", | 
|  | "model.layers.80.mlp.experts.244.down\_proj", | 
|  | "model.layers.80.mlp.experts.245.down\_proj", | 
|  | "model.layers.80.mlp.experts.246.down\_proj", | 
|  | "model.layers.80.mlp.experts.247.down\_proj", | 
|  | "model.layers.80.mlp.experts.248.down\_proj", | 
|  | "model.layers.80.mlp.experts.249.down\_proj", | 
|  | "model.layers.80.mlp.experts.25.down\_proj", | 
|  | "model.layers.80.mlp.experts.250.down\_proj", | 
|  | "model.layers.80.mlp.experts.251.down\_proj", | 
|  | "model.layers.80.mlp.experts.252.down\_proj", | 
|  | "model.layers.80.mlp.experts.253.down\_proj", | 
|  | "model.layers.80.mlp.experts.254.down\_proj", | 
|  | "model.layers.80.mlp.experts.255.down\_proj", | 
|  | "model.layers.80.mlp.experts.26.down\_proj", | 
|  | "model.layers.80.mlp.experts.27.down\_proj", | 
|  | "model.layers.80.mlp.experts.28.down\_proj", | 
|  | "model.layers.80.mlp.experts.29.down\_proj", | 
|  | "model.layers.80.mlp.experts.3.down\_proj", | 
|  | "model.layers.80.mlp.experts.30.down\_proj", | 
|  | "model.layers.80.mlp.experts.31.down\_proj", | 
|  | "model.layers.80.mlp.experts.32.down\_proj", | 
|  | "model.layers.80.mlp.experts.33.down\_proj", | 
|  | "model.layers.80.mlp.experts.34.down\_proj", | 
|  | "model.layers.80.mlp.experts.35.down\_proj", | 
|  | "model.layers.80.mlp.experts.36.down\_proj", | 
|  | "model.layers.80.mlp.experts.37.down\_proj", | 
|  | "model.layers.80.mlp.experts.38.down\_proj", | 
|  | "model.layers.80.mlp.experts.39.down\_proj", | 
|  | "model.layers.80.mlp.experts.4.down\_proj", | 
|  | "model.layers.80.mlp.experts.40.down\_proj", | 
|  | "model.layers.80.mlp.experts.41.down\_proj", | 
|  | "model.layers.80.mlp.experts.42.down\_proj", | 
|  | "model.layers.80.mlp.experts.43.down\_proj", | 
|  | "model.layers.80.mlp.experts.44.down\_proj", | 
|  | "model.layers.80.mlp.experts.45.down\_proj", | 
|  | "model.layers.80.mlp.experts.46.down\_proj", | 
|  | "model.layers.80.mlp.experts.47.down\_proj", | 
|  | "model.layers.80.mlp.experts.48.down\_proj", | 
|  | "model.layers.80.mlp.experts.49.down\_proj", | 
|  | "model.layers.80.mlp.experts.5.down\_proj", | 
|  | "model.layers.80.mlp.experts.50.down\_proj", | 
|  | "model.layers.80.mlp.experts.51.down\_proj", | 
|  | "model.layers.80.mlp.experts.52.down\_proj", | 
|  | "model.layers.80.mlp.experts.53.down\_proj", | 
|  | "model.layers.80.mlp.experts.54.down\_proj", | 
|  | "model.layers.80.mlp.experts.55.down\_proj", | 
|  | "model.layers.80.mlp.experts.56.down\_proj", | 
|  | "model.layers.80.mlp.experts.57.down\_proj", | 
|  | "model.layers.80.mlp.experts.58.down\_proj", | 
|  | "model.layers.80.mlp.experts.59.down\_proj", | 
|  | "model.layers.80.mlp.experts.6.down\_proj", | 
|  | "model.layers.80.mlp.experts.60.down\_proj", | 
|  | "model.layers.80.mlp.experts.61.down\_proj", | 
|  | "model.layers.80.mlp.experts.62.down\_proj", | 
|  | "model.layers.80.mlp.experts.63.down\_proj", | 
|  | "model.layers.80.mlp.experts.64.down\_proj", | 
|  | "model.layers.80.mlp.experts.65.down\_proj", | 
|  | "model.layers.80.mlp.experts.66.down\_proj", | 
|  | "model.layers.80.mlp.experts.67.down\_proj", | 
|  | "model.layers.80.mlp.experts.68.down\_proj", | 
|  | "model.layers.80.mlp.experts.69.down\_proj", | 
|  | "model.layers.80.mlp.experts.7.down\_proj", | 
|  | "model.layers.80.mlp.experts.70.down\_proj", | 
|  | "model.layers.80.mlp.experts.71.down\_proj", | 
|  | "model.layers.80.mlp.experts.72.down\_proj", | 
|  | "model.layers.80.mlp.experts.73.down\_proj", | 
|  | "model.layers.80.mlp.experts.74.down\_proj", | 
|  | "model.layers.80.mlp.experts.75.down\_proj", | 
|  | "model.layers.80.mlp.experts.76.down\_proj", | 
|  | "model.layers.80.mlp.experts.77.down\_proj", | 
|  | "model.layers.80.mlp.experts.78.down\_proj", | 
|  | "model.layers.80.mlp.experts.79.down\_proj", | 
|  | "model.layers.80.mlp.experts.8.down\_proj", | 
|  | "model.layers.80.mlp.experts.80.down\_proj", | 
|  | "model.layers.80.mlp.experts.81.down\_proj", | 
|  | "model.layers.80.mlp.experts.82.down\_proj", | 
|  | "model.layers.80.mlp.experts.83.down\_proj", | 
|  | "model.layers.80.mlp.experts.84.down\_proj", | 
|  | "model.layers.80.mlp.experts.85.down\_proj", | 
|  | "model.layers.80.mlp.experts.86.down\_proj", | 
|  | "model.layers.80.mlp.experts.87.down\_proj", | 
|  | "model.layers.80.mlp.experts.88.down\_proj", | 
|  | "model.layers.80.mlp.experts.89.down\_proj", | 
|  | "model.layers.80.mlp.experts.9.down\_proj", | 
|  | "model.layers.80.mlp.experts.90.down\_proj", | 
|  | "model.layers.80.mlp.experts.91.down\_proj", | 
|  | "model.layers.80.mlp.experts.92.down\_proj", | 
|  | "model.layers.80.mlp.experts.93.down\_proj", | 
|  | "model.layers.80.mlp.experts.94.down\_proj", | 
|  | "model.layers.80.mlp.experts.95.down\_proj", | 
|  | "model.layers.80.mlp.experts.96.down\_proj", | 
|  | "model.layers.80.mlp.experts.97.down\_proj", | 
|  | "model.layers.80.mlp.experts.98.down\_proj", | 
|  | "model.layers.80.mlp.experts.99.down\_proj" | 
|  | \], | 
|  | "kv\_cache\_scheme": null, | 
|  | "quant\_method": "compressed-tensors", | 
|  | "quantization\_status": "compressed", | 
|  | "sparsity\_config": {}, | 
|  | "transform\_config": {}, | 
|  | "version": "0.13.0" | 
|  | }, | 
|  | "rms\_norm\_eps": 1e-06, | 
|  | "rope\_interleave": true, | 
|  | "rope\_scaling": null, | 
|  | "rope\_theta": 6000000, | 
|  | "rotary\_dim": 64, | 
|  | "routed\_scaling\_factor": 2.5, | 
|  | "router\_dtype": "fp32", | 
|  | "score\_function": "sigmoid", | 
|  | "scoring\_func": "sigmoid", | 
|  | "seq\_aux": true, | 
|  | "tie\_word\_embeddings": false, | 
|  | "topk\_group": 4, | 
|  | "topk\_method": "noaux\_tc", | 
|  | "torch\_dtype": "bfloat16", | 
|  | "transformers\_version": "4.45.0", | 
|  | "use\_bias": false, | 
|  | "use\_cache": true, | 
|  | "use\_qk\_norm": true, | 
|  | "use\_qkv\_bias": false, | 
|  | "v\_head\_dim": 128, | 
|  | "vocab\_size": 157184 | 
|  | } |
