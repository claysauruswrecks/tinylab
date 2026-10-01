# Wiki Index

> Content catalog. Every wiki page listed under its type with a one-line summary.
> Updated: 2026-09-30 | Total pages: 142

## Entities
<!-- Alphabetical within section -->

- [[factory-pattern|Factory Pattern — _min_cfg()]] — Unified factory creating minimal model configs for all 14+ model types; rapid benchmarking
- [[models|M2R Model Inventory]] — 16 model types across 27 Python files, constructors, and key design decisions

|- [[acowsik-self-play-pretraining|Self-Play Pretraining Reproduction (acowsik)]] — **Repo:** github.com/acowsik/self_play_pretraining — figure/table reproduction code (offline, no GPU)
|- [[amx-reasoning-v1-instruct|AMX Reasoning V1 Instruct]] — Small reasoning model from AMX; benchmark target for <100M parameter regime
|- [[diamo-vs-littlelearner|Diamos Tiny Net vs LittleLearner]] — Companion experiments: architecture efficiency vs. data curation precision
|- [[elicitation-playbook|Elicitation Playbook]] — Structured methods for drawing out reasoning, planning, tool use through data design and post-training
- [[fprm|FPRM — Fixed-Point Reasoning Model]] — Non-hierarchical looped Transformer; adaptive halting via fixed-point convergence (Movahedi et al., 2026)
- [[greg-diamos|Gregory Diamos]] — CUDA / SM architect at **NVIDIA**, worked on SIMT independent thread scheduling on Volta architecture
- [[greg-tiny-moe-reasoning|greg/tiny-moe-reasoning]] —  — trained model using this code
- [[intel-emerald-rapids|Intel Emerald Rapids (5th Gen Xeon)]] — 64 cores (Platinum 8592 example)
|- [[klpo|KLPO]] — Critic-free, single-rollout RL for tiny models; token regression + MC-KL → see [[critic-free-single-rollout-rl|Critic-Free Single-Rollout RL]] for full treatment
- [[klpo-littlecurriculum-6m-reasoning|KLPO on LittleCurriculum for 6M]] — Implementable 4-week recipe for 6M reasoning with KLPO
- [[littlecurriculum|LittleCurriculum]] — K-5 filtered pretraining corpus (~88B tokens, 5-stage precision-first filter)
|- [[littlecurriculum-chat|LittleCurriculum-Chat]] — Synthetic K-5 dialogues from Gemini 2.5 Flash, filtered by LittleCurriculum pipeline → see [[littlecurriculum|LittleCurriculum]] for pipeline details
|- [[littlelearner|LittleLearner]] — Qwen3-dense models trained from scratch on LittleCurriculum at 0.6B, 1.3B, 5B → see [[littlecurriculum|LittleCurriculum]] for corpus details
- [[mathcamps|MathCAMPS]] — Synthetic word problems tied to 44 Common Core standards, grades K-8
|- [[gsm8k|GSM8K]] — Grade school math dataset (use filtered K-5 subset only) → see [[mathcamps|MathCAMPS]] for K-5 filtering guidance
|- [[tinystories|TinyStories]] — Prior that sub-10M decoders can produce fluent English and limited reasoning → see [[tiny-lm-reasoning|Tiny LM Reasoning]] for context
|- [[littlelearner-project|LittleLearner Project]] — **Paper:** arXiv:2608.13545 → see [[littlecurriculum|LittleCurriculum]] for project details
- [[mathodyssey|MathOdyssey]] — Small, high-quality held-out evaluation dataset; 387 expert problems with detailed solutions
- [[nourya-cohen-solomonoff-paper|nourya-cohen/solomonoff-paper]] — **HF:** released learner checkpoints (100 k–24 M params) from self-play pretraining paper
|- [[special-token-design|Special Token Design]] — Collision-resistant naming, atomic vs. string tokens, the `<|scx:v1:...|>` protocol → see [[special-token-categories|Special Token Categories for Reasoning]] for full treatment
- [[talkie-1930|Talkie-1930]] — **No** digital computers, Python, or post-1930 events in pretrain — contamination-free vs modern benchmarks
- [[huginn|Huginn-0125]] — **Paper:** arXiv:2502.05171; 3.5B parameter sandwich looped Transformer (2+4+2)
- [[nanbeige|Nanbeige 4.2]] — **Paper:** arXiv:2607.22083; 3B fixed R=2 looped Transformer — highest-confidence "just ship two passes"
|- [[ouro|Ouro]] — **Paper:** arXiv:2510.25741; ByteDance Seed; 1.4B/2.6B fixed R=4, 7.7T tokens at internet scale
|- [[open-r1-math-220k|OpenR1-Math-220k]] — **HF:** 220k math problems with 2-4 DeepSeek-R1 verified traces; core training dataset for verifiable reasoning
|- [[open-thoughts-114k|OpenThoughts-114k]] — **GH:** 114k cross-domain CoT dataset (math, code, science, puzzles); verified with answer matching and unit tests

