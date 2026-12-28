---
source_url: https://sebastianraschka.com/llm-architecture-gallery/looped-depth-sharing/
ingested: 2026-12-28
kind: web-capture
sha256: 09f9a10c1b7548a4662007c6d1d1f144585b9f4aac6b6d1cd344bb1c3538cb77
---
<div id="main-content" class="page-content" role="main" tabindex="-1">

<div class="wrapper">

<div class="post">

<div class="post-header">

# Looped Transformer

</div>

<div class="architecture-concept">

<div class="section architecture-concept__intro">

<div class="architecture-concept__intro-copy">

The main idea in a looped transformer is that it applies the same layers (i.e., the transformer block) several times. The looped transformer method is often also called recurrent depth or looped depth sharing. In a sense, it’s like a regular transformer, where the hidden states from one pass become the inputs to the next but some of the layers get reused.

Each layer in the loop has its own weights and reuses them on every pass. To count how many decoder layers a token goes through, we can split the decoder into three parts.

<div class="language-text highlighter-rouge">

<div class="highlight">

``` highlight
layer applications = layers before the loop
                   + (layers in the loop × passes)
                   + layers after the loop
```

</div>

</div>

When the entire decoder repeats, the first and last terms are both zero.

With the additional number of layers that the hidden states pass through, the activation memory and KV-cache memory also grow with the number of passes, depending on the implementation. So, the looped depth, in a sense, changes the trade-off between parameter count and computation.

