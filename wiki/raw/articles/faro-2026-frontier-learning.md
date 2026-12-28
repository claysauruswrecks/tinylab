---
title: Frontier Learning source card
created: 2026-10-06
updated: 2026-10-06
type: summary
tags: [llm, reinforcement-learning, grpo, curriculum, procedural-generation]
sources: [raw/articles/faro-2026-frontier-learning.md]
confidence: high
sha256: a6369867f5cf3d319971067d774440609474e3c2e6a106bfb85a91124e6762de
ingested: 2026-10-06
---

# Frontier Learning source card

## See Also

- [[architecture-search-methodology]]
- [[verifiable-reasoning-curriculum]]
- [[eliciting-invented-reasoning-traces]]


Primary source: Robin Faro, Shyam Sundhar Ramesh, Ilija Bogunovic, Aurelien Lucchi. *Frontier Learning: Training LLM Reasoners at the Edge of Capability*. arXiv:2609.35426, submitted 2026-09-28. Categories: cs.LG, cs.AI, cs.CL. [abs](https://arxiv.org/abs/2609.35426) · [html](https://arxiv.org/html/2609.35426v1) · [pdf](https://arxiv.org/pdf/2609.35426) · [doi](https://doi.org/10.48550/arXiv.2609.35426). Announcement thread: [@robinfaro13, 2026-10-02](https://x.com/robinfaro13/status/2105967412684247291).

Claim: fixed-pool GRPO post-training goes stale because the GRPO advantage is zero on groups that are all-correct or all-wrong. Frontier learning searches the parameter space of a procedural generator online, scores levels by a regret that is positive only in the mixed-success band, and keeps a buffer of those levels via priority, mutation, and exploration.

Do not treat the HTML summarizer's GRPO citation as authoritative. The algorithm used is Group Relative Policy Optimization from Shao et al., DeepSeekMath ([arXiv:2402.03300](https://arxiv.org/abs/2402.03300)), with PPO-style clipping from Schulman et al. 2017 ([arXiv:1707.06347](https://arxiv.org/abs/1707.06347)). Generators are Reasoning Gym ([arXiv:2505.24760](https://arxiv.org/abs/2505.24760), [repo](https://github.com/open-thought/reasoning-gym)).
