---
source_url: local ingest (no URL recorded)
ingested: 2026-09-30
sha256: 23542d4861dde218ab1aae46effd46037e2e2759d28ee90415fd2074654bc6ec
---
```markdown
---
title: Zero-Data and Universal Self-Play Pretraining
type: concept
tags: [pretraining, self-play, solomonoff, synthetic-data, generalization, weakness, UTM, ICL]
updated: 2026-09-30
ingested: 2026-10-06
sha256: 84fd6867e8ca89c3851b9b83071d984e7e7f9d49433165707bf2323d340c1e8a
status: synthesis
related:
  - Solomonoff induction
  - [[bennett-weakness]]
  - Synthetic pretraining
  - [[in-context-learning]]
---

# Zero-Data and Universal Self-Play Pretraining

This page is a compiled technical survey of prior art and current methods for pretraining sequence models with little or no human-curated natural data, with emphasis on self-play, universal Turing-machine (UTM) generators, Solomonoff-style priors, and competing accounts of why such models transfer. The immediate trigger is the September 2026 preprint *Self-Play Pretraining with Zero Data* (Cowsik, Dolev, Li et al.; arXiv:2609.30063) and the adjacent theoretical claim, raised in public discussion by @sadasant pointing at Michael Timothy Bennett, that complexity and description-length minimisation are confounded rather than causal for generalisation.

The practical question is which methods are most effective and compute-efficient at producing transferable structure: next-token skill on unseen natural modalities, in-context learning, and warm-start acceleration when real data later appears. The theoretical question is whether that transfer comes from approximating a universal mixture over programs, from an adaptive curriculum that sits at the learner’s frontier, or from selecting *weak* (high-extension, low-overconstraint) hypotheses rather than short ones.

## Problem statement

Standard language-model pretraining scales with human text, images, audio, and code. That corpus is finite, legally constrained, and curated on the model’s behalf. A more general programme would let the model search the space of computable data-generating processes and keep only those sequences that improve its own predictor. If that search works, training data becomes a function of compute rather than of crawled human artefacts.

Two scientific constraints make the problem sharp. First, if any natural data leaks into the generator or the learner, transfer is no longer evidence that structure can emerge *ex nihilo*. Second, a fixed universal prior over programs is not the same as a learned, learner-conditioned prior: the former is closer to Solomonoff induction, the latter is an adaptive curriculum. Methods should be compared on both axes.

## Lineage: universal prediction into neural nets

Solomonoff induction is the Bayesian mixture over all computable sequence measures, weighted by program length. It is incomputable. The modern neural programme is to *amortise* a usable fragment of that mixture into a finite transformer or LSTM by training on outputs of random or searched programs executed on a UTM.

DeepMind’s *Learning Universal Predictors* (Grau-Moya et al., ICML 2024; arXiv:2401.14953; code at google-deepmind/neural_networks_solomonoff_induction) is the first large empirical demonstration. Random programs are fed to UTMs; LSTMs and transformers are meta-trained on the resulting sequences. Scaling model size improves algorithmic prediction. Large transformers transfer to other algorithmic sources and approach Context Tree Weighting on variable-order Markov sources, which is evidence that they can represent mixtures over programs rather than a single generator.

Young and Witbrock (*Transformers as Approximations of Solomonoff Induction*, arXiv:2408.12065; ICONIP 2024) treat the same idea as a modelling hypothesis: transformers are bounded approximations of Solomonoff induction, not merely generic sequence models. Alignment Forum follow-up work tested whether ordinary text-pretrained GPT-2-class models already perform reasonably at Solomonoff-style sequence prediction without UTM training; they do better than chance, which suggests that natural-language pretraining already installs some universal-prediction machinery, but does not replace tabula-rasa UTM training as a scientific control.

Peter Bloem’s *Universal pre-training by iterated random computation* (arXiv:2506.20057, June 2025) is the closest direct predecessor of the 2026 self-play paper. Bloem samples random computations, optionally iterates them (output of one random program becomes input to another), and pretrains transformers on the resulting streams. The paper argues this is an approximation to the universal distribution and shows zero-shot in-context learning on synthetic and real-world corpora, with gains that grow with scale and with faster subsequent finetuning. Iteration is the distinctive claim: passing already-computed structure through another random program enriches the data relative to a single UTM draw. The 2026 Li et al. paper cites Bloem as the closest empirical setting and then replaces a *fixed* random/universal prior with a *learned generator trained by RL against the learner*.

PCFG and massive-grammar pretraining sit one step down in universality. Jumelet and Zuidema (Findings of EMNLP 2023; arXiv:2310.14840) induce a state-split PCFG with millions of rules from parsed natural text, generate a controlled corpus, and train LMs with access to the true distribution. That setup is invaluable for interpretation and for measuring how close a neural LM gets to a known generative process, but the grammar is derived from natural language, so it is not zero-data in the Solomonoff sense. Li et al. use PCFG pretraining as a strong structured baseline: it transfers well on text and code and less consistently on images, audio, and melodies.

## The 2026 method: Self-Play Pretraining with Zero Data

Cowsik, Dolev, Li, De Luca, Cohen, Goodman, and Levine (arXiv:2609.30063, 24 Sep 2026; GitHub acowsik/self_play_pretraining; weights nourya-cohen/solomonoff-paper) start both a generator and a learner from random initialisation. The generator proposes programs for a minimal byte-valued UTM. Execution, possibly with random input, yields byte sequences. The learner is an autoregressive transformer trained by ordinary next-byte cross-entropy on those sequences. The generator is trained with reinforcement learning to emit sequences at the frontier of the current learner: programs that are too easy or already mastered yield little learning signal; programs that are pure noise also yield little signal. The result is an adaptive curriculum over the space of computable processes.

The scientific claim is transfer under a clean isolation: neither network is trained on natural data, yet zero-shot validation loss on natural text, images, audio, and melodies falls predictably with self-play compute. The learner develops in-context learning. During training the generator discovers recognisable mathematical sequences (Fibonacci-like structure is the public example). A 24M-parameter self-play checkpoint used as a warm start reduces tokens-to-criterion on subsequent natural pretraining (ESC-50 is the reported audio example). Model ladder rungs run from ~99k to ~24.4M parameters. Fixed-prior (uniform/universal) and PCFG arms are the main controls; self-play scales more consistently across modalities than PCFG and faster than a frozen universal prior.

Public discussion on X after the 25 Sep 2026 thread by @michaelyli_ treated the work as a proof of concept rather than a production pretraining recipe. @anand_k27 argued that the choice of program space and the induced program distribution will be the main ablation axis in follow-on work. Karpathy followed the author account. @sadasant replied by pointing at Bennett’s *Is Complexity an Illusion?* (arXiv:2404.07227) as the deeper paper, i.e. as a claim about *which objective* should govern search in program space, not merely that search is possible.

Efficiency caveats are first-order. The method is tabula rasa by design, which is scientifically clean and practically expensive. Program execution on a UTM is a sparse, high-variance environment for RL. Reported models remain small. Transfer is measured as zero-shot loss and ICL on held-out natural corpora, not as chat or tool-use competence. The paper itself frames the result as an existence proof that useful predictive structure can be found by self-play over a universal program space.

## Competing and adjacent methods (2024–2026)

Several 2025–2026 lines attack “data-free” improvement but from pretrained checkpoints rather than random init, so they are not substitutes for universal pretraining.

Language Self-Play (Kuba et al., arXiv:2509.07414) casts capability as a game and improves a Llama-3.2-3B-Instruct model on instruction following, math, and code with no extra human data. G-Zero (Huang et al., arXiv:2605.09959) is verifier-free co-evolution for open-ended generation using a Hint-δ intrinsic reward. J-Zero (arXiv:2608.26582) co-evolves Challenger, Solver, and Judge from base models and reports continued gains through ten iterations where R-Zero and G-Zero saturate. Dr. Zero (Yue et al., arXiv:2601.07055) self-evolves search agents against an external search engine without curated QA pairs. These methods are currently more *effective* at raising benchmark scores on already-trained models. They are not answers to the tabula-rasa question.

Synthetic-data pretraining that still starts from organic web text is a different efficiency story. Systematic mixture studies (e.g. *Demystifying Synthetic Data in LLM Pre-training*, arXiv:2510.01631) find that rephrased synthetic data *alone* is not faster than web text, while a ~30% rephrase mix can yield 5–10× speedups to a given validation loss at large budgets. Textbook-style pure generation is brittle and shows collapse-like patterns. Synthetic Bootstrapped Pretraining (arXiv:2509.15248) models inter-document relations and synthesises a new corpus from the same seed data, closing a substantial fraction of the gap to an oracle with 20× more unique tokens. SynPro and related rephrase/reformat RL generators argue that organic data is under-utilised by naive repetition and can be stretched several-fold. These methods win on tokens-per-loss when *some* human corpus exists. They do not replace UTM self-play when the scientific goal is zero natural tokens.

Older synthetic-task pretraining (LIME, Set; Krishnan et al. style work, arXiv:2206.10139) showed that even trivial synthetic objectives can recover a large fraction of natural-pretraining benefit for downstream transfer in smaller encoder/T5 regimes. That result is a reminder that the *existence* of transfer from non-natural data is not new; what is new is searching an unrestricted computable space with a co-evolving generator.

## Bennett’s line: weakness versus simplicity

Bennett’s sequence is the main theoretical counterweight to “search shorter programs.”

*The Optimal Choice of Hypothesis Is the Weakest, Not the Shortest* (arXiv:2301.12987) defines generalisation as inferring from evidence set A a hypothesis that reconstructs a larger set B. Compression (minimum description length) is neither necessary nor sufficient to maximise the probability of generalisation. Weakness — roughly the cardinality of extensions still compatible with what has been learned — is the better proxy. Under a uniform task distribution, no other proxy dominates weakness maximisation on all tasks while beating it on one. Binary-arithmetic experiments reported 1.1–5× higher generalisation rates for max-weakness versus min-description-length. This is the origin of “Bennett’s razor”: explanations should be no more specific than necessary.

*Is Complexity an Illusion?* (arXiv:2404.07227; AGI-24) pushes the same distinction into form versus function. Simplicity is a property of form; generalisation is a property of function. Without an abstraction layer (an interpreter), all constraints can take equally simple forms, so complexity is subjective. When forms are spatially extended and the vocabulary is finite, a goal-directed process that favours versatility (natural selection, engineering, RL that rewards future optionality) will tend to encode weak constraints as short forms. The observed correlation between simplicity and sample efficiency is then confounding, not causation. Earlier experiments choosing weak constraints over simple forms reported 110–500% improvements in generalisation rate. A comment paper (Simmons, arXiv:2411.08897) disputes whether correct policies exist for a simple multiclass task under the formalism; the debate is unresolved in the literature and should be treated as such.

*Are Flat Minima an Illusion?* (arXiv:2605.05209, 2026) applies the same critique to sharpness. Reparameterising ReLU nets can change Hessian trace by two orders of magnitude with identical predictions, so raw curvature is not a function-level cause. A completion-based weakness score on frozen last-layer features predicts held-out accuracy better than Hessian trace or relative flatness in controlled cohorts.

The relevance to UTM self-play is direct. A generator rewarded only for “sequences the learner cannot yet predict” may hunt *hard* programs, which are often *strong* (highly specific) programs. A generator rewarded for sequences that enlarge the learner’s set of compatible future completions would be hunting weakness. Li et al. use a frontier / learning-progress reward, which is closer to curriculum than to explicit weakness maximisation. Whether those two objectives coincide in a UTM program space is an open experimental question, and it is the natural reading of why Bennett was cited against the new paper.

## Comparative efficiency

On current evidence, ranked by the narrow criterion “zero-shot transfer to natural data from no natural tokens”:

1. Adaptive UTM self-play (Li et al., 2026) is the strongest published tabula-rasa method across multiple modalities, with ICL and warm-start side benefits. Cost is high per token of learner data because of program search and dual-network RL.
2. Fixed universal / iterated-random computation (DeepMind 2024; Bloem 2025) is cheaper per token (no generator RL) and already produces ICL and finetune acceleration, but scales more slowly than adaptive self-play in the 2026 controls.
3. PCFG / grammar-derived synthetic language is efficient for linguistic structure and inferior for cross-modal transfer.
4. Post-training self-play (LSP, G-Zero, J-Zero, Dr. Zero) is the most benchmark-effective *given a pretrained model*, and is the wrong comparison class for the zero-data pretraining claim.
5. Rephrase/mix synthetic pretraining is the most token-efficient path when a human corpus already exists.

No published method yet shows that a 1B+ model trained only on UTM self-play matches a Chinchilla-optimal web-text model on general language benchmarks. The honest frontier is therefore dual: (a) make universal self-play scale without collapsing the generator into degenerate programs, and (b) decide whether the search objective should be learning progress, description length, or weakness.

## Open problems worth tracking

The program representation (minimal UTM versus richer bytecode, versus neural generators that emit bytes directly) is under-ablated. Reward design sits at the junction of curriculum learning, intrinsic motivation, and Bennett-style weakness. Multi-modality from a single byte UTM is surprising and needs mechanistic explanation: what shared computable regularities are being found in images and text? Warm-start results suggest a “pre-pretraining” stage that may be cheaper than it first appears if later natural training is shortened. Critiques of Solomonoff-style simplicity as the right inductive bias remain live; if they are right, longer but weaker programs should be preferred to short brittle ones, which would change the RL reward.

## Sources

- Cowsik, Dolev, Li, De Luca, Cohen, Goodman, Levine. *Self-Play Pretraining with Zero Data*. arXiv:2609.30063 (2026). https://arxiv.org/abs/2609.30063 https://arxiv.org/pdf/2609.30063 https://github.com/acowsik/self_play_pretraining
- Bloem. *Universal pre-training by iterated random computation*. arXiv:2506.20057 (2025). https://arxiv.org/abs/2506.20057 https://peterbloem.nl/publications/up
- Grau-Moya et al. *Learning Universal Predictors*. arXiv:2401.14953 (2024). https://arxiv.org/abs/2401.14953 https://github.com/google-deepmind/neural_networks_solomonoff_induction
- Young and Witbrock. *Transformers as Approximations of Solomonoff Induction*. arXiv:2408.12065 (2024). https://arxiv.org/abs/2408.12065
- Bennett. *The Optimal Choice of Hypothesis Is the Weakest, Not the Shortest*. arXiv:2301.12987. https://arxiv.org/abs/2301.12987
- Bennett. *Is Complexity an Illusion?* arXiv:2404.07227. https://arxiv.org/abs/2404.07227 https://arxiv.org/pdf/2404.07227
- Bennett. *Are Flat Minima an Illusion?* arXiv:2605.05209 (2026). https://arxiv.org/abs/2605.05209
- Simmons. Comment on *Is Complexity an Illusion?*. arXiv:2411.08897. https://arxiv.org/abs/2411.08897
- Jumelet and Zuidema. *Transparency at the Source*. arXiv:2310.14840 / Findings of EMNLP 2023.
- Kuba et al. *Language Self-Play For Data-Free Training*. arXiv:2509.07414.
- Huang et al. *G-Zero: Self-Play for Open-Ended Generation from Zero Data*. arXiv:2605.09959.
- *J-Zero: Unified Challenger–Solver–Judge Self-Evolution from Zero Data*. arXiv:2608.26582.
- Yue et al. *Dr. Zero: Self-Evolving Search Agents without Training Data*. arXiv:2601.07055.
- *Demystifying Synthetic Data in LLM Pre-training*. arXiv:2510.01631.
- *Synthetic Bootstrapped Pretraining*. arXiv:2509.15248.
- *Insights into Pre-training via Simpler Synthetic Tasks*. arXiv:2206.10139.
- X primary thread: Michael Y. Li, 25 Sep 2026, https://x.com/michaelyli_/status/2103534415033119001
- X pointer to Bennett: sadasant, 25 Sep 2026, https://x.com/sadasant/status/2103624519978000550
```

That document is ready to drop into a Hermes `wiki/` tree as a concept page (for example `wiki/concepts/zero-data-self-play-pretraining.md`) with the listed arXiv and X URLs as raw-source candidates under `wiki/raw/papers/` and `wiki/raw/articles/`. If you want a second pass, the highest-value companion pages are a standalone `[[Bennett Weakness]]` entity file and a methods comparison table page that only covers tabula-rasa pretraining so post-training self-play does not contaminate the ranking.