## Concepts

- [[bpe-adversarial-vulnerabilities|BPE Adversarial Vulnerabilities]] — BPE tokenization creates mismatches between human input, guardrail tokenization, and model embeddings; exploitable via character-level perturbations
- [[banded-swa|Banded Sliding Window Attention]] — Single SDPA call with banded causal mask (i >= j and i - j < window); O(L·W) memory, no chunk boundary overhead
- [[bottleneck-ffn|Bottleneck FFN]] — Replaces dense GLU-MLP with bottleneck architecture (d_model → d_model/2 → d_model); ~4.2x parameter reduction
- [[casted-linear|CastedLinear]] — Linear layer that casts weights to bf16 for forward pass, keeps fp32 master for optimizer; reduces inference memory bandwidth
- [[graded-granule|GradedGranule]] — Scored-position optimization: selects only high-confidence positions for loss computation, reducing memory pressure
- [[hybrid-model|HybridModel]] — 3 SWA layers (learning capacity) + 3 LinearAttentionBlock layers (O(T) throughput) combined in one model
- [[linear-attention-block|LinearAttentionBlock]] — Core attention block for V2Model: O(T) gated linear attention with learned PE, no RoPE, no masking
- [[logit-bias|LogitBias]] — Optional unigram vocabulary bias added to logits before softmax; corrects for frequency imbalance on rare tokens
- [[qk-norm|QK Normalization]] — Query/key normalization after projection, before SDPA dot product; stabilizes attention gradients
- [[spectral-norm|SpectralNorm]] — Spectral normalization on all Linear layers; constrains spectral radius for training stability
- [[private-use-areas|Private Use Areas]] — Three PUA blocks (137,468 code points) for private agreement; known vendor assignments, collision-avoidance guidance, recommended allocation patterns
- [[unicode-encoding|Unicode Encoding]] — Codespace (17 planes, 1.1M code points), UTF-8/16/32 encodings, combining marks, normalization forms (NFC/NFD/NFKC/NFKD), grapheme clusters, surrogates
- [[utf-8|UTF-8]] — 1–4 byte variable-length encoding; ASCII-compatible, self-synchronizing, sort-preserving; byte map, error handling, overlong encoding attacks, adoption stats
- [[v1-improvements|V1 Improvements]] — Six V1 features: BandedSWA, VectorizedLIN, BottleneckFFN, QKNorm, CastedLinear, SpectralNorm
- [[v2-model|V2Model]] — Pure linear attention architecture: all layers are LinearAttentionBlock, O(T) forward and backward, no SWA
- [[vectorized-linear-attention|Vectorized Linear Attention]] — Full-sequence vectorized linear attention: same formulas as V0 but block-diagonal, no Python loop
|- [[answer-conditioned-chain-degradation|Answer-Conditioned Chain Degradation]] — STaR rationalization produces plausible-but-unfaithful chains; fade to >=70% answer-blind traces
|- [[acowsik-self-play-pretraining|Acowsik Self-Play Pretraining]] — Two randomly initialized transformers co-evolve on synthetic UTM programs
|- [[amx-reasoning-v1-instruct|AMX Reasoning V1 Instruct]] — Small reasoning model from AMX; benchmark target for <100M parameter regime
|- [[diamo-vs-littlelearner|Diamos Tiny Net vs LittleLearner]] — Companion experiments: architecture efficiency vs. data curation precision
|- [[elicitation-playbook|Elicitation Playbook]] — Structured methods for drawing out reasoning, planning, tool use through data design and post-training
|- [[gsm8k|GSM8K]] — Grade school math dataset (use filtered K-5 subset only) → see [[mathcamps|MathCAMPS]] for K-5 filtering guidance
|- [[intel-emerald-rapids|Intel Emerald Rapids]] — 5th Gen Xeon server CPU; compute platform for CPU-native training and data preprocessing
|- [[klpo|KLPO]] — Critic-free, single-rollout RL for tiny models; token regression + MC-KL → see [[critic-free-single-rollout-rl|Critic-Free Single-Rollout RL]] for full treatment
|- [[klpo-littlecurriculum-6m-reasoning|KLPO LittleCurriculum 6M Reasoning]] — Implementable 4-week recipe: pretrain → SFT → KLPO on K-5 reasoning
|- [[littlecurriculum-chat|LittleCurriculum-Chat]] — Synthetic K-5 dialogues from Gemini 2.5 Flash → see [[littlecurriculum|LittleCurriculum]] for pipeline details
|- [[littlelearner|LittleLearner]] — Qwen3-dense models trained from scratch on LittleCurriculum → see [[littlecurriculum|LittleCurriculum]] for corpus details
|- [[littlelearner-project|LittleLearner Project]] — **Paper:** arXiv:2608.13545 → see [[littlecurriculum|LittleCurriculum]] for project details
|- [[nourya-cohen-solomonoff-paper|Nourya Cohen Solomonoff Paper]] — Self-Play Pretraining with Zero Data (arXiv:2609.30063); existence proof for Solomonoff-like induction
|- [[special-token-design|Special Token Design]] — Collision-resistant naming, atomic vs. string tokens → see [[special-token-categories|Special Token Categories for Reasoning]] for full treatment
|- [[tinystories|TinyStories]] — Prior that sub-10M decoders can produce fluent English → see [[tiny-lm-reasoning|Tiny LM Reasoning]] for context
- [[block-routed-moe|Block-Routed Mixture of Experts]] — **Block routing:** one routing decision per block (e.g., 1024 tokens)
- [[bounded-pretraining|Bounded Pretraining]] — **Validation:** filter quality must be checked against independent grade-labeled corpora
- [[cosmos-moe|CoSMoEs]] — 200M / 1.4B active parameters
|- [[cpu-native-training|CPU-Native Training]] — Train: **6,616 tok/s** on one Emerald Rapids AMX core
|- [[concurrent-training-inference-l3|Concurrent Training + Inference in L3]] — TODO: inference reads live training weights from L3 without waiting for full checkpoint; double-buffering or per-request snapshot options
|- [[critic-free-single-rollout-rl|Critic-free Single-Rollout RL]] — Why 6M cannot afford GRPO groups
|- [[data-curation-as-distillation|Data Curation as Distillation]] — Hold the mix fixed when you change architecture
|- [[dataset-engineering-lexical-graph|Dataset Engineering — Lexical Graph]] — TODO: exhaustive English dictionary + word-to-definition graph to resolve unknown terms in synthetic definitions
- [[doc-isolation|Doc Isolation]] — Training window packs many documents
|- [[edu-datasets-comparison|Edu Datasets Comparison for K-12 Math and Science]] — MathFish, EduAdapt, OpenStax, MathOdyssey, FineMath
|- [[elicitation-methods|Elicitation Methods]] — STaR, Think-Prune-Train, Quiet-STaR, outcome-rl as elicitation families
|- [[elicitation-vs-acquisition|Elicitation vs Acquisition]] — 5B Qwen3-dense trained on 88B tokens of K-5-filtered FineWeb-Edu becomes fluent with a measurable knowledge boundary
|- [[entropy-vector-steering|Entropy Vector Steering]] — Functional gradient based on model's own continuation entropy; backprop average next-token entropy into parameters for steering
- [[fixed-point-looped-transformer|Fixed-Point Looped Transformer]] — Single block repeated to fixed point; adaptive halving via fp_thresh
- [[grpo-training|GRPO Training]] — Large in-scope K-5 lift
- [[hrm|HRM — Hierarchical Reasoning Model]] — Hierarchical baseline; compares against non-hierarchical FPRM
- [[in-context-learning|In-Context Learning (ICL)]] — Zero-shot ~34.0% in-scope; spontaneously emerges with zero natural data via self-play pretraining
- [[induction-heads|Induction Heads / In-Context Learning]] — Olsson et al., Anthropic: induction heads and ICL circuits
- [[kaplan-hoffmann-scaling|Kaplan / Hoffmann Scaling Laws]] — Kaplan/Hoffmann: optimize for train-optimal loss (Chinchilla-optimal compute allocation)
- [[l2-resident|L2-Cache-Resident Inference]] — Plain bf16 weights at these sizes (15 MB bf16 for entire model) are easily cache-resident
- [[l3-cache-optimization|L3-Cache Optimization for CPU Training]] — Activation checkpointing, mixed precision, d_ff reduction, RoPE looping to reduce memory pressure during training
|- [[linear-attention|Linear Attention]] — Log-decay linear attention
|- [[linear-mode-connectivity|Linear Mode Connectivity]] — Independent models with similar accuracy connectable by linear path in weight space; requires re-basin alignment
|- [[liquid-ai|Liquid AI / Liquid Neural Nets]] —  — the methodology
|- [[likely-path-worked-math-then-tpt|Likely Path — Natural Worked Math Then TPT]] — Phase A (FineMath-4+) → Phase B (MathCAMPS TPT)
|- [[looping-methods|Looping Methods]] — Iterative computation loops, recurrent depth, sandwich-style looping for deeper effective computation
- [[littlecurriculum|LittleCurriculum Filter]] — **HF:** https://huggingface.co/datasets/littlelearner/LittleCurriculum — 88B tokens, 5-stage precision-first K-5 filter
- [[m2r-architecture|M2R Architecture]] — 6 layers: `[lin, swa, swa, lin, swa, lin]`
- [[m2r-250m-grid-results|M2R 250M Grid Results]] — 26 model variants trained at 250M tokens; speed, convergence, and generalization benchmarks
- [[m2r-rlt-grid-results|M2R RLT Grid Results]] — 6 RLT experiments (tied vs factorized, layer configs); tied 1e1d is optimal
- [[m2r-model-variants|M2R Model Variants]] — Coconut, Lotus, Codi, Simcot, FPRM, Looped Sandwich, Composition — non-standard model architectures
- [[m2r-special-token-system|M2R Special Token System]] — 15 reserved tokens in `scx:v1` namespace; Quiet-STaR-Lite reasoning tokens
- [[m2r-tokenizer-system|M2R Tokenizer System]] — AMX BPE (default) and Unicode character-level tokenizer; special token registration
- [[m2r-evaluation-methodology|M2R Evaluation Methodology]] — Validation loss, ICL probes, throughput; padding constraints; known issues and fixes
- [[m2r-launch-system|M2R Launch System]] — Grid launcher, slug builder, Makefile targets, W&B integration
- [[m2r-training-empirics|M2R Training Empirics]] — Empirical patterns: convergence curves, dataset saturation, speed vs quality trade-offs
- [[mathcamps|MathCAMPS Eval Suite]] — Grade-stratified synthetic math + strong candidate for elicitation methods (answer-only traces)
- [[nemotron-datasets|NVIDIA Nemotron Datasets]] — **Nemotron-CC** (~6.3T, incl. 1.9T synthetic) — English language pretraining
- [[mc-kl|Monte Carlo KL]] — KL estimator for KLPO, token vs sequence routes
- [[quiet-star|Quiet-STaR]] — Learnable thought tokens; REINFORCE on thoughts that help next-token prediction
|- [[recursive-reasoning|Recursive Reasoning Models]] — FPRM, TRM, HRM on puzzle tasks; adaptive halting
|- [[recursive-self-improvement|Recursive Self-Improvement]] — AI systems improving their own capabilities through iterative self-modification, self-training, or self-enhancement loops
|- [[roofline|Roofline Analysis]] — Sustains: ~2,231 GF/s bf16 matrix multiply
|- [[sampled-softmax|Sampled Softmax]] — 16k BPE + sampled softmax + ban list is a pile of hacks
|- [[score-centering|Score Centering]] — Additive correction for RL drift under training-inference mismatch
|- [[sliding-window-attention|Sliding Window Attention]] — Window size: 256 tokens
|- [[sparse-rl-updates|Sparse RL Updates]] — RL updates applied to only a subset of parameters; reduces compute, improves stability, BF16 rounding interactions
- [[special-token-categories|Special Token Categories for Reasoning]] — High-value token types: reasoning boundary, verification, tool calls, planning, uncertainty
- [[structure-over-scale|Structure Over Scale]] — Same "CPU is the cluster" bet
- [[self-play-pretraining|Self-Play Pretraining with Zero Data]] — Randomly initialized transformers co-evolve on synthetic UTM programs; power-law transfer to natural modalities without ever seeing natural data
- [[training-inference-mismatch|Training-Inference Mismatch (TIM)]] — Why RL is sensitive to trainer/sampler differences; drift is the cause
- [[think-prune-train|Think–Prune–Train]] — TPT loop: sample, prune by gold match, SFT; no RL required
- [[tiny-models-emergence|Tiny Models — Emergence of Reasoning]] — Do not compare to GPT-2-small trained on WebText and call it a contradiction
- [[token-primitives|Token Primitives and Atomicity]] — String delimiter vs. atomic tokenizer token; `skip_special_tokens` pitfalls
- [[tokenizer-free-models|Tokenizer-Free Models]] — CANINE, ByT5, Byte Latent Transformer: drop BPE entirely, operate on raw bytes; minimal adversarial surface
- [[trm|TRM — Tiny Recursive Model]] — Hierarchical baseline with multi-layer, singlez, and hier6 variants
- [[vocab-surgery|Vocab Surgery]] — 16,384 BPE vocabulary
|- [[reasoning-architecture-research-plan|Reasoning Architecture Research Plan]] — Comprehensive plan for verifiable reasoning curriculum, contamination controls, evaluation battery, and architecture ablation experiments
|- [[verifiable-reasoning-curriculum|Verifiable Reasoning Curriculum]] — Three-claim design (algorithmic reasoning, multistep solutions, cross-cognitive transfer) with synthetic generated tasks, OpenR1-Math-220k, and contamination-controlled evaluation
- [[tiny-lm-reasoning|Tiny LM Reasoning]] — Sub-10M models reason only on short, bounded distributions; target 2-8 sentence CoT, K-3 arithmetic first
- [[k5-knowledge-boundary|K-5 Knowledge Boundary]] — The capability ceiling is set by pretraining exposure, not by the RL algorithm
- [[eliciting-invented-reasoning-traces|Eliciting Invented Reasoning Traces]] — STaR, TPT, Quiet-STaR, and outcome-RL as elicitation families for answer-only data
|- [[v1-tokenizer-comparison|V1 Tokenizer Comparison — BPE vs Unicode]] — Parameter budget, convergence, and throughput trade-offs for M2R v1 retraining
|- [[v2-optimization|V2 Optimization Investigation]] — V1 benchmark results (4.5x slower than V0); recommendation: linear attention everywhere

