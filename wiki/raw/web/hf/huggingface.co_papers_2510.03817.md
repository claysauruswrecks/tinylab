---
source_url: https://huggingface.co/papers/2510.03817
ingested: 2026-12-28
kind: web-capture
title: "TROLL: Trust Regions improve Reinforcement Learning for Large Language Models"
sha256: 57999ed0e6b61da8b749aa91e896623c0e9c9100430ec265029bafed2ad9cf19
---
[Papers](https://huggingface.co/papers)

# TROLL: Trust Regions improve Reinforcement Learning for Large Language Models

## Abstract

A novel discrete differentiable trust region projection replaces PPO-like clipping in on-policy RL for LLMs, improving training stability and performance.

[Qwen/Qwen2.5-Coder-32B-Instruct](https://huggingface.co/Qwen/Qwen2.5-Coder-32B-Instruct)

On-policy [Reinforcement Learning](https://huggingface.co/papers?q=Reinforcement%20Learning) (RL) with [PPO-like clip objectives](https://huggingface.co/papers?q=PPO-like%20clip%20objectives) has
become the standard choice for [reward-based fine-tuning](https://huggingface.co/papers?q=reward-based%20fine-tuning) of large language
models (LLMs). Although recent work has explored improved estimators of
[advantages](https://huggingface.co/papers?q=advantages) and [normalization](https://huggingface.co/papers?q=normalization), the clipping mechanism itself has remained
untouched. Originally introduced as a proxy for principled KL-based trust
regions, clipping is a crude approximation that often causes unstable updates
and suboptimal performance. We replace the clip objective with a novel discrete
differentiable trust region projection, which provides principled token-level
KL constraints. The projection operates on a sparse subset of the model's most
important [token logits](https://huggingface.co/papers?q=token%20logits) to balance computational cost and projection
effectiveness. Our approach, Trust Region Optimization for Large Language
Models ([TROLL](https://huggingface.co/papers?q=TROLL)), serves as a direct replacement for PPO-like clipping during
training and does not alter the model's inference behavior. Across datasets,
model families, and advantage-estimation methods, [TROLL](https://huggingface.co/papers?q=TROLL) consistently
outperforms PPO-like clipping in terms of [training speed](https://huggingface.co/papers?q=training%20speed), stability, and final
success rates.

Get this paper in your agent:

`hf papers read 2510.03817` ## Don't have the latest CLI?

`curl -LsSf https://hf.co/cli/install.sh | bash` ## Models citing this paper 0

No model linking this paper

## Datasets citing this paper 1

### Spaces citing this paper 0

No Space linking this paper

## Collections including this paper 0

No Collection including this paper

[collection](https://huggingface.co/new-collection)to link it from this page.
