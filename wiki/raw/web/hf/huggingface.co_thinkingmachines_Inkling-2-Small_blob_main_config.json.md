---
source_url: https://huggingface.co/thinkingmachines/Inkling-2-Small/blob/main/config.json
ingested: 2026-12-28
kind: web-capture
title: "config.json · thinkingmachines/Inkling-2-Small at main"
sha256: a1e931860dd6511b6b47b0e9498ac28b65cbf3b6abc5a88e6cea1c65541ca440
---
### Run this model with HF Jobs

Run `thinkingmachines/Inkling-2-Small` on Hugging Face's managed compute, monitor its progress, and retrieve the results when it's done.

Paste one of these prompts into your coding agent:

#### Fine-tune on my dataset

Use HF Jobs and TRL to fine-tune https://huggingface.co/thinkingmachines/Inkling-2-Small. Ask me which dataset to train on, then push the fine-tuned model to a new model repo. Run \`hf jobs --help\` first to learn the CLI.

#### Run batch inference

Use HF Jobs to run batch inference with https://huggingface.co/thinkingmachines/Inkling-2-Small on the inputs in a mounted HF Bucket. Ask me which Bucket to use, then write the outputs back to it and keep each input ID. Run \`hf jobs --help\` first to learn the CLI.

#### Evaluate on a benchmark

Use HF Jobs to evaluate https://huggingface.co/thinkingmachines/Inkling-2-Small. Ask me which benchmark to run, then save the scores and the per-example results to a new dataset repo. Run \`hf jobs --help\` first to learn the CLI.

#### Quantize for lower memory use

Use HF Jobs to create a 4-bit version of https://huggingface.co/thinkingmachines/Inkling-2-Small. Push it to a new model repo, then reload it from there and report its memory footprint. Run \`hf jobs --help\` first to learn the CLI.

|  | { | 
|  | "architectures": \[ | 
|  | "Inkling2ForConditionalGeneration" | 
|  | \], | 
|  | "model\_type": "inkling2", | 
|  | "eos\_token\_id": 200006, | 
|  | "text\_config": { | 
|  | "model\_max\_length": 1048576, | 
|  | "torch\_dtype": "bfloat16", | 
|  | "hidden\_size": 4608, | 
|  | "num\_hidden\_layers": 48, | 
|  | "vocab\_size": 201024, | 
|  | "num\_attention\_heads": 48, | 
|  | "num\_key\_value\_heads": 8, | 
|  | "head\_dim": 128, | 
|  | "d\_rel": 16, | 
|  | "rel\_extent": 1024, | 
|  | "q\_bias": false, | 
|  | "o\_bias": false, | 
|  | "log\_scaling\_n\_floor": 8192, | 
|  | "log\_scaling\_alpha": 0.1, | 
|  | "rms\_norm\_eps": 1e-06, | 
|  | "pre\_norm\_pre\_affine": false, | 
|  | "final\_norm\_pre\_affine": false, | 
|  | "use\_value\_norm\_no\_gamma": true, | 
|  | "qk\_l2\_clip\_threshold": 22.627416997969522, | 
|  | "rel\_l2\_clip\_threshold": 8.0, | 
|  | "local\_layer\_ids": \[ | 
|  | 0, | 
|  | 1, | 
|  | 2, | 
|  | 3, | 
|  | 4, | 
|  | 6, | 
|  | 7, | 
|  | 8, | 
|  | 9, | 
|  | 10, | 
|  | 12, | 
|  | 13, | 
|  | 14, | 
|  | 15, | 
|  | 16, | 
|  | 18, | 
|  | 19, | 
|  | 20, | 
|  | 21, | 
|  | 22, | 
|  | 24, | 
|  | 25, | 
|  | 26, | 
|  | 27, | 
|  | 28, | 
|  | 30, | 
|  | 31, | 
|  | 32, | 
|  | 33, | 
|  | 34, | 
|  | 36, | 
|  | 37, | 
|  | 38, | 
|  | 39, | 
|  | 40, | 
|  | 42, | 
|  | 43, | 
|  | 44, | 
|  | 45, | 
|  | 46 | 
|  | \], | 
|  | "sconv\_kernel\_size": 4, | 
|  | "unpadded\_vocab\_size": 200058, | 
|  | "final\_logit\_softcapping": 30.0, | 
|  | "swa\_head\_dim": 128, | 
|  | "swa\_num\_attention\_heads": 48, | 
|  | "swa\_num\_key\_value\_heads": 8, | 
|  | "sliding\_window\_size": 1024, | 
|  | "n\_layers\_per\_attn\_res\_block": 6, | 
|  | "attn\_res\_normalize\_values": true, | 
|  | "n\_routed\_experts": 384, | 
|  | "num\_experts\_per\_tok": 8, | 
|  | "n\_shared\_experts": 0, | 
|  | "intermediate\_size": 2304, | 
|  | "mlp\_gate\_softcap": 4.0, | 
|  | "mlp\_up\_softcap": 25.0, | 
|  | "route\_scale": 8.0, | 
|  | "use\_gate\_bias": true | 
|  | }, | 
|  | "vision\_config": { | 
|  | "temporal\_patch\_size": 2, | 
|  | "native\_patch\_size": 20, | 
|  | "adapter\_merge\_size": 2, | 
|  | "projection\_hidden\_dim": 4096, | 
|  | "projector\_bias": false, | 
|  | "hidden\_size": 1024, | 
|  | "num\_hidden\_layers": 23, | 
|  | "num\_attention\_heads": 16, | 
|  | "mlp\_ratio": 4.0, | 
|  | "posemb\_grid\_size": 32, | 
|  | "layer\_norm\_eps": 1e-05 | 
|  | }, | 
|  | "mtp\_config": { | 
|  | "hidden\_size": 4608, | 
|  | "num\_hidden\_layers": 5, | 
|  | "num\_attention\_heads": 48, | 
|  | "num\_key\_value\_heads": 8, | 
|  | "head\_dim": 128, | 
|  | "intermediate\_size": 18432, | 
|  | "max\_position\_embeddings": 1048576, | 
|  | "torch\_dtype": "bfloat16", | 
|  | "q\_bias": false, | 
|  | "o\_bias": false, | 
|  | "rms\_norm\_eps": 1e-06, | 
|  | "rope\_theta": 1000000.0, | 
|  | "local\_layer\_ids": \[ | 
|  | 0, | 
|  | 1, | 
|  | 3, | 
|  | 4 | 
|  | \], | 
|  | "sliding\_window\_size": 1024, | 
|  | "block\_size": 8, | 
|  | "markov\_rank": 256, | 
|  | "markov\_head\_type": "rnn\_hidden", | 
|  | "target\_layer\_ids": \[ | 
|  | 5, | 
|  | 11, | 
|  | 17, | 
|  | 23, | 
|  | 29, | 
|  | 35, | 
|  | 41, | 
|  | 48 | 
|  | \] | 
|  | }, | 
|  | "quantization\_config": { | 
|  | "quant\_method": "modelopt", | 
|  | "quant\_algo": "NVFP4" | 
|  | } | 
|  | } |
