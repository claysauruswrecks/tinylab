---
source_url: local ingest (no URL recorded)
ingested: 2026-09-30
sha256: 17bd668e712a566f3670944500acc05140a3f82c725a8ed8ef06cbe7a285acdc
---
I’ll sweep X and arXiv for looping methods, then compile a dense technical wiki the Hermes agent can ingest.The first X query collided with Portuguese “ouro.” I’ll retarget researcher handles and the key paper titles.# Looped and Recurrent-Depth Transformers: Prior Art, Methods, and the September 2026 Frontier

This note is a working wiki for an agent that needs to choose, implement, or compare looping methods. It covers the lineage from Adaptive Computation Time through Universal Transformers to the 2025–2026 production looped models, then ranks method families by what they actually buy: parameter efficiency, compute-optimal pretraining, test-time depth, token-adaptive FLOPs, and training stability. The central fact is simple. A stacked Transformer couples stored parameters to serial depth. A looped Transformer uncouples them. The rest of the field is an argument about how to make that uncoupling train, halt, and scale.

## What looping is

A conventional decoder applies distinct blocks \(L_1,\ldots,L_n\) once. A looped model applies a smaller physical stack \(K\) times for \(R\) rounds, so unrolled depth is \(N=KR\) while stored depth stays near \(K\). The modern production template is the prelude–core–coda sandwich popularized at scale by Geiping et al. A prelude \(P\) embeds tokens into a latent \(e\). A shared core \(R\) refines a state \(s\) for \(r\) steps, usually with the prelude embedding re-injected at every step. A coda \(C\) reads the final state and produces logits. Formally, \(e=P(x)\), \(s_0\sim\mathcal{N}(0,\sigma^2 I)\), \(s_i=R(e,s_{i-1})\) for \(i=1,\ldots,r\), and \(y=C(s_r)\). Re-injection of \(e\) is not cosmetic. Without it the shared transition forgets the input and the later loops become an unconditioned dynamical system.

Two other recurrences sit next to this template and should not be collapsed into it. Coconut-style latent CoT feeds the last hidden state back as the next *input embedding*, so depth grows across generated latent tokens rather than inside one token’s forward pass. Temporal recurrence, as in Latent Recurrent Transformers and the Recurrent Looped Transformer, carries a high-level state from token \(t\) to token \(t+1\), trading physical depth for time. Depth-looping, latent-token looping, and time-looping are complementary axes. Mixing them without naming which axis is being scaled is how comparisons become incommensurable.

## Prior art

The oldest load-bearing idea is Graves’s Adaptive Computation Time (2016). ACT attaches a halt probability to each recurrent step and charges a ponder cost, so different inputs can consume different serial compute. Dehghani et al. put that idea on a Transformer in Universal Transformers (ICLR 2019; arXiv:1807.03819). One shared transition is applied across depth, with optional per-position ACT and a timestep embedding. When the halt mechanism is disabled, a Universal Transformer is just a weight-tied Transformer. ALBERT (Lan et al., 2019) showed that cross-layer sharing is practical at BERT scale, but it was used to shrink models rather than to grow test-time depth. The Universal Transformer itself did not become the default LLM backbone. Fixed-depth Pre-LN stacks were easier to train at width, and residual variance growth plus weak halt training made deep unrolls fragile.

Theory caught up before industry did. Giannou et al. (arXiv:2301.13196, 2023) showed that a looped Transformer can simulate iterative programs with a single weight set. Yang et al. (arXiv:2311.12424, AAAI 2024) argued that looping is a better inductive bias for learning algorithms from few samples. Saunshi, Dikkala, and collaborators (ICLR 2025, “Reasoning with Latent Thoughts”) made the reasoning claim precise: a \((k\otimes L)\) looped model can match or beat a \((kL\otimes 1)\) stacked model on compositional tasks even when it loses on perplexity, which is the first clean statement that looping buys *algorithmic* depth rather than knowledge capacity. Xu and Sato (arXiv:2505.19245) then separated the two popular extra-compute recipes. Looped Transformers are strong at deterministic DAG-like parallel computation. Stochastic chain-of-thought is stronger at approximate inference over self-reducible compositional structure. The practical implication is that looping is not a replacement for verbal CoT. It is a different complexity class of extra compute.

