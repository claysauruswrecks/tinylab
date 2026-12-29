---
source_url: https://huggingface.co/papers/2406.00244
ingested: 2026-12-28
kind: web-capture
title: "Controlling Large Language Model Agents with Entropic Activation Steering"
sha256: 0006216c6b03824f160efbee3658b0d815a9b64b0c587394113ac9bde6838a17
---
[Papers](https://huggingface.co/papers)

# Controlling Large Language Model Agents with Entropic Activation Steering

## Abstract

EAST, an activation steering method, increases the entropy of LLM agents' action distributions, enhancing exploration during sequential decision-making tasks.

[Qwen/Qwen2.5-Coder-32B-Instruct](https://huggingface.co/Qwen/Qwen2.5-Coder-32B-Instruct)

The generality of [pretrained large language models](https://huggingface.co/papers?q=pretrained%20large%20language%20models) (LLMs) has prompted
increasing interest in their use as [in-context learning](https://huggingface.co/papers?q=in-context%20learning) agents. To be
successful, such agents must form beliefs about how to achieve their goals
based on limited interaction with their environment, resulting in uncertainty
about the best action to take at each step. In this paper, we study how LLM
agents form and act on these beliefs by conducting experiments in controlled
[sequential decision-making tasks](https://huggingface.co/papers?q=sequential%20decision-making%20tasks). To begin, we find that [LLM agents](https://huggingface.co/papers?q=LLM%20agents) are
[overconfident](https://huggingface.co/papers?q=overconfident): They draw strong conclusions about what to do based on
insufficient evidence, resulting in inadequately explorative behavior. We dig
deeper into this phenomenon and show how it emerges from a collapse in the
entropy of the action distribution implied by sampling from the LLM. We then
demonstrate that existing [token-level sampling techniques](https://huggingface.co/papers?q=token-level%20sampling%20techniques) are by themselves
insufficient to make the agent explore more. Motivated by this fact, we
introduce [Entropic Activation Steering](https://huggingface.co/papers?q=Entropic%20Activation%20Steering) ([EAST](https://huggingface.co/papers?q=EAST)), an activation steering method
for in-context [LLM agents](https://huggingface.co/papers?q=LLM%20agents). [EAST](https://huggingface.co/papers?q=EAST) computes a steering vector as an
[entropy-weighted combination](https://huggingface.co/papers?q=entropy-weighted%20combination) of [representations](https://huggingface.co/papers?q=representations), and uses it to manipulate an
LLM agent's uncertainty over actions by intervening on its activations during
the forward pass. We show that [EAST](https://huggingface.co/papers?q=EAST) can reliably increase the entropy in an LLM
agent's actions, causing more explorative behavior to emerge. Finally, [EAST](https://huggingface.co/papers?q=EAST)
modifies the [subjective uncertainty](https://huggingface.co/papers?q=subjective%20uncertainty) an LLM agent expresses, paving the way to
interpreting and controlling how [LLM agents](https://huggingface.co/papers?q=LLM%20agents) represent uncertainty about their
decisions.

Get this paper in your agent:

`hf papers read 2406.00244` ## Don't have the latest CLI?

`curl -LsSf https://hf.co/cli/install.sh | bash` ## Models citing this paper 0

No model linking this paper

## Datasets citing this paper 0

No dataset linking this paper

### Spaces citing this paper 0

No Space linking this paper
