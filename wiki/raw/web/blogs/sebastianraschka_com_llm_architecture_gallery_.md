---
source_url: https://sebastianraschka.com/llm-architecture-gallery/
ingested: 2026-12-28
kind: web-capture
sha256: 710659cb748f9a1b04e8a99aec9e89087677039966b713195269598042f5914f
---
# LLM Architecture Gallery

152 models [Updated Dec 26, 2026](/llm-architecture-gallery/changelog/ "View changes")

Resources for Understanding LLM Architectures

For those of you who are new to LLM architectures, I put together a short reading list.

1.  [**Build a Large Language Model (From Scratch)**](/llms-from-scratch/)\
    If you are new to LLM architectures, I still recommend starting with GPT-2, which is the foundation that all other architectures are derived from. This book implements the core architecture and basic training algorithms to prep you before learning the other ones.
2.  [**The Big LLM Architecture Comparison**](https://magazine.sebastianraschka.com/p/the-big-llm-architecture-comparison)\
    Even today, I think you’d be very surprised how similar a lot of these LLMs are. For example, an “expert” in the mixture-of-experts (MoE) module in DeepSeek V3 is really just a feedforward network. Now you have a whole bunch of these, and you only use a few per token.
3.  [**A Visual Guide to Attention Variants in Modern LLMs**](https://magazine.sebastianraschka.com/p/visual-attention-variants)\
    The attention mechanism is only one small block in each of the transformer blocks of each LLM. However, it's one of the most defining architecture building blocks. This article covers the various design directions.
4.  [**My Workflow for Understanding LLM Architectures**](https://magazine.sebastianraschka.com/p/workflow-for-understanding-llms)\
    A few readers asked me how I come up with these drawings. Here, I cover my basic workflow.

For multimodal LLMs, I usually limit the diagram to the text decoder, but I also have an article on [multimodal approaches](https://magazine.sebastianraschka.com/p/understanding-multimodal-llms).

[ Implement a GPT Model From Scratch](https://github.com/rasbt/LLMs-from-scratch/tree/main/ch04)

[Compare models](/llm-architecture-gallery/compare/) [ Memory calculator](/llm-architecture-gallery/memory-calculator/) [Open-weight gap](/llm-architecture-gallery/open-weight-gap/) [ Report issues](https://github.com/rasbt/llm-architecture-gallery/issues/new)

[Download diagrams and model metadata](#support-project-heading)

## Model architectures

No models match these filters.

### Ling 3.3 Flash (560B)
 by InclusionAI 🇨🇳

Ling-3.3-flash accepts text, images, and video. The figure shows the text decoder, where every eighth layer uses compressed sparse attention (CSA).

[Fact sheet](/llm-architecture-gallery/models/ling-3-3-flash/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=ling-3-3-flash)

Show details

[config.json](https://huggingface.co/inclusionAI/Ling-3.3-flash/blob/main/config.json)

Scale
560B total, 25B active (4.5% active)

Context (tokens)
1,048,576

Vocabulary
157,184 (~157k)

License
MIT License

Model release date
2026-12-25

Decoder type
Sparse hybrid

Attention
7:1 Kimi Delta Attention and compressed sparse attention (gated MLA)

Layer mix
63 Kimi Delta Attention (KDA) + 9 compressed sparse attention (CSA)

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
10.6875 KiB (MLA latents, rotary keys, and pooled indexer keys) · Very low

Key detail
What gets compressed here? The indexer uses one key per four tokens to select up to 512 blocks. MLA still attends to the individual tokens in the selected blocks, plus the tokens seen so far in the current block.

Implementation note
The first 4 layers use dense feedforward networks. In each of the remaining 68 layers, the router selects 8 of 512 experts per token. One additional shared expert processes every token.  [Ling 3.3 Flash decoder](https://huggingface.co/inclusionAI/Ling-3.3-flash/blob/main/modeling_bailing_moe_v3_3.py#L1559)

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [Hybrid Attention](/llm-architecture-gallery/hybrid-attention/) [MLA](/llm-architecture-gallery/mla/) [Gated Attention](/llm-architecture-gallery/gated-attention/) [ShortConv](/llm-architecture-gallery/shortconv/) [MoE](/llm-architecture-gallery/moe/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings)

### Tencent Hy4.1-flash (220B-A12B)
 by Tencent 🇨🇳

Hy4.1 Flash uses the same 42-layer text decoder and vision encoder as Hy4-flash. For speculative decoding, Tencent replaced DFly2 with DFly2.1.

[Fact sheet](/llm-architecture-gallery/models/tencent-hy4-1-flash-220b-a12b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=tencent-hy4-1-flash-220b-a12b)

Show details

[config.json](https://huggingface.co/tencent/Hy4.1-flash/blob/main/config.json) [License](https://huggingface.co/tencent/Hy4.1-flash/blob/main/LICENSE)

Scale
220B total (155.5B backbone, 63.5B Engram, plus vision encoder and drafter), 11.3B active per text token (5.1% of total, 7.3% of backbone)

Context (tokens)
1,048,576

Vocabulary
120,832

License
Tencent Hy License 1.0

Model release date
2026-12-24

Decoder type
Sparse MoE

Attention
Gated MLA with 512-token sliding windows and IndexPool, a variant of DeepSeek Sparse Attention

Layer mix
2 sparse MLA + 10 × (3 sliding-window MLA + 1 sparse MLA)

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
14.25 KiB (growing global cache only) · Very low

Key detail
The first layer has a dense feedforward network. In each of the next 41 layers, the router selects 16 of 512 experts per token. The routed experts work on a 1,536-dimensional projection, while the shared expert receives the full 3,072-dimensional input.

Implementation note
Tencent increased the draft block size from 6 to 8. The five layers of DFly2.1 reuse the KV cache and sparse attention indices from layers 26, 30, 34, 38, and 42 of the text decoder.  [DFly2.1 for speculative decoding](https://huggingface.co/tencent/Hy4.1-flash#dfly21-for-speculative-decoding)

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [LatentMoE](/llm-architecture-gallery/latent-moe/) [MLA](/llm-architecture-gallery/mla/) [SWA](/llm-architecture-gallery/swa/) [DSA](/llm-architecture-gallery/deepseek-sparse-attention/) [IndexShare](/llm-architecture-gallery/indexshare/) [Gated Attention](/llm-architecture-gallery/gated-attention/)

### GLM-5.4 (744B)
 by Z.ai 🇨🇳

GLM-5.4 runs decoder layers 27–54 twice. The 26 layers before the loop and the 24 after it run once, giving 106 layer applications per token from 78 distinct layers.

[Fact sheet](/llm-architecture-gallery/models/glm-5-4/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=glm-5-4)

Show details

[config.json](https://huggingface.co/zai-org/GLM-5.4/blob/main/config.json) [License](https://huggingface.co/zai-org/GLM-5.4/blob/main/LICENSE) [Tech report](https://z.ai/blog/glm-5.4)

Scale
744B total, 40B active (5.4% active), 754B with the MTP layer

Context (tokens)
1,048,576

Vocabulary
154,880 (~155k)

License
GLM-5.4 License

Model release date
2026-12-23

Decoder type
Sparse MoE

Attention
Multi-head latent attention (MLA) with DeepSeek Sparse Attention, IndexShare, and a 128-token sliding window on the second pass

Layer mix
26 layers run once, 28 run twice, and 24 run once. The first 3 use dense FFNs and the other 75 use MoE. The 24-layer vision encoder and 1 MTP layer are separate from the decoder.

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
93 KiB (growing prefix only) · Moderate

Key detail
On the second pass, each middle layer reuses its weights and the token positions selected on the first pass. Each pass has its own residual gate. The router can pick a different set of 8 out of 256 experts on each pass. One shared expert processes every token.

Implementation note
Z.ai lists both GLM-5.2 and GLM-5.4 as 744B-A40B. Why does GLM-5.4 require more computation per token? The 28 layers in the loop run twice, even though we count their weights only once.  [Z.ai's GLM-5 model sizes](https://github.com/zai-org/GLM-5#download-model)

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [Looped Transformer](/llm-architecture-gallery/looped-depth-sharing/) [MLA](/llm-architecture-gallery/mla/) [DSA](/llm-architecture-gallery/deepseek-sparse-attention/) [IndexShare](/llm-architecture-gallery/indexshare/) [SWA](/llm-architecture-gallery/swa/) [Gated Residuals](/llm-architecture-gallery/gated-residuals/) [MoE](/llm-architecture-gallery/moe/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings) [MTP](/llm-architecture-gallery/mtp/)

### Dory2.0 (4B)
 by NVIDIA 🇺🇸

Dory2.0 has 52 layers, and you can run the middle 24 layers one to four times per request. With two passes, for example, a token goes through 14 + 24 + 24 + 14 = 76 layers.

[Fact sheet](/llm-architecture-gallery/models/dory2-0-4b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=dory2-0-4b)

Show details

[config.json](https://huggingface.co/nvidia/NVIDIA-Nemotron-Labs-Dory2.0-4B-BF16/blob/main/config.json) [License](https://openmdw.ai/license/1-1/) [Tech report](https://arxiv.org/abs/2610.12582)

Scale
4B parameters

Context (tokens)
262,144

Vocabulary
131,072 (~131k)

License
OpenMDW 1.1

Model release date
2026-12-22

Decoder type
Dense hybrid

Attention
Gated DeltaProduct (3 Householder updates per token) and full GQA (24 query heads, 8 KV heads)

Layer mix
23 Gated DeltaProduct layers + 6 GQA layers + 23 ReLU² feed-forward layers

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
36 KiB (two passes, separate caches) · Low

Key detail
Each pass adds back the output of the 14 input layers. Rank-256 adapters tell the model which pass it’s on and how many passes you requested.

Implementation note
With a separate KV cache for each pass, the six attention layers use 24, 36, 48, or 60 KiB per token in bf16 for one, two, three, or four passes. Keeping only the last pass’s keys and values reduces this to 24 KiB in all four cases.  [Dory 2.0 KV cache options](https://huggingface.co/nvidia/NVIDIA-Nemotron-Labs-Dory2.0-4B-BF16#reducing-the-kv-cache-memory-overhead)

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [Looped Transformer](/llm-architecture-gallery/looped-depth-sharing/) [Hybrid Attention](/llm-architecture-gallery/hybrid-attention/) [GQA](/llm-architecture-gallery/gqa/)

### Sage-NCP-Preview (9B)
 by Shanghai AI Laboratory 🇨🇳

InternLM's Sage-NCP-Preview-9B is a text-only LLM. In addition to the next token, it predicts a vector representing the next four tokens. The authors call this second task Next Concept Prediction (NCP).

[Fact sheet](/llm-architecture-gallery/models/sage-ncp-preview-9b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=sage-ncp-preview-9b)

Show details

[config.json](https://huggingface.co/internlm/Sage-NCP-Preview-9B-Base/blob/main/config.json) [License](https://huggingface.co/internlm/Sage-NCP-Preview-9B-Base/blob/main/LICENSE)

Scale
8.9B total

Context (tokens)
262,144 (Instruct, Agent, and Blender), 8,192 (Base)

Vocabulary
248,320

License
Apache License 2.0

Model release date
2026-12-22

Decoder type
Dense hybrid

Attention
Three Gated DeltaNet layers followed by one multi-head latent attention (MLA) layer

Layer mix
24 Gated DeltaNet + 8 MLA across an 8-layer token encoder, a 16-layer concept predictor, and an 8-layer token decoder

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
5.625 KiB (compact MLA cache, averaged over four tokens) · Very low

Key detail
The encoder averages the hidden states of tokens 1–4 into one vector. The predictor uses it to estimate the vector for tokens 5–8. This prediction guides the decoder as it generates tokens 5–8 one at a time.

Implementation note
The predictor processes only 1,024 positions for a 4,096-token input. The encoder and decoder still process all 4,096 positions. The diagram omits the learned residual connections within and across the three stages.  [Sage-NCP model implementation](https://huggingface.co/internlm/Sage-NCP-Preview-9B-Base/blob/main/modeling_sage_ncp.py#L1696)

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [Hybrid Attention](/llm-architecture-gallery/hybrid-attention/) [MLA](/llm-architecture-gallery/mla/) [QK-Norm](/llm-architecture-gallery/qk-norm/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings) [ShortConv](/llm-architecture-gallery/shortconv/) [SiLU](/llms-from-scratch/ch04/11_silu/)

### INTELLECT-4 (284B)
 by Prime Intellect 🇺🇸

Prime Intellect post-trained DeepSeek-V4-Flash-Base as a recursive language model (RLM). In Prime Agent, it can write Python to call tools and delegate subtasks to other agents.

[Fact sheet](/llm-architecture-gallery/models/intellect-4/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=intellect-4)

Show details

[config.json](https://huggingface.co/PrimeIntellect/INTELLECT-4/blob/main/config.json) [License](https://huggingface.co/PrimeIntellect/INTELLECT-4/blob/main/LICENSE) [Tech report](https://arxiv.org/abs/2612.35428)

Scale
284B total, 13B active (4.6% active)

Context (tokens)
1,048,576

Vocabulary
129,280

License
MIT License

Model release date
2026-12-18

Decoder type
Sparse MoE

Attention
MLA-style CSA/HCA with mHC

Layer mix
2 SWA-only + 21 CSA + 20 HCA

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
6.71875 KiB (growing global cache only) · Very low

Key detail
Each subagent has its own context and can start subagents of its own. The recursion happens between model calls. Each forward pass still goes through the 43 decoder layers once.

Implementation note
The config lists one multi-token prediction (MTP) layer, but the released checkpoint contains no MTP weights.  [INTELLECT-4 weight index](https://huggingface.co/PrimeIntellect/INTELLECT-4/blob/main/model.safetensors.index.json)

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [CSA/HCA](/llm-architecture-gallery/csa-hca/) [mHC](/llm-architecture-gallery/mhc/) [MLA](/llm-architecture-gallery/mla/) [DSA](/llm-architecture-gallery/deepseek-sparse-attention/) [MoE](/llm-architecture-gallery/moe/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings)

### Muse Glimmer 1.5 (30B)
 by Meta 🇺🇸

Meta kept the 52-layer text decoder architecture from Muse Glimmer 1.0 and increased the context window from 131,072 to 1,048,576 tokens. The new vision encoder also accepts video.

[Fact sheet](/llm-architecture-gallery/models/muse-glimmer-1-5-30b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=muse-glimmer-1-5-30b)

Show details

[config.json](https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B/blob/main/config.json) [License](https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B/blob/main/LICENSE) [Tech report](https://research.meta.ai/static/muse-glimmer-1-5-evaluation-methodology)

Scale
29.6B parameters (including perception encoder)

Context (tokens)
1,048,576

Vocabulary
202,048 (~202k)

License
Apache License 2.0

Model release date
2026-12-18

Decoder type
Dense

Attention
Gated GQA with scaleless QK-Norm, local-only RoPE, global NoPE, and 3:1 sliding-window/global attention

Layer mix
39 sliding-window + 13 global gated GQA

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
52 KiB · Low

Key detail
Each group of 4 layers starts with 3 layers that use RoPE and a 2,048-token sliding window. The 4th layer attends to the full sequence without positional embeddings.

Implementation note
The 52 KiB per token includes all 52 layers. Once the sliding windows fill up, only the 13 global layers need more space. With a rolling cache, each additional token then adds 13 KiB in BF16.  [Meta's architecture overview](https://dev.meta.ai/docs/muse-glimmer#architecture)

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [GQA](/llm-architecture-gallery/gqa/) [QK-Norm](/llm-architecture-gallery/qk-norm/) [SWA](/llm-architecture-gallery/swa/) [Gated Attention](/llm-architecture-gallery/gated-attention/) [NoPE](/llm-architecture-gallery/nope/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings) [SiLU](/llms-from-scratch/ch04/11_silu/)

### Nemotron Cascade 3 (30B-A3B)
 by NVIDIA 🇺🇸

NVIDIA post-trained Nemotron 3 Nano Base for agentic coding. Cascade 3 keeps the same 52 layers. Only 6 use attention, each with 32 query heads and 2 KV heads.

[Fact sheet](/llm-architecture-gallery/models/nemotron-cascade-3-30b-a3b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=nemotron-cascade-3-30b-a3b)

Show details

[config.json](https://huggingface.co/nvidia/Nemotron-Labs-Cascade-3-30B-A3B/blob/main/config.json) [License](https://openmdw.ai/license/1-1/)

Scale
30B total, 3B active (10% active)

Context (tokens)
1,048,576 in config

Vocabulary
131,072

License
OpenMDW 1.1

Model release date
2026-12-18

Decoder type
Hybrid MoE

Attention
Mostly Mamba-2 with a few GQA layers using NoPE

Layer mix
6 GQA + 23 Mamba-2 + 23 MoE

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
6 KiB · Very low

Key detail
In each MoE layer, the router selects 6 of 128 experts per token. A shared expert processes every token and has twice the intermediate width of a routed expert (3,712 vs. 1,856). Both use squared ReLU.

Implementation note
The 30B-A3B name rounds both parameter counts. The checkpoint contains 31.58B parameters. For this architecture, NVIDIA reports 3.2B active parameters per token, or 3.6B including embeddings.  [Nemotron 3 Nano architecture, section 2.1](https://research.nvidia.com/labs/nemotron/files/NVIDIA-Nemotron-3-Nano-Technical-Report.pdf#page=3)

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [NoPE](/llm-architecture-gallery/nope/) [GQA](/llm-architecture-gallery/gqa/) [MoE](/llm-architecture-gallery/moe/) [Hybrid Attention](/llm-architecture-gallery/hybrid-attention/)

### Mistral 5 Flash Preview (422B-A24B)
 by Mistral AI 🇫🇷

Mistral 5 Flash is a vision-language model. Its text decoder combines 40 Gated DeltaProduct layers with 12 sparse multi-query attention layers.

[Fact sheet](/llm-architecture-gallery/models/mistral-5-flash-preview-422b-a24b/) [View in article](https://sebastianraschka.com/blog/2026/mistral-5-architecture-notes.html#mistral-5-flash) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=mistral-5-flash-preview-422b-a24b)

Show details

[params.json](https://huggingface.co/mistralai/NemoChonk-Flash-422B-A24B-Preview/blob/main/params.json) [License](https://huggingface.co/mistralai/NemoChonk-Flash-422B-A24B-Preview/blob/main/LICENSE.md)

Scale
422.1B total, 24.1B active (5.7% active)

Context (tokens)
1,048,576

Vocabulary
262,144

License
Mistral 5 Ecosystem Open-Weight License

Model release date
2026-12-17

Decoder type
Hybrid MoE

Attention
Gated DeltaProduct and sparse multi-query attention (MQA). A DeepSeek Sparse Attention indexer selects up to 2,048 positions per token for all 32 query heads.

Layer mix
52 blocks (40 Gated DeltaProduct + 12 sparse MQA). 36 use shortcut latent MoE, 4 use a dense FFN, and 12 skip the FFN.

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
15 KiB (includes indexer keys) · Very low

Key detail
The router selects 10 of 512 experts before the attention layer runs. These experts can run in parallel with attention. The shared expert uses the attention output.

Implementation note
The router reads all 5,632 input dimensions. The routed experts work in 1,536 dimensions. The model applies RMSNorm to their weighted sum before projecting it back to 5,632 dimensions.  [Mistral 5 MoE implementation](https://github.com/mistral/Mistral5-NemoChonk-Preview/blob/16916ca8d880553d3fa46e40715654c1b6d2f2c3/vllm/models/mistral/mistral_large5/nvidia/moe.py)

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [Hybrid Attention](/llm-architecture-gallery/hybrid-attention/) [DSA](/llm-architecture-gallery/deepseek-sparse-attention/) [LatentMoE](/llm-architecture-gallery/latent-moe/) [MoE](/llm-architecture-gallery/moe/) [NoPE](/llm-architecture-gallery/nope/) [MTP](/llm-architecture-gallery/mtp/)

### Mistral 5 Nano Preview (95B-A7B)
 by Mistral AI 🇫🇷

Mistral 5 Nano is a vision-language model. Its text decoder combines 32 Gated DeltaProduct layers with 8 sparse multi-query attention layers.

[Fact sheet](/llm-architecture-gallery/models/mistral-5-nano-preview-95b-a7b/) [View in article](https://sebastianraschka.com/blog/2026/mistral-5-architecture-notes.html#mistral-5-nano) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=mistral-5-nano-preview-95b-a7b)

Show details

[params.json](https://huggingface.co/mistralai/NemoChonk-Nano-95B-A7B-Preview/blob/main/params.json) [License](https://huggingface.co/mistralai/NemoChonk-Nano-95B-A7B-Preview/blob/main/LICENSE.md)

Scale
95.2B total, 6.7B active (7.0% active)

Context (tokens)
1,048,576

Vocabulary
262,144

License
Mistral 5 Ecosystem Open-Weight License

Model release date
2026-12-17

Decoder type
Hybrid MoE

Attention
Gated DeltaProduct and sparse multi-query attention (MQA). A DeepSeek Sparse Attention indexer selects up to 2,048 positions per token for all 16 query heads.

Layer mix
40 blocks (32 Gated DeltaProduct + 8 sparse MQA). 28 use shortcut latent MoE, 4 use a dense FFN, and 8 skip the FFN.

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
10 KiB (includes indexer keys) · Very low

Key detail
The router selects 10 of 512 experts before the attention layer runs. These experts can run in parallel with attention. The shared expert uses the attention output.

Implementation note
The router reads all 3,072 input dimensions. The routed experts work in 768 dimensions. The model applies RMSNorm to their weighted sum before projecting it back to 3,072 dimensions.  [Mistral 5 MoE implementation](https://github.com/mistral/Mistral5-NemoChonk-Preview/blob/16916ca8d880553d3fa46e40715654c1b6d2f2c3/vllm/models/mistral/mistral_large5/nvidia/moe.py)

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [Hybrid Attention](/llm-architecture-gallery/hybrid-attention/) [DSA](/llm-architecture-gallery/deepseek-sparse-attention/) [LatentMoE](/llm-architecture-gallery/latent-moe/) [MoE](/llm-architecture-gallery/moe/) [NoPE](/llm-architecture-gallery/nope/) [MTP](/llm-architecture-gallery/mtp/)

### DeepSeek-V4.1-Flash-1214 (552B)
 by DeepSeek 🇨🇳

The December 14 checkpoint uses a 20-layer causal encoder and a 20-layer decoder with CSA2 cache sharing and Engram memory. The figure shows the text backbone.

[Fact sheet](/llm-architecture-gallery/models/deepseek-v4-1-flash-1214/) [View in article](https://sebastianraschka.com/blog/2026/kimi-k3-1-pro-vs-deepseek-v4-1-flash.html#deepseek-v4-1-flash-1214) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=deepseek-v4-1-flash-1214)

Show details

[config.json](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1214/blob/main/config.json) [License](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1214/blob/main/LICENSE) [Tech report](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash/blob/main/DeepSeek_V41_Tech_Report.pdf)

Scale
552B backbone + 196B Engram; 8B active prefill, 16B active decode (2.9% of backbone)

Context (tokens)
1,048,576

Vocabulary
129,280

License
MIT License

Model release date
2026-12-14

Decoder type
Sparse MoE (causal encoder-decoder)

Attention
MLA-style CSA2 + SWA with cross-layer KV and sparse-index reuse

Layer mix
20 encoder + 20 decoder layers; 2 SWA-only + 38 CSA2/SWA

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
3.125 KiB (growing global cache only) · Very low

Key detail
Decoder global KV comes from final encoder states. Single-Pass mHC mixes four residual streams around each attention and MoE sublayer. The three draft layers implement DSpark.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [mHC](/llm-architecture-gallery/mhc/) [KV Sharing](/llm-architecture-gallery/kv-sharing/) [SWA](/llm-architecture-gallery/swa/) [MoE](/llm-architecture-gallery/moe/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings) [SiLU](/llms-from-scratch/ch04/11_silu/)

### MiniMax M4 (2.74T-A66B)
 by MiniMax 🇨🇳

MiniMax M4 uses MiniMax Sparse Attention 2 in all 68 layers and activates 66B of its 2.74T parameters per token. The diagram shows the text decoder.

[Fact sheet](/llm-architecture-gallery/models/minimax-m4-2-74t-a66b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=minimax-m4-2-74t-a66b)

Show details

[Tech report](https://github.com/MiniMax-AI/MiniMax-M4/blob/main/docs/MiniMax_M4_Technical_Report.pdf)

Scale
2.74T total, 66B active (2.4% active)

Context (tokens)
24K native (1M with YaRN)

License
Not disclosed

Model release date
2026-12-03

Decoder type
Sparse MoE

Attention
MiniMax Sparse Attention 2 (MSA2) with shared-KV MQA and a pooled index

Layer mix
68 MSA2; 4 dense FFN + 64 MoE

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
38.25 KiB · Low

Key detail
The MSA2 indexer pools four keys into one and selects 128 blocks of 16 tokens per query. In the 64 MoE layers, each text token uses four of 384 routed experts and one shared expert.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [MoE](/llm-architecture-gallery/moe/) [GQA](/llm-architecture-gallery/gqa/) [QK-Norm](/llm-architecture-gallery/qk-norm/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings) [SiLU](/llms-from-scratch/ch04/11_silu/)

### Qwen4 (35B-A3B)
 by Alibaba Cloud 🇨🇳

Qwen4 is a vision-language MoE. Its text decoder repeats three Gated DeltaNet layers followed by one Qwen Sparse Attention layer ten times. Each layer uses 8 of 256 routed experts and one shared expert per token.

[Fact sheet](/llm-architecture-gallery/models/qwen4-35b-a3b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=qwen4-35b-a3b)

Show details

[config.json](https://huggingface.co/Qwen/Qwen4-35B-A3B/blob/main/config.json) [License](https://huggingface.co/Qwen/Qwen4-35B-A3B/blob/main/LICENSE)

Scale
35B core, 3B active (8.6% active), plus 20B n-gram embeddings and 2B MTP

Context (tokens)
1,048,576 native

Vocabulary
248,320 (padded)

License
Apache License 2.0

Model release date
2026-12-03

Decoder type
Sparse hybrid

Attention
3:1 Gated DeltaNet and Qwen Sparse Attention (QSA). QSA uses 16 query heads and 2 KV heads.

Layer mix
30 Gated DeltaNet + 10 QSA

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
20.625 KiB (main keys and values plus pooled indexer keys) · Very low

Key detail
Each gated residual read applies RMSNorm to the four residual branches before mixing them. At layer 2, bigram and trigram embeddings add information about nearby tokens.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [Hybrid Attention](/llm-architecture-gallery/hybrid-attention/) [Qwen Sparse Attention](/llm-architecture-gallery/qwen-sparse-attention/) [Gated Residuals](/llm-architecture-gallery/gated-residuals/) [GQA](/llm-architecture-gallery/gqa/) [Gated Attention](/llm-architecture-gallery/gated-attention/) [PLE](/llm-architecture-gallery/per-layer-embeddings/) [MoE](/llm-architecture-gallery/moe/) [QK-Norm](/llm-architecture-gallery/qk-norm/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings) [SiLU](/llms-from-scratch/ch04/11_silu/) [MTP](/llm-architecture-gallery/mtp/)

### OpenEuroLLM Prelude (9B)
 by OpenEuroLLM 🇨🇿

Prelude is OpenEuroLLM’s first official base model. Its 36-layer dense decoder follows the Qwen3 architecture with grouped-query attention, QK-Norm, and SwiGLU.

[Fact sheet](/llm-architecture-gallery/models/openeurollm-prelude-9b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=openeurollm-prelude-9b)

Show details

[config.json](https://huggingface.co/openeurollm/prelude-base/blob/main/config.json) [License](https://www.apache.org/licenses/LICENSE-2.0) [Tech report](https://openeurollm.eu/blog/prelude-announcement)

Scale
9.095B total

Context (tokens)
262,144

Vocabulary
262,145

License
Apache License 2.0

Model release date
2026-12-02

Decoder type
Dense

Attention
GQA with 32 query heads, 8 KV heads, and QK-Norm

Layer mix
36 GQA

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
144 KiB · Moderate

Key detail
Prelude pairs a 262,145-token vocabulary and untied embeddings with a 4,096-wide decoder and a 12,288-wide SwiGLU intermediate layer.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [GQA](/llm-architecture-gallery/gqa/) [QK-Norm](/llm-architecture-gallery/qk-norm/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings) [SiLU](/llms-from-scratch/ch04/11_silu/)

### Amazon Ergo (1.1T-A55B)
 by Amazon 🇺🇸

Amazon Ergo pairs three 512-token sliding-window attention layers with one global layer. The first of its 64 decoder blocks uses a dense feed-forward network. Each of the other 63 activates eight routed experts and one shared expert per token.

[Fact sheet](/llm-architecture-gallery/models/amazon-ergo-1-1t-a55b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=amazon-ergo-1-1t-a55b)

Show details

[config.json](https://huggingface.co/Amazon-FMR/Ergo/blob/main/config.json) [License](https://huggingface.co/Amazon-FMR/Ergo/blob/main/LICENSE.md) [Tech report](https://www.aboutamazon.com/amazon-ergo)

Scale
1.1T total, 55B active (5.0% active)

Context (tokens)
1,048,576

Vocabulary
262,144

License
Amazon Ergo Open-Weights License

Model release date
2026-12-01

Decoder type
Sparse MoE

Attention
GQA with 64 query heads, 8 KV heads, and Q/K RMSNorm. Local layers use RoPE and global layers use NoPE.

Layer mix
48 sliding-window GQA + 16 global GQA

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
256 KiB · High

Key detail
The sigmoid router reads all 8,192 input dimensions and selects 8 of 256 routed experts. Each expert applies ReLU² and RMSNorm. The model adds the shared expert’s output to the weighted sum of routed outputs.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [MoE](/llm-architecture-gallery/moe/) [GQA](/llm-architecture-gallery/gqa/) [SWA](/llm-architecture-gallery/swa/) [QK-Norm](/llm-architecture-gallery/qk-norm/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings) [NoPE](/llm-architecture-gallery/nope/)

### DR-Tulu2 (4B)
 by Ai2 🇺🇸

Ai2 trained Qwen3.5-4B to search and read sources over multiple turns. The diagram shows its 32-layer language decoder, which uses a dense SwiGLU feed-forward network with an intermediate width of 9,216 in every layer.

[Fact sheet](/llm-architecture-gallery/models/dr-tulu2-4b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=dr-tulu2-4b)

Show details

[config.json](https://huggingface.co/allenai/DR-Tulu2-4B/blob/main/config.json) [License](https://www.apache.org/licenses/LICENSE-2.0) [Tech report](https://allenai.org/papers/dr-tulu2)

Scale
4.54B total (including the vision encoder)

Context (tokens)
262,144 in config

Vocabulary
248,320

License
Apache License 2.0

Model release date
2026-12-01

Decoder type
Dense hybrid

Attention
Gated DeltaNet and gated GQA with 16 query heads and 4 KV heads

Layer mix
24 Gated DeltaNet + 8 full GQA

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
32 KiB · Low

Key detail
Every fourth layer uses full attention with RoPE on 64 of each head’s 256 dimensions. The three intervening Gated DeltaNet layers keep a fixed-size recurrent state. Ai2's checkpoint omits the MTP head listed in its config.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [Hybrid Attention](/llm-architecture-gallery/hybrid-attention/) [GQA](/llm-architecture-gallery/gqa/) [Gated Attention](/llm-architecture-gallery/gated-attention/) [QK-Norm](/llm-architecture-gallery/qk-norm/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings) [ShortConv](/llm-architecture-gallery/shortconv/) [SiLU](/llms-from-scratch/ch04/11_silu/)

### InfiX-V1 (209B-A14B)
 by InfiX 🇸🇬

InfiX-V1 has 42 decoder blocks. The first uses a dense feed-forward network. In each of the remaining 41, a token passes through one shared expert and 13 of 288 routed experts.

[Fact sheet](/llm-architecture-gallery/models/infix-v1-209b-a14b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=infix-v1-209b-a14b)

Show details

[config.json](https://huggingface.co/InfiX-ai/InfiX-V1-base/blob/main/config.json) [License](https://huggingface.co/InfiX-ai/InfiX-V1-base/blob/main/LICENSE) [Tech report](https://arxiv.org/abs/2611.41324)

Scale
209B total, 14B active (6.7% active)

Context (tokens)
262,144 in the released config (up to 1M reported)

Vocabulary
129,280

License
MIT

Model release date
2026-12-01

Decoder type
Sparse MoE

Attention
Grouped-query attention with Q/K RMSNorm, partial RoPE, and a learned attention sink per query head

Layer mix
30 sliding-window GQA + 12 full GQA

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
174 KiB · High

Key detail
The sliding-window layers use eight KV heads with 192-dimensional keys. The full-attention layers use four KV heads with 128-dimensional keys. Both use 128-dimensional values.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [GQA](/llm-architecture-gallery/gqa/) [SWA](/llm-architecture-gallery/swa/) [QK-Norm](/llm-architecture-gallery/qk-norm/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings) [MoE](/llm-architecture-gallery/moe/) [SiLU](/llms-from-scratch/ch04/11_silu/)

### Olmicro (2.7B)
 by Ai2 🇺🇸

Ai2's Olmicro base model repeats a block of four Gated DeltaNet layers followed by one full-attention layer. Each of its 30 layers has a dense SwiGLU feed-forward network.

[Fact sheet](/llm-architecture-gallery/models/olmicro-2-7b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=olmicro-2-7b)

Show details

[config.json](https://huggingface.co/allenai/olmicro-2.7b-base/blob/main/config.json) [License](https://huggingface.co/allenai/olmicro-2.7b-base#license) [Tech report](https://allenai.org/papers/olmicro)

Scale
2.69B parameters (2.53B non-embedding)

Context (tokens)
65,536

Vocabulary
100,352

License
Apache License 2.0

Model release date
2026-11-30

Decoder type
Dense hybrid

Attention
Gated DeltaNet and gated GQA with 16 query heads and 8 KV heads

Layer mix
24 Gated DeltaNet + 6 full GQA

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
24 KiB · Very low

Key detail
Olmicro uses no positional encoding, even during pretraining. In every layer, RMSNorm appears before and after both the token mixer and the feed-forward network.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [Hybrid Attention](/llm-architecture-gallery/hybrid-attention/) [GQA](/llm-architecture-gallery/gqa/) [Gated Attention](/llm-architecture-gallery/gated-attention/) [NoPE](/llm-architecture-gallery/nope/) [QK-Norm](/llm-architecture-gallery/qk-norm/) [ShortConv](/llm-architecture-gallery/shortconv/) [SiLU](/llms-from-scratch/ch04/11_silu/)

### GigaChat 4 (708B-A41B)
 by Sber 🇷🇺

GigaChat 4 uses Gated DeltaNet in three of every four decoder layers. The fourth uses gated multi-head latent attention with a sparse indexer that selects up to 2,048 earlier tokens per query.

[Fact sheet](/llm-architecture-gallery/models/gigachat-4-708b-a41b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=gigachat-4-708b-a41b)

Show details

[config.json](https://huggingface.co/ai-sage/GigaChat4-708B-A41B/blob/main/config.json) [License](https://huggingface.co/ai-sage/GigaChat4-708B-A41B/blob/main/LICENSE.txt) [Tech report](https://giga.chat/blog/en/posts/gigachat-4-tech-report)

Scale
708B total, 41B active (5.8% active)

Context (tokens)
1,048,576

Vocabulary
128,256

License
MIT License

Model release date
2026-11-26

Decoder type
Sparse hybrid

Attention
Gated DeltaNet and gated MLA with DeepSeek Sparse Attention

Layer mix
48 Gated DeltaNet + 16 gated MLA/DSA, plus 1 recurrent MTP layer

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
22 KiB · Very low

Key detail
The first three feed-forward layers are dense. Each of the remaining 61 layers activates 8 of 256 routed experts and one shared expert per token.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [Hybrid Attention](/llm-architecture-gallery/hybrid-attention/) [MLA](/llm-architecture-gallery/mla/) [DSA](/llm-architecture-gallery/deepseek-sparse-attention/) [Gated Attention](/llm-architecture-gallery/gated-attention/) [MoE](/llm-architecture-gallery/moe/) [MTP](/llm-architecture-gallery/mtp/)

### Inkling 2 Mini (26.4B)
 by Thinking Machines Lab 🇺🇸

Inkling 2 Mini runs its middle 12 layers three times with shared weights. The first and last six layers each run once, giving 48 layer applications per token from 24 distinct layers.

[Fact sheet](/llm-architecture-gallery/models/inkling-2-mini/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=inkling-2-mini)

Show details

[config.json](https://huggingface.co/thinkingmachines/Inkling-2-Mini/blob/main/config.json) [License](https://www.apache.org/licenses/LICENSE-2.0) [Tech report](https://thinkingmachines.ai/model-card/inkling-2-mini/)

Scale
26.4B total, 3.4B unique active (12.9% active), 5.4B weight activations per token

Context (tokens)
1,048,576

Vocabulary
200,058 (padded to 201,024)

License
Apache License 2.0

Model release date
2026-11-20

Decoder type
Sparse MoE

Attention
Gated GQA with learned relative-position bias, 24 query heads, and 8 KV heads

Layer mix
5 sliding-window (1,024 tokens) + 1 global GQA per block

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
192 KiB · High

Key detail
All three passes start from the output of layers 1–6. Passes two and three also receive a gated message from the previous pass. Each MoE layer selects 8 of 128 experts per token.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [Looped Transformer](/llm-architecture-gallery/looped-depth-sharing/) [Attention Residuals](/llm-architecture-gallery/attention-residuals/) [GQA](/llm-architecture-gallery/gqa/) [SWA](/llm-architecture-gallery/swa/) [Gated Attention](/llm-architecture-gallery/gated-attention/) [ShortConv](/llm-architecture-gallery/shortconv/) [MoE](/llm-architecture-gallery/moe/)

### Tencent Hy4 (770B-A49B)
 by Tencent 🇨🇳

Tencent Hy4 770B-A49B combines gated DeepSeek Sparse Attention with four-stream identity Hyper-Connections (iHC). After one dense layer, each of the next 77 layers activates 8 of 256 routed experts and one shared expert per token.

[Fact sheet](/llm-architecture-gallery/models/tencent-hy4-770b-a49b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=tencent-hy4-770b-a49b)

Show details

[config.json](https://huggingface.co/tencent/Hy4/blob/main/config.json) [License](https://huggingface.co/tencent/Hy4/blob/main/LICENSE)

Scale
770B backbone, 49B active (6.4% active), plus a 3.3B DFly2 drafter

Context (tokens)
1,048,576

Vocabulary
120,832 (~121k)

License
Tencent Hy License 1.0

Model release date
2026-11-20

Decoder type
Sparse MoE

Attention
Gated MLA with DeepSeek Sparse Attention and cross-layer index reuse (IndexCache)

Layer mix
78 gated MLA/DSA layers (1 dense FFN + 77 MoE)

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
93 KiB · Moderate

Key detail
The five-layer DFly2 drafter reuses both the backbone's KV cache and the token positions selected by its top-2,048 sparse attention indexer.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [MLA](/llm-architecture-gallery/mla/) [DSA](/llm-architecture-gallery/deepseek-sparse-attention/) [IndexShare](/llm-architecture-gallery/indexshare/) [Gated Attention](/llm-architecture-gallery/gated-attention/) [MoE](/llm-architecture-gallery/moe/)

### Olala v1.0 Mini (7A1B)
 by OVHai LLM (OVHcloud) 🇫🇷

Olala v1.0 Mini 7A1B pairs 29 Mamba-3 layers with 7 differential tensor-product attention layers. Each of its 36 layers uses a latent MoE and GeoNorm residual connections.

[Fact sheet](/llm-architecture-gallery/models/olala-v1-0-mini-7a1b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=olala-v1-0-mini-7a1b)

Show details

[config.json](https://huggingface.co/OVHaiLLM/Olala-v1.0-mini-7A1B/blob/main/config.json) [License](https://huggingface.co/OVHaiLLM/Olala-v1.0-mini-7A1B/blob/main/LICENSE) [Tech report](https://huggingface.co/OVHaiLLM/Olala-v1.0-mini-7A1B/blob/main/Olala-v1.0-mini.pdf)

Scale
6.8B total, ~1B active (~14.7% active)

Context (tokens)
32,768

Vocabulary
151,936

License
Apache License 2.0

Model release date
2026-11-19

Decoder type
Hybrid MoE

Attention
Differential tensor-product attention (DiffTPA) with 36 signal heads, 12 noise heads, and a gated output

Layer mix
29 Mamba-3 + 7 DiffTPA

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
15.3125 KiB (rank-4 factorized cache) · Very low

Key detail
The router selects 6 of 256 experts from the full 1,536-dimensional input. Those experts operate on 384 dimensions, while one shared expert processes the full input.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [LatentMoE](/llm-architecture-gallery/latent-moe/) [MoE](/llm-architecture-gallery/moe/) [Gated Attention](/llm-architecture-gallery/gated-attention/) [QK-Norm](/llm-architecture-gallery/qk-norm/) [NoPE](/llm-architecture-gallery/nope/)

### Marin Mochi (535B-A23B)
 by Open Athena 🇺🇸

Marin's base model combines latent MoE with gated grouped-query attention. Every fourth layer attends to the full context. The other layers use a 2,048-token window.

[Fact sheet](/llm-architecture-gallery/models/marin-mochi-535b-a23b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=marin-mochi-535b-a23b)

Show details

[config.json](https://huggingface.co/open-athena/Marin-Mochi-535B-A23B/blob/main/config.json) [License](https://huggingface.co/open-athena/Marin-Mochi-535B-A23B/blob/main/LICENSE) [Tech report](https://marin.community/blog/2026/11/09/marin-535b-architecture/)

Scale
535.48B total, 22.76B active non-embedding (4.3% active)

Context (tokens)
262,144

Vocabulary
128,256 (~128k)

License
OpenMDW 1.1

Model release date
2026-11-17

Decoder type
Sparse MoE

Attention
Gated GQA with exclusive self-attention (XSA). Local layers apply RoPE to half of each head, and global layers use NoPE.

Layer mix
36 sliding-window + 12 global GQA

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
252 KiB · High

Key detail
Each token uses 8 of 384 routed SwiGLU experts at half width (3,072 dimensions) and 2 shared experts at full width (6,144). Kernel-4 short convolutions act on the keys, the attention output, and the MoE output.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [MoE](/llm-architecture-gallery/moe/) [LatentMoE](/llm-architecture-gallery/latent-moe/) [GQA](/llm-architecture-gallery/gqa/) [SWA](/llm-architecture-gallery/swa/) [Gated Attention](/llm-architecture-gallery/gated-attention/) [ShortConv](/llm-architecture-gallery/shortconv/) [QK-Norm](/llm-architecture-gallery/qk-norm/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings) [NoPE](/llm-architecture-gallery/nope/) [SiLU](/llms-from-scratch/ch04/11_silu/)

### Datology XL (30B-A3B)
 by DatologyAI 🇺🇸

Qwen3-style research model, included for its excellent technical report on data curation, optimization, and controlled training experiments.

[Fact sheet](/llm-architecture-gallery/models/datology-xl-30b-a3b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=datology-xl-30b-a3b)

Show details

[Tech report](https://www.datologyai.com/downloads/techreport-text-curation-oct26-01a1cec5-5000-7159-8c3a-0f0a89696ff8.pdf)

Scale
30.4B total, 3.26B active (10.7% active)

Context (tokens)
65,536

Vocabulary
129,280 (~129k)

License
N/A

Model release date
2026-11-16

Decoder type
Sparse MoE

Attention
GQA with QK-Norm and RoPE

Layer mix
48 GQA

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
96 KiB · Moderate

Key detail
Uses Qwen3-30B-A3B's 48-layer backbone with 8 of 128 experts active per token, the DeepSeek V4 tokenizer, and AdamH optimization with explicit weight-norm constraints.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [GQA](/llm-architecture-gallery/gqa/) [QK-Norm](/llm-architecture-gallery/qk-norm/) [MoE](/llm-architecture-gallery/moe/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings) [SiLU](/llms-from-scratch/ch04/11_silu/)

### Tencent Hy4-flash (220B-A12B)
 by Tencent 🇨🇳

Hy4-flash combines a 155.5B backbone with 63.5B parameters in Engram tables. Four layers look up learned vectors for pairs and triples of consecutive tokens.

[Fact sheet](/llm-architecture-gallery/models/tencent-hy4-flash-220b-a12b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=tencent-hy4-flash-220b-a12b)

Show details

[config.json](https://huggingface.co/tencent/Hy4-flash/blob/main/config.json) [License](https://huggingface.co/tencent/Hy4-flash/blob/main/LICENSE)

Scale
220B total (155.5B backbone, 63.5B Engram, plus vision encoder and drafter), 11.3B active per text token (5.1% of total, 7.3% of backbone)

Context (tokens)
1,048,576

Vocabulary
120,832

License
Tencent Hy License

Model release date
2026-11-16

Decoder type
Sparse MoE

Attention
Gated MLA with 512-token sliding windows and IndexPool, a variant of DeepSeek Sparse Attention

Layer mix
2 sparse MLA + 10 × (3 sliding-window MLA + 1 sparse MLA)

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
14.25 KiB (growing global cache only) · Very low

Key detail
Each LatentMoE layer routes a 1,536-dimensional projection to 16 of 512 experts. A shared expert processes the full 3,072-dimensional input.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [LatentMoE](/llm-architecture-gallery/latent-moe/) [MLA](/llm-architecture-gallery/mla/) [SWA](/llm-architecture-gallery/swa/) [DSA](/llm-architecture-gallery/deepseek-sparse-attention/) [IndexShare](/llm-architecture-gallery/indexshare/) [Gated Attention](/llm-architecture-gallery/gated-attention/)

### Inkling 2 Small (594B)
 by Thinking Machines Lab 🇺🇸

Multimodal sparse MoE with a 48-layer decoder, 8-of-384 expert routing, and block attention residuals.

[Fact sheet](/llm-architecture-gallery/models/inkling-2-small/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=inkling-2-small)

Show details

[config.json](https://huggingface.co/thinkingmachines/Inkling-2-Small/blob/main/config.json) [License](https://www.apache.org/licenses/LICENSE-2.0) [Tech report](https://thinkingmachines.ai/news/inkling-2-small/)

Scale
594B total, 17B active (2.9% active)

Context (tokens)
1,048,576

Vocabulary
200,058 (~200k; padded to 201,024)

License
Apache License 2.0

Model release date
2026-11-12

Decoder type
Sparse MoE

Attention
Gated GQA with Q/K L2 clipping and learned relative-position bias in a 5:1 sliding-window/global pattern

Layer mix
40 sliding-window + 8 global GQA

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
192 KiB · High

Key detail
Groups the decoder into eight 6-layer AttnRes blocks and adds kernel-4 short convolutions. The figure omits the vision encoder and 5-layer DSpark draft.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [GQA](/llm-architecture-gallery/gqa/) [SWA](/llm-architecture-gallery/swa/) [Gated Attention](/llm-architecture-gallery/gated-attention/) [Attention Residuals](/llm-architecture-gallery/attention-residuals/) [ShortConv](/llm-architecture-gallery/shortconv/) [MoE](/llm-architecture-gallery/moe/)

### Nous Research Arete (27B)
 by Nous Research 🇺🇸

Nous Research's supervised fine-tune of Qwen3.8-27B. The vision encoder was retained and frozen during text-only fine-tuning; the figure shows the language backbone.

[Fact sheet](/llm-architecture-gallery/models/nous-research-arete-27b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=nous-research-arete-27b)

Show details

[config.json](https://huggingface.co/NousResearch/Arete-27B/blob/main/config.json) [License](https://huggingface.co/NousResearch/Arete-27B/blob/main/LICENSE) [Tech report](https://nousresearch.com/arete)

Scale
27B parameters

Context (tokens)
262,144

Vocabulary
248,320 (~248k)

License
Apache License 2.0

Model release date
2026-11-06

Decoder type
Dense hybrid

Attention
3:1 Gated DeltaNet and gated attention with GQA

Layer mix
16 gated attention + 48 DeltaNet

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
64 KiB · Low

Key detail
Retains Qwen3.8-27B's 64-layer hybrid decoder with partial RoPE. The released checkpoint has no MTP head.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [Hybrid Attention](/llm-architecture-gallery/hybrid-attention/) [GQA](/llm-architecture-gallery/gqa/) [Gated Attention](/llm-architecture-gallery/gated-attention/) [QK-Norm](/llm-architecture-gallery/qk-norm/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings) [SiLU](/llms-from-scratch/ch04/11_silu/)

### ERNIE 5.5 Flash Base (280B)
 by Baidu 🇨🇳

Text-only base model with 37 heavily compressed attention layers and 6 MLA/DSA layers. Pretrained with up to 128K tokens of context; fine-tuning and inference support 1M tokens.

[Fact sheet](/llm-architecture-gallery/models/ernie-5-5-flash-base/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=ernie-5-5-flash-base)

Show details

[config.json](https://huggingface.co/baidu/ERNIE-5.5-Flash-Base/blob/main/config.json) [License](https://huggingface.co/baidu/ERNIE-5.5-Flash-Base/blob/main/LICENSE)

Scale
280B total, 14B active (5.0% active)

Context (tokens)
1,048,576

Vocabulary
201,216 (~201k)

License
ERNIE 5.5 Flash Base Model License Agreement v1.0

Model release date
2026-11-05

Decoder type
Sparse MoE

Attention
Gated HCA and MLA with DeepSeek Sparse Attention, VHA, and QK-Norm

Layer mix
37 HCA + 6 MLA/DSA; 1 dense FFN + 42 latent MoE

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
8.5390625 KiB (growing global cache only) · Very low

Key detail
Four-stream mHC surrounds attention and latent MoE. Two sigmoid routers select 10 of 512 routed experts, alongside one always-active shared expert. ECHO reuses the final backbone layer for multi-token prediction.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [CSA/HCA](/llm-architecture-gallery/csa-hca/) [MLA](/llm-architecture-gallery/mla/) [DSA](/llm-architecture-gallery/deepseek-sparse-attention/) [Gated Attention](/llm-architecture-gallery/gated-attention/) [QK-Norm](/llm-architecture-gallery/qk-norm/) [mHC](/llm-architecture-gallery/mhc/) [LatentMoE](/llm-architecture-gallery/latent-moe/) [MoE](/llm-architecture-gallery/moe/) [MTP](/llm-architecture-gallery/mtp/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings)

### Kimi K3.1 Pro (2.8T)
 by Moonshot AI 🇨🇳

Post-trained from Kimi K3, with its 24 Gated MLA layers converted to Gated DeepSeek Sparse Attention. The figure shows the text backbone of this native multimodal model.

[Fact sheet](/llm-architecture-gallery/models/kimi-k3-1-pro/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=kimi-k3-1-pro)

Show details

[config.json](https://huggingface.co/moonshotai/Kimi-K3.1-Pro/blob/main/config.json) [License](https://huggingface.co/moonshotai/Kimi-K3.1-Pro/blob/main/LICENSE)

Scale
2.8T total, 104B active (3.7% active)

Context (tokens)
1,048,576

Vocabulary
163,840 (~160k)

License
Kimi K3.1 Pro License

Model release date
2026-11-04

Decoder type
Sparse hybrid

Attention
Kimi Delta Attention and Gated MLA with DeepSeek Sparse Attention and NoPE

Layer mix
69 KDA + 24 Gated DSA

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
33 KiB · Low

Key detail
Keeps eight Block Attention Residual groups and Stable LatentMoE with 16 of 896 routed experts plus two shared experts per token. The DSA indexer selects up to 2,048 tokens using 32 heads of 128 dimensions.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [NoPE](/llm-architecture-gallery/nope/) [MLA](/llm-architecture-gallery/mla/) [DSA](/llm-architecture-gallery/deepseek-sparse-attention/) [Gated Attention](/llm-architecture-gallery/gated-attention/) [Hybrid Attention](/llm-architecture-gallery/hybrid-attention/) [ShortConv](/llm-architecture-gallery/shortconv/) [Attention Residuals](/llm-architecture-gallery/attention-residuals/) [LatentMoE](/llm-architecture-gallery/latent-moe/) [MoE](/llm-architecture-gallery/moe/)

### LongCat-2.5 (1.6T-A48B)
 by Meituan 🇨🇳

Meituan's native multimodal MoE combines Shortcut MoE, n-gram embeddings, and LongCat Sparse Attention. The figure shows the language backbone, with the vision encoder and MTP module omitted.

[Fact sheet](/llm-architecture-gallery/models/longcat-2-5-1-6t-a48b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=longcat-2-5-1-6t-a48b)

Show details

[config.json](https://huggingface.co/meituan-longcat/LongCat-2.5/blob/main/config.json) [License](https://huggingface.co/meituan-longcat/LongCat-2.5/blob/main/LICENSE) [Tech report](https://longcat.ai/blog/longcat-2.5)

Scale
1.6T total, ~48B active (3% active)

Context (tokens)
524,288

Vocabulary
163,840 (~164k)

License
MIT License

Model release date
2026-11-02

Decoder type
Sparse MoE

Attention
MLA with LongCat Sparse Attention (LSA) and cross-layer index reuse

Layer mix
38 blocks / 76 MLA + LSA sublayers

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
95 KiB · Moderate

Key detail
Reuses top-2,048 token selections across each attention pair. Shortcut MoE selects 12 of 768 learned and 128 identity experts; n-gram lookup tables hold about 135B parameters.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [MLA](/llm-architecture-gallery/mla/) [MoE](/llm-architecture-gallery/moe/) [IndexShare](/llm-architecture-gallery/indexshare/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings) [SiLU](/llms-from-scratch/ch04/11_silu/) [MTP](/llm-architecture-gallery/mtp/)

### Mistral Large 4 (1T)
 by Mistral AI 🇫🇷

Mistral's trillion-parameter multimodal MoE combines MLA with sparse token selection and cross-layer KV sharing.

[Fact sheet](/llm-architecture-gallery/models/mistral-large-4/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=mistral-large-4)

Show details

[config.json](https://huggingface.co/mistralai/Mistral-Large-4-1T-A52B/blob/main/config.json) [License](https://huggingface.co/mistralai/Mistral-Large-4-1T-A52B/blob/main/LICENSE) [Tech report](https://huggingface.co/mistralai/Mistral-Large-4-1T-A52B/blob/main/assets/technical_report.pdf)

Scale
1T total, 52B active (5.2% active)

Context (tokens)
1,048,576

Vocabulary
204,800

License
Mistral Ecosystem Open-Weight License

Model release date
2026-10-29

Decoder type
Sparse MoE

Attention
MLA with modified DeepSeek Sparse Attention, index reuse, and KV sharing

Layer mix
72 MLA/DSA

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
80.75 KiB · Moderate

Key detail
Selects the top 2,048 tokens, reuses sparse indices across layers, and alternates three LeRoPE layers with one NoPE layer.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [MLA](/llm-architecture-gallery/mla/) [DSA](/llm-architecture-gallery/deepseek-sparse-attention/) [IndexShare](/llm-architecture-gallery/indexshare/) [KV Sharing](/llm-architecture-gallery/kv-sharing/) [MoE](/llm-architecture-gallery/moe/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings) [NoPE](/llm-architecture-gallery/nope/) [SiLU](/llms-from-scratch/ch04/11_silu/)

### LFM3 (1.7B)
 by Liquid AI 🇺🇸

Liquid AI's 1.73B dense hybrid combines short convolutions with sliding-window and global GQA in a 24-layer stack.

[Fact sheet](/llm-architecture-gallery/models/lfm3-1-7b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=lfm3-1-7b)

Show details

[config.json](https://huggingface.co/LiquidAI/LFM3-1.7B/blob/main/config.json) [License](https://huggingface.co/LiquidAI/LFM3-1.7B/blob/main/LICENSE) [Tech report](https://huggingface.co/blog/LiquidAI/lfm3)

Scale
1.73B parameters

Context (tokens)
262,144

Vocabulary
128,000

License
LFM Open License v1.0

Model release date
2026-10-27

Decoder type
Dense hybrid

Attention
ShortConv plus gated GQA with QK-Norm and sliding-window/global attention

Layer mix
13 ShortConv + 5 sliding-window + 6 global GQA

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
22 KiB · Very low

Key detail
Uses kernel-7 ShortConv, a 256-token attention window, per-head sigmoid gates, and sandwich RMSNorm. Global attention uses 50% partial RoPE.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [ShortConv](/llm-architecture-gallery/shortconv/) [GQA](/llm-architecture-gallery/gqa/) [SWA](/llm-architecture-gallery/swa/) [Gated Attention](/llm-architecture-gallery/gated-attention/) [QK-Norm](/llm-architecture-gallery/qk-norm/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings) [SiLU](/llms-from-scratch/ch04/11_silu/)

### Nanbeige 4.3 (33B)
 by BOSS Zhipin 🇨🇳

Dense model for coding and tool-use agents, with a 52-layer Llama-style decoder and a 524,288-token context.

[Fact sheet](/llm-architecture-gallery/models/nanbeige-4-3-33b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=nanbeige-4-3-33b)

Show details

[config.json](https://huggingface.co/Nanbeige/Nanbeige4.3-33B/blob/main/config.json)

Scale
33B parameters

Context (tokens)
524,288

Vocabulary
166,912 (~167k)

License
Apache License 2.0

Model release date
2026-10-24

Decoder type
Dense

Attention
GQA with RoPE

Layer mix
52 GQA

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
208 KiB · High

Key detail
Uses 52 distinct decoder layers with 56 query heads, 8 KV heads, and untied input and output embeddings.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [GQA](/llm-architecture-gallery/gqa/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings) [SiLU](/llms-from-scratch/ch04/11_silu/)

### Domyn Edge (3.93B)
 by Domyn 🇮🇹

Domyn Edge uses wider heads in its global attention layers. Domyn trained it on sequences up to 1,048,576 tokens and recommends 262,144 for inference.

[Fact sheet](/llm-architecture-gallery/models/domyn-edge-3-93b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=domyn-edge-3-93b)

Show details

[config.json](https://huggingface.co/domyn/Domyn-Edge-Base/blob/main/config.json) [License](https://www.apache.org/licenses/LICENSE-2.0)

Scale
3.93B parameters

Context (tokens)
262,144

Vocabulary
115,272 (~115k)

License
Apache License 2.0

Model release date
2026-10-20

Decoder type
Dense

Attention
GQA with 32 query heads and 8 KV heads. Local layers use 64-dimensional heads with RoPE and look back 1,024 tokens. Global layers use 256-dimensional heads and NoPE.

Layer mix
24 sliding-window + 12 global GQA

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
144 KiB · Moderate

Key detail
The 2,560-wide decoder uses tied embeddings and a 9,728-wide SwiGLU feed-forward layer. Each block applies RMSNorm before and after both sublayers. QK-Norm learns a scale for keys only.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [GQA](/llm-architecture-gallery/gqa/) [SWA](/llm-architecture-gallery/swa/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings) [NoPE](/llm-architecture-gallery/nope/) [QK-Norm](/llm-architecture-gallery/qk-norm/) [SiLU](/llms-from-scratch/ch04/11_silu/)

### MiniMax M3.1-Flash (428B)
 by MiniMax 🇨🇳

MiniMax M3 successor with sparse attention in all 60 decoder layers, quantization-aware training, and a DSpark draft head for speculative decoding.

[Fact sheet](/llm-architecture-gallery/models/minimax-m3-1-flash-428b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=minimax-m3-1-flash-428b)

Show details

[config.json](https://huggingface.co/MiniMaxAI/MiniMax-M3.1-Flash/blob/main/config.json) [License](https://huggingface.co/MiniMaxAI/MiniMax-M3.1-Flash/blob/main/LICENSE) [Tech report](https://arxiv.org/abs/2606.13392)

Scale
428B total, 23B active (5.4% active)

Context (tokens)
1,048,576

License
MiniMax Community License

Model release date
2026-10-19

Decoder type
Sparse MoE

Attention
GQA with QK-Norm and MiniMax Sparse Attention

Layer mix
60 MiniMax Sparse Attention; 3 dense FFN + 57 MoE

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
120 KiB · Moderate

Key detail
All 60 layers use sparse attention; the first 3 retain dense FFNs, while the remaining 57 route to 4 of 128 experts plus 1 shared expert per token.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [GQA](/llm-architecture-gallery/gqa/) [QK-Norm](/llm-architecture-gallery/qk-norm/) [MoE](/llm-architecture-gallery/moe/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings) [SiLU](/llms-from-scratch/ch04/11_silu/)

### Recursive Flint (40B-A2.5B)
 by Recursive 🇺🇸

Recursive's coding model uses two dense FFN layers followed by 47 MoE layers. The active-parameter count includes the output head.

[Fact sheet](/llm-architecture-gallery/models/recursive-flint-40b-a2-5b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=recursive-flint-40b-a2-5b)

Show details

[config.json](https://huggingface.co/RecursiveSI/flint/blob/main/config.json) [Tech report](https://recursive.com/updates/introducing-recursive-flint)

Scale
39.8B total, 2.5B active (6.3% active)

Context (tokens)
262,144 configured; 512k supported

Vocabulary
150,144

License
Apache License 2.0

Model release date
2026-10-18

Decoder type
Sparse MoE

Attention
GQA with QK-Norm, learned attention sinks, and sliding-window/global attention

Layer mix
35 sliding-window + 14 global GQA

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
98 KiB · Moderate

Key detail
Uses top-6 routing over 256 experts plus one shared expert, with RoPE in local layers, NoPE in global layers, and a local window covering the current token and 512 preceding tokens.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [GQA](/llm-architecture-gallery/gqa/) [SWA](/llm-architecture-gallery/swa/) [MoE](/llm-architecture-gallery/moe/) [QK-Norm](/llm-architecture-gallery/qk-norm/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings) [NoPE](/llm-architecture-gallery/nope/) [SiLU](/llms-from-scratch/ch04/11_silu/)

### DeepSeek-V4.1-Flash-1017 (552B)
 by DeepSeek 🇨🇳

The October 17 checkpoint uses a 20-layer causal encoder and a 20-layer decoder with CSA2 cache sharing and Engram memory. The figure shows the text backbone.

[Fact sheet](/llm-architecture-gallery/models/deepseek-v4-1-flash-1017/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=deepseek-v4-1-flash-1017)

Show details

[config.json](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1017/blob/main/config.json) [License](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1017/blob/main/LICENSE) [Tech report](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash/blob/main/DeepSeek_V41_Tech_Report.pdf)

Scale
552B backbone + 196B Engram; 8B active prefill, 16B active decode (2.9% of backbone)

Context (tokens)
1,048,576

Vocabulary
129,280

License
MIT License

Model release date
2026-10-17

Decoder type
Sparse MoE (causal encoder-decoder)

Attention
MLA-style CSA2 + SWA with cross-layer KV and sparse-index reuse

Layer mix
20 encoder + 20 decoder layers; 2 SWA-only + 38 CSA2/SWA

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
3.125 KiB (growing global cache only) · Very low

Key detail
Decoder global KV comes from final encoder states. Single-Pass mHC mixes four residual streams around each attention and MoE sublayer. The three draft layers implement DSpark.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [mHC](/llm-architecture-gallery/mhc/) [KV Sharing](/llm-architecture-gallery/kv-sharing/) [SWA](/llm-architecture-gallery/swa/) [MoE](/llm-architecture-gallery/moe/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings) [SiLU](/llms-from-scratch/ch04/11_silu/)

### Dory1.0 (4B)
 by NVIDIA 🇺🇸

NVIDIA's dense looped transformer applies a shared 20-block core twice between 8-block input and output stacks, using normalized GPT (nGPT) residual updates.

[Fact sheet](/llm-architecture-gallery/models/dory1-0-4b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=dory1-0-4b)

Show details

[config.json](https://huggingface.co/nvidia/NVIDIA-Nemotron-Labs-Dory1.0-4B-BF16/blob/main/config.json) [License](https://openmdw.ai/license/1-1/)

Scale
4B parameters

Context (tokens)
262,144

Vocabulary
131,072 (~131k)

License
OpenMDW 1.1

Model release date
2026-10-16

Decoder type
Dense

Attention
Gated GQA; 3:1 sliding-window/full, RoPE

Layer mix
8 input + 20 shared × 2 passes + 8 output (56 applications)

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
224 KiB · High

Key detail
Reinjects the input-stack output before each recurrent pass. The 36 distinct blocks give 56 block applications by default, with L2-normalized residual updates and a 1,024-token attention window.

Related concepts

[Looped Transformer](/llm-architecture-gallery/looped-depth-sharing/) [GQA](/llm-architecture-gallery/gqa/) [SWA](/llm-architecture-gallery/swa/) [Gated Attention](/llm-architecture-gallery/gated-attention/) [QK-Norm](/llm-architecture-gallery/qk-norm/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings) [SiLU](/llms-from-scratch/ch04/11_silu/)

### Reflection Beam (501B)
 by Reflection 🇺🇸

Text-only MoE decoder with three dense FFN layers followed by 49 expert layers. Each MoE layer activates 8 of 256 experts without a shared expert.

[Fact sheet](/llm-architecture-gallery/models/reflection-beam-501b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=reflection-beam-501b)

Show details

[config.json](https://huggingface.co/reflection/Beam-1.0-501B-A23B/blob/main/config.json) [License](https://huggingface.co/reflection/Beam-1.0-501B-A23B/blob/main/LICENSE)

Scale
501.3B total, 23.4B active (4.7% active)

Context (tokens)
1,048,576

Vocabulary
151,936 (~152k)

License
Apache License 2.0

Model release date
2026-10-16

Decoder type
Sparse MoE

Attention
Gated GQA with QK-Norm and sliding-window/global attention

Layer mix
43 sliding-window + 9 global GQA

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
208 KiB · High

Key detail
Combines 512-token local RoPE attention with global NoPE and query scaling. Uses sandwich RMSNorm, depth-scaled residuals, and a final logit softcap of 30.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [GQA](/llm-architecture-gallery/gqa/) [SWA](/llm-architecture-gallery/swa/) [Gated Attention](/llm-architecture-gallery/gated-attention/) [MoE](/llm-architecture-gallery/moe/) [QK-Norm](/llm-architecture-gallery/qk-norm/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings) [NoPE](/llm-architecture-gallery/nope/) [SiLU](/llms-from-scratch/ch04/11_silu/)

### Muse Spark Open (816B-A42B)
 by Meta 🇺🇸

Meta's multimodal MoE model combines 62 latent-expert blocks with gated GQA, local-only RoPE, global NoPE, and learned residual gates; the figure focuses on the text decoder.

[Fact sheet](/llm-architecture-gallery/models/muse-spark-open-816b-a42b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=muse-spark-open-816b-a42b)

Show details

[config.json](https://huggingface.co/meta-models/Muse-Spark-Open-816B-A42B/blob/main/config.json) [License](https://huggingface.co/meta-models/Muse-Spark-Open-816B-A42B/blob/main/LICENSE.md)

Scale
816B total, 42B active (5.1% active)

Context (tokens)
1,048,576

Vocabulary
202,048 (~202k)

License
Muse Model License

Model release date
2026-10-15

Decoder type
Sparse MoE

Attention
Gated GQA with scaleless QK-Norm, local-only RoPE, global NoPE, and 3:1 sliding-window/global attention

Layer mix
46 sliding-window + 16 global gated GQA

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
248 KiB · High

Key detail
Selects 8 of 256 experts, compresses the expert path from 8,192 to 4,096 dimensions, normalizes each expert output before combining, and uses no shared expert.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [MoE](/llm-architecture-gallery/moe/) [LatentMoE](/llm-architecture-gallery/latent-moe/) [GQA](/llm-architecture-gallery/gqa/) [Gated Attention](/llm-architecture-gallery/gated-attention/) [SWA](/llm-architecture-gallery/swa/) [QK-Norm](/llm-architecture-gallery/qk-norm/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings) [NoPE](/llm-architecture-gallery/nope/) [SiLU](/llms-from-scratch/ch04/11_silu/)

### Nemotron 3.5 Super VL (120B-A12B)
 by NVIDIA 🇺🇸

NVIDIA's vision-language model extends the Nemotron 3 Super backbone with C-RADIO vision encoding and shared-weight multi-token prediction. The figure shows the language backbone, with the vision encoder and MTP omitted.

[Fact sheet](/llm-architecture-gallery/models/nemotron-3-5-super-vl-120b-a12b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=nemotron-3-5-super-vl-120b-a12b)

Show details

[config.json](https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Super-VL-120B-A12B-NVFP4/blob/main/config.json) [License](https://openmdw.ai/license/1-1/) [Tech report](https://research.nvidia.com/labs/nemotron/files/NVIDIA-Nemotron-3.5-Super-and-Lightning-Technical-Report.pdf)

Scale
120B total, 12B active (10% active)

Context (tokens)
1,048,576

Vocabulary
131,072

License
OpenMDW 1.1

Model release date
2026-10-15

Decoder type
Hybrid MoE

Attention
Mostly Mamba-2 with eight GQA layers using NoPE

Layer mix
8 GQA + 40 Mamba-2 + 40 LatentMoE; GQA + MoE MTP predictor

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
8 KiB · Very low

Key detail
Routes each token to 22 of 512 experts in a 1,024-dimensional latent space, alongside one shared expert at the full 4,096-dimensional width.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [GQA](/llm-architecture-gallery/gqa/) [MoE](/llm-architecture-gallery/moe/) [LatentMoE](/llm-architecture-gallery/latent-moe/) [Hybrid Attention](/llm-architecture-gallery/hybrid-attention/) [MTP](/llm-architecture-gallery/mtp/) [NoPE](/llm-architecture-gallery/nope/)

### Ling 3.1 Flash (560B)
 by InclusionAI 🇨🇳

Hybrid MoE that extends Ling 3.0 Flash to 72 layers, with seven Kimi Delta Attention layers for every gated MLA layer.

[Fact sheet](/llm-architecture-gallery/models/ling-3-1-flash/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=ling-3-1-flash)

Show details

[config.json](https://huggingface.co/inclusionAI/Ling-3.1-flash/blob/main/config.json) [Tech report](https://huggingface.co/inclusionAI/Ling-3.1-flash)

Scale
560B total, 25B active (4.5% active)

Context (tokens)
1M reported; 262,144 in config

Vocabulary
157,184 (~157k)

License
MIT License

Model release date
2026-10-13

Decoder type
Sparse hybrid

Attention
7:1 Kimi Delta Attention and gated MLA

Layer mix
63 Kimi Delta Attention + 9 gated MLA + 1 MTP layer

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
10.125 KiB · Very low

Key detail
Uses four initial dense FFN layers, top-8 routing over 512 experts plus one shared expert, and MLA with a 1,536-dimensional query bottleneck and 512-dimensional KV latent.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [MLA](/llm-architecture-gallery/mla/) [Gated Attention](/llm-architecture-gallery/gated-attention/) [Hybrid Attention](/llm-architecture-gallery/hybrid-attention/) [ShortConv](/llm-architecture-gallery/shortconv/) [MoE](/llm-architecture-gallery/moe/) [MTP](/llm-architecture-gallery/mtp/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings)

### Kolibri-1 (78B)
 by Aleph Alpha 🇩🇪

Aleph Alpha's German-English reasoning model uses 50 MoE blocks with a 4:1 mix of sliding-window and global GQA.

[Fact sheet](/llm-architecture-gallery/models/kolibri-1-78b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=kolibri-1-78b)

Show details

[config.json](https://huggingface.co/Aleph-Alpha/Kolibri-1/blob/main/config.json) [Tech report](https://aleph-alpha.com/downloads/tech-report.pdf)

Scale
78B total, 3.46B active (4.4% active)

Context (tokens)
262,144 native; 1,048,576 extrapolated

Vocabulary
128,000

License
Apache License 2.0

Model release date
2026-10-03

Decoder type
Sparse MoE

Attention
GQA with QK-Norm and 4:1 sliding-window/global attention

Layer mix
40 sliding-window + 10 global GQA

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
100 KiB · Moderate

Key detail
Uses top-6 routing over 384 experts plus one shared expert, with sandwich RMSNorm, RoPE in local layers, and NoPE in global layers.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [GQA](/llm-architecture-gallery/gqa/) [SWA](/llm-architecture-gallery/swa/) [MoE](/llm-architecture-gallery/moe/) [QK-Norm](/llm-architecture-gallery/qk-norm/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings) [NoPE](/llm-architecture-gallery/nope/) [SiLU](/llms-from-scratch/ch04/11_silu/)

### Naive-N0.5-Flash (309B)
 by NaiveAI 🇨🇳

MiMo-V2.5-derived sparse MoE that replaces its global attention layers with GQA-based DeepSeek Sparse Attention for a native 1M-token context.

[Fact sheet](/llm-architecture-gallery/models/naive-n0-5-flash-309b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=naive-n0-5-flash-309b)

Show details

[config.json](https://huggingface.co/NaiveAI/Naive-N0.5-Flash/blob/main/config.json) [License](https://huggingface.co/NaiveAI/Naive-N0.5-Flash/blob/main/LICENSE) [Tech report](https://naive.ai/en/research/)

Scale
309B total, 15.5B active (5.0% active)

Context (tokens)
1,048,576

Vocabulary
152,576 (~152k)

License
MIT License

Model release date
2026-09-27

Decoder type
Sparse MoE

Attention
GQA with sliding-window attention and DeepSeek Sparse Attention

Layer mix
39 sliding-window + 9 GQA/DSA

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
219.75 KiB · High

Key detail
Pairs a 128-token local window with top-2,048 DSA selection, four DSA KV heads, and a 16-head indexer. Uses 256 routed experts with top-8 routing and no full-attention layers.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [GQA](/llm-architecture-gallery/gqa/) [SWA](/llm-architecture-gallery/swa/) [DSA](/llm-architecture-gallery/deepseek-sparse-attention/) [MoE](/llm-architecture-gallery/moe/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings) [SiLU](/llms-from-scratch/ch04/11_silu/)

### Ember-1 (2.8T)
 by Fireworks AI 🇺🇸

Fireworks' Kimi K3 derivative, post-trained for shorter reasoning traces. Architecture details follow the published Kimi K3 base model; the diagram focuses on its text backbone.

[Fact sheet](/llm-architecture-gallery/models/ember-1/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=ember-1)

Show details

[Kimi K3 base config](https://huggingface.co/moonshotai/Kimi-K3/blob/main/config.json) [Tech report](https://fireworks.ai/blog/ember-1)

Scale
2.8T total, 104B active (3.7% active)

Context (tokens)
1,048,576

License
N/A

Model release date
2026-09-23

Decoder type
Sparse hybrid

Attention
3:1 Kimi Delta Attention and Gated MLA with NoPE

Layer mix
69 KDA + 24 Gated MLA

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
27 KiB · Low

Key detail
Inherits Kimi K3's eight Block Attention Residual groups and Stable LatentMoE, with one dense layer followed by 92 MoE layers.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [NoPE](/llm-architecture-gallery/nope/) [MLA](/llm-architecture-gallery/mla/) [Gated Attention](/llm-architecture-gallery/gated-attention/) [Hybrid Attention](/llm-architecture-gallery/hybrid-attention/) [ShortConv](/llm-architecture-gallery/shortconv/) [Attention Residuals](/llm-architecture-gallery/attention-residuals/) [LatentMoE](/llm-architecture-gallery/latent-moe/) [MoE](/llm-architecture-gallery/moe/)

### AliceAI-Foundation (80B-A3B-Base)
 by Yandex 🇷🇺

Yandex's AliceAI base model repeats a group of three Kimi Delta Attention layers and one gated grouped-query attention layer 12 times. All 48 layers use a mixture of experts.

[Fact sheet](/llm-architecture-gallery/models/aliceai-foundation-80b-a3b-base/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=aliceai-foundation-80b-a3b-base)

Show details

[config.json](https://huggingface.co/yandex/AliceAI-Foundation-80B-A3B-Base/blob/main/config.json) [License](https://www.apache.org/licenses/LICENSE-2.0) [Tech report](https://arxiv.org/abs/2611.34529)

Scale
80B total, 3B active (3.8% active)

Context (tokens)
262,144

Vocabulary
129,024

License
Apache License 2.0

Model release date
2026-09-21

Decoder type
Sparse hybrid

Attention
Kimi Delta Attention and gated GQA with 16 query heads and 2 KV heads

Layer mix
36 Kimi Delta Attention + 12 gated GQA, plus 1 MTP layer

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
24 KiB · Very low

Key detail
Block Attention Residuals let each group of layers learn how much to draw from earlier blocks. Each MoE layer selects 10 of 512 routed experts and one shared expert per token.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [Hybrid Attention](/llm-architecture-gallery/hybrid-attention/) [GQA](/llm-architecture-gallery/gqa/) [Gated Attention](/llm-architecture-gallery/gated-attention/) [Attention Residuals](/llm-architecture-gallery/attention-residuals/) [MoE](/llm-architecture-gallery/moe/) [MTP](/llm-architecture-gallery/mtp/)

### Xiaomi MiMo-V2.6-Flash-RL (309B)
 by Xiaomi 🇨🇳

Omnimodal sparse MoE model with the MiMo-V2.5 text backbone and mixed-domain reinforcement learning. The release includes three native MTP layers and a separate five-layer DFlash drafter.

[Fact sheet](/llm-architecture-gallery/models/xiaomi-mimo-v2-6-flash-rl-309b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=xiaomi-mimo-v2-6-flash-rl-309b)

Show details

[config.json](https://huggingface.co/XiaomiMiMo/MiMo-V2.6-Flash-RL/blob/main/config.json) [Tech report](https://huggingface.co/XiaomiMiMo/MiMo-V2.6-Flash-RL/resolve/main/MiMo_V2_6_technical_report.pdf)

Scale
309B total, 15B active (4.9% active)

Context (tokens)
1,048,576

Vocabulary
152,576 (~152k)

License
MIT License

Model release date
2026-09-21

Decoder type
Sparse omnimodal MoE

Attention
GQA with sliding-window/global attention

Layer mix
39 sliding-window + 9 global

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
217.5 KiB · High

Key detail
Uses 256 routed experts with top-8 routing, one dense prefix layer, no shared experts, and a 128-token sliding window.

Implementation note
Both sliding-window and global attention multiply the projected values by 0.707 before caching them.  [GitHub issue #1140](https://github.com/rasbt/LLMs-from-scratch/issues/1140)

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [GQA](/llm-architecture-gallery/gqa/) [SWA](/llm-architecture-gallery/swa/) [MoE](/llm-architecture-gallery/moe/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings) [SiLU](/llms-from-scratch/ch04/11_silu/) [MTP](/llm-architecture-gallery/mtp/)

### Xiaomi MiMo-V2.6-Pro-RL (1.02T)
 by Xiaomi 🇨🇳

Omnimodal sparse MoE model with the MiMo-V2.5-Pro text backbone and mixed-domain reinforcement learning. The release includes three native MTP layers and a separate five-layer DFlash drafter.

[Fact sheet](/llm-architecture-gallery/models/xiaomi-mimo-v2-6-pro-rl-1-02t/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=xiaomi-mimo-v2-6-pro-rl-1-02t)

Show details

[config.json](https://huggingface.co/XiaomiMiMo/MiMo-V2.6-Pro-RL/blob/main/config.json) [Tech report](https://huggingface.co/XiaomiMiMo/MiMo-V2.6-Pro-RL/resolve/main/MiMo_V2_6_technical_report.pdf)

Scale
1.02T total, 42B active (4.1% active)

Context (tokens)
1,048,576

Vocabulary
152,576 (~152k)

License
MIT License

Model release date
2026-09-21

Decoder type
Sparse omnimodal MoE

Attention
GQA with 6:1 sliding-window/global attention

Layer mix
60 sliding-window + 10 global

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
350 KiB · Very high

Key detail
Uses 384 routed experts with top-8 routing, one dense prefix layer, no shared experts, and a 128-token sliding window.

Implementation note
Both sliding-window and global attention multiply the projected values by 0.612 before caching them.  [GitHub issue #1140](https://github.com/rasbt/LLMs-from-scratch/issues/1140)

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [GQA](/llm-architecture-gallery/gqa/) [SWA](/llm-architecture-gallery/swa/) [MoE](/llm-architecture-gallery/moe/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings) [SiLU](/llms-from-scratch/ch04/11_silu/) [MTP](/llm-architecture-gallery/mtp/)

### Step-5 Preview (600B)
 by StepFun 🇨🇳

StepFun's 92-layer MoE pairs 512-token sliding-window attention with sparse GQA for a 1M-token context window; the figure shows the text decoder.

[Fact sheet](/llm-architecture-gallery/models/step-5-preview-600b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=step-5-preview-600b)

Show details

[config.json (mirror)](https://huggingface.co/SHSLab/Step-5-Preview-BF16/blob/main/config.json) [Tech report](https://www.stepfun.com/step-5-preview)

Scale
600B total, 27B active (4.5% active)

Context (tokens)
1,048,576

Vocabulary
128,896 (~129k)

License
N/A

Model release date
2026-09-20

Decoder type
Sparse MoE

Attention
Gated GQA with QK-Norm and 3:1 sliding-window/sparse attention

Layer mix
69 sliding-window + 23 sparse GQA + 3 MTP layers

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
N/A

Key detail
Uses top-512 sparse indexing with block size 8, 352 routed experts with 8 active plus one shared expert, and MTP-3. The first three and final backbone layers use dense FFNs with intermediate size 13,824.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [GQA](/llm-architecture-gallery/gqa/) [SWA](/llm-architecture-gallery/swa/) [QK-Norm](/llm-architecture-gallery/qk-norm/) [Gated Attention](/llm-architecture-gallery/gated-attention/) [MoE](/llm-architecture-gallery/moe/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings) [SiLU](/llms-from-scratch/ch04/11_silu/) [MTP](/llm-architecture-gallery/mtp/)

### Tencent Hy4-preview (770B-A49B)
 by Tencent 🇨🇳

Tencent's 770B sparse MoE combines gated DeepSeek Sparse Attention, cross-layer index reuse, and four-stream identity Hyper-Connections.

[Fact sheet](/llm-architecture-gallery/models/tencent-hy4-preview-770b-a49b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=tencent-hy4-preview-770b-a49b)

Show details

[config.json](https://huggingface.co/tencent/Hy4-preview/blob/main/config.json) [License](https://huggingface.co/tencent/Hy4-preview/blob/main/LICENSE)

Scale
770B backbone, 49B active (6.4% active); plus 10B MTP

Context (tokens)
1,048,576

Vocabulary
120,832 (~121k)

License
Apache License 2.0

Model release date
2026-08-28

Decoder type
Sparse MoE

Attention
Gated MLA with DeepSeek Sparse Attention and IndexCache

Layer mix
78 gated MLA/DSA + 1 MTP layer

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
93 KiB · Moderate

Key detail
Uses 256 routed experts with 8 routed plus 1 shared expert active per token, a top-2,048 DSA indexer, cross-layer index reuse, and four iHC residual streams.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [mHC](/llm-architecture-gallery/mhc/) [MLA](/llm-architecture-gallery/mla/) [DSA](/llm-architecture-gallery/deepseek-sparse-attention/) [IndexShare](/llm-architecture-gallery/indexshare/) [Gated Attention](/llm-architecture-gallery/gated-attention/) [MoE](/llm-architecture-gallery/moe/) [MTP](/llm-architecture-gallery/mtp/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings) [SiLU](/llms-from-scratch/ch04/11_silu/)

### GLM-5.3-Flash (320B)
 by Z.ai 🇨🇳

Natively multimodal GLM refresh, previously previewed as Ox Alpha, that replaces most MLA/DSA layers with Kimi Delta Attention and adds four-stream mHC.

[Fact sheet](/llm-architecture-gallery/models/glm-5-3-flash/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=glm-5-3-flash)

Show details

[config.json](https://huggingface.co/zai-org/GLM-5.3-Flash/blob/main/config.json) [License](https://huggingface.co/zai-org/GLM-5.3-Flash/blob/main/LICENSE) [Tech report](https://arxiv.org/pdf/2602.15763)

Scale
320B total, 18B active (5.6% active)

Context (tokens)
1,048,576

Vocabulary
154,880 (~155k)

License
MIT License

Model release date
2026-08-26

Decoder type
Sparse hybrid

Attention
3:1 Kimi Delta Attention (Q/K L2 normalization) and MLA with DeepSeek Sparse Attention

Layer mix
34 KDA + 11 MLA/DSA + 1 MTP layer

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
11.6875 KiB · Very low

Key detail
Mixes 34 Kimi Delta Attention layers with 11 MLA/DSA layers and routes residuals through four mHC streams.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [Hybrid Attention](/llm-architecture-gallery/hybrid-attention/) [ShortConv](/llm-architecture-gallery/shortconv/) [MLA](/llm-architecture-gallery/mla/) [DSA](/llm-architecture-gallery/deepseek-sparse-attention/) [NoPE](/llm-architecture-gallery/nope/) [mHC](/llm-architecture-gallery/mhc/) [MoE](/llm-architecture-gallery/moe/) [MTP](/llm-architecture-gallery/mtp/)

### Qwen3.8-Flash-Next (125B-A6B)
 by Alibaba Cloud 🇨🇳

Experimental vision-language MoE whose text backbone combines Gated DeltaNet, micro-block QSA, four-branch gated residuals, and n-gram embeddings; the figure omits the vision encoder and MTP head.

[Fact sheet](/llm-architecture-gallery/models/qwen3-8-flash-next-125b-a6b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=qwen3-8-flash-next-125b-a6b)

Show details

[config.json](https://huggingface.co/Qwen/Qwen3.8-Flash-Next/blob/main/config.json) [License](https://huggingface.co/Qwen/Qwen3.8-Flash-Next/blob/main/LICENSE) [Tech report](https://github.com/QwenLM/Qwen3.8-Flash-Next/blob/main/tech_report.pdf)

Scale
125B core, 6B active (4.8% active); plus 51B n-gram embeddings and 4B MTP

Context (tokens)
262,144 native (1,000,000 with YaRN)

Vocabulary
248,320 (~248k)

License
Qwen Community License 1.0

Model release date
2026-08-26

Decoder type
Sparse hybrid

Attention
3:1 Gated DeltaNet and Qwen Sparse Attention (QSA)

Layer mix
12 QSA + 36 DeltaNet

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
24 KiB · Very low

Key detail
Replaces full attention with micro-block QSA while using four gated residual branches and a layer-2 n-gram embedding with ~320M rows across 16 hash heads.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [Hybrid Attention](/llm-architecture-gallery/hybrid-attention/) [Qwen Sparse Attention](/llm-architecture-gallery/qwen-sparse-attention/) [Gated Residuals](/llm-architecture-gallery/gated-residuals/) [GQA](/llm-architecture-gallery/gqa/) [Gated Attention](/llm-architecture-gallery/gated-attention/) [PLE](/llm-architecture-gallery/per-layer-embeddings/) [MoE](/llm-architecture-gallery/moe/) [QK-Norm](/llm-architecture-gallery/qk-norm/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings) [SiLU](/llms-from-scratch/ch04/11_silu/) [MTP](/llm-architecture-gallery/mtp/)

### Ornith 1.5 (35B-A3B)
 by Ornith 🇺🇸

Uses the same sparse-hybrid decoder geometry as Qwen3.6 35B-A3B, paired with Ornith's self-improvement training recipe.

[Fact sheet](/llm-architecture-gallery/models/ornith-1-5-35b-a3b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=ornith-1-5-35b-a3b)

Show details

[config.json](https://huggingface.co/ornith-ai/Ornith-1.5-35B-A3B/blob/main/config.json) [Tech report](https://ornith.ai/ornith_1_5.html)

Scale
35B total, 3B active (8.6% active)

Context (tokens)
262,144 native (1,000,000 with YaRN)

Vocabulary
248,320 (~248k)

License
MIT License

Model release date
2026-08-23

Decoder type
Sparse hybrid

Attention
3:1 Gated DeltaNet and Gated Attention

Layer mix
10 gated attention + 30 DeltaNet

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
20 KiB · Very low

Key detail
Matches Qwen3.6 35B-A3B's 40-layer decoder geometry, with 256 routed experts, top-8 routing, and one shared expert. The checkpoint also includes one MTP layer.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [Hybrid Attention](/llm-architecture-gallery/hybrid-attention/) [GQA](/llm-architecture-gallery/gqa/) [Gated Attention](/llm-architecture-gallery/gated-attention/) [QK-Norm](/llm-architecture-gallery/qk-norm/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings) [ShortConv](/llm-architecture-gallery/shortconv/) [SiLU](/llms-from-scratch/ch04/11_silu/) [MoE](/llm-architecture-gallery/moe/) [MTP](/llm-architecture-gallery/mtp/)

### Qwen3.8 (27B)
 by Alibaba Cloud 🇨🇳

Dense 27B native vision-language model with a 64-layer Gated DeltaNet and Gated Attention language backbone; the figure omits the vision encoder and MTP head.

[Fact sheet](/llm-architecture-gallery/models/qwen3-8-27b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=qwen3-8-27b)

Show details

[config.json](https://huggingface.co/Qwen/Qwen3.8-27B/blob/main/config.json) [License](https://huggingface.co/Qwen/Qwen3.8-27B/blob/main/LICENSE)

Scale
27B parameters

Context (tokens)
262,144 native (1,000,000 with YaRN)

Vocabulary
248,320 (~248k)

License
Apache License 2.0

Model release date
2026-08-14

Decoder type
Dense hybrid

Attention
3:1 Gated DeltaNet and gated attention with GQA

Layer mix
16 gated attention + 48 DeltaNet

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
64 KiB · Low

Key detail
Uses a 64-layer 3:1 Gated DeltaNet/Gated Attention decoder with partial RoPE and one MTP layer.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [Hybrid Attention](/llm-architecture-gallery/hybrid-attention/) [GQA](/llm-architecture-gallery/gqa/) [Gated Attention](/llm-architecture-gallery/gated-attention/) [QK-Norm](/llm-architecture-gallery/qk-norm/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings) [SiLU](/llms-from-scratch/ch04/11_silu/) [MTP](/llm-architecture-gallery/mtp/)

### Nemotron 3.5 Lightning (30B-A3B)
 by NVIDIA 🇺🇸

NVIDIA's 30B hybrid model keeps 3B parameters active and extends the Nemotron 3 Nano backbone with a 1M-token context window and multi-token prediction.

[Fact sheet](/llm-architecture-gallery/models/nemotron-3-5-lightning-30b-a3b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=nemotron-3-5-lightning-30b-a3b)

Show details

[config.json](https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-NVFP4/blob/main/config.json) [License](https://openmdw.ai/license/1-1/) [Tech report](https://research.nvidia.com/labs/nemotron/files/NVIDIA-Nemotron-3.5-Super-and-Lightning-Technical-Report.pdf)

Scale
30B total, 3B active (10% active)

Context (tokens)
1,048,576

Vocabulary
131,072

License
OpenMDW 1.1

Model release date
2026-08-11

Decoder type
Hybrid MoE

Attention
Mostly Mamba-2 with six GQA layers using NoPE

Layer mix
6 GQA + 23 Mamba-2 + 23 MoE; GQA + MoE MTP predictor

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
6 KiB · Very low

Key detail
Adds a shared GQA-plus-MoE MTP predictor to the 52-layer Nemotron 3 Nano backbone.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [GQA](/llm-architecture-gallery/gqa/) [MoE](/llm-architecture-gallery/moe/) [Hybrid Attention](/llm-architecture-gallery/hybrid-attention/) [MTP](/llm-architecture-gallery/mtp/) [NoPE](/llm-architecture-gallery/nope/)

### Muse Glimmer (30B)
 by Meta 🇺🇸

Meta's dense 29.6B multimodal model combines a 52-layer sandwich-norm decoder with gated GQA and a separate perception encoder; the figure focuses on the text backbone.

[Fact sheet](/llm-architecture-gallery/models/muse-glimmer-30b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=muse-glimmer-30b)

Show details

[config.json](https://huggingface.co/meta-models/Muse-Glimmer-30B/blob/main/config.json) [License](https://huggingface.co/meta-models/Muse-Glimmer-30B/blob/main/LICENSE) [Tech report](https://research.meta.ai/static/muse-glimmer-methodology)

Scale
29.6B parameters (including perception encoder)

Context (tokens)
131,072+

Vocabulary
202,048 (~202k)

License
Apache License 2.0

Model release date
2026-08-10

Decoder type
Dense

Attention
Gated GQA with scaleless QK-Norm, local-only RoPE, global NoPE, and 3:1 sliding-window/global attention

Layer mix
39 sliding-window + 13 global gated GQA

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
52 KiB · Low

Key detail
Applies RoPE only in 2,048-token local layers, uses NoPE in global layers, and gates the attention output before projection.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [GQA](/llm-architecture-gallery/gqa/) [QK-Norm](/llm-architecture-gallery/qk-norm/) [SWA](/llm-architecture-gallery/swa/) [Gated Attention](/llm-architecture-gallery/gated-attention/) [NoPE](/llm-architecture-gallery/nope/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings) [SiLU](/llms-from-scratch/ch04/11_silu/)

### Ling 3.0 Flash (124B)
 by InclusionAI 🇨🇳

Hybrid MoE that alternates five Kimi Delta Attention layers with one gated MLA layer.

[Fact sheet](/llm-architecture-gallery/models/ling-3-0-flash/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=ling-3-0-flash)

Show details

[config.json](https://huggingface.co/inclusionAI/Ling-3.0-flash/blob/main/config.json) [Tech report](https://huggingface.co/inclusionAI/Ling-3.0-flash)

Scale
124B total, 5.1B active (4.1% active)

Context (tokens)
262,144

Vocabulary
157,184 (~157k)

License
MIT License

Model release date
2026-08-04

Decoder type
Sparse hybrid

Attention
5:1 Kimi Delta Attention and gated MLA

Layer mix
35 Kimi Delta Attention + 7 gated MLA + 1 MTP layer

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
7.875 KiB · Very low

Key detail
Uses fine-grained diagonal KDA gating, top-8 routing over 512 experts plus one shared expert, and one MTP layer.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [MLA](/llm-architecture-gallery/mla/) [Gated Attention](/llm-architecture-gallery/gated-attention/) [Hybrid Attention](/llm-architecture-gallery/hybrid-attention/) [ShortConv](/llm-architecture-gallery/shortconv/) [MoE](/llm-architecture-gallery/moe/) [MTP](/llm-architecture-gallery/mtp/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings)

### Kimi K3 (2.8T)
 by Moonshot AI 🇨🇳

2.8T sparse hybrid that combines a 3:1 KDA and Gated MLA stack with Block Attention Residuals and Stable LatentMoE. It is also native multimodal, but the figure focuses on the text portion.

[Fact sheet](/llm-architecture-gallery/models/kimi-k3/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=kimi-k3)

Show details

[config.json](https://huggingface.co/moonshotai/Kimi-K3/blob/main/config.json) [License](https://huggingface.co/moonshotai/Kimi-K3/blob/main/LICENSE) [Tech report](https://github.com/MoonshotAI/Kimi-K3/blob/main/k3_tech_report.pdf)

Scale
2.8T total, 104B active (3.7% active)

Context (tokens)
1,048,576

License
Kimi K3 License

Model release date
2026-07-27

Decoder type
Sparse hybrid

Attention
3:1 Kimi Delta Attention and Gated MLA with NoPE

Layer mix
69 KDA + 24 Gated MLA

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
27 KiB · Low

Key detail
Uses eight Block Attention Residual groups and Stable LatentMoE with 16 of 896 routed experts active per token.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [NoPE](/llm-architecture-gallery/nope/) [MLA](/llm-architecture-gallery/mla/) [Gated Attention](/llm-architecture-gallery/gated-attention/) [Hybrid Attention](/llm-architecture-gallery/hybrid-attention/) [ShortConv](/llm-architecture-gallery/shortconv/) [Attention Residuals](/llm-architecture-gallery/attention-residuals/) [LatentMoE](/llm-architecture-gallery/latent-moe/) [MoE](/llm-architecture-gallery/moe/)

### Instella-MoE (16B-A3B)
 by AMD 🇺🇸

Instella-MoE adds a sigmoid output gate to DeepSeek-style multi-head latent attention. After one dense layer, each of its 26 MoE layers uses two shared experts and six of 64 routed experts per token.

[Fact sheet](/llm-architecture-gallery/models/instella-moe-16b-a3b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=instella-moe-16b-a3b)

Show details

[Base config.json](https://huggingface.co/amd/Instella-MoE-16B-A3B-Base/blob/main/config.json) [License](https://huggingface.co/amd/Instella-MoE-16B-A3B-Base/blob/main/LICENSE) [Tech report](https://arxiv.org/abs/2609.00791)

Scale
16B total, 2.8B active (17.5% active)

Context (tokens)
65,536

Vocabulary
128,896

License
Research-Only RAIL Model License

Model release date
2026-07-24

Decoder type
Sparse MoE

Attention
Gated MLA with partial RoPE

Layer mix
27 gated MLA (1 dense FFN + 26 MoE)

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
28.6875 KiB (compact MLA cache) · Low

Key detail
FarSkip-Collective feeds the full block input directly to the experts. The next layer can start attention once the attention and shared-expert outputs have been added to the residual, while the routed outputs are still being combined.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [MLA](/llm-architecture-gallery/mla/) [Gated Attention](/llm-architecture-gallery/gated-attention/) [MoE](/llm-architecture-gallery/moe/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings) [SiLU](/llms-from-scratch/ch04/11_silu/)

### Solar Open 2 (250B)
 by Upstage 🇰🇷

Upstage's sparse hybrid alternates one gated GQA layer with three Kimi Delta Attention layers and reaches a 1M-token context without positional embeddings.

[Fact sheet](/llm-architecture-gallery/models/solar-open-2/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=solar-open-2)

Show details

[config.json](https://huggingface.co/upstage/Solar-Open2-250B/blob/main/config.json) [License](https://huggingface.co/upstage/Solar-Open2-250B/blob/main/LICENSE) [Tech report](https://huggingface.co/upstage/Solar-Open2-250B/blob/main/Solar_Open_2_Tech_Report.pdf)

Scale
250B total, 15B active (6% active)

Context (tokens)
1,048,576

Vocabulary
196,608 (~197k)

License
Upstage Solar License

Model release date
2026-07-22

Decoder type
Sparse hybrid

Attention
3:1 Kimi Delta Attention and gated GQA with NoPE

Layer mix
12 gated GQA + 36 Kimi Delta Attention

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
48 KiB · Low

Key detail
Uses a repeating gated-GQA/KDA hybrid stack, kernel-4 ShortConv in KDA, and top-8 routing over 320 experts plus one shared expert.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [GQA](/llm-architecture-gallery/gqa/) [Gated Attention](/llm-architecture-gallery/gated-attention/) [Hybrid Attention](/llm-architecture-gallery/hybrid-attention/) [ShortConv](/llm-architecture-gallery/shortconv/) [NoPE](/llm-architecture-gallery/nope/) [MoE](/llm-architecture-gallery/moe/) [SiLU](/llms-from-scratch/ch04/11_silu/)

### Antares (1B)
 by Cisco 🇺🇸

Cisco Foundation AI's compact terminal agent uses a dense Granite 4.0 backbone and is post-trained with SFT and GRPO for vulnerability localization.

[Fact sheet](/llm-architecture-gallery/models/antares-1b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=antares-1b)

Show details

[config.json](https://huggingface.co/fdtn-ai/antares-1b/blob/main/config.json) [Tech report](https://cisco-foundation-ai.github.io/antares/technical-report.pdf)

Scale
1B parameters

Context (tokens)
131,072

Vocabulary
100,352

License
Apache License 2.0

Model release date
2026-07-21

Decoder type
Dense

Attention
GQA with RoPE

Layer mix
40 GQA

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
80 KiB · Moderate

Key detail
Retains Granite 4.0's MuP scaling multipliers and tied input/output embeddings, then adds SFT and GRPO for terminal-based vulnerability localization.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [GQA](/llm-architecture-gallery/gqa/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings) [SiLU](/llms-from-scratch/ch04/11_silu/)

### Laguna S 2.1 (118B)
 by Poolside 🇺🇸

Poolside's 118B sparse MoE scales the Laguna XS recipe to 48 layers and 1M context while activating about 8B parameters per token.

[Fact sheet](/llm-architecture-gallery/models/laguna-s-2-1/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=laguna-s-2-1)

Show details

[config.json](https://huggingface.co/poolside/Laguna-S-2.1/blob/main/config.json) [License](https://huggingface.co/poolside/Laguna-S-2.1/blob/main/LICENSE.md) [Tech report](https://poolside.ai/blog/introducing-laguna-s-2-1)

Scale
118B total, 8B active (6.8% active)

Context (tokens)
1,048,576

Vocabulary
100,352 (~100k)

License
OpenMDW License 1.1

Model release date
2026-07-21

Decoder type
Sparse MoE

Attention
Gated GQA with QK-Norm and 3:1 sliding-window/global attention

Layer mix
36 sliding-window + 12 global GQA

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
192 KiB · High

Key detail
Uses 256 routed experts with top-10 routing plus one shared expert, a dense first layer, and per-layer query-head counts.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [GQA](/llm-architecture-gallery/gqa/) [QK-Norm](/llm-architecture-gallery/qk-norm/) [SWA](/llm-architecture-gallery/swa/) [MoE](/llm-architecture-gallery/moe/) [Attention Budgeting](/llm-architecture-gallery/attention-budgeting/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings)

### Motif 3 Beta (314B)
 by Motif Technologies 🇰🇷

Large sparse MoE that combines Grouped Differential Latent Attention, per-expert PolyNorm, and modified mHC in a 53-layer decoder.

[Fact sheet](/llm-architecture-gallery/models/motif-3-beta/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=motif-3-beta)

Show details

[config.json](https://huggingface.co/Motif-Technologies/Motif-3-Beta/blob/main/config.json) [License](https://huggingface.co/Motif-Technologies/Motif-3-Beta/blob/main/README.md#license)

Scale
314B total, 13B active (4.1% active)

Context (tokens)
262,144

Vocabulary
220,160 (~220k)

License
Motif Technologies Non-Commercial License

Model release date
2026-07-21

Decoder type
Sparse MoE

Attention
GDLA with MLA-style latent projections, RoPE, and 3:1 sliding-window/full attention

Layer mix
39 sliding-window + 14 full GDLA

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
530 KiB · Very high

Key detail
Routes each token through 8 of 384 experts plus one shared expert, with per-expert PolyNorm and a 3:1 sliding-window/full GDLA pattern. A one-layer MTP head drafts candidate tokens for the decoder to verify.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [MLA](/llm-architecture-gallery/mla/) [SWA](/llm-architecture-gallery/swa/) [mHC](/llm-architecture-gallery/mhc/) [MoE](/llm-architecture-gallery/moe/) [PolyNorm](/llm-architecture-gallery/polynorm/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings) [MTP](/llm-architecture-gallery/mtp/)

### Nanbeige 4.2 (3B)
 by BOSS Zhipin 🇨🇳

Compact agentic model that runs the same 22-layer dense transformer stack twice, resulting in 44 transformer blocks (layers) without duplicating the layer weights.

[Fact sheet](/llm-architecture-gallery/models/nanbeige-4-2-3b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=nanbeige-4-2-3b)

Show details

[config.json](https://huggingface.co/Nanbeige/Nanbeige4.2-3B/blob/main/config.json) [Tech report](https://huggingface.co/Nanbeige/Nanbeige4.2-3B/blob/main/Nanbeige42_report.pdf)

Scale
4B total, 3B non-embedding

Context (tokens)
262,144

Vocabulary
166,144 (~166k)

License
Apache License 2.0

Model release date
2026-07-21

Decoder type
Dense

Attention
GQA with RoPE

Layer mix
22 shared GQA layers × 2 passes

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
176 KiB · High

Key detail
Reuses the same 22-layer stack for a second pass, giving 44 block applications with 3B non-embedding parameters.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [Looped Transformer](/llm-architecture-gallery/looped-depth-sharing/) [GQA](/llm-architecture-gallery/gqa/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings) [SiLU](/llms-from-scratch/ch04/11_silu/)

### BTL-3 (27B)
 by Bad Theory Labs 🇳🇬

Agent-oriented Qwen3.6-27B derivative that adds a rank-32 LoRA adapter for coding, structured tool use, and long multi-turn execution.

[Fact sheet](/llm-architecture-gallery/models/btl-3-27b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=btl-3-27b)

Show details

[adapter_config.json](https://huggingface.co/badtheorylabs/BTL-3/blob/main/adapter_config.json) [License](https://huggingface.co/badtheorylabs/BTL-3/blob/main/LICENSE)

Scale
27B base + 934 MB LoRA adapter

Context (tokens)
262,144

Vocabulary
248,320 (~248k)

License
Apache License 2.0

Model release date
2026-07-20

Decoder type
Dense hybrid

Attention
3:1 Gated DeltaNet and gated attention with GQA

Layer mix
16 gated attention + 48 DeltaNet

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
64 KiB · Low

Key detail
Retains Qwen3.6-27B's 64-layer hybrid stack while adapting its attention, DeltaNet, and FFN projections through rank-32 LoRA. The MTP head ships with the Qwen base model. BTL-3 distributes only the adapter.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [Hybrid Attention](/llm-architecture-gallery/hybrid-attention/) [GQA](/llm-architecture-gallery/gqa/) [Gated Attention](/llm-architecture-gallery/gated-attention/) [QK-Norm](/llm-architecture-gallery/qk-norm/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings) [SiLU](/llms-from-scratch/ch04/11_silu/)

### Inkling (975B)
 by Thinking Machines Lab 🇺🇸

Thinking Machines Lab's native multimodal model combines a 66-layer sparse MoE decoder with a 5:1 mix of local and global GQA.

[Fact sheet](/llm-architecture-gallery/models/inkling/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=inkling)

Show details

[config.json](https://huggingface.co/thinkingmachines/Inkling/blob/main/config.json) [License](https://www.apache.org/licenses/LICENSE-2.0) [Tech report](https://thinkingmachines.ai/news/introducing-inkling/)

Scale
975B total, 41B active (4.2% active)

Context (tokens)
1,048,576

Vocabulary
200,058 (~200k)

License
Apache License 2.0

Model release date
2026-07-15

Decoder type
Sparse MoE

Attention
GQA with QK-Norm and learned relative-position bias in a 5:1 sliding-window/global pattern

Layer mix
55 sliding-window + 11 global GQA

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
484 KiB · Very high

Key detail
Uses learned relative-position bias instead of RoPE and adds four short convolutions to each decoder layer. Thinking Machines also released eight MTP layers.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [QK-Norm](/llm-architecture-gallery/qk-norm/) [GQA](/llm-architecture-gallery/gqa/) [SWA](/llm-architecture-gallery/swa/) [ShortConv](/llm-architecture-gallery/shortconv/) [MoE](/llm-architecture-gallery/moe/) [MTP](/llm-architecture-gallery/mtp/)

### Soofi S (30B-A3B)
 by SOOFI Consortium 🇩🇪

German-English base model that retrains the Nemotron 3 Nano architecture on 26.68T tokens with a fully documented data mixture.

[Fact sheet](/llm-architecture-gallery/models/soofi-s-30b-a3b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=soofi-s-30b-a3b)

Show details

[config.json](https://huggingface.co/Soofi-Project/Soofi-S-Base/blob/main/config.json) [License](https://huggingface.co/Soofi-Project/Soofi-S-Base#license-terms-of-use) [Tech report](https://arxiv.org/abs/2607.09424)

Scale
31.6B total, 3.2B active (10.1% active)

Context (tokens)
1,048,576

License
Custom license (preview)

Model release date
2026-07-10

Decoder type
Hybrid MoE

Attention
Mostly Mamba-2 with 6 GQA layers and no positional embeddings (NoPE)

Layer mix
6 GQA + 23 Mamba-2 + 23 MoE

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
6 KiB · Very low

Key detail
Reuses the Nemotron 3 Nano architecture without modification, isolating the effect of a German-English data and training recipe.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [NoPE](/llm-architecture-gallery/nope/) [GQA](/llm-architecture-gallery/gqa/) [MoE](/llm-architecture-gallery/moe/) [Hybrid Attention](/llm-architecture-gallery/hybrid-attention/)

### Laguna XS 2.1 (33B)
 by Poolside 🇺🇸

Poolside's 33B Laguna refresh extends the sparse MoE architecture to 262k context while keeping about 3B parameters active per token.

[Fact sheet](/llm-architecture-gallery/models/laguna-xs-2-1/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=laguna-xs-2-1)

Show details

[config.json](https://huggingface.co/poolside/Laguna-XS-2.1/blob/main/config.json) [License](https://huggingface.co/poolside/Laguna-XS-2.1/blob/main/LICENSE.md) [Tech report](https://huggingface.co/poolside/Laguna-XS-2.1)

Scale
33B total, 3B active (9.1% active)

Context (tokens)
262,144

Vocabulary
100,352 (~100k)

License
OpenMDW License 1.1

Model release date
2026-07-02

Decoder type
Sparse MoE

Attention
Gated GQA with QK-Norm and 3:1 sliding-window/global attention

Layer mix
30 sliding-window + 10 global GQA

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
160 KiB · Moderate

Key detail
Uses 256 routed experts with top-8 routing plus one shared expert, a dense first layer, and per-layer query-head counts.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [GQA](/llm-architecture-gallery/gqa/) [QK-Norm](/llm-architecture-gallery/qk-norm/) [SWA](/llm-architecture-gallery/swa/) [MoE](/llm-architecture-gallery/moe/) [Attention Budgeting](/llm-architecture-gallery/attention-budgeting/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings)

### GLM-5.2 (744B)
 by Z.ai 🇨🇳

Long-context GLM refresh that keeps the 744B sparse MoE backbone and adds IndexShare for 1M-token DSA inference.

[Fact sheet](/llm-architecture-gallery/models/glm-5-2/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=glm-5-2)

Show details

[config.json](https://huggingface.co/zai-org/GLM-5.2/blob/main/config.json) [Tech report](https://arxiv.org/pdf/2602.15763)

Scale
744B total, 40B active (5.4% active)

Context (tokens)
1,048,576

License
MIT License

Model release date
2026-06-17

Decoder type
Sparse MoE

Attention
MLA with DeepSeek Sparse Attention and IndexShare

Layer mix
78 MLA/DSA

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
93 KiB · Moderate

Key detail
Reuses each full DSA indexer result across the next three layers, making 1M-token sparse attention cheaper. The checkpoint includes one MTP layer.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [MLA](/llm-architecture-gallery/mla/) [DSA](/llm-architecture-gallery/deepseek-sparse-attention/) [IndexShare](/llm-architecture-gallery/indexshare/) [MoE](/llm-architecture-gallery/moe/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings) [MTP](/llm-architecture-gallery/mtp/)

### VibeThinker-3B (3B)
 by Weibo 🇨🇳

Qwen2.5-Coder-based dense reasoner whose gains mainly come from verifier-driven post-training rather than a new block design.

[Fact sheet](/llm-architecture-gallery/models/vibethinker-3b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=vibethinker-3b)

Show details

[config.json](https://huggingface.co/WeiboAI/VibeThinker-3B/blob/main/config.json) [License](https://huggingface.co/WeiboAI/VibeThinker-3B/blob/main/LICENSE) [Tech report](https://arxiv.org/abs/2606.16140)

Scale
3B parameters

Context (tokens)
131,072

Vocabulary
151,936 (~152k)

License
MIT License

Model release date
2026-06-15

Decoder type
Dense

Attention
8:1 GQA with RoPE

Layer mix
36 GQA

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
36 KiB · Low

Key detail
Standard Qwen2.5-Coder-style dense stack strengthened by curriculum SFT, MGPO RL, Long2Short RL, offline self-distillation, and Instruct RL.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [GQA](/llm-architecture-gallery/gqa/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings) [SiLU](/llms-from-scratch/ch04/11_silu/)

### MiniMax M3 (428B)
 by MiniMax 🇨🇳

Native multimodal MiniMax model that adds sparse attention to an M2-style MoE backbone for 1M-token context.

[Fact sheet](/llm-architecture-gallery/models/minimax-m3-428b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=minimax-m3-428b)

Show details

[config.json](https://huggingface.co/MiniMaxAI/MiniMax-M3/blob/main/config.json) [License](https://huggingface.co/MiniMaxAI/MiniMax-M3/blob/main/LICENSE) [Tech report](https://arxiv.org/abs/2606.13392)

Scale
428B total, 23B active (5.4% active)

Context (tokens)
1,048,576

License
MiniMax Community License

Model release date
2026-06-13

Decoder type
Sparse MoE

Attention
GQA with QK-Norm and MiniMax Sparse Attention

Layer mix
3 full GQA + 57 MiniMax Sparse Attention

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
120 KiB · Moderate

Key detail
Uses three dense prefix layers, then 57 sparse-attention MoE layers with 128 routed experts and 4 routed plus 1 shared expert active per token. The configuration lists seven MTP modules. MiniMax omitted their weights from this release.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [QK-Norm](/llm-architecture-gallery/qk-norm/) [GQA](/llm-architecture-gallery/gqa/) [MoE](/llm-architecture-gallery/moe/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings)

### Kimi K2.7 Code (1T)
 by Moonshot AI 🇨🇳

Coding-focused K2.6 successor that keeps the same 1T sparse MoE text backbone and emphasizes long-horizon software engineering agents.

[Fact sheet](/llm-architecture-gallery/models/kimi-k2-7-code/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=kimi-k2-7-code)

Show details

[config.json](https://huggingface.co/moonshotai/Kimi-K2.7-Code/blob/main/config.json) [License](https://huggingface.co/moonshotai/Kimi-K2.7-Code/blob/main/LICENSE) [Tech report](https://huggingface.co/moonshotai/Kimi-K2.7-Code)

Scale
1T total, 32B active (3.2% active)

Context (tokens)
262,144

License
Modified MIT License

Model release date
2026-06-12

Decoder type
Sparse MoE

Attention
MLA

Layer mix
61 MLA

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
68.625 KiB · Low

Key detail
Keeps the Kimi K2.5/K2.6 text architecture and shifts the release focus toward coding-agent workflows.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [MLA](/llm-architecture-gallery/mla/) [MoE](/llm-architecture-gallery/moe/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings)

### North Mini Code (30B-A3B)
 by Cohere 🇨🇦

Cohere's compact agentic coding MoE adapts the parallel Cohere2-MoE block to a 30B total, 3B active model.

[Fact sheet](/llm-architecture-gallery/models/north-mini-code-30b-a3b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=north-mini-code-30b-a3b)

Show details

[config.json](https://huggingface.co/CohereLabs/North-Mini-Code-1.0/blob/main/config.json) [Tech report](https://huggingface.co/blog/CohereLabs/introducing-north-mini-code)

Scale
30B total, 3B active (10% active)

Context (tokens)
256K input, 64K output

Vocabulary
262,144

License
Apache License 2.0

Model release date
2026-06-05

Decoder type
Sparse MoE

Attention
8:1 GQA with 3:1 sliding-window/global attention

Layer mix
36 sliding-window + 13 global GQA/MoE

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
98 KiB · Moderate

Key detail
Runs attention and MoE in parallel, with RoPE in sliding-window layers, NoPE in global layers, and top-8 routing over 128 experts.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [GQA](/llm-architecture-gallery/gqa/) [SWA](/llm-architecture-gallery/swa/) [MoE](/llm-architecture-gallery/moe/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings) [NoPE](/llm-architecture-gallery/nope/) [SiLU](/llms-from-scratch/ch04/11_silu/)

### Nemotron 3 Ultra (550B-A55B)
 by NVIDIA 🇺🇸

NVIDIA's Ultra model scales the Nemotron 3 hybrid stack to 550B total parameters while keeping 55B active per token.

[Fact sheet](/llm-architecture-gallery/models/nemotron-3-ultra-550b-a55b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=nemotron-3-ultra-550b-a55b)

Show details

[config.json](https://huggingface.co/nvidia/NVIDIA-Nemotron-3-Ultra-550B-A55B-NVFP4/blob/main/config.json) [License](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-nemotron-open-model-license/) [Tech report](https://research.nvidia.com/labs/nemotron/files/NVIDIA-Nemotron-3-Ultra-Technical-Report.pdf)

Scale
550B total, 55B active (10% active)

Context (tokens)
1,000,000

License
NVIDIA Nemotron Open Model License

Model release date
2026-06-04

Decoder type
Hybrid MoE

Attention
Mostly Mamba-2 with a few GQA layers using NoPE

Layer mix
12 GQA + 48 Mamba-2 + 48 MoE

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
12 KiB · Very low

Key detail
Scales the latent-MoE hybrid to 108 layers with 48 Mamba-2, 48 latent MoE, and 12 GQA layers. Its MTP module pairs attention with an MoE block.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [NoPE](/llm-architecture-gallery/nope/) [GQA](/llm-architecture-gallery/gqa/) [MoE](/llm-architecture-gallery/moe/) [Hybrid Attention](/llm-architecture-gallery/hybrid-attention/) [MTP](/llm-architecture-gallery/mtp/)

### Gemma 4 (12B)
 by Google 🇺🇸

Dense Gemma 4 12B Unified uses an encoder-free multimodal input path, while its text decoder keeps the 31B-style local-global attention recipe.

[Fact sheet](/llm-architecture-gallery/models/gemma-4-12b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=gemma-4-12b)

Show details

[config.json](https://huggingface.co/google/gemma-4-12B-it/blob/main/config.json) [Tech report](https://developers.googleblog.com/gemma-4-12b-the-developer-guide/)

Scale
12B parameters

Context (tokens)
262,144

Vocabulary
262,144 (~262k)

License
Apache License 2.0

Model release date
2026-06-03

Decoder type
Dense

Attention
GQA with QK-Norm, unified K/V on global layers, p-RoPE on global layers, and 5:1 sliding-window/global attention

Layer mix
40 sliding-window + 8 global

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
330 KiB (compact global K=V layout) · Very high

Key detail
Figure shows the 48-layer text decoder; the full 12B Unified model also projects audio, image, and video inputs directly into the decoder input stream.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [QK-Norm](/llm-architecture-gallery/qk-norm/) [GQA](/llm-architecture-gallery/gqa/) [SWA](/llm-architecture-gallery/swa/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings)

### JetBrains Mellum2 Thinking (12B-A2.5B)
 by JetBrains 🇨🇿

JetBrains' Mellum2 Thinking is a compact reasoning-tuned sparse MoE for code and agentic workflows.

[Fact sheet](/llm-architecture-gallery/models/jetbrains-mellum2-thinking-12b-a2-5b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=jetbrains-mellum2-thinking-12b-a2-5b)

Show details

[config.json](https://huggingface.co/JetBrains/Mellum2-12B-A2.5B-Thinking/blob/main/config.json) [Tech report](https://arxiv.org/abs/2605.31268)

Scale
12B total, 2.5B active (20.8% active)

Context (tokens)
131,072

Vocabulary
98,304 (~98k)

License
Apache License 2.0

Model release date
2026-06-01

Decoder type
Sparse MoE

Attention
GQA with 3:1 sliding-window/full attention

Layer mix
21 sliding-window + 7 full GQA

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
56 KiB · Low

Key detail
Uses 64 experts with 8 active per token, a 1024-token sliding window, and YaRN scaling on full-attention layers.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [GQA](/llm-architecture-gallery/gqa/) [SWA](/llm-architecture-gallery/swa/) [MoE](/llm-architecture-gallery/moe/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings)

### LFM2.5 (1.2B)
 by Liquid AI 🇺🇸

Liquid AI's 1.2B LFM2.5 model keeps the 16-layer hybrid LIV convolution and GQA stack at a wider hidden size.

[Fact sheet](/llm-architecture-gallery/models/lfm2-5-1-2b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=lfm2-5-1-2b)

Show details

[config.json](https://huggingface.co/LiquidAI/LFM2.5-1.2B-Thinking/blob/main/config.json) [License](https://huggingface.co/LiquidAI/LFM2.5-1.2B-Thinking/blob/main/LICENSE) [Tech report](https://www.liquid.ai/blog/lfm2-5-1-2b-thinking-on-device-reasoning-under-1gb)

Scale
1.2B parameters

Context (tokens)
32,768

Vocabulary
65,536 (~65k)

License
LFM Open License v1.0

Model release date
2026-05-28

Decoder type
Dense hybrid

Attention
LIV convolution blocks plus GQA with QK-Norm

Layer mix
10 LIV conv + 6 GQA

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
12 KiB · Very low

Key detail
GQA appears in layers 3, 6, 9, 11, 13, and 15 of the 16-layer stack. Its feed-forward intermediate width is 8,192.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [GQA](/llm-architecture-gallery/gqa/) [SiLU](/llms-from-scratch/ch04/11_silu/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings) [QK-Norm](/llm-architecture-gallery/qk-norm/)

### LFM2.5 (350M)
 by Liquid AI 🇺🇸

Liquid AI's compact LFM2.5 model combines double-gated LIV convolution blocks with periodic GQA layers.

[Fact sheet](/llm-architecture-gallery/models/lfm2-5-350m/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=lfm2-5-350m)

Show details

[config.json](https://huggingface.co/LiquidAI/LFM2.5-350M/blob/main/config.json) [License](https://huggingface.co/LiquidAI/LFM2.5-350M/blob/main/LICENSE) [Tech report](https://www.liquid.ai/blog/lfm2-5-350m-no-size-left-behind)

Scale
350M parameters

Context (tokens)
32,768

Vocabulary
65,536 (~65k)

License
LFM Open License v1.0

Model release date
2026-05-28

Decoder type
Dense hybrid

Attention
LIV convolution blocks plus GQA with QK-Norm

Layer mix
10 LIV conv + 6 GQA

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
12 KiB · Very low

Key detail
GQA appears in layers 3, 6, 9, 11, 13, and 15 of the 16-layer stack. The 4,608-wide feed-forward network follows each sequence mixer.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [GQA](/llm-architecture-gallery/gqa/) [SiLU](/llms-from-scratch/ch04/11_silu/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings) [QK-Norm](/llm-architecture-gallery/qk-norm/)

### LFM2.5 (8B-A1B)
 by Liquid AI 🇺🇸

Liquid AI's sparse LFM2.5 model combines LIV convolution, GQA, and MoE routing with 4 of 32 experts active per token.

[Fact sheet](/llm-architecture-gallery/models/lfm2-5-8b-a1b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=lfm2-5-8b-a1b)

Show details

[config.json](https://huggingface.co/LiquidAI/LFM2.5-8B-A1B/blob/main/config.json) [License](https://huggingface.co/LiquidAI/LFM2.5-8B-A1B/blob/main/LICENSE) [Tech report](https://www.liquid.ai/blog/lfm2-5-8b-a1b)

Scale
8.3B total, 1.5B active (18.1% active)

Context (tokens)
128,000

Vocabulary
128,000

License
LFM Open License v1.0

Model release date
2026-05-28

Decoder type
Sparse hybrid

Attention
LIV convolution blocks plus GQA with QK-Norm and MoE

Layer mix
18 LIV conv + 6 GQA + MoE FFNs

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
12 KiB · Very low

Key detail
GQA appears in layers 3, 7, 11, 15, 19, and 22. The first two feed-forward networks are dense. Later layers activate 4 of 32 experts per token.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [GQA](/llm-architecture-gallery/gqa/) [MoE](/llm-architecture-gallery/moe/) [SiLU](/llms-from-scratch/ch04/11_silu/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings) [QK-Norm](/llm-architecture-gallery/qk-norm/)

### Command A+ (218B-A25B)
 by Cohere 🇨🇦

Cohere's open sparse MoE model scales the Command A parallel transformer block to 218B total parameters while keeping 25B active per token.

[Fact sheet](/llm-architecture-gallery/models/command-a-218b-a25b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=command-a-218b-a25b)

Show details

[config.json](https://huggingface.co/CohereLabs/command-a-plus-05-2026-w4a4/blob/main/config.json) [Tech report](https://cohere.com/blog/command-a-plus)

Scale
218B total, 25B active/token (11.5% active)

Context (tokens)
128K input, 64K output

Vocabulary
262,144

License
Apache License 2.0

Model release date
2026-05-20

Decoder type
Sparse MoE

Attention
16:1 GQA with 3:1 sliding-window/global attention

Layer mix
24 sliding-window + 8 global GQA/MoE

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
128 KiB · Moderate

Key detail
Runs attention and MoE in parallel, which Cohere reports gives similar quality to a sequential block with better throughput.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [GQA](/llm-architecture-gallery/gqa/) [MoE](/llm-architecture-gallery/moe/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings) [NoPE](/llm-architecture-gallery/nope/) [SiLU](/llms-from-scratch/ch04/11_silu/)

### ZAYA1-8B (8.4B)
 by Zyphra 🇺🇸

Zyphra's compact reasoning MoE pairs CCA/GQA attention updates with top-1 routed expert FFN updates to keep fewer than 1B parameters active per token.

[Fact sheet](/llm-architecture-gallery/models/zaya1-8b/) [View in article](https://magazine.sebastianraschka.com/p/recent-developments-in-llm-architectures#%C2%A74-compressed-convolutional-attention-zaya1-8b) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=zaya1-8b)

Show details

[config.json](https://huggingface.co/Zyphra/ZAYA1-8B/blob/main/config.json) [Tech report](https://arxiv.org/abs/2605.05365)

Scale
8.4B total, 760M active/token (9% active)

Context (tokens)
131,072

Vocabulary
262,272

License
Apache License 2.0

Model release date
2026-05-06

Decoder type
Sparse MoE

Attention
CCA with 4:1 GQA, RoPE, and Q/K L2 norm

Layer mix
40 CCA/GQA attention + 40 top-1 MoE FFN entries

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
40 KiB · Low

Key detail
Key detail is CCA/GQA attention, which performs attention in a compressed latent space while keeping a 4:1 GQA layout. Sidenote: the config lists 80 alternating layer entries, equivalent to 40 CCA/GQA attention updates paired with 40 top-1 MoE FFN updates.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [CCA](/llm-architecture-gallery/compressed-convolutional-attention/) [GQA](/llm-architecture-gallery/gqa/) [MoE](/llm-architecture-gallery/moe/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings) [SiLU](/llms-from-scratch/ch04/11_silu/)

### Granite 4.1 (30B)
 by IBM 🇺🇸

IBM's dense 30B Granite 4.1 model keeps a straightforward long-context GQA transformer stack and improves tool calling, instruction following, and chat behavior through post-training.

[Fact sheet](/llm-architecture-gallery/models/granite-4-1-30b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=granite-4-1-30b)

Show details

[config.json](https://huggingface.co/ibm-granite/granite-4.1-30b/blob/main/config.json) [Tech report](https://huggingface.co/blog/ibm-granite/granite-4-1)

Scale
30B parameters

Context (tokens)
131,072

Vocabulary
100,352

License
Apache License 2.0

Model release date
2026-04-29

Decoder type
Dense

Attention
GQA with RoPE

Layer mix
64 GQA

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
256 KiB · High

Key detail
Uses a 4096-wide dense stack, 32 query heads, 8 KV heads, SwiGLU MLPs, shared input/output embeddings, and Granite-specific MuP scaling factors.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [GQA](/llm-architecture-gallery/gqa/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings)

### Laguna XS.2 (33B)
 by Poolside 🇺🇸

Poolside's open-weight agentic coding MoE uses mixed sliding-window/global attention and activates only 3B of 33B parameters per token.

[Fact sheet](/llm-architecture-gallery/models/laguna-xs-2/) [View in article](https://magazine.sebastianraschka.com/p/recent-developments-in-llm-architectures#%C2%A73-layer-wise-attention-budgeting-laguna-xs2) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=laguna-xs-2)

Show details

[config.json](https://huggingface.co/poolside/Laguna-XS.2/blob/main/config.json) [License](https://huggingface.co/poolside/Laguna-XS.2/blob/main/LICENSE.md) [Tech report](https://poolside.ai/assets/laguna/laguna-m1-xs2-technical-report.pdf)

Scale
33B total, 3B active (9.1% active)

Context (tokens)
262,144

License
Apache License 2.0

Model release date
2026-04-28

Decoder type
Sparse MoE

Attention
Gated GQA with QK-Norm and 3:1 sliding-window/global attention

Layer mix
30 sliding-window + 10 global

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
160 KiB · Moderate

Key detail
Uses per-layer query-head counts, a 512-token SWA window, sigmoid MoE routing, and one shared expert alongside the top-8 routed experts.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [GQA](/llm-architecture-gallery/gqa/) [QK-Norm](/llm-architecture-gallery/qk-norm/) [SWA](/llm-architecture-gallery/swa/) [MoE](/llm-architecture-gallery/moe/) [Attention Budgeting](/llm-architecture-gallery/attention-budgeting/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings)

### DeepSeek V4-Flash (284B)
 by DeepSeek 🇨🇳

DeepSeek's efficient V4 preview keeps the million-token architecture while reducing the MoE scale to 284B parameters and 13B active parameters.

[Fact sheet](/llm-architecture-gallery/models/deepseek-v4-flash/) [View in article](https://magazine.sebastianraschka.com/p/recent-developments-in-llm-architectures#%C2%A75-csahca-mhc-and-compressed-attention-caches-deepseek-v4) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=deepseek-v4-flash)

Show details

[config.json](https://huggingface.co/deepseek-ai/DeepSeek-V4-Flash/blob/main/config.json) [License](https://huggingface.co/deepseek-ai/DeepSeek-V4-Flash/blob/main/LICENSE) [Tech report](https://arxiv.org/abs/2606.19348)

Scale
284B total, 13B active (4.6% active)

Context (tokens)
1,048,576

License
MIT License

Model release date
2026-04-24

Decoder type
Sparse MoE

Attention
MLA-style CSA/HCA with mHC

Layer mix
2 SWA-only + 21 CSA + 20 HCA

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
6.71875 KiB (growing global cache only) · Very low

Key detail
Uses 256 experts, 6 routed plus 1 shared expert per token, hash-based routing, compressed attention, and the V4 MTP path.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [CSA/HCA](/llm-architecture-gallery/csa-hca/) [mHC](/llm-architecture-gallery/mhc/) [MLA](/llm-architecture-gallery/mla/) [DSA](/llm-architecture-gallery/deepseek-sparse-attention/) [MoE](/llm-architecture-gallery/moe/) [MTP](/llm-architecture-gallery/mtp/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings)

### DeepSeek V4-Pro (1.6T)
 by DeepSeek 🇨🇳

DeepSeek's flagship V4 preview scales to 1.6T parameters and introduces compressed sparse attention plus manifold-constrained hyper-connections for million-token contexts.

[Fact sheet](/llm-architecture-gallery/models/deepseek-v4-pro/) [View in article](https://magazine.sebastianraschka.com/p/recent-developments-in-llm-architectures#%C2%A75-csahca-mhc-and-compressed-attention-caches-deepseek-v4) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=deepseek-v4-pro)

Show details

[config.json](https://huggingface.co/deepseek-ai/DeepSeek-V4-Pro/blob/main/config.json) [License](https://huggingface.co/deepseek-ai/DeepSeek-V4-Pro/blob/main/LICENSE) [Tech report](https://arxiv.org/abs/2606.19348)

Scale
1.6T total, 49B active (3.1% active)

Context (tokens)
1,048,576

License
MIT License

Model release date
2026-04-24

Decoder type
Sparse MoE

Attention
MLA-style CSA/HCA with mHC

Layer mix
61 CSA/HCA

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
9.6171875 KiB (growing global cache only) · Very low

Key detail
Uses 384 experts, 6 routed plus 1 shared expert per token, hash-based routing, compressed attention caches, and the V4 MTP path.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [CSA/HCA](/llm-architecture-gallery/csa-hca/) [mHC](/llm-architecture-gallery/mhc/) [MLA](/llm-architecture-gallery/mla/) [DSA](/llm-architecture-gallery/deepseek-sparse-attention/) [MoE](/llm-architecture-gallery/moe/) [MTP](/llm-architecture-gallery/mtp/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings)

### Ling 2.6 (1T)
 by InclusionAI 🇨🇳

Ling 2.5 successor that keeps the Lightning Attention and MLA hybrid stack while adding an MTP layer for multi-token prediction.

[Fact sheet](/llm-architecture-gallery/models/ling-2-6-1t/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=ling-2-6-1t)

Show details

[config.json](https://huggingface.co/inclusionAI/Ling-2.6-1T/blob/main/config.json) [Tech report](https://huggingface.co/inclusionAI/Ling-2.6-1T)

Scale
1T total, 63B active (6.3% active)

Context (tokens)
262,144

License
MIT License

Model release date
2026-04-23

Decoder type
Sparse hybrid

Attention
Lightning Attention plus MLA

Layer mix
10 MLA + 70 Lightning Attention + 1 MTP layer

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
11.25 KiB · Very low

Key detail
Keeps the 7:1 linear-attention/MLA ratio and adds one multi-token-prediction layer for speculative decoding.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [MLA](/llm-architecture-gallery/mla/) [Hybrid Attention](/llm-architecture-gallery/hybrid-attention/) [MTP](/llm-architecture-gallery/mtp/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings)

### Tencent Hy3-preview (295B-A21B)
 by Tencent 🇨🇳

Tencent Hunyuan's 295B sparse MoE preview combines a dense first FFN layer, GQA with QK-Norm, and one extra MTP layer for faster generation.

[Fact sheet](/llm-architecture-gallery/models/tencent-hy3-preview-295b-a21b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=tencent-hy3-preview-295b-a21b)

Show details

[config.json](https://huggingface.co/tencent/Hy3-preview/blob/main/config.json) [License](https://huggingface.co/tencent/Hy3-preview/blob/main/LICENSE) [Tech report](https://www.tencent.com/en-us/articles/2202320.html)

Scale
295B total, 21B active (7.1% active)

Context (tokens)
262,144

License
Tencent Hy Community License Agreement

Model release date
2026-04-23

Decoder type
Sparse MoE

Attention
GQA with QK-Norm

Layer mix
80 GQA + 1 MTP layer

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
320 KiB · Very high

Key detail
Uses 192 routed experts, 8 routed plus 1 shared expert active per token, sigmoid routing with expert bias, and a 3.8B MTP layer.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [QK-Norm](/llm-architecture-gallery/qk-norm/) [GQA](/llm-architecture-gallery/gqa/) [MoE](/llm-architecture-gallery/moe/) [MTP](/llm-architecture-gallery/mtp/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings)

### Qwen3.6 (27B)
 by Alibaba Cloud 🇨🇳

Dense Qwen3.6 model that keeps the Qwen3.5-style Gated DeltaNet/Gated Attention hybrid stack while replacing MoE blocks with dense FFNs.

[Fact sheet](/llm-architecture-gallery/models/qwen3-6-27b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=qwen3-6-27b)

Show details

[config.json](https://huggingface.co/Qwen/Qwen3.6-27B/blob/main/config.json) [License](https://huggingface.co/Qwen/Qwen3.6-27B/blob/main/LICENSE) [Tech report](https://qwen.ai/blog?id=qwen3.6-27b)

Scale
27B parameters

Context (tokens)
262,144 native (1,010,000 with YaRN)

License
Apache License 2.0

Model release date
2026-04-22

Decoder type
Dense hybrid

Attention
3:1 Gated DeltaNet and gated attention with GQA

Layer mix
16 gated attention + 48 DeltaNet

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
64 KiB · Low

Key detail
Uses a 64-layer dense hybrid layout with 48 DeltaNet layers and 16 full-attention layers. Qwen also released one MTP layer for speculative decoding.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [GQA](/llm-architecture-gallery/gqa/) [Gated Attention](/llm-architecture-gallery/gated-attention/) [Hybrid Attention](/llm-architecture-gallery/hybrid-attention/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings) [MTP](/llm-architecture-gallery/mtp/)

### Xiaomi MiMo-V2.5 (310B)
 by Xiaomi 🇨🇳

Omnimodal sparse MoE model that extends the MiMo-V2-Flash backbone with vision and audio encoders.

[Fact sheet](/llm-architecture-gallery/models/xiaomi-mimo-v2-5-310b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=xiaomi-mimo-v2-5-310b)

Show details

[config.json](https://huggingface.co/XiaomiMiMo/MiMo-V2.5/blob/main/config.json) [Tech report](https://mimo.xiaomi.com/mimo-v2-5)

Scale
310B total, 15B active (4.8% active)

Context (tokens)
1,048,576

License
MIT License

Model release date
2026-04-22

Decoder type
Sparse omnimodal MoE

Attention
GQA with 8 sliding-window and 4 global KV heads. Keys have 192 dimensions and values have 128.

Layer mix
39 sliding-window + 9 global

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
217.5 KiB · High

Key detail
Adds native image, video, and audio encoders to the MiMo-V2-Flash-style sparse MoE backbone with MTP support.

Implementation note
Both sliding-window and global attention multiply the projected values by 0.707 before caching them.  [GitHub issue #1140](https://github.com/rasbt/LLMs-from-scratch/issues/1140)

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [GQA](/llm-architecture-gallery/gqa/) [SWA](/llm-architecture-gallery/swa/) [MoE](/llm-architecture-gallery/moe/) [MTP](/llm-architecture-gallery/mtp/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings)

### Xiaomi MiMo-V2.5-Pro (1.02T)
 by Xiaomi 🇨🇳

Trillion-parameter sparse MoE model for long-horizon agentic and software-engineering tasks.

[Fact sheet](/llm-architecture-gallery/models/xiaomi-mimo-v2-5-pro-1-02t/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=xiaomi-mimo-v2-5-pro-1-02t)

Show details

[config.json](https://huggingface.co/XiaomiMiMo/MiMo-V2.5-Pro/blob/main/config.json) [Tech report](https://mimo.xiaomi.com/mimo-v2-5)

Scale
1.02T total, 42B active (4.1% active)

Context (tokens)
1,048,576

Vocabulary
152,576 (~152k)

License
MIT License

Model release date
2026-04-22

Decoder type
Sparse MoE

Attention
GQA with 6:1 sliding-window/global attention

Layer mix
60 sliding-window + 10 global

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
350 KiB · Very high

Key detail
Scales the MiMo-V2.5 Pro stack to 70 layers, 384 routed experts, top-8 routing, and a 1M-token context window. Three MTP modules with dense feed-forward networks draft tokens for the main decoder.

Implementation note
Both sliding-window and global attention multiply the projected values by 0.612 before caching them.  [GitHub issue #1140](https://github.com/rasbt/LLMs-from-scratch/issues/1140)

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [GQA](/llm-architecture-gallery/gqa/) [SWA](/llm-architecture-gallery/swa/) [MoE](/llm-architecture-gallery/moe/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings) [MTP](/llm-architecture-gallery/mtp/)

### Kimi K2.6 (1T)
 by Moonshot AI 🇨🇳

Native-multimodal K2.5 successor that keeps the same 1T sparse MoE backbone while targeting stronger long-horizon coding, design, and agent orchestration.

[Fact sheet](/llm-architecture-gallery/models/kimi-k2-6/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=kimi-k2-6)

Show details

[config.json](https://huggingface.co/moonshotai/Kimi-K2.6/blob/main/config.json) [License](https://huggingface.co/moonshotai/Kimi-K2.6/blob/main/LICENSE) [Tech report](https://www.kimi.com/blog/kimi-k2-6.html)

Scale
1T total, 32B active (3.2% active)

Context (tokens)
262,144

License
Modified MIT License

Model release date
2026-04-20

Decoder type
Sparse MoE

Attention
MLA

Layer mix
61 MLA

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
68.625 KiB · Low

Key detail
Uses the same text architecture as Kimi K2.5, with the main change coming from the multimodal and agentic training recipe.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [MLA](/llm-architecture-gallery/mla/) [MoE](/llm-architecture-gallery/moe/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings)

### Qwen3.6 (35B-A3B)
 by Alibaba Cloud 🇨🇳

Compact Qwen3.6 open-weight MoE that keeps the Qwen3.5 hybrid Gated DeltaNet/Gated Attention recipe while activating only about 3B parameters.

[Fact sheet](/llm-architecture-gallery/models/qwen3-6-35b-a3b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=qwen3-6-35b-a3b)

Show details

[config.json](https://huggingface.co/Qwen/Qwen3.6-35B-A3B/blob/main/config.json) [License](https://huggingface.co/Qwen/Qwen3.6-35B-A3B/blob/main/LICENSE) [Tech report](https://qwen.ai/blog?id=qwen3.6-35b-a3b)

Scale
35B total, 3B active (8.6% active)

Context (tokens)
262,144 native (1,010,000 with YaRN)

License
Apache License 2.0

Model release date
2026-04-15

Decoder type
Sparse hybrid

Attention
3:1 Gated DeltaNet and gated attention with GQA

Layer mix
10 gated attention + 30 DeltaNet

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
20 KiB · Very low

Key detail
Uses 256 experts with 8 routed plus 1 shared expert active inside a 40-layer hybrid stack. A separate MTP layer can draft tokens for the decoder to verify.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [MoE](/llm-architecture-gallery/moe/) [GQA](/llm-architecture-gallery/gqa/) [Gated Attention](/llm-architecture-gallery/gated-attention/) [Hybrid Attention](/llm-architecture-gallery/hybrid-attention/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings) [MTP](/llm-architecture-gallery/mtp/)

### GLM-5.1 (744B)
 by Z.ai 🇨🇳

Post-trained GLM refresh that keeps the GLM-5 backbone intact but targets stronger long-horizon agentic coding.

[Fact sheet](/llm-architecture-gallery/models/glm-5-1/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=glm-5-1)

Show details

[config.json](https://huggingface.co/zai-org/GLM-5.1/blob/main/config.json) [Tech report](https://arxiv.org/pdf/2602.15763)

Scale
744B total, 40B active (5.4% active)

Context (tokens)
202,752

License
MIT License

Model release date
2026-04-07

Decoder type
Sparse MoE

Attention
MLA with DeepSeek Sparse Attention

Layer mix
78 MLA/DSA

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
107.25 KiB · Moderate

Key detail
Architecture stays aligned with GLM-5, including its MTP-capable backbone; the main shift is post-training.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [MLA](/llm-architecture-gallery/mla/) [MoE](/llm-architecture-gallery/moe/) [DSA](/llm-architecture-gallery/deepseek-sparse-attention/) [MTP](/llm-architecture-gallery/mtp/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings)

### Gemma 4 (26B-A4B)
 by Google 🇺🇸

Sparse Gemma 4 variant that keeps the local:global attention backbone while swapping dense FFNs for MoE layers.

[Fact sheet](/llm-architecture-gallery/models/gemma-4-26b-a4b/) [View in article](https://magazine.sebastianraschka.com/p/the-big-llm-architecture-comparison#%C2%A723-gemma-4) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=gemma-4-26b-a4b)

Show details

[config.json](https://huggingface.co/google/gemma-4-26B-A4B-it/blob/main/config.json) [Tech report](https://ai.google.dev/gemma/docs/core/model_card_4)

Scale
25.2B total, 3.8B active (15.1% active)

Context (tokens)
262,144

Vocabulary
262,144 (~262k)

License
Apache License 2.0

Model release date
2026-04-02

Decoder type
Sparse MoE

Attention
GQA with QK-Norm, unified K/V on global layers, p-RoPE on global layers, and 5:1 sliding-window/global attention

Layer mix
25 sliding-window + 5 global

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
212.5 KiB (compact global K=V layout) · High

Key detail
Uses 128 total experts with only 8 routed plus 1 shared expert active per token.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [QK-Norm](/llm-architecture-gallery/qk-norm/) [GQA](/llm-architecture-gallery/gqa/) [SWA](/llm-architecture-gallery/swa/) [MoE](/llm-architecture-gallery/moe/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings)

### Gemma 4 (31B)
 by Google 🇺🇸

Dense Gemma 4 scales the family to a 256K-context multimodal checkpoint without changing the core local-global recipe much.

[Fact sheet](/llm-architecture-gallery/models/gemma-4-31b/) [View in article](https://magazine.sebastianraschka.com/p/the-big-llm-architecture-comparison#%C2%A723-gemma-4) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=gemma-4-31b)

Show details

[config.json](https://huggingface.co/google/gemma-4-31B-it/blob/main/config.json) [Tech report](https://ai.google.dev/gemma/docs/core/model_card_4)

Scale
30.7B parameters

Context (tokens)
262,144

Vocabulary
262,144 (~262k)

License
Apache License 2.0

Model release date
2026-04-02

Decoder type
Dense

Attention
GQA with QK-Norm, unified K/V on global layers, p-RoPE on global layers, and 5:1 sliding-window/global attention

Layer mix
50 sliding-window + 10 global

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
850 KiB (compact global K=V layout) · Very high

Key detail
Carries Gemma's unusual pre/post-norm stack into a larger 31B dense model with 256K context.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [QK-Norm](/llm-architecture-gallery/qk-norm/) [GQA](/llm-architecture-gallery/gqa/) [SWA](/llm-architecture-gallery/swa/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings)

### Gemma 4 (E2B)
 by Google 🇺🇸

Smallest Gemma 4 edge model keeps the family's hybrid attention stack and adds native audio on a phone-scale multimodal footprint. Uses per-layer embeddings, which add small layer-specific token vectors without scaling the full compute path, so its compute footprint is closer to 2.3B than a full 5.1B dense model.

[Fact sheet](/llm-architecture-gallery/models/gemma-4-e2b/) [View in article](https://magazine.sebastianraschka.com/p/recent-developments-in-llm-architectures#%C2%A71-reusing-kv-tensors-across-layers-to-shrink-the-cache-gemma-4) [From scratch](https://github.com/rasbt/LLMs-from-scratch/blob/main/ch05/17_gemma4/standalone-gemma4-plus-kvcache.ipynb) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=gemma-4-e2b)

Show details

[config.json](https://huggingface.co/google/gemma-4-E2B-it/blob/main/config.json) [Tech report](https://ai.google.dev/gemma/docs/core/model_card_4)

Scale
5.1B parameters (2.3B effective)

Context (tokens)
131,072

Vocabulary
262,144 (~262k)

License
Apache License 2.0

Model release date
2026-04-02

Decoder type
Dense

Attention
Multi-query attention with QK-Norm, cross-layer KV sharing, p-RoPE on global layers, and 4:1 sliding-window/global attention

Layer mix
28 sliding-window + 7 global

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
18 KiB · Very low

Key detail
The first 15 layers have a 6,144-wide GELU MLP. The final 20 reuse earlier KV tensors and double the MLP width to 12,288.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [QK-Norm](/llm-architecture-gallery/qk-norm/) [SWA](/llm-architecture-gallery/swa/) [KV Sharing](/llm-architecture-gallery/kv-sharing/) [PLE](/llm-architecture-gallery/per-layer-embeddings/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings)

### Gemma 4 (E4B)
 by Google 🇺🇸

Larger Gemma 4 edge variant keeps the same multimodal hybrid recipe but doubles width and KV heads for a stronger 128K mobile checkpoint. Uses per-layer embeddings, which add small layer-specific token vectors without scaling the full compute path, so its compute footprint is closer to 4.5B than a full 8B dense model.

[Fact sheet](/llm-architecture-gallery/models/gemma-4-e4b/) [View in article](https://magazine.sebastianraschka.com/p/recent-developments-in-llm-architectures#%C2%A71-reusing-kv-tensors-across-layers-to-shrink-the-cache-gemma-4) [From scratch](https://github.com/rasbt/LLMs-from-scratch/blob/main/ch05/17_gemma4/standalone-gemma4-plus-kvcache.ipynb) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=gemma-4-e4b)

Show details

[config.json](https://huggingface.co/google/gemma-4-E4B-it/blob/main/config.json) [Tech report](https://ai.google.dev/gemma/docs/core/model_card_4)

Scale
8B parameters (4.5B effective)

Context (tokens)
131,072

Vocabulary
262,144 (~262k)

License
Apache License 2.0

Model release date
2026-04-02

Decoder type
Dense

Attention
GQA with QK-Norm, cross-layer KV sharing, p-RoPE on global layers, and 5:1 sliding-window/global attention

Layer mix
35 sliding-window + 7 global

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
56 KiB · Low

Key detail
The first 24 layers produce the KV cache for all 42 layers. Each layer uses 2 KV heads and a 10,240-wide GELU MLP.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [GQA](/llm-architecture-gallery/gqa/) [QK-Norm](/llm-architecture-gallery/qk-norm/) [SWA](/llm-architecture-gallery/swa/) [KV Sharing](/llm-architecture-gallery/kv-sharing/) [PLE](/llm-architecture-gallery/per-layer-embeddings/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings)

### MiniMax M2.7 (230B)
 by MiniMax 🇨🇳

Agent-focused 230B follow-up built for self-evolution, agent harnesses, and productivity workflows.

[Fact sheet](/llm-architecture-gallery/models/minimax-m2-7-230b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=minimax-m2-7-230b)

Show details

[config.json](https://huggingface.co/MiniMaxAI/MiniMax-M2.7/blob/main/config.json) [License](https://huggingface.co/MiniMaxAI/MiniMax-M2.7/blob/main/LICENSE) [Tech report](https://arxiv.org/abs/2605.26494)

Scale
230B total, 10B active (4.3% active)

Context (tokens)
204,800

License
MiniMax M2.7 Non-Commercial License

Model release date
2026-03-18

Decoder type
Sparse MoE

Attention
GQA with QK-Norm

Layer mix
62 GQA

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
248 KiB · High

Key detail
The checkpoint retains M2.5's 62-layer sparse MoE backbone. MiniMax omitted the weights for the three MTP modules listed in the configuration.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [QK-Norm](/llm-architecture-gallery/qk-norm/) [GQA](/llm-architecture-gallery/gqa/) [MoE](/llm-architecture-gallery/moe/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings)

### Mistral Small 4 (119B)
 by Mistral AI 🇫🇷

Multimodal Mistral Small refresh that jumps from the older dense 24B stack to an MLA-based sparse MoE design.

[Fact sheet](/llm-architecture-gallery/models/mistral-small-4/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=mistral-small-4)

Show details

[config.json](https://huggingface.co/mistralai/Mistral-Small-4-119B-2603/blob/main/config.json) [Tech report](https://mistral.ai/news/mistral-small-4)

Scale
119B total, 6.63B active (5.6% active)

Context (tokens)
262,144

License
Apache License 2.0

Model release date
2026-03-16

Decoder type
Sparse MoE

Attention
MLA

Layer mix
36 MLA

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
22.5 KiB · Very low

Key detail
Uses 128 experts with 4 routed plus 1 shared expert active per token while unifying instruct, reasoning, and vision.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [MLA](/llm-architecture-gallery/mla/) [MoE](/llm-architecture-gallery/moe/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings)

### Nemotron 3 Nano (4B)
 by NVIDIA 🇺🇸

Compact on-device hybrid that compresses Nemotron Nano 9B v2 into a mostly Mamba-2 stack with only four attention layers.

[Fact sheet](/llm-architecture-gallery/models/nemotron-3-nano-4b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=nemotron-3-nano-4b)

Show details

[config.json](https://huggingface.co/nvidia/NVIDIA-Nemotron-3-Nano-4B-BF16/blob/main/config.json) [License](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-nemotron-open-model-license/) [Tech report](https://huggingface.co/blog/nvidia/nemotron-3-nano-4b)

Scale
4B parameters

Context (tokens)
262,144

License
NVIDIA Nemotron Open Model License

Model release date
2026-03-16

Decoder type
Dense hybrid

Attention
GQA with NoPE in 4 attention layers

Layer mix
4 GQA + 21 Mamba-2 + 17 FFN

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
16 KiB · Very low

Key detail
Its 17 feed-forward blocks apply an up-projection, squared ReLU, and a down-projection. The separate Mamba-2 blocks have their own gate.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [NoPE](/llm-architecture-gallery/nope/) [GQA](/llm-architecture-gallery/gqa/) [Hybrid Attention](/llm-architecture-gallery/hybrid-attention/)

### Nemotron 3 Super (120B-A12B)
 by NVIDIA 🇺🇸

The Super variant scales up Nano and adds both latent experts and native speculative decoding support.

[Fact sheet](/llm-architecture-gallery/models/nemotron-3-super-120b-a12b/) [View in article](https://magazine.sebastianraschka.com/p/the-big-llm-architecture-comparison#%C2%A7182-nemotron-3-super) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=nemotron-3-super-120b-a12b)

Show details

[config.json](https://huggingface.co/nvidia/NVIDIA-Nemotron-3-Super-120B-A12B-BF16/blob/main/config.json) [License](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-nemotron-open-model-license/) [Tech report](https://research.nvidia.com/labs/nemotron/files/NVIDIA-Nemotron-3-Super-Technical-Report.pdf)

Scale
120B total, 12B active (10% active)

Context (tokens)
1,000,000

License
NVIDIA Nemotron Open Model License

Model release date
2026-03-11

Decoder type
Hybrid MoE

Attention
Mostly Mamba-2 with a few GQA layers using NoPE

Layer mix
8 GQA + 40 Mamba-2 + 40 MoE

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
8 KiB · Very low

Key detail
Adds latent-space MoE and shared-weight MTP for fast inference.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [NoPE](/llm-architecture-gallery/nope/) [GQA](/llm-architecture-gallery/gqa/) [LatentMoE](/llm-architecture-gallery/latent-moe/) [MoE](/llm-architecture-gallery/moe/) [Hybrid Attention](/llm-architecture-gallery/hybrid-attention/) [MTP](/llm-architecture-gallery/mtp/)

### Sarvam (105B)
 by Sarvam AI 🇮🇳

Larger Sarvam variant keeps the sparse MoE layout but switches from GQA to MLA.

[Fact sheet](/llm-architecture-gallery/models/sarvam-105b/) [View in article](https://magazine.sebastianraschka.com/p/a-dream-of-spring-for-open-weight#%C2%A7update-1-sarvam-30b-and-105b-mar-6-2026) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=sarvam-105b)

Show details

[config.json](https://huggingface.co/sarvamai/sarvam-105b/blob/main/config.json) [Tech report](https://www.sarvam.ai/blogs/sarvam-30b-105b)

Scale
105B total, 10.3B active (9.8% active)

Context (tokens)
131,072

License
Apache License 2.0

Model release date
2026-03-03

Decoder type
Sparse MoE

Attention
MLA with KV LayerNorm and NoPE + RoPE

Layer mix
32 MLA

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
36 KiB · Low

Key detail
Large vocabulary and strong Indic language support carried into the larger MLA-based sparse MoE variant.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [NoPE](/llm-architecture-gallery/nope/) [GQA](/llm-architecture-gallery/gqa/) [MLA](/llm-architecture-gallery/mla/) [MoE](/llm-architecture-gallery/moe/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings)

### Sarvam (30B)
 by Sarvam AI 🇮🇳

Reasoning-oriented Indian-language sparse MoE that keeps GQA at the smaller size.

[Fact sheet](/llm-architecture-gallery/models/sarvam-30b/) [View in article](https://magazine.sebastianraschka.com/p/a-dream-of-spring-for-open-weight#%C2%A7update-1-sarvam-30b-and-105b-mar-6-2026) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=sarvam-30b)

Show details

[config.json](https://huggingface.co/sarvamai/sarvam-30b/blob/main/config.json) [Tech report](https://www.sarvam.ai/blogs/sarvam-30b-105b)

Scale
30B total, 2.4B active (8% active)

Context (tokens)
131,072

License
Apache License 2.0

Model release date
2026-03-03

Decoder type
Sparse MoE

Attention
GQA with QK-Norm

Layer mix
19 GQA

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
19 KiB · Very low

Key detail
Large vocabulary and strong Indic language support paired with a reasoning-focused sparse MoE design.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [QK-Norm](/llm-architecture-gallery/qk-norm/) [GQA](/llm-architecture-gallery/gqa/) [MoE](/llm-architecture-gallery/moe/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings)

### Qwen3.5 (397B)
 by Alibaba Cloud 🇨🇳

Mainline Qwen refresh that brings the Next-style hybrid attention into the flagship series.

[Fact sheet](/llm-architecture-gallery/models/qwen3-5-397b/) [View in article](https://magazine.sebastianraschka.com/p/a-dream-of-spring-for-open-weight#%C2%A78-qwen35-and-the-continuation-of-hybrid-attention) [From scratch](https://github.com/rasbt/LLMs-from-scratch/tree/main/ch05/16_qwen3.5) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=qwen3-5-397b)

Show details

[config.json](https://huggingface.co/Qwen/Qwen3.5-397B-A17B/blob/main/config.json) [License](https://huggingface.co/Qwen/Qwen3.5-397B-A17B/blob/main/LICENSE)

Scale
397B total, 17B active (4.3% active)

Context (tokens)
262,144 native (1,010,000 with YaRN)

License
Apache License 2.0

Model release date
2026-02-16

Decoder type
Sparse hybrid

Attention
3:1 Gated DeltaNet and gated attention with GQA

Layer mix
15 gated attention + 45 DeltaNet

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
30 KiB · Low

Key detail
Turns the former Qwen3-Next side branch into the new core design with 512 experts and 17B active parameters. The checkpoint includes one MTP layer for speculative decoding.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [MoE](/llm-architecture-gallery/moe/) [GQA](/llm-architecture-gallery/gqa/) [Gated Attention](/llm-architecture-gallery/gated-attention/) [Hybrid Attention](/llm-architecture-gallery/hybrid-attention/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings) [MTP](/llm-architecture-gallery/mtp/)

### Ling 2.5 (1T)
 by InclusionAI 🇨🇳

Trillion-parameter long-context model that swaps DeltaNet for Lightning Attention.

[Fact sheet](/llm-architecture-gallery/models/ling-2-5-1t/) [View in article](https://magazine.sebastianraschka.com/p/a-dream-of-spring-for-open-weight#%C2%A79-ant-groups-ling-25-1t-with-lightning-attention) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=ling-2-5-1t)

Show details

[config.json](https://huggingface.co/inclusionAI/Ling-2.5-1T/blob/main/config.json)

Scale
1T total, 63B active (6.3% active)

Context (tokens)
256K native (1M with YaRN)

License
MIT License

Model release date
2026-02-15

Decoder type
Sparse hybrid

Attention
Lightning Attention plus MLA

Layer mix
10 MLA + 70 Lightning Attention

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
11.25 KiB · Very low

Key detail
Uses a 7:1 linear-attention/MLA ratio and a much larger 63B active path.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [MLA](/llm-architecture-gallery/mla/) [Hybrid Attention](/llm-architecture-gallery/hybrid-attention/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings)

### Tiny Aya (3.35B)
 by Cohere 🇨🇦

Compact multilingual model from Cohere with a rare parallel transformer block.

[Fact sheet](/llm-architecture-gallery/models/tiny-aya-3-35b/) [View in article](https://magazine.sebastianraschka.com/p/a-dream-of-spring-for-open-weight#%C2%A710-tiny-aya-a-335b-model-with-strong-multilingual-support) [From scratch](https://github.com/rasbt/LLMs-from-scratch/tree/main/ch05/15_tiny-aya) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=tiny-aya-3-35b)

Show details

[config.json](https://huggingface.co/CohereLabs/tiny-aya-base/blob/main/config.json) [Tech report](https://arxiv.org/pdf/2603.11510)

Scale
3.35B parameters

Context (tokens)
8,192

License
Creative Commons Attribution-NonCommercial 4.0

Model release date
2026-02-13

Decoder type
Dense

Attention
GQA with 3:1 sliding-window attention

Layer mix
27 sliding-window + 9 global

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
72 KiB · Low

Key detail
Runs attention and the MLP in parallel while mixing RoPE with NoPE.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [NoPE](/llm-architecture-gallery/nope/) [GQA](/llm-architecture-gallery/gqa/) [SWA](/llm-architecture-gallery/swa/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings)

### MiniMax-M2.5 (230B)
 by MiniMax 🇨🇳

Popular 230B coder that opts for a classic architecture instead of the newer hybrid-attention ideas.

[Fact sheet](/llm-architecture-gallery/models/minimax-m2-5-230b/) [View in article](https://magazine.sebastianraschka.com/p/a-dream-of-spring-for-open-weight#%C2%A76-minimax-m25-a-strong-coder-with-only-230b-parameters) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=minimax-m2-5-230b)

Show details

[config.json](https://huggingface.co/MiniMaxAI/MiniMax-M2.5/blob/main/config.json) [Tech report](https://arxiv.org/abs/2605.26494)

Scale
230B total, 10B active (4.3% active)

Context (tokens)
196,608

License
Modified MIT License

Model release date
2026-02-12

Decoder type
Sparse MoE

Attention
GQA with QK-Norm

Layer mix
62 GQA

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
248 KiB · High

Key detail
The full-attention backbone uses 10B active parameters per token. The configuration lists three MTP modules, and the released checkpoint omits their weights.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [QK-Norm](/llm-architecture-gallery/qk-norm/) [GQA](/llm-architecture-gallery/gqa/) [SWA](/llm-architecture-gallery/swa/) [MoE](/llm-architecture-gallery/moe/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings)

### GLM-5 (744B)
 by Z.ai 🇨🇳

Huge GLM refresh that adopts both MLA and DeepSeek Sparse Attention for flagship-scale inference.

[Fact sheet](/llm-architecture-gallery/models/glm-5-744b/) [View in article](https://magazine.sebastianraschka.com/p/the-big-llm-architecture-comparison#%C2%A721-glm-5) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=glm-5-744b)

Show details

[config.json](https://huggingface.co/zai-org/GLM-5/blob/main/config.json) [Tech report](https://arxiv.org/pdf/2602.15763)

Scale
744B total, 40B active (5.4% active)

Context (tokens)
202,752

License
MIT License

Model release date
2026-02-11

Decoder type
Sparse MoE

Attention
MLA with DeepSeek Sparse Attention

Layer mix
78 MLA/DSA

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
107.25 KiB · Moderate

Key detail
Bigger than GLM-4.7, with more experts, fewer layers, and DeepSeek-style MTP.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [MLA](/llm-architecture-gallery/mla/) [MoE](/llm-architecture-gallery/moe/) [DSA](/llm-architecture-gallery/deepseek-sparse-attention/) [MTP](/llm-architecture-gallery/mtp/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings)

### Nanbeige 4.1 (3B)
 by BOSS Zhipin 🇨🇳

Small on-device oriented model that stays close to Llama 3.2 while nudging the scaling choices.

[Fact sheet](/llm-architecture-gallery/models/nanbeige-4-1-3b/) [View in article](https://magazine.sebastianraschka.com/p/a-dream-of-spring-for-open-weight#%C2%A77-nanbeige-41-3b-a-strong-llama-3-successor) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=nanbeige-4-1-3b)

Show details

[config.json](https://huggingface.co/Nanbeige/Nanbeige4.1-3B/blob/main/config.json) [Tech report](https://arxiv.org/pdf/2602.13367)

Scale
3B parameters

Context (tokens)
262,144

License
Apache License 2.0

Model release date
2026-02-10

Decoder type
Dense

Attention
GQA

Layer mix
32 GQA

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
64 KiB · Low

Key detail
Llama-like stack without tying input embeddings to the output layer.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [GQA](/llm-architecture-gallery/gqa/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings)

### Step 3.5 Flash (196B)
 by StepFun 🇨🇳

Throughput-oriented MoE model that stays competitive with much larger DeepSeek-style systems.

[Fact sheet](/llm-architecture-gallery/models/step-3-5-flash-196b/) [View in article](https://magazine.sebastianraschka.com/p/a-dream-of-spring-for-open-weight#%C2%A73-stepfuns-step-35-flash-good-performance-at-great-tokenssec-throughput) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=step-3-5-flash-196b)

Show details

[config.json](https://huggingface.co/stepfun-ai/Step-3.5-Flash/blob/main/config.json) [Tech report](https://arxiv.org/pdf/2602.10604)

Scale
196B total, 11B active (5.6% active)

Context (tokens)
262,144

License
Apache License 2.0

Model release date
2026-02-01

Decoder type
Sparse MoE

Attention
GQA with 96 sliding-window and 64 global query heads, and 8 KV heads in each layer

Layer mix
33 sliding-window + 12 global (+ 3 optional MTP layers)

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
180 KiB · High

Key detail
Uses MTP-3 during both training and inference for unusually high throughput.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [GQA](/llm-architecture-gallery/gqa/) [SWA](/llm-architecture-gallery/swa/) [MoE](/llm-architecture-gallery/moe/) [MTP](/llm-architecture-gallery/mtp/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings)

### LongCat-Flash-Lite (68.5B-A3B)
 by Meituan 🇨🇳

Meituan's LongCat-Next text backbone is a lightweight MoE that shifts a large share of parameters into N-gram embeddings while keeping sparse inference around 3B active parameters.

[Fact sheet](/llm-architecture-gallery/models/longcat-flash-lite-68-5b-a3b/) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=longcat-flash-lite-68-5b-a3b)

Show details

[config.json](https://huggingface.co/meituan-longcat/LongCat-Flash-Lite/blob/main/config.json) [Tech report](https://arxiv.org/abs/2601.21204)

Scale
68.5B total, ~3B active avg (4.4% active)

Context (tokens)
256,000

Vocabulary
131,072

License
MIT License

Model release date
2026-01-28

Decoder type
Sparse MoE

Attention
MLA with RoPE + NoPE

Layer mix
14 logical layers / 28 MLA sublayers

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
31.5 KiB · Low

Key detail
Uses N-gram embedding expansion, Shortcut MoE routing over 256 routed plus 128 zero/identity experts, and top-k 12 expert choices per token. One MTP layer can draft tokens for speculative decoding.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [MLA](/llm-architecture-gallery/mla/) [MoE](/llm-architecture-gallery/moe/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings) [SiLU](/llms-from-scratch/ch04/11_silu/) [MTP](/llm-architecture-gallery/mtp/)

### Arcee AI Trinity Large (400B)
 by Arcee AI 🇺🇸

Arcee's flagship blends several efficiency tricks into a DeepSeek-like coarse MoE design; the AA score shown here refers to the Trinity Large Thinking checkpoint.

[Fact sheet](/llm-architecture-gallery/models/arcee-ai-trinity-large-400b/) [View in article](https://magazine.sebastianraschka.com/p/the-big-llm-architecture-comparison#%C2%A720-arcee-ai-trinity-large) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=arcee-ai-trinity-large-400b)

Show details

[config.json](https://huggingface.co/arcee-ai/Trinity-Large-Base/blob/main/config.json) [Tech report](https://arxiv.org/pdf/2602.17004)

Scale
400B total, 13B active (3.3% active)

Context (tokens)
512,000

License
Apache License 2.0

Model release date
2026-01-27

Decoder type
Sparse MoE

Attention
GQA with gated attention and 3:1 sliding-window/global attention

Layer mix
45 sliding-window + 15 global

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
240 KiB · High

Key detail
Combines QK-Norm, RoPE+NoPE, sandwich norm, and a coarse-grained MoE.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [QK-Norm](/llm-architecture-gallery/qk-norm/) [NoPE](/llm-architecture-gallery/nope/) [GQA](/llm-architecture-gallery/gqa/) [SWA](/llm-architecture-gallery/swa/) [MoE](/llm-architecture-gallery/moe/) [Gated Attention](/llm-architecture-gallery/gated-attention/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings)

### Kimi K2.5 (1T)
 by Moonshot AI 🇨🇳

Native-multimodal Moonshot flagship that keeps the K2/DeepSeek-style MoE layout and pushes native context to 256k.

[Fact sheet](/llm-architecture-gallery/models/kimi-k2-5/) [View in article](https://magazine.sebastianraschka.com/p/a-dream-of-spring-for-open-weight#%C2%A72-moonshot-ais-kimi-k25-a-deepseek-like-model-at-a-1-trillion-parameter-scale) [Estimate memory](/llm-architecture-gallery/memory-calculator/?model=kimi-k2-5)

Show details

[config.json](https://huggingface.co/moonshotai/Kimi-K2.5/blob/main/config.json) [License](https://huggingface.co/moonshotai/Kimi-K2.5/blob/main/LICENSE) [Tech report](https://arxiv.org/pdf/2602.02276)

Scale
1T total, 32B active (3.2% active)

Context (tokens)
262,144

License
Modified MIT License

Model release date
2026-01-27

Decoder type
Sparse MoE

Attention
MLA

Layer mix
61 MLA

KV cache / token (bf16) [info](/llm-architecture-gallery/kv-cache-calculations/)
68.625 KiB · Low

Key detail
Keeps the 384-expert K2 backbone, but adds multimodal capabilities (not shown) and doubles the native context length.

Related concepts

[RMSNorm](/llms-from-scratch/ch04/09_rmsnorm/) [MLA](/llm-architecture-gallery/mla/) [MoE](/llm-architecture-gallery/moe/) [RoPE](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings)

  Load older architectures   39 models released before 2026

## Architecture statistics

[Active parameter ratio](/llm-architecture-gallery/active-parameter-ratio/)\
What percentage of the parameters in each MoE or hybrid model is active per token?

[Attention mechanism distribution](/llm-architecture-gallery/attention-mechanism-distribution/)\
How many models use GQA, MLA, or sliding window attention? Which ones?

## Cite / Share

Canonical URL

<https: llm-architecture-gallery="" sebastianraschka.com=""></https:>

Short Description

A curated LLM Architecture Gallery with model architecture figures, compact fact sheets, source links, implementation links, and comparison tools for modern language models.

BibTeX

``` cite-share__code
@misc{raschka2026llmarchitecturegallery,
  author = {Raschka, Sebastian},
  title = {LLM Architecture Gallery},
  year = {2026},
  month = {March},
  url = {https://sebastianraschka.com/llm-architecture-gallery/},
  note = {Accessed: 2026-12-28}
}
```

Suggested Share Text

LLM Architecture Gallery by Sebastian Raschka: https://sebastianraschka.com/llm-architecture-gallery/

## Support this project

Your support helps me maintain and expand the gallery. The downloads below are a thank-you for paid Ahead of AI subscribers.

###  Architecture images

Download all diagrams and use the poster builder to make your own poster.

[Download Images](https://magazine.sebastianraschka.com/perks)

###  Model metadata

Download model specs as YAML, including KV-cache element counts and BF16 sizes per token.

[Download Metadata](https://magazine.sebastianraschka.com/perks)

[Subscribe](https://magazine.sebastianraschka.com/subscribe)

## Architecture preview

View in article

[image: Architecture preview]
