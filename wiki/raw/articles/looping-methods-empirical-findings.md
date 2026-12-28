---
source_url: local ingest (no URL recorded)
ingested: 2026-09-30
sha256: 15622d9b7e7abec0c334331626765f2fbbf3054e5dc2b52f401baa96a76ff09f
---
**Self-Play Pretraining with Zero Data** is a 2026 proof-of-concept showing that two randomly initialized transformers can co-evolve on purely synthetic byte sequences produced by programs running on a universal Turing machine (UTM), with no natural data ever used in training, yet still exhibit predictable power-law improvements in zero-shot next-token loss on held-out natural modalities plus the emergence of in-context learning.

The work, posted 24–25 September 2026, treats data generation itself as an adaptive search over the space of all computable structure, drawing directly on Solomonoff induction. A generator proposes short programs; a learner trains by ordinary next-token prediction on the resulting byte strings; the generator is updated with RL so that it keeps proposing programs whose outputs sit at the current frontier of what the learner can usefully absorb. The result is an unbounded, compute-limited curriculum whose regularities (repetition, composition, recursion) transfer across domains.

### Core Method
Both models are byte-level decoder-only Llama-style transformers (256-token vocabulary, 4096-token context). The generator’s output alphabet is restricted to a compact Brainfuck-like language plus a handful of macros; every generated string is therefore a valid program. Execution occurs on a circular 8-bit tape with finite time/memory budgets so that every program produces a well-defined byte sequence.

The learner is trained with standard cross-entropy. The generator receives a scalar reward equal to the absolute value of the AdamW-preconditioned inner product between (a) the gradient of the learner’s loss on that program’s output and (b) the learner’s recent parameter movement. This “gradient-overlap” reward prefers programs that push the learner along its current learning trajectory rather than merely making the output hard to predict. A KL penalty toward a uniform (Solomonoff-like) prior plus a small supervised “experience-replay” term keep the generator from collapsing. Training proceeds in interleaved rounds: sample programs → execute on the UTM → update learner → compute rewards → update generator.

### Empirical Findings
Under a fixed 34-billion-token budget the zero-shot validation loss on DCLM text, CIFAR-10 images, Speech Commands audio, Mutopia melodies, GRCh38 DNA and formal-math statements all fall as power laws in self-play compute. The observed exponents are comparable to (sometimes steeper than) those obtained by ordinary pre-training on the same modalities. A fixed non-adaptive universal prior and a PCFG baseline scale more slowly and fail to produce reliable in-context learning. After enough in-context examples the self-play learners solve reverse-string, stack, associative-recall, sum and min/max tasks at near-perfect accuracy; the baselines do not. Later generator checkpoints also produce data of measurably higher “epiplexity” and yield stronger transfer when used as a static curriculum for a fresh learner. The generator spontaneously discovers arithmetic progressions, Fibonacci sequences and low-degree polynomials far earlier than uniform sampling would be expected to.

The authors interpret the transfer via a simple ansatz: natural data is a mixture of world-specific contingent facts and universal computable regularities. Self-play supplies only the latter; if those regularities are the statistical bottleneck, power-law improvement on natural data follows even though no natural tokens were ever seen.

### Relation to Prior Work
The intellectual lineage is explicit.

- Solomonoff (1964) supplied the idealized, uncomputable predictor that considers every program, weighted by length.
- Grau-Moya et al. (2024) “Learning Universal Predictors” (arXiv:2401.14953) first showed that transformers meta-trained on UTM traces can amortize Solomonoff-like induction and exhibit in-context algorithmic learning. Code: https://github.com/google-deepmind/neural_networks_solomonoff_induction.
- Bloem (2025) “Universal pre-training by iterated random computation” (arXiv:2506.20057) demonstrated that training on traces of random computation already yields zero-shot ICL and faster subsequent fine-tuning on real data. The present paper replaces the fixed random generator with an adaptive, learner-aware generator.
- Finzi, Qiu, Jiang, Izmailov, Kolter & Wilson (2026) introduced *epiplexity* (arXiv:2601.03220) as a compute-bounded measure of reusable structure; the authors use it to confirm that later generator outputs become richer. Code: https://github.com/shikaiqiu/epiplexity.

Additional cited or inspirational works listed by the authors include Schmidhuber’s intrinsic-motivation papers, recent self-play results in formal math / reasoning / coding, and several 2024–2026 scaling and synthetic-data studies (arXiv:2407.00695, 2509.14786, 2604.20209). The paper positions itself as the first demonstration that an *adaptive* search over a universal program space, starting from tabula-rasa weights, produces transferable scaling laws rather than merely domain-specific synthetic data.

### Resources
- Paper: https://arxiv.org/abs/2609.30063 (PDF, HTML)
- Figure/table reproduction code (offline, no GPU required): https://github.com/acowsik/self_play_pretraining
- Released learner checkpoints (100 k–24 M parameters, every 256 rounds, plus uniform-prior and reward-ablation arms): https://huggingface.co/nourya-cohen/solomonoff-paper
- Companion scoring utilities: `icl-pcfg-webtables` branch of the Solomonoff-Figures repository
- Original X thread (figures and intuition thread): https://x.com/michaelyli_/status/2103534415033119001

The work is framed as an existence proof rather than a practical recipe: models remain small (<25 M parameters), the UTM is deliberately minimal, and contingent world knowledge is by construction absent. The authors suggest that future systems could initialize from a modest natural-data seed and then continue scaling on self-generated universal structure, or that the same loop could be run at far larger scale once the compute cost of program search becomes acceptable.
## See Also

- [[m2r-architecture]]
- [[cpu-native-optimizations]]
- [[cpu-training-throughput-optimization]]