The basic idea goes back to the 2018 [Universal Transformers paper](https://arxiv.org/abs/1807.03819), in which the researchers combined a recurrent transition with adaptive halting at individual token positions. The later [Ouro paper](https://arxiv.org/abs/2510.25741) by ByteDance then explicitly places LoopLMs in this line of work. And modern looped transformers then reuse the same general depth-wise weight-sharing idea, but with different looping and exit mechanisms.

For instance, two 2025 papers also follow-up on the Universal Transformer. First, the [Recurrent Depth paper](https://arxiv.org/abs/2502.05171) explored scaling test-time computation by unrolling a recurrent block to additional depths. Then, [Mixture-of-Recursions paper](https://arxiv.org/abs/2507.10524) added token-level routing so that different token positions can receive different recursive depths. The aforementioned Ouro followed in October 2025, while another model, Nanbeige 4.2 (2026), simplifies the looped transformer idea by repeating the same 22-layer stack without specific routing or stopping strategies.

</div>

<div class="architecture-concept__actions">

<a href="/llm-architecture-gallery/" class="architecture-concept__link">Architecture gallery</a> <a href="https://arxiv.org/abs/1807.03819" class="architecture-concept__link">Universal Transformers paper</a> <a href="https://arxiv.org/abs/2510.25741" class="architecture-concept__link">Ouro paper</a>

</div>

</div>

<figure class="architecture-concept__figure">
<img src="/llm-architecture-gallery/images/architectures/nanbeige-4-2-3b.webp" loading="eager" fetchpriority="high" decoding="async" width="2683" height="2664" alt="Nanbeige 4.2 architecture with a loop around the shared 22-layer transformer stack" />
<figcaption><strong>Figure 1.</strong> Nanbeige 4.2 sends the hidden states through the same 22-layer stack twice. The green return path shows the second pass through the shared weights.</figcaption>
</figure>

<div class="architecture-concept__fact-strip">

<div class="architecture-concept__fact">

What is shared

The transformer-layer weights are reused across passes

</div>

<div class="architecture-concept__fact">

Effective depth

Nanbeige 4.2 reaches 44 block applications; Ouro-Thinking 2.6B reaches 192 at four passes

</div>

<div class="architecture-concept__fact">

Example architectures

[Nanbeige 4.2 3B](/llm-architecture-gallery/models/nanbeige-4-2-3b/) · [Ouro-Thinking 2.6B](/llm-architecture-gallery/models/ouro-thinking-2-6b/) · [Dory1.0 4B](/llm-architecture-gallery/models/dory1-0-4b/) and [Dory2.0 4B](/llm-architecture-gallery/models/dory2-0-4b/) · [Inkling 2 Mini](/llm-architecture-gallery/models/inkling-2-mini/) · [GLM-5.4](/llm-architecture-gallery/models/glm-5-4/)

</div>

</div>

<div class="section architecture-concept__section">

## Two fixed passes in Nanbeige 4.2<a href="#two-fixed-passes-in-nanbeige-42" class="heading-anchor-link" aria-label="Link to section: Two fixed passes in Nanbeige 4.2"> <img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

[Nanbeige 4.2 3B](/llm-architecture-gallery/models/nanbeige-4-2-3b/), shown in the figure above, is the newer but simpler looped transformer example in the gallery. Nanbeige sends the hidden states through the same 22-layer transformer stack twice. This gives 44 block applications from 22 distinct layers, with a fixed two-pass execution path.

Section 2.1 of the [Nanbeige 4.2 technical report](https://huggingface.co/Nanbeige/Nanbeige4.2-3B/blob/main/Nanbeige42_report.pdf) says that two passes gave the best trade-off and retained about 75% of the token efficiency of a standard architecture. The researchers tried adding additional passes, but they found that it provided little benefit in terms of modeling performance (or training loss) while making training slower and more expensive.

</div>

<div class="section architecture-concept__section">

## Four passes and a learned exit gate in Ouro<a href="#four-passes-and-a-learned-exit-gate-in-ouro" class="heading-anchor-link" aria-label="Link to section: Four passes and a learned exit gate in Ouro"> <img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

The [Ouro paper](https://arxiv.org/abs/2510.25741) extends the same basic mechanism with a maximum recurrent depth of four and a learned exit gate, which makes it closer to the original Universal Transformers idea.

Concretely, the [Ouro-Thinking 2.6B](/llm-architecture-gallery/models/ouro-thinking-2-6b/) example that is included in the gallery has 48 distinct transformer blocks. Its released configuration sets `total_ut_steps` to 4, giving one initial pass plus three repeats through the shared stack. That corresponds to an effective192 transformer-block applications.

The training objective evaluates the intermediate representation after every pass and learns a probability distribution over exits from steps 1 through 4. At inference time, the paper’s Q-exit rule selects the first step where the cumulative exit probability crosses a chosen threshold. A lower threshold favors earlier exits, while a threshold of 1 uses all four passes.

There is an implementation detail worth separating from the paper’s early-exit description. The released [Hugging Face implementation](https://huggingface.co/ByteDance/Ouro-2.6B-Thinking/blob/main/modeling_ouro.py), at this time of writing, has not implemented this exit gating (yet) and computes every configured pass first and stores the intermediate hidden states and gate scores. It then selects one of those representations or forms a weighted output. With the default `total_ut_steps: 4` and `early_exit_threshold: 1.0`, all four passes are computed and the fourth representation is selected. Reducing `total_ut_steps` lowers the executed depth. Changing only the threshold currently changes which already-computed representation supplies the output.

The [model card](https://huggingface.co/ByteDance/Ouro-2.6B-Thinking) lists 24 layers in its architecture table. However, the released [`config.json`](https://huggingface.co/ByteDance/Ouro-2.6B-Thinking/blob/main/config.json) sets `num_hidden_layers` to 48, and the implementation instantiates that 48-layer stack. The gallery therefore uses 48 distinct layers and 192 block applications for the four-pass configuration.

</div>

<figure class="architecture-concept__figure">
<img src="/llm-architecture-gallery/images/architectures/ouro-2-6b.webp" loading="lazy" decoding="async" width="2915" height="2664" alt="Ouro-Thinking 2.6B architecture showing four passes through a shared 48-layer transformer stack and a learned exit gate" />
<figcaption><strong>Figure 2.</strong> Ouro-Thinking 2.6B reuses its 48-layer stack four times in the released configuration. The green return path denotes the three repeated passes, and the gate scores the representation produced after each pass.</figcaption>
</figure>

<div class="section architecture-concept__section">

## Models that repeat their middle layers<a href="#models-that-repeat-their-middle-layers" class="heading-anchor-link" aria-label="Link to section: Models that repeat their middle layers"> <img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

[Dory1.0 4B](/llm-architecture-gallery/models/dory1-0-4b/) applies 8 input blocks, repeats a shared 20-block core, and finishes with 8 output blocks. Its default two passes give `8 + 20 × 2 + 8 = 56` block applications from 36 distinct blocks. Before each pass through the core, it adds the input-stack output to the current state and applies L2 normalization. The blocks use normalized GPT (nGPT) residual updates and gated grouped-query attention.

The [released configuration](https://huggingface.co/nvidia/NVIDIA-Nemotron-Labs-Dory1.0-4B-BF16/blob/main/config.json) counts attention and feed-forward sublayers separately, so its `num_hidden_layers: 72` corresponds to 36 attention-plus-feed-forward blocks. The loop count can be changed at inference time.

[Dory2.0 4B](/llm-architecture-gallery/models/dory2-0-4b/) has 52 layers. How can a token go through 124 layers then? The first and last 14 layers run once each. We can run the 24 layers in between up to four times, which gives us `14 + (24 × 4) + 14 = 124` layer applications.

Inkling 2 Mini has 24 distinct decoder layers. It runs layers 1–6 once, layers 7–18 three times, and layers 19–24 once. Each token therefore goes through `6 + (12 × 3) + 6 = 48` layer applications. [Inkling 2 Mini figure](/llm-architecture-gallery/models/inkling-2-mini/) · [Thinking Machines Lab release](https://thinkingmachines.ai/news/inkling-2-mini/)

GLM-5.4 has 78 distinct decoder layers. It runs layers 1–26 once, layers 27–54 twice, and layers 55–78 once. That gives `26 + (28 × 2) + 24 = 106` layer applications. [GLM-5.4 figure](/llm-architecture-gallery/models/glm-5-4/) · [Z.ai release](https://z.ai/blog/glm-5.4)

</div>

<div class="section architecture-concept__section">

## Fixed loops versus token-level routing<a href="#fixed-loops-versus-token-level-routing" class="heading-anchor-link" aria-label="Link to section: Fixed loops versus token-level routing"> <img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

The gallery examples repeat a shared stack for each token. Nanbeige uses two passes through its full stack, while Dory repeats its middle stack. Ouro trains an exit distribution over the representations produced by passes 1 through 4, although its released implementation computes all configured passes before selecting an output.

[Mixture-of-Recursions](https://arxiv.org/abs/2507.10524) uses a finer-grained approach. Its router assigns different recursion depths to individual token positions. Tokens that remain active continue through deeper recursions, while other tokens skip those computations. This also lets the model restrict attention computation and KV caching at deeper recursions to the active tokens. The potential compute and memory savings therefore come with additional routing and cache-management complexity.

I cover and explain more of this in the video linked below.

</div>

<div class="section architecture-concept__section">

## Looped Transformers and the KV cache<a href="#looped-transformers-and-the-kv-cache" class="heading-anchor-link" aria-label="Link to section: Looped Transformers and the KV cache"> <img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iZmEgc2l0ZS1pY29uIGhlYWRpbmctYW5jaG9yLWxpbmtfX2ljb24iIHZpZXdib3g9IjAgMCAyNCAyNCIgYXJpYS1oaWRkZW49InRydWUiIGZvY3VzYWJsZT0iZmFsc2UiPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjIuMjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZD0iTTkgMTVsNi02TTExIDdsMy0zYTQuMjUgNC4yNSAwIDAgMSA2IDZsLTMgM003IDExbC0zIDNhNC4yNSA0LjI1IDAgMCAwIDYgNmwzLTMiIC8+PC9zdmc+" class="fa site-icon heading-anchor-link__icon" /></a>

The shared transformer weights do not guarantee a single shared KV cache. Ouro’s released implementation assigns a separate cache index to every layer-pass combination. With four passes, 48 layers, 16 KV heads, and a head dimension of 128, this comes to `1.5 MiB/token` in bf16. The full calculation is on the [KV-cache calculation page](/llm-architecture-gallery/kv-cache-calculations/).

The Ouro paper reports that all four caches are needed during prompt prefilling. During autoregressive decoding, reusing only the final pass’s cache reduced memory by 4 times with little performance loss in the reported experiments. This cache-reuse optimization is an additional inference strategy. It is separate from sharing the transformer weights and is not the default behavior of the released Hugging Face implementation.

</div>

<figure class="video-embed">
<div class="video-embed__frame">
<div class="iframe">
<div id="player">

</div>
<div class="player-unavailable">
<h1 id="an-error-occurred." class="message">An error occurred.</h1>
<div class="submessage">
Unable to execute JavaScript.
</div>
</div>
</div>
</div>
<figcaption>For a longer explanation of recurrent depth and looped transformers, see my video below.</figcaption>
</figure>

<div class="section architecture-concept__sources">

Sources

<div class="architecture-concept__source-links">

<a href="https://arxiv.org/abs/1807.03819" class="architecture-concept__link">Dehghani et al. (2018), <em>Universal Transformers</em></a> <a href="https://arxiv.org/abs/2502.05171" class="architecture-concept__link">Geiping et al. (2025), <em>Scaling up Test-Time Compute with Latent Reasoning</em></a> <a href="https://arxiv.org/abs/2507.10524" class="architecture-concept__link">Bae et al. (2025), <em>Mixture-of-Recursions</em></a> <a href="https://arxiv.org/abs/2510.25741" class="architecture-concept__link">Zhu et al. (2025), <em>Scaling Latent Reasoning via Looped Language Models</em></a> <a href="https://huggingface.co/Nanbeige/Nanbeige4.2-3B/blob/main/Nanbeige42_report.pdf" class="architecture-concept__link">Nanbeige 4.2 technical report</a> <a href="https://huggingface.co/Nanbeige/Nanbeige4.2-3B/blob/main/config.json" class="architecture-concept__link">Nanbeige 4.2 configuration</a> <a href="https://huggingface.co/ByteDance/Ouro-2.6B-Thinking" class="architecture-concept__link">Ouro-2.6B-Thinking model card</a> <a href="https://huggingface.co/ByteDance/Ouro-2.6B-Thinking/blob/main/config.json" class="architecture-concept__link">Ouro-2.6B-Thinking configuration</a> <a href="https://huggingface.co/ByteDance/Ouro-2.6B-Thinking/blob/main/modeling_ouro.py" class="architecture-concept__link">Ouro-2.6B-Thinking implementation</a> <a href="https://huggingface.co/nvidia/NVIDIA-Nemotron-Labs-Dory1.0-4B-BF16" class="architecture-concept__link">Dory1.0-4B model card</a> <a href="https://research.nvidia.com/labs/nemotron/dory2.0/" class="architecture-concept__link">Dory2.0 4B architecture and training</a> <a href="/llm-architecture-gallery/kv-cache-calculations/" class="architecture-concept__link">KV cache / token gallery calculations</a>

</div>

</div>

<div class="architecture-concept__actions">

<a href="/llm-architecture-gallery/" class="architecture-concept__link">Back to architecture gallery</a>

</div>

</div>

<img src="https://sebastianraschka.com/images/reasoning-from-scratch-images/cover-small.webp" loading="lazy" decoding="async" width="84" height="105" /> Build a Reasoning Model (From Scratch)

If you’d like to support my work as an independent researcher, consider [picking up a copy on Amazon](https://amzn.to/4aAKiFY). I cover inference-time scaling techniques and reinforcement learning with verifiable rewards (RLVR).

</div>

</div>

</div>
