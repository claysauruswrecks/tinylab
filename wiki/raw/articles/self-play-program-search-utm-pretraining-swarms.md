---
source_url: local ingest (no URL recorded)
ingested: 2026-09-30
sha256: 66f31c53af13ac0010ded2405d438b705c130f8eb6b768cbef743af00dec402e
---
I'll pull the latest arXiv and X work on self-play, UTM pretraining, program inversion, and related synthesis methods, then fold it into a single ingestible technical wiki.```markdown
# LLM-Wiki: Self-Play Program Search, UTM Pretraining, and Reverse-Engineering Swarms

**Document type:** research ingest for Hermes LLM-wiki  
**Scope:** how a Brainfuck / UTM generator–inverter swarm can work; which methods are currently most effective or compute-efficient; what to implement first  
**Primary target:** Cephaloform-style “brainfuck swarms” that replace SPP’s generate-and-predict loop with generate-and-reverse-engineer from partially masked byte outputs  
**Last updated:** 2026-09-30  

---

## 1. Purpose of this wiki

This note is a single ingestible brief for an agent that will design or implement a self-play system over a minimal universal machine. The scientific claim under examination is narrow. A pair (or swarm) of models, starting from little or no natural data, can search the space of short programs on a Brainfuck-like tape machine; one role proposes programs that emit byte strings; the other role, given a masked view of those strings, must emit a program that reconstructs the full string. After training, the inverter is supposed to act as a masked model of any 8-bit generating process and to return an inspectable symbolic hypothesis rather than a weight vector.

The rest of the document does three things. It reconstructs the mechanism precisely enough to implement. It ranks prior art and 2025–2026 cutting-edge methods by how well they solve the actual bottlenecks (sparse functional reward, collapsing program priors, search cost, non-identifiability, transfer to natural bytes). It then states a recommended stack and an experimental plan with explicit references.

The source spark is Cephaloform’s thread of 25 September 2026, written as a reaction to Cowsik, Dolev, Li et al., “Self-Play Pretraining with Zero Data” (arXiv:2609.30063). Cephaloform’s formulation is: “instead of generating and predicting I have generating and reverse-engineering, where from the (partially masked) outputs it has to generate a program that reproduces the full outputs,” after which “you can use the reverse engineer swarm as a masked model of any 8bit data generating process… you get ~interpretable symbolic models of your data, since it just outputs code.” Related posts describe a small MoE (about 40M active, 265M total), an RL script already tested on a 40M dense net, A6000-scale experiments, and an ambition to ship a swarm as Hugging Face `custom_code`.

X sources:  
https://x.com/cephaloform/status/2103553190553674153  
https://x.com/cephaloform/status/2103554969232199725  
https://x.com/cephaloform/status/2103570494645834204  
https://x.com/cephaloform/status/2098183733555712460  
https://x.com/michaelyli_/status/2103534415033119001  

---

## 2. Problem statement in operational form

Let \(U\) be a bounded universal machine with Brainfuck semantics: tape cells in \(\mathbb{Z}/256\mathbb{Z}\), eight primitive instructions plus a small macro set, a hard step budget, a hard output length \(T\), and a convention that unmatched brackets are no-ops so every string over the instruction alphabet is executable. A program \(p\) and optional input tape \(\omega\) produce
\[
y = U(p,\omega)\in\{0,\dots,255\}^T.
\]
A mask \(m\) hides a subset of positions, yielding \(\tilde{y}=m\odot y\).

Two policies interact.

- Generator \(g_\phi\) samples \(p\) (and possibly \(\omega\) and a mask schedule).  
- Reverse-engineer \(\rho_\theta\) maps \(\tilde{y}\) to \(\hat{p}\).

