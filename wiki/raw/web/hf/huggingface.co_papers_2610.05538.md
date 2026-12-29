---
source_url: https://huggingface.co/papers/2610.05538
ingested: 2026-12-28
kind: web-capture
title: "LiFT: Loop Flow Transformers"
sha256: fd7b5e273e000a7a7ea57cb5eb7eb62fa33bfba5e6293ec3a1a95d54332c69fb
---
## Abstract

Loop Flow Transformers scale computation by repeatedly applying a shared diffusion transformer core with continuous-depth regression targets, improving image generation efficiency and quality without added parameters.

[thinkingmachines/Inkling-Small](https://huggingface.co/thinkingmachines/Inkling-Small)

We introduce [Loop Flow Transformers](https://huggingface.co/papers?q=Loop%20Flow%20Transformers) (LiFT), a family of looped generative models that scales computation by repeatedly applying a shared [Diffusion Transformer](https://huggingface.co/papers?q=Diffusion%20Transformer) (DiT) core, with only light changes to the standard architecture. Rather than asking every [recurrent step](https://huggingface.co/papers?q=recurrent%20step) for the final prediction, LiFT trains each step with a single [regression target](https://huggingface.co/papers?q=regression%20target): a point on a straight path from the model's initial estimate to the [flow-matching](https://huggingface.co/papers?q=flow-matching) target. Because we index these targets by a [continuous depth coordinate](https://huggingface.co/papers?q=continuous%20depth%20coordinate), a trained model can loop far beyond its training depth with no retraining, early exits, or other modifications. In our experiments, these longer rollouts improve generation, so inference computation can grow without adding parameters. On ImageNet at 256x256, LiFT-L/2 achieves an [FID](https://huggingface.co/papers?q=FID) 3.34 points lower than our dense DiT-XL/2 baseline while using approximately 60% fewer parameters, 32% fewer training FLOPs, and 52% fewer inference FLOPs.

### Community

Introducing LiFT: Loop Flow Transformers

This is an automated message from the [Librarian Bot](https://huggingface.co/librarian-bots). I found the following papers similar to this paper.

The following papers were recommended by the Semantic Scholar API

- [An End-to-End Latent-Rollout Approach for Pushing Few-Step ImageNet-$256$ Generation to FID $1.11$ without Fr'echet Losses](https://huggingface.co/papers/2609.32376) (2026)
- [Improving Test-Time Scaling with Adaptive Looped Transformers](https://huggingface.co/papers/2609.35748) (2026)
- [Shared Weights, Selected Computations: How Looped Transformers Route What Each Loop Does](https://huggingface.co/papers/2609.39892) (2026)
- [Looped Diffusion Transformer](https://huggingface.co/papers/2609.40305) (2026)
- [LoopVAE: Recurrent Depth Across Scales for Visual Tokenization](https://huggingface.co/papers/2609.11516) (2026)
- [Decoding Looped Transformers Better for (Almost) Free](https://huggingface.co/papers/2610.02185) (2026)
- [Loop Dropout: Regularizing Shared Updates in Looped Language Models](https://huggingface.co/papers/2609.34218) (2026)

Please give a thumbs up to this comment if you found it helpful!

If you want recommendations for any Paper on Hugging Face checkout [this](https://huggingface.co/spaces/librarian-bots/recommend_similar_papers) Space

You can directly ask Librarian Bot for paper recommendations by tagging it in a comment: `@librarian-bot recommend`

Get this paper in your agent:

`hf papers read 2610.05538` ## Don't have the latest CLI?

`curl -LsSf https://hf.co/cli/install.sh | bash` ## Models citing this paper 0

No model linking this paper

## Datasets citing this paper 0

No dataset linking this paper

### Spaces citing this paper 0

No Space linking this paper
