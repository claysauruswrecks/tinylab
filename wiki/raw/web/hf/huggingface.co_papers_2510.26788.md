---
source_url: https://huggingface.co/papers/2510.26788
ingested: 2026-12-28
kind: web-capture
title: "Defeating the Training-Inference Mismatch via FP16"
sha256: 4360db666c7701abf60ed3c26036d03fa479da5e1cad44b8d526d702bc2fe30a
---
## Abstract

Using FP16 precision in reinforcement learning fine-tuning of large language models improves stability, convergence, and performance by addressing numerical mismatches.

[Qwen/Qwen2.5-Coder-32B-Instruct](https://huggingface.co/Qwen/Qwen2.5-Coder-32B-Instruct)

[Reinforcement learning](https://huggingface.co/papers?q=Reinforcement%20learning) (RL) fine-tuning of [large language models](https://huggingface.co/papers?q=large%20language%20models) (LLMs) often
suffers from in[stability](https://huggingface.co/papers?q=stability) due to the [numerical mismatch](https://huggingface.co/papers?q=numerical%20mismatch) between the training and
[inference policies](https://huggingface.co/papers?q=inference%20policies). While prior work has attempted to mitigate this issue
through algorithmic corrections or engineering alignments, we show that its
root cause lies in the [floating point precision](https://huggingface.co/papers?q=floating%20point%20precision) itself. The widely adopted
[BF16](https://huggingface.co/papers?q=BF16), despite its large dynamic range, introduces large rounding errors that
breaks the consistency between training and inference. In this work, we
demonstrate that simply reverting to [FP16](https://huggingface.co/papers?q=FP16) effectively eliminates this
mismatch. The change is simple, fully supported by modern frameworks with only
a few lines of code change, and requires no modification to the model
architecture or learning algorithm. Our results suggest that using [FP16](https://huggingface.co/papers?q=FP16)
uniformly yields more stable optimization, faster [convergence](https://huggingface.co/papers?q=convergence), and stronger
[performance](https://huggingface.co/papers?q=performance) across diverse tasks, algorithms and frameworks. We hope these
findings motivate a broader reconsideration of precision trade-offs in RL
fine-tuning.

### Community

Get this paper in your agent:

`hf papers read 2510.26788` ## Don't have the latest CLI?

`curl -LsSf https://hf.co/cli/install.sh | bash` ## Models citing this paper 0

No model linking this paper
