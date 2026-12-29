---
source_url: https://huggingface.co/Soofi-Project/Soofi-S-Base#license-terms-of-use
ingested: 2026-12-28
kind: web-capture
title: "Soofi-Project/Soofi-S-Base"
sha256: cdd350925a78b7980ad4af5369831e24eef617b859e6b6856f4e2050b921ba96
---
[19 items • Updated  •  69](https://huggingface.co/collections/Soofi-Project/soofi-s-beta-models)

### Run this model with HF Jobs

Run `Soofi-Project/Soofi-S-Base` on Hugging Face's managed compute, monitor its progress, and retrieve the results when it's done.

Paste one of these prompts into your coding agent:

#### Fine-tune on my dataset

Use HF Jobs and TRL to fine-tune https://huggingface.co/Soofi-Project/Soofi-S-Base. Ask me which dataset to train on, then push the fine-tuned model to a new private model repo. Run \`hf jobs --help\` first to learn the CLI.

#### Run batch inference

Use HF Jobs to run batch inference with https://huggingface.co/Soofi-Project/Soofi-S-Base on the inputs in a mounted HF Bucket. Ask me which Bucket to use, then write the outputs back to it and keep each input ID. Run \`hf jobs --help\` first to learn the CLI.

#### Evaluate on a benchmark

Use HF Jobs to evaluate https://huggingface.co/Soofi-Project/Soofi-S-Base. Ask me which benchmark to run, then save the scores and the per-example results to a new private dataset repo. Run \`hf jobs --help\` first to learn the CLI.

#### Quantize for lower memory use

Use HF Jobs to create a 4-bit version of https://huggingface.co/Soofi-Project/Soofi-S-Base. Push it to a new private model repo, then reload it from there and report its memory footprint. Run \`hf jobs --help\` first to learn the CLI.

**Configuration Parsing
			Warning:**Invalid JSON for config file config.json

# 
		
	
	
		⚠️ Closed Beta Release Disclaimer

> **This model is a beta preview and a research artifact. It is not an open release.**

This checkpoint is an intermediate result, currently in a closed beta with already selected partners to work on an improved version. It is under development and subject to change based on partner feedback. Outputs, weights, and behavior may differ between checkpoints.

The final model will be released **openly under a permissive license, without gated access**. We will share access details as soon as it is ready.

# 
		
	
	
		Soofi-S-30B-A3B Overview

## 
		
	
	
		Description

**Soofi-S-30B-A3B** is a pre-trained base model that generates free-form text continuations for a given prompt.
It was developed by the SOOFI consortium — German research institutions and companies including Fraunhofer IAIS,
Fraunhofer IIS, DFKI, TU Darmstadt, Universität Würzburg, Berliner Hochschule für Technik, L3S Research Center,
Lamarr, hessian.AI, ellamind, and Merantix Momentum — coordinated by the KI Bundesverband and funded by the
German Federal Ministry for Economic Affairs and Energy (BMWE). SOOFI (Sovereign Open Source Foundation Models)
is designed to provide a secure, European open-source alternative to US and Chinese AI models for industrial use,
featuring strong reasoning and AI agent capabilities.

Soofi S is a German–English bilingual model (rather than a broadly multilingual one) and was trained end-to-end on the Industrial AI Cloud operated by Deutsche Telekom in Munich. Among the models compared in the pretraining report, it achieves the best English and German code aggregates among 16 open base models, is the strongest fully open model on English and German aggregate benchmarks (ahead of Olmo 3 32B and Apertus 70B), and outperforms every European sovereign baseline in that comparison. Its hybrid Mamba-2/MoE design keeps the per-sequence cache near-constant as context grows: measured aggregate decode throughput stays essentially flat from 4K to 256K context (\~4.8k TPS on a single B200 GPU at 40K context, batch 32), where full-attention dense models degrade.

As a base model, Soofi-S-30B-A3B has **not** been instruction-tuned, aligned,
or safety-tuned. It is intended as a foundation for further post-training
(e.g. SFT, preference tuning, domain adaptation) and for research — not for
direct deployment as an end-user assistant.

For general assistant and instruction-following tasks, see the post-trained
variant
[Soofi-S-Instruct-Preview](https://huggingface.co/Soofi-Project/Soofi-S-Instruct-Preview).
For explicit chain-of-thought reasoning, see the thinking variants
[Soofi-S-Isar-Preview](https://huggingface.co/Soofi-Project/Soofi-S-Isar-Preview)
and [Soofi-S-Rhine-Preview](https://huggingface.co/Soofi-Project/Soofi-S-Rhine-Preview).

This model is for research and development only (Preview).

## 
		
	
	
		License/Terms of Use

Will be released under a permissive license.

### 
		
	
	
		Deployment Geography

Global (open release on the Hugging Face Hub). Development and training infrastructure are located in Europe (see Computational Load).

### 
		
	
	
		Use Case

Enterprise developers and researchers seeking a sovereign, European open-source base LLM as a starting point for fine-tuning, continued pre-training, domain adaptation, and LLM research (e.g. building custom assistant or agent models). English and German are the primary (and deliberately targeted) languages.

### 
		
	
	
		Release Date

Hugging Face Hub — Preview at
[https://huggingface.co/Soofi-Project/Soofi-S-30B-A3B](https://huggingface.co/Soofi-Project/Soofi-S-30B-A3B).

## 
		
	
	
		Reference(s)

- Project: [https://soofi.info](https://soofi.info)
- Technical report: [Technical Report](https://arxiv.org/abs/2607.09424)
- Training code: [https://github.com/soofi-project/Soofi-Pretraining](https://github.com/soofi-project/Soofi-Pretraining)
- Evaluation code: [https://github.com/ellamind/base-eval](https://github.com/ellamind/base-eval), [https://github.com/ellamind/eval-hive](https://github.com/ellamind/eval-hive)
- Weights & Biases training dashboard: [https://api.wandb.ai/links/soofi-exchange/j11vi7rg](https://api.wandb.ai/links/soofi-exchange/j11vi7rg)
- Related models: see the *Related models* section below.

## 
		
	
	
		Model Architecture

**Architecture Type:** Hybrid Mamba-2 / Transformer Mixture-of-Experts (MoE) — state-space (SSM),
sparse MoE, and Grouped-Query Attention (GQA) layers. 

**Network Architecture:** Nemotron 3 Nano reference architecture, adopted without modification —
52 layers interleaving 23 Mamba-2 sequence-mixing layers, 23 granular MoE layers, and 6 GQA attention
layers; 128 routed experts + 2 shared experts per MoE layer; 6 experts activated per token (learned MLP
router with sigmoid gating); model dimension 2688; only the 6 GQA layers maintain a KV cache (2 KV heads
each, \~6 KB per token per sequence); no positional embeddings; RMSNorm; untied embeddings.

**This model was trained from scratch** (no base-model initialization); the architecture follows the
openly published Nemotron 3 Nano reference design. 

**Number of model parameters:** ~~3.16×10^10 total (31.6B), with \~3.2B active
parameters per token during inference (~~3.6B including embeddings).

## 
		
	
	
		Computational Load

**Cumulative Compute:** \~253,000 NVIDIA B200 GPU-hours across the stable, annealing, and long-context
stages, using up to 512 B200 GPUs (64 DGX B200 nodes; intra-node NVLink/NVSwitch, inter-node NVIDIA
Quantum-2 NDR InfiniBand). Training run: 24 March 2026 – 13 May 2026. 

**Estimated Energy and Emissions for Model Training:** TODO (emissions figure). Training infrastructure
is hosted entirely in Europe on the Industrial AI Cloud operated by Deutsche Telekom in Munich (in operation
since February 2026), ensuring data sovereignty. The Munich facility is powered entirely by renewable
energy, designed for high energy efficiency, cooled with water from the Eisbach canal, and integrated
with a waste-heat-reuse concept feeding the surrounding Tucherpark district.

## 
		
	
	
		Input

**Input Type(s):** Text 

**Input Format(s):** String 

**Input Parameters:** One-Dimensional (1D) 

**Other Properties Related to Input:** Plain-text prompts (completion-style).
As a base model, it uses no chat template and expects no system prompt. Context
length: up to 1M tokens (1,048,576), extended in the dedicated long-context training phase.

## 
		
	
	
		Output

**Output Type(s):** Text 

**Output Format(s):** String 

**Output Parameters:** One-Dimensional (1D) 

**Other Properties Related to Output:** Raw text continuation of the input
prompt (next-token prediction). No explicit reasoning trace, no chat or
tool-calling format, and no alignment for helpfulness or safety.

## 
		
	
	
		Software Integration

**Runtime Engine(s):**

- Hugging Face `transformers` (`trust_remote_code=True`)
- vLLM — the Nemotron 3 Nano reference architecture is integrated into major open inference/serving
stacks; vLLM was used for the report's serving-efficiency measurements 

The integration of foundation and fine-tuned models into AI systems requires additional testing using use-case-specific data to ensure safe and effective deployment.

## 
		
	
	
		Model Version(s)

- **Soofi-S-30B-A3B** — bf16 safetensors, unquantized (this repo). Main evaluation checkpoint: `iter_1056000` (final checkpoint of the constant-annealing stage), which also initializes the
long-context extension.
- Post-trained variants: Instruct and thinking models (see *Related models*).

## 
		
	
	
		Installation & Usage

SOOFI-S ships with custom modeling code. You must load it using `trust_remote_code=True` with `transformers`.

```python
from transformers import AutoModelForCausalLM, AutoTokenizer
model_id = "Soofi-Project/Soofi-S-30B-A3B"
tok = AutoTokenizer.from_pretrained(model_id, trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained(
    model_id, trust_remote_code=True, torch_dtype="auto", device_map="auto"
)
# Base model: plain text completion — no chat template, no system prompt.
prompt = "AI sovereignty is the idea that"
inputs = tok(prompt, return_tensors="pt").to(model.device)
out = model.generate(**inputs, max_new_tokens=128)  # sampling defaults come from generation_config.json
print(tok.decode(out[0][inputs["input_ids"].shape[-1]:], skip_special_tokens=True))
```
# 
		
	
	
		Training, Testing, and Evaluation Datasets

### 
		
	
	
		Dataset Overview

- **Total Size:** \~2.5×10^13 tokens (25 trillion).
- **Languages:** English, German (primary); French, Italian, Spanish (limited).
English acts as the pivot language.
- **Knowledge Cutoff:** End of 2025.
- **Training Start:** April 2026.

# 
		
	
	
		Training, Testing, and Evaluation Datasets

### 
		
	
	
		Dataset Overview

- **Total Size:** ~~2.67×10^13 tokens consumed (~~26.68T, exactly counted from the optimizer schedule),
drawn from a constructed pool of \~29.5T effective tokens.
- **Languages:** English and German (primary design targets). German is deliberately up-weighted:
7.2% of the Phase 1 mixture and 15.3% of the Phase 2 annealing mixture — more than triple the \~5%
multilingual share of the reference recipe. Scarce native German is extended with machine-translated
and synthetic German derived from high-quality English sources; only small multilingual SFT subsets
cover other languages.
- **Knowledge Cutoff:** End of 2025.
- **Training Run:** 24 March 2026 – 13 May 2026.
- **Curriculum:** Three phases aligned with a Warmup–Stable–Decay (WSD) learning-rate schedule
(AdamW, bf16, peak LR 1e-3, Megatron-Bridge): Phase 1 diverse pretraining (~~20T tokens consumed),
Phase 2 high-quality annealing (~~6.58T), Phase 3 long-context extension to 1M tokens (~~0.10T).
A final annealing stage (~~0.30T) was run but its checkpoints were discarded (no clear benchmark gain).

## 
		
	
	
		Training Dataset

**Link:** Full per-source composition (source identifiers, raw token counts, epoch multipliers, effective
token counts, including sources evaluated but excluded) is released with the pretraining report;
reproducible construction scripts at [https://github.com/soofi-project/Soofi-Pretraining](https://github.com/soofi-project/Soofi-Pretraining). 

**Data Modality:** Text. 

**Text Training Data Size:** More than 10 Trillion Tokens (\~26.68T consumed across three phases). 

**Data Collection Method by dataset:** Hybrid — automated web crawls (Nemotron-CC v1.0/v2.0/v2.1, HPLT v3/v4,
ClimbMix), curated open corpora (Dolma 3, FinePDFs/FinePDFs-Edu/FineWiki, German Commons, SwallowCode,
UltraData-Math, Nemotron code/math/specialized/SFT collections), synthetic and machine-translated data
(MultiSynt/MT, KletterMix, PleIAs/Synth, translated reasoning corpora), and one commercially licensed corpus
(Genios: 916 German newspaper/trade-press sources, 193M articles, 2010–2025). 

**Labeling Method by dataset:** Hybrid — model-based quality classification (Nemotron-CC quality tiers;
JQL and Propella educational-quality scores for German HPLT), plus source dataset-card metadata. 

**Properties:** Model weights trained entirely from scratch. \~99% of the mixture is publicly obtainable
and can be independently reconstructed where source licenses permit; the commercially licensed Genios
corpus (1.3% of Phase 1 effective tokens) is documented via aggregate statistics and exact mixture
accounting rather than redistributed. High-quality and synthetic tiers are up-sampled via epoch
multipliers; medium-quality web pools were enumerated but excluded (zero epochs).

## 
		
	
	
		Ethical Considerations

The SOOFI consortium believes Trustworthy AI is a shared responsibility and has established policies and practices to enable development for a wide array of AI applications. When downloaded or used, developers should work with their internal model team to ensure this model meets requirements for the relevant industry and use case and addresses unforeseen product misuse. Note that Soofi-S-30B-A3B is an unaligned base model: it has undergone no instruction tuning or safety alignment, and downstream developers are responsible for appropriate post-training, evaluation, and guardrails before any deployment.

For more detailed information, see the Model Card++ subcards below. Please report
model quality, risk, security vulnerabilities, or concerns to
[contact@soofi.info](mailto:contact@soofi.info).

### 
		
	
	
		Explainability Subcard

| Field | Response | 
|---|---|
| Intended Task/Domain | Text completion; foundation (base) model for downstream fine-tuning and research | 
| Model Type | Hybrid Mixture-of-Experts (MoE) autoregressive language model | 
| Intended Users | Enterprise developers and researchers (fine-tuning and research, not end users) | 
| Output | Text (String) | 
| Describe how the model works | Generates text autoregressively; a router activates 6 of 128 experts per token across hybrid Mamba-2/MoE and attention layers | 
| Technical Limitations | Preview checkpoint; unaligned base model — raw completions may be unhelpful, repetitive, or unsafe without post-training; non-primary languages (FR/IT/ES) are limited; may produce inaccurate or outdated content (knowledge cutoff end of 2025) | 
| Verified to have met prescribed quality standards | TODO | 
| Performance Metrics | TODO (see Evaluation Dataset) | 
| Potential Known Risks and Mitigation | May generate incorrect, biased, or unsafe content; as an unaligned base model, apply post-training, use-case-specific testing, and guardrails before deployment | 
| Terms of Use/Licensing | Other (see License/Terms of Use) | 

## 
		
	
	
		Related models

- Instruction-tuned variant: [Soofi-Project/Soofi-S-Instruct-Preview](https://huggingface.co/Soofi-Project/Soofi-S-Instruct-Preview)
- Reasoning variants: [Soofi-Project/Soofi-S-Isar-Preview](https://huggingface.co/Soofi-Project/Soofi-S-Isar-Preview) and [Soofi-Project/Soofi-S-Rhine-Preview](https://huggingface.co/Soofi-Project/Soofi-S-Rhine-Preview)
- Quantized derivatives of the Instruct variant: [Soofi-Project/Soofi-S-Instruct-Preview-GGUF](https://huggingface.co/Soofi-Project/Soofi-S-Instruct-Preview-GGUF), [Soofi-Project/Soofi-S-Instruct-Preview-FP8](https://huggingface.co/Soofi-Project/Soofi-S-Instruct-Preview-FP8)

## 
		
	
	
		Citation

```bibtex
@techreport{soofi_s_pretraining_2026,
  title       = {A Sovereign, Open-Source Foundation Model for German and English:
                 Soofi S Pretraining Report v1.0},
  author      = {{The Soofi-Team}},
  institution = {SOOFI Consortium},
  year        = {2026}
}
```
## 
		
	
	
		Acknowledgments

Funded by the German Federal Ministry for Economic Affairs and Energy (BMWE) in the context of IPCEI-CIS and 8ra through "Soofi: Souveräne KI für Europa" (grant number 13IPC040A-J), with support from the hessian.AI Service Center (BMFTR, grant no. 16IS22091) and the hessian.AI Innovation Lab (Hessian Ministry for Digital Strategy and Innovation, grant no. SDIW04/0013/003).

- Downloads last month
  41