A parallel latent-reasoning line started with Meta FAIR’s Coconut (Hao et al., arXiv:2412.06769). Instead of looping blocks on a fixed token sequence, Coconut loops the last hidden state back as the next embedding so the model can keep a continuous thought that is not forced through the vocabulary bottleneck. That is latent *time*, not latent *depth*. Later work (LOTUS, CODI, SIM-CoT) tries to supervise those latent steps so they remain aligned with verbalizable CoT. An agent that is asked to “add looping” must decide whether the user wants Huginn-style block recurrence, Coconut-style continuous tokens, or both.

The curse of depth is the reason looping is interesting now rather than only in 2019. Sun et al. (arXiv:2502.05795) showed that in Pre-LN LLMs the later half of the stack often contributes little because output variance grows with depth and block Jacobians collapse toward identity. Depth-growth papers (MIDAS; “Do Depth-Grown Models Overcome the Curse of Depth?”, arXiv:2512.08819) and Q Labs’ boundary-operator work are attempts to make *nominal* depth usable. Looping is the other attack: keep a short physical stack whose layers stay in the useful regime, then spend serial compute by revisiting them.

## Method families, ranked by job

### Fixed sandwich loops (best default for test-time depth)

Huginn-0125 (Geiping et al., arXiv:2502.05171) is the first large-scale existence proof. The model is 3.5B parameters with a 2+4+2 sandwich, trained on about 800B tokens on Frontier. Training samples \(r\) from a heavy-tailed log-normal–Poisson distribution and backpropagates with truncated BPTT through depth. At inference, \(r\) can exceed the training mean, up to 64, for an effective depth on the order of 100–130 unique-block applications. Input re-injection, randomized training depth, and truncated BPTT through depth are the three implementation details that matter. Systems notes from practitioners: synchronize one \(r\) per microbatch so workers do not idle; treat low-\(r\) as a speculative draft and continue the same state into high-\(r\) verification; share KV across recurrence because the weights are the same. Adaptive early exit is possible because easy tokens converge sooner, but KL-based exiting is noisy. Pappone et al. (arXiv:2509.23314) replace it with a second-order step-size criterion that is more stable.

