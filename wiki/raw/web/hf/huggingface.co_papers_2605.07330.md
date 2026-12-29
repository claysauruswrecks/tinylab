---
source_url: https://huggingface.co/papers/2605.07330
ingested: 2026-12-28
kind: web-capture
title: "SparseRL-Sync: Lossless Weight Synchronization with ~100x Less Communication"
sha256: 1acb73381c14bcadf97d8de2f5504c01880da495261f76e2203240fb068f9d5d
---
[Papers](https://huggingface.co/papers)

# SparseRL-Sync: Lossless Weight Synchronization with \~100x Less Communication

## Abstract

SparseRL-Sync reduces communication overhead in distributed reinforcement learning by transmitting only sparse parameter updates instead of full weights, achieving significant bandwidth savings while maintaining model fidelity.

[Qwen/Qwen2.5-Coder-32B-Instruct](https://huggingface.co/Qwen/Qwen2.5-Coder-32B-Instruct)

In large-scale [reinforcement learning](https://huggingface.co/papers?q=reinforcement%20learning) (RL) systems with decoupled [Trainer-Rollout execution](https://huggingface.co/papers?q=Trainer-Rollout%20execution), the Trainer must regularly synchronize [policy weights](https://huggingface.co/papers?q=policy%20weights) to the Rollout side to limit policy staleness. When inter-node bandwidth is abundant, such synchronization is usually only a small fraction of end-to-end cost. As model size grows, however, the [communication demand](https://huggingface.co/papers?q=communication%20demand) rises rapidly. In bandwidth-constrained or network-variable deployments -- for example, cross-datacenter or cross-cluster settings, heterogeneous resource pools, and online RL -- [weight synchronization](https://huggingface.co/papers?q=weight%20synchronization) can become a dominant bottleneck for throughput and tail latency. We observe that, in mainstream large-model RL training, the locations where parameters actually change are highly sparse at the element level (often 99%+ [sparsity](https://huggingface.co/papers?q=sparsity)). Building on this observation, we propose and implement SparseRL-Sync, which replaces full-weight transfers with a lossless [sparse update payload](https://huggingface.co/papers?q=sparse%20update%20payload) (indices and values) that can be exactly reconstructed on the inference side, thereby preserving 100% fidelity. Under a simplified cost model, sparse synchronization reduces the per-update communication volume from S to approximately S/X; with 99% [sparsity](https://huggingface.co/papers?q=sparsity) (X \~ 100), this yields about a 100x reduction in transmitted data. Combined with appropriate [bucketing](https://huggingface.co/papers?q=bucketing), SparseRL-Sync also reduces launch and control-plane overhead, significantly improving scalability and end-to-end efficiency in bandwidth-limited and highly [asynchronous RL](https://huggingface.co/papers?q=asynchronous%20RL) settings.

Get this paper in your agent:

`hf papers read 2605.07330` ## Don't have the latest CLI?

`curl -LsSf https://hf.co/cli/install.sh | bash` ## Models citing this paper 0

No model linking this paper

## Datasets citing this paper 0

No dataset linking this paper

### Spaces citing this paper 0

No Space linking this paper

## Collections including this paper 0

No Collection including this paper

[collection](https://huggingface.co/new-collection)to link it from this page.