## Looped Transformers (new 2026-09-24)

- [[coconut-latent-cot|Coconut Latent-CoT]] — Feed last hidden state back as next embedding; continuous thought in latent space
-  — Adaptive fixed-point convergence halting; det/gamma/expon training modes
- [[recurrent-looped-transformer|Recurrent Looped Transformer (RLT)]] — Time-looping: carry state from token t to t+1; O(window) KV cache
- [[curse-of-depth|Curse of Depth]] — Pre-LN stacks waste unique depth; Jacobians collapse toward identity
- [[deeploop|DeepLoop]] — Residual scaling correction for looped Transformers; α=(2N)^{1/2} for shared weights
- [[input-reinjection|Input Re-Injection]] — Re-inject original embedding at every loop step; prevents forgetting
- [[iterative-supervision|Iterative Supervision]] — Supervise every loop step, not just final output; prevents depth halting
- [[looped-transformer|Looped Transformer]] — Uncouple stored params from serial depth; K blocks × R rounds = N unrolled depth
- [[recurrent-depth|Recurrent Depth]] — Umbrella concept: depth-looping, latent-token looping, and time-looping are distinct axes
- [[sandwich-looping|Sandwich Looping]] — Prelude → shared core loops → coda; the standard production template
- [[test-time-compute|Test-Time Compute]] — Scale inference compute via looping without increasing stored parameters
- [[token-adaptive-recursion|Token-Adaptive Recursion]] — Lightweight router assigns per-token recursion depth; MoR is the cleanest implementation

