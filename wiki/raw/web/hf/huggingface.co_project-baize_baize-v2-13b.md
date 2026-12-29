---
source_url: https://huggingface.co/project-baize/baize-v2-13b
ingested: 2026-12-28
kind: web-capture
title: "project-baize/baize-v2-13b"
sha256: fc4693807c5c33236e182c0f4112aeb1957e43529e93b1bd6ba732b230dbf045
---
[Paper • 2304.01196 • Published](https://huggingface.co/papers/2304.01196)   

### Run this model with HF Jobs

Run `project-baize/baize-v2-13b` on Hugging Face's managed compute, monitor its progress, and retrieve the results when it's done.

Paste one of these prompts into your coding agent:

#### Fine-tune on my dataset

Use HF Jobs and TRL to fine-tune https://huggingface.co/project-baize/baize-v2-13b. Ask me which dataset to train on, then push the fine-tuned model to a new model repo. Run \`hf jobs --help\` first to learn the CLI.

#### Run batch inference

Use HF Jobs to run batch inference with https://huggingface.co/project-baize/baize-v2-13b on the inputs in a mounted HF Bucket. Ask me which Bucket to use, then write the outputs back to it and keep each input ID. Run \`hf jobs --help\` first to learn the CLI.

#### Evaluate on a benchmark

Use HF Jobs to evaluate https://huggingface.co/project-baize/baize-v2-13b. Ask me which benchmark to run, then save the scores and the per-example results to a new dataset repo. Run \`hf jobs --help\` first to learn the CLI.

#### Quantize for lower memory use

Use HF Jobs to create a 4-bit version of https://huggingface.co/project-baize/baize-v2-13b. Push it to a new model repo, then reload it from there and report its memory footprint. Run \`hf jobs --help\` first to learn the CLI.


## 
		
	
	
		⚠️Warning

Using Baize checkpoints directly without the following format will not work.

```
The following is a conversation between a human and an AI assistant named Baize (named after a mythical creature in Chinese folklore). Baize is an open-source AI assistant developed by UCSD and Sun Yat-Sen University. The human and the AI assistant take turns chatting. Human statements start with [|Human|] and AI assistant statements start with [|AI|]. The AI assistant always provides responses in as much detail as possible, and in Markdown format. The AI assistant always declines to engage with topics, questions and instructions related to unethical, controversial, or sensitive issues. Complete the transcript in exactly that format.\n[|Human|]Hello!\n[|AI|]Hi!
```
`[|Human|]` and `[|AI|]` are required to mark the messages from the user and Baize. We recommend checking out our [GitHub](https://github.com/project-baize/baize) to find the best way to use Baize with our demo or Fastchat.

## 
		
	
	
		Demo

[https://huggingface.co/spaces/project-baize/chat-with-baize](https://huggingface.co/spaces/project-baize/chat-with-baize)

## 
		
	
	
		What's Baize?

Baize is an open-source chat model fine-tuned with [LoRA](https://github.com/microsoft/LoRA). This model is a **13B Baize-v2**, trained with supervised fine-tuning (SFT) and self-distillation with feedback (SDF). This checkpoint has been merged with LLaMA so it's ready for use.

## 
		
	
	
		Why it's called Baize?

Baize (白泽) is a mythical creature in Chinese folklore, who speaks human languages and knows everything. This is exactly what we expect from a chat model.

## 
		
	
	
		How to use it: local demo, API and SDK

- Downloads last month
  49
