---
source_url: https://huggingface.co/QuantFactory/NuminaMath-7B-CoT-GGUF
ingested: 2026-12-28
kind: web-capture
title: "QuantFactory/NuminaMath-7B-CoT-GGUF"
sha256: b4a2a8b7226b4587288ce3ac396b1b4498cdea5542d5a45c2e8794f323d429ae
---
# 
		
	
	
		QuantFactory/NuminaMath-7B-CoT-GGUF

This is quantized version of [AI-MO/NuminaMath-7B-CoT](https://huggingface.co/AI-MO/NuminaMath-7B-CoT) created using llama.cpp

# 
		
	
	
		Original Model Card

# 
		
	
	
		Model Card for NuminaMath 7B CoT

NuminaMath is a series of language models that are trained with two stages of supervised fine-tuning to solve math problems using chain of thought (CoT) and tool-integrated reasoning (TIR):

- **Stage 1:** fine-tune the base model on a large, diverse dataset of natural language math problems and solutions, where each solution is templated with Chain of Thought (CoT) to facilitate reasoning.
- **Stage 2:** fine-tune the model from Stage 1 on a synthetic dataset of tool-integrated reasoning, where each math problem is decomposed into a sequence of rationales, Python programs, and their outputs.

NuminaMath 7B CoT is the model from Stage 1 and was fine-tuned on [AI-MO/NuminaMath-CoT](https://huggingface.co/datasets/AI-MO/NuminaMath-CoT), a large-scale dataset of 860k+ math competition problem-solution pairs.

## 
		
	
	
		Model description

- **Model type:** A 7B parameter math LLM fine-tuned on a dataset with 860k+ math problem-solution pairs.
- **Language(s) (NLP):** Primarily English
- **License:** Apache 2.0
- **Finetuned from model:** [deepseek-ai/deepseek-math-7b-base](https://huggingface.co/deepseek-ai/deepseek-math-7b-base)

### 
		
	
	
		Model Sources

## 
		
	
	
		Intended uses & limitations

Here's how you can run the model using the `pipeline()` function from 🤗 Transformers:

```python
import torch
from transformers import pipeline
pipe = pipeline("text-generation", model="AI-MO/NuminaMath-7B-TIR", torch_dtype=torch.bfloat16, device_map="auto")
messages = [
    {"role": "user", "content": "For how many values of the constant $k$ will the polynomial $x^{2}+kx+36$ have two distinct integer roots?"},
]
prompt = pipe.tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
gen_config = {
    "max_new_tokens": 1024,
    "do_sample": False,
    "tokenizer": pipe.tokenizer,
}
outputs = pipe(prompt, **gen_config)
text = outputs[0]["generated_text"]
print(text)
```
## 
		
	
	
		Bias, Risks, and Limitations

NuminaMath 7B CoT was created to solve problems in the narrow domain of competition-level mathematics. As a result, the model should not be used for general chat applications. With greedy decoding, we find the model is capable of solving problems at the level of [AMC 12](https://artofproblemsolving.com/wiki/index.php/2023_AMC_12A_Problems), but often struggles generate a valid solution on harder problems at the AIME and Math Olympiad level. The model also struggles to solve geometry problems, likely due to it's limited capacity and lack of other modalities like vision.

## 
		
	
	
		Training procedure

### 
		
	
	
		Training hyperparameters

The following hyperparameters were used during training:

- learning\_rate: 2e-05
- train\_batch\_size: 4
- eval\_batch\_size: 8
- seed: 42
- distributed\_type: multi-GPU
- num\_devices: 8
- total\_train\_batch\_size: 32
- total\_eval\_batch\_size: 64
- optimizer: Adam with betas=(0.9,0.999) and epsilon=1e-08
- lr\_scheduler\_type: cosine
- lr\_scheduler\_warmup\_ratio: 0.1
- num\_epochs: 4.0

### 
		
	
	
		Framework versions

- Transformers 4.40.1
- Pytorch 2.3.1
- Datasets 2.18.0
- Tokenizers 0.19.1

## 
		
	
	
		Citation

If you find NuminaMath 7B TIR is useful in your work, please cite it with:

```
@misc{numina_math_7b,
  author = {Edward Beeching and Shengyi Costa Huang and Albert Jiang and Jia Li and Benjamin Lipkin and Zihan Qina and Kashif Rasul and Ziju Shen and Roman Soletskyi and Lewis Tunstall},
  title = {NuminaMath 7B CoT},
  year = {2024},
  publisher = {Numina & Hugging Face},
  journal = {Hugging Face repository},
  howpublished = {\url{https://huggingface.co/AI-MO/NuminaMath-7B-CoT}}
}
```
## 
		
	
	
		Training procedure

### 
		
	
	
		Training hyperparameters

The following hyperparameters were used during training:

- learning\_rate: 2e-05
- train\_batch\_size: 4
- eval\_batch\_size: 8
- seed: 42
- distributed\_type: multi-GPU
- num\_devices: 8
- total\_train\_batch\_size: 32
- total\_eval\_batch\_size: 64
- optimizer: Adam with betas=(0.9,0.999) and epsilon=1e-08
- lr\_scheduler\_type: cosine
- lr\_scheduler\_warmup\_ratio: 0.1
- num\_epochs: 3.0

### 
		
	
	
		Framework versions

- Transformers 4.42.3
- Pytorch 2.3.0+cu121
- Datasets 2.18.0
- Tokenizers 0.19.1

- Downloads last month
  1,781

[Log In](https://huggingface.co/login)to add your hardware

2-bit

3-bit

4-bit

5-bit

6-bit

8-bit

[NEW](https://huggingface.co/docs/inference-providers)

[🙋 Ask for provider support](<https://huggingface.co/spaces/huggingface/InferenceSupport/discussions/new?title=QuantFactory/NuminaMath-7B-CoT-GGUF&description=React%20to%20this%20comment%20with%20an%20emoji%20to%20vote%20for%20%5BQuantFactory%2FNuminaMath-7B-CoT-GGUF%5D(%2FQuantFactory%2FNuminaMath-7B-CoT-GGUF)%20to%20be%20supported%20by%20Inference%20Providers.%0A%0A(optional)%20Which%20providers%20are%20you%20interested%20in%3F%20(Novita%2C%20Hyperbolic%2C%20Together%E2%80%A6)%0A>)

## Model tree for QuantFactory/NuminaMath-7B-CoT-GGUF 

Base model

[deepseek-ai/deepseek-math-7b-base](https://huggingface.co/deepseek-ai/deepseek-math-7b-base)
