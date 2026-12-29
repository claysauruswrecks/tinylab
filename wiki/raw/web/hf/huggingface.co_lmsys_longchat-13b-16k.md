---
source_url: https://huggingface.co/lmsys/longchat-13b-16k
ingested: 2026-12-28
kind: web-capture
title: "lmsys/longchat-13b-16k"
sha256: d0d30573a9f84b50e3df6fe13687a7afca5c6a9e74d2c4e01da00be68da8245a
---
### Run this model with HF Jobs

Run `lmsys/longchat-13b-16k` on Hugging Face's managed compute, monitor its progress, and retrieve the results when it's done.

Paste one of these prompts into your coding agent:

#### Fine-tune on my dataset

Use HF Jobs and TRL to fine-tune https://huggingface.co/lmsys/longchat-13b-16k. Ask me which dataset to train on, then push the fine-tuned model to a new model repo. Run \`hf jobs --help\` first to learn the CLI.

#### Run batch inference

Use HF Jobs to run batch inference with https://huggingface.co/lmsys/longchat-13b-16k on the inputs in a mounted HF Bucket. Ask me which Bucket to use, then write the outputs back to it and keep each input ID. Run \`hf jobs --help\` first to learn the CLI.

#### Evaluate on a benchmark

Use HF Jobs to evaluate https://huggingface.co/lmsys/longchat-13b-16k. Ask me which benchmark to run, then save the scores and the per-example results to a new dataset repo. Run \`hf jobs --help\` first to learn the CLI.

#### Quantize for lower memory use

Use HF Jobs to create a 4-bit version of https://huggingface.co/lmsys/longchat-13b-16k. Push it to a new model repo, then reload it from there and report its memory footprint. Run \`hf jobs --help\` first to learn the CLI.

# 
		
	
	
		longchat-13b-16k Model Card

## 
		
	
	
		Usage

Please use load\_model from FastChat or LongChat repo to load the model (or chatting API from FastChat). There is a monkey patch needed to use the model. Usage referece:

(LongChat) python3 eval.py --model-name-or-path lmsys/longchat-13b-16k --task topics

(FastChat) python3 -m fastchat.serve.cli --model-path lmsys/longchat-13b-16k

Under the hood, the monkey patch is added in:

## 
		
	
	
		Model details

**Model type:**
longchat-13b-16k is an open-source chatbot trained by fine-tuning llama-13b on user-shared conversations collected from ShareGPT, using the condensing rotary embedding technique reported in the [blog](https://lmsys.org/blog/2023-06-29-longchat).

**Model date:**
longchat-13b-16k was trained on June 2023.

**Organizations developing the model:**
The LongChat developers: Dacheng Li\*, Rulin Shao\*, Anze Xie, Ying Sheng, Lianmin Zheng, Ion Stoica, Xuezhe Ma, and Hao Zhang

**Paper or resources for more information:**
[https://github.com/DachengLi1/LongChat](https://github.com/DachengLi1/LongChat)

**Where to send questions or comments about the model:**
[https://github.com/DachengLi1/LongChat](https://github.com/DachengLi1/LongChat)

## 
		
	
	
		Intended use

**Primary intended uses:**
The primary use of longchat-13b-16k is for research purposes.

**Primary intended users:**
The primary intended users of the model are researchers in natural language processing, machine learning, and artificial intelligence.

## 
		
	
	
		Training dataset

18K conversations collected from ShareGPT.com.

## 
		
	
	
		Evaluation dataset

A preliminary evaluation of the model quality is conducted by our released [LongEval](https://github.com/DachengLi1/LongChat).

- Downloads last month
  1,859