The only trustworthy supervision is execution:
\[
r_{\text{inv}} = \operatorname{sim}\big(U(\hat{p},\omega'),\, y\big) - \lambda\,\ell(\hat{p}),
\]
where \(\operatorname{sim}\) is exact match, byte Hamming, or a graded prefix score, and \(\ell(\hat{p})\) is description length. The generator should not be rewarded for raw difficulty. The methods that actually work reward *learnability* or *learning progress*: programs the inverter sometimes reconstructs but has not yet mastered, or programs whose outputs move the inverter’s parameters along its recent training trajectory.

Once \(\rho_\theta\) is competent, freeze it and treat any 8-bit stream as a masked inversion problem. The scientific deliverable is not a lower bits-per-byte number alone. It is a short program that compresses structure an auditor can read.

This is Solomonoff induction with three engineering substitutions. The hypothesis class is the bounded BF machine rather than all Turing machines. The prior is a learned generator regularized toward a length-weighted uniform prior rather than \(2^{-\ell(p)}\) exactly. The posterior is amortized by a neural inverter rather than enumerated.

---

## 3. Why the inverse role is the interesting delta

Self-Play Pretraining (SPP) already shows that a *forward* learner trained only on UTM bytes develops in-context learning and power-law zero-shot loss on natural images, text, audio, and melody, with models under 25M parameters. The generator is trained with GRPO; the reward is the absolute inner product between the learner’s per-sequence loss gradient and the learner’s recent Adam-preconditioned parameter change. That reward is the paper’s real contribution. Uniform sampling of the same machine, and PCFG pretraining, transfer less consistently across modalities. Adaptive search finds recognizable arithmetic and Fibonacci-like programs by round 512; a 164-million-program uniform draw finds none.

Paper, code, weights:  
https://arxiv.org/abs/2609.30063  
https://arxiv.org/html/2609.30063  
https://github.com/acowsik/self_play_pretraining  
https://huggingface.co/nourya-cohen/solomonoff-paper  

SPP does not invert. The learner never has to name a program. Cephaloform’s claim is that inversion buys two things SPP does not: an explicit hypothesis for a natural byte process, and a masked model that can be queried with holes. Absolute Zero Reasoner already treats inversion as a first-class training task under the name *induction* (synthesize a program from input–output pairs) and *abduction* (infer an input from program plus output), but in Python, from a pretrained LLM, with a learnability reward. The swarm idea is AZR induction on a tiny language, with masks instead of clean I/O, and with many small agents instead of one 7B model.

AZR:  
https://arxiv.org/abs/2505.03335  
https://github.com/LeapLabTHU/Absolute-Zero-Reasoner  
https://andrewzh112.github.io/absolute-zero-reasoner/

That is the whole research bet. Everything below is about which existing methods make that bet cheap enough to test.

---

## 4. Taxonomy of methods that matter

Four families keep reappearing. They are not competitors so much as layers.

**Family A — Universal prediction and UTM data.** Solomonoff (1964) is the theory. Grau-Moya, Genewein, Hutter, Orseau, Delétang et al., “Learning Universal Predictors” (ICML 2024, arXiv:2401.14953), is the first serious amortization: meta-train nets on streams from a BrainPhoque UTM, with theory that the protocol converges to Solomonoff induction in the limit. They open-sourced the generators. SPP (2026) is the self-play upgrade of that pipeline: the program prior is no longer uniform; it tracks the learner. Wan and Mei (arXiv:2505.15784) argue that ordinary LLM training already approximates a Solomonoff prior; a later critique (arXiv:2601.05280) says next-token loss is not a program-weighted mixture and that explicit symbolic synthesis is still required for self-improvement. Finzi, Qiu, Jiang, Izmailov, Kolter, Wilson, “From Entropy to Epiplexity” (arXiv:2601.03220), give the right *evaluation* language: computationally bounded observers should maximize extractable structure (epiplexity), not raw entropy. SPP already cites epiplexity as a reason later generator checkpoints are more valuable.

https://arxiv.org/abs/2401.14953  
https://github.com/google-deepmind/neural_networks_solomonoff_induction  
https://arxiv.org/abs/2505.15784  
https://arxiv.org/abs/2601.05280  
https://arxiv.org/abs/2601.03220  
https://github.com/shikaiqiu/epiplexity  

**Family B — Neural synthesis in Brainfuck and other tiny languages.** Abolafia, Norouzi, Le, “Neural Program Synthesis with Priority Queue Training” (arXiv:1801.03526), is still the strongest *small-language* baseline. They keep a priority queue of the \(K\) best BF programs, train an RNN on that queue, sample more, and beat both genetic algorithms and vanilla policy gradient. A length penalty produces short readable programs. Liventsev, Härmä, Petković, BF++ (arXiv:2101.09571), adapt BF for POMDP control. These papers tell you not to start in Python. An eight-token alphabet is an efficiency feature.

https://arxiv.org/abs/1801.03526  
https://arxiv.org/abs/2101.09571  
https://github.com/vadim0x60/cibi  

**Family C — Synthesis from I/O, traces, and latents.** Shin, Polosukhin, Song (NeurIPS 2018) split Karel synthesis into “infer a trace, then infer code,” which is the cleanest ancestor of masked-byte inversion. DreamCoder (Ellis, Wong, Nye, Sablé-Meyer, Morales, Hewitt, Tenenbaum, Solar-Lezama; arXiv:2006.08381) jointly grows a library of abstractions and a neural search policy in a wake–sleep cycle. Stitch (Bowers et al., 2023) makes DreamCoder-style library learning three to four orders of magnitude cheaper. LPN, “Searching Latent Program Spaces” (arXiv:2411.08706), searches a continuous latent of implicit programs with test-time gradients and reports ARC-AGI results without a hand DSLs. NLI / “Gradient-Based Program Synthesis with Neurally Interpreted Languages” (arXiv:2604.18907) learns a discrete primitive vocabulary and a differentiable executor, then refines an induced program by gradient descent through that executor. FunSearch (Romera-Paredes et al., Nature 2024) and AlphaEvolve (Novikov et al., 2025, arXiv:2506.13131) pair an LLM proposer with an exact evaluator and evolve programs (then whole files). They are the current existence proof that “search in program space plus a merciless verifier” finds things humans missed, including matrix-multiplication algorithms.

https://papers.nips.cc/paper/2018/hash/7776e88b0c189539098176589250bcba-Abstract.html  
https://arxiv.org/abs/2006.08381  
https://arxiv.org/abs/2411.08706  
https://arxiv.org/abs/2604.18907  
https://www.nature.com/articles/s41586-023-06924-6  
https://arxiv.org/abs/2506.13131  
https://deepmind.google/blog/alphaevolve-a-gemini-powered-coding-agent-for-designing-advanced-algorithms/  

**Family D — Zero-data self-play with a proposer and a solver.** This is the 2025–2026 explosion. Absolute Zero Reasoner (Zhao et al., arXiv:2505.03335) is the closest named sibling: one model proposes deduction, abduction, and induction tasks over Python triplets; a code executor is the only label; the proposer is paid for learnability (neither 0% nor 100% solver success). R-Zero (Huang et al., arXiv:2508.05004, ICLR 2026) splits Challenger and Solver into separately optimized copies and co-evolves them from a base LLM with no task set. G-Zero (Huang et al., arXiv:2605.09959) drops the external verifier and uses Hint-\(\delta\), the predictive shift between an unassisted answer and a hint-conditioned answer, so self-play can run in open-ended domains. Search Self-play (arXiv:2510.18821, ICLR 2026) does proposer–solver co-evolution for multi-turn search agents. Frontier Learning (Faro et al., arXiv:2609.35426, 28 Sep 2026) treats generator parameters as a search space and uses regret to keep problems at the capability edge; this is the cleanest recent statement of “do not train on a stale fixed pool.” Dr. Free (arXiv:2609.33565, 27 Sep 2026) argues that difficulty rewards for proposers are the wrong proxy and replaces them with an information-gain test against shortcut contexts, cutting proposer training time by more than \(7\times\). ProCredit (arXiv:2609.27532) shows that outcome rewards are too coarse for long-horizon tool use and that credit must be assigned at the turn where verified progress occurs. Self-Play Search Distillation (arXiv:2609.30936, 25 Sep 2026) converts MuZero-like search traces into chains of thought and transfers to math. SPSD and SPP landed in the same week; they are complementary: one distills search structure into language, the other grows structure from a UTM.

https://arxiv.org/abs/2505.03335  
https://arxiv.org/abs/2508.05004  
https://arxiv.org/abs/2605.09959  
https://arxiv.org/abs/2510.18821  
https://arxiv.org/abs/2609.35426  
https://arxiv.org/abs/2609.33565  
https://arxiv.org/abs/2609.27532  
https://arxiv.org/abs/2609.30936  

---

## 5. What is actually most effective, ranked by job

Effectiveness here means: highest chance of a working inverter per GPU-hour on a 10–50M model, not SOTA on HumanEval.

**Most important single idea: pay the generator for frontier structure, not for hardness.** SPP’s gradient-alignment reward, AZR’s learnability reward, Frontier Learning’s regret curriculum, and G-Zero’s Hint-\(\delta\) are four implementations of the same principle. Difficulty-only proposer rewards collapse (Dr. Free is explicit about this; “Scaling Self-Play with Self-Guidance” on theorem proving makes the same point with a Guide model that filters messy hard problems). For a BF inverter, implement learnability first (invert success in \((0.2, 0.8)\)), then try SPP-style progress if you can afford forward-mode gradients through the inverter. Do not reward “the inverter failed.”

**Most important search prior: keep a pool of winners and train on it.** PQT beat GA and PG on BF in 2018 for this reason. SPP independently reinvented a fresh / mutate / replay pool. FunSearch and AlphaEvolve are the same idea at LLM scale, with islands of programs and an exact evaluator. DreamCoder plus Stitch is the same idea with a growing library so search depth falls over time. For a swarm, the shared program pool *is* the swarm memory. Mutation of high-reward programs is not optional decoration; it is how you escape the uniform prior that SPP showed cannot find Fibonacci in 164 million draws.

**Most important language choice: stay Turing-complete and tiny until inversion works.** SPP and Grau-Moya use Brainfuck / BrainPhoque because the alphabet is small, every string is a program, and the hypothesis class is universal. AZR uses Python because it starts from a pretrained LLM and wants transfer to HumanEval. Those are different products. Cephaloform’s “interpretable 8-bit masked model” product is the first one. Add SPP’s ten macros (clear, move, scan-to-zero) immediately; SPP reports they help self-play efficiency and they use the same macros in every baseline so the comparison stays fair. Do not start by evolving Python files with AlphaEvolve. That is a later transfer experiment.

**Most important inversion trick: do not ask the net to jump from bytes to code in one shot.** Shin et al. show that an intermediate trace helps. Masked bytes are a cheap trace: holes force the model to posit latent tape state. NLI and LPN show that a differentiable or latent executor lets you refine \(\hat{p}\) at test time by gradient descent instead of only sampling. A practical compromise for BF: sample \(k\) programs from \(\rho_\theta\), execute them, keep the best match, then locally mutate. That is PQT plus test-time search, and it is far cheaper than a learned latent DSL.

**Most important evaluation idea: measure structure extracted, not only reconstruction.** Epiplexity is the right name. A program that reconstructs a waveform by dumping literals has low scientific value. A short loop that emits the period does not. Report description length of \(\hat{p}\) versus gzip of \(y\), stability of \(\hat{p}\) across masks, and whether known generators (linear congruential, RLE, cellular automata, simple grammars) are recovered. SPP’s own transfer metric — zero-shot bits per byte on held-out natural corpora, never seen in training — remains the clean test that the prior captured universal structure rather than BF idiosyncrasy.

**What not to copy first.** G-Zero’s verifier-free Hint-\(\delta\) is for domains with no executor. You have an executor; use it. R-Zero and Search Self-play assume a capable pretrained LLM as both proposer and solver; that hides the tabula-rasa question SPP and Cephaloform actually asked. AlphaEvolve is too expensive and too Python-shaped for Phase 1. Library learning (DreamCoder/Stitch) becomes high-leverage only after you have a corpus of working inverted programs to compress.

---

## 6. Recommended implementation stack

Copy the machine from SPP Appendix E and Grau-Moya Appendix E. Eight instructions, end token `F`, circular tape, step cap, always-halt, plus the published macros. Implement the interpreter in C, Rust, or vectorized CPython over many tapes; Python loops will dominate the wall clock. Log every tuple \((p,\omega,y,\tilde{y},\hat{p},r)\).

Use two small decoder-only transformers with a shared byte tokenizer of size 256 plus instruction tokens, on the order of SPP’s 3M–24M ladder, or Cephaloform’s 40M-active MoE if that code already runs. Prefix programs and outputs so the same backbone can play both roles, AZR-style, but keep separate LoRA heads or separate agents so generator and inverter do not overwrite each other.

Warm-start the inverter with supervised inversion: hide parts of \(y=U(p,\omega)\) and train \(\rho_\theta\) to emit \(p\). Then drop the gold \(p\) and switch to execution reward plus length penalty. Train the generator with GRPO (SPP and G-Zero both use it) against a learnability reward. Maintain a PQT/SPP pool: top programs by recent invert-progress, mutated copies, uniform fresh samples, replay.

Mask curriculum: start at 15% random spans, raise to 40% and 70%, and add a prefix-only condition. Prefix-only is the “continue this process” query you will want at inference.

After inversion is non-zero on synthetic streams, freeze \(\rho_\theta\) and evaluate as a masked model on the same natural byte corpora SPP already baked (DCLM text, images, audio, melody, DNA). Reuse their scoring scripts. That comparison is free scientific leverage.

X discussion worth tracking while implementing: Michael Li’s announcement thread and Anand Kumar’s 28 September 2026 reading notes, which correctly flag that future papers will live or die on the choice of program space and the distribution over programs, not on another transformer tweak.

https://x.com/michaelyli_/status/2103534415033119001  
https://x.com/anand_k27/status/2104462764911870135  
https://x.com/cephaloform/status/2103608970342441395 (AZR call-out)

---

## 7. Failure modes that have already been documented

Non-identifiability is structural. Infinitely many programs emit the same prefix. Without a length penalty and a prior tilted toward short programs you will learn a lookup table. PQT and FunSearch both lean on brevity for this reason.

Binary exact-match rewards are too sparse for random-init BF. Grade Hamming first, add an exact-match bonus, keep the supervised warmup.

Difficulty rewards for the generator produce garbage. This is the consensus of SPP’s reward ablations, AZR’s learnability design, Dr. Free, Frontier Learning, and the theorem-proving self-play guidance work.

Uniform program sampling does not find structure at practical budgets. That is SPP’s most useful negative result.

UTM self-play cannot capture contingent facts. SPP states this limitation plainly. Do not evaluate the inverter on factual QA.

Unreadable BF is a product failure if interpretability is the pitch. Keep macros, run a post-hoc simplifier (SPP already shortens programs after evaluation), and cluster programs by I/O behavior rather than by token string.

Compute will be spent in the interpreter, not in attention, until the model is large. Cap steps. Batch tapes. Do not run one program per Python process.

---

## 8. Experimental plan the agent should execute

Phase 0 freezes the machine and the logger. No training until \(U\) is deterministic and every run is replayable.

Phase 1 is a single generator–inverter pair on synthetic streams only. Success criterion: recover a 20-token program from 30% holes at non-trivial rate, and rediscover at least one arithmetic or periodic family faster than uniform sampling.

Phase 2 closes self-play. Gold \(p\) is no longer a label. Learnability or progress reward on the generator. Shared pool with mutation. Success criterion: invert success on held-out generated streams rises with rounds while mean \(\ell(\hat{p})\) falls.

Phase 3 freezes the inverter and scores natural 8-bit corpora under mask-then-invert-then-execute. Report reconstruction, bits per byte of the program versus a same-size byte LM, and epiplexity-style structure if the Finzi code can be reused.

Phase 4 is the interpretability audit: pretty-print macros, measure program stability across masks, ask whether known generators are recovered.

Phase 5 ablates only what moved a Phase 1–3 metric: macros, mask rate, \(\lambda\), learnability versus progress reward, pool mutation rate, number of invert agents. Compare against uniform-prior BF (Grau-Moya / SPP control), PQT, a byte BERT trained on the same synthetic \(y\), and SPP’s forward learner.

Do not scale past 50M or add Python/AlphaEvolve until Phase 3 shows transfer. The paper is “masked inversion of self-play UTM streams yields short programs that explain natural 8-bit structure.” Everything else is scale theater.

---

## 9. Master reference list

### Core target and SPP
- Cowsik, Dolev, Li, De Luca, Cohen, Goodman, Levine. Self-Play Pretraining with Zero Data. arXiv:2609.30063. https://arxiv.org/abs/2609.30063  
- HTML: https://arxiv.org/html/2609.30063  
- Figures/eval: https://github.com/acowsik/self_play_pretraining  
- Checkpoints: https://huggingface.co/nourya-cohen/solomonoff-paper  
- Author thread: https://x.com/michaelyli_/status/2103534415033119001  
- Cephaloform thread: https://x.com/cephaloform/status/2103553190553674153  
- Cephaloform inversion note: https://x.com/cephaloform/status/2103554969232199725  
- Cephaloform masked-model claim: https://x.com/cephaloform/status/2103570494645834204  
- Cephaloform swarm build: https://x.com/cephaloform/status/2098183733555712460  
- Community read: https://x.com/anand_k27/status/2104462764911870135  

### Universal prediction
- Solomonoff. A Formal Theory of Inductive Inference. 1964.  
- Grau-Moya et al. Learning Universal Predictors. ICML 2024 / arXiv:2401.14953. https://arxiv.org/abs/2401.14953  
- Code: https://github.com/google-deepmind/neural_networks_solomonoff_induction  
- Wan and Mei. Large Language Models as Computable Approximations to Solomonoff Induction. arXiv:2505.15784. https://arxiv.org/abs/2505.15784  
- On Solomonoff Induction in LLMs and the Limits of Self-Improving. arXiv:2601.05280. https://arxiv.org/abs/2601.05280  
- Finzi et al. From Entropy to Epiplexity. arXiv:2601.03220. https://arxiv.org/abs/2601.03220  
- Epiplexity code: https://github.com/shikaiqiu/epiplexity  

### Tiny-language synthesis
- Abolafia, Norouzi, Le. Neural Program Synthesis with Priority Queue Training. arXiv:1801.03526. https://arxiv.org/abs/1801.03526  
- Liventsev, Härmä, Petković. BF++. arXiv:2101.09571. https://arxiv.org/abs/2101.09571  
- Code: https://github.com/vadim0x60/cibi  

### I/O, traces, libraries, latent programs
- Shin, Polosukhin, Song. Improving Neural Program Synthesis with Inferred Execution Traces. NeurIPS 2018. https://papers.nips.cc/paper/2018/hash/7776e88b0c189539098176589250bcba-Abstract.html  
- Ellis et al. DreamCoder. arXiv:2006.08381. https://arxiv.org/abs/2006.08381  
- Macfarlane and Bonnet. Searching Latent Program Spaces. arXiv:2411.08706. https://arxiv.org/abs/2411.08706  
- Gradient-Based Program Synthesis with Neurally Interpreted Languages. arXiv:2604.18907. https://arxiv.org/abs/2604.18907  
- Romera-Paredes et al. FunSearch. Nature 2023/24. https://www.nature.com/articles/s41586-023-06924-6  
- Novikov et al. AlphaEvolve. arXiv:2506.13131. https://arxiv.org/abs/2506.13131  
- DeepMind AlphaEvolve blog: https://deepmind.google/blog/alphaevolve-a-gemini-powered-coding-agent-for-designing-advanced-algorithms/  
- Mathematical exploration with AlphaEvolve. arXiv:2511.02864. https://arxiv.org/abs/2511.02864  
- The Program Is Still There: A Conservation Law for Program Discovery. arXiv:2606.13799. https://arxiv.org/abs/2606.13799  

### Zero-data and frontier self-play
- Zhao et al. Absolute Zero: Reinforced Self-play Reasoning with Zero Data. arXiv:2505.03335. https://arxiv.org/abs/2505.03335  
- AZR code: https://github.com/LeapLabTHU/Absolute-Zero-Reasoner  
- AZR site: https://andrewzh112.github.io/absolute-zero-reasoner/  
- Huang et al. R-Zero. arXiv:2508.05004. https://arxiv.org/abs/2508.05004  
- R-Zero code: https://github.com/Chengsong-Huang/R-Zero  
- Huang et al. G-Zero. arXiv:2605.09959. https://arxiv.org/abs/2605.09959  
- Search Self-play. arXiv:2510.18821. https://arxiv.org/abs/2510.18821  
- Faro et al. Frontier Learning. arXiv:2609.35426. https://arxiv.org/abs/2609.35426  
- Dr. Free. arXiv:2609.33565. https://arxiv.org/abs/2609.33565  
- Dr. Zero. arXiv:2601.07055. https://arxiv.org/abs/2601.07055  
- ProCredit. arXiv:2609.27532. https://arxiv.org/abs/2609.27532  
- Self-Play Search Distillation. arXiv:2609.30936. https://arxiv.org/abs/2609.30936  
- Ladders of Thought. arXiv:2609.25643. https://arxiv.org/abs/2609.25643  

### Classical intrinsic motivation (cited by SPP)
- Schmidhuber. Driven by Compression Progress. 2008/2012. SPP related-work section.  

---

## 10. One-paragraph instruction to the implementing agent

Implement a bounded Brainfuck UTM with SPP macros; train a small generator and a small inverter; warm-start inversion with gold programs and masks; switch to execution match plus length penalty; train the generator with GRPO on learnability, not failure; keep a PQT-style pool of mutated winners; evaluate first on rediscovery of simple computable streams, then as a frozen masked model on SPP’s natural byte corpora; judge success by short stable programs that reconstruct structure, not by parameter count. Use Absolute Zero’s induction task as the conceptual template and SPP’s machine plus reward philosophy as the engineering template. Do not introduce Python, pretrained 7B solvers, or AlphaEvolve until that loop works.
```
## See Also

- [[architecture-search-methodology]]
- [[sliding-window-attention]]
- [[banded-swa]]