## Bench Methodology (new 2026-09-28)

- [[4-axis-bench-compose-maxxing|4-Axis Bench/Compose Maxxing]] — Two-tier benchmark: Suite 16 component bench (single core pinned) → Suite 17 composed model bench (full cores); select best by throughput, loss/step, L3 MB, efficiency ratio
- [[architecture-search-methodology|Architecture Search Methodology]] — Two-tier bench→compose workflow: single-core pinned component bench → multi-core model bench → select best by 4-axis metrics
- [[grid-bench-suites|Grid Bench Suites Registry]] — All 17 suites in grid.py; 14 pass, 1 skip, 1 fail (infrastructure), 1 new (composed models)
|- [[training-grid-sweep|Training Grid Sweep]] — Suite 18: 20m-token training sweep across 6 model×size configs; final loss comparison
- [[four-axis-benchmarking|Four-Axis Benchmarking]] — Four-axis approach: tokens/sec, loss, params, L3 MB; Suite 14/16 component benchmarks
- [[grid-bench-overview|Grid Benchmark Overview]] — Unified runner with 18 suites for model architectures, components, training methods, and optimization features
- [[layer-variant-cycling|Layer Variant Cycling]] — 14 layer variants for base v0 model; architecture search via d_model, n_layers, window, d_ff, all_swa
- [[model-composition-hierarchy|Model Composition Hierarchy]] — 16 models tagged with components; subset/superset relationships for model mixing
- [[composability-model|Composability Model]] — Component → model → composition hierarchy; v0 base, V1 subset, best_block superset
- [[component-assembly-hierarchy|Component Assembly Hierarchy]] — 3-level hierarchy (component → model → composition); CSV output structure
- [[training-methods|Training Methods — Suite 5]] — STaR, TPT, Quiet-STaR, GRPO, CriticFree RL; five approaches to improving reasoning capability

## Comparisons

- [[diamos-vs-littlelearner|Diamos Tiny Net vs LittleLearner — Companion Experiments]] — **Damos:** Curation is the lever — isolate X, watch it appear
- [[klpo-vs-grpo-vs-flashreinforce|KLPO vs GRPO vs FlashREINFORCE]] — Rollouts, critics, baselines, and off-policy handling compared

## Queries

- [[6m-klpo-littlecurriculum-playbook|6M KLPO LittleCurriculum Playbook]] — Offline playbook: pretrain → SFT → KLPO on K-5 reasoning