Ouro (Zhu et al., ByteDance Seed, arXiv:2510.25741, models at https://huggingface.co/ByteDance/Ouro-2.6B) is the first looped LM pretrained at internet scale, 7.7T tokens, with an entropy-regularized objective for learned depth allocation. The released 1.4B and 2.6B models use four recurrent steps and are claimed to match much larger dense models on reasoning, with the gain attributed to knowledge *manipulation* rather than knowledge *storage*. Nanbeige 4.2 (2026) is the boring production variant: train a 22-layer stack from scratch on tens of trillions of tokens and run it twice, no router, no ACT. That is currently the highest-confidence “just ship two passes” recipe. Loopie (2026) applies the same idea to MoE, looping each expert layer twice, and reports that a 20B-A2B looped MoE can beat a compute-matched 30B-A3B vanilla MoE while saving activation memory. If the goal is a trainable, servable model rather than a new algorithm, Nanbeige-style fixed \(R=2\) or Ouro-style small fixed \(R\) with entropy regularization is the least fragile choice.

### Token-adaptive recursion (best FLOP allocation per token)

Mixture-of-Recursions (Bae et al., arXiv:2507.10524) is the cleanest efficiency paper in the adaptive family. A shared stack is reused; a lightweight router assigns each token a recursion depth; attention and KV cache at deep recursions are restricted to still-active tokens; a KV-sharing variant reuses first-recursion keys and values to cut memory. From 135M to 1.7B, MoR sits on a better perplexity–throughput Pareto frontier than vanilla and earlier recursive baselines at matched training FLOPs. Related routers include AdaPonderLM, Think-at-Hard, Skip-or-Loop test-time adaptation, and MoDr, which turns Huginn’s single chain into LoRA-gated multiple latent branches. ACT remains theoretically elegant and empirically brittle. Several 2026 notes report a “router trap” in which a bad halt-bias initialization collapses ponder depth. If an agent implements ACT, invert the halt bias to a deep-start prior and warm up the ponder penalty. For production routing, MoR-style token routers with KV restriction are more operational than classical ACT.

### Residual scaling and state anchoring (best training stability)

Naive looping often fails because residual scaling rules copied from untied DeepNorm assume each visit has its own parameters. DeepLoop (Li, Zhang, Guo, Gu, Wang, arXiv:2607.13491) is the important correction. Shared weights aggregate gradients across visits, so in the conservative aligned regime the DeepNorm exponent must rise from \(1/4\) to \(1/2\). DeepLoop keeps Post-LN DeepNorm and sets \(\alpha=(2N)^{1/2}\), \(\beta=(8N)^{-1/2}\) for unrolled depth \(N\). The method is neutral when no block is revisited and helps as soon as recurrence is on. Anyone training \(R\ge 4\) on a Post-LN stack should treat this as default initialization, not an optional trick.

Q Labs / Chen, Vegesna, Dahal, and Wilson (arXiv:2609.19107) attack the same instability from the residual-stream side. Their boundary operator is \(\mathrm{BO}(h,e)=\mathrm{RMSNorm}(h)+\alpha e\), applied before each core pass and before the coda. That is input re-injection plus normalization, which is the same architectural instinct as Huginn’s \(R(e,s)\) but usable inside an otherwise vanilla stack. They also treat looping as a *growth* operator: start at \(K=2\) cores and grow to \(K=4\) mid-training, either tied (Loop-Grow) or untied (Untied-Grow). On FineWeb compute ladders, Untied-Grow is the strongest compute-optimal recipe, with a reported 7.4B model matching GPT-3 13B CORE at about \(20\times\) less compute. Tied looping wins in the data-constrained multi-epoch regime, where extra loops regularize and the optimal \(K\) rises with compute, about \(2.2\times\) versus a well-tuned vanilla transformer. Source-Centered State Evolution (Kim et al., arXiv:2607.27656) makes the re-injection theoretically clean by forcing exact anchor invariance so the shared block cannot drift the input-conditioned reference. If a looped run diverges or later loops go idle, the first two knobs are DeepLoop residuals and a boundary/re-injection operator, not more width.

### Supervision that teaches iteration rather than termination

This is the highest-leverage training detail and the one most implementations get wrong. If loss is applied only after the final loop, the model learns to halt at the trained \(R\) and depth extrapolation dies. If every loop is supervised against the partial result that should exist at that depth (iterative-target / process supervision), the same weights keep iterating past the training horizon. Independent small-scale work (recurrent-depth-ttc) reports chain-task accuracy holding to about \(24\times\) trained loop count under iterative targets and collapsing at the trained count under final-only loss. LoopFormer (arXiv:2602.11451) trains variable-length trajectories with shortcut-consistency so short loops stay informative and long loops continue to refine. Kohli et al. (arXiv:2604.07822) show systematic generalization in recurrent-depth models emerges through a three-stage grokking path, and flag *overthinking*: too many extra loops can degrade already-correct predictions. The implementation rule is: randomize \(R\) in training, supervise intermediate states, cap inference \(R\) with a second-order or entropy exit, and do not assume monotonic gains past the trained distribution.

### Multi-resolution, LoRA-per-loop, and quantization

SpiralFormer (arXiv:2602.11698) runs the shared core on a coarse-to-fine schedule instead of full-resolution every pass and reports lower FLOPs than a matched LoopedFormer at equal or better accuracy from 160M to 1.4B. Mixture of LoRAs (arXiv:2512.12880) restores per-loop expressivity inside a shared FFN by routing LoRA experts, then merges them at inference. Relaxed recursive transformers and Ouroboros-style controllers do the same job with step-conditioned modulation. LoopQ (arXiv:2605.16343) is the first systematic PTQ paper for looped LMs: role shift, state reuse, and recursive error accumulation make naive W4A4 collapse, and loop-aware scaling plus cross-loop alignment recover most of the damage. If the deployment target is a quantized looped model, LoopQ is currently the specialized tool; generic GPTQ/AWQ on a Huginn checkpoint is not.

### Temporal recurrence versus extra physical depth

Huang, He, Lee, and Shen (arXiv:2609.21605) insert one latent thought token between vocabulary tokens in a Latent Recurrent Transformer. A shallower model plus one thought token recovers most of the bits-per-byte gain of a double-depth model at about half the parameters, on 16- and 20-layer MoE NanoChat backbones. Recurrent Looped Transformer (Zhang, Feng, Qin, September 2026) goes further: a causal encoder builds global KV, a recurrent decoder carries final hidden state and per-layer sliding-window cache across every prompt and response token, so sequence length itself becomes unrolled depth. On 256-bit parity, a 5+3 split held perfect accuracy where a matched 8-layer Transformer fell to chance. These results matter for algorithmic length generalization. They do not yet show that temporal recurrence replaces sandwich looping for web-scale pretraining.

## What is actually at the cutting edge in September 2026

Production depth of ordinary frontier LLMs is still roughly 60–126 unique layers. The live architectural movement is not 10,000 distinct layers. It is a small number of unique blocks executed more than once, sometimes with a router. Shipped or near-shipped points on that curve are Huginn at 3.5B with mean training \(r\approx 32\), Ouro at 1.4B/2.6B with \(R=4\) and 7.7T tokens, Nanbeige 4.2-3B with a fixed two-pass 22-layer stack, Loopie at 20B-A2B with two loops per MoE layer, and LoopCoder at 40B-total / 8B-active for code. Open-source commentary in September 2026 also claims recurrent depth inside some closed frontier systems. OpenAI’s public statement on Astra is that computation-graph depth remains within a factor of two of GPT-4, which is consistent with a shallow loop rather than a thousand-step latent program.

On the research ladder that is not yet a product, three results set the current efficiency frontier. First, MoR remains the best documented way to spend fewer FLOPs *per token* inside a shared stack. Second, Untied-Grow plus a boundary operator is the best documented way to change the *pretraining scaling exponent*, which is a stronger claim than a one-scale perplexity win; the cost is that untied growth stores more parameters and needs its own learning-rate recipe. Third, DeepLoop is the best documented way to stop deep unrolls from being mis-initialized. For latent CoT that must stay monitorable, LOTUS-style parallel supervision on latent positions is the current attempt to close the gap to verbal CoT at 3B scale with much lower thought-phase latency.

Negative results should travel with the positives. Small controlled studies still find width-matched vanilla models winning next-token loss when token budgets are unequal. Final-only supervision prevents depth extrapolation. ACT routers collapse without a deep-start prior. Excess inference loops overthink. Pre-LN stacks waste unique depth, so looping a cursed stack does not magically create usable depth. And looping is complementary to mixture-of-experts: MoE buys memory at fixed active FLOPs, looping buys serial reasoning at fixed parameters. The interesting 2026 systems (Loopie, LoopMoE, SMELT) combine both.

## Practical recommendation for an implementing agent

If the task is to add looping to a mid-size decoder with minimal risk, implement a Huginn/Ouro sandwich with prelude and coda of two to four unique layers, a shared core, input re-injection every loop, DeepLoop residual coefficients if the stack is Post-LN, randomized \(r\) in training, truncated BPTT through depth, and iterative-target or entropy-regularized loss rather than final-only loss. Start with \(R=2\) as Nanbeige did, then try \(R=4\) as Ouro did. Add a second-order or entropy early-exit only after the fixed-\(R\) model is stable. If the bottleneck is serving FLOPs rather than parameter count, put a Mixture-of-Recursions router on that shared core and restrict deep-loop attention to active tokens. If the bottleneck is compute-optimal pretraining loss and parameters may grow, use Untied-Grow with the Q Labs boundary operator and do not transfer a vanilla learning-rate recipe. If the bottleneck is long algorithmic sequences, consider RLT-style encoder memory plus a recurrent decoder rather than more intra-token loops. Do not treat Coconut continuous thoughts as a drop-in for block looping; they scale a different axis and need their own curriculum.

## References

Graves, A. Adaptive Computation Time for Recurrent Neural Networks. arXiv:1603.08983, 2016. https://arxiv.org/abs/1603.08983

Dehghani, M., Gouws, S., Vinyals, O., Uszkoreit, J., and Kaiser, Ł. Universal Transformers. ICLR 2019. arXiv:1807.03819. https://arxiv.org/abs/1807.03819

Lan, Z., et al. ALBERT: A Lite BERT for Self-supervised Learning of Language Representations. 2019. https://arxiv.org/abs/1909.11942

Giannou, A., et al. Looped Transformers as Programmable Computers. arXiv:2301.13196, 2023. https://arxiv.org/abs/2301.13196

Yang, L., et al. Looped Transformers are Better at Learning Learning Algorithms. arXiv:2311.12424, 2023. https://arxiv.org/abs/2311.12424

Hao, S., Sukhbaatar, S., Su, D., Li, X., Hu, Z., Weston, J., and Tian, Y. Training Large Language Models to Reason in a Continuous Latent Space (Coconut). arXiv:2412.06769, 2024. https://arxiv.org/abs/2412.06769 Code: https://github.com/facebookresearch/coconut

Geiping, J., McLeish, S., Jain, N., Kirchenbauer, J., Singh, S., Bartoldson, B. R., Kailkhura, B., Bhatele, A., and Goldstein, T. Scaling up Test-Time Compute with Latent Reasoning: A Recurrent Depth Approach. arXiv:2502.05171, 2025. https://arxiv.org/abs/2502.05171 Code: https://github.com/seal-rg/recurrent-pretraining Model: https://huggingface.co/tomg-group-umd/huginn-0125

Sun, W., Song, X., Li, P., Yin, L., Zheng, Y., and Liu, S. The Curse of Depth in Large Language Models. arXiv:2502.05795, 2025. https://arxiv.org/abs/2502.05795

Saunshi, N., Dikkala, N., et al. Reasoning with Latent Thoughts: On the Power of Looped Transformers. ICLR 2025.

Xu, K., and Sato, I. To CoT or To Loop? A Formal Comparison Between Chain-of-Thought and Looped Transformers. arXiv:2505.19245, 2025. https://arxiv.org/abs/2505.19245

Bae, S., et al. Mixture-of-Recursions: Learning Dynamic Recursive Depths for Adaptive Token-Level Computation. arXiv:2507.10524, 2025. https://arxiv.org/abs/2507.10524

Skip a Layer or Loop it? Test-Time Depth Adaptation. arXiv:2507.07996, 2025. https://arxiv.org/abs/2507.07996

Pappone, F., Crisostomi, D., and Rodolà, E. Two-Scale Latent Dynamics for Recurrent-Depth Transformers. arXiv:2509.23314, 2025. https://arxiv.org/abs/2509.23314

Zhu, R.-J., et al. Scaling Latent Reasoning via Looped Language Models (Ouro). arXiv:2510.25741, 2025. https://arxiv.org/abs/2510.25741 Project: http://ouro-llm.github.io Models: https://huggingface.co/ByteDance/Ouro-2.6B

What Makes Looped Transformers Perform Better. arXiv:2510.10089, 2025. https://arxiv.org/abs/2510.10089

Parallel Loop Transformer. arXiv:2510.24824, 2025. https://arxiv.org/abs/2510.24824

Closed-Loop Transformers. arXiv:2511.21882, 2025. https://arxiv.org/abs/2511.21882

Do Depth-Grown Models Overcome the Curse of Depth? An In-Depth Analysis. arXiv:2512.08819, 2025. https://arxiv.org/abs/2512.08819

Nouriborji, M., Rohanian, M., and Rohanian, O. Improving Recursive Transformers with Mixture of LoRAs. arXiv:2512.12880, 2025. https://arxiv.org/abs/2512.12880

LoopFormer: Elastic-Depth Looped Transformers for Latent Reasoning via Shortcut Modulation. arXiv:2602.11451, 2026. https://arxiv.org/abs/2602.11451 https://loopformer.github.io

SpiralFormer: Looped Transformers Can Learn Hierarchical Dependencies via Multi-Resolution Recursion. arXiv:2602.11698, 2026. https://arxiv.org/abs/2602.11698

Kapl, F., Angelis, E., Maile, K., von Oswald, J., and Bauer, S. From Growing to Looping: A Unified View of Iterative Computation in LLMs. arXiv:2602.16490, 2026. https://arxiv.org/abs/2602.16490

Kohli, H., Parthasarathy, S., Sun, H., and Yao, Y. Loop, Think, & Generalize: Implicit Reasoning in Recurrent-Depth Transformers. arXiv:2604.07822, 2026. https://arxiv.org/abs/2604.07822 Code: https://github.com/OSU-NLP-Group/Loop-Think-Generalize

Fang, R., Chen, H.-W., and Chen, M.-S. LoopQ: Quantization for Recursive Transformers. arXiv:2605.16343, 2026. https://arxiv.org/abs/2605.16343

LARM: Test-Time Compute Scaling for ASR with Depth-Conditioned Looped Transformers. arXiv:2606.04678, 2026. https://arxiv.org/abs/2606.04678

Rolland, T., Carvalho, C., and Abad, A. Rethinking Depth: A Study of the Recursive-Transformer for Speech Recognition. arXiv:2606.09357, 2026. https://arxiv.org/abs/2606.09357

Bridging the Gap Between Latent and Explicit Reasoning with Looped Transformers (LOTUS). arXiv:2606.31779, 2026. https://arxiv.org/abs/2606.31779

Li, S., Zhang, Y., Guo, J., Gu, Q., and Wang, M. DeepLoop: Depth Scaling for Looped Transformers. arXiv:2607.13491, 2026. https://arxiv.org/abs/2607.13491

Kim, B. J., et al. Looped Transformers with Source-Centered State Evolution. arXiv:2607.27656, 2026. https://arxiv.org/abs/2607.27656

Nanbeige 4.2 technical report. arXiv:2607.22083, 2026. https://arxiv.org/abs/2607.22083

Same Path, Different: A Mechanistic Comparison of Looped and Stacked Transformer Encoders on 12-lead ECG. arXiv:2609.15498, 2026. https://arxiv.org/abs/2609.15498

Chen, Z., Vegesna, A., Dahal, S., and Wilson, A. G. How Model Growth, Recursion, and Boundary Operators Influence Scaling Exponents. arXiv:2609.19107, 2026. https://arxiv.org/abs/2609.19107 Code: https://github.com/qlabs-eng/scaling-exponents Essay: https://qlabs.sh/depth

Huang, Z., He, X., Lee, Y. J., and Shen, Y. Trading Depth for Time in Recurrent Transformers. arXiv:2609.21605, 2026. https://arxiv.org/abs/2609.21605

Recurrent Looped Transformer. September 2026 technical report and experiment pages. https://github.com/yifanzhang-pro/recurrent-looped-tranformer

MoDr: Mixture-of-Depth-Recurrent Transformers for Test-Time Reasoning. ICLR 2026. https://openreview.net/forum?id=9Pba4rcQbE

Wang, K., et al. 1000 Layer Networks for Self-Supervised RL: Scaling Depth Can Enable New Goal-Reaching Capabilities. arXiv:2503.14858, 2025. https://arxiv.org/abs/2503.14858

Raschka, S. Looped Transformer architecture gallery. 2026. https://sebastianraschka.com/llm-architecture-gallery/looped-depth-sharing/

Awesome-Loop-Transformers (142-paper atlas, last research update 2026-09-05). https://github.com/Mrkkew/Awesome-Loop-Transformers

Gordić, A. Notes on looped transformers and recurrent depth. https://x.com/gordic_aleksa/status/2100277575994196211

Wilson, A. G., and Dahal, S. Threads on growth, looping, and boundary operators. https://x.com/andrewgwils/status/2100602587946836075 https://x.com/industriaalist/status/2100593227388895370

alphaXiv summaries of Loopie and Recurrent Looped Transformer. https://x.com/askalphaxiv/status/2079283518224691582 https://x.com/askalphaxiv/status/2099066543170793587

Locsic lineage note covering Huginn, Ouro, Nanbeige, Loopie, Astra. https://locsic.com/thinking/looped-transformer-recurrent-depth/
## See Also

- [[architecture-search-methodology]]
- [[sliding-window-attention]]
- [[banded-swa]]
