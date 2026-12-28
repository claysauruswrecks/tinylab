---
source_url: local ingest (no URL recorded)
ingested: 2026-09-30
sha256: de55695716cae9bf61d6de620be6f4f329c824012162ac98b34ad1235cbec009
---
I'll pull the paper's method details and check how they compare to current frontier architectures.The companion paper looks like the methods source. I’ll pull that plus the RL depth result they reproduced.They describe two families of interventions that try to raise *usable* depth, not just stacked layer count. The companion paper is Chen, Vegesna, Dahal, and Wilson (Sep 2026).

**How they measure depth.** They distinguish raw layer count from *computational* depth: how many layers actually move the predicted distribution. Many later Pre-LN blocks behave like near-identity maps (the “curse of depth”). Their proxy \(d_{\text{lens}}\) uses the logit lens: decode each residual \(h_\ell\) with the unembedding, then find how late the intermediate distribution \(q_\ell\) still differs from the final \(p\):

\[
q_\ell=\operatorname{softmax}(\operatorname{LayerNorm}[h_\ell]W_U),\qquad
\ell^*=\arg\max_\ell D_{\mathrm{KL}}(p\parallel q_\ell)
\]

\[
d_{\text{lens}}=\min\{\ell>\ell^*:D_{\mathrm{KL}}(p\parallel q_\ell)\le\varepsilon\}
\]

**Boundary operator.** Inserted before each core pass and before the coda. In the paper it is a residual re-anchor, not a new block:

\[
\mathrm{BO}(h,e)=\operatorname{RMSNorm}(h)+\alpha e
\]

where \(e\) is the prelude embedding. That keeps later layers from drifting off the input. Alone (“Operator-1”) this already improves the scaling exponent versus a vanilla transformer.

**Model growth, tied and untied.** The architecture is a sandwich: prelude \(\mathcal{P}\), a core \(\mathcal{R}\) applied \(K\) times, coda \(\mathcal{C}\). Training starts with a small \(K\) (often 2) and grows mid-run (e.g. \(2\to 4\)):

- *Tied / Loop-Grow:* reuse the same core weights. Stored params stay flat; executed depth rises.
- *Untied-Grow:* copy the trained cores and train them separately (depthwise stacking). This is their best compute-optimal recipe.

They train with Muon on matrix weights, AdamW on embeddings/head, RoPE + SwiGLU + QK-norm, FineWeb, batch \(524{,}288\) tokens. Loss is fit as \(L(C)=E+(C/C_0)^{-\gamma}\). Reported \(\gamma\): vanilla \(0.1112\), growth \(0.1168\). Multiplier over vanilla grows with compute (\(\approx C^{0.048}\)): about \(1.6\times\) at \(10^{20}\) FLOPs, projected \(\sim 3\times\) at \(10^{26}\). A 7.4B Untied-Grow model matched GPT-3 13B on CORE with roughly \(20\times\) less compute.

**What they actually ran in the blog post.** Fixed width 1024, depth 4–128, one epoch on 1B FineWeb tokens: validation loss still falling at 128 layers. They also reproduced Wang et al. (2025) contrastive RL: Humanoid U-Maze agents keep gaining qualitatively new behaviors from 4 to 256 layers, and Wang’s original sweep went to 1,024.

**Current bleeding edge, two different things.**

*Nominal depth in production LLMs is still ~60–126 layers.* Public numbers: Llama 3.1 405B 126, GPT-3 96, Kimi K3 93, Qwen 3.8 Max 92, GLM-5.3 78, DeepSeek-V4-Pro 61, gpt-oss-120b 36. OpenAI’s Jakub Pachocki said Astra’s computation-graph depth is “within a factor of two of GPT-4.” That is why Q Labs can say depth has barely moved since GPT-3 even as params, data, MoE sparsity, and test-time tokens scaled by orders of magnitude.

*The live research/industry frontier is recurrent depth, not 10,000 distinct layers.* Labs are looping a shared stack so executed depth can grow at inference without storing that many weights:

- Huginn (2025): 2+4+2 sandwich, ~32 loops in training (~132 effective layers), up to 64 at test time.
- Ouro-Thinking 2.6B: 48 unique blocks × 4 unrolls = 192 applications.
- Nanbeige 4.2: same 22-layer stack twice (44 applications), shipped.
- Reports that OpenAI Astra and some Chinese frontier models use recurrent depth; Pachocki pushed back that the graph is not wildly deeper than GPT-4.

Adjacent mitigations of the same bottleneck: LayerNorm Scaling (Sun et al., 2025), gradual middle-stacking growth (MIDAS/LIDAS), and attention residuals over the residual stream. Nobody is training \(10^7\) distinct layers. The edge is: make later layers actually compute, then buy extra serial steps by looping or growing cores rather than by stacking another hundred unique blocks. Q Labs’ bet is that *untied* growth plus boundary operators beat pure looping on the compute-optimal (single-epoch) curve, while tied looping is better when data is scarce and you repeat tokens.
## See Also

- [[m2r-architecture]]
- [[cpu-native-optimizations]]
- [[hybrid-model]]
