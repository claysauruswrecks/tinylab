---
source_url: https://sebastianraschka.com/llm-architecture-gallery/
ingested: 2026-12-28
kind: web-capture
sha256: dc1e26bf1ab7f9e1fb7e3e01043308aab774a4d27bd874e90beca3cd0ba4600f
---
<div id="main-content" class="page-content" role="main" tabindex="-1">

<div class="wrapper">

<div class="post">

<div class="post-header">

# LLM Architecture Gallery

</div>

<div class="llm-architecture-overview" gallery-density="compact">

<div class="llm-architecture-overview__subheading">

152 models [Updated Dec 26, 2026](/llm-architecture-gallery/changelog/ "View changes") <a href="/llm-architecture-gallery/rss.xml" rel="alternate" type="application/rss+xml" aria-label="Gallery changelog RSS feed"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIiB2aWV3Ym94PSIwIDAgMjQgMjQiIGFyaWEtaGlkZGVuPSJ0cnVlIiBmb2N1c2FibGU9ImZhbHNlIj48Y2lyY2xlIGN4PSI2LjE4IiBjeT0iMTcuODIiIHI9IjIuMTgiPjwvY2lyY2xlPjxwYXRoIGQ9Ik00IDQuNDR2Mi44M2M3LjAzIDAgMTIuNzMgNS43IDEyLjczIDEyLjczaDIuODNjMC04LjU5LTYuOTctMTUuNTYtMTUuNTYtMTUuNTZ6bTAgNS42NnYyLjgzYzMuOSAwIDcuMDcgMy4xNyA3LjA3IDcuMDdoMi44M2MwLTUuNDctNC40My05LjktOS45LTkuOXoiIC8+PC9zdmc+" class="fa site-icon" /></a>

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

[<img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIiB2aWV3Ym94PSIwIDAgMjQgMjQiIGFyaWEtaGlkZGVuPSJ0cnVlIiBmb2N1c2FibGU9ImZhbHNlIj48cGF0aCBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIxLjgiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgc3Ryb2tlLWxpbmVqb2luPSJyb3VuZCIgZD0iTTcgNyAyIDEybDUgNW0xMC0xMCA1IDUtNSA1TTE0IDRsLTQgMTYiIC8+PC9zdmc+" class="fa site-icon" /> Implement a GPT Model From Scratch](https://github.com/rasbt/LLMs-from-scratch/tree/main/ch04)

</div>

<a href="/llm-architecture-gallery/compare/" id="architecture-diff-tool"><img src="data:image/svg+xml;base64,PHN2ZyB2aWV3Ym94PSIwIDAgMjQgMjQiIGFyaWEtaGlkZGVuPSJ0cnVlIj48cmVjdCB4PSIzIiB5PSI0IiB3aWR0aD0iNyIgaGVpZ2h0PSIxNiIgcng9IjEuNSIgLz48cmVjdCB4PSIxNCIgeT0iNCIgd2lkdGg9IjciIGhlaWdodD0iMTYiIHJ4PSIxLjUiIC8+PC9zdmc+" /> Compare models</a> [![](data:image/svg+xml;base64,PHN2ZyB2aWV3Ym94PSIwIDAgMjQgMjQiIGFyaWEtaGlkZGVuPSJ0cnVlIj48cmVjdCB4PSI0IiB5PSIyIiB3aWR0aD0iMTYiIGhlaWdodD0iMjAiIHJ4PSIyIiAvPjxwYXRoIGQ9Ik04IDdoOE04IDEyaC4xTTEyIDEyaC4xTTE2IDEyaC4xTTggMTdoLjFNMTIgMTdoLjFNMTYgMTdoLjEiIC8+PC9zdmc+) Memory calculator](/llm-architecture-gallery/memory-calculator/) <a href="/llm-architecture-gallery/open-weight-gap/" id="open-weight-gap"><img src="data:image/svg+xml;base64,PHN2ZyB2aWV3Ym94PSIwIDAgMjQgMjQiIGFyaWEtaGlkZGVuPSJ0cnVlIj48cGF0aCBkPSJNMyAzdjE4aDE4TTcgMTVsNC01IDQgMiA2LTgiIC8+PC9zdmc+" /> Open-weight gap</a> [![](data:image/svg+xml;base64,PHN2ZyB2aWV3Ym94PSIwIDAgMjQgMjQiIGFyaWEtaGlkZGVuPSJ0cnVlIj48cGF0aCBkPSJNNSAzaDE0YTIgMiAwIDAgMSAyIDJ2MTFhMiAyIDAgMCAxLTIgMkg4bC01IDRWNWEyIDIgMCAwIDEgMi0yWk0xMiA3djRtMCAzaC4wMSIgLz48L3N2Zz4=) Report issues](https://github.com/rasbt/llm-architecture-gallery/issues/new)

[Download diagrams and model metadata](#support-project-heading)

## Model architectures

<div class="llm-architecture-overview__sort" gallery-sort="" hidden="">

<img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIiB2aWV3Ym94PSIwIDAgMjQgMjQiIGFyaWEtaGlkZGVuPSJ0cnVlIiBmb2N1c2FibGU9ImZhbHNlIj48cGF0aCBkPSJNMTUuNSAxNGgtLjc5bC0uMjgtLjI3QTYuNDcgNi40NyAwIDAgMCAxNiA5LjUgNi41IDYuNSAwIDEgMCA5LjUgMTZjMS42MSAwIDMuMDktLjU5IDQuMjMtMS41N2wuMjcuMjh2Ljc5bDUgNC45OUwyMC40OSAxOWwtNC45OS01em0tNiAwQzcuMDEgMTQgNSAxMS45OSA1IDkuNVM3LjAxIDUgOS41IDUgMTQgNy4wMSAxNCA5LjUgMTEuOTkgMTQgOS41IDE0eiIgLz48L3N2Zz4=" class="fa site-icon" /> Newest first Oldest first AA Index v5.1 score AA Index v5.0.2 score AA Index v4.3.2 score A-Z Company Country Size

![](data:image/svg+xml;base64,PHN2ZyB2aWV3Ym94PSIwIDAgMjQgMjQiIGFyaWEtaGlkZGVuPSJ0cnVlIj48cGF0aCBkPSJNMyA3aDRtNCAwaDEwTTMgMTdoMTBtNCAwaDQiIC8+PGNpcmNsZSBjeD0iOSIgY3k9IjciIHI9IjIiPjwvY2lyY2xlPjxjaXJjbGUgY3g9IjE1IiBjeT0iMTciIHI9IjIiPjwvY2lyY2xlPjwvc3ZnPg==) Filters

<div id="gallery-filters" class="llm-architecture-overview__filters" hidden="">

<span class="llm-architecture-overview__sort-label">Released</span> Any date Last 6 months Last 12 months 2026 2025 2024 and earlier <span class="llm-architecture-overview__sort-label">Total parameters</span> Any size Under 3B 3B to 15B 15B to 70B 70B to 200B 200B to 500B 500B+ <span class="llm-architecture-overview__sort-label">Architecture</span> Any architecture Dense MoE Hybrid Recurrent <span class="llm-architecture-overview__sort-label">Company</span> Any company <span class="llm-architecture-overview__sort-label">View</span> Detailed Compact

</div>

</div>

<div class="llm-architecture-overview__loading">

Browse <span gallery-jump-count="">all 152 models</span><span class="llm-architecture-overview__qualifier"> alphabetically</span>

<a href="/llm-architecture-gallery/models/aliceai-foundation-80b-a3b-base/" class="llm-architecture-overview__jump-link" data-sort-key="aliceai-foundation-80b-a3b-base" data-sort-label="AliceAI-Foundation (80B-A3B-Base)" data-sort-date="2026-09-21" data-sort-size="80B total, 3B active (3.8% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="N/A" data-company="Yandex" data-decoder-type="Sparse hybrid" data-search-text="aliceai-foundation 80b-a3b-base aliceai-foundation (80b-a3b-base) yandex yandex&#39;s aliceai base model repeats a group of three kimi delta attention layers and one gated grouped-query attention layer 12 times. all 48 layers use a mixture of experts. sparse hybrid kimi delta attention and gated gqa with 16 query heads and 2 kv heads 80b total, 3b active (3.8% active) block attention residuals let each group of layers learn how much to draw from earlier blocks. each moe layer selects 10 of 512 routed experts and one shared expert per token.">AliceAI-Foundation (80B-A3B-Base)</a> <a href="/llm-architecture-gallery/models/amazon-ergo-1-1t-a55b/" class="llm-architecture-overview__jump-link" data-sort-key="amazon-ergo-1-1t-a55b" data-sort-label="Amazon Ergo (1.1T-A55B)" data-sort-date="2026-12-01" data-sort-size="1.1T total, 55B active (5.0% active)" data-sort-aai-v5_1="34.8" data-sort-aai-v5="38.0" data-sort-aai-v4="N/A" data-company="Amazon" data-decoder-type="Sparse MoE" data-search-text="amazon ergo 1.1t-a55b amazon ergo (1.1t-a55b) amazon amazon ergo pairs three 512-token sliding-window attention layers with one global layer. the first of its 64 decoder blocks uses a dense feed-forward network. each of the other 63 activates eight routed experts and one shared expert per token. sparse moe gqa with 64 query heads, 8 kv heads, and q/k rmsnorm. local layers use rope and global layers use nope. 1.1t total, 55b active (5.0% active) the sigmoid router reads all 8,192 input dimensions and selects 8 of 256 routed experts. each expert applies relu² and rmsnorm. the model adds the shared expert’s output to the weighted sum of routed outputs.">Amazon Ergo (1.1T-A55B)</a> <a href="/llm-architecture-gallery/models/antares-1b/" class="llm-architecture-overview__jump-link" data-sort-key="antares-1b" data-sort-label="Antares (1B)" data-sort-date="2026-07-21" data-sort-size="1B parameters" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="N/A" data-company="Cisco" data-decoder-type="Dense" data-search-text="antares 1b antares (1b) cisco cisco foundation ai&#39;s compact terminal agent uses a dense granite 4.0 backbone and is post-trained with sft and grpo for vulnerability localization. dense gqa with rope 1b parameters retains granite 4.0&#39;s mup scaling multipliers and tied input/output embeddings, then adds sft and grpo for terminal-based vulnerability localization.">Antares (1B)</a> <a href="/llm-architecture-gallery/models/arcee-ai-trinity-large-400b/" class="llm-architecture-overview__jump-link" data-sort-key="arcee-ai-trinity-large-400b" data-sort-label="Arcee AI Trinity Large (400B)" data-sort-date="2026-01-27" data-sort-size="400B total, 13B active (3.3% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="10.8" data-company="Arcee AI" data-decoder-type="Sparse MoE" data-search-text="arcee ai trinity large 400b arcee ai trinity large (400b) arcee ai arcee&#39;s flagship blends several efficiency tricks into a deepseek-like coarse moe design; the aa score shown here refers to the trinity large thinking checkpoint. sparse moe gqa with gated attention and 3:1 sliding-window/global attention 400b total, 13b active (3.3% active) combines qk-norm, rope+nope, sandwich norm, and a coarse-grained moe.">Arcee AI Trinity Large (400B)</a> <a href="/llm-architecture-gallery/models/btl-3-27b/" class="llm-architecture-overview__jump-link" data-sort-key="btl-3-27b" data-sort-label="BTL-3 (27B)" data-sort-date="2026-07-20" data-sort-size="27B base + 934 MB LoRA adapter" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="N/A" data-company="Bad Theory Labs" data-decoder-type="Dense hybrid" data-search-text="btl-3 27b btl-3 (27b) bad theory labs agent-oriented qwen3.6-27b derivative that adds a rank-32 lora adapter for coding, structured tool use, and long multi-turn execution. dense hybrid 3:1 gated deltanet and gated attention with gqa 27b base + 934 mb lora adapter retains qwen3.6-27b&#39;s 64-layer hybrid stack while adapting its attention, deltanet, and ffn projections through rank-32 lora. the mtp head ships with the qwen base model. btl-3 distributes only the adapter.">BTL-3 (27B)</a> <a href="/llm-architecture-gallery/models/command-a-218b-a25b/" class="llm-architecture-overview__jump-link" data-sort-key="command-a-218b-a25b" data-sort-label="Command A+ (218B-A25B)" data-sort-date="2026-05-20" data-sort-size="218B total, 25B active/token (11.5% active)" data-sort-aai-v5_1="5.9" data-sort-aai-v5="6.2" data-sort-aai-v4="13.1" data-company="Cohere" data-decoder-type="Sparse MoE" data-search-text="command a+ 218b-a25b command a+ (218b-a25b) cohere cohere&#39;s open sparse moe model scales the command a parallel transformer block to 218b total parameters while keeping 25b active per token. sparse moe 16:1 gqa with 3:1 sliding-window/global attention 218b total, 25b active/token (11.5% active) runs attention and moe in parallel, which cohere reports gives similar quality to a sequential block with better throughput.">Command A+ (218B-A25B)</a> <a href="/llm-architecture-gallery/models/datology-xl-30b-a3b/" class="llm-architecture-overview__jump-link" data-sort-key="datology-xl-30b-a3b" data-sort-label="Datology XL (30B-A3B)" data-sort-date="2026-11-16" data-sort-size="30.4B total, 3.26B active (10.7% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="N/A" data-company="DatologyAI" data-decoder-type="Sparse MoE" data-search-text="datology xl 30b-a3b datology xl (30b-a3b) datologyai qwen3-style research model, included for its excellent technical report on data curation, optimization, and controlled training experiments. sparse moe gqa with qk-norm and rope 30.4b total, 3.26b active (10.7% active) uses qwen3-30b-a3b&#39;s 48-layer backbone with 8 of 128 experts active per token, the deepseek v4 tokenizer, and adamh optimization with explicit weight-norm constraints.">Datology XL (30B-A3B)</a> <a href="/llm-architecture-gallery/models/deepseek-r1/" id="card-deepseek-r1" class="llm-architecture-overview__jump-link" data-sort-key="deepseek-r1" data-sort-label="DeepSeek R1 (671B)" data-sort-date="2025-01-20" data-sort-size="671B total, 37B active (5.5% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="11.4" data-company="DeepSeek" data-decoder-type="Sparse MoE" data-search-text="deepseek r1 deepseek r1 (671b) deepseek reasoning-tuned deepseek model built on the v3 architecture rather than a new base design. sparse moe mla 671b total, 37b active (5.5% active) architecture matches deepseek v3, including the mtp-1 path; the main change is the reasoning-oriented training recipe."><span id="section-5" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span> DeepSeek R1 (671B)</a> <a href="/llm-architecture-gallery/models/deepseek-v3/" id="card-deepseek-v3" class="llm-architecture-overview__jump-link" data-sort-key="deepseek-v3" data-sort-label="DeepSeek V3 (671B)" data-sort-date="2024-12-26" data-sort-size="671B total, 37B active (5.5% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="8.5" data-company="DeepSeek" data-decoder-type="Sparse MoE" data-search-text="deepseek v3 deepseek v3 (671b) deepseek deepseek&#39;s flagship template kicked off the recent wave of large open moe models. sparse moe mla 671b total, 37b active (5.5% active) uses a dense prefix, shared expert, and mtp-1 objective to keep a very large model practical."><span id="section-4" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span> DeepSeek V3 (671B)</a> <a href="/llm-architecture-gallery/models/deepseek-v3-2/" id="card-deepseek-v3-2" class="llm-architecture-overview__jump-link" data-sort-key="deepseek-v3-2" data-sort-label="DeepSeek V3.2 (671B)" data-sort-date="2025-12-01" data-sort-size="671B total, 37B active (5.5% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="16.0" data-company="DeepSeek" data-decoder-type="Sparse MoE" data-search-text="deepseek v3.2 deepseek v3.2 (671b) deepseek deepseek&#39;s successor keeps the v3 template but adds sparse attention to cut long-context costs. sparse moe mla with deepseek sparse attention 671b total, 37b active (5.5% active) adds sparse attention while retaining the deepseek v3-style mtp path."><span id="section-15" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span> DeepSeek V3.2 (671B)</a> <a href="/llm-architecture-gallery/models/deepseek-v4-flash/" class="llm-architecture-overview__jump-link" data-sort-key="deepseek-v4-flash" data-sort-label="DeepSeek V4-Flash (284B)" data-sort-date="2026-04-24" data-sort-size="284B total, 13B active (4.6% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="34.3" data-company="DeepSeek" data-decoder-type="Sparse MoE" data-search-text="deepseek v4-flash deepseek v4-flash (284b) deepseek deepseek&#39;s efficient v4 preview keeps the million-token architecture while reducing the moe scale to 284b parameters and 13b active parameters. sparse moe mla-style csa/hca with mhc 284b total, 13b active (4.6% active) uses 256 experts, 6 routed plus 1 shared expert per token, hash-based routing, compressed attention, and the v4 mtp path.">DeepSeek V4-Flash (284B)</a> <a href="/llm-architecture-gallery/models/deepseek-v4-pro/" class="llm-architecture-overview__jump-link" data-sort-key="deepseek-v4-pro" data-sort-label="DeepSeek V4-Pro (1.6T)" data-sort-date="2026-04-24" data-sort-size="1.6T total, 49B active (3.1% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="36.0" data-company="DeepSeek" data-decoder-type="Sparse MoE" data-search-text="deepseek v4-pro deepseek v4-pro (1.6t) deepseek deepseek&#39;s flagship v4 preview scales to 1.6t parameters and introduces compressed sparse attention plus manifold-constrained hyper-connections for million-token contexts. sparse moe mla-style csa/hca with mhc 1.6t total, 49b active (3.1% active) uses 384 experts, 6 routed plus 1 shared expert per token, hash-based routing, compressed attention caches, and the v4 mtp path.">DeepSeek V4-Pro (1.6T)</a> <a href="/llm-architecture-gallery/models/deepseek-v4-1-flash-1017/" class="llm-architecture-overview__jump-link" data-sort-key="deepseek-v4-1-flash-1017" data-sort-label="DeepSeek-V4.1-Flash-1017 (552B)" data-sort-date="2026-10-17" data-sort-size="552B backbone + 196B Engram; 8B active prefill, 16B active decode (2.9% of backbone)" data-sort-aai-v5_1="31.2" data-sort-aai-v5="32.4" data-sort-aai-v4="N/A" data-company="DeepSeek" data-decoder-type="Sparse MoE (causal encoder-decoder)" data-search-text="deepseek-v4.1-flash-1017 deepseek-v4.1-flash-1017 (552b) deepseek the october 17 checkpoint uses a 20-layer causal encoder and a 20-layer decoder with csa2 cache sharing and engram memory. the figure shows the text backbone. sparse moe (causal encoder-decoder) mla-style csa2 + swa with cross-layer kv and sparse-index reuse 552b backbone + 196b engram; 8b active prefill, 16b active decode (2.9% of backbone) decoder global kv comes from final encoder states. single-pass mhc mixes four residual streams around each attention and moe sublayer. the three draft layers implement dspark.">DeepSeek-V4.1-Flash-1017 (552B)</a> <a href="/llm-architecture-gallery/models/deepseek-v4-1-flash-1214/" class="llm-architecture-overview__jump-link" data-sort-key="deepseek-v4-1-flash-1214" data-sort-label="DeepSeek-V4.1-Flash-1214 (552B)" data-sort-date="2026-12-14" data-sort-size="552B backbone + 196B Engram; 8B active prefill, 16B active decode (2.9% of backbone)" data-sort-aai-v5_1="37.7" data-sort-aai-v5="N/A" data-sort-aai-v4="N/A" data-company="DeepSeek" data-decoder-type="Sparse MoE (causal encoder-decoder)" data-search-text="deepseek-v4.1-flash-1214 deepseek-v4.1-flash-1214 (552b) deepseek the december 14 checkpoint uses a 20-layer causal encoder and a 20-layer decoder with csa2 cache sharing and engram memory. the figure shows the text backbone. sparse moe (causal encoder-decoder) mla-style csa2 + swa with cross-layer kv and sparse-index reuse 552b backbone + 196b engram; 8b active prefill, 16b active decode (2.9% of backbone) decoder global kv comes from final encoder states. single-pass mhc mixes four residual streams around each attention and moe sublayer. the three draft layers implement dspark.">DeepSeek-V4.1-Flash-1214 (552B)</a> <a href="/llm-architecture-gallery/models/domyn-edge-3-93b/" class="llm-architecture-overview__jump-link" data-sort-key="domyn-edge-3-93b" data-sort-label="Domyn Edge (3.93B)" data-sort-date="2026-10-20" data-sort-size="3.93B parameters" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="N/A" data-company="Domyn" data-decoder-type="Dense" data-search-text="domyn edge 3.93b domyn edge (3.93b) domyn domyn edge uses wider heads in its global attention layers. domyn trained it on sequences up to 1,048,576 tokens and recommends 262,144 for inference. dense gqa with 32 query heads and 8 kv heads. local layers use 64-dimensional heads with rope and look back 1,024 tokens. global layers use 256-dimensional heads and nope. 3.93b parameters the 2,560-wide decoder uses tied embeddings and a 9,728-wide swiglu feed-forward layer. each block applies rmsnorm before and after both sublayers. qk-norm learns a scale for keys only.">Domyn Edge (3.93B)</a> <a href="/llm-architecture-gallery/models/dory1-0-4b/" class="llm-architecture-overview__jump-link" data-sort-key="dory1-0-4b" data-sort-label="Dory1.0 (4B)" data-sort-date="2026-10-16" data-sort-size="4B parameters" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="N/A" data-company="NVIDIA" data-decoder-type="Dense" data-search-text="dory1.0 4b dory1.0 (4b) nvidia nvidia&#39;s dense looped transformer applies a shared 20-block core twice between 8-block input and output stacks, using normalized gpt (ngpt) residual updates. dense gated gqa; 3:1 sliding-window/full, rope 4b parameters reinjects the input-stack output before each recurrent pass. the 36 distinct blocks give 56 block applications by default, with l2-normalized residual updates and a 1,024-token attention window.">Dory1.0 (4B)</a> <a href="/llm-architecture-gallery/models/dory2-0-4b/" class="llm-architecture-overview__jump-link" data-sort-key="dory2-0-4b" data-sort-label="Dory2.0 (4B)" data-sort-date="2026-12-22" data-sort-size="4B parameters" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="N/A" data-company="NVIDIA" data-decoder-type="Dense hybrid" data-search-text="dory2.0 4b dory2.0 (4b) nvidia dory2.0 has 52 layers, and you can run the middle 24 layers one to four times per request. with two passes, for example, a token goes through 14 + 24 + 24 + 14 = 76 layers. dense hybrid gated deltaproduct (3 householder updates per token) and full gqa (24 query heads, 8 kv heads) 4b parameters each pass adds back the output of the 14 input layers. rank-256 adapters tell the model which pass it’s on and how many passes you requested.">Dory2.0 (4B)</a> <a href="/llm-architecture-gallery/models/dr-tulu2-4b/" class="llm-architecture-overview__jump-link" data-sort-key="dr-tulu2-4b" data-sort-label="DR-Tulu2 (4B)" data-sort-date="2026-12-01" data-sort-size="4.54B total (including the vision encoder)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="N/A" data-company="Ai2" data-decoder-type="Dense hybrid" data-search-text="dr-tulu2 4b dr-tulu2 (4b) ai2 ai2 trained qwen3.5-4b to search and read sources over multiple turns. the diagram shows its 32-layer language decoder, which uses a dense swiglu feed-forward network with an intermediate width of 9,216 in every layer. dense hybrid gated deltanet and gated gqa with 16 query heads and 4 kv heads 4.54b total (including the vision encoder) every fourth layer uses full attention with rope on 64 of each head’s 256 dimensions. the three intervening gated deltanet layers keep a fixed-size recurrent state. ai2&#39;s checkpoint omits the mtp head listed in its config.">DR-Tulu2 (4B)</a> <a href="/llm-architecture-gallery/models/ember-1/" class="llm-architecture-overview__jump-link" data-sort-key="ember-1" data-sort-label="Ember-1 (2.8T)" data-sort-date="2026-09-23" data-sort-size="2.8T total, 104B active (3.7% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="N/A" data-company="Fireworks AI" data-decoder-type="Sparse hybrid" data-search-text="ember-1 ember-1 (2.8t) fireworks ai fireworks&#39; kimi k3 derivative, post-trained for shorter reasoning traces. architecture details follow the published kimi k3 base model; the diagram focuses on its text backbone. sparse hybrid 3:1 kimi delta attention and gated mla with nope 2.8t total, 104b active (3.7% active) inherits kimi k3&#39;s eight block attention residual groups and stable latentmoe, with one dense layer followed by 92 moe layers.">Ember-1 (2.8T)</a> <a href="/llm-architecture-gallery/models/ernie-5-5-flash-base/" class="llm-architecture-overview__jump-link" data-sort-key="ernie-5-5-flash-base" data-sort-label="ERNIE 5.5 Flash Base (280B)" data-sort-date="2026-11-05" data-sort-size="280B total, 14B active (5.0% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="N/A" data-company="Baidu" data-decoder-type="Sparse MoE" data-search-text="ernie 5.5 flash base ernie 5.5 flash base (280b) baidu text-only base model with 37 heavily compressed attention layers and 6 mla/dsa layers. pretrained with up to 128k tokens of context; fine-tuning and inference support 1m tokens. sparse moe gated hca and mla with deepseek sparse attention, vha, and qk-norm 280b total, 14b active (5.0% active) four-stream mhc surrounds attention and latent moe. two sigmoid routers select 10 of 512 routed experts, alongside one always-active shared expert. echo reuses the final backbone layer for multi-token prediction.">ERNIE 5.5 Flash Base (280B)</a> <a href="/llm-architecture-gallery/models/gemma-3-270m/" id="card-gemma-3-270m" class="llm-architecture-overview__jump-link" data-sort-key="gemma-3-270m" data-sort-label="Gemma 3 (270M)" data-sort-date="2025-08-14" data-sort-size="270M parameters" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="5.1" data-company="Google" data-decoder-type="Dense" data-search-text="gemma 3 270m gemma 3 (270m) google tiny gemma 3 variant that preserves the family&#39;s local-global attention recipe at a toy scale. dense multi-query attention with qk-norm and 5:1 sliding-window/global attention 270m parameters keeps the gemma 3 stack shape while shrinking down to 4 attention heads, a single kv head, and the same 262k vocabulary.">Gemma 3 (270M)</a> <a href="/llm-architecture-gallery/models/gemma-3-27b/" id="card-gemma-3-27b" class="llm-architecture-overview__jump-link" data-sort-key="gemma-3-27b" data-sort-label="Gemma 3 (27B)" data-sort-date="2025-03-11" data-sort-size="27B parameters" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="4.9" data-company="Google" data-decoder-type="Dense" data-search-text="gemma 3 27b gemma 3 (27b) google gemma&#39;s flagship text stack leans on local attention more aggressively than gemma 2. dense gqa with qk-norm and 5:1 sliding-window/global attention 27b parameters built around a 27b sweet spot with heavier local attention and a large 262k multilingual vocabulary."><span id="section-6" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span> Gemma 3 (27B)</a> <a href="/llm-architecture-gallery/models/gemma-4-12b/" class="llm-architecture-overview__jump-link" data-sort-key="gemma-4-12b" data-sort-label="Gemma 4 (12B)" data-sort-date="2026-06-03" data-sort-size="12B parameters" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="9.4" data-company="Google" data-decoder-type="Dense" data-search-text="gemma 4 12b gemma 4 (12b) google dense gemma 4 12b unified uses an encoder-free multimodal input path, while its text decoder keeps the 31b-style local-global attention recipe. dense gqa with qk-norm, unified k/v on global layers, p-rope on global layers, and 5:1 sliding-window/global attention 12b parameters figure shows the 48-layer text decoder; the full 12b unified model also projects audio, image, and video inputs directly into the decoder input stream.">Gemma 4 (12B)</a> <a href="/llm-architecture-gallery/models/gemma-4-26b-a4b/" class="llm-architecture-overview__jump-link" data-sort-key="gemma-4-26b-a4b" data-sort-label="Gemma 4 (26B-A4B)" data-sort-date="2026-04-02" data-sort-size="25.2B total, 3.8B active (15.1% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="13.1" data-company="Google" data-decoder-type="Sparse MoE" data-search-text="gemma 4 26b-a4b gemma 4 (26b-a4b) google sparse gemma 4 variant that keeps the local:global attention backbone while swapping dense ffns for moe layers. sparse moe gqa with qk-norm, unified k/v on global layers, p-rope on global layers, and 5:1 sliding-window/global attention 25.2b total, 3.8b active (15.1% active) uses 128 total experts with only 8 routed plus 1 shared expert active per token.">Gemma 4 (26B-A4B)</a> <a href="/llm-architecture-gallery/models/gemma-4-31b/" class="llm-architecture-overview__jump-link" data-sort-key="gemma-4-31b" data-sort-label="Gemma 4 (31B)" data-sort-date="2026-04-02" data-sort-size="30.7B parameters" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="13.9" data-company="Google" data-decoder-type="Dense" data-search-text="gemma 4 31b gemma 4 (31b) google dense gemma 4 scales the family to a 256k-context multimodal checkpoint without changing the core local-global recipe much. dense gqa with qk-norm, unified k/v on global layers, p-rope on global layers, and 5:1 sliding-window/global attention 30.7b parameters carries gemma&#39;s unusual pre/post-norm stack into a larger 31b dense model with 256k context.">Gemma 4 (31B)</a> <a href="/llm-architecture-gallery/models/gemma-4-e2b/" class="llm-architecture-overview__jump-link" data-sort-key="gemma-4-e2b" data-sort-label="Gemma 4 (E2B)" data-sort-date="2026-04-02" data-sort-size="5.1B parameters (2.3B effective)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="6.5" data-company="Google" data-decoder-type="Dense" data-search-text="gemma 4 e2b gemma 4 (e2b) google smallest gemma 4 edge model keeps the family&#39;s hybrid attention stack and adds native audio on a phone-scale multimodal footprint. uses per-layer embeddings, which add small layer-specific token vectors without scaling the full compute path, so its compute footprint is closer to 2.3b than a full 5.1b dense model. dense multi-query attention with qk-norm, cross-layer kv sharing, p-rope on global layers, and 4:1 sliding-window/global attention 5.1b parameters (2.3b effective) the first 15 layers have a 6,144-wide gelu mlp. the final 20 reuse earlier kv tensors and double the mlp width to 12,288.">Gemma 4 (E2B)</a> <a href="/llm-architecture-gallery/models/gemma-4-e4b/" class="llm-architecture-overview__jump-link" data-sort-key="gemma-4-e4b" data-sort-label="Gemma 4 (E4B)" data-sort-date="2026-04-02" data-sort-size="8B parameters (4.5B effective)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="7.5" data-company="Google" data-decoder-type="Dense" data-search-text="gemma 4 e4b gemma 4 (e4b) google larger gemma 4 edge variant keeps the same multimodal hybrid recipe but doubles width and kv heads for a stronger 128k mobile checkpoint. uses per-layer embeddings, which add small layer-specific token vectors without scaling the full compute path, so its compute footprint is closer to 4.5b than a full 8b dense model. dense gqa with qk-norm, cross-layer kv sharing, p-rope on global layers, and 5:1 sliding-window/global attention 8b parameters (4.5b effective) the first 24 layers produce the kv cache for all 42 layers. each layer uses 2 kv heads and a 10,240-wide gelu mlp.">Gemma 4 (E4B)</a> <a href="/llm-architecture-gallery/models/gigachat-4-708b-a41b/" class="llm-architecture-overview__jump-link" data-sort-key="gigachat-4-708b-a41b" data-sort-label="GigaChat 4 (708B-A41B)" data-sort-date="2026-11-26" data-sort-size="708B total, 41B active (5.8% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="N/A" data-company="Sber" data-decoder-type="Sparse hybrid" data-search-text="gigachat 4 708b-a41b gigachat 4 (708b-a41b) sber gigachat 4 uses gated deltanet in three of every four decoder layers. the fourth uses gated multi-head latent attention with a sparse indexer that selects up to 2,048 earlier tokens per query. sparse hybrid gated deltanet and gated mla with deepseek sparse attention 708b total, 41b active (5.8% active) the first three feed-forward layers are dense. each of the remaining 61 layers activates 8 of 256 routed experts and one shared expert per token.">GigaChat 4 (708B-A41B)</a> <a href="/llm-architecture-gallery/models/glm-4-5-355b/" id="card-glm-4-5-355b" class="llm-architecture-overview__jump-link" data-sort-key="glm-4-5-355b" data-sort-label="GLM-4.5 (355B)" data-sort-date="2025-07-28" data-sort-size="355B total, 32B active (9% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="12.8" data-company="Z.ai" data-decoder-type="Sparse MoE" data-search-text="glm-4.5 355b glm-4.5 (355b) z.ai agent-oriented instruction/reasoning hybrid that borrows deepseek&#39;s dense-prefix moe layout. sparse moe gqa with qk-norm 355b total, 32b active (9% active) starts with three dense layers before moe routing, keeps a shared expert, and uses mtp during training."><span id="section-10" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span> GLM-4.5 (355B)</a> <a href="/llm-architecture-gallery/models/glm-4-5-air/" id="card-glm-4-5-air" class="llm-architecture-overview__jump-link" data-sort-key="glm-4-5-air" data-sort-label="GLM-4.5-Air (106B)" data-sort-date="2025-07-28" data-sort-size="106B total, 12B active (11.3% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="11.1" data-company="Z.ai" data-decoder-type="Sparse MoE" data-search-text="glm-4.5-air glm-4.5-air (106b) z.ai compact glm-4.5 companion that keeps the same agent-oriented sparse moe recipe at a smaller serving footprint. sparse moe gqa 106b total, 12b active (11.3% active) shrinks the glm-4.5 layout to 46 layers, keeps the dense warmup, and inherits the mtp training recipe."><span id="section-35" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span> GLM-4.5-Air (106B)</a> <a href="/llm-architecture-gallery/models/glm-4-7-355b/" id="card-glm-4-7-355b" class="llm-architecture-overview__jump-link" data-sort-key="glm-4-7-355b" data-sort-label="GLM-4.7 (355B)" data-sort-date="2025-12-22" data-sort-size="355B total, 32B active (9% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="17.4" data-company="Z.ai" data-decoder-type="Sparse MoE" data-search-text="glm-4.7 355b glm-4.7 (355b) z.ai immediate glm predecessor that stays closer to the older glm-4.5 style before the mla shift. sparse moe gqa with qk-norm 355b total, 32b active (9% active) serves as the pre-mla, pre-sparse-attention baseline and uses an mtp-3-style setup."><span id="section-19" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span> GLM-4.7 (355B)</a> <a href="/llm-architecture-gallery/models/glm-5-744b/" class="llm-architecture-overview__jump-link" data-sort-key="glm-5-744b" data-sort-label="GLM-5 (744B)" data-sort-date="2026-02-11" data-sort-size="744B total, 40B active (5.4% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="21.8" data-company="Z.ai" data-decoder-type="Sparse MoE" data-search-text="glm-5 744b glm-5 (744b) z.ai huge glm refresh that adopts both mla and deepseek sparse attention for flagship-scale inference. sparse moe mla with deepseek sparse attention 744b total, 40b active (5.4% active) bigger than glm-4.7, with more experts, fewer layers, and deepseek-style mtp.">GLM-5 (744B)</a> <a href="/llm-architecture-gallery/models/glm-5-1/" class="llm-architecture-overview__jump-link" data-sort-key="glm-5-1" data-sort-label="GLM-5.1 (744B)" data-sort-date="2026-04-07" data-sort-size="744B total, 40B active (5.4% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="26.1" data-company="Z.ai" data-decoder-type="Sparse MoE" data-search-text="glm-5.1 glm-5.1 (744b) z.ai post-trained glm refresh that keeps the glm-5 backbone intact but targets stronger long-horizon agentic coding. sparse moe mla with deepseek sparse attention 744b total, 40b active (5.4% active) architecture stays aligned with glm-5, including its mtp-capable backbone; the main shift is post-training.">GLM-5.1 (744B)</a> <a href="/llm-architecture-gallery/models/glm-5-2/" class="llm-architecture-overview__jump-link" data-sort-key="glm-5-2" data-sort-label="GLM-5.2 (744B)" data-sort-date="2026-06-17" data-sort-size="744B total, 40B active (5.4% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="33.7" data-company="Z.ai" data-decoder-type="Sparse MoE" data-search-text="glm-5.2 glm-5.2 (744b) z.ai long-context glm refresh that keeps the 744b sparse moe backbone and adds indexshare for 1m-token dsa inference. sparse moe mla with deepseek sparse attention and indexshare 744b total, 40b active (5.4% active) reuses each full dsa indexer result across the next three layers, making 1m-token sparse attention cheaper. the checkpoint includes one mtp layer.">GLM-5.2 (744B)</a> <a href="/llm-architecture-gallery/models/glm-5-3-flash/" class="llm-architecture-overview__jump-link" data-sort-key="glm-5-3-flash" data-sort-label="GLM-5.3-Flash (320B)" data-sort-date="2026-08-26" data-sort-size="320B total, 18B active (5.6% active)" data-sort-aai-v5_1="25.9" data-sort-aai-v5="27.7" data-sort-aai-v4="41.8" data-company="Z.ai" data-decoder-type="Sparse hybrid" data-search-text="glm-5.3-flash glm-5.3-flash (320b) z.ai natively multimodal glm refresh, previously previewed as ox alpha, that replaces most mla/dsa layers with kimi delta attention and adds four-stream mhc. sparse hybrid 3:1 kimi delta attention (q/k l2 normalization) and mla with deepseek sparse attention 320b total, 18b active (5.6% active) mixes 34 kimi delta attention layers with 11 mla/dsa layers and routes residuals through four mhc streams.">GLM-5.3-Flash (320B)</a> <a href="/llm-architecture-gallery/models/glm-5-4/" class="llm-architecture-overview__jump-link" data-sort-key="glm-5-4" data-sort-label="GLM-5.4 (744B)" data-sort-date="2026-12-23" data-sort-size="744B total, 40B active (5.4% active), 754B with the MTP layer" data-sort-aai-v5_1="37.2" data-sort-aai-v5="41.7" data-sort-aai-v4="N/A" data-company="Z.ai" data-decoder-type="Sparse MoE" data-search-text="glm-5.4 glm-5.4 (744b) z.ai glm-5.4 runs decoder layers 27–54 twice. the 26 layers before the loop and the 24 after it run once, giving 106 layer applications per token from 78 distinct layers. sparse moe multi-head latent attention (mla) with deepseek sparse attention, indexshare, and a 128-token sliding window on the second pass 744b total, 40b active (5.4% active), 754b with the mtp layer on the second pass, each middle layer reuses its weights and the token positions selected on the first pass. each pass has its own residual gate. the router can pick a different set of 8 out of 256 experts on each pass. one shared expert processes every token.">GLM-5.4 (744B)</a> <a href="/llm-architecture-gallery/models/gpt-2-xl-1-5b/" id="card-gpt-2-xl-1-5b" class="llm-architecture-overview__jump-link" data-sort-key="gpt-2-xl-1-5b" data-sort-label="GPT-2 XL (1.5B)" data-sort-date="2019-11-05" data-sort-size="1.5B parameters" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="N/A" data-company="OpenAI" data-decoder-type="Dense" data-search-text="gpt-2 xl 1.5b gpt-2 xl (1.5b) openai late-2019 dense baseline included here as a reference point for how much decoder stacks have changed since gpt-2. dense mha with learned absolute positional embeddings 1.5b parameters classic gpt-2 recipe with dropout, gelu, layernorm, and full multi-head attention."><span id="section-1" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span> GPT-2 XL (1.5B)</a> <a href="/llm-architecture-gallery/models/gpt-oss-120b/" id="card-gpt-oss-120b" class="llm-architecture-overview__jump-link" data-sort-key="gpt-oss-120b" data-sort-label="GPT-OSS (120B)" data-sort-date="2025-08-04" data-sort-size="117B total, 5.1B active (4.4% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="3.8" data-sort-aai-v4="11.6" data-company="OpenAI" data-decoder-type="Sparse MoE" data-search-text="gpt-oss 120b gpt-oss (120b) openai larger gpt-oss variant keeps the same alternating-attention recipe as the 20b model. sparse moe gqa with alternating sliding-window and global layers 117b total, 5.1b active (4.4% active) shared architectural template scaled up for openai&#39;s flagship open-weight release.">GPT-OSS (120B)</a> <a href="/llm-architecture-gallery/models/gpt-oss-20b/" id="card-gpt-oss-20b" class="llm-architecture-overview__jump-link" data-sort-key="gpt-oss-20b" data-sort-label="GPT-OSS (20B)" data-sort-date="2025-08-04" data-sort-size="21B total, 3.6B active (17.1% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="9.0" data-company="OpenAI" data-decoder-type="Sparse MoE" data-search-text="gpt-oss 20b gpt-oss (20b) openai openai&#39;s smaller open-weight moe model favors width and alternating local/global attention. sparse moe gqa with alternating sliding-window and global layers 21b total, 3.6b active (17.1% active) wider and shallower than qwen3, with attention bias and sink mechanisms.">GPT-OSS (20B)</a> <a href="/llm-architecture-gallery/models/granite-4-1-30b/" class="llm-architecture-overview__jump-link" data-sort-key="granite-4-1-30b" data-sort-label="Granite 4.1 (30B)" data-sort-date="2026-04-29" data-sort-size="30B parameters" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="7.4" data-company="IBM" data-decoder-type="Dense" data-search-text="granite 4.1 30b granite 4.1 (30b) ibm ibm&#39;s dense 30b granite 4.1 model keeps a straightforward long-context gqa transformer stack and improves tool calling, instruction following, and chat behavior through post-training. dense gqa with rope 30b parameters uses a 4096-wide dense stack, 32 query heads, 8 kv heads, swiglu mlps, shared input/output embeddings, and granite-specific mup scaling factors.">Granite 4.1 (30B)</a> <a href="/llm-architecture-gallery/models/grok-2-5-270b/" id="card-grok-2-5-270b" class="llm-architecture-overview__jump-link" data-sort-key="grok-2-5-270b" data-sort-label="Grok 2.5 (270B)" data-sort-date="2025-08-22" data-sort-size="270B total, 115B active (42.6% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="N/A" data-company="xAI" data-decoder-type="Sparse MoE" data-search-text="grok 2.5 270b grok 2.5 (270b) xai grok 2.5 runs one shared feed-forward network and two of its eight routed experts for each token. its estimated 115b active parameters include the input embedding and output matrices. sparse moe gqa 270b total, 115b active (42.6% active) both the shared feed-forward network and the routed experts use gated gelu (geglu). each block adds the shared output to the weighted expert output and divides the sum by √2."><span id="section-11" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span> Grok 2.5 (270B)</a> <a href="/llm-architecture-gallery/models/infix-v1-209b-a14b/" class="llm-architecture-overview__jump-link" data-sort-key="infix-v1-209b-a14b" data-sort-label="InfiX-V1 (209B-A14B)" data-sort-date="2026-12-01" data-sort-size="209B total, 14B active (6.7% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="N/A" data-company="InfiX" data-decoder-type="Sparse MoE" data-search-text="infix-v1 209b-a14b infix-v1 (209b-a14b) infix infix-v1 has 42 decoder blocks. the first uses a dense feed-forward network. in each of the remaining 41, a token passes through one shared expert and 13 of 288 routed experts. sparse moe grouped-query attention with q/k rmsnorm, partial rope, and a learned attention sink per query head 209b total, 14b active (6.7% active) the sliding-window layers use eight kv heads with 192-dimensional keys. the full-attention layers use four kv heads with 128-dimensional keys. both use 128-dimensional values.">InfiX-V1 (209B-A14B)</a> <a href="/llm-architecture-gallery/models/inkling/" class="llm-architecture-overview__jump-link" data-sort-key="inkling" data-sort-label="Inkling (975B)" data-sort-date="2026-07-15" data-sort-size="975B total, 41B active (4.2% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="12.5" data-sort-aai-v4="25.0" data-company="Thinking Machines Lab" data-decoder-type="Sparse MoE" data-search-text="inkling inkling (975b) thinking machines lab thinking machines lab&#39;s native multimodal model combines a 66-layer sparse moe decoder with a 5:1 mix of local and global gqa. sparse moe gqa with qk-norm and learned relative-position bias in a 5:1 sliding-window/global pattern 975b total, 41b active (4.2% active) uses learned relative-position bias instead of rope and adds four short convolutions to each decoder layer. thinking machines also released eight mtp layers.">Inkling (975B)</a> <a href="/llm-architecture-gallery/models/inkling-2-mini/" class="llm-architecture-overview__jump-link" data-sort-key="inkling-2-mini" data-sort-label="Inkling 2 Mini (26.4B)" data-sort-date="2026-11-20" data-sort-size="26.4B total, 3.4B unique active (12.9% active), 5.4B weight activations per token" data-sort-aai-v5_1="19.0" data-sort-aai-v5="20.1" data-sort-aai-v4="N/A" data-company="Thinking Machines Lab" data-decoder-type="Sparse MoE" data-search-text="inkling 2 mini inkling 2 mini (26.4b) thinking machines lab inkling 2 mini runs its middle 12 layers three times with shared weights. the first and last six layers each run once, giving 48 layer applications per token from 24 distinct layers. sparse moe gated gqa with learned relative-position bias, 24 query heads, and 8 kv heads 26.4b total, 3.4b unique active (12.9% active), 5.4b weight activations per token all three passes start from the output of layers 1–6. passes two and three also receive a gated message from the previous pass. each moe layer selects 8 of 128 experts per token.">Inkling 2 Mini (26.4B)</a> <a href="/llm-architecture-gallery/models/inkling-2-small/" class="llm-architecture-overview__jump-link" data-sort-key="inkling-2-small" data-sort-label="Inkling 2 Small (594B)" data-sort-date="2026-11-12" data-sort-size="594B total, 17B active (2.9% active)" data-sort-aai-v5_1="27.8" data-sort-aai-v5="30.7" data-sort-aai-v4="N/A" data-company="Thinking Machines Lab" data-decoder-type="Sparse MoE" data-search-text="inkling 2 small inkling 2 small (594b) thinking machines lab multimodal sparse moe with a 48-layer decoder, 8-of-384 expert routing, and block attention residuals. sparse moe gated gqa with q/k l2 clipping and learned relative-position bias in a 5:1 sliding-window/global pattern 594b total, 17b active (2.9% active) groups the decoder into eight 6-layer attnres blocks and adds kernel-4 short convolutions. the figure omits the vision encoder and 5-layer dspark draft.">Inkling 2 Small (594B)</a> <a href="/llm-architecture-gallery/models/instella-moe-16b-a3b/" class="llm-architecture-overview__jump-link" data-sort-key="instella-moe-16b-a3b" data-sort-label="Instella-MoE (16B-A3B)" data-sort-date="2026-07-24" data-sort-size="16B total, 2.8B active (17.5% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="N/A" data-company="AMD" data-decoder-type="Sparse MoE" data-search-text="instella-moe 16b-a3b instella-moe (16b-a3b) amd instella-moe adds a sigmoid output gate to deepseek-style multi-head latent attention. after one dense layer, each of its 26 moe layers uses two shared experts and six of 64 routed experts per token. sparse moe gated mla with partial rope 16b total, 2.8b active (17.5% active) farskip-collective feeds the full block input directly to the experts. the next layer can start attention once the attention and shared-expert outputs have been added to the residual, while the routed outputs are still being combined.">Instella-MoE (16B-A3B)</a> <a href="/llm-architecture-gallery/models/intellect-3/" id="card-intellect-3" class="llm-architecture-overview__jump-link" data-sort-key="intellect-3" data-sort-label="INTELLECT-3 (106B)" data-sort-date="2025-11-26" data-sort-size="106B total, 12B active (11.3% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="10.6" data-company="Prime Intellect" data-decoder-type="Sparse MoE" data-search-text="intellect-3 intellect-3 (106b) prime intellect large-scale rl post-training of glm-4.5-air that keeps the compact 106b sparse moe backbone intact. sparse moe gqa 106b total, 12b active (11.3% active) prime intellect kept glm-4.5-air&#39;s 46 decoder layers for sft and rl. the released checkpoint omits the base model&#39;s mtp head."><span id="section-37" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span> INTELLECT-3 (106B)</a> <a href="/llm-architecture-gallery/models/intellect-4/" class="llm-architecture-overview__jump-link" data-sort-key="intellect-4" data-sort-label="INTELLECT-4 (284B)" data-sort-date="2026-12-18" data-sort-size="284B total, 13B active (4.6% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="N/A" data-company="Prime Intellect" data-decoder-type="Sparse MoE" data-search-text="intellect-4 intellect-4 (284b) prime intellect prime intellect post-trained deepseek-v4-flash-base as a recursive language model (rlm). in prime agent, it can write python to call tools and delegate subtasks to other agents. sparse moe mla-style csa/hca with mhc 284b total, 13b active (4.6% active) each subagent has its own context and can start subagents of its own. the recursion happens between model calls. each forward pass still goes through the 43 decoder layers once.">INTELLECT-4 (284B)</a> <a href="/llm-architecture-gallery/models/jetbrains-mellum2-thinking-12b-a2-5b/" class="llm-architecture-overview__jump-link" data-sort-key="jetbrains-mellum2-thinking-12b-a2-5b" data-sort-label="JetBrains Mellum2 Thinking (12B-A2.5B)" data-sort-date="2026-06-01" data-sort-size="12B total, 2.5B active (20.8% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="N/A" data-company="JetBrains" data-decoder-type="Sparse MoE" data-search-text="jetbrains mellum2 thinking 12b-a2.5b jetbrains mellum2 thinking (12b-a2.5b) jetbrains jetbrains&#39; mellum2 thinking is a compact reasoning-tuned sparse moe for code and agentic workflows. sparse moe gqa with 3:1 sliding-window/full attention 12b total, 2.5b active (20.8% active) uses 64 experts with 8 active per token, a 1024-token sliding window, and yarn scaling on full-attention layers.">JetBrains Mellum2 Thinking (12B-A2.5B)</a> <a href="/llm-architecture-gallery/models/kimi-k2/" id="card-kimi-k2" class="llm-architecture-overview__jump-link" data-sort-key="kimi-k2" data-sort-label="Kimi K2 (1T)" data-sort-date="2025-07-10" data-sort-size="1T total, 32B active (3.2% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="12.7" data-company="Moonshot AI" data-decoder-type="Sparse MoE" data-search-text="kimi k2 kimi k2 (1t) moonshot ai trillion-parameter moonshot model that essentially scales the deepseek v3 recipe upward. sparse moe mla 1t total, 32b active (3.2% active) more experts and fewer mla heads than deepseek v3.">Kimi K2 (1T)</a> <a href="/llm-architecture-gallery/models/kimi-k2-5/" class="llm-architecture-overview__jump-link" data-sort-key="kimi-k2-5" data-sort-label="Kimi K2.5 (1T)" data-sort-date="2026-01-27" data-sort-size="1T total, 32B active (3.2% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="19.4" data-company="Moonshot AI" data-decoder-type="Sparse MoE" data-search-text="kimi k2.5 kimi k2.5 (1t) moonshot ai native-multimodal moonshot flagship that keeps the k2/deepseek-style moe layout and pushes native context to 256k. sparse moe mla 1t total, 32b active (3.2% active) keeps the 384-expert k2 backbone, but adds multimodal capabilities (not shown) and doubles the native context length.">Kimi K2.5 (1T)</a> <a href="/llm-architecture-gallery/models/kimi-k2-6/" class="llm-architecture-overview__jump-link" data-sort-key="kimi-k2-6" data-sort-label="Kimi K2.6 (1T)" data-sort-date="2026-04-20" data-sort-size="1T total, 32B active (3.2% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="27.0" data-company="Moonshot AI" data-decoder-type="Sparse MoE" data-search-text="kimi k2.6 kimi k2.6 (1t) moonshot ai native-multimodal k2.5 successor that keeps the same 1t sparse moe backbone while targeting stronger long-horizon coding, design, and agent orchestration. sparse moe mla 1t total, 32b active (3.2% active) uses the same text architecture as kimi k2.5, with the main change coming from the multimodal and agentic training recipe.">Kimi K2.6 (1T)</a> <a href="/llm-architecture-gallery/models/kimi-k2-7-code/" class="llm-architecture-overview__jump-link" data-sort-key="kimi-k2-7-code" data-sort-label="Kimi K2.7 Code (1T)" data-sort-date="2026-06-12" data-sort-size="1T total, 32B active (3.2% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="25.8" data-company="Moonshot AI" data-decoder-type="Sparse MoE" data-search-text="kimi k2.7 code kimi k2.7 code (1t) moonshot ai coding-focused k2.6 successor that keeps the same 1t sparse moe text backbone and emphasizes long-horizon software engineering agents. sparse moe mla 1t total, 32b active (3.2% active) keeps the kimi k2.5/k2.6 text architecture and shifts the release focus toward coding-agent workflows.">Kimi K2.7 Code (1T)</a> <a href="/llm-architecture-gallery/models/kimi-k3/" class="llm-architecture-overview__jump-link" data-sort-key="kimi-k3" data-sort-label="Kimi K3 (2.8T)" data-sort-date="2026-07-27" data-sort-size="2.8T total, 104B active (3.7% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="43.6" data-company="Moonshot AI" data-decoder-type="Sparse hybrid" data-search-text="kimi k3 kimi k3 (2.8t) moonshot ai 2.8t sparse hybrid that combines a 3:1 kda and gated mla stack with block attention residuals and stable latentmoe. it is also native multimodal, but the figure focuses on the text portion. sparse hybrid 3:1 kimi delta attention and gated mla with nope 2.8t total, 104b active (3.7% active) uses eight block attention residual groups and stable latentmoe with 16 of 896 routed experts active per token.">Kimi K3 (2.8T)</a> <a href="/llm-architecture-gallery/models/kimi-k3-1-pro/" class="llm-architecture-overview__jump-link" data-sort-key="kimi-k3-1-pro" data-sort-label="Kimi K3.1 Pro (2.8T)" data-sort-date="2026-11-04" data-sort-size="2.8T total, 104B active (3.7% active)" data-sort-aai-v5_1="43.1" data-sort-aai-v5="46.6" data-sort-aai-v4="N/A" data-company="Moonshot AI" data-decoder-type="Sparse hybrid" data-search-text="kimi k3.1 pro kimi k3.1 pro (2.8t) moonshot ai post-trained from kimi k3, with its 24 gated mla layers converted to gated deepseek sparse attention. the figure shows the text backbone of this native multimodal model. sparse hybrid kimi delta attention and gated mla with deepseek sparse attention and nope 2.8t total, 104b active (3.7% active) keeps eight block attention residual groups and stable latentmoe with 16 of 896 routed experts plus two shared experts per token. the dsa indexer selects up to 2,048 tokens using 32 heads of 128 dimensions.">Kimi K3.1 Pro (2.8T)</a> <a href="/llm-architecture-gallery/models/kimi-linear-48b-a3b/" id="card-kimi-linear-48b-a3b" class="llm-architecture-overview__jump-link" data-sort-key="kimi-linear-48b-a3b" data-sort-label="Kimi Linear (48B-A3B)" data-sort-date="2025-10-30" data-sort-size="48B total, 3B active (6.3% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="7.3" data-company="Moonshot AI" data-decoder-type="Sparse hybrid" data-search-text="kimi linear 48b-a3b kimi linear (48b-a3b) moonshot ai linear-attention hybrid that keeps a transformer backbone but replaces most full-attention layers. sparse hybrid 3:1 kimi delta attention and mla 48b total, 3b active (6.3% active) the 20 kda layers use channel-wise gating and kernel-4 shortconv on q, k, and v. the 7 mla layers normalize the compressed kv latent and use nope. the decoder adds a residual after each sequence mixer and each moe."><span id="section-14" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span> Kimi Linear (48B-A3B)</a> <a href="/llm-architecture-gallery/models/kolibri-1-78b/" class="llm-architecture-overview__jump-link" data-sort-key="kolibri-1-78b" data-sort-label="Kolibri-1 (78B)" data-sort-date="2026-10-03" data-sort-size="78B total, 3.46B active (4.4% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="N/A" data-company="Aleph Alpha" data-decoder-type="Sparse MoE" data-search-text="kolibri-1 78b kolibri-1 (78b) aleph alpha aleph alpha&#39;s german-english reasoning model uses 50 moe blocks with a 4:1 mix of sliding-window and global gqa. sparse moe gqa with qk-norm and 4:1 sliding-window/global attention 78b total, 3.46b active (4.4% active) uses top-6 routing over 384 experts plus one shared expert, with sandwich rmsnorm, rope in local layers, and nope in global layers.">Kolibri-1 (78B)</a> <a href="/llm-architecture-gallery/models/laguna-s-2-1/" class="llm-architecture-overview__jump-link" data-sort-key="laguna-s-2-1" data-sort-label="Laguna S 2.1 (118B)" data-sort-date="2026-07-21" data-sort-size="118B total, 8B active (6.8% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="N/A" data-company="Poolside" data-decoder-type="Sparse MoE" data-search-text="laguna s 2.1 laguna s 2.1 (118b) poolside poolside&#39;s 118b sparse moe scales the laguna xs recipe to 48 layers and 1m context while activating about 8b parameters per token. sparse moe gated gqa with qk-norm and 3:1 sliding-window/global attention 118b total, 8b active (6.8% active) uses 256 routed experts with top-10 routing plus one shared expert, a dense first layer, and per-layer query-head counts.">Laguna S 2.1 (118B)</a> <a href="/llm-architecture-gallery/models/laguna-xs-2-1/" class="llm-architecture-overview__jump-link" data-sort-key="laguna-xs-2-1" data-sort-label="Laguna XS 2.1 (33B)" data-sort-date="2026-07-02" data-sort-size="33B total, 3B active (9.1% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="N/A" data-company="Poolside" data-decoder-type="Sparse MoE" data-search-text="laguna xs 2.1 laguna xs 2.1 (33b) poolside poolside&#39;s 33b laguna refresh extends the sparse moe architecture to 262k context while keeping about 3b parameters active per token. sparse moe gated gqa with qk-norm and 3:1 sliding-window/global attention 33b total, 3b active (9.1% active) uses 256 routed experts with top-8 routing plus one shared expert, a dense first layer, and per-layer query-head counts.">Laguna XS 2.1 (33B)</a> <a href="/llm-architecture-gallery/models/laguna-xs-2/" class="llm-architecture-overview__jump-link" data-sort-key="laguna-xs-2" data-sort-label="Laguna XS.2 (33B)" data-sort-date="2026-04-28" data-sort-size="33B total, 3B active (9.1% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="N/A" data-company="Poolside" data-decoder-type="Sparse MoE" data-search-text="laguna xs.2 laguna xs.2 (33b) poolside poolside&#39;s open-weight agentic coding moe uses mixed sliding-window/global attention and activates only 3b of 33b parameters per token. sparse moe gated gqa with qk-norm and 3:1 sliding-window/global attention 33b total, 3b active (9.1% active) uses per-layer query-head counts, a 512-token swa window, sigmoid moe routing, and one shared expert alongside the top-8 routed experts.">Laguna XS.2 (33B)</a> <a href="/llm-architecture-gallery/models/lfm2-5-1-2b/" class="llm-architecture-overview__jump-link" data-sort-key="lfm2-5-1-2b" data-sort-label="LFM2.5 (1.2B)" data-sort-date="2026-05-28" data-sort-size="1.2B parameters" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="5.2" data-company="Liquid AI" data-decoder-type="Dense hybrid" data-search-text="lfm2.5 1.2b lfm2.5 (1.2b) liquid ai liquid ai&#39;s 1.2b lfm2.5 model keeps the 16-layer hybrid liv convolution and gqa stack at a wider hidden size. dense hybrid liv convolution blocks plus gqa with qk-norm 1.2b parameters gqa appears in layers 3, 6, 9, 11, 13, and 15 of the 16-layer stack. its feed-forward intermediate width is 8,192.">LFM2.5 (1.2B)</a> <a href="/llm-architecture-gallery/models/lfm2-5-350m/" class="llm-architecture-overview__jump-link" data-sort-key="lfm2-5-350m" data-sort-label="LFM2.5 (350M)" data-sort-date="2026-05-28" data-sort-size="350M parameters" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="N/A" data-company="Liquid AI" data-decoder-type="Dense hybrid" data-search-text="lfm2.5 350m lfm2.5 (350m) liquid ai liquid ai&#39;s compact lfm2.5 model combines double-gated liv convolution blocks with periodic gqa layers. dense hybrid liv convolution blocks plus gqa with qk-norm 350m parameters gqa appears in layers 3, 6, 9, 11, 13, and 15 of the 16-layer stack. the 4,608-wide feed-forward network follows each sequence mixer.">LFM2.5 (350M)</a> <a href="/llm-architecture-gallery/models/lfm2-5-8b-a1b/" class="llm-architecture-overview__jump-link" data-sort-key="lfm2-5-8b-a1b" data-sort-label="LFM2.5 (8B-A1B)" data-sort-date="2026-05-28" data-sort-size="8.3B total, 1.5B active (18.1% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="7.2" data-company="Liquid AI" data-decoder-type="Sparse hybrid" data-search-text="lfm2.5 8b-a1b lfm2.5 (8b-a1b) liquid ai liquid ai&#39;s sparse lfm2.5 model combines liv convolution, gqa, and moe routing with 4 of 32 experts active per token. sparse hybrid liv convolution blocks plus gqa with qk-norm and moe 8.3b total, 1.5b active (18.1% active) gqa appears in layers 3, 7, 11, 15, 19, and 22. the first two feed-forward networks are dense. later layers activate 4 of 32 experts per token.">LFM2.5 (8B-A1B)</a> <a href="/llm-architecture-gallery/models/lfm3-1-7b/" class="llm-architecture-overview__jump-link" data-sort-key="lfm3-1-7b" data-sort-label="LFM3 (1.7B)" data-sort-date="2026-10-27" data-sort-size="1.73B parameters" data-sort-aai-v5_1="N/A" data-sort-aai-v5="6.0" data-sort-aai-v4="N/A" data-company="Liquid AI" data-decoder-type="Dense hybrid" data-search-text="lfm3 1.7b lfm3 (1.7b) liquid ai liquid ai&#39;s 1.73b dense hybrid combines short convolutions with sliding-window and global gqa in a 24-layer stack. dense hybrid shortconv plus gated gqa with qk-norm and sliding-window/global attention 1.73b parameters uses kernel-7 shortconv, a 256-token attention window, per-head sigmoid gates, and sandwich rmsnorm. global attention uses 50% partial rope.">LFM3 (1.7B)</a> <a href="/llm-architecture-gallery/models/ling-2-5-1t/" class="llm-architecture-overview__jump-link" data-sort-key="ling-2-5-1t" data-sort-label="Ling 2.5 (1T)" data-sort-date="2026-02-15" data-sort-size="1T total, 63B active (6.3% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="N/A" data-company="InclusionAI" data-decoder-type="Sparse hybrid" data-search-text="ling 2.5 1t ling 2.5 (1t) inclusionai trillion-parameter long-context model that swaps deltanet for lightning attention. sparse hybrid lightning attention plus mla 1t total, 63b active (6.3% active) uses a 7:1 linear-attention/mla ratio and a much larger 63b active path.">Ling 2.5 (1T)</a> <a href="/llm-architecture-gallery/models/ling-2-6-1t/" class="llm-architecture-overview__jump-link" data-sort-key="ling-2-6-1t" data-sort-label="Ling 2.6 (1T)" data-sort-date="2026-04-23" data-sort-size="1T total, 63B active (6.3% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="17.0" data-company="InclusionAI" data-decoder-type="Sparse hybrid" data-search-text="ling 2.6 1t ling 2.6 (1t) inclusionai ling 2.5 successor that keeps the lightning attention and mla hybrid stack while adding an mtp layer for multi-token prediction. sparse hybrid lightning attention plus mla 1t total, 63b active (6.3% active) keeps the 7:1 linear-attention/mla ratio and adds one multi-token-prediction layer for speculative decoding.">Ling 2.6 (1T)</a> <a href="/llm-architecture-gallery/models/ling-3-0-flash/" class="llm-architecture-overview__jump-link" data-sort-key="ling-3-0-flash" data-sort-label="Ling 3.0 Flash (124B)" data-sort-date="2026-08-04" data-sort-size="124B total, 5.1B active (4.1% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="20.1" data-company="InclusionAI" data-decoder-type="Sparse hybrid" data-search-text="ling 3.0 flash ling 3.0 flash (124b) inclusionai hybrid moe that alternates five kimi delta attention layers with one gated mla layer. sparse hybrid 5:1 kimi delta attention and gated mla 124b total, 5.1b active (4.1% active) uses fine-grained diagonal kda gating, top-8 routing over 512 experts plus one shared expert, and one mtp layer.">Ling 3.0 Flash (124B)</a> <a href="/llm-architecture-gallery/models/ling-3-1-flash/" class="llm-architecture-overview__jump-link" data-sort-key="ling-3-1-flash" data-sort-label="Ling 3.1 Flash (560B)" data-sort-date="2026-10-13" data-sort-size="560B total, 25B active (4.5% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="N/A" data-company="InclusionAI" data-decoder-type="Sparse hybrid" data-search-text="ling 3.1 flash ling 3.1 flash (560b) inclusionai hybrid moe that extends ling 3.0 flash to 72 layers, with seven kimi delta attention layers for every gated mla layer. sparse hybrid 7:1 kimi delta attention and gated mla 560b total, 25b active (4.5% active) uses four initial dense ffn layers, top-8 routing over 512 experts plus one shared expert, and mla with a 1,536-dimensional query bottleneck and 512-dimensional kv latent.">Ling 3.1 Flash (560B)</a> <a href="/llm-architecture-gallery/models/ling-3-3-flash/" class="llm-architecture-overview__jump-link" data-sort-key="ling-3-3-flash" data-sort-label="Ling 3.3 Flash (560B)" data-sort-date="2026-12-25" data-sort-size="560B total, 25B active (4.5% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="N/A" data-company="InclusionAI" data-decoder-type="Sparse hybrid" data-search-text="ling 3.3 flash ling 3.3 flash (560b) inclusionai ling-3.3-flash accepts text, images, and video. the figure shows the text decoder, where every eighth layer uses compressed sparse attention (csa). sparse hybrid 7:1 kimi delta attention and compressed sparse attention (gated mla) 560b total, 25b active (4.5% active) what gets compressed here? the indexer uses one key per four tokens to select up to 512 blocks. mla still attends to the individual tokens in the selected blocks, plus the tokens seen so far in the current block.">Ling 3.3 Flash (560B)</a> <a href="/llm-architecture-gallery/models/llama-3-8b/" id="card-llama-3-8b" class="llm-architecture-overview__jump-link" data-sort-key="llama-3-8b" data-sort-label="Llama 3 (8B)" data-sort-date="2024-04-18" data-sort-size="8B parameters" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="4.8" data-company="Meta" data-decoder-type="Dense" data-search-text="llama 3 8b llama 3 (8b) meta reference dense llama stack used to contrast olmo 2&#39;s normalization and attention choices. dense gqa with rope 8b parameters pre-norm baseline; wider than olmo 2 at a similar scale."><span id="section-2" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span> Llama 3 (8B)</a> <a href="/llm-architecture-gallery/models/llama-3-2-1b/" id="card-llama-3-2-1b" class="llm-architecture-overview__jump-link" data-sort-key="llama-3-2-1b" data-sort-label="Llama 3.2 (1B)" data-sort-date="2024-09-25" data-sort-size="1B parameters" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="4.8" data-company="Meta" data-decoder-type="Dense" data-search-text="llama 3.2 1b llama 3.2 (1b) meta small dense llama baseline in the qwen comparison, with fewer layers but more width. dense gqa 1b parameters wider architecture with more heads than qwen3 0.6b."><span id="section-3" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span> Llama 3.2 (1B)</a> <a href="/llm-architecture-gallery/models/llama-3-2-3b/" id="card-llama-3-2-3b" class="llm-architecture-overview__jump-link" data-sort-key="llama-3-2-3b" data-sort-label="Llama 3.2 (3B)" data-sort-date="2024-09-25" data-sort-size="3B parameters" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="5.7" data-company="Meta" data-decoder-type="Dense" data-search-text="llama 3.2 3b llama 3.2 (3b) meta small llama baseline used to show how closely nanbeige follows the mainstream compact decoder recipe. dense gqa 3b parameters reference small-model llama architecture with tied embeddings."><span id="section-23" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span> Llama 3.2 (3B)</a> <a href="/llm-architecture-gallery/models/llama-4-maverick/" id="card-llama-4-maverick" class="llm-architecture-overview__jump-link" data-sort-key="llama-4-maverick" data-sort-label="Llama 4 Maverick (400B)" data-sort-date="2025-04-05" data-sort-size="400B total, 17B active (4.3% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="9.3" data-company="Meta" data-decoder-type="Sparse MoE" data-search-text="llama 4 maverick llama 4 maverick (400b) meta meta&#39;s large moe follows the deepseek v3 playbook but with a more conventional attention stack. sparse moe gqa with rope in chunked layers and nope in full-attention layers 400b total, 17b active (4.3% active) alternates dense and moe blocks and uses fewer, larger experts than deepseek v3.">Llama 4 Maverick (400B)</a> <a href="/llm-architecture-gallery/models/longcat-2-5-1-6t-a48b/" class="llm-architecture-overview__jump-link" data-sort-key="longcat-2-5-1-6t-a48b" data-sort-label="LongCat-2.5 (1.6T-A48B)" data-sort-date="2026-11-02" data-sort-size="1.6T total, ~48B active (3% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="N/A" data-company="Meituan" data-decoder-type="Sparse MoE" data-search-text="longcat-2.5 1.6t-a48b longcat-2.5 (1.6t-a48b) meituan meituan&#39;s native multimodal moe combines shortcut moe, n-gram embeddings, and longcat sparse attention. the figure shows the language backbone, with the vision encoder and mtp module omitted. sparse moe mla with longcat sparse attention (lsa) and cross-layer index reuse 1.6t total, ~48b active (3% active) reuses top-2,048 token selections across each attention pair. shortcut moe selects 12 of 768 learned and 128 identity experts; n-gram lookup tables hold about 135b parameters.">LongCat-2.5 (1.6T-A48B)</a> <a href="/llm-architecture-gallery/models/longcat-flash-lite-68-5b-a3b/" class="llm-architecture-overview__jump-link" data-sort-key="longcat-flash-lite-68-5b-a3b" data-sort-label="LongCat-Flash-Lite (68.5B-A3B)" data-sort-date="2026-01-28" data-sort-size="68.5B total, ~3B active avg (4.4% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="11.5" data-company="Meituan" data-decoder-type="Sparse MoE" data-search-text="longcat-flash-lite 68.5b-a3b longcat-flash-lite (68.5b-a3b) meituan meituan&#39;s longcat-next text backbone is a lightweight moe that shifts a large share of parameters into n-gram embeddings while keeping sparse inference around 3b active parameters. sparse moe mla with rope + nope 68.5b total, ~3b active avg (4.4% active) uses n-gram embedding expansion, shortcut moe routing over 256 routed plus 128 zero/identity experts, and top-k 12 expert choices per token. one mtp layer can draft tokens for speculative decoding.">LongCat-Flash-Lite (68.5B-A3B)</a> <a href="/llm-architecture-gallery/models/marin-mochi-535b-a23b/" class="llm-architecture-overview__jump-link" data-sort-key="marin-mochi-535b-a23b" data-sort-label="Marin Mochi (535B-A23B)" data-sort-date="2026-11-17" data-sort-size="535.48B total, 22.76B active non-embedding (4.3% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="N/A" data-company="Open Athena" data-decoder-type="Sparse MoE" data-search-text="marin mochi 535b-a23b marin mochi (535b-a23b) open athena marin&#39;s base model combines latent moe with gated grouped-query attention. every fourth layer attends to the full context. the other layers use a 2,048-token window. sparse moe gated gqa with exclusive self-attention (xsa). local layers apply rope to half of each head, and global layers use nope. 535.48b total, 22.76b active non-embedding (4.3% active) each token uses 8 of 384 routed swiglu experts at half width (3,072 dimensions) and 2 shared experts at full width (6,144). kernel-4 short convolutions act on the keys, the attention output, and the moe output.">Marin Mochi (535B-A23B)</a> <a href="/llm-architecture-gallery/models/minimax-m2-230b/" id="card-minimax-m2-230b" class="llm-architecture-overview__jump-link" data-sort-key="minimax-m2-230b" data-sort-label="MiniMax M2 (230B)" data-sort-date="2025-10-23" data-sort-size="230B total, 10B active (4.3% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="18.6" data-company="MiniMax" data-decoder-type="Sparse MoE" data-search-text="minimax m2 230b minimax m2 (230b) minimax minimax&#39;s flagship returns to full attention and looks like a leaner, sparser cousin of qwen3. sparse moe gqa with qk-norm and partial rope 230b total, 10b active (4.3% active) applies rmsnorm across all 6,144 query and 1,024 key dimensions before splitting them into heads. each token activates 8 of 256 routed experts. minimax trained three mtp modules during continued pretraining and omitted their weights from the public checkpoint."><span id="section-13" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span> MiniMax M2 (230B)</a> <a href="/llm-architecture-gallery/models/minimax-m2-5-230b/" class="llm-architecture-overview__jump-link" data-sort-key="minimax-m2-5-230b" data-sort-label="MiniMax-M2.5 (230B)" data-sort-date="2026-02-12" data-sort-size="230B total, 10B active (4.3% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="22.8" data-company="MiniMax" data-decoder-type="Sparse MoE" data-search-text="minimax m2.5 230b minimax-m2.5 (230b) minimax popular 230b coder that opts for a classic architecture instead of the newer hybrid-attention ideas. sparse moe gqa with qk-norm 230b total, 10b active (4.3% active) the full-attention backbone uses 10b active parameters per token. the configuration lists three mtp modules, and the released checkpoint omits their weights.">MiniMax-M2.5 (230B)</a> <a href="/llm-architecture-gallery/models/minimax-m2-7-230b/" class="llm-architecture-overview__jump-link" data-sort-key="minimax-m2-7-230b" data-sort-label="MiniMax M2.7 (230B)" data-sort-date="2026-03-18" data-sort-size="230B total, 10B active (4.3% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="22.8" data-company="MiniMax" data-decoder-type="Sparse MoE" data-search-text="minimax m2.7 230b minimax m2.7 (230b) minimax agent-focused 230b follow-up built for self-evolution, agent harnesses, and productivity workflows. sparse moe gqa with qk-norm 230b total, 10b active (4.3% active) the checkpoint retains m2.5&#39;s 62-layer sparse moe backbone. minimax omitted the weights for the three mtp modules listed in the configuration.">MiniMax M2.7 (230B)</a> <a href="/llm-architecture-gallery/models/minimax-m3-428b/" class="llm-architecture-overview__jump-link" data-sort-key="minimax-m3-428b" data-sort-label="MiniMax M3 (428B)" data-sort-date="2026-06-13" data-sort-size="428B total, 23B active (5.4% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="19.0" data-sort-aai-v4="29.2" data-company="MiniMax" data-decoder-type="Sparse MoE" data-search-text="minimax m3 428b minimax m3 (428b) minimax native multimodal minimax model that adds sparse attention to an m2-style moe backbone for 1m-token context. sparse moe gqa with qk-norm and minimax sparse attention 428b total, 23b active (5.4% active) uses three dense prefix layers, then 57 sparse-attention moe layers with 128 routed experts and 4 routed plus 1 shared expert active per token. the configuration lists seven mtp modules. minimax omitted their weights from this release.">MiniMax M3 (428B)</a> <a href="/llm-architecture-gallery/models/minimax-m3-1-flash-428b/" class="llm-architecture-overview__jump-link" data-sort-key="minimax-m3-1-flash-428b" data-sort-label="MiniMax M3.1-Flash (428B)" data-sort-date="2026-10-19" data-sort-size="428B total, 23B active (5.4% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="29.1" data-sort-aai-v4="42.7" data-company="MiniMax" data-decoder-type="Sparse MoE" data-search-text="minimax m3.1-flash 428b minimax m3.1-flash (428b) minimax minimax m3 successor with sparse attention in all 60 decoder layers, quantization-aware training, and a dspark draft head for speculative decoding. sparse moe gqa with qk-norm and minimax sparse attention 428b total, 23b active (5.4% active) all 60 layers use sparse attention; the first 3 retain dense ffns, while the remaining 57 route to 4 of 128 experts plus 1 shared expert per token.">MiniMax M3.1-Flash (428B)</a> <a href="/llm-architecture-gallery/models/minimax-m4-2-74t-a66b/" class="llm-architecture-overview__jump-link" data-sort-key="minimax-m4-2-74t-a66b" data-sort-label="MiniMax M4 (2.74T-A66B)" data-sort-date="2026-12-03" data-sort-size="2.74T total, 66B active (2.4% active)" data-sort-aai-v5_1="42.7" data-sort-aai-v5="46.7" data-sort-aai-v4="N/A" data-company="MiniMax" data-decoder-type="Sparse MoE" data-search-text="minimax m4 2.74t-a66b minimax m4 (2.74t-a66b) minimax minimax m4 uses minimax sparse attention 2 in all 68 layers and activates 66b of its 2.74t parameters per token. the diagram shows the text decoder. sparse moe minimax sparse attention 2 (msa2) with shared-kv mqa and a pooled index 2.74t total, 66b active (2.4% active) the msa2 indexer pools four keys into one and selects 128 blocks of 16 tokens per query. in the 64 moe layers, each text token uses four of 384 routed experts and one shared expert.">MiniMax M4 (2.74T-A66B)</a> <a href="/llm-architecture-gallery/models/mistral-5-flash-preview-422b-a24b/" class="llm-architecture-overview__jump-link" data-sort-key="mistral-5-flash-preview-422b-a24b" data-sort-label="Mistral 5 Flash Preview (422B-A24B)" data-sort-date="2026-12-17" data-sort-size="422.1B total, 24.1B active (5.7% active)" data-sort-aai-v5_1="36.7" data-sort-aai-v5="40.4" data-sort-aai-v4="N/A" data-company="Mistral AI" data-decoder-type="Hybrid MoE" data-search-text="mistral 5 flash preview 422b-a24b mistral 5 flash preview (422b-a24b) mistral ai mistral 5 flash is a vision-language model. its text decoder combines 40 gated deltaproduct layers with 12 sparse multi-query attention layers. hybrid moe gated deltaproduct and sparse multi-query attention (mqa). a deepseek sparse attention indexer selects up to 2,048 positions per token for all 32 query heads. 422.1b total, 24.1b active (5.7% active) the router selects 10 of 512 experts before the attention layer runs. these experts can run in parallel with attention. the shared expert uses the attention output.">Mistral 5 Flash Preview (422B-A24B)</a> <a href="/llm-architecture-gallery/models/mistral-5-nano-preview-95b-a7b/" class="llm-architecture-overview__jump-link" data-sort-key="mistral-5-nano-preview-95b-a7b" data-sort-label="Mistral 5 Nano Preview (95B-A7B)" data-sort-date="2026-12-17" data-sort-size="95.2B total, 6.7B active (7.0% active)" data-sort-aai-v5_1="33.3" data-sort-aai-v5="35.6" data-sort-aai-v4="N/A" data-company="Mistral AI" data-decoder-type="Hybrid MoE" data-search-text="mistral 5 nano preview 95b-a7b mistral 5 nano preview (95b-a7b) mistral ai mistral 5 nano is a vision-language model. its text decoder combines 32 gated deltaproduct layers with 8 sparse multi-query attention layers. hybrid moe gated deltaproduct and sparse multi-query attention (mqa). a deepseek sparse attention indexer selects up to 2,048 positions per token for all 16 query heads. 95.2b total, 6.7b active (7.0% active) the router selects 10 of 512 experts before the attention layer runs. these experts can run in parallel with attention. the shared expert uses the attention output.">Mistral 5 Nano Preview (95B-A7B)</a> <a href="/llm-architecture-gallery/models/mistral-large-3/" id="card-mistral-large-3" class="llm-architecture-overview__jump-link" data-sort-key="mistral-large-3" data-sort-label="Mistral Large 3 (673B)" data-sort-date="2025-12-02" data-sort-size="673B total, 41B active (6.1% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="9.3" data-company="Mistral AI" data-decoder-type="Sparse MoE" data-search-text="mistral large 3 mistral large 3 (673b) mistral ai mistral&#39;s new flagship effectively adopts the deepseek architecture and retunes the expert sizes. sparse moe mla 673b total, 41b active (6.1% active) near-clone of deepseek v3 with larger experts, fewer routed experts, and multimodal support."><span id="section-16" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span> Mistral Large 3 (673B)</a> <a href="/llm-architecture-gallery/models/mistral-large-4/" class="llm-architecture-overview__jump-link" data-sort-key="mistral-large-4" data-sort-label="Mistral Large 4 (1T)" data-sort-date="2026-10-29" data-sort-size="1T total, 52B active (5.2% active)" data-sort-aai-v5_1="24.4" data-sort-aai-v5="26.1" data-sort-aai-v4="N/A" data-company="Mistral AI" data-decoder-type="Sparse MoE" data-search-text="mistral large 4 mistral large 4 (1t) mistral ai mistral&#39;s trillion-parameter multimodal moe combines mla with sparse token selection and cross-layer kv sharing. sparse moe mla with modified deepseek sparse attention, index reuse, and kv sharing 1t total, 52b active (5.2% active) selects the top 2,048 tokens, reuses sparse indices across layers, and alternates three lerope layers with one nope layer.">Mistral Large 4 (1T)</a> <a href="/llm-architecture-gallery/models/mistral-small-3-1-24b/" id="card-mistral-small-3-1-24b" class="llm-architecture-overview__jump-link" data-sort-key="mistral-small-3-1-24b" data-sort-label="Mistral Small 3.1 (24B)" data-sort-date="2025-03-18" data-sort-size="24B parameters" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="7.1" data-company="Mistral AI" data-decoder-type="Dense" data-search-text="mistral small 3.1 24b mistral small 3.1 (24b) mistral ai fast dense 24b model that drops the sliding-window setup used in older mistral releases. dense gqa with 32 query heads and 8 kv heads 24b parameters latency-focused design with a smaller kv cache and fewer layers than gemma 3 27b.">Mistral Small 3.1 (24B)</a> <a href="/llm-architecture-gallery/models/mistral-small-4/" class="llm-architecture-overview__jump-link" data-sort-key="mistral-small-4" data-sort-label="Mistral Small 4 (119B)" data-sort-date="2026-03-16" data-sort-size="119B total, 6.63B active (5.6% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="4.3" data-sort-aai-v4="11.3" data-company="Mistral AI" data-decoder-type="Sparse MoE" data-search-text="mistral small 4 mistral small 4 (119b) mistral ai multimodal mistral small refresh that jumps from the older dense 24b stack to an mla-based sparse moe design. sparse moe mla 119b total, 6.63b active (5.6% active) uses 128 experts with 4 routed plus 1 shared expert active per token while unifying instruct, reasoning, and vision.">Mistral Small 4 (119B)</a> <a href="/llm-architecture-gallery/models/motif-3-beta/" class="llm-architecture-overview__jump-link" data-sort-key="motif-3-beta" data-sort-label="Motif 3 Beta (314B)" data-sort-date="2026-07-21" data-sort-size="314B total, 13B active (4.1% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="32.3" data-company="Motif Technologies" data-decoder-type="Sparse MoE" data-search-text="motif 3 beta motif 3 beta (314b) motif technologies large sparse moe that combines grouped differential latent attention, per-expert polynorm, and modified mhc in a 53-layer decoder. sparse moe gdla with mla-style latent projections, rope, and 3:1 sliding-window/full attention 314b total, 13b active (4.1% active) routes each token through 8 of 384 experts plus one shared expert, with per-expert polynorm and a 3:1 sliding-window/full gdla pattern. a one-layer mtp head drafts candidate tokens for the decoder to verify.">Motif 3 Beta (314B)</a> <a href="/llm-architecture-gallery/models/muse-glimmer-1-5-30b/" class="llm-architecture-overview__jump-link" data-sort-key="muse-glimmer-1-5-30b" data-sort-label="Muse Glimmer 1.5 (30B)" data-sort-date="2026-12-18" data-sort-size="29.6B parameters (including perception encoder)" data-sort-aai-v5_1="31.0" data-sort-aai-v5="N/A" data-sort-aai-v4="N/A" data-company="Meta" data-decoder-type="Dense" data-search-text="muse glimmer 1.5 30b muse glimmer 1.5 (30b) meta meta kept the 52-layer text decoder architecture from muse glimmer 1.0 and increased the context window from 131,072 to 1,048,576 tokens. the new vision encoder also accepts video. dense gated gqa with scaleless qk-norm, local-only rope, global nope, and 3:1 sliding-window/global attention 29.6b parameters (including perception encoder) each group of 4 layers starts with 3 layers that use rope and a 2,048-token sliding window. the 4th layer attends to the full sequence without positional embeddings.">Muse Glimmer 1.5 (30B)</a> <a href="/llm-architecture-gallery/models/muse-glimmer-30b/" class="llm-architecture-overview__jump-link" data-sort-key="muse-glimmer-30b" data-sort-label="Muse Glimmer (30B)" data-sort-date="2026-08-10" data-sort-size="29.6B parameters (including perception encoder)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="6.3" data-sort-aai-v4="17.5" data-company="Meta" data-decoder-type="Dense" data-search-text="muse glimmer 30b muse glimmer (30b) meta meta&#39;s dense 29.6b multimodal model combines a 52-layer sandwich-norm decoder with gated gqa and a separate perception encoder; the figure focuses on the text backbone. dense gated gqa with scaleless qk-norm, local-only rope, global nope, and 3:1 sliding-window/global attention 29.6b parameters (including perception encoder) applies rope only in 2,048-token local layers, uses nope in global layers, and gates the attention output before projection.">Muse Glimmer (30B)</a> <a href="/llm-architecture-gallery/models/muse-spark-open-816b-a42b/" class="llm-architecture-overview__jump-link" data-sort-key="muse-spark-open-816b-a42b" data-sort-label="Muse Spark Open (816B-A42B)" data-sort-date="2026-10-15" data-sort-size="816B total, 42B active (5.1% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="24.9" data-sort-aai-v4="38.9" data-company="Meta" data-decoder-type="Sparse MoE" data-search-text="muse spark open 816b-a42b muse spark open (816b-a42b) meta meta&#39;s multimodal moe model combines 62 latent-expert blocks with gated gqa, local-only rope, global nope, and learned residual gates; the figure focuses on the text decoder. sparse moe gated gqa with scaleless qk-norm, local-only rope, global nope, and 3:1 sliding-window/global attention 816b total, 42b active (5.1% active) selects 8 of 256 experts, compresses the expert path from 8,192 to 4,096 dimensions, normalizes each expert output before combining, and uses no shared expert.">Muse Spark Open (816B-A42B)</a> <a href="/llm-architecture-gallery/models/naive-n0-5-flash-309b/" class="llm-architecture-overview__jump-link" data-sort-key="naive-n0-5-flash-309b" data-sort-label="Naive-N0.5-Flash (309B)" data-sort-date="2026-09-27" data-sort-size="309B total, 15.5B active (5.0% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="N/A" data-company="NaiveAI" data-decoder-type="Sparse MoE" data-search-text="naive-n0.5-flash 309b naive-n0.5-flash (309b) naiveai mimo-v2.5-derived sparse moe that replaces its global attention layers with gqa-based deepseek sparse attention for a native 1m-token context. sparse moe gqa with sliding-window attention and deepseek sparse attention 309b total, 15.5b active (5.0% active) pairs a 128-token local window with top-2,048 dsa selection, four dsa kv heads, and a 16-head indexer. uses 256 routed experts with top-8 routing and no full-attention layers.">Naive-N0.5-Flash (309B)</a> <a href="/llm-architecture-gallery/models/nanbeige-4-1-3b/" class="llm-architecture-overview__jump-link" data-sort-key="nanbeige-4-1-3b" data-sort-label="Nanbeige 4.1 (3B)" data-sort-date="2026-02-10" data-sort-size="3B parameters" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="8.4" data-company="BOSS Zhipin" data-decoder-type="Dense" data-search-text="nanbeige 4.1 3b nanbeige 4.1 (3b) boss zhipin small on-device oriented model that stays close to llama 3.2 while nudging the scaling choices. dense gqa 3b parameters llama-like stack without tying input embeddings to the output layer.">Nanbeige 4.1 (3B)</a> <a href="/llm-architecture-gallery/models/nanbeige-4-2-3b/" class="llm-architecture-overview__jump-link" data-sort-key="nanbeige-4-2-3b" data-sort-label="Nanbeige 4.2 (3B)" data-sort-date="2026-07-21" data-sort-size="4B total, 3B non-embedding" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="N/A" data-company="BOSS Zhipin" data-decoder-type="Dense" data-search-text="nanbeige 4.2 3b nanbeige 4.2 (3b) boss zhipin compact agentic model that runs the same 22-layer dense transformer stack twice, resulting in 44 transformer blocks (layers) without duplicating the layer weights. dense gqa with rope 4b total, 3b non-embedding reuses the same 22-layer stack for a second pass, giving 44 block applications with 3b non-embedding parameters.">Nanbeige 4.2 (3B)</a> <a href="/llm-architecture-gallery/models/nanbeige-4-3-33b/" class="llm-architecture-overview__jump-link" data-sort-key="nanbeige-4-3-33b" data-sort-label="Nanbeige 4.3 (33B)" data-sort-date="2026-10-24" data-sort-size="33B parameters" data-sort-aai-v5_1="N/A" data-sort-aai-v5="20.4" data-sort-aai-v4="N/A" data-company="BOSS Zhipin" data-decoder-type="Dense" data-search-text="nanbeige 4.3 33b nanbeige 4.3 (33b) boss zhipin dense model for coding and tool-use agents, with a 52-layer llama-style decoder and a 524,288-token context. dense gqa with rope 33b parameters uses 52 distinct decoder layers with 56 query heads, 8 kv heads, and untied input and output embeddings.">Nanbeige 4.3 (33B)</a> <a href="/llm-architecture-gallery/models/nemotron-3-nano-30b-a3b/" id="card-nemotron-3-nano-30b-a3b" class="llm-architecture-overview__jump-link" data-sort-key="nemotron-3-nano-30b-a3b" data-sort-label="Nemotron 3 Nano (30B-A3B)" data-sort-date="2025-12-04" data-sort-size="30B total, 3B active (10% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="6.8" data-company="NVIDIA" data-decoder-type="Hybrid MoE" data-search-text="nemotron 3 nano 30b-a3b nemotron 3 nano (30b-a3b) nvidia nvidia&#39;s nano model is the most extreme transformer-state-space hybrid in the gallery. hybrid moe mostly mamba-2 with a few gqa layers using nope 30b total, 3b active (10% active) interleaves mamba-2 and moe blocks, using attention only sparingly."><span id="section-17" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span> Nemotron 3 Nano (30B-A3B)</a> <a href="/llm-architecture-gallery/models/nemotron-3-nano-4b/" class="llm-architecture-overview__jump-link" data-sort-key="nemotron-3-nano-4b" data-sort-label="Nemotron 3 Nano (4B)" data-sort-date="2026-03-16" data-sort-size="4B parameters" data-sort-aai-v5_1="N/A" data-sort-aai-v5="1.8" data-sort-aai-v4="4.8" data-company="NVIDIA" data-decoder-type="Dense hybrid" data-search-text="nemotron 3 nano 4b nemotron 3 nano (4b) nvidia compact on-device hybrid that compresses nemotron nano 9b v2 into a mostly mamba-2 stack with only four attention layers. dense hybrid gqa with nope in 4 attention layers 4b parameters its 17 feed-forward blocks apply an up-projection, squared relu, and a down-projection. the separate mamba-2 blocks have their own gate.">Nemotron 3 Nano (4B)</a> <a href="/llm-architecture-gallery/models/nemotron-3-super-120b-a12b/" class="llm-architecture-overview__jump-link" data-sort-key="nemotron-3-super-120b-a12b" data-sort-label="Nemotron 3 Super (120B-A12B)" data-sort-date="2026-03-11" data-sort-size="120B total, 12B active (10% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="12.8" data-company="NVIDIA" data-decoder-type="Hybrid MoE" data-search-text="nemotron 3 super 120b-a12b nemotron 3 super (120b-a12b) nvidia the super variant scales up nano and adds both latent experts and native speculative decoding support. hybrid moe mostly mamba-2 with a few gqa layers using nope 120b total, 12b active (10% active) adds latent-space moe and shared-weight mtp for fast inference.">Nemotron 3 Super (120B-A12B)</a> <a href="/llm-architecture-gallery/models/nemotron-3-ultra-550b-a55b/" class="llm-architecture-overview__jump-link" data-sort-key="nemotron-3-ultra-550b-a55b" data-sort-label="Nemotron 3 Ultra (550B-A55B)" data-sort-date="2026-06-04" data-sort-size="550B total, 55B active (10% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="11.8" data-sort-aai-v4="22.9" data-company="NVIDIA" data-decoder-type="Hybrid MoE" data-search-text="nemotron 3 ultra 550b-a55b nemotron 3 ultra (550b-a55b) nvidia nvidia&#39;s ultra model scales the nemotron 3 hybrid stack to 550b total parameters while keeping 55b active per token. hybrid moe mostly mamba-2 with a few gqa layers using nope 550b total, 55b active (10% active) scales the latent-moe hybrid to 108 layers with 48 mamba-2, 48 latent moe, and 12 gqa layers. its mtp module pairs attention with an moe block.">Nemotron 3 Ultra (550B-A55B)</a> <a href="/llm-architecture-gallery/models/nemotron-3-5-lightning-30b-a3b/" class="llm-architecture-overview__jump-link" data-sort-key="nemotron-3-5-lightning-30b-a3b" data-sort-label="Nemotron 3.5 Lightning (30B-A3B)" data-sort-date="2026-08-11" data-sort-size="30B total, 3B active (10% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="5.5" data-sort-aai-v4="12.9" data-company="NVIDIA" data-decoder-type="Hybrid MoE" data-search-text="nemotron 3.5 lightning 30b-a3b nemotron 3.5 lightning (30b-a3b) nvidia nvidia&#39;s 30b hybrid model keeps 3b parameters active and extends the nemotron 3 nano backbone with a 1m-token context window and multi-token prediction. hybrid moe mostly mamba-2 with six gqa layers using nope 30b total, 3b active (10% active) adds a shared gqa-plus-moe mtp predictor to the 52-layer nemotron 3 nano backbone.">Nemotron 3.5 Lightning (30B-A3B)</a> <a href="/llm-architecture-gallery/models/nemotron-3-5-super-vl-120b-a12b/" class="llm-architecture-overview__jump-link" data-sort-key="nemotron-3-5-super-vl-120b-a12b" data-sort-label="Nemotron 3.5 Super VL (120B-A12B)" data-sort-date="2026-10-15" data-sort-size="120B total, 12B active (10% active)" data-sort-aai-v5_1="12.5" data-sort-aai-v5="13.6" data-sort-aai-v4="26.5" data-company="NVIDIA" data-decoder-type="Hybrid MoE" data-search-text="nemotron 3.5 super vl 120b-a12b nemotron 3.5 super vl (120b-a12b) nvidia nvidia&#39;s vision-language model extends the nemotron 3 super backbone with c-radio vision encoding and shared-weight multi-token prediction. the figure shows the language backbone, with the vision encoder and mtp omitted. hybrid moe mostly mamba-2 with eight gqa layers using nope 120b total, 12b active (10% active) routes each token to 22 of 512 experts in a 1,024-dimensional latent space, alongside one shared expert at the full 4,096-dimensional width.">Nemotron 3.5 Super VL (120B-A12B)</a> <a href="/llm-architecture-gallery/models/nemotron-cascade-3-30b-a3b/" class="llm-architecture-overview__jump-link" data-sort-key="nemotron-cascade-3-30b-a3b" data-sort-label="Nemotron Cascade 3 (30B-A3B)" data-sort-date="2026-12-18" data-sort-size="30B total, 3B active (10% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="N/A" data-company="NVIDIA" data-decoder-type="Hybrid MoE" data-search-text="nemotron cascade 3 30b-a3b nemotron cascade 3 (30b-a3b) nvidia nvidia post-trained nemotron 3 nano base for agentic coding. cascade 3 keeps the same 52 layers. only 6 use attention, each with 32 query heads and 2 kv heads. hybrid moe mostly mamba-2 with a few gqa layers using nope 30b total, 3b active (10% active) in each moe layer, the router selects 6 of 128 experts per token. a shared expert processes every token and has twice the intermediate width of a routed expert (3,712 vs. 1,856). both use squared relu.">Nemotron Cascade 3 (30B-A3B)</a> <a href="/llm-architecture-gallery/models/north-mini-code-30b-a3b/" class="llm-architecture-overview__jump-link" data-sort-key="north-mini-code-30b-a3b" data-sort-label="North Mini Code (30B-A3B)" data-sort-date="2026-06-05" data-sort-size="30B total, 3B active (10% active)" data-sort-aai-v5_1="3.3" data-sort-aai-v5="3.4" data-sort-aai-v4="9.9" data-company="Cohere" data-decoder-type="Sparse MoE" data-search-text="north mini code 30b-a3b north mini code (30b-a3b) cohere cohere&#39;s compact agentic coding moe adapts the parallel cohere2-moe block to a 30b total, 3b active model. sparse moe 8:1 gqa with 3:1 sliding-window/global attention 30b total, 3b active (10% active) runs attention and moe in parallel, with rope in sliding-window layers, nope in global layers, and top-8 routing over 128 experts.">North Mini Code (30B-A3B)</a> <a href="/llm-architecture-gallery/models/nous-research-arete-27b/" class="llm-architecture-overview__jump-link" data-sort-key="nous-research-arete-27b" data-sort-label="Nous Research Arete (27B)" data-sort-date="2026-11-06" data-sort-size="27B parameters" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="N/A" data-company="Nous Research" data-decoder-type="Dense hybrid" data-search-text="nous research arete 27b nous research arete (27b) nous research nous research&#39;s supervised fine-tune of qwen3.8-27b. the vision encoder was retained and frozen during text-only fine-tuning; the figure shows the language backbone. dense hybrid 3:1 gated deltanet and gated attention with gqa 27b parameters retains qwen3.8-27b&#39;s 64-layer hybrid decoder with partial rope. the released checkpoint has no mtp head.">Nous Research Arete (27B)</a> <a href="/llm-architecture-gallery/models/olala-v1-0-mini-7a1b/" class="llm-architecture-overview__jump-link" data-sort-key="olala-v1-0-mini-7a1b" data-sort-label="Olala v1.0 Mini (7A1B)" data-sort-date="2026-11-19" data-sort-size="6.8B total, ~1B active (~14.7% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="N/A" data-company="OVHai LLM (OVHcloud)" data-decoder-type="Hybrid MoE" data-search-text="olala v1.0 mini 7a1b olala v1.0 mini (7a1b) ovhai llm (ovhcloud) olala v1.0 mini 7a1b pairs 29 mamba-3 layers with 7 differential tensor-product attention layers. each of its 36 layers uses a latent moe and geonorm residual connections. hybrid moe differential tensor-product attention (difftpa) with 36 signal heads, 12 noise heads, and a gated output 6.8b total, ~1b active (~14.7% active) the router selects 6 of 256 experts from the full 1,536-dimensional input. those experts operate on 384 dimensions, while one shared expert processes the full input.">Olala v1.0 Mini (7A1B)</a> <a href="/llm-architecture-gallery/models/olmicro-2-7b/" class="llm-architecture-overview__jump-link" data-sort-key="olmicro-2-7b" data-sort-label="Olmicro (2.7B)" data-sort-date="2026-11-30" data-sort-size="2.69B parameters (2.53B non-embedding)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="N/A" data-company="Ai2" data-decoder-type="Dense hybrid" data-search-text="olmicro 2.7b olmicro (2.7b) ai2 ai2&#39;s olmicro base model repeats a block of four gated deltanet layers followed by one full-attention layer. each of its 30 layers has a dense swiglu feed-forward network. dense hybrid gated deltanet and gated gqa with 16 query heads and 8 kv heads 2.69b parameters (2.53b non-embedding) olmicro uses no positional encoding, even during pretraining. in every layer, rmsnorm appears before and after both the token mixer and the feed-forward network.">Olmicro (2.7B)</a> <a href="/llm-architecture-gallery/models/olmo-2-7b/" id="card-olmo-2-7b" class="llm-architecture-overview__jump-link" data-sort-key="olmo-2-7b" data-sort-label="OLMo 2 (7B)" data-sort-date="2024-11-25" data-sort-size="7B parameters" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="5.6" data-company="Ai2" data-decoder-type="Dense" data-search-text="olmo 2 7b olmo 2 (7b) ai2 transparent dense model that keeps classic mha and pushes normalization changes for training stability. dense mha with qk-norm 7b parameters uses inside-residual post-norm instead of the usual pre-norm layout.">OLMo 2 (7B)</a> <a href="/llm-architecture-gallery/models/olmo-3-32b/" id="card-olmo-3-32b" class="llm-architecture-overview__jump-link" data-sort-key="olmo-3-32b" data-sort-label="OLMo 3 (32B)" data-sort-date="2025-11-20" data-sort-size="32B parameters" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="6.5" data-company="Ai2" data-decoder-type="Dense" data-search-text="olmo 3 32b olmo 3 (32b) ai2 scaled-up olmo 3 keeps the same block design but moves to grouped-query attention. dense gqa with qk-norm and 3:1 sliding-window/global attention 32b parameters keeps post-norm while scaling width and applying yarn only on global layers.">OLMo 3 (32B)</a> <a href="/llm-architecture-gallery/models/olmo-3-7b/" id="card-olmo-3-7b" class="llm-architecture-overview__jump-link" data-sort-key="olmo-3-7b" data-sort-label="OLMo 3 (7B)" data-sort-date="2025-11-20" data-sort-size="7B parameters" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="5.2" data-company="Ai2" data-decoder-type="Dense" data-search-text="olmo 3 7b olmo 3 (7b) ai2 new transparent allen ai model that keeps olmo&#39;s post-norm flavor while modernizing context handling. dense mha with qk-norm and 3:1 sliding-window/global attention 7b parameters retains post-norm, keeps mha, and applies yarn only on global layers.">OLMo 3 (7B)</a> <a href="/llm-architecture-gallery/models/openeurollm-prelude-9b/" class="llm-architecture-overview__jump-link" data-sort-key="openeurollm-prelude-9b" data-sort-label="OpenEuroLLM Prelude (9B)" data-sort-date="2026-12-02" data-sort-size="9.095B total" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="N/A" data-company="OpenEuroLLM" data-decoder-type="Dense" data-search-text="openeurollm prelude 9b openeurollm prelude (9b) openeurollm prelude is openeurollm’s first official base model. its 36-layer dense decoder follows the qwen3 architecture with grouped-query attention, qk-norm, and swiglu. dense gqa with 32 query heads, 8 kv heads, and qk-norm 9.095b total prelude pairs a 262,145-token vocabulary and untied embeddings with a 4,096-wide decoder and a 12,288-wide swiglu intermediate layer.">OpenEuroLLM Prelude (9B)</a> <a href="/llm-architecture-gallery/models/ornith-1-5-35b-a3b/" class="llm-architecture-overview__jump-link" data-sort-key="ornith-1-5-35b-a3b" data-sort-label="Ornith 1.5 (35B-A3B)" data-sort-date="2026-08-23" data-sort-size="35B total, 3B active (8.6% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="N/A" data-company="Ornith" data-decoder-type="Sparse hybrid" data-search-text="ornith 1.5 35b-a3b ornith 1.5 (35b-a3b) ornith uses the same sparse-hybrid decoder geometry as qwen3.6 35b-a3b, paired with ornith&#39;s self-improvement training recipe. sparse hybrid 3:1 gated deltanet and gated attention 35b total, 3b active (8.6% active) matches qwen3.6 35b-a3b&#39;s 40-layer decoder geometry, with 256 routed experts, top-8 routing, and one shared expert. the checkpoint also includes one mtp layer.">Ornith 1.5 (35B-A3B)</a> <a href="/llm-architecture-gallery/models/ouro-thinking-2-6b/" id="card-ouro-thinking-2-6b" class="llm-architecture-overview__jump-link" data-sort-key="ouro-thinking-2-6b" data-sort-label="Ouro-Thinking (2.6B)" data-sort-date="2025-10-29" data-sort-size="2.6B parameters" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="N/A" data-company="ByteDance" data-decoder-type="Dense" data-search-text="ouro-thinking 2.6b ouro-thinking (2.6b) bytedance bytedance&#39;s dense looplm reuses one 48-layer mha stack across four recurrent passes and trains an exit gate over the intermediate representations. dense mha with rope 2.6b parameters reuses the same 48-layer mha stack across four passes, yielding 192 block applications, with sandwich rmsnorm and a learned exit gate."><span id="section-36" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span> Ouro-Thinking (2.6B)</a> <a href="/llm-architecture-gallery/models/phi-4/" id="card-phi-4" class="llm-architecture-overview__jump-link" data-sort-key="phi-4" data-sort-label="Phi-4 (14B)" data-sort-date="2024-12-12" data-sort-size="14B parameters" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="5.9" data-company="Microsoft" data-decoder-type="Dense" data-search-text="phi-4 phi-4 (14b) microsoft microsoft&#39;s 14b dense phi refresh stays close to phi-3-medium but swaps its sliding-window attention for full-context gqa and a larger tokenizer. dense gqa with rope 14b parameters classic pre-norm rmsnorm stack with gqa, 40 heads, 10 kv heads, and a 100,352-token vocabulary."><span id="section-33" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span> Phi-4 (14B)</a> <a href="/llm-architecture-gallery/models/qwen3-0-6b/" id="card-qwen3-0-6b" class="llm-architecture-overview__jump-link" data-sort-key="qwen3-0-6b" data-sort-label="Qwen3 (0.6B)" data-sort-date="2025-04-28" data-sort-size="0.6B parameters" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="4.8" data-company="Alibaba Cloud" data-decoder-type="Dense" data-search-text="qwen3 0.6b qwen3 (0.6b) alibaba cloud tiny current-generation qwen model that trades width for more depth and a low memory footprint. dense gqa 0.6b parameters deeper than llama 3.2 1b and unusually practical for local experiments and teaching.">Qwen3 (0.6B)</a> <a href="/llm-architecture-gallery/models/qwen3-235b-a22b/" id="card-qwen3-235b-a22b" class="llm-architecture-overview__jump-link" data-sort-key="qwen3-235b-a22b" data-sort-label="Qwen3 (235B-A22B)" data-sort-date="2025-04-28" data-sort-size="235B total, 22B active (9.4% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="8.3" data-company="Alibaba Cloud" data-decoder-type="Sparse MoE" data-search-text="qwen3 235b-a22b qwen3 (235b-a22b) alibaba cloud large sparse qwen variant that stays very close to deepseek v3 while removing the shared expert. sparse moe gqa with qk-norm 235b total, 22b active (9.4% active) high-capacity moe design optimized for serving efficiency without a shared expert.">Qwen3 (235B-A22B)</a> <a href="/llm-architecture-gallery/models/qwen3-30b-a3b/" id="card-qwen3-30b-a3b" class="llm-architecture-overview__jump-link" data-sort-key="qwen3-30b-a3b" data-sort-label="Qwen3 (30B-A3B)" data-sort-date="2025-04-28" data-sort-size="30B total, 3B active (10% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="6.6" data-company="Alibaba Cloud" data-decoder-type="Sparse MoE" data-search-text="qwen3 30b-a3b qwen3 (30b-a3b) alibaba cloud small sparse qwen3 model that sits close to gpt-oss in active size but uses a deeper stack. sparse moe gqa 30b total, 3b active (10% active) deeper, narrower moe alternative to gpt-oss without a shared expert."><span id="section-9" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span> Qwen3 (30B-A3B)</a> <a href="/llm-architecture-gallery/models/qwen3-32b/" id="card-qwen3-32b" class="llm-architecture-overview__jump-link" data-sort-key="qwen3-32b" data-sort-label="Qwen3 (32B)" data-sort-date="2025-04-28" data-sort-size="32B parameters" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="7.3" data-company="Alibaba Cloud" data-decoder-type="Dense" data-search-text="qwen3 32b qwen3 (32b) alibaba cloud large dense qwen3 model that serves as the clearest like-for-like comparison for olmo 3 32b. dense gqa with qk-norm 32b parameters reference dense qwen stack with qk-norm and 8 kv heads."><span id="section-7" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span> Qwen3 (32B)</a> <a href="/llm-architecture-gallery/models/qwen3-4b/" id="card-qwen3-4b" class="llm-architecture-overview__jump-link" data-sort-key="qwen3-4b" data-sort-label="Qwen3 (4B)" data-sort-date="2025-04-28" data-sort-size="4B parameters" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="6.6" data-company="Alibaba Cloud" data-decoder-type="Dense" data-search-text="qwen3 4b qwen3 (4b) alibaba cloud mid-size dense qwen3 model used here as a clean baseline against smollm3 and tiny aya. dense gqa with qk-norm 4b parameters compact qwen3 dense stack with qk-norm and a 151k vocabulary."><span id="section-8" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span> Qwen3 (4B)</a> <a href="/llm-architecture-gallery/models/qwen3-8b/" id="card-qwen3-8b" class="llm-architecture-overview__jump-link" data-sort-key="qwen3-8b" data-sort-label="Qwen3 (8B)" data-sort-date="2025-04-28" data-sort-size="8B parameters" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="6.0" data-company="Alibaba Cloud" data-decoder-type="Dense" data-search-text="qwen3 8b qwen3 (8b) alibaba cloud dense qwen3 baseline used here to show how little olmo 3 changed the overall decoder recipe. dense gqa with qk-norm 8b parameters reference qwen3 dense stack with qk-norm and 8 kv heads.">Qwen3 (8B)</a> <a href="/llm-architecture-gallery/models/qwen3-coder-flash-30b-a3b/" id="card-qwen3-coder-flash-30b-a3b" class="llm-architecture-overview__jump-link" data-sort-key="qwen3-coder-flash-30b-a3b" data-sort-label="Qwen3 Coder Flash (30B-A3B)" data-sort-date="2025-07-31" data-sort-size="30B total, 3.3B active (11% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="9.6" data-company="Alibaba Cloud" data-decoder-type="Sparse MoE" data-search-text="qwen3 coder flash 30b-a3b qwen3 coder flash (30b-a3b) alibaba cloud coding-tuned qwen model that keeps a straightforward grouped-query moe stack instead of the newer hybrid-attention variants. sparse moe gqa 30b total, 3.3b active (11% active) uses 128 experts with 8 active per token and a native 256k context window for coding workloads."><span id="section-24" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span> Qwen3 Coder Flash (30B-A3B)</a> <a href="/llm-architecture-gallery/models/qwen3-next-80b-a3b/" id="card-qwen3-next-80b-a3b" class="llm-architecture-overview__jump-link" data-sort-key="qwen3-next-80b-a3b" data-sort-label="Qwen3 Next (80B-A3B)" data-sort-date="2025-09-09" data-sort-size="80B total, 3B active (3.8% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="9.6" data-company="Alibaba Cloud" data-decoder-type="Sparse hybrid" data-search-text="qwen3 next 80b-a3b qwen3 next (80b-a3b) alibaba cloud efficiency-focused qwen refresh that swaps standard attention for a deltanet-attention hybrid. sparse hybrid 3:1 gated deltanet and gated attention with gqa 80b total, 3b active (3.8% active) adds many more experts, a shared expert, native 262k context, and mtp for speculative decoding."><span id="section-12" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span> Qwen3 Next (80B-A3B)</a> <a href="/llm-architecture-gallery/models/qwen3-5-397b/" class="llm-architecture-overview__jump-link" data-sort-key="qwen3-5-397b" data-sort-label="Qwen3.5 (397B)" data-sort-date="2026-02-16" data-sort-size="397B total, 17B active (4.3% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="21.4" data-company="Alibaba Cloud" data-decoder-type="Sparse hybrid" data-search-text="qwen3.5 397b qwen3.5 (397b) alibaba cloud mainline qwen refresh that brings the next-style hybrid attention into the flagship series. sparse hybrid 3:1 gated deltanet and gated attention with gqa 397b total, 17b active (4.3% active) turns the former qwen3-next side branch into the new core design with 512 experts and 17b active parameters. the checkpoint includes one mtp layer for speculative decoding.">Qwen3.5 (397B)</a> <a href="/llm-architecture-gallery/models/qwen3-6-27b/" class="llm-architecture-overview__jump-link" data-sort-key="qwen3-6-27b" data-sort-label="Qwen3.6 (27B)" data-sort-date="2026-04-22" data-sort-size="27B parameters" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="21.4" data-company="Alibaba Cloud" data-decoder-type="Dense hybrid" data-search-text="qwen3.6 27b qwen3.6 (27b) alibaba cloud dense qwen3.6 model that keeps the qwen3.5-style gated deltanet/gated attention hybrid stack while replacing moe blocks with dense ffns. dense hybrid 3:1 gated deltanet and gated attention with gqa 27b parameters uses a 64-layer dense hybrid layout with 48 deltanet layers and 16 full-attention layers. qwen also released one mtp layer for speculative decoding.">Qwen3.6 (27B)</a> <a href="/llm-architecture-gallery/models/qwen3-6-35b-a3b/" class="llm-architecture-overview__jump-link" data-sort-key="qwen3-6-35b-a3b" data-sort-label="Qwen3.6 (35B-A3B)" data-sort-date="2026-04-15" data-sort-size="35B total, 3B active (8.6% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="18.2" data-company="Alibaba Cloud" data-decoder-type="Sparse hybrid" data-search-text="qwen3.6 35b-a3b qwen3.6 (35b-a3b) alibaba cloud compact qwen3.6 open-weight moe that keeps the qwen3.5 hybrid gated deltanet/gated attention recipe while activating only about 3b parameters. sparse hybrid 3:1 gated deltanet and gated attention with gqa 35b total, 3b active (8.6% active) uses 256 experts with 8 routed plus 1 shared expert active inside a 40-layer hybrid stack. a separate mtp layer can draft tokens for the decoder to verify.">Qwen3.6 (35B-A3B)</a> <a href="/llm-architecture-gallery/models/qwen3-8-27b/" class="llm-architecture-overview__jump-link" data-sort-key="qwen3-8-27b" data-sort-label="Qwen3.8 (27B)" data-sort-date="2026-08-14" data-sort-size="27B parameters" data-sort-aai-v5_1="N/A" data-sort-aai-v5="20.1" data-sort-aai-v4="33.7" data-company="Alibaba Cloud" data-decoder-type="Dense hybrid" data-search-text="qwen3.8 27b qwen3.8 (27b) alibaba cloud dense 27b native vision-language model with a 64-layer gated deltanet and gated attention language backbone; the figure omits the vision encoder and mtp head. dense hybrid 3:1 gated deltanet and gated attention with gqa 27b parameters uses a 64-layer 3:1 gated deltanet/gated attention decoder with partial rope and one mtp layer.">Qwen3.8 (27B)</a> <a href="/llm-architecture-gallery/models/qwen3-8-flash-next-125b-a6b/" class="llm-architecture-overview__jump-link" data-sort-key="qwen3-8-flash-next-125b-a6b" data-sort-label="Qwen3.8-Flash-Next (125B-A6B)" data-sort-date="2026-08-26" data-sort-size="125B core, 6B active (4.8% active); plus 51B n-gram embeddings and 4B MTP" data-sort-aai-v5_1="N/A" data-sort-aai-v5="28.5" data-sort-aai-v4="39.8" data-company="Alibaba Cloud" data-decoder-type="Sparse hybrid" data-search-text="qwen3.8-flash-next 125b-a6b qwen3.8-flash-next (125b-a6b) alibaba cloud experimental vision-language moe whose text backbone combines gated deltanet, micro-block qsa, four-branch gated residuals, and n-gram embeddings; the figure omits the vision encoder and mtp head. sparse hybrid 3:1 gated deltanet and qwen sparse attention (qsa) 125b core, 6b active (4.8% active); plus 51b n-gram embeddings and 4b mtp replaces full attention with micro-block qsa while using four gated residual branches and a layer-2 n-gram embedding with ~320m rows across 16 hash heads.">Qwen3.8-Flash-Next (125B-A6B)</a> <a href="/llm-architecture-gallery/models/qwen4-35b-a3b/" class="llm-architecture-overview__jump-link" data-sort-key="qwen4-35b-a3b" data-sort-label="Qwen4 (35B-A3B)" data-sort-date="2026-12-03" data-sort-size="35B core, 3B active (8.6% active), plus 20B n-gram embeddings and 2B MTP" data-sort-aai-v5_1="23.9" data-sort-aai-v5="24.7" data-sort-aai-v4="N/A" data-company="Alibaba Cloud" data-decoder-type="Sparse hybrid" data-search-text="qwen4 35b-a3b qwen4 (35b-a3b) alibaba cloud qwen4 is a vision-language moe. its text decoder repeats three gated deltanet layers followed by one qwen sparse attention layer ten times. each layer uses 8 of 256 routed experts and one shared expert per token. sparse hybrid 3:1 gated deltanet and qwen sparse attention (qsa). qsa uses 16 query heads and 2 kv heads. 35b core, 3b active (8.6% active), plus 20b n-gram embeddings and 2b mtp each gated residual read applies rmsnorm to the four residual branches before mixing them. at layer 2, bigram and trigram embeddings add information about nearby tokens.">Qwen4 (35B-A3B)</a> <a href="/llm-architecture-gallery/models/recursive-flint-40b-a2-5b/" class="llm-architecture-overview__jump-link" data-sort-key="recursive-flint-40b-a2-5b" data-sort-label="Recursive Flint (40B-A2.5B)" data-sort-date="2026-10-18" data-sort-size="39.8B total, 2.5B active (6.3% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="N/A" data-company="Recursive" data-decoder-type="Sparse MoE" data-search-text="recursive flint 40b-a2.5b recursive flint (40b-a2.5b) recursive recursive&#39;s coding model uses two dense ffn layers followed by 47 moe layers. the active-parameter count includes the output head. sparse moe gqa with qk-norm, learned attention sinks, and sliding-window/global attention 39.8b total, 2.5b active (6.3% active) uses top-6 routing over 256 experts plus one shared expert, with rope in local layers, nope in global layers, and a local window covering the current token and 512 preceding tokens.">Recursive Flint (40B-A2.5B)</a> <a href="/llm-architecture-gallery/models/reflection-beam-501b/" class="llm-architecture-overview__jump-link" data-sort-key="reflection-beam-501b" data-sort-label="Reflection Beam (501B)" data-sort-date="2026-10-16" data-sort-size="501.3B total, 23.4B active (4.7% active)" data-sort-aai-v5_1="15.4" data-sort-aai-v5="17.7" data-sort-aai-v4="N/A" data-company="Reflection" data-decoder-type="Sparse MoE" data-search-text="reflection beam 501b reflection beam (501b) reflection text-only moe decoder with three dense ffn layers followed by 49 expert layers. each moe layer activates 8 of 256 experts without a shared expert. sparse moe gated gqa with qk-norm and sliding-window/global attention 501.3b total, 23.4b active (4.7% active) combines 512-token local rope attention with global nope and query scaling. uses sandwich rmsnorm, depth-scaled residuals, and a final logit softcap of 30.">Reflection Beam (501B)</a> <a href="/llm-architecture-gallery/models/sage-ncp-preview-9b/" class="llm-architecture-overview__jump-link" data-sort-key="sage-ncp-preview-9b" data-sort-label="Sage-NCP-Preview (9B)" data-sort-date="2026-12-22" data-sort-size="8.9B total" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="N/A" data-company="Shanghai AI Laboratory" data-decoder-type="Dense hybrid" data-search-text="sage-ncp-preview 9b sage-ncp-preview (9b) shanghai ai laboratory internlm&#39;s sage-ncp-preview-9b is a text-only llm. in addition to the next token, it predicts a vector representing the next four tokens. the authors call this second task next concept prediction (ncp). dense hybrid three gated deltanet layers followed by one multi-head latent attention (mla) layer 8.9b total the encoder averages the hidden states of tokens 1–4 into one vector. the predictor uses it to estimate the vector for tokens 5–8. this prediction guides the decoder as it generates tokens 5–8 one at a time.">Sage-NCP-Preview (9B)</a> <a href="/llm-architecture-gallery/models/sarvam-105b/" class="llm-architecture-overview__jump-link" data-sort-key="sarvam-105b" data-sort-label="Sarvam (105B)" data-sort-date="2026-03-03" data-sort-size="105B total, 10.3B active (9.8% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="8.8" data-company="Sarvam AI" data-decoder-type="Sparse MoE" data-search-text="sarvam 105b sarvam (105b) sarvam ai larger sarvam variant keeps the sparse moe layout but switches from gqa to mla. sparse moe mla with kv layernorm and nope + rope 105b total, 10.3b active (9.8% active) large vocabulary and strong indic language support carried into the larger mla-based sparse moe variant.">Sarvam (105B)</a> <a href="/llm-architecture-gallery/models/sarvam-30b/" class="llm-architecture-overview__jump-link" data-sort-key="sarvam-30b" data-sort-label="Sarvam (30B)" data-sort-date="2026-03-03" data-sort-size="30B total, 2.4B active (8% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="6.6" data-company="Sarvam AI" data-decoder-type="Sparse MoE" data-search-text="sarvam 30b sarvam (30b) sarvam ai reasoning-oriented indian-language sparse moe that keeps gqa at the smaller size. sparse moe gqa with qk-norm 30b total, 2.4b active (8% active) large vocabulary and strong indic language support paired with a reasoning-focused sparse moe design.">Sarvam (30B)</a> <a href="/llm-architecture-gallery/models/smollm3-3b/" id="card-smollm3-3b" class="llm-architecture-overview__jump-link" data-sort-key="smollm3-3b" data-sort-label="SmolLM3 (3B)" data-sort-date="2025-06-19" data-sort-size="3B parameters" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="N/A" data-company="Hugging Face" data-decoder-type="Dense" data-search-text="smollm3 3b smollm3 (3b) hugging face compact dense model that experiments with leaving out positional encodings in selected layers. dense gqa with periodic nope layers 3b parameters every fourth layer omits rope to test a nope-style cadence.">SmolLM3 (3B)</a> <a href="/llm-architecture-gallery/models/solar-open-2/" class="llm-architecture-overview__jump-link" data-sort-key="solar-open-2" data-sort-label="Solar Open 2 (250B)" data-sort-date="2026-07-22" data-sort-size="250B total, 15B active (6% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="24.7" data-company="Upstage" data-decoder-type="Sparse hybrid" data-search-text="solar open 2 solar open 2 (250b) upstage upstage&#39;s sparse hybrid alternates one gated gqa layer with three kimi delta attention layers and reaches a 1m-token context without positional embeddings. sparse hybrid 3:1 kimi delta attention and gated gqa with nope 250b total, 15b active (6% active) uses a repeating gated-gqa/kda hybrid stack, kernel-4 shortconv in kda, and top-8 routing over 320 experts plus one shared expert.">Solar Open 2 (250B)</a> <a href="/llm-architecture-gallery/models/soofi-s-30b-a3b/" class="llm-architecture-overview__jump-link" data-sort-key="soofi-s-30b-a3b" data-sort-label="Soofi S (30B-A3B)" data-sort-date="2026-07-10" data-sort-size="31.6B total, 3.2B active (10.1% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="N/A" data-company="SOOFI Consortium" data-decoder-type="Hybrid MoE" data-search-text="soofi s 30b-a3b soofi s (30b-a3b) soofi consortium german-english base model that retrains the nemotron 3 nano architecture on 26.68t tokens with a fully documented data mixture. hybrid moe mostly mamba-2 with 6 gqa layers and no positional embeddings (nope) 31.6b total, 3.2b active (10.1% active) reuses the nemotron 3 nano architecture without modification, isolating the effect of a german-english data and training recipe.">Soofi S (30B-A3B)</a> <a href="/llm-architecture-gallery/models/step-3-5-flash-196b/" class="llm-architecture-overview__jump-link" data-sort-key="step-3-5-flash-196b" data-sort-label="Step 3.5 Flash (196B)" data-sort-date="2026-02-01" data-sort-size="196B total, 11B active (5.6% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="17.0" data-company="StepFun" data-decoder-type="Sparse MoE" data-search-text="step 3.5 flash 196b step 3.5 flash (196b) stepfun throughput-oriented moe model that stays competitive with much larger deepseek-style systems. sparse moe gqa with 96 sliding-window and 64 global query heads, and 8 kv heads in each layer 196b total, 11b active (5.6% active) uses mtp-3 during both training and inference for unusually high throughput.">Step 3.5 Flash (196B)</a> <a href="/llm-architecture-gallery/models/step-5-preview-600b/" class="llm-architecture-overview__jump-link" data-sort-key="step-5-preview-600b" data-sort-label="Step-5 Preview (600B)" data-sort-date="2026-09-20" data-sort-size="600B total, 27B active (4.5% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="28.5" data-sort-aai-v4="43.7" data-company="StepFun" data-decoder-type="Sparse MoE" data-search-text="step-5 preview 600b step-5 preview (600b) stepfun stepfun&#39;s 92-layer moe pairs 512-token sliding-window attention with sparse gqa for a 1m-token context window; the figure shows the text decoder. sparse moe gated gqa with qk-norm and 3:1 sliding-window/sparse attention 600b total, 27b active (4.5% active) uses top-512 sparse indexing with block size 8, 352 routed experts with 8 active plus one shared expert, and mtp-3. the first three and final backbone layers use dense ffns with intermediate size 13,824.">Step-5 Preview (600B)</a> <a href="/llm-architecture-gallery/models/tencent-hy3-preview-295b-a21b/" class="llm-architecture-overview__jump-link" data-sort-key="tencent-hy3-preview-295b-a21b" data-sort-label="Tencent Hy3-preview (295B-A21B)" data-sort-date="2026-04-23" data-sort-size="295B total, 21B active (7.1% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="17.0" data-company="Tencent" data-decoder-type="Sparse MoE" data-search-text="tencent hy3-preview 295b-a21b tencent hy3-preview (295b-a21b) tencent tencent hunyuan&#39;s 295b sparse moe preview combines a dense first ffn layer, gqa with qk-norm, and one extra mtp layer for faster generation. sparse moe gqa with qk-norm 295b total, 21b active (7.1% active) uses 192 routed experts, 8 routed plus 1 shared expert active per token, sigmoid routing with expert bias, and a 3.8b mtp layer.">Tencent Hy3-preview (295B-A21B)</a> <a href="/llm-architecture-gallery/models/tencent-hy4-770b-a49b/" class="llm-architecture-overview__jump-link" data-sort-key="tencent-hy4-770b-a49b" data-sort-label="Tencent Hy4 (770B-A49B)" data-sort-date="2026-11-20" data-sort-size="770B backbone, 49B active (6.4% active), plus a 3.3B DFly2 drafter" data-sort-aai-v5_1="32.2" data-sort-aai-v5="34.6" data-sort-aai-v4="N/A" data-company="Tencent" data-decoder-type="Sparse MoE" data-search-text="tencent hy4 770b-a49b tencent hy4 (770b-a49b) tencent tencent hy4 770b-a49b combines gated deepseek sparse attention with four-stream identity hyper-connections (ihc). after one dense layer, each of the next 77 layers activates 8 of 256 routed experts and one shared expert per token. sparse moe gated mla with deepseek sparse attention and cross-layer index reuse (indexcache) 770b backbone, 49b active (6.4% active), plus a 3.3b dfly2 drafter the five-layer dfly2 drafter reuses both the backbone&#39;s kv cache and the token positions selected by its top-2,048 sparse attention indexer.">Tencent Hy4 (770B-A49B)</a> <a href="/llm-architecture-gallery/models/tencent-hy4-flash-220b-a12b/" class="llm-architecture-overview__jump-link" data-sort-key="tencent-hy4-flash-220b-a12b" data-sort-label="Tencent Hy4-flash (220B-A12B)" data-sort-date="2026-11-16" data-sort-size="220B total (155.5B backbone, 63.5B Engram, plus vision encoder and drafter), 11.3B active per text token (5.1% of total, 7.3% of backbone)" data-sort-aai-v5_1="22.3" data-sort-aai-v5="24.3" data-sort-aai-v4="N/A" data-company="Tencent" data-decoder-type="Sparse MoE" data-search-text="tencent hy4-flash 220b-a12b tencent hy4-flash (220b-a12b) tencent hy4-flash combines a 155.5b backbone with 63.5b parameters in engram tables. four layers look up learned vectors for pairs and triples of consecutive tokens. sparse moe gated mla with 512-token sliding windows and indexpool, a variant of deepseek sparse attention 220b total (155.5b backbone, 63.5b engram, plus vision encoder and drafter), 11.3b active per text token (5.1% of total, 7.3% of backbone) each latentmoe layer routes a 1,536-dimensional projection to 16 of 512 experts. a shared expert processes the full 3,072-dimensional input.">Tencent Hy4-flash (220B-A12B)</a> <a href="/llm-architecture-gallery/models/tencent-hy4-preview-770b-a49b/" class="llm-architecture-overview__jump-link" data-sort-key="tencent-hy4-preview-770b-a49b" data-sort-label="Tencent Hy4-preview (770B-A49B)" data-sort-date="2026-08-28" data-sort-size="770B backbone, 49B active (6.4% active); plus 10B MTP" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="N/A" data-company="Tencent" data-decoder-type="Sparse MoE" data-search-text="tencent hy4-preview 770b-a49b tencent hy4-preview (770b-a49b) tencent tencent&#39;s 770b sparse moe combines gated deepseek sparse attention, cross-layer index reuse, and four-stream identity hyper-connections. sparse moe gated mla with deepseek sparse attention and indexcache 770b backbone, 49b active (6.4% active); plus 10b mtp uses 256 routed experts with 8 routed plus 1 shared expert active per token, a top-2,048 dsa indexer, cross-layer index reuse, and four ihc residual streams.">Tencent Hy4-preview (770B-A49B)</a> <a href="/llm-architecture-gallery/models/tencent-hy4-1-flash-220b-a12b/" class="llm-architecture-overview__jump-link" data-sort-key="tencent-hy4-1-flash-220b-a12b" data-sort-label="Tencent Hy4.1-flash (220B-A12B)" data-sort-date="2026-12-24" data-sort-size="220B total (155.5B backbone, 63.5B Engram, plus vision encoder and drafter), 11.3B active per text token (5.1% of total, 7.3% of backbone)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="N/A" data-company="Tencent" data-decoder-type="Sparse MoE" data-search-text="tencent hy4.1-flash 220b-a12b tencent hy4.1-flash (220b-a12b) tencent hy4.1 flash uses the same 42-layer text decoder and vision encoder as hy4-flash. for speculative decoding, tencent replaced dfly2 with dfly2.1. sparse moe gated mla with 512-token sliding windows and indexpool, a variant of deepseek sparse attention 220b total (155.5b backbone, 63.5b engram, plus vision encoder and drafter), 11.3b active per text token (5.1% of total, 7.3% of backbone) the first layer has a dense feedforward network. in each of the next 41 layers, the router selects 16 of 512 experts per token. the routed experts work on a 1,536-dimensional projection, while the shared expert receives the full 3,072-dimensional input.">Tencent Hy4.1-flash (220B-A12B)</a> <a href="/llm-architecture-gallery/models/tiny-aya-3-35b/" class="llm-architecture-overview__jump-link" data-sort-key="tiny-aya-3-35b" data-sort-label="Tiny Aya (3.35B)" data-sort-date="2026-02-13" data-sort-size="3.35B parameters" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="4.8" data-company="Cohere" data-decoder-type="Dense" data-search-text="tiny aya 3.35b tiny aya (3.35b) cohere compact multilingual model from cohere with a rare parallel transformer block. dense gqa with 3:1 sliding-window attention 3.35b parameters runs attention and the mlp in parallel while mixing rope with nope.">Tiny Aya (3.35B)</a> <a href="/llm-architecture-gallery/models/vibethinker-3b/" class="llm-architecture-overview__jump-link" data-sort-key="vibethinker-3b" data-sort-label="VibeThinker-3B (3B)" data-sort-date="2026-06-15" data-sort-size="3B parameters" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="N/A" data-company="Weibo" data-decoder-type="Dense" data-search-text="vibethinker-3b vibethinker-3b (3b) weibo qwen2.5-coder-based dense reasoner whose gains mainly come from verifier-driven post-training rather than a new block design. dense 8:1 gqa with rope 3b parameters standard qwen2.5-coder-style dense stack strengthened by curriculum sft, mgpo rl, long2short rl, offline self-distillation, and instruct rl.">VibeThinker-3B (3B)</a> <a href="/llm-architecture-gallery/models/xiaomi-mimo-v2-flash-309b/" id="card-xiaomi-mimo-v2-flash-309b" class="llm-architecture-overview__jump-link" data-sort-key="xiaomi-mimo-v2-flash-309b" data-sort-label="Xiaomi MiMo-V2-Flash (309B)" data-sort-date="2025-12-16" data-sort-size="309B total, 15B active (4.9% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="16.0" data-company="Xiaomi" data-decoder-type="Sparse MoE" data-search-text="xiaomi mimo-v2-flash 309b xiaomi mimo-v2-flash (309b) xiaomi large moe model that pushes sliding-window attention harder than most contemporaries. sparse moe gqa with 8 sliding-window and 4 global kv heads. keys have 192 dimensions and values have 128. 309b total, 15b active (4.9% active) uses an unusually small 128-token local window plus multi-token prediction."><span id="section-18" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span> Xiaomi MiMo-V2-Flash (309B)</a> <a href="/llm-architecture-gallery/models/xiaomi-mimo-v2-5-310b/" class="llm-architecture-overview__jump-link" data-sort-key="xiaomi-mimo-v2-5-310b" data-sort-label="Xiaomi MiMo-V2.5 (310B)" data-sort-date="2026-04-22" data-sort-size="310B total, 15B active (4.8% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="21.8" data-company="Xiaomi" data-decoder-type="Sparse omnimodal MoE" data-search-text="xiaomi mimo-v2.5 310b xiaomi mimo-v2.5 (310b) xiaomi omnimodal sparse moe model that extends the mimo-v2-flash backbone with vision and audio encoders. sparse omnimodal moe gqa with 8 sliding-window and 4 global kv heads. keys have 192 dimensions and values have 128. 310b total, 15b active (4.8% active) adds native image, video, and audio encoders to the mimo-v2-flash-style sparse moe backbone with mtp support.">Xiaomi MiMo-V2.5 (310B)</a> <a href="/llm-architecture-gallery/models/xiaomi-mimo-v2-5-pro-1-02t/" class="llm-architecture-overview__jump-link" data-sort-key="xiaomi-mimo-v2-5-pro-1-02t" data-sort-label="Xiaomi MiMo-V2.5-Pro (1.02T)" data-sort-date="2026-04-22" data-sort-size="1.02T total, 42B active (4.1% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="26.0" data-company="Xiaomi" data-decoder-type="Sparse MoE" data-search-text="xiaomi mimo-v2.5-pro 1.02t xiaomi mimo-v2.5-pro (1.02t) xiaomi trillion-parameter sparse moe model for long-horizon agentic and software-engineering tasks. sparse moe gqa with 6:1 sliding-window/global attention 1.02t total, 42b active (4.1% active) scales the mimo-v2.5 pro stack to 70 layers, 384 routed experts, top-8 routing, and a 1m-token context window. three mtp modules with dense feed-forward networks draft tokens for the main decoder.">Xiaomi MiMo-V2.5-Pro (1.02T)</a> <a href="/llm-architecture-gallery/models/xiaomi-mimo-v2-6-flash-rl-309b/" class="llm-architecture-overview__jump-link" data-sort-key="xiaomi-mimo-v2-6-flash-rl-309b" data-sort-label="Xiaomi MiMo-V2.6-Flash-RL (309B)" data-sort-date="2026-09-21" data-sort-size="309B total, 15B active (4.9% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="26.8" data-sort-aai-v4="37.9" data-company="Xiaomi" data-decoder-type="Sparse omnimodal MoE" data-search-text="xiaomi mimo-v2.6-flash-rl 309b xiaomi mimo-v2.6-flash-rl (309b) xiaomi omnimodal sparse moe model with the mimo-v2.5 text backbone and mixed-domain reinforcement learning. the release includes three native mtp layers and a separate five-layer dflash drafter. sparse omnimodal moe gqa with sliding-window/global attention 309b total, 15b active (4.9% active) uses 256 routed experts with top-8 routing, one dense prefix layer, no shared experts, and a 128-token sliding window.">Xiaomi MiMo-V2.6-Flash-RL (309B)</a> <a href="/llm-architecture-gallery/models/xiaomi-mimo-v2-6-pro-rl-1-02t/" class="llm-architecture-overview__jump-link" data-sort-key="xiaomi-mimo-v2-6-pro-rl-1-02t" data-sort-label="Xiaomi MiMo-V2.6-Pro-RL (1.02T)" data-sort-date="2026-09-21" data-sort-size="1.02T total, 42B active (4.1% active)" data-sort-aai-v5_1="27.4" data-sort-aai-v5="29.9" data-sort-aai-v4="46.3" data-company="Xiaomi" data-decoder-type="Sparse omnimodal MoE" data-search-text="xiaomi mimo-v2.6-pro-rl 1.02t xiaomi mimo-v2.6-pro-rl (1.02t) xiaomi omnimodal sparse moe model with the mimo-v2.5-pro text backbone and mixed-domain reinforcement learning. the release includes three native mtp layers and a separate five-layer dflash drafter. sparse omnimodal moe gqa with 6:1 sliding-window/global attention 1.02t total, 42b active (4.1% active) uses 384 routed experts with top-8 routing, one dense prefix layer, no shared experts, and a 128-token sliding window.">Xiaomi MiMo-V2.6-Pro-RL (1.02T)</a> <a href="/llm-architecture-gallery/models/xlstm-7b/" id="card-xlstm-7b" class="llm-architecture-overview__jump-link" data-sort-key="xlstm-7b" data-sort-label="xLSTM (7B)" data-sort-date="2025-03-17" data-sort-size="7B parameters" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="N/A" data-company="NXAI" data-decoder-type="Recurrent" data-search-text="xlstm 7b xlstm (7b) nxai recurrent 7b language model that replaces self-attention with xlstm blocks built around matrix memory. recurrent no self-attention; mlstm recurrent layers with matrix memory 7b parameters stateful recurrent architecture aimed at fast long-context inference without an explicit context window."><span id="section-34" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span> xLSTM (7B)</a> <a href="/llm-architecture-gallery/models/zaya1-8b/" class="llm-architecture-overview__jump-link" data-sort-key="zaya1-8b" data-sort-label="ZAYA1-8B (8.4B)" data-sort-date="2026-05-06" data-sort-size="8.4B total, 760M active/token (9% active)" data-sort-aai-v5_1="N/A" data-sort-aai-v5="N/A" data-sort-aai-v4="N/A" data-company="Zyphra" data-decoder-type="Sparse MoE" data-search-text="zaya1-8b zaya1-8b (8.4b) zyphra zyphra&#39;s compact reasoning moe pairs cca/gqa attention updates with top-1 routed expert ffn updates to keep fewer than 1b parameters active per token. sparse moe cca with 4:1 gqa, rope, and q/k l2 norm 8.4b total, 760m active/token (9% active) key detail is cca/gqa attention, which performs attention in a compressed latent space while keeping a 4:1 gqa layout. sidenote: the config lists 80 alternating layer entries, equivalent to 40 cca/gqa attention updates paired with 40 top-1 moe ffn updates.">ZAYA1-8B (8.4B)</a>

Load 39 older models<span class="llm-architecture-overview__qualifier"> (before 2026)</span>

<span role="status" gallery-load-status=""></span>

Open any model’s fact sheet from the alphabetical list above.

</div>

<div class="llm-architecture-overview__sections">

No models match these filters.

<div id="architecture-cards" class="llm-architecture-overview__grid llm-architecture-overview__grid--article" archive-url="/llm-architecture-gallery/earlier-cards.json?v=20261226-3">

<span id="section-133" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Ling 3.3 Flash (560B) <a href="#card-ling-3-3-flash" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Ling 3.3 Flash (560B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by InclusionAI <span class="llm-architecture-overview__country-flag" role="img" aria-label="China" title="China">🇨🇳</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/ling-3-3-flash.webp" loading="eager" fetchpriority="high" decoding="async" width="960" height="938" alt="Figure 1: Ling 3.3 Flash" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Ling-3.3-flash accepts text, images, and video. The figure shows the text decoder, where every eighth layer uses compressed sparse attention (CSA).

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/ling-3-3-flash/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Ling 3.3 Flash">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=ling-3-3-flash" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Ling 3.3 Flash">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/inclusionAI/Ling-3.3-flash/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="inclusionAI/Ling-3.3-flash">config.json</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
10.6875 KiB (MLA latents, rotary keys, and pooled indexer keys) · Very low

Key detail  
What gets compressed here? The indexer uses one key per four tokens to select up to 512 blocks. MLA still attends to the individual tokens in the selected blocks, plus the tokens seen so far in the current block.

Implementation note  
The first 4 layers use dense feedforward networks. In each of the remaining 68 layers, the router selects 8 of 512 experts per token. One additional shared expert processes every token. <span class="llm-architecture-overview__fact-sources"> <a href="https://huggingface.co/inclusionAI/Ling-3.3-flash/blob/main/modeling_bailing_moe_v3_3.py#L1559" target="_blank" rel="noopener noreferrer">Ling 3.3 Flash decoder</a> </span>

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/hybrid-attention/" class="llm-architecture-overview__concept-link">Hybrid Attention</a> <a href="/llm-architecture-gallery/mla/" class="llm-architecture-overview__concept-link">MLA</a> <a href="/llm-architecture-gallery/gated-attention/" class="llm-architecture-overview__concept-link">Gated Attention</a> <a href="/llm-architecture-gallery/shortconv/" class="llm-architecture-overview__concept-link">ShortConv</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a>

</div>

</div>

</div>

</div>

<span id="section-132" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Tencent Hy4.1-flash (220B-A12B) <a href="#card-tencent-hy4-1-flash-220b-a12b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Tencent Hy4.1-flash (220B-A12B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Tencent <span class="llm-architecture-overview__country-flag" role="img" aria-label="China" title="China">🇨🇳</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/tencent-hy4-1-flash-220b-a12b.webp" loading="lazy" decoding="async" width="960" height="693" alt="Figure 1: Tencent Hy4.1-flash 220B-A12B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Hy4.1 Flash uses the same 42-layer text decoder and vision encoder as Hy4-flash. For speculative decoding, Tencent replaced DFly2 with DFly2.1.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/tencent-hy4-1-flash-220b-a12b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Tencent Hy4.1-flash 220B-A12B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=tencent-hy4-1-flash-220b-a12b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Tencent Hy4.1-flash 220B-A12B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/tencent/Hy4.1-flash/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="tencent/Hy4.1-flash">config.json</a> <a href="https://huggingface.co/tencent/Hy4.1-flash/blob/main/LICENSE" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
14.25 KiB (growing global cache only) · Very low

Key detail  
The first layer has a dense feedforward network. In each of the next 41 layers, the router selects 16 of 512 experts per token. The routed experts work on a 1,536-dimensional projection, while the shared expert receives the full 3,072-dimensional input.

Implementation note  
Tencent increased the draft block size from 6 to 8. The five layers of DFly2.1 reuse the KV cache and sparse attention indices from layers 26, 30, 34, 38, and 42 of the text decoder. <span class="llm-architecture-overview__fact-sources"> <a href="https://huggingface.co/tencent/Hy4.1-flash#dfly21-for-speculative-decoding" target="_blank" rel="noopener noreferrer">DFly2.1 for speculative decoding</a> </span>

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/latent-moe/" class="llm-architecture-overview__concept-link">LatentMoE</a> <a href="/llm-architecture-gallery/mla/" class="llm-architecture-overview__concept-link">MLA</a> <a href="/llm-architecture-gallery/swa/" class="llm-architecture-overview__concept-link">SWA</a> <a href="/llm-architecture-gallery/deepseek-sparse-attention/" class="llm-architecture-overview__concept-link">DSA</a> <a href="/llm-architecture-gallery/indexshare/" class="llm-architecture-overview__concept-link">IndexShare</a> <a href="/llm-architecture-gallery/gated-attention/" class="llm-architecture-overview__concept-link">Gated Attention</a>

</div>

</div>

</div>

</div>

<span id="section-131" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### GLM-5.4 (744B) <a href="#card-glm-5-4" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: GLM-5.4 (744B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Z.ai <span class="llm-architecture-overview__country-flag" role="img" aria-label="China" title="China">🇨🇳</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/glm-5-4.webp" loading="lazy" decoding="async" width="960" height="729" alt="Figure 1: GLM-5.4" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

GLM-5.4 runs decoder layers 27–54 twice. The 26 layers before the loop and the 24 after it run once, giving 106 layer applications per token from 78 distinct layers.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/glm-5-4/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for GLM-5.4">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=glm-5-4" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for GLM-5.4">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/zai-org/GLM-5.4/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="zai-org/GLM-5.4">config.json</a> <a href="https://huggingface.co/zai-org/GLM-5.4/blob/main/LICENSE" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a> <a href="https://z.ai/blog/glm-5.4" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
93 KiB (growing prefix only) · Moderate

Key detail  
On the second pass, each middle layer reuses its weights and the token positions selected on the first pass. Each pass has its own residual gate. The router can pick a different set of 8 out of 256 experts on each pass. One shared expert processes every token.

Implementation note  
Z.ai lists both GLM-5.2 and GLM-5.4 as 744B-A40B. Why does GLM-5.4 require more computation per token? The 28 layers in the loop run twice, even though we count their weights only once. <span class="llm-architecture-overview__fact-sources"> <a href="https://github.com/zai-org/GLM-5#download-model" target="_blank" rel="noopener noreferrer">Z.ai's GLM-5 model sizes</a> </span>

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/looped-depth-sharing/" class="llm-architecture-overview__concept-link">Looped Transformer</a> <a href="/llm-architecture-gallery/mla/" class="llm-architecture-overview__concept-link">MLA</a> <a href="/llm-architecture-gallery/deepseek-sparse-attention/" class="llm-architecture-overview__concept-link">DSA</a> <a href="/llm-architecture-gallery/indexshare/" class="llm-architecture-overview__concept-link">IndexShare</a> <a href="/llm-architecture-gallery/swa/" class="llm-architecture-overview__concept-link">SWA</a> <a href="/llm-architecture-gallery/gated-residuals/" class="llm-architecture-overview__concept-link">Gated Residuals</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a> <a href="/llm-architecture-gallery/mtp/" class="llm-architecture-overview__concept-link">MTP</a>

</div>

</div>

</div>

</div>

<span id="section-129" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Dory2.0 (4B) <a href="#card-dory2-0-4b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Dory2.0 (4B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by NVIDIA <span class="llm-architecture-overview__country-flag" role="img" aria-label="United States" title="United States">🇺🇸</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/dory-2-0-4b.webp" loading="lazy" decoding="async" width="960" height="799" alt="Figure 1: Dory2.0 4B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Dory2.0 has 52 layers, and you can run the middle 24 layers one to four times per request. With two passes, for example, a token goes through 14 + 24 + 24 + 14 = 76 layers.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/dory2-0-4b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Dory2.0 4B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=dory2-0-4b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Dory2.0 4B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/nvidia/NVIDIA-Nemotron-Labs-Dory2.0-4B-BF16/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="nvidia/NVIDIA-Nemotron-Labs-Dory2.0-4B-BF16">config.json</a> <a href="https://openmdw.ai/license/1-1/" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a> <a href="https://arxiv.org/abs/2610.12582" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
36 KiB (two passes, separate caches) · Low

Key detail  
Each pass adds back the output of the 14 input layers. Rank-256 adapters tell the model which pass it’s on and how many passes you requested.

Implementation note  
With a separate KV cache for each pass, the six attention layers use 24, 36, 48, or 60 KiB per token in bf16 for one, two, three, or four passes. Keeping only the last pass’s keys and values reduces this to 24 KiB in all four cases. <span class="llm-architecture-overview__fact-sources"> <a href="https://huggingface.co/nvidia/NVIDIA-Nemotron-Labs-Dory2.0-4B-BF16#reducing-the-kv-cache-memory-overhead" target="_blank" rel="noopener noreferrer">Dory 2.0 KV cache options</a> </span>

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/looped-depth-sharing/" class="llm-architecture-overview__concept-link">Looped Transformer</a> <a href="/llm-architecture-gallery/hybrid-attention/" class="llm-architecture-overview__concept-link">Hybrid Attention</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a>

</div>

</div>

</div>

</div>

<span id="section-130" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Sage-NCP-Preview (9B) <a href="#card-sage-ncp-preview-9b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Sage-NCP-Preview (9B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Shanghai AI Laboratory <span class="llm-architecture-overview__country-flag" role="img" aria-label="China" title="China">🇨🇳</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/sage-ncp-preview-9b.webp" loading="lazy" decoding="async" width="960" height="801" alt="Figure 1: Sage-NCP-Preview 9B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

InternLM's Sage-NCP-Preview-9B is a text-only LLM. In addition to the next token, it predicts a vector representing the next four tokens. The authors call this second task Next Concept Prediction (NCP).

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/sage-ncp-preview-9b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Sage-NCP-Preview 9B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=sage-ncp-preview-9b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Sage-NCP-Preview 9B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/internlm/Sage-NCP-Preview-9B-Base/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="internlm/Sage-NCP-Preview-9B-Base">config.json</a> <a href="https://huggingface.co/internlm/Sage-NCP-Preview-9B-Base/blob/main/LICENSE" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
5.625 KiB (compact MLA cache, averaged over four tokens) · Very low

Key detail  
The encoder averages the hidden states of tokens 1–4 into one vector. The predictor uses it to estimate the vector for tokens 5–8. This prediction guides the decoder as it generates tokens 5–8 one at a time.

Implementation note  
The predictor processes only 1,024 positions for a 4,096-token input. The encoder and decoder still process all 4,096 positions. The diagram omits the learned residual connections within and across the three stages. <span class="llm-architecture-overview__fact-sources"> <a href="https://huggingface.co/internlm/Sage-NCP-Preview-9B-Base/blob/main/modeling_sage_ncp.py#L1696" target="_blank" rel="noopener noreferrer">Sage-NCP model implementation</a> </span>

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/hybrid-attention/" class="llm-architecture-overview__concept-link">Hybrid Attention</a> <a href="/llm-architecture-gallery/mla/" class="llm-architecture-overview__concept-link">MLA</a> <a href="/llm-architecture-gallery/qk-norm/" class="llm-architecture-overview__concept-link">QK-Norm</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a> <a href="/llm-architecture-gallery/shortconv/" class="llm-architecture-overview__concept-link">ShortConv</a> <a href="/llms-from-scratch/ch04/11_silu/" class="llm-architecture-overview__concept-link">SiLU</a>

</div>

</div>

</div>

</div>

<span id="section-126" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### INTELLECT-4 (284B) <a href="#card-intellect-4" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: INTELLECT-4 (284B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Prime Intellect <span class="llm-architecture-overview__country-flag" role="img" aria-label="United States" title="United States">🇺🇸</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/intellect-4.webp" loading="lazy" decoding="async" width="960" height="772" alt="Figure 1: INTELLECT-4" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Prime Intellect post-trained DeepSeek-V4-Flash-Base as a recursive language model (RLM). In Prime Agent, it can write Python to call tools and delegate subtasks to other agents.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/intellect-4/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for INTELLECT-4">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=intellect-4" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for INTELLECT-4">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/PrimeIntellect/INTELLECT-4/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="PrimeIntellect/INTELLECT-4">config.json</a> <a href="https://huggingface.co/PrimeIntellect/INTELLECT-4/blob/main/LICENSE" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a> <a href="https://arxiv.org/abs/2612.35428" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
6.71875 KiB (growing global cache only) · Very low

Key detail  
Each subagent has its own context and can start subagents of its own. The recursion happens between model calls. Each forward pass still goes through the 43 decoder layers once.

Implementation note  
The config lists one multi-token prediction (MTP) layer, but the released checkpoint contains no MTP weights. <span class="llm-architecture-overview__fact-sources"> <a href="https://huggingface.co/PrimeIntellect/INTELLECT-4/blob/main/model.safetensors.index.json" target="_blank" rel="noopener noreferrer">INTELLECT-4 weight index</a> </span>

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/csa-hca/" class="llm-architecture-overview__concept-link">CSA/HCA</a> <a href="/llm-architecture-gallery/mhc/" class="llm-architecture-overview__concept-link">mHC</a> <a href="/llm-architecture-gallery/mla/" class="llm-architecture-overview__concept-link">MLA</a> <a href="/llm-architecture-gallery/deepseek-sparse-attention/" class="llm-architecture-overview__concept-link">DSA</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a>

</div>

</div>

</div>

</div>

<span id="section-127" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Muse Glimmer 1.5 (30B) <a href="#card-muse-glimmer-1-5-30b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Muse Glimmer 1.5 (30B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Meta <span class="llm-architecture-overview__country-flag" role="img" aria-label="United States" title="United States">🇺🇸</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/muse-glimmer-1-5-30b.webp" loading="lazy" decoding="async" width="883" height="960" alt="Figure 1: Muse Glimmer 1.5 30B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Meta kept the 52-layer text decoder architecture from Muse Glimmer 1.0 and increased the context window from 131,072 to 1,048,576 tokens. The new vision encoder also accepts video.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/muse-glimmer-1-5-30b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Muse Glimmer 1.5 30B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=muse-glimmer-1-5-30b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Muse Glimmer 1.5 30B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="meta-models/Muse-Glimmer-1.5-30B">config.json</a> <a href="https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B/blob/main/LICENSE" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a> <a href="https://research.meta.ai/static/muse-glimmer-1-5-evaluation-methodology" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
52 KiB · Low

Key detail  
Each group of 4 layers starts with 3 layers that use RoPE and a 2,048-token sliding window. The 4th layer attends to the full sequence without positional embeddings.

Implementation note  
The 52 KiB per token includes all 52 layers. Once the sliding windows fill up, only the 13 global layers need more space. With a rolling cache, each additional token then adds 13 KiB in BF16. <span class="llm-architecture-overview__fact-sources"> <a href="https://dev.meta.ai/docs/muse-glimmer#architecture" target="_blank" rel="noopener noreferrer">Meta's architecture overview</a> </span>

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/qk-norm/" class="llm-architecture-overview__concept-link">QK-Norm</a> <a href="/llm-architecture-gallery/swa/" class="llm-architecture-overview__concept-link">SWA</a> <a href="/llm-architecture-gallery/gated-attention/" class="llm-architecture-overview__concept-link">Gated Attention</a> <a href="/llm-architecture-gallery/nope/" class="llm-architecture-overview__concept-link">NoPE</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a> <a href="/llms-from-scratch/ch04/11_silu/" class="llm-architecture-overview__concept-link">SiLU</a>

</div>

</div>

</div>

</div>

<span id="section-128" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Nemotron Cascade 3 (30B-A3B) <a href="#card-nemotron-cascade-3-30b-a3b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Nemotron Cascade 3 (30B-A3B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by NVIDIA <span class="llm-architecture-overview__country-flag" role="img" aria-label="United States" title="United States">🇺🇸</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/nemotron-cascade-3-30b-a3b.webp" loading="lazy" decoding="async" width="960" height="846" alt="Figure 1: Nemotron Cascade 3 30B-A3B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

NVIDIA post-trained Nemotron 3 Nano Base for agentic coding. Cascade 3 keeps the same 52 layers. Only 6 use attention, each with 32 query heads and 2 KV heads.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/nemotron-cascade-3-30b-a3b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Nemotron Cascade 3 30B-A3B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=nemotron-cascade-3-30b-a3b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Nemotron Cascade 3 30B-A3B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/nvidia/Nemotron-Labs-Cascade-3-30B-A3B/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="nvidia/Nemotron-Labs-Cascade-3-30B-A3B">config.json</a> <a href="https://openmdw.ai/license/1-1/" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
6 KiB · Very low

Key detail  
In each MoE layer, the router selects 6 of 128 experts per token. A shared expert processes every token and has twice the intermediate width of a routed expert (3,712 vs. 1,856). Both use squared ReLU.

Implementation note  
The 30B-A3B name rounds both parameter counts. The checkpoint contains 31.58B parameters. For this architecture, NVIDIA reports 3.2B active parameters per token, or 3.6B including embeddings. <span class="llm-architecture-overview__fact-sources"> <a href="https://research.nvidia.com/labs/nemotron/files/NVIDIA-Nemotron-3-Nano-Technical-Report.pdf#page=3" target="_blank" rel="noopener noreferrer">Nemotron 3 Nano architecture, section 2.1</a> </span>

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/nope/" class="llm-architecture-overview__concept-link">NoPE</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="/llm-architecture-gallery/hybrid-attention/" class="llm-architecture-overview__concept-link">Hybrid Attention</a>

</div>

</div>

</div>

</div>

<span id="section-124" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Mistral 5 Flash Preview (422B-A24B) <a href="#card-mistral-5-flash-preview-422b-a24b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Mistral 5 Flash Preview (422B-A24B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Mistral AI <span class="llm-architecture-overview__country-flag" role="img" aria-label="France" title="France">🇫🇷</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/mistral-5-flash-preview-422b-a24b.webp" loading="lazy" decoding="async" width="960" height="781" alt="Figure 1: Mistral 5 Flash Preview 422B-A24B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Mistral 5 Flash is a vision-language model. Its text decoder combines 40 Gated DeltaProduct layers with 12 sparse multi-query attention layers.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/mistral-5-flash-preview-422b-a24b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Mistral 5 Flash Preview 422B-A24B">Fact sheet</a> <a href="https://sebastianraschka.com/blog/2026/mistral-5-architecture-notes.html#mistral-5-flash" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">View in article</a> <a href="/llm-architecture-gallery/memory-calculator/?model=mistral-5-flash-preview-422b-a24b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Mistral 5 Flash Preview 422B-A24B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/mistralai/NemoChonk-Flash-422B-A24B-Preview/blob/main/params.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="mistralai/NemoChonk-Flash-422B-A24B-Preview">params.json</a> <a href="https://huggingface.co/mistralai/NemoChonk-Flash-422B-A24B-Preview/blob/main/LICENSE.md" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
15 KiB (includes indexer keys) · Very low

Key detail  
The router selects 10 of 512 experts before the attention layer runs. These experts can run in parallel with attention. The shared expert uses the attention output.

Implementation note  
The router reads all 5,632 input dimensions. The routed experts work in 1,536 dimensions. The model applies RMSNorm to their weighted sum before projecting it back to 5,632 dimensions. <span class="llm-architecture-overview__fact-sources"> <a href="https://github.com/mistral/Mistral5-NemoChonk-Preview/blob/16916ca8d880553d3fa46e40715654c1b6d2f2c3/vllm/models/mistral/mistral_large5/nvidia/moe.py" target="_blank" rel="noopener noreferrer">Mistral 5 MoE implementation</a> </span>

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/hybrid-attention/" class="llm-architecture-overview__concept-link">Hybrid Attention</a> <a href="/llm-architecture-gallery/deepseek-sparse-attention/" class="llm-architecture-overview__concept-link">DSA</a> <a href="/llm-architecture-gallery/latent-moe/" class="llm-architecture-overview__concept-link">LatentMoE</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="/llm-architecture-gallery/nope/" class="llm-architecture-overview__concept-link">NoPE</a> <a href="/llm-architecture-gallery/mtp/" class="llm-architecture-overview__concept-link">MTP</a>

</div>

</div>

</div>

</div>

<span id="section-125" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Mistral 5 Nano Preview (95B-A7B) <a href="#card-mistral-5-nano-preview-95b-a7b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Mistral 5 Nano Preview (95B-A7B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Mistral AI <span class="llm-architecture-overview__country-flag" role="img" aria-label="France" title="France">🇫🇷</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/mistral-5-nano-preview-95b-a7b.webp" loading="lazy" decoding="async" width="960" height="785" alt="Figure 2: Mistral 5 Nano Preview 95B-A7B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Mistral 5 Nano is a vision-language model. Its text decoder combines 32 Gated DeltaProduct layers with 8 sparse multi-query attention layers.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/mistral-5-nano-preview-95b-a7b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Mistral 5 Nano Preview 95B-A7B">Fact sheet</a> <a href="https://sebastianraschka.com/blog/2026/mistral-5-architecture-notes.html#mistral-5-nano" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">View in article</a> <a href="/llm-architecture-gallery/memory-calculator/?model=mistral-5-nano-preview-95b-a7b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Mistral 5 Nano Preview 95B-A7B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/mistralai/NemoChonk-Nano-95B-A7B-Preview/blob/main/params.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="mistralai/NemoChonk-Nano-95B-A7B-Preview">params.json</a> <a href="https://huggingface.co/mistralai/NemoChonk-Nano-95B-A7B-Preview/blob/main/LICENSE.md" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
10 KiB (includes indexer keys) · Very low

Key detail  
The router selects 10 of 512 experts before the attention layer runs. These experts can run in parallel with attention. The shared expert uses the attention output.

Implementation note  
The router reads all 3,072 input dimensions. The routed experts work in 768 dimensions. The model applies RMSNorm to their weighted sum before projecting it back to 3,072 dimensions. <span class="llm-architecture-overview__fact-sources"> <a href="https://github.com/mistral/Mistral5-NemoChonk-Preview/blob/16916ca8d880553d3fa46e40715654c1b6d2f2c3/vllm/models/mistral/mistral_large5/nvidia/moe.py" target="_blank" rel="noopener noreferrer">Mistral 5 MoE implementation</a> </span>

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/hybrid-attention/" class="llm-architecture-overview__concept-link">Hybrid Attention</a> <a href="/llm-architecture-gallery/deepseek-sparse-attention/" class="llm-architecture-overview__concept-link">DSA</a> <a href="/llm-architecture-gallery/latent-moe/" class="llm-architecture-overview__concept-link">LatentMoE</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="/llm-architecture-gallery/nope/" class="llm-architecture-overview__concept-link">NoPE</a> <a href="/llm-architecture-gallery/mtp/" class="llm-architecture-overview__concept-link">MTP</a>

</div>

</div>

</div>

</div>

<span id="section-123" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### DeepSeek-V4.1-Flash-1214 (552B) <a href="#card-deepseek-v4-1-flash-1214" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: DeepSeek-V4.1-Flash-1214 (552B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by DeepSeek <span class="llm-architecture-overview__country-flag" role="img" aria-label="China" title="China">🇨🇳</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/deepseek-v4-1-flash-1214.webp" loading="lazy" decoding="async" width="960" height="683" alt="Figure 1: DeepSeek-V4.1-Flash-1214" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

The December 14 checkpoint uses a 20-layer causal encoder and a 20-layer decoder with CSA2 cache sharing and Engram memory. The figure shows the text backbone.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/deepseek-v4-1-flash-1214/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for DeepSeek-V4.1-Flash-1214">Fact sheet</a> <a href="https://sebastianraschka.com/blog/2026/kimi-k3-1-pro-vs-deepseek-v4-1-flash.html#deepseek-v4-1-flash-1214" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">View in article</a> <a href="/llm-architecture-gallery/memory-calculator/?model=deepseek-v4-1-flash-1214" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for DeepSeek-V4.1-Flash-1214">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1214/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="deepseek-ai/DeepSeek-V4.1-Flash-1214">config.json</a> <a href="https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1214/blob/main/LICENSE" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a> <a href="https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash/blob/main/DeepSeek_V41_Tech_Report.pdf" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
3.125 KiB (growing global cache only) · Very low

Key detail  
Decoder global KV comes from final encoder states. Single-Pass mHC mixes four residual streams around each attention and MoE sublayer. The three draft layers implement DSpark.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/mhc/" class="llm-architecture-overview__concept-link">mHC</a> <a href="/llm-architecture-gallery/kv-sharing/" class="llm-architecture-overview__concept-link">KV Sharing</a> <a href="/llm-architecture-gallery/swa/" class="llm-architecture-overview__concept-link">SWA</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a> <a href="/llms-from-scratch/ch04/11_silu/" class="llm-architecture-overview__concept-link">SiLU</a>

</div>

</div>

</div>

</div>

<span id="section-121" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### MiniMax M4 (2.74T-A66B) <a href="#card-minimax-m4-2-74t-a66b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: MiniMax M4 (2.74T-A66B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by MiniMax <span class="llm-architecture-overview__country-flag" role="img" aria-label="China" title="China">🇨🇳</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/minimax-m4.webp" loading="lazy" decoding="async" width="960" height="829" alt="Figure 1: MiniMax M4 2.74T-A66B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

MiniMax M4 uses MiniMax Sparse Attention 2 in all 68 layers and activates 66B of its 2.74T parameters per token. The diagram shows the text decoder.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/minimax-m4-2-74t-a66b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for MiniMax M4 2.74T-A66B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=minimax-m4-2-74t-a66b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for MiniMax M4 2.74T-A66B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://github.com/MiniMax-AI/MiniMax-M4/blob/main/docs/MiniMax_M4_Technical_Report.pdf" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
38.25 KiB · Low

Key detail  
The MSA2 indexer pools four keys into one and selects 128 blocks of 16 tokens per query. In the 64 MoE layers, each text token uses four of 384 routed experts and one shared expert.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/qk-norm/" class="llm-architecture-overview__concept-link">QK-Norm</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a> <a href="/llms-from-scratch/ch04/11_silu/" class="llm-architecture-overview__concept-link">SiLU</a>

</div>

</div>

</div>

</div>

<span id="section-122" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Qwen4 (35B-A3B) <a href="#card-qwen4-35b-a3b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Qwen4 (35B-A3B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Alibaba Cloud <span class="llm-architecture-overview__country-flag" role="img" aria-label="China" title="China">🇨🇳</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/qwen4-35b-a3b.webp" loading="lazy" decoding="async" width="960" height="765" alt="Figure 1: Qwen4 35B-A3B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Qwen4 is a vision-language MoE. Its text decoder repeats three Gated DeltaNet layers followed by one Qwen Sparse Attention layer ten times. Each layer uses 8 of 256 routed experts and one shared expert per token.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/qwen4-35b-a3b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Qwen4 35B-A3B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=qwen4-35b-a3b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Qwen4 35B-A3B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/Qwen/Qwen4-35B-A3B/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="Qwen/Qwen4-35B-A3B">config.json</a> <a href="https://huggingface.co/Qwen/Qwen4-35B-A3B/blob/main/LICENSE" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
20.625 KiB (main keys and values plus pooled indexer keys) · Very low

Key detail  
Each gated residual read applies RMSNorm to the four residual branches before mixing them. At layer 2, bigram and trigram embeddings add information about nearby tokens.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/hybrid-attention/" class="llm-architecture-overview__concept-link">Hybrid Attention</a> <a href="/llm-architecture-gallery/qwen-sparse-attention/" class="llm-architecture-overview__concept-link">Qwen Sparse Attention</a> <a href="/llm-architecture-gallery/gated-residuals/" class="llm-architecture-overview__concept-link">Gated Residuals</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/gated-attention/" class="llm-architecture-overview__concept-link">Gated Attention</a> <a href="/llm-architecture-gallery/per-layer-embeddings/" class="llm-architecture-overview__concept-link">PLE</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="/llm-architecture-gallery/qk-norm/" class="llm-architecture-overview__concept-link">QK-Norm</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a> <a href="/llms-from-scratch/ch04/11_silu/" class="llm-architecture-overview__concept-link">SiLU</a> <a href="/llm-architecture-gallery/mtp/" class="llm-architecture-overview__concept-link">MTP</a>

</div>

</div>

</div>

</div>

<span id="section-120" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### OpenEuroLLM Prelude (9B) <a href="#card-openeurollm-prelude-9b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: OpenEuroLLM Prelude (9B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by OpenEuroLLM <span class="llm-architecture-overview__country-flag" role="img" aria-label="Czech Republic" title="Czech Republic">🇨🇿</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/openeurollm-prelude-9b.webp" loading="lazy" decoding="async" width="921" height="960" alt="Figure 1: OpenEuroLLM Prelude 9B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Prelude is OpenEuroLLM’s first official base model. Its 36-layer dense decoder follows the Qwen3 architecture with grouped-query attention, QK-Norm, and SwiGLU.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/openeurollm-prelude-9b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for OpenEuroLLM Prelude 9B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=openeurollm-prelude-9b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for OpenEuroLLM Prelude 9B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/openeurollm/prelude-base/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="openeurollm/prelude-base">config.json</a> <a href="https://www.apache.org/licenses/LICENSE-2.0" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a> <a href="https://openeurollm.eu/blog/prelude-announcement" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
144 KiB · Moderate

Key detail  
Prelude pairs a 262,145-token vocabulary and untied embeddings with a 4,096-wide decoder and a 12,288-wide SwiGLU intermediate layer.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/qk-norm/" class="llm-architecture-overview__concept-link">QK-Norm</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a> <a href="/llms-from-scratch/ch04/11_silu/" class="llm-architecture-overview__concept-link">SiLU</a>

</div>

</div>

</div>

</div>

<span id="section-118" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Amazon Ergo (1.1T-A55B) <a href="#card-amazon-ergo-1-1t-a55b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Amazon Ergo (1.1T-A55B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Amazon <span class="llm-architecture-overview__country-flag" role="img" aria-label="United States" title="United States">🇺🇸</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/amazon-ergo-1-1t-a55b.webp" loading="lazy" decoding="async" width="960" height="781" alt="Figure 1: Amazon Ergo 1.1T-A55B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Amazon Ergo pairs three 512-token sliding-window attention layers with one global layer. The first of its 64 decoder blocks uses a dense feed-forward network. Each of the other 63 activates eight routed experts and one shared expert per token.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/amazon-ergo-1-1t-a55b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Amazon Ergo 1.1T-A55B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=amazon-ergo-1-1t-a55b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Amazon Ergo 1.1T-A55B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/Amazon-FMR/Ergo/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="Amazon-FMR/Ergo">config.json</a> <a href="https://huggingface.co/Amazon-FMR/Ergo/blob/main/LICENSE.md" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a> <a href="https://www.aboutamazon.com/amazon-ergo" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
256 KiB · High

Key detail  
The sigmoid router reads all 8,192 input dimensions and selects 8 of 256 routed experts. Each expert applies ReLU² and RMSNorm. The model adds the shared expert’s output to the weighted sum of routed outputs.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/swa/" class="llm-architecture-overview__concept-link">SWA</a> <a href="/llm-architecture-gallery/qk-norm/" class="llm-architecture-overview__concept-link">QK-Norm</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a> <a href="/llm-architecture-gallery/nope/" class="llm-architecture-overview__concept-link">NoPE</a>

</div>

</div>

</div>

</div>

<span id="section-119" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### DR-Tulu2 (4B) <a href="#card-dr-tulu2-4b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: DR-Tulu2 (4B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Ai2 <span class="llm-architecture-overview__country-flag" role="img" aria-label="United States" title="United States">🇺🇸</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/dr-tulu2-4b.webp" loading="lazy" decoding="async" width="960" height="858" alt="Figure 1: DR-Tulu2 4B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Ai2 trained Qwen3.5-4B to search and read sources over multiple turns. The diagram shows its 32-layer language decoder, which uses a dense SwiGLU feed-forward network with an intermediate width of 9,216 in every layer.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/dr-tulu2-4b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for DR-Tulu2 4B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=dr-tulu2-4b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for DR-Tulu2 4B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/allenai/DR-Tulu2-4B/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="allenai/DR-Tulu2-4B">config.json</a> <a href="https://www.apache.org/licenses/LICENSE-2.0" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a> <a href="https://allenai.org/papers/dr-tulu2" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
32 KiB · Low

Key detail  
Every fourth layer uses full attention with RoPE on 64 of each head’s 256 dimensions. The three intervening Gated DeltaNet layers keep a fixed-size recurrent state. Ai2's checkpoint omits the MTP head listed in its config.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/hybrid-attention/" class="llm-architecture-overview__concept-link">Hybrid Attention</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/gated-attention/" class="llm-architecture-overview__concept-link">Gated Attention</a> <a href="/llm-architecture-gallery/qk-norm/" class="llm-architecture-overview__concept-link">QK-Norm</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a> <a href="/llm-architecture-gallery/shortconv/" class="llm-architecture-overview__concept-link">ShortConv</a> <a href="/llms-from-scratch/ch04/11_silu/" class="llm-architecture-overview__concept-link">SiLU</a>

</div>

</div>

</div>

</div>

<span id="section-117" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### InfiX-V1 (209B-A14B) <a href="#card-infix-v1-209b-a14b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: InfiX-V1 (209B-A14B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by InfiX <span class="llm-architecture-overview__country-flag" role="img" aria-label="Singapore" title="Singapore">🇸🇬</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/infix-v1.webp" loading="lazy" decoding="async" width="960" height="763" alt="Figure 1: InfiX-V1 209B-A14B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

InfiX-V1 has 42 decoder blocks. The first uses a dense feed-forward network. In each of the remaining 41, a token passes through one shared expert and 13 of 288 routed experts.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/infix-v1-209b-a14b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for InfiX-V1 209B-A14B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=infix-v1-209b-a14b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for InfiX-V1 209B-A14B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/InfiX-ai/InfiX-V1-base/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="InfiX-ai/InfiX-V1-base">config.json</a> <a href="https://huggingface.co/InfiX-ai/InfiX-V1-base/blob/main/LICENSE" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a> <a href="https://arxiv.org/abs/2611.41324" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
174 KiB · High

Key detail  
The sliding-window layers use eight KV heads with 192-dimensional keys. The full-attention layers use four KV heads with 128-dimensional keys. Both use 128-dimensional values.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/swa/" class="llm-architecture-overview__concept-link">SWA</a> <a href="/llm-architecture-gallery/qk-norm/" class="llm-architecture-overview__concept-link">QK-Norm</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="/llms-from-scratch/ch04/11_silu/" class="llm-architecture-overview__concept-link">SiLU</a>

</div>

</div>

</div>

</div>

<span id="section-116" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Olmicro (2.7B) <a href="#card-olmicro-2-7b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Olmicro (2.7B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Ai2 <span class="llm-architecture-overview__country-flag" role="img" aria-label="United States" title="United States">🇺🇸</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/olmicro-2-7b.webp" loading="lazy" decoding="async" width="960" height="830" alt="Figure 1: Olmicro 2.7B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Ai2's Olmicro base model repeats a block of four Gated DeltaNet layers followed by one full-attention layer. Each of its 30 layers has a dense SwiGLU feed-forward network.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/olmicro-2-7b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Olmicro 2.7B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=olmicro-2-7b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Olmicro 2.7B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/allenai/olmicro-2.7b-base/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="allenai/olmicro-2.7b-base">config.json</a> <a href="https://huggingface.co/allenai/olmicro-2.7b-base#license" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a> <a href="https://allenai.org/papers/olmicro" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
24 KiB · Very low

Key detail  
Olmicro uses no positional encoding, even during pretraining. In every layer, RMSNorm appears before and after both the token mixer and the feed-forward network.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/hybrid-attention/" class="llm-architecture-overview__concept-link">Hybrid Attention</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/gated-attention/" class="llm-architecture-overview__concept-link">Gated Attention</a> <a href="/llm-architecture-gallery/nope/" class="llm-architecture-overview__concept-link">NoPE</a> <a href="/llm-architecture-gallery/qk-norm/" class="llm-architecture-overview__concept-link">QK-Norm</a> <a href="/llm-architecture-gallery/shortconv/" class="llm-architecture-overview__concept-link">ShortConv</a> <a href="/llms-from-scratch/ch04/11_silu/" class="llm-architecture-overview__concept-link">SiLU</a>

</div>

</div>

</div>

</div>

<span id="section-115" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### GigaChat 4 (708B-A41B) <a href="#card-gigachat-4-708b-a41b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: GigaChat 4 (708B-A41B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Sber <span class="llm-architecture-overview__country-flag" role="img" aria-label="Russia" title="Russia">🇷🇺</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/gigachat-4-708b-a41b.webp" loading="lazy" decoding="async" width="960" height="804" alt="Figure 1: GigaChat 4 708B-A41B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

GigaChat 4 uses Gated DeltaNet in three of every four decoder layers. The fourth uses gated multi-head latent attention with a sparse indexer that selects up to 2,048 earlier tokens per query.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/gigachat-4-708b-a41b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for GigaChat 4 708B-A41B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=gigachat-4-708b-a41b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for GigaChat 4 708B-A41B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/ai-sage/GigaChat4-708B-A41B/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="ai-sage/GigaChat4-708B-A41B">config.json</a> <a href="https://huggingface.co/ai-sage/GigaChat4-708B-A41B/blob/main/LICENSE.txt" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a> <a href="https://giga.chat/blog/en/posts/gigachat-4-tech-report" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
22 KiB · Very low

Key detail  
The first three feed-forward layers are dense. Each of the remaining 61 layers activates 8 of 256 routed experts and one shared expert per token.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/hybrid-attention/" class="llm-architecture-overview__concept-link">Hybrid Attention</a> <a href="/llm-architecture-gallery/mla/" class="llm-architecture-overview__concept-link">MLA</a> <a href="/llm-architecture-gallery/deepseek-sparse-attention/" class="llm-architecture-overview__concept-link">DSA</a> <a href="/llm-architecture-gallery/gated-attention/" class="llm-architecture-overview__concept-link">Gated Attention</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="/llm-architecture-gallery/mtp/" class="llm-architecture-overview__concept-link">MTP</a>

</div>

</div>

</div>

</div>

<span id="section-113" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Inkling 2 Mini (26.4B) <a href="#card-inkling-2-mini" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Inkling 2 Mini (26.4B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Thinking Machines Lab <span class="llm-architecture-overview__country-flag" role="img" aria-label="United States" title="United States">🇺🇸</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/inkling-2-mini.webp" loading="lazy" decoding="async" width="960" height="893" alt="Figure 1: Inkling 2 Mini" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Inkling 2 Mini runs its middle 12 layers three times with shared weights. The first and last six layers each run once, giving 48 layer applications per token from 24 distinct layers.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/inkling-2-mini/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Inkling 2 Mini">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=inkling-2-mini" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Inkling 2 Mini">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/thinkingmachines/Inkling-2-Mini/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="thinkingmachines/Inkling-2-Mini">config.json</a> <a href="https://www.apache.org/licenses/LICENSE-2.0" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a> <a href="https://thinkingmachines.ai/model-card/inkling-2-mini/" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
192 KiB · High

Key detail  
All three passes start from the output of layers 1–6. Passes two and three also receive a gated message from the previous pass. Each MoE layer selects 8 of 128 experts per token.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/looped-depth-sharing/" class="llm-architecture-overview__concept-link">Looped Transformer</a> <a href="/llm-architecture-gallery/attention-residuals/" class="llm-architecture-overview__concept-link">Attention Residuals</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/swa/" class="llm-architecture-overview__concept-link">SWA</a> <a href="/llm-architecture-gallery/gated-attention/" class="llm-architecture-overview__concept-link">Gated Attention</a> <a href="/llm-architecture-gallery/shortconv/" class="llm-architecture-overview__concept-link">ShortConv</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a>

</div>

</div>

</div>

</div>

<span id="section-114" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Tencent Hy4 (770B-A49B) <a href="#card-tencent-hy4-770b-a49b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Tencent Hy4 (770B-A49B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Tencent <span class="llm-architecture-overview__country-flag" role="img" aria-label="China" title="China">🇨🇳</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/tencent-hy4-770b-a49b.webp" loading="lazy" decoding="async" width="960" height="738" alt="Figure 1: Tencent Hy4 770B-A49B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Tencent Hy4 770B-A49B combines gated DeepSeek Sparse Attention with four-stream identity Hyper-Connections (iHC). After one dense layer, each of the next 77 layers activates 8 of 256 routed experts and one shared expert per token.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/tencent-hy4-770b-a49b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Tencent Hy4 770B-A49B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=tencent-hy4-770b-a49b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Tencent Hy4 770B-A49B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/tencent/Hy4/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="tencent/Hy4">config.json</a> <a href="https://huggingface.co/tencent/Hy4/blob/main/LICENSE" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
93 KiB · Moderate

Key detail  
The five-layer DFly2 drafter reuses both the backbone's KV cache and the token positions selected by its top-2,048 sparse attention indexer.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/mla/" class="llm-architecture-overview__concept-link">MLA</a> <a href="/llm-architecture-gallery/deepseek-sparse-attention/" class="llm-architecture-overview__concept-link">DSA</a> <a href="/llm-architecture-gallery/indexshare/" class="llm-architecture-overview__concept-link">IndexShare</a> <a href="/llm-architecture-gallery/gated-attention/" class="llm-architecture-overview__concept-link">Gated Attention</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a>

</div>

</div>

</div>

</div>

<span id="section-112" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Olala v1.0 Mini (7A1B) <a href="#card-olala-v1-0-mini-7a1b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Olala v1.0 Mini (7A1B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by OVHai LLM (OVHcloud) <span class="llm-architecture-overview__country-flag" role="img" aria-label="France" title="France">🇫🇷</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/olala-v1-0-mini-7a1b.webp" loading="lazy" decoding="async" width="821" height="960" alt="Figure 1: Olala v1.0 Mini 7A1B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Olala v1.0 Mini 7A1B pairs 29 Mamba-3 layers with 7 differential tensor-product attention layers. Each of its 36 layers uses a latent MoE and GeoNorm residual connections.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/olala-v1-0-mini-7a1b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Olala v1.0 Mini 7A1B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=olala-v1-0-mini-7a1b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Olala v1.0 Mini 7A1B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/OVHaiLLM/Olala-v1.0-mini-7A1B/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="OVHaiLLM/Olala-v1.0-mini-7A1B">config.json</a> <a href="https://huggingface.co/OVHaiLLM/Olala-v1.0-mini-7A1B/blob/main/LICENSE" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a> <a href="https://huggingface.co/OVHaiLLM/Olala-v1.0-mini-7A1B/blob/main/Olala-v1.0-mini.pdf" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
15.3125 KiB (rank-4 factorized cache) · Very low

Key detail  
The router selects 6 of 256 experts from the full 1,536-dimensional input. Those experts operate on 384 dimensions, while one shared expert processes the full input.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/latent-moe/" class="llm-architecture-overview__concept-link">LatentMoE</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="/llm-architecture-gallery/gated-attention/" class="llm-architecture-overview__concept-link">Gated Attention</a> <a href="/llm-architecture-gallery/qk-norm/" class="llm-architecture-overview__concept-link">QK-Norm</a> <a href="/llm-architecture-gallery/nope/" class="llm-architecture-overview__concept-link">NoPE</a>

</div>

</div>

</div>

</div>

<span id="section-111" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Marin Mochi (535B-A23B) <a href="#card-marin-mochi-535b-a23b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Marin Mochi (535B-A23B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Open Athena <span class="llm-architecture-overview__country-flag" role="img" aria-label="United States" title="United States">🇺🇸</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/marin-mochi-535b-a23b.webp" loading="lazy" decoding="async" width="960" height="657" alt="Figure 2: Marin Mochi 535B-A23B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Marin's base model combines latent MoE with gated grouped-query attention. Every fourth layer attends to the full context. The other layers use a 2,048-token window.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/marin-mochi-535b-a23b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Marin Mochi 535B-A23B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=marin-mochi-535b-a23b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Marin Mochi 535B-A23B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/open-athena/Marin-Mochi-535B-A23B/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="open-athena/Marin-Mochi-535B-A23B">config.json</a> <a href="https://huggingface.co/open-athena/Marin-Mochi-535B-A23B/blob/main/LICENSE" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a> <a href="https://marin.community/blog/2026/11/09/marin-535b-architecture/" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
252 KiB · High

Key detail  
Each token uses 8 of 384 routed SwiGLU experts at half width (3,072 dimensions) and 2 shared experts at full width (6,144). Kernel-4 short convolutions act on the keys, the attention output, and the MoE output.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="/llm-architecture-gallery/latent-moe/" class="llm-architecture-overview__concept-link">LatentMoE</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/swa/" class="llm-architecture-overview__concept-link">SWA</a> <a href="/llm-architecture-gallery/gated-attention/" class="llm-architecture-overview__concept-link">Gated Attention</a> <a href="/llm-architecture-gallery/shortconv/" class="llm-architecture-overview__concept-link">ShortConv</a> <a href="/llm-architecture-gallery/qk-norm/" class="llm-architecture-overview__concept-link">QK-Norm</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a> <a href="/llm-architecture-gallery/nope/" class="llm-architecture-overview__concept-link">NoPE</a> <a href="/llms-from-scratch/ch04/11_silu/" class="llm-architecture-overview__concept-link">SiLU</a>

</div>

</div>

</div>

</div>

<span id="section-109" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Datology XL (30B-A3B) <a href="#card-datology-xl-30b-a3b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Datology XL (30B-A3B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by DatologyAI <span class="llm-architecture-overview__country-flag" role="img" aria-label="United States" title="United States">🇺🇸</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/datology-xl-30b-a3b.webp" loading="lazy" decoding="async" width="960" height="920" alt="Figure 1: Datology XL 30B-A3B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Qwen3-style research model, included for its excellent technical report on data curation, optimization, and controlled training experiments.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/datology-xl-30b-a3b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Datology XL 30B-A3B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=datology-xl-30b-a3b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Datology XL 30B-A3B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://www.datologyai.com/downloads/techreport-text-curation-oct26-01a1cec5-5000-7159-8c3a-0f0a89696ff8.pdf" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
96 KiB · Moderate

Key detail  
Uses Qwen3-30B-A3B's 48-layer backbone with 8 of 128 experts active per token, the DeepSeek V4 tokenizer, and AdamH optimization with explicit weight-norm constraints.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/qk-norm/" class="llm-architecture-overview__concept-link">QK-Norm</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a> <a href="/llms-from-scratch/ch04/11_silu/" class="llm-architecture-overview__concept-link">SiLU</a>

</div>

</div>

</div>

</div>

<span id="section-110" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Tencent Hy4-flash (220B-A12B) <a href="#card-tencent-hy4-flash-220b-a12b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Tencent Hy4-flash (220B-A12B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Tencent <span class="llm-architecture-overview__country-flag" role="img" aria-label="China" title="China">🇨🇳</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/tencent-hy4-flash-220b-a12b.webp" loading="lazy" decoding="async" width="960" height="693" alt="Figure 1: Tencent Hy4-flash 220B-A12B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Hy4-flash combines a 155.5B backbone with 63.5B parameters in Engram tables. Four layers look up learned vectors for pairs and triples of consecutive tokens.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/tencent-hy4-flash-220b-a12b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Tencent Hy4-flash 220B-A12B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=tencent-hy4-flash-220b-a12b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Tencent Hy4-flash 220B-A12B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/tencent/Hy4-flash/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="tencent/Hy4-flash">config.json</a> <a href="https://huggingface.co/tencent/Hy4-flash/blob/main/LICENSE" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
14.25 KiB (growing global cache only) · Very low

Key detail  
Each LatentMoE layer routes a 1,536-dimensional projection to 16 of 512 experts. A shared expert processes the full 3,072-dimensional input.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/latent-moe/" class="llm-architecture-overview__concept-link">LatentMoE</a> <a href="/llm-architecture-gallery/mla/" class="llm-architecture-overview__concept-link">MLA</a> <a href="/llm-architecture-gallery/swa/" class="llm-architecture-overview__concept-link">SWA</a> <a href="/llm-architecture-gallery/deepseek-sparse-attention/" class="llm-architecture-overview__concept-link">DSA</a> <a href="/llm-architecture-gallery/indexshare/" class="llm-architecture-overview__concept-link">IndexShare</a> <a href="/llm-architecture-gallery/gated-attention/" class="llm-architecture-overview__concept-link">Gated Attention</a>

</div>

</div>

</div>

</div>

<span id="section-108" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Inkling 2 Small (594B) <a href="#card-inkling-2-small" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Inkling 2 Small (594B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Thinking Machines Lab <span class="llm-architecture-overview__country-flag" role="img" aria-label="United States" title="United States">🇺🇸</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/inkling-2-small.webp" loading="lazy" decoding="async" width="960" height="943" alt="Figure 1: Inkling 2 Small" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Multimodal sparse MoE with a 48-layer decoder, 8-of-384 expert routing, and block attention residuals.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/inkling-2-small/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Inkling 2 Small">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=inkling-2-small" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Inkling 2 Small">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/thinkingmachines/Inkling-2-Small/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="thinkingmachines/Inkling-2-Small">config.json</a> <a href="https://www.apache.org/licenses/LICENSE-2.0" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a> <a href="https://thinkingmachines.ai/news/inkling-2-small/" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
192 KiB · High

Key detail  
Groups the decoder into eight 6-layer AttnRes blocks and adds kernel-4 short convolutions. The figure omits the vision encoder and 5-layer DSpark draft.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/swa/" class="llm-architecture-overview__concept-link">SWA</a> <a href="/llm-architecture-gallery/gated-attention/" class="llm-architecture-overview__concept-link">Gated Attention</a> <a href="/llm-architecture-gallery/attention-residuals/" class="llm-architecture-overview__concept-link">Attention Residuals</a> <a href="/llm-architecture-gallery/shortconv/" class="llm-architecture-overview__concept-link">ShortConv</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a>

</div>

</div>

</div>

</div>

<span id="section-107" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Nous Research Arete (27B) <a href="#card-nous-research-arete-27b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Nous Research Arete (27B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Nous Research <span class="llm-architecture-overview__country-flag" role="img" aria-label="United States" title="United States">🇺🇸</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/nous-research-arete-27b.webp" loading="lazy" decoding="async" width="960" height="911" alt="Figure 1: Nous Research Arete 27B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Nous Research's supervised fine-tune of Qwen3.8-27B. The vision encoder was retained and frozen during text-only fine-tuning; the figure shows the language backbone.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/nous-research-arete-27b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Nous Research Arete 27B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=nous-research-arete-27b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Nous Research Arete 27B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/NousResearch/Arete-27B/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="NousResearch/Arete-27B">config.json</a> <a href="https://huggingface.co/NousResearch/Arete-27B/blob/main/LICENSE" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a> <a href="https://nousresearch.com/arete" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
64 KiB · Low

Key detail  
Retains Qwen3.8-27B's 64-layer hybrid decoder with partial RoPE. The released checkpoint has no MTP head.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/hybrid-attention/" class="llm-architecture-overview__concept-link">Hybrid Attention</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/gated-attention/" class="llm-architecture-overview__concept-link">Gated Attention</a> <a href="/llm-architecture-gallery/qk-norm/" class="llm-architecture-overview__concept-link">QK-Norm</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a> <a href="/llms-from-scratch/ch04/11_silu/" class="llm-architecture-overview__concept-link">SiLU</a>

</div>

</div>

</div>

</div>

<span id="section-106" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### ERNIE 5.5 Flash Base (280B) <a href="#card-ernie-5-5-flash-base" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: ERNIE 5.5 Flash Base (280B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Baidu <span class="llm-architecture-overview__country-flag" role="img" aria-label="China" title="China">🇨🇳</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/ernie-5-5-flash-base.webp" loading="lazy" decoding="async" width="960" height="761" alt="Figure 1: ERNIE 5.5 Flash Base" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Text-only base model with 37 heavily compressed attention layers and 6 MLA/DSA layers. Pretrained with up to 128K tokens of context; fine-tuning and inference support 1M tokens.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/ernie-5-5-flash-base/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for ERNIE 5.5 Flash Base">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=ernie-5-5-flash-base" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for ERNIE 5.5 Flash Base">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/baidu/ERNIE-5.5-Flash-Base/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="baidu/ERNIE-5.5-Flash-Base">config.json</a> <a href="https://huggingface.co/baidu/ERNIE-5.5-Flash-Base/blob/main/LICENSE" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
8.5390625 KiB (growing global cache only) · Very low

Key detail  
Four-stream mHC surrounds attention and latent MoE. Two sigmoid routers select 10 of 512 routed experts, alongside one always-active shared expert. ECHO reuses the final backbone layer for multi-token prediction.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/csa-hca/" class="llm-architecture-overview__concept-link">CSA/HCA</a> <a href="/llm-architecture-gallery/mla/" class="llm-architecture-overview__concept-link">MLA</a> <a href="/llm-architecture-gallery/deepseek-sparse-attention/" class="llm-architecture-overview__concept-link">DSA</a> <a href="/llm-architecture-gallery/gated-attention/" class="llm-architecture-overview__concept-link">Gated Attention</a> <a href="/llm-architecture-gallery/qk-norm/" class="llm-architecture-overview__concept-link">QK-Norm</a> <a href="/llm-architecture-gallery/mhc/" class="llm-architecture-overview__concept-link">mHC</a> <a href="/llm-architecture-gallery/latent-moe/" class="llm-architecture-overview__concept-link">LatentMoE</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="/llm-architecture-gallery/mtp/" class="llm-architecture-overview__concept-link">MTP</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a>

</div>

</div>

</div>

</div>

<span id="section-105" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Kimi K3.1 Pro (2.8T) <a href="#card-kimi-k3-1-pro" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Kimi K3.1 Pro (2.8T)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Moonshot AI <span class="llm-architecture-overview__country-flag" role="img" aria-label="China" title="China">🇨🇳</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/kimi-k3-1-pro.webp" loading="lazy" decoding="async" width="960" height="913" alt="Figure 1: Kimi K3.1 Pro" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Post-trained from Kimi K3, with its 24 Gated MLA layers converted to Gated DeepSeek Sparse Attention. The figure shows the text backbone of this native multimodal model.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/kimi-k3-1-pro/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Kimi K3.1 Pro">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=kimi-k3-1-pro" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Kimi K3.1 Pro">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/moonshotai/Kimi-K3.1-Pro/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="moonshotai/Kimi-K3.1-Pro">config.json</a> <a href="https://huggingface.co/moonshotai/Kimi-K3.1-Pro/blob/main/LICENSE" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
33 KiB · Low

Key detail  
Keeps eight Block Attention Residual groups and Stable LatentMoE with 16 of 896 routed experts plus two shared experts per token. The DSA indexer selects up to 2,048 tokens using 32 heads of 128 dimensions.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/nope/" class="llm-architecture-overview__concept-link">NoPE</a> <a href="/llm-architecture-gallery/mla/" class="llm-architecture-overview__concept-link">MLA</a> <a href="/llm-architecture-gallery/deepseek-sparse-attention/" class="llm-architecture-overview__concept-link">DSA</a> <a href="/llm-architecture-gallery/gated-attention/" class="llm-architecture-overview__concept-link">Gated Attention</a> <a href="/llm-architecture-gallery/hybrid-attention/" class="llm-architecture-overview__concept-link">Hybrid Attention</a> <a href="/llm-architecture-gallery/shortconv/" class="llm-architecture-overview__concept-link">ShortConv</a> <a href="/llm-architecture-gallery/attention-residuals/" class="llm-architecture-overview__concept-link">Attention Residuals</a> <a href="/llm-architecture-gallery/latent-moe/" class="llm-architecture-overview__concept-link">LatentMoE</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a>

</div>

</div>

</div>

</div>

<span id="section-104" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### LongCat-2.5 (1.6T-A48B) <a href="#card-longcat-2-5-1-6t-a48b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: LongCat-2.5 (1.6T-A48B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Meituan <span class="llm-architecture-overview__country-flag" role="img" aria-label="China" title="China">🇨🇳</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/longcat-2-5-1-6t-a48b.webp" loading="lazy" decoding="async" width="823" height="960" alt="Figure 1: LongCat-2.5 1.6T-A48B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Meituan's native multimodal MoE combines Shortcut MoE, n-gram embeddings, and LongCat Sparse Attention. The figure shows the language backbone, with the vision encoder and MTP module omitted.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/longcat-2-5-1-6t-a48b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for LongCat-2.5 1.6T-A48B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=longcat-2-5-1-6t-a48b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for LongCat-2.5 1.6T-A48B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/meituan-longcat/LongCat-2.5/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="meituan-longcat/LongCat-2.5">config.json</a> <a href="https://huggingface.co/meituan-longcat/LongCat-2.5/blob/main/LICENSE" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a> <a href="https://longcat.ai/blog/longcat-2.5" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
95 KiB · Moderate

Key detail  
Reuses top-2,048 token selections across each attention pair. Shortcut MoE selects 12 of 768 learned and 128 identity experts; n-gram lookup tables hold about 135B parameters.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/mla/" class="llm-architecture-overview__concept-link">MLA</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="/llm-architecture-gallery/indexshare/" class="llm-architecture-overview__concept-link">IndexShare</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a> <a href="/llms-from-scratch/ch04/11_silu/" class="llm-architecture-overview__concept-link">SiLU</a> <a href="/llm-architecture-gallery/mtp/" class="llm-architecture-overview__concept-link">MTP</a>

</div>

</div>

</div>

</div>

<span id="section-103" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Mistral Large 4 (1T) <a href="#card-mistral-large-4" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Mistral Large 4 (1T)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Mistral AI <span class="llm-architecture-overview__country-flag" role="img" aria-label="France" title="France">🇫🇷</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/mistral-large-4.webp" loading="lazy" decoding="async" width="960" height="757" alt="Figure 1: Mistral Large 4" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Mistral's trillion-parameter multimodal MoE combines MLA with sparse token selection and cross-layer KV sharing.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/mistral-large-4/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Mistral Large 4">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=mistral-large-4" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Mistral Large 4">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/mistralai/Mistral-Large-4-1T-A52B/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="mistralai/Mistral-Large-4-1T-A52B">config.json</a> <a href="https://huggingface.co/mistralai/Mistral-Large-4-1T-A52B/blob/main/LICENSE" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a> <a href="https://huggingface.co/mistralai/Mistral-Large-4-1T-A52B/blob/main/assets/technical_report.pdf" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
80.75 KiB · Moderate

Key detail  
Selects the top 2,048 tokens, reuses sparse indices across layers, and alternates three LeRoPE layers with one NoPE layer.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/mla/" class="llm-architecture-overview__concept-link">MLA</a> <a href="/llm-architecture-gallery/deepseek-sparse-attention/" class="llm-architecture-overview__concept-link">DSA</a> <a href="/llm-architecture-gallery/indexshare/" class="llm-architecture-overview__concept-link">IndexShare</a> <a href="/llm-architecture-gallery/kv-sharing/" class="llm-architecture-overview__concept-link">KV Sharing</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a> <a href="/llm-architecture-gallery/nope/" class="llm-architecture-overview__concept-link">NoPE</a> <a href="/llms-from-scratch/ch04/11_silu/" class="llm-architecture-overview__concept-link">SiLU</a>

</div>

</div>

</div>

</div>

<span id="section-102" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### LFM3 (1.7B) <a href="#card-lfm3-1-7b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: LFM3 (1.7B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Liquid AI <span class="llm-architecture-overview__country-flag" role="img" aria-label="United States" title="United States">🇺🇸</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/lfm3-1-7b.webp" loading="lazy" decoding="async" width="838" height="960" alt="Figure 1: LFM3 1.7B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Liquid AI's 1.73B dense hybrid combines short convolutions with sliding-window and global GQA in a 24-layer stack.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/lfm3-1-7b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for LFM3 1.7B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=lfm3-1-7b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for LFM3 1.7B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/LiquidAI/LFM3-1.7B/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="LiquidAI/LFM3-1.7B">config.json</a> <a href="https://huggingface.co/LiquidAI/LFM3-1.7B/blob/main/LICENSE" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a> <a href="https://huggingface.co/blog/LiquidAI/lfm3" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
22 KiB · Very low

Key detail  
Uses kernel-7 ShortConv, a 256-token attention window, per-head sigmoid gates, and sandwich RMSNorm. Global attention uses 50% partial RoPE.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/shortconv/" class="llm-architecture-overview__concept-link">ShortConv</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/swa/" class="llm-architecture-overview__concept-link">SWA</a> <a href="/llm-architecture-gallery/gated-attention/" class="llm-architecture-overview__concept-link">Gated Attention</a> <a href="/llm-architecture-gallery/qk-norm/" class="llm-architecture-overview__concept-link">QK-Norm</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a> <a href="/llms-from-scratch/ch04/11_silu/" class="llm-architecture-overview__concept-link">SiLU</a>

</div>

</div>

</div>

</div>

<span id="section-101" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Nanbeige 4.3 (33B) <a href="#card-nanbeige-4-3-33b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Nanbeige 4.3 (33B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by BOSS Zhipin <span class="llm-architecture-overview__country-flag" role="img" aria-label="China" title="China">🇨🇳</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/nanbeige-4-3-33b.webp" loading="lazy" decoding="async" width="937" height="960" alt="Figure 1: Nanbeige 4.3 33B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Dense model for coding and tool-use agents, with a 52-layer Llama-style decoder and a 524,288-token context.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/nanbeige-4-3-33b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Nanbeige 4.3 33B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=nanbeige-4-3-33b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Nanbeige 4.3 33B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/Nanbeige/Nanbeige4.3-33B/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="Nanbeige/Nanbeige4.3-33B">config.json</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
208 KiB · High

Key detail  
Uses 52 distinct decoder layers with 56 query heads, 8 KV heads, and untied input and output embeddings.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a> <a href="/llms-from-scratch/ch04/11_silu/" class="llm-architecture-overview__concept-link">SiLU</a>

</div>

</div>

</div>

</div>

<span id="section-100" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Domyn Edge (3.93B) <a href="#card-domyn-edge-3-93b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Domyn Edge (3.93B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Domyn <span class="llm-architecture-overview__country-flag" role="img" aria-label="Italy" title="Italy">🇮🇹</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/domyn-edge-3-93b.webp" loading="lazy" decoding="async" width="899" height="960" alt="Figure 1: Domyn Edge 3.93B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Domyn Edge uses wider heads in its global attention layers. Domyn trained it on sequences up to 1,048,576 tokens and recommends 262,144 for inference.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/domyn-edge-3-93b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Domyn Edge 3.93B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=domyn-edge-3-93b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Domyn Edge 3.93B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/domyn/Domyn-Edge-Base/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="domyn/Domyn-Edge-Base">config.json</a> <a href="https://www.apache.org/licenses/LICENSE-2.0" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
144 KiB · Moderate

Key detail  
The 2,560-wide decoder uses tied embeddings and a 9,728-wide SwiGLU feed-forward layer. Each block applies RMSNorm before and after both sublayers. QK-Norm learns a scale for keys only.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/swa/" class="llm-architecture-overview__concept-link">SWA</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a> <a href="/llm-architecture-gallery/nope/" class="llm-architecture-overview__concept-link">NoPE</a> <a href="/llm-architecture-gallery/qk-norm/" class="llm-architecture-overview__concept-link">QK-Norm</a> <a href="/llms-from-scratch/ch04/11_silu/" class="llm-architecture-overview__concept-link">SiLU</a>

</div>

</div>

</div>

</div>

<span id="section-99" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### MiniMax M3.1-Flash (428B) <a href="#card-minimax-m3-1-flash-428b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: MiniMax M3.1-Flash (428B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by MiniMax <span class="llm-architecture-overview__country-flag" role="img" aria-label="China" title="China">🇨🇳</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/minimax-m3.1-flash.webp" loading="lazy" decoding="async" width="960" height="871" alt="Figure 1: MiniMax M3.1-Flash 428B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

MiniMax M3 successor with sparse attention in all 60 decoder layers, quantization-aware training, and a DSpark draft head for speculative decoding.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/minimax-m3-1-flash-428b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for MiniMax M3.1-Flash 428B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=minimax-m3-1-flash-428b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for MiniMax M3.1-Flash 428B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/MiniMaxAI/MiniMax-M3.1-Flash/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="MiniMaxAI/MiniMax-M3.1-Flash">config.json</a> <a href="https://huggingface.co/MiniMaxAI/MiniMax-M3.1-Flash/blob/main/LICENSE" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a> <a href="https://arxiv.org/abs/2606.13392" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
120 KiB · Moderate

Key detail  
All 60 layers use sparse attention; the first 3 retain dense FFNs, while the remaining 57 route to 4 of 128 experts plus 1 shared expert per token.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/qk-norm/" class="llm-architecture-overview__concept-link">QK-Norm</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a> <a href="/llms-from-scratch/ch04/11_silu/" class="llm-architecture-overview__concept-link">SiLU</a>

</div>

</div>

</div>

</div>

<span id="section-98" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Recursive Flint (40B-A2.5B) <a href="#card-recursive-flint-40b-a2-5b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Recursive Flint (40B-A2.5B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Recursive <span class="llm-architecture-overview__country-flag" role="img" aria-label="United States" title="United States">🇺🇸</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/recursive-flint.webp" loading="lazy" decoding="async" width="960" height="870" alt="Figure 1: Recursive Flint 40B-A2.5B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Recursive's coding model uses two dense FFN layers followed by 47 MoE layers. The active-parameter count includes the output head.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/recursive-flint-40b-a2-5b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Recursive Flint 40B-A2.5B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=recursive-flint-40b-a2-5b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Recursive Flint 40B-A2.5B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/RecursiveSI/flint/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="RecursiveSI/flint">config.json</a> <a href="https://recursive.com/updates/introducing-recursive-flint" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
98 KiB · Moderate

Key detail  
Uses top-6 routing over 256 experts plus one shared expert, with RoPE in local layers, NoPE in global layers, and a local window covering the current token and 512 preceding tokens.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/swa/" class="llm-architecture-overview__concept-link">SWA</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="/llm-architecture-gallery/qk-norm/" class="llm-architecture-overview__concept-link">QK-Norm</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a> <a href="/llm-architecture-gallery/nope/" class="llm-architecture-overview__concept-link">NoPE</a> <a href="/llms-from-scratch/ch04/11_silu/" class="llm-architecture-overview__concept-link">SiLU</a>

</div>

</div>

</div>

</div>

<span id="section-97" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### DeepSeek-V4.1-Flash-1017 (552B) <a href="#card-deepseek-v4-1-flash-1017" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: DeepSeek-V4.1-Flash-1017 (552B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by DeepSeek <span class="llm-architecture-overview__country-flag" role="img" aria-label="China" title="China">🇨🇳</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/deepseek-v4-1-flash-1017.webp" loading="lazy" decoding="async" width="960" height="683" alt="Figure 1: DeepSeek-V4.1-Flash-1017" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

The October 17 checkpoint uses a 20-layer causal encoder and a 20-layer decoder with CSA2 cache sharing and Engram memory. The figure shows the text backbone.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/deepseek-v4-1-flash-1017/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for DeepSeek-V4.1-Flash-1017">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=deepseek-v4-1-flash-1017" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for DeepSeek-V4.1-Flash-1017">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1017/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="deepseek-ai/DeepSeek-V4.1-Flash-1017">config.json</a> <a href="https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1017/blob/main/LICENSE" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a> <a href="https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash/blob/main/DeepSeek_V41_Tech_Report.pdf" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
3.125 KiB (growing global cache only) · Very low

Key detail  
Decoder global KV comes from final encoder states. Single-Pass mHC mixes four residual streams around each attention and MoE sublayer. The three draft layers implement DSpark.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/mhc/" class="llm-architecture-overview__concept-link">mHC</a> <a href="/llm-architecture-gallery/kv-sharing/" class="llm-architecture-overview__concept-link">KV Sharing</a> <a href="/llm-architecture-gallery/swa/" class="llm-architecture-overview__concept-link">SWA</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a> <a href="/llms-from-scratch/ch04/11_silu/" class="llm-architecture-overview__concept-link">SiLU</a>

</div>

</div>

</div>

</div>

<span id="section-96" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Dory1.0 (4B) <a href="#card-dory1-0-4b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Dory1.0 (4B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by NVIDIA <span class="llm-architecture-overview__country-flag" role="img" aria-label="United States" title="United States">🇺🇸</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/dory-1-0-4b.webp" loading="lazy" decoding="async" width="960" height="797" alt="Figure 1: Dory1.0 4B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

NVIDIA's dense looped transformer applies a shared 20-block core twice between 8-block input and output stacks, using normalized GPT (nGPT) residual updates.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/dory1-0-4b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Dory1.0 4B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=dory1-0-4b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Dory1.0 4B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/nvidia/NVIDIA-Nemotron-Labs-Dory1.0-4B-BF16/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="nvidia/NVIDIA-Nemotron-Labs-Dory1.0-4B-BF16">config.json</a> <a href="https://openmdw.ai/license/1-1/" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
224 KiB · High

Key detail  
Reinjects the input-stack output before each recurrent pass. The 36 distinct blocks give 56 block applications by default, with L2-normalized residual updates and a 1,024-token attention window.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llm-architecture-gallery/looped-depth-sharing/" class="llm-architecture-overview__concept-link">Looped Transformer</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/swa/" class="llm-architecture-overview__concept-link">SWA</a> <a href="/llm-architecture-gallery/gated-attention/" class="llm-architecture-overview__concept-link">Gated Attention</a> <a href="/llm-architecture-gallery/qk-norm/" class="llm-architecture-overview__concept-link">QK-Norm</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a> <a href="/llms-from-scratch/ch04/11_silu/" class="llm-architecture-overview__concept-link">SiLU</a>

</div>

</div>

</div>

</div>

<span id="section-95" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Reflection Beam (501B) <a href="#card-reflection-beam-501b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Reflection Beam (501B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Reflection <span class="llm-architecture-overview__country-flag" role="img" aria-label="United States" title="United States">🇺🇸</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/reflection-beam.webp" loading="lazy" decoding="async" width="949" height="960" alt="Figure 1: Reflection Beam 501B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Text-only MoE decoder with three dense FFN layers followed by 49 expert layers. Each MoE layer activates 8 of 256 experts without a shared expert.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/reflection-beam-501b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Reflection Beam 501B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=reflection-beam-501b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Reflection Beam 501B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/reflection/Beam-1.0-501B-A23B/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="reflection/Beam-1.0-501B-A23B">config.json</a> <a href="https://huggingface.co/reflection/Beam-1.0-501B-A23B/blob/main/LICENSE" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
208 KiB · High

Key detail  
Combines 512-token local RoPE attention with global NoPE and query scaling. Uses sandwich RMSNorm, depth-scaled residuals, and a final logit softcap of 30.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/swa/" class="llm-architecture-overview__concept-link">SWA</a> <a href="/llm-architecture-gallery/gated-attention/" class="llm-architecture-overview__concept-link">Gated Attention</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="/llm-architecture-gallery/qk-norm/" class="llm-architecture-overview__concept-link">QK-Norm</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a> <a href="/llm-architecture-gallery/nope/" class="llm-architecture-overview__concept-link">NoPE</a> <a href="/llms-from-scratch/ch04/11_silu/" class="llm-architecture-overview__concept-link">SiLU</a>

</div>

</div>

</div>

</div>

<span id="section-93" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Muse Spark Open (816B-A42B) <a href="#card-muse-spark-open-816b-a42b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Muse Spark Open (816B-A42B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Meta <span class="llm-architecture-overview__country-flag" role="img" aria-label="United States" title="United States">🇺🇸</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/muse-spark-open.webp" loading="lazy" decoding="async" width="960" height="657" alt="Figure 1: Muse Spark Open 816B-A42B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Meta's multimodal MoE model combines 62 latent-expert blocks with gated GQA, local-only RoPE, global NoPE, and learned residual gates; the figure focuses on the text decoder.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/muse-spark-open-816b-a42b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Muse Spark Open 816B-A42B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=muse-spark-open-816b-a42b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Muse Spark Open 816B-A42B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/meta-models/Muse-Spark-Open-816B-A42B/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="meta-models/Muse-Spark-Open-816B-A42B">config.json</a> <a href="https://huggingface.co/meta-models/Muse-Spark-Open-816B-A42B/blob/main/LICENSE.md" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
248 KiB · High

Key detail  
Selects 8 of 256 experts, compresses the expert path from 8,192 to 4,096 dimensions, normalizes each expert output before combining, and uses no shared expert.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="/llm-architecture-gallery/latent-moe/" class="llm-architecture-overview__concept-link">LatentMoE</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/gated-attention/" class="llm-architecture-overview__concept-link">Gated Attention</a> <a href="/llm-architecture-gallery/swa/" class="llm-architecture-overview__concept-link">SWA</a> <a href="/llm-architecture-gallery/qk-norm/" class="llm-architecture-overview__concept-link">QK-Norm</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a> <a href="/llm-architecture-gallery/nope/" class="llm-architecture-overview__concept-link">NoPE</a> <a href="/llms-from-scratch/ch04/11_silu/" class="llm-architecture-overview__concept-link">SiLU</a>

</div>

</div>

</div>

</div>

<span id="section-94" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Nemotron 3.5 Super VL (120B-A12B) <a href="#card-nemotron-3-5-super-vl-120b-a12b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Nemotron 3.5 Super VL (120B-A12B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by NVIDIA <span class="llm-architecture-overview__country-flag" role="img" aria-label="United States" title="United States">🇺🇸</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/nemotron-3-5-super-vl-120b-a12b.webp" loading="lazy" decoding="async" width="954" height="960" alt="Figure 1: Nemotron 3.5 Super VL 120B-A12B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

NVIDIA's vision-language model extends the Nemotron 3 Super backbone with C-RADIO vision encoding and shared-weight multi-token prediction. The figure shows the language backbone, with the vision encoder and MTP omitted.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/nemotron-3-5-super-vl-120b-a12b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Nemotron 3.5 Super VL 120B-A12B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=nemotron-3-5-super-vl-120b-a12b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Nemotron 3.5 Super VL 120B-A12B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Super-VL-120B-A12B-NVFP4/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="nvidia/NVIDIA-Nemotron-3.5-Super-VL-120B-A12B-NVFP4">config.json</a> <a href="https://openmdw.ai/license/1-1/" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a> <a href="https://research.nvidia.com/labs/nemotron/files/NVIDIA-Nemotron-3.5-Super-and-Lightning-Technical-Report.pdf" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
8 KiB · Very low

Key detail  
Routes each token to 22 of 512 experts in a 1,024-dimensional latent space, alongside one shared expert at the full 4,096-dimensional width.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="/llm-architecture-gallery/latent-moe/" class="llm-architecture-overview__concept-link">LatentMoE</a> <a href="/llm-architecture-gallery/hybrid-attention/" class="llm-architecture-overview__concept-link">Hybrid Attention</a> <a href="/llm-architecture-gallery/mtp/" class="llm-architecture-overview__concept-link">MTP</a> <a href="/llm-architecture-gallery/nope/" class="llm-architecture-overview__concept-link">NoPE</a>

</div>

</div>

</div>

</div>

<span id="section-92" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Ling 3.1 Flash (560B) <a href="#card-ling-3-1-flash" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Ling 3.1 Flash (560B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by InclusionAI <span class="llm-architecture-overview__country-flag" role="img" aria-label="China" title="China">🇨🇳</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/ling-3-1-flash.webp" loading="lazy" decoding="async" width="960" height="942" alt="Figure 1: Ling 3.1 Flash" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Hybrid MoE that extends Ling 3.0 Flash to 72 layers, with seven Kimi Delta Attention layers for every gated MLA layer.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/ling-3-1-flash/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Ling 3.1 Flash">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=ling-3-1-flash" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Ling 3.1 Flash">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/inclusionAI/Ling-3.1-flash/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="inclusionAI/Ling-3.1-flash">config.json</a> <a href="https://huggingface.co/inclusionAI/Ling-3.1-flash" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
10.125 KiB · Very low

Key detail  
Uses four initial dense FFN layers, top-8 routing over 512 experts plus one shared expert, and MLA with a 1,536-dimensional query bottleneck and 512-dimensional KV latent.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/mla/" class="llm-architecture-overview__concept-link">MLA</a> <a href="/llm-architecture-gallery/gated-attention/" class="llm-architecture-overview__concept-link">Gated Attention</a> <a href="/llm-architecture-gallery/hybrid-attention/" class="llm-architecture-overview__concept-link">Hybrid Attention</a> <a href="/llm-architecture-gallery/shortconv/" class="llm-architecture-overview__concept-link">ShortConv</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="/llm-architecture-gallery/mtp/" class="llm-architecture-overview__concept-link">MTP</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a>

</div>

</div>

</div>

</div>

<span id="section-91" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Kolibri-1 (78B) <a href="#card-kolibri-1-78b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Kolibri-1 (78B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Aleph Alpha <span class="llm-architecture-overview__country-flag" role="img" aria-label="Germany" title="Germany">🇩🇪</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/kolibri-1.webp" loading="lazy" decoding="async" width="960" height="860" alt="Figure 1: Kolibri-1 78B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Aleph Alpha's German-English reasoning model uses 50 MoE blocks with a 4:1 mix of sliding-window and global GQA.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/kolibri-1-78b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Kolibri-1 78B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=kolibri-1-78b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Kolibri-1 78B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/Aleph-Alpha/Kolibri-1/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="Aleph-Alpha/Kolibri-1">config.json</a> <a href="https://aleph-alpha.com/downloads/tech-report.pdf" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
100 KiB · Moderate

Key detail  
Uses top-6 routing over 384 experts plus one shared expert, with sandwich RMSNorm, RoPE in local layers, and NoPE in global layers.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/swa/" class="llm-architecture-overview__concept-link">SWA</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="/llm-architecture-gallery/qk-norm/" class="llm-architecture-overview__concept-link">QK-Norm</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a> <a href="/llm-architecture-gallery/nope/" class="llm-architecture-overview__concept-link">NoPE</a> <a href="/llms-from-scratch/ch04/11_silu/" class="llm-architecture-overview__concept-link">SiLU</a>

</div>

</div>

</div>

</div>

<span id="section-90" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Naive-N0.5-Flash (309B) <a href="#card-naive-n0-5-flash-309b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Naive-N0.5-Flash (309B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by NaiveAI <span class="llm-architecture-overview__country-flag" role="img" aria-label="China" title="China">🇨🇳</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/naive-n0-5-flash-309b.webp" loading="lazy" decoding="async" width="960" height="935" alt="Figure 1: Naive-N0.5-Flash 309B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

MiMo-V2.5-derived sparse MoE that replaces its global attention layers with GQA-based DeepSeek Sparse Attention for a native 1M-token context.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/naive-n0-5-flash-309b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Naive-N0.5-Flash 309B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=naive-n0-5-flash-309b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Naive-N0.5-Flash 309B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/NaiveAI/Naive-N0.5-Flash/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="NaiveAI/Naive-N0.5-Flash">config.json</a> <a href="https://huggingface.co/NaiveAI/Naive-N0.5-Flash/blob/main/LICENSE" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a> <a href="https://naive.ai/en/research/" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
219.75 KiB · High

Key detail  
Pairs a 128-token local window with top-2,048 DSA selection, four DSA KV heads, and a 16-head indexer. Uses 256 routed experts with top-8 routing and no full-attention layers.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/swa/" class="llm-architecture-overview__concept-link">SWA</a> <a href="/llm-architecture-gallery/deepseek-sparse-attention/" class="llm-architecture-overview__concept-link">DSA</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a> <a href="/llms-from-scratch/ch04/11_silu/" class="llm-architecture-overview__concept-link">SiLU</a>

</div>

</div>

</div>

</div>

<span id="section-89" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Ember-1 (2.8T) <a href="#card-ember-1" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Ember-1 (2.8T)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Fireworks AI <span class="llm-architecture-overview__country-flag" role="img" aria-label="United States" title="United States">🇺🇸</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/ember-1.webp" loading="lazy" decoding="async" width="960" height="885" alt="Figure 1: Ember-1" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Fireworks' Kimi K3 derivative, post-trained for shorter reasoning traces. Architecture details follow the published Kimi K3 base model; the diagram focuses on its text backbone.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/ember-1/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Ember-1">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=ember-1" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Ember-1">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/moonshotai/Kimi-K3/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="moonshotai/Kimi-K3">Kimi K3 base config</a> <a href="https://fireworks.ai/blog/ember-1" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
27 KiB · Low

Key detail  
Inherits Kimi K3's eight Block Attention Residual groups and Stable LatentMoE, with one dense layer followed by 92 MoE layers.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/nope/" class="llm-architecture-overview__concept-link">NoPE</a> <a href="/llm-architecture-gallery/mla/" class="llm-architecture-overview__concept-link">MLA</a> <a href="/llm-architecture-gallery/gated-attention/" class="llm-architecture-overview__concept-link">Gated Attention</a> <a href="/llm-architecture-gallery/hybrid-attention/" class="llm-architecture-overview__concept-link">Hybrid Attention</a> <a href="/llm-architecture-gallery/shortconv/" class="llm-architecture-overview__concept-link">ShortConv</a> <a href="/llm-architecture-gallery/attention-residuals/" class="llm-architecture-overview__concept-link">Attention Residuals</a> <a href="/llm-architecture-gallery/latent-moe/" class="llm-architecture-overview__concept-link">LatentMoE</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a>

</div>

</div>

</div>

</div>

<span id="section-86" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### AliceAI-Foundation (80B-A3B-Base) <a href="#card-aliceai-foundation-80b-a3b-base" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: AliceAI-Foundation (80B-A3B-Base)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Yandex <span class="llm-architecture-overview__country-flag" role="img" aria-label="Russia" title="Russia">🇷🇺</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/aliceai-foundation-80b-a3b-base.webp" loading="lazy" decoding="async" width="960" height="841" alt="Figure 1: AliceAI-Foundation 80B-A3B-Base" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Yandex's AliceAI base model repeats a group of three Kimi Delta Attention layers and one gated grouped-query attention layer 12 times. All 48 layers use a mixture of experts.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/aliceai-foundation-80b-a3b-base/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for AliceAI-Foundation 80B-A3B-Base">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=aliceai-foundation-80b-a3b-base" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for AliceAI-Foundation 80B-A3B-Base">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/yandex/AliceAI-Foundation-80B-A3B-Base/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="yandex/AliceAI-Foundation-80B-A3B-Base">config.json</a> <a href="https://www.apache.org/licenses/LICENSE-2.0" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a> <a href="https://arxiv.org/abs/2611.34529" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
24 KiB · Very low

Key detail  
Block Attention Residuals let each group of layers learn how much to draw from earlier blocks. Each MoE layer selects 10 of 512 routed experts and one shared expert per token.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/hybrid-attention/" class="llm-architecture-overview__concept-link">Hybrid Attention</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/gated-attention/" class="llm-architecture-overview__concept-link">Gated Attention</a> <a href="/llm-architecture-gallery/attention-residuals/" class="llm-architecture-overview__concept-link">Attention Residuals</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="/llm-architecture-gallery/mtp/" class="llm-architecture-overview__concept-link">MTP</a>

</div>

</div>

</div>

</div>

<span id="section-87" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Xiaomi MiMo-V2.6-Flash-RL (309B) <a href="#card-xiaomi-mimo-v2-6-flash-rl-309b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Xiaomi MiMo-V2.6-Flash-RL (309B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Xiaomi <span class="llm-architecture-overview__country-flag" role="img" aria-label="China" title="China">🇨🇳</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/mimo-2.6-flash.webp" loading="lazy" decoding="async" width="960" height="949" alt="Figure 1: Xiaomi MiMo-V2.6-Flash-RL 309B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Omnimodal sparse MoE model with the MiMo-V2.5 text backbone and mixed-domain reinforcement learning. The release includes three native MTP layers and a separate five-layer DFlash drafter.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/xiaomi-mimo-v2-6-flash-rl-309b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Xiaomi MiMo-V2.6-Flash-RL 309B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=xiaomi-mimo-v2-6-flash-rl-309b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Xiaomi MiMo-V2.6-Flash-RL 309B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/XiaomiMiMo/MiMo-V2.6-Flash-RL/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="XiaomiMiMo/MiMo-V2.6-Flash-RL">config.json</a> <a href="https://huggingface.co/XiaomiMiMo/MiMo-V2.6-Flash-RL/resolve/main/MiMo_V2_6_technical_report.pdf" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
217.5 KiB · High

Key detail  
Uses 256 routed experts with top-8 routing, one dense prefix layer, no shared experts, and a 128-token sliding window.

Implementation note  
Both sliding-window and global attention multiply the projected values by 0.707 before caching them. <span class="llm-architecture-overview__fact-sources"> <a href="https://github.com/rasbt/LLMs-from-scratch/issues/1140" target="_blank" rel="noopener noreferrer">GitHub issue #1140</a> </span>

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/swa/" class="llm-architecture-overview__concept-link">SWA</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a> <a href="/llms-from-scratch/ch04/11_silu/" class="llm-architecture-overview__concept-link">SiLU</a> <a href="/llm-architecture-gallery/mtp/" class="llm-architecture-overview__concept-link">MTP</a>

</div>

</div>

</div>

</div>

<span id="section-88" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Xiaomi MiMo-V2.6-Pro-RL (1.02T) <a href="#card-xiaomi-mimo-v2-6-pro-rl-1-02t" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Xiaomi MiMo-V2.6-Pro-RL (1.02T)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Xiaomi <span class="llm-architecture-overview__country-flag" role="img" aria-label="China" title="China">🇨🇳</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/mimo-2.6-pro.webp" loading="lazy" decoding="async" width="960" height="949" alt="Figure 1: Xiaomi MiMo-V2.6-Pro-RL 1.02T" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Omnimodal sparse MoE model with the MiMo-V2.5-Pro text backbone and mixed-domain reinforcement learning. The release includes three native MTP layers and a separate five-layer DFlash drafter.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/xiaomi-mimo-v2-6-pro-rl-1-02t/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Xiaomi MiMo-V2.6-Pro-RL 1.02T">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=xiaomi-mimo-v2-6-pro-rl-1-02t" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Xiaomi MiMo-V2.6-Pro-RL 1.02T">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/XiaomiMiMo/MiMo-V2.6-Pro-RL/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="XiaomiMiMo/MiMo-V2.6-Pro-RL">config.json</a> <a href="https://huggingface.co/XiaomiMiMo/MiMo-V2.6-Pro-RL/resolve/main/MiMo_V2_6_technical_report.pdf" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
350 KiB · Very high

Key detail  
Uses 384 routed experts with top-8 routing, one dense prefix layer, no shared experts, and a 128-token sliding window.

Implementation note  
Both sliding-window and global attention multiply the projected values by 0.612 before caching them. <span class="llm-architecture-overview__fact-sources"> <a href="https://github.com/rasbt/LLMs-from-scratch/issues/1140" target="_blank" rel="noopener noreferrer">GitHub issue #1140</a> </span>

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/swa/" class="llm-architecture-overview__concept-link">SWA</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a> <a href="/llms-from-scratch/ch04/11_silu/" class="llm-architecture-overview__concept-link">SiLU</a> <a href="/llm-architecture-gallery/mtp/" class="llm-architecture-overview__concept-link">MTP</a>

</div>

</div>

</div>

</div>

<span id="section-85" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Step-5 Preview (600B) <a href="#card-step-5-preview-600b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Step-5 Preview (600B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by StepFun <span class="llm-architecture-overview__country-flag" role="img" aria-label="China" title="China">🇨🇳</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/step-5.webp" loading="lazy" decoding="async" width="960" height="834" alt="Figure 1: Step-5 Preview 600B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

StepFun's 92-layer MoE pairs 512-token sliding-window attention with sparse GQA for a 1M-token context window; the figure shows the text decoder.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/step-5-preview-600b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Step-5 Preview 600B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=step-5-preview-600b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Step-5 Preview 600B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/SHSLab/Step-5-Preview-BF16/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="SHSLab/Step-5-Preview-BF16">config.json (mirror)</a> <a href="https://www.stepfun.com/step-5-preview" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
N/A

Key detail  
Uses top-512 sparse indexing with block size 8, 352 routed experts with 8 active plus one shared expert, and MTP-3. The first three and final backbone layers use dense FFNs with intermediate size 13,824.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/swa/" class="llm-architecture-overview__concept-link">SWA</a> <a href="/llm-architecture-gallery/qk-norm/" class="llm-architecture-overview__concept-link">QK-Norm</a> <a href="/llm-architecture-gallery/gated-attention/" class="llm-architecture-overview__concept-link">Gated Attention</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a> <a href="/llms-from-scratch/ch04/11_silu/" class="llm-architecture-overview__concept-link">SiLU</a> <a href="/llm-architecture-gallery/mtp/" class="llm-architecture-overview__concept-link">MTP</a>

</div>

</div>

</div>

</div>

<span id="section-84" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Tencent Hy4-preview (770B-A49B) <a href="#card-tencent-hy4-preview-770b-a49b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Tencent Hy4-preview (770B-A49B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Tencent <span class="llm-architecture-overview__country-flag" role="img" aria-label="China" title="China">🇨🇳</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/tencent-hy4.webp" loading="lazy" decoding="async" width="960" height="739" alt="Figure 1: Tencent Hy4-preview 770B-A49B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Tencent's 770B sparse MoE combines gated DeepSeek Sparse Attention, cross-layer index reuse, and four-stream identity Hyper-Connections.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/tencent-hy4-preview-770b-a49b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Tencent Hy4-preview 770B-A49B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=tencent-hy4-preview-770b-a49b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Tencent Hy4-preview 770B-A49B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/tencent/Hy4-preview/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="tencent/Hy4-preview">config.json</a> <a href="https://huggingface.co/tencent/Hy4-preview/blob/main/LICENSE" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
93 KiB · Moderate

Key detail  
Uses 256 routed experts with 8 routed plus 1 shared expert active per token, a top-2,048 DSA indexer, cross-layer index reuse, and four iHC residual streams.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/mhc/" class="llm-architecture-overview__concept-link">mHC</a> <a href="/llm-architecture-gallery/mla/" class="llm-architecture-overview__concept-link">MLA</a> <a href="/llm-architecture-gallery/deepseek-sparse-attention/" class="llm-architecture-overview__concept-link">DSA</a> <a href="/llm-architecture-gallery/indexshare/" class="llm-architecture-overview__concept-link">IndexShare</a> <a href="/llm-architecture-gallery/gated-attention/" class="llm-architecture-overview__concept-link">Gated Attention</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="/llm-architecture-gallery/mtp/" class="llm-architecture-overview__concept-link">MTP</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a> <a href="/llms-from-scratch/ch04/11_silu/" class="llm-architecture-overview__concept-link">SiLU</a>

</div>

</div>

</div>

</div>

<span id="section-82" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### GLM-5.3-Flash (320B) <a href="#card-glm-5-3-flash" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: GLM-5.3-Flash (320B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Z.ai <span class="llm-architecture-overview__country-flag" role="img" aria-label="China" title="China">🇨🇳</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/glm-5.3-flash.webp" loading="lazy" decoding="async" width="960" height="804" alt="Figure 1: GLM-5.3-Flash" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Natively multimodal GLM refresh, previously previewed as Ox Alpha, that replaces most MLA/DSA layers with Kimi Delta Attention and adds four-stream mHC.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/glm-5-3-flash/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for GLM-5.3-Flash">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=glm-5-3-flash" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for GLM-5.3-Flash">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/zai-org/GLM-5.3-Flash/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="zai-org/GLM-5.3-Flash">config.json</a> <a href="https://huggingface.co/zai-org/GLM-5.3-Flash/blob/main/LICENSE" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a> <a href="https://arxiv.org/pdf/2602.15763" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
11.6875 KiB · Very low

Key detail  
Mixes 34 Kimi Delta Attention layers with 11 MLA/DSA layers and routes residuals through four mHC streams.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/hybrid-attention/" class="llm-architecture-overview__concept-link">Hybrid Attention</a> <a href="/llm-architecture-gallery/shortconv/" class="llm-architecture-overview__concept-link">ShortConv</a> <a href="/llm-architecture-gallery/mla/" class="llm-architecture-overview__concept-link">MLA</a> <a href="/llm-architecture-gallery/deepseek-sparse-attention/" class="llm-architecture-overview__concept-link">DSA</a> <a href="/llm-architecture-gallery/nope/" class="llm-architecture-overview__concept-link">NoPE</a> <a href="/llm-architecture-gallery/mhc/" class="llm-architecture-overview__concept-link">mHC</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="/llm-architecture-gallery/mtp/" class="llm-architecture-overview__concept-link">MTP</a>

</div>

</div>

</div>

</div>

<span id="section-83" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Qwen3.8-Flash-Next (125B-A6B) <a href="#card-qwen3-8-flash-next-125b-a6b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Qwen3.8-Flash-Next (125B-A6B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Alibaba Cloud <span class="llm-architecture-overview__country-flag" role="img" aria-label="China" title="China">🇨🇳</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/qwen3-8-flash-next.webp" loading="lazy" decoding="async" width="960" height="798" alt="Figure 1: Qwen3.8-Flash-Next 125B-A6B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Experimental vision-language MoE whose text backbone combines Gated DeltaNet, micro-block QSA, four-branch gated residuals, and n-gram embeddings; the figure omits the vision encoder and MTP head.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/qwen3-8-flash-next-125b-a6b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Qwen3.8-Flash-Next 125B-A6B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=qwen3-8-flash-next-125b-a6b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Qwen3.8-Flash-Next 125B-A6B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/Qwen/Qwen3.8-Flash-Next/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="Qwen/Qwen3.8-Flash-Next">config.json</a> <a href="https://huggingface.co/Qwen/Qwen3.8-Flash-Next/blob/main/LICENSE" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a> <a href="https://github.com/QwenLM/Qwen3.8-Flash-Next/blob/main/tech_report.pdf" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
24 KiB · Very low

Key detail  
Replaces full attention with micro-block QSA while using four gated residual branches and a layer-2 n-gram embedding with ~320M rows across 16 hash heads.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/hybrid-attention/" class="llm-architecture-overview__concept-link">Hybrid Attention</a> <a href="/llm-architecture-gallery/qwen-sparse-attention/" class="llm-architecture-overview__concept-link">Qwen Sparse Attention</a> <a href="/llm-architecture-gallery/gated-residuals/" class="llm-architecture-overview__concept-link">Gated Residuals</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/gated-attention/" class="llm-architecture-overview__concept-link">Gated Attention</a> <a href="/llm-architecture-gallery/per-layer-embeddings/" class="llm-architecture-overview__concept-link">PLE</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="/llm-architecture-gallery/qk-norm/" class="llm-architecture-overview__concept-link">QK-Norm</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a> <a href="/llms-from-scratch/ch04/11_silu/" class="llm-architecture-overview__concept-link">SiLU</a> <a href="/llm-architecture-gallery/mtp/" class="llm-architecture-overview__concept-link">MTP</a>

</div>

</div>

</div>

</div>

<span id="section-81" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Ornith 1.5 (35B-A3B) <a href="#card-ornith-1-5-35b-a3b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Ornith 1.5 (35B-A3B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Ornith <span class="llm-architecture-overview__country-flag" role="img" aria-label="United States" title="United States">🇺🇸</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/ornith-1-5-35b-a3b.webp" loading="lazy" decoding="async" width="960" height="900" alt="Figure 1: Ornith 1.5 35B-A3B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Uses the same sparse-hybrid decoder geometry as Qwen3.6 35B-A3B, paired with Ornith's self-improvement training recipe.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/ornith-1-5-35b-a3b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Ornith 1.5 35B-A3B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=ornith-1-5-35b-a3b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Ornith 1.5 35B-A3B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/ornith-ai/Ornith-1.5-35B-A3B/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="ornith-ai/Ornith-1.5-35B-A3B">config.json</a> <a href="https://ornith.ai/ornith_1_5.html" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
20 KiB · Very low

Key detail  
Matches Qwen3.6 35B-A3B's 40-layer decoder geometry, with 256 routed experts, top-8 routing, and one shared expert. The checkpoint also includes one MTP layer.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/hybrid-attention/" class="llm-architecture-overview__concept-link">Hybrid Attention</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/gated-attention/" class="llm-architecture-overview__concept-link">Gated Attention</a> <a href="/llm-architecture-gallery/qk-norm/" class="llm-architecture-overview__concept-link">QK-Norm</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a> <a href="/llm-architecture-gallery/shortconv/" class="llm-architecture-overview__concept-link">ShortConv</a> <a href="/llms-from-scratch/ch04/11_silu/" class="llm-architecture-overview__concept-link">SiLU</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="/llm-architecture-gallery/mtp/" class="llm-architecture-overview__concept-link">MTP</a>

</div>

</div>

</div>

</div>

<span id="section-80" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Qwen3.8 (27B) <a href="#card-qwen3-8-27b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Qwen3.8 (27B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Alibaba Cloud <span class="llm-architecture-overview__country-flag" role="img" aria-label="China" title="China">🇨🇳</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/qwen3-8-27b.webp" loading="lazy" decoding="async" width="960" height="911" alt="Figure 1: Qwen3.8 27B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Dense 27B native vision-language model with a 64-layer Gated DeltaNet and Gated Attention language backbone; the figure omits the vision encoder and MTP head.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/qwen3-8-27b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Qwen3.8 27B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=qwen3-8-27b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Qwen3.8 27B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/Qwen/Qwen3.8-27B/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="Qwen/Qwen3.8-27B">config.json</a> <a href="https://huggingface.co/Qwen/Qwen3.8-27B/blob/main/LICENSE" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
64 KiB · Low

Key detail  
Uses a 64-layer 3:1 Gated DeltaNet/Gated Attention decoder with partial RoPE and one MTP layer.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/hybrid-attention/" class="llm-architecture-overview__concept-link">Hybrid Attention</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/gated-attention/" class="llm-architecture-overview__concept-link">Gated Attention</a> <a href="/llm-architecture-gallery/qk-norm/" class="llm-architecture-overview__concept-link">QK-Norm</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a> <a href="/llms-from-scratch/ch04/11_silu/" class="llm-architecture-overview__concept-link">SiLU</a> <a href="/llm-architecture-gallery/mtp/" class="llm-architecture-overview__concept-link">MTP</a>

</div>

</div>

</div>

</div>

<span id="section-79" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Nemotron 3.5 Lightning (30B-A3B) <a href="#card-nemotron-3-5-lightning-30b-a3b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Nemotron 3.5 Lightning (30B-A3B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by NVIDIA <span class="llm-architecture-overview__country-flag" role="img" aria-label="United States" title="United States">🇺🇸</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/nemotron-3-5-lightning-30b-a3b.webp" loading="lazy" decoding="async" width="960" height="841" alt="Figure 1: Nemotron 3.5 Lightning 30B-A3B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

NVIDIA's 30B hybrid model keeps 3B parameters active and extends the Nemotron 3 Nano backbone with a 1M-token context window and multi-token prediction.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/nemotron-3-5-lightning-30b-a3b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Nemotron 3.5 Lightning 30B-A3B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=nemotron-3-5-lightning-30b-a3b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Nemotron 3.5 Lightning 30B-A3B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-NVFP4/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-NVFP4">config.json</a> <a href="https://openmdw.ai/license/1-1/" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a> <a href="https://research.nvidia.com/labs/nemotron/files/NVIDIA-Nemotron-3.5-Super-and-Lightning-Technical-Report.pdf" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
6 KiB · Very low

Key detail  
Adds a shared GQA-plus-MoE MTP predictor to the 52-layer Nemotron 3 Nano backbone.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="/llm-architecture-gallery/hybrid-attention/" class="llm-architecture-overview__concept-link">Hybrid Attention</a> <a href="/llm-architecture-gallery/mtp/" class="llm-architecture-overview__concept-link">MTP</a> <a href="/llm-architecture-gallery/nope/" class="llm-architecture-overview__concept-link">NoPE</a>

</div>

</div>

</div>

</div>

<span id="section-78" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Muse Glimmer (30B) <a href="#card-muse-glimmer-30b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Muse Glimmer (30B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Meta <span class="llm-architecture-overview__country-flag" role="img" aria-label="United States" title="United States">🇺🇸</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/muse-glimmer-30b.webp" loading="lazy" decoding="async" width="894" height="960" alt="Figure 1: Muse Glimmer 30B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Meta's dense 29.6B multimodal model combines a 52-layer sandwich-norm decoder with gated GQA and a separate perception encoder; the figure focuses on the text backbone.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/muse-glimmer-30b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Muse Glimmer 30B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=muse-glimmer-30b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Muse Glimmer 30B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/meta-models/Muse-Glimmer-30B/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="meta-models/Muse-Glimmer-30B">config.json</a> <a href="https://huggingface.co/meta-models/Muse-Glimmer-30B/blob/main/LICENSE" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a> <a href="https://research.meta.ai/static/muse-glimmer-methodology" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
52 KiB · Low

Key detail  
Applies RoPE only in 2,048-token local layers, uses NoPE in global layers, and gates the attention output before projection.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/qk-norm/" class="llm-architecture-overview__concept-link">QK-Norm</a> <a href="/llm-architecture-gallery/swa/" class="llm-architecture-overview__concept-link">SWA</a> <a href="/llm-architecture-gallery/gated-attention/" class="llm-architecture-overview__concept-link">Gated Attention</a> <a href="/llm-architecture-gallery/nope/" class="llm-architecture-overview__concept-link">NoPE</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a> <a href="/llms-from-scratch/ch04/11_silu/" class="llm-architecture-overview__concept-link">SiLU</a>

</div>

</div>

</div>

</div>

<span id="section-77" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Ling 3.0 Flash (124B) <a href="#card-ling-3-0-flash" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Ling 3.0 Flash (124B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by InclusionAI <span class="llm-architecture-overview__country-flag" role="img" aria-label="China" title="China">🇨🇳</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/ling-3-0-flash.webp" loading="lazy" decoding="async" width="960" height="920" alt="Figure 1: Ling 3.0 Flash" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Hybrid MoE that alternates five Kimi Delta Attention layers with one gated MLA layer.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/ling-3-0-flash/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Ling 3.0 Flash">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=ling-3-0-flash" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Ling 3.0 Flash">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/inclusionAI/Ling-3.0-flash/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="inclusionAI/Ling-3.0-flash">config.json</a> <a href="https://huggingface.co/inclusionAI/Ling-3.0-flash" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
7.875 KiB · Very low

Key detail  
Uses fine-grained diagonal KDA gating, top-8 routing over 512 experts plus one shared expert, and one MTP layer.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/mla/" class="llm-architecture-overview__concept-link">MLA</a> <a href="/llm-architecture-gallery/gated-attention/" class="llm-architecture-overview__concept-link">Gated Attention</a> <a href="/llm-architecture-gallery/hybrid-attention/" class="llm-architecture-overview__concept-link">Hybrid Attention</a> <a href="/llm-architecture-gallery/shortconv/" class="llm-architecture-overview__concept-link">ShortConv</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="/llm-architecture-gallery/mtp/" class="llm-architecture-overview__concept-link">MTP</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a>

</div>

</div>

</div>

</div>

<span id="section-76" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Kimi K3 (2.8T) <a href="#card-kimi-k3" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Kimi K3 (2.8T)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Moonshot AI <span class="llm-architecture-overview__country-flag" role="img" aria-label="China" title="China">🇨🇳</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/kimi-k3.webp" loading="lazy" decoding="async" width="960" height="885" alt="Figure 1: Kimi K3" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

2.8T sparse hybrid that combines a 3:1 KDA and Gated MLA stack with Block Attention Residuals and Stable LatentMoE. It is also native multimodal, but the figure focuses on the text portion.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/kimi-k3/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Kimi K3">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=kimi-k3" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Kimi K3">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/moonshotai/Kimi-K3/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="moonshotai/Kimi-K3">config.json</a> <a href="https://huggingface.co/moonshotai/Kimi-K3/blob/main/LICENSE" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a> <a href="https://github.com/MoonshotAI/Kimi-K3/blob/main/k3_tech_report.pdf" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
27 KiB · Low

Key detail  
Uses eight Block Attention Residual groups and Stable LatentMoE with 16 of 896 routed experts active per token.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/nope/" class="llm-architecture-overview__concept-link">NoPE</a> <a href="/llm-architecture-gallery/mla/" class="llm-architecture-overview__concept-link">MLA</a> <a href="/llm-architecture-gallery/gated-attention/" class="llm-architecture-overview__concept-link">Gated Attention</a> <a href="/llm-architecture-gallery/hybrid-attention/" class="llm-architecture-overview__concept-link">Hybrid Attention</a> <a href="/llm-architecture-gallery/shortconv/" class="llm-architecture-overview__concept-link">ShortConv</a> <a href="/llm-architecture-gallery/attention-residuals/" class="llm-architecture-overview__concept-link">Attention Residuals</a> <a href="/llm-architecture-gallery/latent-moe/" class="llm-architecture-overview__concept-link">LatentMoE</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a>

</div>

</div>

</div>

</div>

<span id="section-75" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Instella-MoE (16B-A3B) <a href="#card-instella-moe-16b-a3b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Instella-MoE (16B-A3B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by AMD <span class="llm-architecture-overview__country-flag" role="img" aria-label="United States" title="United States">🇺🇸</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/instella-moe-16b-a3b.webp" loading="lazy" decoding="async" width="960" height="821" alt="Figure 2: Instella-MoE 16B-A3B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Instella-MoE adds a sigmoid output gate to DeepSeek-style multi-head latent attention. After one dense layer, each of its 26 MoE layers uses two shared experts and six of 64 routed experts per token.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/instella-moe-16b-a3b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Instella-MoE 16B-A3B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=instella-moe-16b-a3b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Instella-MoE 16B-A3B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/amd/Instella-MoE-16B-A3B-Base/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="amd/Instella-MoE-16B-A3B-Base">Base config.json</a> <a href="https://huggingface.co/amd/Instella-MoE-16B-A3B-Base/blob/main/LICENSE" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a> <a href="https://arxiv.org/abs/2609.00791" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
28.6875 KiB (compact MLA cache) · Low

Key detail  
FarSkip-Collective feeds the full block input directly to the experts. The next layer can start attention once the attention and shared-expert outputs have been added to the residual, while the routed outputs are still being combined.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/mla/" class="llm-architecture-overview__concept-link">MLA</a> <a href="/llm-architecture-gallery/gated-attention/" class="llm-architecture-overview__concept-link">Gated Attention</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a> <a href="/llms-from-scratch/ch04/11_silu/" class="llm-architecture-overview__concept-link">SiLU</a>

</div>

</div>

</div>

</div>

<span id="section-74" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Solar Open 2 (250B) <a href="#card-solar-open-2" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Solar Open 2 (250B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Upstage <span class="llm-architecture-overview__country-flag" role="img" aria-label="South Korea" title="South Korea">🇰🇷</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/solar-open-2.webp" loading="lazy" decoding="async" width="960" height="712" alt="Figure 1: Solar Open 2" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Upstage's sparse hybrid alternates one gated GQA layer with three Kimi Delta Attention layers and reaches a 1M-token context without positional embeddings.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/solar-open-2/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Solar Open 2">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=solar-open-2" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Solar Open 2">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/upstage/Solar-Open2-250B/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="upstage/Solar-Open2-250B">config.json</a> <a href="https://huggingface.co/upstage/Solar-Open2-250B/blob/main/LICENSE" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a> <a href="https://huggingface.co/upstage/Solar-Open2-250B/blob/main/Solar_Open_2_Tech_Report.pdf" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
48 KiB · Low

Key detail  
Uses a repeating gated-GQA/KDA hybrid stack, kernel-4 ShortConv in KDA, and top-8 routing over 320 experts plus one shared expert.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/gated-attention/" class="llm-architecture-overview__concept-link">Gated Attention</a> <a href="/llm-architecture-gallery/hybrid-attention/" class="llm-architecture-overview__concept-link">Hybrid Attention</a> <a href="/llm-architecture-gallery/shortconv/" class="llm-architecture-overview__concept-link">ShortConv</a> <a href="/llm-architecture-gallery/nope/" class="llm-architecture-overview__concept-link">NoPE</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="/llms-from-scratch/ch04/11_silu/" class="llm-architecture-overview__concept-link">SiLU</a>

</div>

</div>

</div>

</div>

<span id="section-70" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Antares (1B) <a href="#card-antares-1b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Antares (1B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Cisco <span class="llm-architecture-overview__country-flag" role="img" aria-label="United States" title="United States">🇺🇸</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/antares-1b.webp" loading="lazy" decoding="async" width="923" height="960" alt="Figure 1: Antares 1B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Cisco Foundation AI's compact terminal agent uses a dense Granite 4.0 backbone and is post-trained with SFT and GRPO for vulnerability localization.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/antares-1b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Antares 1B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=antares-1b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Antares 1B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/fdtn-ai/antares-1b/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="fdtn-ai/antares-1b">config.json</a> <a href="https://cisco-foundation-ai.github.io/antares/technical-report.pdf" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
80 KiB · Moderate

Key detail  
Retains Granite 4.0's MuP scaling multipliers and tied input/output embeddings, then adds SFT and GRPO for terminal-based vulnerability localization.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a> <a href="/llms-from-scratch/ch04/11_silu/" class="llm-architecture-overview__concept-link">SiLU</a>

</div>

</div>

</div>

</div>

<span id="section-71" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Laguna S 2.1 (118B) <a href="#card-laguna-s-2-1" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Laguna S 2.1 (118B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Poolside <span class="llm-architecture-overview__country-flag" role="img" aria-label="United States" title="United States">🇺🇸</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/laguna-s-2-1.webp" loading="lazy" decoding="async" width="960" height="826" alt="Figure 1: Laguna S 2.1" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Poolside's 118B sparse MoE scales the Laguna XS recipe to 48 layers and 1M context while activating about 8B parameters per token.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/laguna-s-2-1/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Laguna S 2.1">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=laguna-s-2-1" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Laguna S 2.1">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/poolside/Laguna-S-2.1/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="poolside/Laguna-S-2.1">config.json</a> <a href="https://huggingface.co/poolside/Laguna-S-2.1/blob/main/LICENSE.md" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a> <a href="https://poolside.ai/blog/introducing-laguna-s-2-1" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
192 KiB · High

Key detail  
Uses 256 routed experts with top-10 routing plus one shared expert, a dense first layer, and per-layer query-head counts.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/qk-norm/" class="llm-architecture-overview__concept-link">QK-Norm</a> <a href="/llm-architecture-gallery/swa/" class="llm-architecture-overview__concept-link">SWA</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="/llm-architecture-gallery/attention-budgeting/" class="llm-architecture-overview__concept-link">Attention Budgeting</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a>

</div>

</div>

</div>

</div>

<span id="section-72" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Motif 3 Beta (314B) <a href="#card-motif-3-beta" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Motif 3 Beta (314B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Motif Technologies <span class="llm-architecture-overview__country-flag" role="img" aria-label="South Korea" title="South Korea">🇰🇷</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/motif-3-beta.webp" loading="lazy" decoding="async" width="960" height="798" alt="Figure 1: Motif 3 Beta" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Large sparse MoE that combines Grouped Differential Latent Attention, per-expert PolyNorm, and modified mHC in a 53-layer decoder.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/motif-3-beta/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Motif 3 Beta">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=motif-3-beta" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Motif 3 Beta">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/Motif-Technologies/Motif-3-Beta/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="Motif-Technologies/Motif-3-Beta">config.json</a> <a href="https://huggingface.co/Motif-Technologies/Motif-3-Beta/blob/main/README.md#license" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
530 KiB · Very high

Key detail  
Routes each token through 8 of 384 experts plus one shared expert, with per-expert PolyNorm and a 3:1 sliding-window/full GDLA pattern. A one-layer MTP head drafts candidate tokens for the decoder to verify.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/mla/" class="llm-architecture-overview__concept-link">MLA</a> <a href="/llm-architecture-gallery/swa/" class="llm-architecture-overview__concept-link">SWA</a> <a href="/llm-architecture-gallery/mhc/" class="llm-architecture-overview__concept-link">mHC</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="/llm-architecture-gallery/polynorm/" class="llm-architecture-overview__concept-link">PolyNorm</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a> <a href="/llm-architecture-gallery/mtp/" class="llm-architecture-overview__concept-link">MTP</a>

</div>

</div>

</div>

</div>

<span id="section-73" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Nanbeige 4.2 (3B) <a href="#card-nanbeige-4-2-3b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Nanbeige 4.2 (3B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by BOSS Zhipin <span class="llm-architecture-overview__country-flag" role="img" aria-label="China" title="China">🇨🇳</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/nanbeige-4-2-3b.webp" loading="lazy" decoding="async" width="960" height="953" alt="Figure 1: Nanbeige 4.2 3B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Compact agentic model that runs the same 22-layer dense transformer stack twice, resulting in 44 transformer blocks (layers) without duplicating the layer weights.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/nanbeige-4-2-3b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Nanbeige 4.2 3B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=nanbeige-4-2-3b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Nanbeige 4.2 3B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/Nanbeige/Nanbeige4.2-3B/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="Nanbeige/Nanbeige4.2-3B">config.json</a> <a href="https://huggingface.co/Nanbeige/Nanbeige4.2-3B/blob/main/Nanbeige42_report.pdf" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
176 KiB · High

Key detail  
Reuses the same 22-layer stack for a second pass, giving 44 block applications with 3B non-embedding parameters.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/looped-depth-sharing/" class="llm-architecture-overview__concept-link">Looped Transformer</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a> <a href="/llms-from-scratch/ch04/11_silu/" class="llm-architecture-overview__concept-link">SiLU</a>

</div>

</div>

</div>

</div>

<span id="section-69" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### BTL-3 (27B) <a href="#card-btl-3-27b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: BTL-3 (27B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Bad Theory Labs <span class="llm-architecture-overview__country-flag" role="img" aria-label="Nigeria" title="Nigeria">🇳🇬</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/btl-3-27b.webp" loading="lazy" decoding="async" width="960" height="900" alt="Figure 1: BTL-3 27B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Agent-oriented Qwen3.6-27B derivative that adds a rank-32 LoRA adapter for coding, structured tool use, and long multi-turn execution.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/btl-3-27b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for BTL-3 27B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=btl-3-27b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for BTL-3 27B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/badtheorylabs/BTL-3/blob/main/adapter_config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="badtheorylabs/BTL-3">adapter_config.json</a> <a href="https://huggingface.co/badtheorylabs/BTL-3/blob/main/LICENSE" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
64 KiB · Low

Key detail  
Retains Qwen3.6-27B's 64-layer hybrid stack while adapting its attention, DeltaNet, and FFN projections through rank-32 LoRA. The MTP head ships with the Qwen base model. BTL-3 distributes only the adapter.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/hybrid-attention/" class="llm-architecture-overview__concept-link">Hybrid Attention</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/gated-attention/" class="llm-architecture-overview__concept-link">Gated Attention</a> <a href="/llm-architecture-gallery/qk-norm/" class="llm-architecture-overview__concept-link">QK-Norm</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a> <a href="/llms-from-scratch/ch04/11_silu/" class="llm-architecture-overview__concept-link">SiLU</a>

</div>

</div>

</div>

</div>

<span id="section-68" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Inkling (975B) <a href="#card-inkling" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Inkling (975B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Thinking Machines Lab <span class="llm-architecture-overview__country-flag" role="img" aria-label="United States" title="United States">🇺🇸</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/inkling.webp" loading="lazy" decoding="async" width="960" height="888" alt="Figure 1: Inkling" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Thinking Machines Lab's native multimodal model combines a 66-layer sparse MoE decoder with a 5:1 mix of local and global GQA.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/inkling/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Inkling">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=inkling" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Inkling">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/thinkingmachines/Inkling/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="thinkingmachines/Inkling">config.json</a> <a href="https://www.apache.org/licenses/LICENSE-2.0" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a> <a href="https://thinkingmachines.ai/news/introducing-inkling/" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
484 KiB · Very high

Key detail  
Uses learned relative-position bias instead of RoPE and adds four short convolutions to each decoder layer. Thinking Machines also released eight MTP layers.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/qk-norm/" class="llm-architecture-overview__concept-link">QK-Norm</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/swa/" class="llm-architecture-overview__concept-link">SWA</a> <a href="/llm-architecture-gallery/shortconv/" class="llm-architecture-overview__concept-link">ShortConv</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="/llm-architecture-gallery/mtp/" class="llm-architecture-overview__concept-link">MTP</a>

</div>

</div>

</div>

</div>

<span id="section-67" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Soofi S (30B-A3B) <a href="#card-soofi-s-30b-a3b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Soofi S (30B-A3B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by SOOFI Consortium <span class="llm-architecture-overview__country-flag" role="img" aria-label="Germany" title="Germany">🇩🇪</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/soofi.webp" loading="lazy" decoding="async" width="960" height="868" alt="Figure 1: Soofi S 30B-A3B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

German-English base model that retrains the Nemotron 3 Nano architecture on 26.68T tokens with a fully documented data mixture.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/soofi-s-30b-a3b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Soofi S 30B-A3B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=soofi-s-30b-a3b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Soofi S 30B-A3B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/Soofi-Project/Soofi-S-Base/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="Soofi-Project/Soofi-S-Base">config.json</a> <a href="https://huggingface.co/Soofi-Project/Soofi-S-Base#license-terms-of-use" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a> <a href="https://arxiv.org/abs/2607.09424" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
6 KiB · Very low

Key detail  
Reuses the Nemotron 3 Nano architecture without modification, isolating the effect of a German-English data and training recipe.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/nope/" class="llm-architecture-overview__concept-link">NoPE</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="/llm-architecture-gallery/hybrid-attention/" class="llm-architecture-overview__concept-link">Hybrid Attention</a>

</div>

</div>

</div>

</div>

<span id="section-66" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Laguna XS 2.1 (33B) <a href="#card-laguna-xs-2-1" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Laguna XS 2.1 (33B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Poolside <span class="llm-architecture-overview__country-flag" role="img" aria-label="United States" title="United States">🇺🇸</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/laguna-xs-2-1.webp" loading="lazy" decoding="async" width="960" height="826" alt="Figure 1: Laguna XS 2.1" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Poolside's 33B Laguna refresh extends the sparse MoE architecture to 262k context while keeping about 3B parameters active per token.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/laguna-xs-2-1/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Laguna XS 2.1">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=laguna-xs-2-1" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Laguna XS 2.1">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/poolside/Laguna-XS-2.1/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="poolside/Laguna-XS-2.1">config.json</a> <a href="https://huggingface.co/poolside/Laguna-XS-2.1/blob/main/LICENSE.md" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a> <a href="https://huggingface.co/poolside/Laguna-XS-2.1" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
160 KiB · Moderate

Key detail  
Uses 256 routed experts with top-8 routing plus one shared expert, a dense first layer, and per-layer query-head counts.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/qk-norm/" class="llm-architecture-overview__concept-link">QK-Norm</a> <a href="/llm-architecture-gallery/swa/" class="llm-architecture-overview__concept-link">SWA</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="/llm-architecture-gallery/attention-budgeting/" class="llm-architecture-overview__concept-link">Attention Budgeting</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a>

</div>

</div>

</div>

</div>

<span id="section-65" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### GLM-5.2 (744B) <a href="#card-glm-5-2" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: GLM-5.2 (744B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Z.ai <span class="llm-architecture-overview__country-flag" role="img" aria-label="China" title="China">🇨🇳</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/glm-5.2.webp" loading="lazy" decoding="async" width="960" height="825" alt="Figure 1: GLM-5.2" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Long-context GLM refresh that keeps the 744B sparse MoE backbone and adds IndexShare for 1M-token DSA inference.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/glm-5-2/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for GLM-5.2">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=glm-5-2" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for GLM-5.2">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/zai-org/GLM-5.2/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="zai-org/GLM-5.2">config.json</a> <a href="https://arxiv.org/pdf/2602.15763" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
93 KiB · Moderate

Key detail  
Reuses each full DSA indexer result across the next three layers, making 1M-token sparse attention cheaper. The checkpoint includes one MTP layer.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/mla/" class="llm-architecture-overview__concept-link">MLA</a> <a href="/llm-architecture-gallery/deepseek-sparse-attention/" class="llm-architecture-overview__concept-link">DSA</a> <a href="/llm-architecture-gallery/indexshare/" class="llm-architecture-overview__concept-link">IndexShare</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a> <a href="/llm-architecture-gallery/mtp/" class="llm-architecture-overview__concept-link">MTP</a>

</div>

</div>

</div>

</div>

<span id="section-64" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### VibeThinker-3B (3B) <a href="#card-vibethinker-3b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: VibeThinker-3B (3B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Weibo <span class="llm-architecture-overview__country-flag" role="img" aria-label="China" title="China">🇨🇳</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/vibethinker-3b.webp" loading="lazy" decoding="async" width="925" height="960" alt="Figure 1: VibeThinker-3B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Qwen2.5-Coder-based dense reasoner whose gains mainly come from verifier-driven post-training rather than a new block design.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/vibethinker-3b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for VibeThinker-3B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=vibethinker-3b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for VibeThinker-3B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/WeiboAI/VibeThinker-3B/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="WeiboAI/VibeThinker-3B">config.json</a> <a href="https://huggingface.co/WeiboAI/VibeThinker-3B/blob/main/LICENSE" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a> <a href="https://arxiv.org/abs/2606.16140" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
36 KiB · Low

Key detail  
Standard Qwen2.5-Coder-style dense stack strengthened by curriculum SFT, MGPO RL, Long2Short RL, offline self-distillation, and Instruct RL.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a> <a href="/llms-from-scratch/ch04/11_silu/" class="llm-architecture-overview__concept-link">SiLU</a>

</div>

</div>

</div>

</div>

<span id="section-63" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### MiniMax M3 (428B) <a href="#card-minimax-m3-428b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: MiniMax M3 (428B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by MiniMax <span class="llm-architecture-overview__country-flag" role="img" aria-label="China" title="China">🇨🇳</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/minimax-m3.webp" loading="lazy" decoding="async" width="960" height="831" alt="Figure 1: MiniMax M3 428B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Native multimodal MiniMax model that adds sparse attention to an M2-style MoE backbone for 1M-token context.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/minimax-m3-428b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for MiniMax M3 428B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=minimax-m3-428b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for MiniMax M3 428B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/MiniMaxAI/MiniMax-M3/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="MiniMaxAI/MiniMax-M3">config.json</a> <a href="https://huggingface.co/MiniMaxAI/MiniMax-M3/blob/main/LICENSE" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a> <a href="https://arxiv.org/abs/2606.13392" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
120 KiB · Moderate

Key detail  
Uses three dense prefix layers, then 57 sparse-attention MoE layers with 128 routed experts and 4 routed plus 1 shared expert active per token. The configuration lists seven MTP modules. MiniMax omitted their weights from this release.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/qk-norm/" class="llm-architecture-overview__concept-link">QK-Norm</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a>

</div>

</div>

</div>

</div>

<span id="section-62" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Kimi K2.7 Code (1T) <a href="#card-kimi-k2-7-code" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Kimi K2.7 Code (1T)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Moonshot AI <span class="llm-architecture-overview__country-flag" role="img" aria-label="China" title="China">🇨🇳</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/kimi-k2-7-code.webp" loading="lazy" decoding="async" width="960" height="826" alt="Figure 1: Kimi K2.7 Code" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Coding-focused K2.6 successor that keeps the same 1T sparse MoE text backbone and emphasizes long-horizon software engineering agents.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/kimi-k2-7-code/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Kimi K2.7 Code">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=kimi-k2-7-code" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Kimi K2.7 Code">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/moonshotai/Kimi-K2.7-Code/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="moonshotai/Kimi-K2.7-Code">config.json</a> <a href="https://huggingface.co/moonshotai/Kimi-K2.7-Code/blob/main/LICENSE" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a> <a href="https://huggingface.co/moonshotai/Kimi-K2.7-Code" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
68.625 KiB · Low

Key detail  
Keeps the Kimi K2.5/K2.6 text architecture and shifts the release focus toward coding-agent workflows.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/mla/" class="llm-architecture-overview__concept-link">MLA</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a>

</div>

</div>

</div>

</div>

<span id="section-61" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### North Mini Code (30B-A3B) <a href="#card-north-mini-code-30b-a3b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: North Mini Code (30B-A3B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Cohere <span class="llm-architecture-overview__country-flag" role="img" aria-label="Canada" title="Canada">🇨🇦</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/north-mini-code.webp" loading="lazy" decoding="async" width="960" height="869" alt="Figure 1: North Mini Code 30B-A3B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Cohere's compact agentic coding MoE adapts the parallel Cohere2-MoE block to a 30B total, 3B active model.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/north-mini-code-30b-a3b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for North Mini Code 30B-A3B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=north-mini-code-30b-a3b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for North Mini Code 30B-A3B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/CohereLabs/North-Mini-Code-1.0/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="CohereLabs/North-Mini-Code-1.0">config.json</a> <a href="https://huggingface.co/blog/CohereLabs/introducing-north-mini-code" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
98 KiB · Moderate

Key detail  
Runs attention and MoE in parallel, with RoPE in sliding-window layers, NoPE in global layers, and top-8 routing over 128 experts.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/swa/" class="llm-architecture-overview__concept-link">SWA</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a> <a href="/llm-architecture-gallery/nope/" class="llm-architecture-overview__concept-link">NoPE</a> <a href="/llms-from-scratch/ch04/11_silu/" class="llm-architecture-overview__concept-link">SiLU</a>

</div>

</div>

</div>

</div>

<span id="section-60" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Nemotron 3 Ultra (550B-A55B) <a href="#card-nemotron-3-ultra-550b-a55b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Nemotron 3 Ultra (550B-A55B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by NVIDIA <span class="llm-architecture-overview__country-flag" role="img" aria-label="United States" title="United States">🇺🇸</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/nemotron-3-ultra-550b-a55b.webp" loading="lazy" decoding="async" width="960" height="931" alt="Figure 1: Nemotron 3 Ultra 550B-A55B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

NVIDIA's Ultra model scales the Nemotron 3 hybrid stack to 550B total parameters while keeping 55B active per token.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/nemotron-3-ultra-550b-a55b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Nemotron 3 Ultra 550B-A55B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=nemotron-3-ultra-550b-a55b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Nemotron 3 Ultra 550B-A55B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/nvidia/NVIDIA-Nemotron-3-Ultra-550B-A55B-NVFP4/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="nvidia/NVIDIA-Nemotron-3-Ultra-550B-A55B-NVFP4">config.json</a> <a href="https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-nemotron-open-model-license/" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a> <a href="https://research.nvidia.com/labs/nemotron/files/NVIDIA-Nemotron-3-Ultra-Technical-Report.pdf" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
12 KiB · Very low

Key detail  
Scales the latent-MoE hybrid to 108 layers with 48 Mamba-2, 48 latent MoE, and 12 GQA layers. Its MTP module pairs attention with an MoE block.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/nope/" class="llm-architecture-overview__concept-link">NoPE</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="/llm-architecture-gallery/hybrid-attention/" class="llm-architecture-overview__concept-link">Hybrid Attention</a> <a href="/llm-architecture-gallery/mtp/" class="llm-architecture-overview__concept-link">MTP</a>

</div>

</div>

</div>

</div>

<div class="llm-architecture-overview__heading-row">

### Gemma 4 (12B) <a href="#card-gemma-4-12b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Gemma 4 (12B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Google <span class="llm-architecture-overview__country-flag" role="img" aria-label="United States" title="United States">🇺🇸</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/gemma-4-12b.webp" loading="lazy" decoding="async" width="923" height="960" alt="Figure 59: Gemma 4 12B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Dense Gemma 4 12B Unified uses an encoder-free multimodal input path, while its text decoder keeps the 31B-style local-global attention recipe.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/gemma-4-12b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Gemma 4 12B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=gemma-4-12b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Gemma 4 12B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/google/gemma-4-12B-it/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="google/gemma-4-12B-it">config.json</a> <a href="https://developers.googleblog.com/gemma-4-12b-the-developer-guide/" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
330 KiB (compact global K=V layout) · Very high

Key detail  
Figure shows the 48-layer text decoder; the full 12B Unified model also projects audio, image, and video inputs directly into the decoder input stream.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/qk-norm/" class="llm-architecture-overview__concept-link">QK-Norm</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/swa/" class="llm-architecture-overview__concept-link">SWA</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a>

</div>

</div>

</div>

</div>

<span id="section-59" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### JetBrains Mellum2 Thinking (12B-A2.5B) <a href="#card-jetbrains-mellum2-thinking-12b-a2-5b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: JetBrains Mellum2 Thinking (12B-A2.5B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by JetBrains <span class="llm-architecture-overview__country-flag" role="img" aria-label="Czech Republic" title="Czech Republic">🇨🇿</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/mellum2.webp" loading="lazy" decoding="async" width="960" height="925" alt="Figure 1: JetBrains Mellum2 Thinking 12B-A2.5B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

JetBrains' Mellum2 Thinking is a compact reasoning-tuned sparse MoE for code and agentic workflows.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/jetbrains-mellum2-thinking-12b-a2-5b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for JetBrains Mellum2 Thinking 12B-A2.5B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=jetbrains-mellum2-thinking-12b-a2-5b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for JetBrains Mellum2 Thinking 12B-A2.5B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/JetBrains/Mellum2-12B-A2.5B-Thinking/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="JetBrains/Mellum2-12B-A2.5B-Thinking">config.json</a> <a href="https://arxiv.org/abs/2605.31268" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
56 KiB · Low

Key detail  
Uses 64 experts with 8 active per token, a 1024-token sliding window, and YaRN scaling on full-attention layers.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/swa/" class="llm-architecture-overview__concept-link">SWA</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a>

</div>

</div>

</div>

</div>

<span id="section-56" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### LFM2.5 (1.2B) <a href="#card-lfm2-5-1-2b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: LFM2.5 (1.2B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Liquid AI <span class="llm-architecture-overview__country-flag" role="img" aria-label="United States" title="United States">🇺🇸</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/lfm2-5-1-2b.webp" loading="lazy" decoding="async" width="835" height="960" alt="Figure 1: LFM2.5 1.2B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Liquid AI's 1.2B LFM2.5 model keeps the 16-layer hybrid LIV convolution and GQA stack at a wider hidden size.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/lfm2-5-1-2b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for LFM2.5 1.2B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=lfm2-5-1-2b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for LFM2.5 1.2B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/LiquidAI/LFM2.5-1.2B-Thinking/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="LiquidAI/LFM2.5-1.2B-Thinking">config.json</a> <a href="https://huggingface.co/LiquidAI/LFM2.5-1.2B-Thinking/blob/main/LICENSE" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a> <a href="https://www.liquid.ai/blog/lfm2-5-1-2b-thinking-on-device-reasoning-under-1gb" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
12 KiB · Very low

Key detail  
GQA appears in layers 3, 6, 9, 11, 13, and 15 of the 16-layer stack. Its feed-forward intermediate width is 8,192.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llms-from-scratch/ch04/11_silu/" class="llm-architecture-overview__concept-link">SiLU</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a> <a href="/llm-architecture-gallery/qk-norm/" class="llm-architecture-overview__concept-link">QK-Norm</a>

</div>

</div>

</div>

</div>

<span id="section-57" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### LFM2.5 (350M) <a href="#card-lfm2-5-350m" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: LFM2.5 (350M)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Liquid AI <span class="llm-architecture-overview__country-flag" role="img" aria-label="United States" title="United States">🇺🇸</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/lfm2-5-350m.webp" loading="lazy" decoding="async" width="835" height="960" alt="Figure 1: LFM2.5 350M" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Liquid AI's compact LFM2.5 model combines double-gated LIV convolution blocks with periodic GQA layers.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/lfm2-5-350m/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for LFM2.5 350M">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=lfm2-5-350m" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for LFM2.5 350M">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/LiquidAI/LFM2.5-350M/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="LiquidAI/LFM2.5-350M">config.json</a> <a href="https://huggingface.co/LiquidAI/LFM2.5-350M/blob/main/LICENSE" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a> <a href="https://www.liquid.ai/blog/lfm2-5-350m-no-size-left-behind" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
12 KiB · Very low

Key detail  
GQA appears in layers 3, 6, 9, 11, 13, and 15 of the 16-layer stack. The 4,608-wide feed-forward network follows each sequence mixer.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llms-from-scratch/ch04/11_silu/" class="llm-architecture-overview__concept-link">SiLU</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a> <a href="/llm-architecture-gallery/qk-norm/" class="llm-architecture-overview__concept-link">QK-Norm</a>

</div>

</div>

</div>

</div>

<span id="section-58" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### LFM2.5 (8B-A1B) <a href="#card-lfm2-5-8b-a1b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: LFM2.5 (8B-A1B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Liquid AI <span class="llm-architecture-overview__country-flag" role="img" aria-label="United States" title="United States">🇺🇸</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/lfm2-5-8b-a1b.webp" loading="lazy" decoding="async" width="862" height="960" alt="Figure 1: LFM2.5 8B-A1B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Liquid AI's sparse LFM2.5 model combines LIV convolution, GQA, and MoE routing with 4 of 32 experts active per token.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/lfm2-5-8b-a1b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for LFM2.5 8B-A1B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=lfm2-5-8b-a1b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for LFM2.5 8B-A1B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/LiquidAI/LFM2.5-8B-A1B/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="LiquidAI/LFM2.5-8B-A1B">config.json</a> <a href="https://huggingface.co/LiquidAI/LFM2.5-8B-A1B/blob/main/LICENSE" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a> <a href="https://www.liquid.ai/blog/lfm2-5-8b-a1b" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
12 KiB · Very low

Key detail  
GQA appears in layers 3, 7, 11, 15, 19, and 22. The first two feed-forward networks are dense. Later layers activate 4 of 32 experts per token.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="/llms-from-scratch/ch04/11_silu/" class="llm-architecture-overview__concept-link">SiLU</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a> <a href="/llm-architecture-gallery/qk-norm/" class="llm-architecture-overview__concept-link">QK-Norm</a>

</div>

</div>

</div>

</div>

<span id="section-55" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Command A+ (218B-A25B) <a href="#card-command-a-218b-a25b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Command A+ (218B-A25B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Cohere <span class="llm-architecture-overview__country-flag" role="img" aria-label="Canada" title="Canada">🇨🇦</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/command-a-plus.webp" loading="lazy" decoding="async" width="960" height="840" alt="Figure 1: Command A+ 218B-A25B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Cohere's open sparse MoE model scales the Command A parallel transformer block to 218B total parameters while keeping 25B active per token.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/command-a-218b-a25b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Command A+ 218B-A25B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=command-a-218b-a25b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Command A+ 218B-A25B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/CohereLabs/command-a-plus-05-2026-w4a4/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="CohereLabs/command-a-plus-05-2026-w4a4">config.json</a> <a href="https://cohere.com/blog/command-a-plus" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
128 KiB · Moderate

Key detail  
Runs attention and MoE in parallel, which Cohere reports gives similar quality to a sequential block with better throughput.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a> <a href="/llm-architecture-gallery/nope/" class="llm-architecture-overview__concept-link">NoPE</a> <a href="/llms-from-scratch/ch04/11_silu/" class="llm-architecture-overview__concept-link">SiLU</a>

</div>

</div>

</div>

</div>

<span id="section-45" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### ZAYA1-8B (8.4B) <a href="#card-zaya1-8b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: ZAYA1-8B (8.4B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Zyphra <span class="llm-architecture-overview__country-flag" role="img" aria-label="United States" title="United States">🇺🇸</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/zaya1-8b.webp" loading="lazy" decoding="async" width="960" height="953" alt="Figure 11: ZAYA1-8B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Zyphra's compact reasoning MoE pairs CCA/GQA attention updates with top-1 routed expert FFN updates to keep fewer than 1B parameters active per token.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/zaya1-8b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for ZAYA1-8B">Fact sheet</a> <a href="https://magazine.sebastianraschka.com/p/recent-developments-in-llm-architectures#%C2%A74-compressed-convolutional-attention-zaya1-8b" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">View in article</a> <a href="/llm-architecture-gallery/memory-calculator/?model=zaya1-8b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for ZAYA1-8B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/Zyphra/ZAYA1-8B/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="Zyphra/ZAYA1-8B">config.json</a> <a href="https://arxiv.org/abs/2605.05365" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
40 KiB · Low

Key detail  
Key detail is CCA/GQA attention, which performs attention in a compressed latent space while keeping a 4:1 GQA layout. Sidenote: the config lists 80 alternating layer entries, equivalent to 40 CCA/GQA attention updates paired with 40 top-1 MoE FFN updates.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/compressed-convolutional-attention/" class="llm-architecture-overview__concept-link">CCA</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a> <a href="/llms-from-scratch/ch04/11_silu/" class="llm-architecture-overview__concept-link">SiLU</a>

</div>

</div>

</div>

</div>

<span id="section-54" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Granite 4.1 (30B) <a href="#card-granite-4-1-30b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Granite 4.1 (30B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by IBM <span class="llm-architecture-overview__country-flag" role="img" aria-label="United States" title="United States">🇺🇸</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/granite-4.1.webp" loading="lazy" decoding="async" width="922" height="960" alt="Figure 1: Granite 4.1 30B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

IBM's dense 30B Granite 4.1 model keeps a straightforward long-context GQA transformer stack and improves tool calling, instruction following, and chat behavior through post-training.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/granite-4-1-30b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Granite 4.1 30B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=granite-4-1-30b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Granite 4.1 30B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/ibm-granite/granite-4.1-30b/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="ibm-granite/granite-4.1-30b">config.json</a> <a href="https://huggingface.co/blog/ibm-granite/granite-4-1" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
256 KiB · High

Key detail  
Uses a 4096-wide dense stack, 32 query heads, 8 KV heads, SwiGLU MLPs, shared input/output embeddings, and Granite-specific MuP scaling factors.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a>

</div>

</div>

</div>

</div>

<span id="section-44" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Laguna XS.2 (33B) <a href="#card-laguna-xs-2" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Laguna XS.2 (33B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Poolside <span class="llm-architecture-overview__country-flag" role="img" aria-label="United States" title="United States">🇺🇸</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/laguna-xs2.webp" loading="lazy" decoding="async" width="960" height="826" alt="Figure 9: Laguna XS.2" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Poolside's open-weight agentic coding MoE uses mixed sliding-window/global attention and activates only 3B of 33B parameters per token.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/laguna-xs-2/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Laguna XS.2">Fact sheet</a> <a href="https://magazine.sebastianraschka.com/p/recent-developments-in-llm-architectures#%C2%A73-layer-wise-attention-budgeting-laguna-xs2" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">View in article</a> <a href="/llm-architecture-gallery/memory-calculator/?model=laguna-xs-2" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Laguna XS.2">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/poolside/Laguna-XS.2/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="poolside/Laguna-XS.2">config.json</a> <a href="https://huggingface.co/poolside/Laguna-XS.2/blob/main/LICENSE.md" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a> <a href="https://poolside.ai/assets/laguna/laguna-m1-xs2-technical-report.pdf" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
160 KiB · Moderate

Key detail  
Uses per-layer query-head counts, a 512-token SWA window, sigmoid MoE routing, and one shared expert alongside the top-8 routed experts.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/qk-norm/" class="llm-architecture-overview__concept-link">QK-Norm</a> <a href="/llm-architecture-gallery/swa/" class="llm-architecture-overview__concept-link">SWA</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="/llm-architecture-gallery/attention-budgeting/" class="llm-architecture-overview__concept-link">Attention Budgeting</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a>

</div>

</div>

</div>

</div>

<span id="section-43" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### DeepSeek V4-Flash (284B) <a href="#card-deepseek-v4-flash" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: DeepSeek V4-Flash (284B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by DeepSeek <span class="llm-architecture-overview__country-flag" role="img" aria-label="China" title="China">🇨🇳</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/deepseek-v4-flash.webp" loading="lazy" decoding="async" width="960" height="774" alt="Figure 17: DeepSeek V4-Flash" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

DeepSeek's efficient V4 preview keeps the million-token architecture while reducing the MoE scale to 284B parameters and 13B active parameters.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/deepseek-v4-flash/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for DeepSeek V4-Flash">Fact sheet</a> <a href="https://magazine.sebastianraschka.com/p/recent-developments-in-llm-architectures#%C2%A75-csahca-mhc-and-compressed-attention-caches-deepseek-v4" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">View in article</a> <a href="/llm-architecture-gallery/memory-calculator/?model=deepseek-v4-flash" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for DeepSeek V4-Flash">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/deepseek-ai/DeepSeek-V4-Flash/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="deepseek-ai/DeepSeek-V4-Flash">config.json</a> <a href="https://huggingface.co/deepseek-ai/DeepSeek-V4-Flash/blob/main/LICENSE" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a> <a href="https://arxiv.org/abs/2606.19348" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
6.71875 KiB (growing global cache only) · Very low

Key detail  
Uses 256 experts, 6 routed plus 1 shared expert per token, hash-based routing, compressed attention, and the V4 MTP path.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/csa-hca/" class="llm-architecture-overview__concept-link">CSA/HCA</a> <a href="/llm-architecture-gallery/mhc/" class="llm-architecture-overview__concept-link">mHC</a> <a href="/llm-architecture-gallery/mla/" class="llm-architecture-overview__concept-link">MLA</a> <a href="/llm-architecture-gallery/deepseek-sparse-attention/" class="llm-architecture-overview__concept-link">DSA</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="/llm-architecture-gallery/mtp/" class="llm-architecture-overview__concept-link">MTP</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a>

</div>

</div>

</div>

</div>

<div class="llm-architecture-overview__heading-row">

### DeepSeek V4-Pro (1.6T) <a href="#card-deepseek-v4-pro" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: DeepSeek V4-Pro (1.6T)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by DeepSeek <span class="llm-architecture-overview__country-flag" role="img" aria-label="China" title="China">🇨🇳</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/deepseek-v4-pro.webp" loading="lazy" decoding="async" width="960" height="774" alt="Figure 17: DeepSeek V4-Pro" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

DeepSeek's flagship V4 preview scales to 1.6T parameters and introduces compressed sparse attention plus manifold-constrained hyper-connections for million-token contexts.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/deepseek-v4-pro/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for DeepSeek V4-Pro">Fact sheet</a> <a href="https://magazine.sebastianraschka.com/p/recent-developments-in-llm-architectures#%C2%A75-csahca-mhc-and-compressed-attention-caches-deepseek-v4" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">View in article</a> <a href="/llm-architecture-gallery/memory-calculator/?model=deepseek-v4-pro" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for DeepSeek V4-Pro">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/deepseek-ai/DeepSeek-V4-Pro/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="deepseek-ai/DeepSeek-V4-Pro">config.json</a> <a href="https://huggingface.co/deepseek-ai/DeepSeek-V4-Pro/blob/main/LICENSE" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a> <a href="https://arxiv.org/abs/2606.19348" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
9.6171875 KiB (growing global cache only) · Very low

Key detail  
Uses 384 experts, 6 routed plus 1 shared expert per token, hash-based routing, compressed attention caches, and the V4 MTP path.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/csa-hca/" class="llm-architecture-overview__concept-link">CSA/HCA</a> <a href="/llm-architecture-gallery/mhc/" class="llm-architecture-overview__concept-link">mHC</a> <a href="/llm-architecture-gallery/mla/" class="llm-architecture-overview__concept-link">MLA</a> <a href="/llm-architecture-gallery/deepseek-sparse-attention/" class="llm-architecture-overview__concept-link">DSA</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="/llm-architecture-gallery/mtp/" class="llm-architecture-overview__concept-link">MTP</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a>

</div>

</div>

</div>

</div>

<span id="section-52" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Ling 2.6 (1T) <a href="#card-ling-2-6-1t" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Ling 2.6 (1T)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by InclusionAI <span class="llm-architecture-overview__country-flag" role="img" aria-label="China" title="China">🇨🇳</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/ling-2-6-1t.webp" loading="lazy" decoding="async" width="960" height="944" alt="Figure 1: Ling 2.6 1T" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Ling 2.5 successor that keeps the Lightning Attention and MLA hybrid stack while adding an MTP layer for multi-token prediction.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/ling-2-6-1t/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Ling 2.6 1T">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=ling-2-6-1t" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Ling 2.6 1T">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/inclusionAI/Ling-2.6-1T/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="inclusionAI/Ling-2.6-1T">config.json</a> <a href="https://huggingface.co/inclusionAI/Ling-2.6-1T" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
11.25 KiB · Very low

Key detail  
Keeps the 7:1 linear-attention/MLA ratio and adds one multi-token-prediction layer for speculative decoding.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/mla/" class="llm-architecture-overview__concept-link">MLA</a> <a href="/llm-architecture-gallery/hybrid-attention/" class="llm-architecture-overview__concept-link">Hybrid Attention</a> <a href="/llm-architecture-gallery/mtp/" class="llm-architecture-overview__concept-link">MTP</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a>

</div>

</div>

</div>

</div>

<span id="section-53" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Tencent Hy3-preview (295B-A21B) <a href="#card-tencent-hy3-preview-295b-a21b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Tencent Hy3-preview (295B-A21B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Tencent <span class="llm-architecture-overview__country-flag" role="img" aria-label="China" title="China">🇨🇳</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/tencent-hy3.webp" loading="lazy" decoding="async" width="960" height="802" alt="Figure 1: Tencent Hy3-preview 295B-A21B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Tencent Hunyuan's 295B sparse MoE preview combines a dense first FFN layer, GQA with QK-Norm, and one extra MTP layer for faster generation.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/tencent-hy3-preview-295b-a21b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Tencent Hy3-preview 295B-A21B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=tencent-hy3-preview-295b-a21b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Tencent Hy3-preview 295B-A21B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/tencent/Hy3-preview/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="tencent/Hy3-preview">config.json</a> <a href="https://huggingface.co/tencent/Hy3-preview/blob/main/LICENSE" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a> <a href="https://www.tencent.com/en-us/articles/2202320.html" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
320 KiB · Very high

Key detail  
Uses 192 routed experts, 8 routed plus 1 shared expert active per token, sigmoid routing with expert bias, and a 3.8B MTP layer.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/qk-norm/" class="llm-architecture-overview__concept-link">QK-Norm</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="/llm-architecture-gallery/mtp/" class="llm-architecture-overview__concept-link">MTP</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a>

</div>

</div>

</div>

</div>

<span id="section-49" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Qwen3.6 (27B) <a href="#card-qwen3-6-27b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Qwen3.6 (27B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Alibaba Cloud <span class="llm-architecture-overview__country-flag" role="img" aria-label="China" title="China">🇨🇳</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/qwen3-6-27b.webp" loading="lazy" decoding="async" width="960" height="900" alt="Figure 1: Qwen3.6 27B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Dense Qwen3.6 model that keeps the Qwen3.5-style Gated DeltaNet/Gated Attention hybrid stack while replacing MoE blocks with dense FFNs.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/qwen3-6-27b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Qwen3.6 27B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=qwen3-6-27b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Qwen3.6 27B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/Qwen/Qwen3.6-27B/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="Qwen/Qwen3.6-27B">config.json</a> <a href="https://huggingface.co/Qwen/Qwen3.6-27B/blob/main/LICENSE" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a> <a href="https://qwen.ai/blog?id=qwen3.6-27b" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
64 KiB · Low

Key detail  
Uses a 64-layer dense hybrid layout with 48 DeltaNet layers and 16 full-attention layers. Qwen also released one MTP layer for speculative decoding.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/gated-attention/" class="llm-architecture-overview__concept-link">Gated Attention</a> <a href="/llm-architecture-gallery/hybrid-attention/" class="llm-architecture-overview__concept-link">Hybrid Attention</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a> <a href="/llm-architecture-gallery/mtp/" class="llm-architecture-overview__concept-link">MTP</a>

</div>

</div>

</div>

</div>

<span id="section-50" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Xiaomi MiMo-V2.5 (310B) <a href="#card-xiaomi-mimo-v2-5-310b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Xiaomi MiMo-V2.5 (310B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Xiaomi <span class="llm-architecture-overview__country-flag" role="img" aria-label="China" title="China">🇨🇳</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/xiaomi-mimo-v2-5-310b.webp" loading="lazy" decoding="async" width="960" height="959" alt="Figure 1: Xiaomi MiMo-V2.5 310B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Omnimodal sparse MoE model that extends the MiMo-V2-Flash backbone with vision and audio encoders.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/xiaomi-mimo-v2-5-310b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Xiaomi MiMo-V2.5 310B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=xiaomi-mimo-v2-5-310b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Xiaomi MiMo-V2.5 310B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/XiaomiMiMo/MiMo-V2.5/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="XiaomiMiMo/MiMo-V2.5">config.json</a> <a href="https://mimo.xiaomi.com/mimo-v2-5" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
217.5 KiB · High

Key detail  
Adds native image, video, and audio encoders to the MiMo-V2-Flash-style sparse MoE backbone with MTP support.

Implementation note  
Both sliding-window and global attention multiply the projected values by 0.707 before caching them. <span class="llm-architecture-overview__fact-sources"> <a href="https://github.com/rasbt/LLMs-from-scratch/issues/1140" target="_blank" rel="noopener noreferrer">GitHub issue #1140</a> </span>

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/swa/" class="llm-architecture-overview__concept-link">SWA</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="/llm-architecture-gallery/mtp/" class="llm-architecture-overview__concept-link">MTP</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a>

</div>

</div>

</div>

</div>

<span id="section-51" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Xiaomi MiMo-V2.5-Pro (1.02T) <a href="#card-xiaomi-mimo-v2-5-pro-1-02t" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Xiaomi MiMo-V2.5-Pro (1.02T)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Xiaomi <span class="llm-architecture-overview__country-flag" role="img" aria-label="China" title="China">🇨🇳</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/xiaomi-mimo25-pro.webp" loading="lazy" decoding="async" width="960" height="937" alt="Figure 1: Xiaomi MiMo-V2.5-Pro 1.02T" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Trillion-parameter sparse MoE model for long-horizon agentic and software-engineering tasks.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/xiaomi-mimo-v2-5-pro-1-02t/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Xiaomi MiMo-V2.5-Pro 1.02T">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=xiaomi-mimo-v2-5-pro-1-02t" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Xiaomi MiMo-V2.5-Pro 1.02T">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/XiaomiMiMo/MiMo-V2.5-Pro/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="XiaomiMiMo/MiMo-V2.5-Pro">config.json</a> <a href="https://mimo.xiaomi.com/mimo-v2-5" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
350 KiB · Very high

Key detail  
Scales the MiMo-V2.5 Pro stack to 70 layers, 384 routed experts, top-8 routing, and a 1M-token context window. Three MTP modules with dense feed-forward networks draft tokens for the main decoder.

Implementation note  
Both sliding-window and global attention multiply the projected values by 0.612 before caching them. <span class="llm-architecture-overview__fact-sources"> <a href="https://github.com/rasbt/LLMs-from-scratch/issues/1140" target="_blank" rel="noopener noreferrer">GitHub issue #1140</a> </span>

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/swa/" class="llm-architecture-overview__concept-link">SWA</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a> <a href="/llm-architecture-gallery/mtp/" class="llm-architecture-overview__concept-link">MTP</a>

</div>

</div>

</div>

</div>

<span id="section-48" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Kimi K2.6 (1T) <a href="#card-kimi-k2-6" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Kimi K2.6 (1T)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Moonshot AI <span class="llm-architecture-overview__country-flag" role="img" aria-label="China" title="China">🇨🇳</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/kimi-k2-6.webp" loading="lazy" decoding="async" width="960" height="826" alt="Figure 1: Kimi K2.6" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Native-multimodal K2.5 successor that keeps the same 1T sparse MoE backbone while targeting stronger long-horizon coding, design, and agent orchestration.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/kimi-k2-6/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Kimi K2.6">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=kimi-k2-6" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Kimi K2.6">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/moonshotai/Kimi-K2.6/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="moonshotai/Kimi-K2.6">config.json</a> <a href="https://huggingface.co/moonshotai/Kimi-K2.6/blob/main/LICENSE" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a> <a href="https://www.kimi.com/blog/kimi-k2-6.html" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
68.625 KiB · Low

Key detail  
Uses the same text architecture as Kimi K2.5, with the main change coming from the multimodal and agentic training recipe.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/mla/" class="llm-architecture-overview__concept-link">MLA</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a>

</div>

</div>

</div>

</div>

<span id="section-47" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Qwen3.6 (35B-A3B) <a href="#card-qwen3-6-35b-a3b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Qwen3.6 (35B-A3B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Alibaba Cloud <span class="llm-architecture-overview__country-flag" role="img" aria-label="China" title="China">🇨🇳</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/qwen3-6-35b-a3b.webp" loading="lazy" decoding="async" width="960" height="900" alt="Figure 1: Qwen3.6 35B-A3B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Compact Qwen3.6 open-weight MoE that keeps the Qwen3.5 hybrid Gated DeltaNet/Gated Attention recipe while activating only about 3B parameters.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/qwen3-6-35b-a3b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Qwen3.6 35B-A3B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=qwen3-6-35b-a3b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Qwen3.6 35B-A3B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/Qwen/Qwen3.6-35B-A3B/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="Qwen/Qwen3.6-35B-A3B">config.json</a> <a href="https://huggingface.co/Qwen/Qwen3.6-35B-A3B/blob/main/LICENSE" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a> <a href="https://qwen.ai/blog?id=qwen3.6-35b-a3b" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
20 KiB · Very low

Key detail  
Uses 256 experts with 8 routed plus 1 shared expert active inside a 40-layer hybrid stack. A separate MTP layer can draft tokens for the decoder to verify.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/gated-attention/" class="llm-architecture-overview__concept-link">Gated Attention</a> <a href="/llm-architecture-gallery/hybrid-attention/" class="llm-architecture-overview__concept-link">Hybrid Attention</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a> <a href="/llm-architecture-gallery/mtp/" class="llm-architecture-overview__concept-link">MTP</a>

</div>

</div>

</div>

</div>

<span id="section-46" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### GLM-5.1 (744B) <a href="#card-glm-5-1" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: GLM-5.1 (744B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Z.ai <span class="llm-architecture-overview__country-flag" role="img" aria-label="China" title="China">🇨🇳</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/glm-5-1.webp" loading="lazy" decoding="async" width="960" height="825" alt="Figure 1: GLM-5.1" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Post-trained GLM refresh that keeps the GLM-5 backbone intact but targets stronger long-horizon agentic coding.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/glm-5-1/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for GLM-5.1">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=glm-5-1" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for GLM-5.1">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/zai-org/GLM-5.1/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="zai-org/GLM-5.1">config.json</a> <a href="https://arxiv.org/pdf/2602.15763" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
107.25 KiB · Moderate

Key detail  
Architecture stays aligned with GLM-5, including its MTP-capable backbone; the main shift is post-training.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/mla/" class="llm-architecture-overview__concept-link">MLA</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="/llm-architecture-gallery/deepseek-sparse-attention/" class="llm-architecture-overview__concept-link">DSA</a> <a href="/llm-architecture-gallery/mtp/" class="llm-architecture-overview__concept-link">MTP</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a>

</div>

</div>

</div>

</div>

<div class="llm-architecture-overview__heading-row">

### Gemma 4 (26B-A4B) <a href="#card-gemma-4-26b-a4b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Gemma 4 (26B-A4B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Google <span class="llm-architecture-overview__country-flag" role="img" aria-label="United States" title="United States">🇺🇸</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/gemma-4-26b-a4b.webp" loading="lazy" decoding="async" width="960" height="842" alt="Figure 60: Gemma 4 26B-A4B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Sparse Gemma 4 variant that keeps the local:global attention backbone while swapping dense FFNs for MoE layers.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/gemma-4-26b-a4b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Gemma 4 26B-A4B">Fact sheet</a> <a href="https://magazine.sebastianraschka.com/p/the-big-llm-architecture-comparison#%C2%A723-gemma-4" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">View in article</a> <a href="/llm-architecture-gallery/memory-calculator/?model=gemma-4-26b-a4b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Gemma 4 26B-A4B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/google/gemma-4-26B-A4B-it/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="google/gemma-4-26B-A4B-it">config.json</a> <a href="https://ai.google.dev/gemma/docs/core/model_card_4" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
212.5 KiB (compact global K=V layout) · High

Key detail  
Uses 128 total experts with only 8 routed plus 1 shared expert active per token.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/qk-norm/" class="llm-architecture-overview__concept-link">QK-Norm</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/swa/" class="llm-architecture-overview__concept-link">SWA</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a>

</div>

</div>

</div>

</div>

<span id="section-22" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Gemma 4 (31B) <a href="#card-gemma-4-31b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Gemma 4 (31B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Google <span class="llm-architecture-overview__country-flag" role="img" aria-label="United States" title="United States">🇺🇸</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/gemma-4-31b.webp" loading="lazy" decoding="async" width="923" height="960" alt="Figure 58: Gemma 4 31B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Dense Gemma 4 scales the family to a 256K-context multimodal checkpoint without changing the core local-global recipe much.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/gemma-4-31b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Gemma 4 31B">Fact sheet</a> <a href="https://magazine.sebastianraschka.com/p/the-big-llm-architecture-comparison#%C2%A723-gemma-4" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">View in article</a> <a href="/llm-architecture-gallery/memory-calculator/?model=gemma-4-31b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Gemma 4 31B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/google/gemma-4-31B-it/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="google/gemma-4-31B-it">config.json</a> <a href="https://ai.google.dev/gemma/docs/core/model_card_4" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
850 KiB (compact global K=V layout) · Very high

Key detail  
Carries Gemma's unusual pre/post-norm stack into a larger 31B dense model with 256K context.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/qk-norm/" class="llm-architecture-overview__concept-link">QK-Norm</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/swa/" class="llm-architecture-overview__concept-link">SWA</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a>

</div>

</div>

</div>

</div>

<span id="section-42" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Gemma 4 (E2B) <a href="#card-gemma-4-e2b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Gemma 4 (E2B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Google <span class="llm-architecture-overview__country-flag" role="img" aria-label="United States" title="United States">🇺🇸</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/gemma-4-e2b.webp" loading="lazy" decoding="async" width="960" height="935" alt="Figure 2: Gemma 4 E2B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Smallest Gemma 4 edge model keeps the family's hybrid attention stack and adds native audio on a phone-scale multimodal footprint. Uses per-layer embeddings, which add small layer-specific token vectors without scaling the full compute path, so its compute footprint is closer to 2.3B than a full 5.1B dense model.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/gemma-4-e2b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Gemma 4 E2B">Fact sheet</a> <a href="https://magazine.sebastianraschka.com/p/recent-developments-in-llm-architectures#%C2%A71-reusing-kv-tensors-across-layers-to-shrink-the-cache-gemma-4" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">View in article</a> <a href="https://github.com/rasbt/LLMs-from-scratch/blob/main/ch05/17_gemma4/standalone-gemma4-plus-kvcache.ipynb" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">From scratch</a> <a href="/llm-architecture-gallery/memory-calculator/?model=gemma-4-e2b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Gemma 4 E2B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/google/gemma-4-E2B-it/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="google/gemma-4-E2B-it">config.json</a> <a href="https://ai.google.dev/gemma/docs/core/model_card_4" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
18 KiB · Very low

Key detail  
The first 15 layers have a 6,144-wide GELU MLP. The final 20 reuse earlier KV tensors and double the MLP width to 12,288.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/qk-norm/" class="llm-architecture-overview__concept-link">QK-Norm</a> <a href="/llm-architecture-gallery/swa/" class="llm-architecture-overview__concept-link">SWA</a> <a href="/llm-architecture-gallery/kv-sharing/" class="llm-architecture-overview__concept-link">KV Sharing</a> <a href="/llm-architecture-gallery/per-layer-embeddings/" class="llm-architecture-overview__concept-link">PLE</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a>

</div>

</div>

</div>

</div>

<div class="llm-architecture-overview__heading-row">

### Gemma 4 (E4B) <a href="#card-gemma-4-e4b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Gemma 4 (E4B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Google <span class="llm-architecture-overview__country-flag" role="img" aria-label="United States" title="United States">🇺🇸</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/gemma-4-e4b.webp" loading="lazy" decoding="async" width="922" height="960" alt="Figure 2: Gemma 4 E4B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Larger Gemma 4 edge variant keeps the same multimodal hybrid recipe but doubles width and KV heads for a stronger 128K mobile checkpoint. Uses per-layer embeddings, which add small layer-specific token vectors without scaling the full compute path, so its compute footprint is closer to 4.5B than a full 8B dense model.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/gemma-4-e4b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Gemma 4 E4B">Fact sheet</a> <a href="https://magazine.sebastianraschka.com/p/recent-developments-in-llm-architectures#%C2%A71-reusing-kv-tensors-across-layers-to-shrink-the-cache-gemma-4" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">View in article</a> <a href="https://github.com/rasbt/LLMs-from-scratch/blob/main/ch05/17_gemma4/standalone-gemma4-plus-kvcache.ipynb" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">From scratch</a> <a href="/llm-architecture-gallery/memory-calculator/?model=gemma-4-e4b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Gemma 4 E4B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/google/gemma-4-E4B-it/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="google/gemma-4-E4B-it">config.json</a> <a href="https://ai.google.dev/gemma/docs/core/model_card_4" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
56 KiB · Low

Key detail  
The first 24 layers produce the KV cache for all 42 layers. Each layer uses 2 KV heads and a 10,240-wide GELU MLP.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/qk-norm/" class="llm-architecture-overview__concept-link">QK-Norm</a> <a href="/llm-architecture-gallery/swa/" class="llm-architecture-overview__concept-link">SWA</a> <a href="/llm-architecture-gallery/kv-sharing/" class="llm-architecture-overview__concept-link">KV Sharing</a> <a href="/llm-architecture-gallery/per-layer-embeddings/" class="llm-architecture-overview__concept-link">PLE</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a>

</div>

</div>

</div>

</div>

<span id="section-41" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### MiniMax M2.7 (230B) <a href="#card-minimax-m2-7-230b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: MiniMax M2.7 (230B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by MiniMax <span class="llm-architecture-overview__country-flag" role="img" aria-label="China" title="China">🇨🇳</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/minimax-m2-7-230b.webp" loading="lazy" decoding="async" width="960" height="953" alt="Figure 1: MiniMax M2.7 230B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Agent-focused 230B follow-up built for self-evolution, agent harnesses, and productivity workflows.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/minimax-m2-7-230b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for MiniMax M2.7 230B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=minimax-m2-7-230b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for MiniMax M2.7 230B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/MiniMaxAI/MiniMax-M2.7/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="MiniMaxAI/MiniMax-M2.7">config.json</a> <a href="https://huggingface.co/MiniMaxAI/MiniMax-M2.7/blob/main/LICENSE" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a> <a href="https://arxiv.org/abs/2605.26494" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
248 KiB · High

Key detail  
The checkpoint retains M2.5's 62-layer sparse MoE backbone. MiniMax omitted the weights for the three MTP modules listed in the configuration.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/qk-norm/" class="llm-architecture-overview__concept-link">QK-Norm</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a>

</div>

</div>

</div>

</div>

<span id="section-39" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Mistral Small 4 (119B) <a href="#card-mistral-small-4" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Mistral Small 4 (119B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Mistral AI <span class="llm-architecture-overview__country-flag" role="img" aria-label="France" title="France">🇫🇷</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/mistral-small-4.webp" loading="lazy" decoding="async" width="960" height="838" alt="Figure 1: Mistral Small 4" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Multimodal Mistral Small refresh that jumps from the older dense 24B stack to an MLA-based sparse MoE design.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/mistral-small-4/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Mistral Small 4">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=mistral-small-4" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Mistral Small 4">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/mistralai/Mistral-Small-4-119B-2603/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="mistralai/Mistral-Small-4-119B-2603">config.json</a> <a href="https://mistral.ai/news/mistral-small-4" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
22.5 KiB · Very low

Key detail  
Uses 128 experts with 4 routed plus 1 shared expert active per token while unifying instruct, reasoning, and vision.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/mla/" class="llm-architecture-overview__concept-link">MLA</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a>

</div>

</div>

</div>

</div>

<span id="section-40" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Nemotron 3 Nano (4B) <a href="#card-nemotron-3-nano-4b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Nemotron 3 Nano (4B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by NVIDIA <span class="llm-architecture-overview__country-flag" role="img" aria-label="United States" title="United States">🇺🇸</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/nemotron-3-nano-4b.webp" loading="lazy" decoding="async" width="934" height="960" alt="Figure 1: Nemotron 3 Nano 4B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Compact on-device hybrid that compresses Nemotron Nano 9B v2 into a mostly Mamba-2 stack with only four attention layers.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/nemotron-3-nano-4b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Nemotron 3 Nano 4B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=nemotron-3-nano-4b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Nemotron 3 Nano 4B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/nvidia/NVIDIA-Nemotron-3-Nano-4B-BF16/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="nvidia/NVIDIA-Nemotron-3-Nano-4B-BF16">config.json</a> <a href="https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-nemotron-open-model-license/" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a> <a href="https://huggingface.co/blog/nvidia/nemotron-3-nano-4b" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
16 KiB · Very low

Key detail  
Its 17 feed-forward blocks apply an up-projection, squared ReLU, and a down-projection. The separate Mamba-2 blocks have their own gate.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/nope/" class="llm-architecture-overview__concept-link">NoPE</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/hybrid-attention/" class="llm-architecture-overview__concept-link">Hybrid Attention</a>

</div>

</div>

</div>

</div>

<span id="section-21" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Nemotron 3 Super (120B-A12B) <a href="#card-nemotron-3-super-120b-a12b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Nemotron 3 Super (120B-A12B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by NVIDIA <span class="llm-architecture-overview__country-flag" role="img" aria-label="United States" title="United States">🇺🇸</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/nemotron-3-super-120b-a12b.webp" loading="lazy" decoding="async" width="941" height="960" alt="Figure 51.3: Nemotron 3 Super 120B-A12B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

The Super variant scales up Nano and adds both latent experts and native speculative decoding support.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/nemotron-3-super-120b-a12b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Nemotron 3 Super 120B-A12B">Fact sheet</a> <a href="https://magazine.sebastianraschka.com/p/the-big-llm-architecture-comparison#%C2%A7182-nemotron-3-super" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">View in article</a> <a href="/llm-architecture-gallery/memory-calculator/?model=nemotron-3-super-120b-a12b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Nemotron 3 Super 120B-A12B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/nvidia/NVIDIA-Nemotron-3-Super-120B-A12B-BF16/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="nvidia/NVIDIA-Nemotron-3-Super-120B-A12B-BF16">config.json</a> <a href="https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-nemotron-open-model-license/" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a> <a href="https://research.nvidia.com/labs/nemotron/files/NVIDIA-Nemotron-3-Super-Technical-Report.pdf" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
8 KiB · Very low

Key detail  
Adds latent-space MoE and shared-weight MTP for fast inference.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/nope/" class="llm-architecture-overview__concept-link">NoPE</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/latent-moe/" class="llm-architecture-overview__concept-link">LatentMoE</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="/llm-architecture-gallery/hybrid-attention/" class="llm-architecture-overview__concept-link">Hybrid Attention</a> <a href="/llm-architecture-gallery/mtp/" class="llm-architecture-overview__concept-link">MTP</a>

</div>

</div>

</div>

</div>

<span id="section-32" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Sarvam (105B) <a href="#card-sarvam-105b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Sarvam (105B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Sarvam AI <span class="llm-architecture-overview__country-flag" role="img" aria-label="India" title="India">🇮🇳</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/sarvam-105b.webp" loading="lazy" decoding="async" width="960" height="798" alt="Figure 38: Sarvam 105B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Larger Sarvam variant keeps the sparse MoE layout but switches from GQA to MLA.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/sarvam-105b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Sarvam 105B">Fact sheet</a> <a href="https://magazine.sebastianraschka.com/p/a-dream-of-spring-for-open-weight#%C2%A7update-1-sarvam-30b-and-105b-mar-6-2026" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">View in article</a> <a href="/llm-architecture-gallery/memory-calculator/?model=sarvam-105b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Sarvam 105B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/sarvamai/sarvam-105b/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="sarvamai/sarvam-105b">config.json</a> <a href="https://www.sarvam.ai/blogs/sarvam-30b-105b" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
36 KiB · Low

Key detail  
Large vocabulary and strong Indic language support carried into the larger MLA-based sparse MoE variant.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/nope/" class="llm-architecture-overview__concept-link">NoPE</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/mla/" class="llm-architecture-overview__concept-link">MLA</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a>

</div>

</div>

</div>

</div>

<span id="section-31" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Sarvam (30B) <a href="#card-sarvam-30b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Sarvam (30B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Sarvam AI <span class="llm-architecture-overview__country-flag" role="img" aria-label="India" title="India">🇮🇳</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/sarvam-30b.webp" loading="lazy" decoding="async" width="960" height="811" alt="Figure 38: Sarvam 30B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Reasoning-oriented Indian-language sparse MoE that keeps GQA at the smaller size.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/sarvam-30b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Sarvam 30B">Fact sheet</a> <a href="https://magazine.sebastianraschka.com/p/a-dream-of-spring-for-open-weight#%C2%A7update-1-sarvam-30b-and-105b-mar-6-2026" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">View in article</a> <a href="/llm-architecture-gallery/memory-calculator/?model=sarvam-30b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Sarvam 30B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/sarvamai/sarvam-30b/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="sarvamai/sarvam-30b">config.json</a> <a href="https://www.sarvam.ai/blogs/sarvam-30b-105b" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
19 KiB · Very low

Key detail  
Large vocabulary and strong Indic language support paired with a reasoning-focused sparse MoE design.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/qk-norm/" class="llm-architecture-overview__concept-link">QK-Norm</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a>

</div>

</div>

</div>

</div>

<span id="section-30" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Qwen3.5 (397B) <a href="#card-qwen3-5-397b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Qwen3.5 (397B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Alibaba Cloud <span class="llm-architecture-overview__country-flag" role="img" aria-label="China" title="China">🇨🇳</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/qwen3-5-397b.webp" loading="lazy" decoding="async" width="960" height="900" alt="Figure 31: Qwen3.5 397B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Mainline Qwen refresh that brings the Next-style hybrid attention into the flagship series.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/qwen3-5-397b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Qwen3.5 397B">Fact sheet</a> <a href="https://magazine.sebastianraschka.com/p/a-dream-of-spring-for-open-weight#%C2%A78-qwen35-and-the-continuation-of-hybrid-attention" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">View in article</a> <a href="https://github.com/rasbt/LLMs-from-scratch/tree/main/ch05/16_qwen3.5" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">From scratch</a> <a href="/llm-architecture-gallery/memory-calculator/?model=qwen3-5-397b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Qwen3.5 397B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/Qwen/Qwen3.5-397B-A17B/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="Qwen/Qwen3.5-397B-A17B">config.json</a> <a href="https://huggingface.co/Qwen/Qwen3.5-397B-A17B/blob/main/LICENSE" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
30 KiB · Low

Key detail  
Turns the former Qwen3-Next side branch into the new core design with 512 experts and 17B active parameters. The checkpoint includes one MTP layer for speculative decoding.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/gated-attention/" class="llm-architecture-overview__concept-link">Gated Attention</a> <a href="/llm-architecture-gallery/hybrid-attention/" class="llm-architecture-overview__concept-link">Hybrid Attention</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a> <a href="/llm-architecture-gallery/mtp/" class="llm-architecture-overview__concept-link">MTP</a>

</div>

</div>

</div>

</div>

<span id="section-29" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Ling 2.5 (1T) <a href="#card-ling-2-5-1t" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Ling 2.5 (1T)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by InclusionAI <span class="llm-architecture-overview__country-flag" role="img" aria-label="China" title="China">🇨🇳</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/ling-2-5-1t.webp" loading="lazy" decoding="async" width="960" height="923" alt="Figure 32: Ling 2.5 1T" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Trillion-parameter long-context model that swaps DeltaNet for Lightning Attention.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/ling-2-5-1t/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Ling 2.5 1T">Fact sheet</a> <a href="https://magazine.sebastianraschka.com/p/a-dream-of-spring-for-open-weight#%C2%A79-ant-groups-ling-25-1t-with-lightning-attention" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">View in article</a> <a href="/llm-architecture-gallery/memory-calculator/?model=ling-2-5-1t" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Ling 2.5 1T">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/inclusionAI/Ling-2.5-1T/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="inclusionAI/Ling-2.5-1T">config.json</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
11.25 KiB · Very low

Key detail  
Uses a 7:1 linear-attention/MLA ratio and a much larger 63B active path.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/mla/" class="llm-architecture-overview__concept-link">MLA</a> <a href="/llm-architecture-gallery/hybrid-attention/" class="llm-architecture-overview__concept-link">Hybrid Attention</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a>

</div>

</div>

</div>

</div>

<span id="section-28" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Tiny Aya (3.35B) <a href="#card-tiny-aya-3-35b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Tiny Aya (3.35B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Cohere <span class="llm-architecture-overview__country-flag" role="img" aria-label="Canada" title="Canada">🇨🇦</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/tiny-aya-3-35b.webp" loading="lazy" decoding="async" width="960" height="934" alt="Figure 35: Tiny Aya 3.35B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Compact multilingual model from Cohere with a rare parallel transformer block.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/tiny-aya-3-35b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Tiny Aya 3.35B">Fact sheet</a> <a href="https://magazine.sebastianraschka.com/p/a-dream-of-spring-for-open-weight#%C2%A710-tiny-aya-a-335b-model-with-strong-multilingual-support" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">View in article</a> <a href="https://github.com/rasbt/LLMs-from-scratch/tree/main/ch05/15_tiny-aya" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">From scratch</a> <a href="/llm-architecture-gallery/memory-calculator/?model=tiny-aya-3-35b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Tiny Aya 3.35B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/CohereLabs/tiny-aya-base/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="CohereLabs/tiny-aya-base">config.json</a> <a href="https://arxiv.org/pdf/2603.11510" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
72 KiB · Low

Key detail  
Runs attention and the MLP in parallel while mixing RoPE with NoPE.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/nope/" class="llm-architecture-overview__concept-link">NoPE</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/swa/" class="llm-architecture-overview__concept-link">SWA</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a>

</div>

</div>

</div>

</div>

<span id="section-27" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### MiniMax-M2.5 (230B) <a href="#card-minimax-m2-5-230b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: MiniMax-M2.5 (230B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by MiniMax <span class="llm-architecture-overview__country-flag" role="img" aria-label="China" title="China">🇨🇳</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/minimax-m2-5-230b.webp" loading="lazy" decoding="async" width="960" height="953" alt="Figure 26: MiniMax M2.5 230B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Popular 230B coder that opts for a classic architecture instead of the newer hybrid-attention ideas.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/minimax-m2-5-230b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for MiniMax M2.5 230B">Fact sheet</a> <a href="https://magazine.sebastianraschka.com/p/a-dream-of-spring-for-open-weight#%C2%A76-minimax-m25-a-strong-coder-with-only-230b-parameters" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">View in article</a> <a href="/llm-architecture-gallery/memory-calculator/?model=minimax-m2-5-230b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for MiniMax M2.5 230B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/MiniMaxAI/MiniMax-M2.5/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="MiniMaxAI/MiniMax-M2.5">config.json</a> <a href="https://arxiv.org/abs/2605.26494" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
248 KiB · High

Key detail  
The full-attention backbone uses 10B active parameters per token. The configuration lists three MTP modules, and the released checkpoint omits their weights.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/qk-norm/" class="llm-architecture-overview__concept-link">QK-Norm</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/swa/" class="llm-architecture-overview__concept-link">SWA</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a>

</div>

</div>

</div>

</div>

<div class="llm-architecture-overview__heading-row">

### GLM-5 (744B) <a href="#card-glm-5-744b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: GLM-5 (744B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Z.ai <span class="llm-architecture-overview__country-flag" role="img" aria-label="China" title="China">🇨🇳</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/glm-5-744b.webp" loading="lazy" decoding="async" width="960" height="825" alt="Figure 56: GLM-5 744B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Huge GLM refresh that adopts both MLA and DeepSeek Sparse Attention for flagship-scale inference.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/glm-5-744b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for GLM-5 744B">Fact sheet</a> <a href="https://magazine.sebastianraschka.com/p/the-big-llm-architecture-comparison#%C2%A721-glm-5" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">View in article</a> <a href="/llm-architecture-gallery/memory-calculator/?model=glm-5-744b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for GLM-5 744B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/zai-org/GLM-5/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="zai-org/GLM-5">config.json</a> <a href="https://arxiv.org/pdf/2602.15763" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
107.25 KiB · Moderate

Key detail  
Bigger than GLM-4.7, with more experts, fewer layers, and DeepSeek-style MTP.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/mla/" class="llm-architecture-overview__concept-link">MLA</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="/llm-architecture-gallery/deepseek-sparse-attention/" class="llm-architecture-overview__concept-link">DSA</a> <a href="/llm-architecture-gallery/mtp/" class="llm-architecture-overview__concept-link">MTP</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a>

</div>

</div>

</div>

</div>

<div class="llm-architecture-overview__heading-row">

### Nanbeige 4.1 (3B) <a href="#card-nanbeige-4-1-3b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Nanbeige 4.1 (3B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by BOSS Zhipin <span class="llm-architecture-overview__country-flag" role="img" aria-label="China" title="China">🇨🇳</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/nanbeige-4-1-3b.webp" loading="lazy" decoding="async" width="955" height="960" alt="Figure 29: Nanbeige 4.1 3B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Small on-device oriented model that stays close to Llama 3.2 while nudging the scaling choices.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/nanbeige-4-1-3b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Nanbeige 4.1 3B">Fact sheet</a> <a href="https://magazine.sebastianraschka.com/p/a-dream-of-spring-for-open-weight#%C2%A77-nanbeige-41-3b-a-strong-llama-3-successor" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">View in article</a> <a href="/llm-architecture-gallery/memory-calculator/?model=nanbeige-4-1-3b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Nanbeige 4.1 3B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/Nanbeige/Nanbeige4.1-3B/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="Nanbeige/Nanbeige4.1-3B">config.json</a> <a href="https://arxiv.org/pdf/2602.13367" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
64 KiB · Low

Key detail  
Llama-like stack without tying input embeddings to the output layer.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a>

</div>

</div>

</div>

</div>

<span id="section-26" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Step 3.5 Flash (196B) <a href="#card-step-3-5-flash-196b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Step 3.5 Flash (196B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by StepFun <span class="llm-architecture-overview__country-flag" role="img" aria-label="China" title="China">🇨🇳</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/step-3-5-flash-196b.webp" loading="lazy" decoding="async" width="960" height="834" alt="Figure 12: Step 3.5 Flash 196B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Throughput-oriented MoE model that stays competitive with much larger DeepSeek-style systems.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/step-3-5-flash-196b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Step 3.5 Flash 196B">Fact sheet</a> <a href="https://magazine.sebastianraschka.com/p/a-dream-of-spring-for-open-weight#%C2%A73-stepfuns-step-35-flash-good-performance-at-great-tokenssec-throughput" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">View in article</a> <a href="/llm-architecture-gallery/memory-calculator/?model=step-3-5-flash-196b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Step 3.5 Flash 196B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/stepfun-ai/Step-3.5-Flash/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="stepfun-ai/Step-3.5-Flash">config.json</a> <a href="https://arxiv.org/pdf/2602.10604" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
180 KiB · High

Key detail  
Uses MTP-3 during both training and inference for unusually high throughput.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/swa/" class="llm-architecture-overview__concept-link">SWA</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="/llm-architecture-gallery/mtp/" class="llm-architecture-overview__concept-link">MTP</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a>

</div>

</div>

</div>

</div>

<span id="section-38" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### LongCat-Flash-Lite (68.5B-A3B) <a href="#card-longcat-flash-lite-68-5b-a3b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: LongCat-Flash-Lite (68.5B-A3B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Meituan <span class="llm-architecture-overview__country-flag" role="img" aria-label="China" title="China">🇨🇳</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/longcat-flash-lite-68-5b-a3b.webp" loading="lazy" decoding="async" width="879" height="960" alt="Figure 1: LongCat-Flash-Lite 68.5B-A3B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Meituan's LongCat-Next text backbone is a lightweight MoE that shifts a large share of parameters into N-gram embeddings while keeping sparse inference around 3B active parameters.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/longcat-flash-lite-68-5b-a3b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for LongCat-Flash-Lite 68.5B-A3B">Fact sheet</a> <a href="/llm-architecture-gallery/memory-calculator/?model=longcat-flash-lite-68-5b-a3b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for LongCat-Flash-Lite 68.5B-A3B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/meituan-longcat/LongCat-Flash-Lite/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="meituan-longcat/LongCat-Flash-Lite">config.json</a> <a href="https://arxiv.org/abs/2601.21204" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
31.5 KiB · Low

Key detail  
Uses N-gram embedding expansion, Shortcut MoE routing over 256 routed plus 128 zero/identity experts, and top-k 12 expert choices per token. One MTP layer can draft tokens for speculative decoding.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/mla/" class="llm-architecture-overview__concept-link">MLA</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a> <a href="/llms-from-scratch/ch04/11_silu/" class="llm-architecture-overview__concept-link">SiLU</a> <a href="/llm-architecture-gallery/mtp/" class="llm-architecture-overview__concept-link">MTP</a>

</div>

</div>

</div>

</div>

<span id="section-20" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Arcee AI Trinity Large (400B) <a href="#card-arcee-ai-trinity-large-400b" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Arcee AI Trinity Large (400B)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Arcee AI <span class="llm-architecture-overview__country-flag" role="img" aria-label="United States" title="United States">🇺🇸</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/arcee-ai-trinity-large-400b.webp" loading="lazy" decoding="async" width="960" height="866" alt="Figure 53: Arcee AI Trinity Large 400B" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Arcee's flagship blends several efficiency tricks into a DeepSeek-like coarse MoE design; the AA score shown here refers to the Trinity Large Thinking checkpoint.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/arcee-ai-trinity-large-400b/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Arcee AI Trinity Large 400B">Fact sheet</a> <a href="https://magazine.sebastianraschka.com/p/the-big-llm-architecture-comparison#%C2%A720-arcee-ai-trinity-large" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">View in article</a> <a href="/llm-architecture-gallery/memory-calculator/?model=arcee-ai-trinity-large-400b" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Arcee AI Trinity Large 400B">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/arcee-ai/Trinity-Large-Base/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="arcee-ai/Trinity-Large-Base">config.json</a> <a href="https://arxiv.org/pdf/2602.17004" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
240 KiB · High

Key detail  
Combines QK-Norm, RoPE+NoPE, sandwich norm, and a coarse-grained MoE.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/qk-norm/" class="llm-architecture-overview__concept-link">QK-Norm</a> <a href="/llm-architecture-gallery/nope/" class="llm-architecture-overview__concept-link">NoPE</a> <a href="/llm-architecture-gallery/gqa/" class="llm-architecture-overview__concept-link">GQA</a> <a href="/llm-architecture-gallery/swa/" class="llm-architecture-overview__concept-link">SWA</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="/llm-architecture-gallery/gated-attention/" class="llm-architecture-overview__concept-link">Gated Attention</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a>

</div>

</div>

</div>

</div>

<span id="section-25" class="llm-architecture-overview__section-anchor" aria-hidden="true"></span>

<div class="llm-architecture-overview__heading-row">

### Kimi K2.5 (1T) <a href="#card-kimi-k2-5" class="llm-architecture-overview__title-permalink heading-anchor-link" aria-label="Link to gallery card: Kimi K2.5 (1T)"><img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<span class="llm-architecture-overview__company"> by Moonshot AI <span class="llm-architecture-overview__country-flag" role="img" aria-label="China" title="China">🇨🇳</span> </span>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/architectures/thumbnails/kimi-k2-5.webp" loading="lazy" decoding="async" width="960" height="826" alt="Figure 8: Kimi K2.5" /> </span>

<div class="llm-architecture-overview__body">

<div class="llm-architecture-overview__fact-sheet">

Native-multimodal Moonshot flagship that keeps the K2/DeepSeek-style MoE layout and pushes native context to 256k.

<div class="llm-architecture-overview__title-meta">

<a href="/llm-architecture-gallery/models/kimi-k2-5/" class="llm-architecture-overview__title-meta-link" data-card-fact-sheet="" aria-label="Fact sheet for Kimi K2.5">Fact sheet</a> <a href="https://magazine.sebastianraschka.com/p/a-dream-of-spring-for-open-weight#%C2%A72-moonshot-ais-kimi-k25-a-deepseek-like-model-at-a-1-trillion-parameter-scale" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">View in article</a> <a href="/llm-architecture-gallery/memory-calculator/?model=kimi-k2-5" class="llm-architecture-overview__title-meta-link" aria-label="Estimate memory for Kimi K2.5">Estimate memory</a>

Show details

</div>

<div class="llm-architecture-overview__title-meta" card-sources="">

<a href="https://huggingface.co/moonshotai/Kimi-K2.5/blob/main/config.json" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer" title="moonshotai/Kimi-K2.5">config.json</a> <a href="https://huggingface.co/moonshotai/Kimi-K2.5/blob/main/LICENSE" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">License</a> <a href="https://arxiv.org/pdf/2602.02276" class="llm-architecture-overview__title-meta-link" target="_blank" rel="noopener noreferrer">Tech report</a>

</div>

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

KV cache / token (bf16) <a href="/llm-architecture-gallery/kv-cache-calculations/" class="llm-architecture-overview__fact-term-link" aria-label="Explain the KV cache per token bf16 calculation">info</a>  
68.625 KiB · Low

Key detail  
Keeps the 384-expert K2 backbone, but adds multimodal capabilities (not shown) and doubles the native context length.

<div class="llm-architecture-overview__concepts">

Related concepts

<div class="llm-architecture-overview__concepts-links">

<a href="/llms-from-scratch/ch04/09_rmsnorm/" class="llm-architecture-overview__concept-link">RMSNorm</a> <a href="/llm-architecture-gallery/mla/" class="llm-architecture-overview__concept-link">MLA</a> <a href="/llm-architecture-gallery/moe/" class="llm-architecture-overview__concept-link">MoE</a> <a href="https://magazine.sebastianraschka.com/p/understanding-positional-embeddings" class="llm-architecture-overview__concept-link">RoPE</a>

</div>

</div>

</div>

</div>

<span class="llm-architecture-overview__media"> <img src="/llm-architecture-gallery/images/older-architectures.webp" loading="lazy" decoding="async" width="672" height="672" /> <span id="older-architectures-label">Load older architectures</span> </span> <span class="llm-architecture-overview__body"> <span id="older-architectures-count" class="llm-architecture-overview__title">39 models released before 2026</span> </span>

</div>

</div>

<div class="section llm-architecture-meta-analysis" aria-labelledby="architecture-meta-analysis">

## Architecture statistics<a href="#architecture-meta-analysis" class="heading-anchor-link" aria-label="Link to section: Architecture statistics"> <img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<div class="llm-architecture-meta-analysis__links">

[Active parameter ratio](/llm-architecture-gallery/active-parameter-ratio/)\
What percentage of the parameters in each MoE or hybrid model is active per token?

[Attention mechanism distribution](/llm-architecture-gallery/attention-mechanism-distribution/)\
How many models use GQA, MLA, or sliding window attention? Which ones?

</div>

</div>

<div class="section cite-share" aria-labelledby="cite-share-heading">

## Cite / Share<a href="#cite-share-heading" class="heading-anchor-link" aria-label="Link to section: Cite / Share"> <img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<div class="cite-share__grid">

<div class="cite-share__panel">

Canonical URL

<https://sebastianraschka.com/llm-architecture-gallery/>

</div>

<div class="cite-share__panel">

Short Description

A curated LLM Architecture Gallery with model architecture figures, compact fact sheets, source links, implementation links, and comparison tools for modern language models.

</div>

<div class="cite-share__panel cite-share__panel--wide">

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

</div>

<div class="cite-share__panel cite-share__panel--wide">

Suggested Share Text

LLM Architecture Gallery by Sebastian Raschka: https://sebastianraschka.com/llm-architecture-gallery/

</div>

</div>

</div>

<div class="section llm-architecture-support" aria-labelledby="support-project-heading">

<div class="llm-architecture-support__header">

<div class="llm-architecture-support__header-copy">

## Support this project<a href="#support-project-heading" class="heading-anchor-link" aria-label="Link to section: Support this project"> <img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

Your support helps me maintain and expand the gallery. The downloads below are a thank-you for paid Ahead of AI subscribers.

</div>

<figure class="llm-architecture-support__poster">
<img src="/llm-architecture-gallery/images/poster/redbubble-1-320w.webp" srcset="/llm-architecture-gallery/images/poster/redbubble-1-320w.webp 320w, /llm-architecture-gallery/images/poster/redbubble-1-640w.webp 640w" sizes="(max-width: 600px) 220px, 180px" loading="lazy" decoding="async" width="320" height="211" alt="Preview of a printed LLM Architecture Gallery poster" />
</figure>

</div>

<div class="llm-architecture-support__downloads">

### <img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIiB2aWV3Ym94PSIwIDAgMjQgMjQiIGFyaWEtaGlkZGVuPSJ0cnVlIiBmb2N1c2FibGU9ImZhbHNlIj48cGF0aCBkPSJNMTkgM0g1YTIgMiAwIDAgMC0yIDJ2MTRhMiAyIDAgMCAwIDIgMmgxNGEyIDIgMCAwIDAgMi0yVjVhMiAyIDAgMCAwLTItMnptMCAxNkg1VjVoMTR2MTR6bS05LjUtN2ExLjUgMS41IDAgMSAwIDAtMyAxLjUgMS41IDAgMCAwIDAgM3ptLTMgNWgxMWwtMy41LTQuNS0yLjUgMy0xLjc1LTIuMUw2LjUgMTd6IiAvPjwvc3ZnPg==" class="fa site-icon" /> Architecture images

Download all diagrams and use the poster builder to make your own poster.

<a href="https://magazine.sebastianraschka.com/perks" class="llm-architecture-support__button" target="_blank" rel="noopener noreferrer">Download Images</a>

### <img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIiB2aWV3Ym94PSIwIDAgMjQgMjQiIGFyaWEtaGlkZGVuPSJ0cnVlIiBmb2N1c2FibGU9ImZhbHNlIj48cGF0aCBkPSJNMTQgMkg2YTIgMiAwIDAgMC0yIDJ2MTZhMiAyIDAgMCAwIDIgMmgxMmEyIDIgMCAwIDAgMi0yVjhsLTYtNnptNCAxOEg2VjRoN3Y1aDV2MTF6TTkuNCAxMy42IDcuOCAxNS4ybDEuNiAxLjYgMS4xLTEuMS0uNS0uNS41LS41LTEuMS0xLjF6bTUuMiAwLTEuMSAxLjEuNS41LS41LjUgMS4xIDEuMSAxLjYtMS42LTEuNi0xLjZ6IiAvPjwvc3ZnPg==" class="fa site-icon" /> Model metadata

Download model specs as YAML, including KV-cache element counts and BF16 sizes per token.

<a href="https://magazine.sebastianraschka.com/perks" class="llm-architecture-support__button" target="_blank" rel="noopener noreferrer">Download Metadata</a>

</div>

<div class="llm-architecture-support__newsletter-copy">

### Ahead of AI

Articles on LLMs, architecture changes, and AI research.

</div>

<a href="https://magazine.sebastianraschka.com/subscribe" class="llm-architecture-support__button llm-architecture-support__button--secondary" target="_blank" rel="noopener noreferrer">Subscribe</a>

</div>

</div>

<div class="llm-architecture-zoom__backdrop" zoom-close="">

</div>

<div class="llm-architecture-zoom__dialog">

<div class="llm-architecture-zoom__header">

## Architecture preview<a href="#llm-architecture-zoom-title" class="heading-anchor-link" aria-label="Link to section: Architecture preview"> <img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

<div class="llm-architecture-zoom__actions">

<a href="#" class="llm-architecture-zoom__article-link" target="_blank" rel="noopener noreferrer" data-zoom-article-link="">View in article</a>

<span aria-hidden="true">×</span>

</div>

</div>

<div class="llm-architecture-zoom__body">

<img src="data:image/gif;base64,R0lGODlhAQABAAAAACwAAAAAAQABAAA=" data-zoom-image="" loading="lazy" decoding="async" alt="Architecture preview" />

</div>

</div>

</div>

</div>

</div>
