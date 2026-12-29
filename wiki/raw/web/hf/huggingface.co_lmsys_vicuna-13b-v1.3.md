---
source_url: https://huggingface.co/lmsys/vicuna-13b-v1.3
ingested: 2026-12-28
kind: web-capture
title: "lmsys/vicuna-13b-v1.3"
sha256: 02915451a8f0c724645c1a1e7a660591e159362fbe492871e407c88968ec6479
---
[Paper • 2306.05685 • Published  •  44](https://huggingface.co/papers/2306.05685) 

### Run this model with HF Jobs

Run `lmsys/vicuna-13b-v1.3` on Hugging Face's managed compute, monitor its progress, and retrieve the results when it's done.

Paste one of these prompts into your coding agent:

#### Fine-tune on my dataset

Use HF Jobs and TRL to fine-tune https://huggingface.co/lmsys/vicuna-13b-v1.3. Ask me which dataset to train on, then push the fine-tuned model to a new model repo. Run \`hf jobs --help\` first to learn the CLI.

#### Run batch inference

Use HF Jobs to run batch inference with https://huggingface.co/lmsys/vicuna-13b-v1.3 on the inputs in a mounted HF Bucket. Ask me which Bucket to use, then write the outputs back to it and keep each input ID. Run \`hf jobs --help\` first to learn the CLI.

#### Evaluate on a benchmark

Use HF Jobs to evaluate https://huggingface.co/lmsys/vicuna-13b-v1.3. Ask me which benchmark to run, then save the scores and the per-example results to a new dataset repo. Run \`hf jobs --help\` first to learn the CLI.

#### Quantize for lower memory use

Use HF Jobs to create a 4-bit version of https://huggingface.co/lmsys/vicuna-13b-v1.3. Push it to a new model repo, then reload it from there and report its memory footprint. Run \`hf jobs --help\` first to learn the CLI.

**NOTE: New version available**

Please check out a newer version of the weights [here](https://github.com/lm-sys/FastChat/blob/main/docs/vicuna_weights_version.md).

# 
		
	
	
		Vicuna Model Card

## 
		
	
	
		Model Details

Vicuna is a chat assistant trained by fine-tuning LLaMA on user-shared conversations collected from ShareGPT.

- **Developed by:** [LMSYS](https://lmsys.org/)
- **Model type:** An auto-regressive language model based on the transformer architecture.
- **License:** Non-commercial license
- **Finetuned from model:** [LLaMA](https://arxiv.org/abs/2302.13971).

### 
		
	
	
		Model Sources

- **Repository:** [https://github.com/lm-sys/FastChat](https://github.com/lm-sys/FastChat)
- **Blog:** [https://lmsys.org/blog/2023-03-30-vicuna/](https://lmsys.org/blog/2023-03-30-vicuna/)
- **Paper:** [https://arxiv.org/abs/2306.05685](https://arxiv.org/abs/2306.05685)
- **Demo:** [https://chat.lmsys.org/](https://chat.lmsys.org/)

## 
		
	
	
		Uses

The primary use of Vicuna is research on large language models and chatbots. The primary intended users of the model are researchers and hobbyists in natural language processing, machine learning, and artificial intelligence.

## 
		
	
	
		How to Get Started with the Model

- Command line interface: [https://github.com/lm-sys/FastChat#vicuna-weights](https://github.com/lm-sys/FastChat#vicuna-weights).
- APIs (OpenAI API, Huggingface API): [https://github.com/lm-sys/FastChat/tree/main#api](https://github.com/lm-sys/FastChat/tree/main#api).

## 
		
	
	
		Training Details

Vicuna v1.3 is fine-tuned from LLaMA with supervised instruction fine-tuning.
The training data is around 125K conversations collected from ShareGPT.com.
See more details in the "Training Details of Vicuna Models" section in the appendix of this [paper](https://arxiv.org/pdf/2306.05685.pdf).

## 
		
	
	
		Evaluation

Vicuna is evaluated with standard benchmarks, human preference, and LLM-as-a-judge. See more details in this [paper](https://arxiv.org/pdf/2306.05685.pdf) and [leaderboard](https://huggingface.co/spaces/lmsys/chatbot-arena-leaderboard).

## 
		
	
	
		Difference between different versions of Vicuna

- Downloads last month
  1,682
