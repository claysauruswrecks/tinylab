---
source_url: local ingest (no URL recorded)
ingested: 2026-09-30
sha256: a95c37fa60e6d869e1c030f5fffe3969409bcaa423a84a3c8847ccc3d8055e55
---
I’ll look for papers, threads, and prior observations on sparse RL updates, BF16 rounding, small RL learning rates, and why those rates stay so much lower than SFT/pretrain.The core papers match the post closely. I’ll pull their mechanisms and the thread replies next so the lineage is clear.The observation in that thread is already a research topic with a fairly clear paper trail. The useful split is: **what is empirically true**, **why it looks that way in BF16**, and **why RL still uses tiny steps even if precision were not the issue**.

**The empirical fact predates the precision story.** Mukherjee, Yuan, Hakkani-Tür, and Peng (May 2025) showed that PPO, GRPO, DPO, and several other post-training methods update only about 5–30% of parameters, while SFT on the same models typically moves 85–95%. The updated set overlaps across seeds, datasets, and algorithms more than chance, and training just that subnetwork recovers full RL performance. That is the “most weights don’t change during RL” claim in its original form.

**The BF16 + LR mechanism is the 2026 refinement, and it is almost exactly the first tweet.** Miahi and Belilovsky measure *per-step* changes after the BF16 cast used for the next forward pass and find ~99% of parameters unchanged. Gradients themselves are dense (~99% nonzero). Sparsity appears at the update: BF16 has a 7-bit mantissa, so an update smaller than about \( |w|/256 \) rounds away. At typical RL rates around \( 3 \times 10^{-6} \), most Adam steps fall under that threshold. They call this *update absorption*. Raise \(\eta\) and more weights become visible; above ~\( 5 \times 10^{-6} \) training starts to destabilize. SparseRL-Sync reports the same ~99.3–99.4% element-level BF16 sparsity across DAPO, GRPO, GSPO, and agentic RL, and uses it to cut trainer–rollout sync by ~30–100×.

That distinction matters. Checkpoint-level sparsity (Mukherjee: 70–95% unchanged after a full run) and per-step BF16 invisibility (~99%) are related but not the same. FP32 master weights still accumulate the tiny steps; many parameters *do* drift over a long run even if a single BF16 forward never sees the increment. The author later noted that in-thread.

**A third line says the *effective* change is low-dimensional, not just sparse.** Cai et al. find *rank-1 dominance*: adding only the top singular component of \(\Delta W\) recovers ~99% of RL reasoning gains across PPO, GRPO, DAPO, and others, while SFT and distillation need many more directions. That matches the reply that RL updates are “largely low dimensional,” and it is compatible with Mukherjee’s other finding that the *support* of updates is sparse but the updated matrices are still full-rank. Sparse coordinates, few useful directions.

**Why the LR is so small is older than LLMs.** TRPO (Schulman et al., 2015) exists because a large step in parameter space can be a catastrophic step in policy space. PPO/GRPO clipping and KL-to-reference are cheap stand-ins for that trust region. Typical recipe numbers are pretrain peak \(\sim 10^{-4}\), SFT \(\sim 10^{-5}\), policy RL \(\sim 10^{-6}\) to \(5 \times 10^{-6}\). SFT can take larger steps because the loss is stationary next-token CE. RL’s target moves every rollout (new policy, new advantages, often a proxy reward), so a large step overfits the current proxy and collapses the policy. That is the “more essential problem” the post asks about, and it is why the precision floor and the algorithm are coupled: the trust-region constraint *forces* updates into the regime where BF16 cannot represent them.

Two caveats from the thread and the papers are worth keeping. End-of-pretrain LRs are already in the same ballpark as RL LRs, so LR gap vs *peak* pretrain overstates the contrast with late pretrain. And Panda’s “there’s more to it” is consistent with the literature: on-policy data near the model’s own distribution, variance-reduced advantages, KL/clip, and low-dimensional credit assignment all shrink the update even before rounding. Precision explains *invisibility after the cast*; it does not by itself explain why SFT at a modestly higher LR is dense.

**Nearby work that is related but not the same claim:** Qi et al. show BF16’s coarse mantissa also creates train–inference logprob mismatch in RL, and that switching the RL phase to FP16 shrinks that mismatch (more mantissa bits, not a bigger LR). SkyRL’s FP8 stack is about rollout speed under consistent quantization, not about making more weights move. Those papers share the premise that RL is unusually sensitive to 16-bit rounding, for a different reason.

If you want a single reading order: Mukherjee et al. 2025 for the phenomenon, Miahi & Belilovsky 2026 for the BF16 absorption math, Cai et al. for the rank-1 dynamics, then TRPO/PPO for why the step size is structurally small.
## See Also

- [[verifiable-reasoning-curriculum]]
- [[eliciting-invented-reasoning-traces]]
- [[cpu-native-optimizations]]
