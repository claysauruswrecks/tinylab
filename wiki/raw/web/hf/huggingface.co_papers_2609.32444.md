---
source_url: https://huggingface.co/papers/2609.32444
ingested: 2026-12-28
kind: web-capture
title: "Rethinking Training-Inference Mismatch in LLM Reinforcement Learning: Where It Arises and How to Correct It"
sha256: a17ee4ab80325ff3ef2c8f39868667198cd35267eea069bccee852dd97c99045
---
[Papers](https://huggingface.co/papers)

# Rethinking Training-Inference Mismatch in LLM Reinforcement Learning: Where It Arises and How to Correct It

## Abstract

Calibrated importance sampling addresses training-inference probability mismatches in reinforcement learning with verifiable rewards by truncating logit displacements based on token confidence, reducing variance while controlling bias.

[thinkingmachines/Inkling-Small](https://huggingface.co/thinkingmachines/Inkling-Small)

We study training-inference mismatch in [reinforcement learning with verifiable rewards](https://huggingface.co/papers?q=reinforcement%20learning%20with%20verifiable%20rewards) (RLVR) for large language models, where rollouts are sampled by an inference engine while gradients are computed by a training engine, and the two engines assign different probabilities to the same tokens. To account for this discrepancy in policy updates, we introduce [calibrated importance sampling](https://huggingface.co/papers?q=calibrated%20importance%20sampling) (CIS). CIS is motivated by an empirically supported [logit-displacement](https://huggingface.co/papers?q=logit-displacement) characterization that expresses the mismatch as an additive displacement varepsilon\_t in log-odds, determined by the per-logit perturbation before the softmax, whose distribution is approximately invariant to token confidence. This characterization motivates a confidence-aware truncation: large positive displacements are truncated at a single constant threshold, which maps back to an importance-ratio cap that tightens as token confidence increases. Theoretically, we show that CIS replaces the unbounded second moment that governs the error of exact [importance sampling](https://huggingface.co/papers?q=importance%20sampling) with a term bounded by a constant, at the cost of a bias controlled by the truncated excess. In evaluation across three [mixture-of-experts](https://huggingface.co/papers?q=mixture-of-experts) models and five mathematical reasoning benchmarks, CIS achieves the highest five-benchmark average on all three models among the evaluated baselines. Diagnostic analyses show that CIS places less truncation bias on low-confidence tokens than truncated [importance sampling](https://huggingface.co/papers?q=importance%20sampling), while upward clipping of small importance weights reduces held-out accuracy.

### Community

👋 Hi everyone! We introduce **Calibrated Importance Sampling (CIS)** to address training–inference mismatch in LLM reinforcement learning.

🔍 **Why it matters:** Even with identical model weights, inference and training engines can assign different token probabilities. Fixed importance-ratio thresholds conflate this discrepancy with token confidence.

💡 **Our approach:** Characterize mismatch in log-odds space and derive a confidence-aware truncation rule—tighter caps for high-confidence tokens, with less truncation bias on low-confidence tokens.

📊 **Key results:** CIS achieves the highest average accuracy among evaluated baselines on each of **three MoE models across five mathematical reasoning benchmarks**, supported by theoretical analysis and empirical diagnostics.

💻 **Code:** [https://github.com/kzhao5/CIS-RL](https://github.com/kzhao5/CIS-RL)

We welcome questions and feedback!

Get this paper in your agent:

`hf papers read 2609.32444` ## Don't have the latest CLI?

`curl -LsSf https://hf.co/cli/install.sh | bash` ## Models citing this paper 0

No model linking this paper

## Datasets citing this paper 0

No dataset linking this paper

### Spaces citing this paper 0

No Space linking this paper
