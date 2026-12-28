---
source_url: https://thickets.mit.edu/blogs/iter_randopt.html
ingested: 2026-12-28
kind: web-capture
sha256: fadee62da72ea701f1b60a25896054ba1c79004a6581138da74182732df64fb7
---
[Back to the Neural Thickets website](https://thickets.mit.edu/)

# Iterative RandOpt

July 2026  ·  Yulu Gan, Phillip Isola

**tldr;** The RandOpt algorithm introduced in the [Neural Thickets paper](https://arxiv.org/abs/2603.12228) is a fully parallelizable, iteration-free method. In this blog, we introduce Iterative RandOpt, which loops through *random guessing → ensembling the top-k models → distilling them into one model*. We run Iterative RandOpt with OLMo-3-7B on GSM8K, where it achieves 92.9% accuracy, outperforming PPO, GRPO, and ES under a matched compute budget, while still being deployed as a single model.\
\
Code: <https: github.com="" iterative-randopt="" randopt="" sunrainyg="" tree="">

## What is RandOpt?

RandOpt is a fully parallelizable, iteration-free method for training LLMs. The algorithm is as follows:

1.  Sample Gaussian noise and add it to the model weights.
2.  Select top-k perturbed models that perform well on a given task.
3.  Ensemble the top-k models by majority vote at inference.

RandOpt: Random Guessing in Weight Space + Ensemble

## What is Iterative RandOpt, and why iterative?

One limitation of RandOpt for practical use is ensembling: voting over the top-k models requires k times more forward passes compared with GRPO/PPO/ES. Distill top-k models into single model fixes this (see Sec. 7 in the neural thickets paper). Since the distilled model is now a better base than the one you started with, you can search around it again. RandOpt becomes a loop:

1.  Sample Gaussian noise and add it to the base model θ<sub>t</sub>.
2.  Select the top-k perturbed models that perform well on a given task.
3.  Distill the top-k models (teachers) into the model θ<sub>t</sub> (student) and get the distilled model θ<sub>t+1</sub>.
4.  Repeat, using θ<sub>t+1</sub> as the new base model.

## How does it relate to PPO, ES, and on-policy distillation?

1.  PPO/GRPO - sample completions from the current policy, score them with a reward function, and update the policy toward the high-scoring outputs.
2.  On-policy distillation — sample completions from the current policy, let a stronger fixed teacher label or grade them, and distill those signals back into the same model.
3.  Evolution strategies — sample perturbations in weight space, score the perturbed models, and move the weights toward the high-scoring perturbations.
4.  Iterative RandOpt — sample perturbations in weight space, keep the top-k models, distill them back into one model, and repeat

All four methods above are combinations of the same two choices:

1.  search in weight space vs search in action space
2.  reward-weighted update vs distillation

<figcaption><strong>Fig.</strong> A 2×2 map of the four methods. <strong>Rows: search in weight space vs search in action space.</strong> The top row explores in <em>action space</em>, sampling completions from the current policy; the bottom row explores in <em>weight space</em>, sampling perturbed copies of the current model. <strong>Columns: reward-weighted update vs distillation.</strong> The left column takes a reward-weighted, REINFORCE-style step ([Williams 1992](https://link.springer.com/article/10.1007/BF00992696)); the right column distills reasoning traces with a supervised per-token loss. Top-left: PPO ([Schulman et al. 2017](https://arxiv.org/abs/1707.06347)) and GRPO ([Shao et al. 2024](https://arxiv.org/abs/2402.03300)). Top-right: on-policy distillation ([Agarwal et al. 2023](https://arxiv.org/abs/2306.13649); [Yang et al. 2025](https://arxiv.org/abs/2505.09388); [Thinking Machines 2025](https://thinkingmachines.ai/blog/on-policy-distillation/); self-distillation for continual learning, [Shenfeld et al. 2026](https://arxiv.org/abs/2601.19897)). With a 0/1 verifier in place of the teacher, it reduces to STaR/ReST/RAFT-style policy gradient on positives ([Zelikman et al. 2022](https://arxiv.org/abs/2203.14465); [Gulcehre et al. 2023](https://arxiv.org/abs/2308.08998); [Dong et al. 2023](https://arxiv.org/abs/2304.06767); [Singh et al. 2023](https://arxiv.org/abs/2312.06585); [Xiong et al. 2025](https://arxiv.org/abs/2504.11343)). Bottom-left: evolution strategies ([Sehnke et al. 2010](https://www.ias.informatik.tu-darmstadt.de/uploads/Publications/Neural-Networks-2010-Sehnke_%5B0%5D.pdf); [Salimans et al. 2017](https://arxiv.org/abs/1703.03864); at LLM scale, [Qiu et al. 2025](https://arxiv.org/abs/2509.24372)). Bottom-right: <strong>Iterative RandOpt</strong> (red) fills the remaining cell, weight-space search plus the distillation.</figcaption>

Note that the distillation phase of iterative RandOpt is *not* a new objective. It is a policy-gradient update with a 0–1 reward: a trace gets reward 1 if it came from a selected model and 0 if it came from a rejected one, and we do maximum likelihood on the reward-1 traces. That family is well studied (rejection-sampling fine-tuning; RL against a binary verifier), and we don't mean to reinvent or rebrand it. **What is new is that** 1) the candidates come from weight-space search; 2) distillation supervises every step of the trace, whereas policy gradient update with 0-1 reward does not have stepwise supervision. In our experiments, this version outperforms standard PPO/GRPO/ES under a matched compute budget.

## Experimental Results

<figcaption><strong>Fig. OLMo-3-Instruct-7B on GSM8K.</strong> Accuracy vs. training FLOPs. The perfomance is measured on the single distilled model. Four iterations of iterative RandOpt move the model to the final accuracy of 92.87%. Under the same FLOP budget, ES plateaus just below 89%.</figcaption>

## Code

The code can be run on a single 8-GPU node with a `pip install`-able package that drops into existing **verl** / **TRL** pipelines without disturbing your pinned dependencies. Code, configs: [github.com/sunrainyg/RandOpt @ iterative-randopt](https://github.com/sunrainyg/RandOpt/tree/iterative-randopt).

## Citation

&gt; Gan, Yulu, and Phillip Isola. “Iterative RandOpt”. Neural Thickets (Jul 2026). https://thickets.mit.edu/blogs/iter_randopt.html

Or use the BibTex citation:

    @article{gan2026iterativerandopt,
     title = {Iterative RandOpt},
     author = {Gan, Yulu and Isola, Phillip},
     journal = {github.com/sunrainyg/RandOpt},
     year = {2026},
     month = {July},
     url = "https://thickets.mit.edu/blogs/iter_randopt.html"
    }

    @misc{gan2026neuralthicketsdiversetask,
     title = {Neural Thickets: Diverse Task Experts Are Dense Around Pretrained Weights},
     author = {Yulu Gan and Phillip Isola},
     year = {2026},
     eprint = {2603.12228},
     archivePrefix = {arXiv},
     primaryClass = {cs.LG},
     url = "https://arxiv.org/abs/2603.12228"
    }

## References

\[1\] Williams, Ronald J. [“Simple Statistical Gradient-Following Algorithms for Connectionist Reinforcement Learning.”](https://link.springer.com/article/10.1007/BF00992696) *Machine Learning*, 8:229–256, 1992.

\[2\] Schulman, et al. [“Proximal Policy Optimization Algorithms.”](https://arxiv.org/abs/1707.06347) arXiv preprint arXiv:1707.06347, 2017.

\[3\] Shao, et al. [“DeepSeekMath: Pushing the Limits of Mathematical Reasoning in Open Language Models.”](https://arxiv.org/abs/2402.03300) arXiv preprint arXiv:2402.03300, 2024.

\[4\] Agarwal, et al. [“On-Policy Distillation of Language Models: Learning from Self-Generated Mistakes.”](https://arxiv.org/abs/2306.13649) ICLR 2024.

\[5\] Yang, et al. [“Qwen3 Technical Report.”](https://arxiv.org/abs/2505.09388) arXiv preprint arXiv:2505.09388, 2025.

\[6\] Thinking Machines Lab. [“On-Policy Distillation.”](https://thinkingmachines.ai/blog/on-policy-distillation/) Thinking Machines Lab: Connectionism, 2025.

\[7\] Shenfeld, et al. [“Self-Distillation Enables Continual Learning.”](https://arxiv.org/abs/2601.19897) arXiv preprint arXiv:2601.19897, 2026.

\[8\] Zelikman, et al. [“STaR: Bootstrapping Reasoning With Reasoning.”](https://arxiv.org/abs/2203.14465) NeurIPS 2022.

\[9\] Gulcehre, et al. [“Reinforced Self-Training (ReST) for Language Modeling.”](https://arxiv.org/abs/2308.08998) arXiv preprint arXiv:2308.08998, 2023.

\[10\] Dong, et al. [“RAFT: Reward rAnked FineTuning for Generative Foundation Model Alignment.”](https://arxiv.org/abs/2304.06767) TMLR 2023.

\[11\] Singh, et al. [“Beyond Human Data: Scaling Self-Training for Problem-Solving with Language Models.”](https://arxiv.org/abs/2312.06585) TMLR 2024.

\[12\] Xiong, et al. [“A Minimalist Approach to LLM Reasoning: from Rejection Sampling to Reinforce.”](https://arxiv.org/abs/2504.11343) arXiv preprint arXiv:2504.11343, 2025.

\[13\] Sehnke, et al. [“Parameter-Exploring Policy Gradients.”](https://www.ias.informatik.tu-darmstadt.de/uploads/Publications/Neural-Networks-2010-Sehnke_%5B0%5D.pdf) *Neural Networks*, 23(4):551–559, 2010.

\[14\] Salimans, et al. [“Evolution Strategies as a Scalable Alternative to Reinforcement Learning.”](https://arxiv.org/abs/1703.03864) arXiv preprint arXiv:1703.03864, 2017.

\[15\] Qiu, et al. [“Evolution Strategies at Scale: LLM Fine-Tuning Beyond Reinforcement Learning.”](https://arxiv.org/abs/2509.24372) arXiv preprint arXiv:2509.24372, 2025.

\[16\] Gan and Isola. [“Neural Thickets: Diverse Task Experts Are Dense Around Pretrained Weights.”](https://arxiv.org/abs/2603.12228) arXiv preprint arXiv:2603.12228, 2026.

Written in collaboration with Claude.

</https:>
