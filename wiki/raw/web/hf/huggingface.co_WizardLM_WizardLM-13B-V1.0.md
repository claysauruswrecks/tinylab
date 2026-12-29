---
source_url: https://huggingface.co/WizardLM/WizardLM-13B-V1.0
ingested: 2026-12-28
kind: web-capture
title: "WizardLMTeam/WizardLM-13B-V1.0"
sha256: f9955d008d45c6205bd22a70c6c15f0d8de0ff5ecf93d97af189566aae3c2a73
---
[Paper • 2308.09583 • Published  •  8](https://huggingface.co/papers/2308.09583) 

### Run this model with HF Jobs

Run `WizardLMTeam/WizardLM-13B-V1.0` on Hugging Face's managed compute, monitor its progress, and retrieve the results when it's done.

Paste one of these prompts into your coding agent:

#### Fine-tune on my dataset

Use HF Jobs and TRL to fine-tune https://huggingface.co/WizardLMTeam/WizardLM-13B-V1.0. Ask me which dataset to train on, then push the fine-tuned model to a new model repo. Run \`hf jobs --help\` first to learn the CLI.

#### Run batch inference

Use HF Jobs to run batch inference with https://huggingface.co/WizardLMTeam/WizardLM-13B-V1.0 on the inputs in a mounted HF Bucket. Ask me which Bucket to use, then write the outputs back to it and keep each input ID. Run \`hf jobs --help\` first to learn the CLI.

#### Evaluate on a benchmark

Use HF Jobs to evaluate https://huggingface.co/WizardLMTeam/WizardLM-13B-V1.0. Ask me which benchmark to run, then save the scores and the per-example results to a new dataset repo. Run \`hf jobs --help\` first to learn the CLI.

#### Quantize for lower memory use

Use HF Jobs to create a 4-bit version of https://huggingface.co/WizardLMTeam/WizardLM-13B-V1.0. Push it to a new model repo, then reload it from there and report its memory footprint. Run \`hf jobs --help\` first to learn the CLI.

**YAML Metadata
			Warning:**empty or missing yaml metadata in repo card

Check out the [documentation](https://huggingface.co/docs/hub/model-cards#model-card-metadata) for more information.

This is WizardLM-13B V1.0 diff weight.

Project Repo: [https://github.com/nlpxucan/WizardLM](https://github.com/nlpxucan/WizardLM)

NOTE: The **WizardLM-13B-1.0** and **Wizard-7B** use different prompt at the beginning of the conversation:

For **WizardLM-13B-1.0** , the Prompt should be as following:

```
A chat between a curious user and an artificial intelligence assistant. The assistant gives helpful, detailed, and polite answers to the user's questions. USER: hello, who are you? ASSISTANT:
```
For **WizardLM-7B** , the Prompt should be as following:

```
{instruction}\n\n### Response:
```
🤗 [HF Repo](https://huggingface.co/WizardLM) • 🐦 [Twitter](https://twitter.com/WizardLM_AI) • 📃 [\[WizardLM\]](https://arxiv.org/abs/2304.12244)  • 📃 [\[WizardCoder\]](https://arxiv.org/abs/2306.08568)   • 📃 [\[WizardMath\]](https://arxiv.org/abs/2308.09583)  


👋 Join our [Discord](https://discord.gg/VZjjHtWrKs)

| Model | Checkpoint | Paper | HumanEval | MBPP | Demo | License | 
|---|---|---|---|---|---|---|
| WizardCoder-Python-34B-V1.0 | 🤗 [HF Link](https://huggingface.co/WizardLM/WizardCoder-Python-34B-V1.0) | 📃 [\[WizardCoder\]](https://arxiv.org/abs/2306.08568) | 73.2 | 61.2 | [Demo](http://47.103.63.15:50085/) | [Llama2](https://ai.meta.com/resources/models-and-libraries/llama-downloads/) | 
| WizardCoder-15B-V1.0 | 🤗 [HF Link](https://huggingface.co/WizardLM/WizardCoder-15B-V1.0) | 📃 [\[WizardCoder\]](https://arxiv.org/abs/2306.08568) | 59.8 | 50.6 | -- | [OpenRAIL-M](https://huggingface.co/spaces/bigcode/bigcode-model-license-agreement) | 
| WizardCoder-Python-13B-V1.0 | 🤗 [HF Link](https://huggingface.co/WizardLM/WizardCoder-Python-13B-V1.0) | 📃 [\[WizardCoder\]](https://arxiv.org/abs/2306.08568) | 64.0 | 55.6 | -- | [Llama2](https://ai.meta.com/resources/models-and-libraries/llama-downloads/) | 
| WizardCoder-3B-V1.0 | 🤗 [HF Link](https://huggingface.co/WizardLM/WizardCoder-3B-V1.0) | 📃 [\[WizardCoder\]](https://arxiv.org/abs/2306.08568) | 34.8 | 37.4 | -- | [OpenRAIL-M](https://huggingface.co/spaces/bigcode/bigcode-model-license-agreement) | 
| WizardCoder-1B-V1.0 | 🤗 [HF Link](https://huggingface.co/WizardLM/WizardCoder-1B-V1.0) | 📃 [\[WizardCoder\]](https://arxiv.org/abs/2306.08568) | 23.8 | 28.6 | -- | [OpenRAIL-M](https://huggingface.co/spaces/bigcode/bigcode-model-license-agreement) | 

| Model | Checkpoint | Paper | GSM8k | MATH | Online Demo | License | 
|---|---|---|---|---|---|---|
| WizardMath-70B-V1.0 | 🤗 [HF Link](https://huggingface.co/WizardLM/WizardMath-70B-V1.0) | 📃 [\[WizardMath\]](https://arxiv.org/abs/2308.09583) | **81.6** | **22.7** | [Demo](http://47.103.63.15:50083/) | [Llama 2](https://ai.meta.com/resources/models-and-libraries/llama-downloads/)   | 
| WizardMath-13B-V1.0 | 🤗 [HF Link](https://huggingface.co/WizardLM/WizardMath-13B-V1.0) | 📃 [\[WizardMath\]](https://arxiv.org/abs/2308.09583) | **63.9** | **14.0** | [Demo](http://47.103.63.15:50082/) | [Llama 2](https://ai.meta.com/resources/models-and-libraries/llama-downloads/)  | 
| WizardMath-7B-V1.0 | 🤗 [HF Link](https://huggingface.co/WizardLM/WizardMath-7B-V1.0) | 📃 [\[WizardMath\]](https://arxiv.org/abs/2308.09583) | **54.9** | **10.7** | [Demo](http://47.103.63.15:50080/) | [Llama 2](https://ai.meta.com/resources/models-and-libraries/llama-downloads/)   | 

| <sup>Model</sup> | <sup>Checkpoint</sup> | <sup>Paper</sup> | <sup>MT-Bench</sup> | <sup>AlpacaEval</sup> | <sup>GSM8k</sup> | <sup>HumanEval</sup> | <sup>License</sup> | 
|---|---|---|---|---|---|---|---|
| <sup>**WizardLM-70B-V1.0**</sup> | <sup>🤗 [HF Link](https://huggingface.co/WizardLM/WizardLM-70B-V1.0)</sup>  | <sup>📃**Coming Soon**</sup> | <sup>**7.78**</sup> | <sup>**92.91%**</sup> | <sup>**77.6%**</sup> |    <sup>**50.6 pass@1**</sup> |  <sup>[Llama 2 License](https://ai.meta.com/resources/models-and-libraries/llama-downloads/)</sup>  | 
| <sup>WizardLM-13B-V1.2</sup> | <sup>🤗 [HF Link](https://huggingface.co/WizardLM/WizardLM-13B-V1.2)</sup>  |  | <sup>7.06</sup> | <sup>89.17%</sup> | <sup>55.3%</sup> | <sup>36.6  pass@1</sup> |  <sup>[Llama 2 License](https://ai.meta.com/resources/models-and-libraries/llama-downloads/)</sup>  | 
| <sup>WizardLM-13B-V1.1</sup> |  <sup>🤗 [HF Link](https://huggingface.co/WizardLM/WizardLM-13B-V1.1)</sup>  |  | <sup>6.76</sup> | <sup>86.32%</sup> |  | <sup>25.0  pass@1</sup> | <sup>Non-commercial</sup> | 
| <sup>WizardLM-30B-V1.0</sup> | <sup>🤗 [HF Link](https://huggingface.co/WizardLM/WizardLM-30B-V1.0)</sup> |  | <sup>7.01</sup> |  |  | <sup>37.8  pass@1</sup> | <sup>Non-commercial</sup> | 
| <sup>WizardLM-13B-V1.0</sup> | <sup>🤗 [HF Link](https://huggingface.co/WizardLM/WizardLM-13B-V1.0)</sup>  |  | <sup>6.35</sup> | <sup>75.31%</sup> |  |  <sup>24.0 pass@1</sup>  | <sup>Non-commercial</sup> | 
| <sup>WizardLM-7B-V1.0</sup>  | <sup>🤗 [HF Link](https://huggingface.co/WizardLM/WizardLM-7B-V1.0)</sup>  |  <sup>📃 [\[WizardLM\]](https://arxiv.org/abs/2304.12244)</sup>  |  |  |  | <sup>19.1 pass@1</sup>  |  <sup>Non-commercial</sup> | 

**Github Repo**: [https://github.com/nlpxucan/WizardLM/tree/main/WizardMath](https://github.com/nlpxucan/WizardLM/tree/main/WizardMath)

**Twitter**: [https://twitter.com/WizardLM\_AI/status/1689998428200112128](https://twitter.com/WizardLM_AI/status/1689998428200112128)

**Discord**: [https://discord.gg/VZjjHtWrKs](https://discord.gg/VZjjHtWrKs)

## 
		
	
	
		Inference WizardLM Demo Script

We provide the inference WizardLM demo code [here](https://github.com/nlpxucan/WizardLM/tree/main/demo).

- Downloads last month
  154
