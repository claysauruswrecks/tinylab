# Wiki Index

Total wiki pages: 413

> Content catalog. Every wiki page listed under its type with a one-line summary.
> Updated: 2026-12-28 | Total pages: 413

## Entities
<!-- Alphabetical within section -->

|||- [[factory-pattern|Factory Pattern — _min_cfg()]] — Unified factory creating minimal model configs for all 30 trainable families; rapid benchmarking
|||- [[models|Model Inventory (SUPERSEDED)]] — **Deprecated 2026-12-04.** See [[tinylab-model-families]] for the correct count of 33 families
|||- [[amx-paper|AMX Paper / amx-reasoning-v1-instruct]] — **NEW** — The original AMX research by Diamos et al.; the source of truth and external reference point for tinylab
|||- [[v0-model|V0 Model — AMX Paper Replication]] — **NEW** — Our reproduction of the AMX paper architecture in `tinylab/model/core.py`
|||- [[tinylab-model-families|Tinylab Model Families]] — **NEW** — All 33 model families in three tiers: AMX replication (V0), our improvements (V1/V2/Hybrid), tinylab-only experiments
||- [[apple-m4-max|Apple M4 Max]] — Top-tier Apple dev box: 16-core CPU, 40-core GPU, 128 GB unified memory, 546 GB/s bandwidth
||- [[apple-m4-pro|Apple M4 Pro]] — Mid-tier Apple dev box: 14-core CPU, 20-core GPU, 64 GB unified memory, 273 GB/s bandwidth
||- [[intel-emerald-rapids|Intel Xeon 6 (Granite Rapids / Emerald Rapids)]] — AMX server CPUs for CPU-native training

|- [[acowsik-self-play-pretraining|Self-Play Pretraining Reproduction (acowsik)]] — **Repo:** github.com/acowsik/self_play_pretraining — figure/table reproduction code (offline, no GPU)
|- [[amx-reasoning-v1-instruct|AMX Reasoning V1 Instruct]] — Small reasoning model from AMX; benchmark target for <100M parameter regime
|- [[diamo-vs-littlelearner|Diamos Tiny Net vs LittleLearner]] — Companion experiments: architecture efficiency vs. data curation precision
|- [[elicitation-playbook|Elicitation Playbook]] — Structured methods for drawing out reasoning, planning, tool use through data design and post-training
||- [[fast-weight-programmers-and-linear-transformers|Fast Weight Programmers & Linear Transformers]] — Outer-product memory: additive, delta-rule, and gated delta FWP; equivalence to linear attention; 10 M CPU recipe
||- [[fast-weight-programmer-historical-lineage|Fast Weight Programmer Historical Lineage]] — von der Malsburg (1981) → Schmidhuber ULTRA (1991) → Schlag et al. (2021) → DeltaNet/GLA (2023–24); "Schmidhubered" slang
||- [[fprm|FPRM — Fixed-Point Reasoning Model]] — Non-hierarchical looped Transformer; adaptive halting via fixed-point convergence (Movahedi et al., 2026)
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
||- [[open-thoughts-114k|OpenThoughts-114k]] — **GH:** 114k cross-domain CoT dataset (math, code, science, puzzles); verified with answer matching and unit tests
||- [[solidSF|solidSF]] — Bayesian agentic systems group; presented BRCE (Bayesian Recursive Capability Evolution); low-resource RSI on Raspberry Pi 5
- [[cirnosad|cirnosad]] — Primary author of CarbonBrain/MarsMV4/SpinorMind; physics-inspired LLM architectures (SU(2) spinors, LLG dynamics, (ω,γ) recurrence); 1.55M + 32 MiB hash model
- [[fold-kv|Fold-KV]] — Barnes-Hut multipole binning for KV caches; flat memory at 1M+ tokens; lossy vs reversible modes; deployment hold on 3 runtime defects
- [[coherence-lattice|Coherence Lattice]] — Lean 4 theorem proving (3,637 theorems); oscillator physics, LLG dynamics, Lyapunov convergence; "Coherence Ascent" hypothesis
- [[spinor-mind|SpinorMind]] — Physics-inspired LLM by Dzianis Sachak (SachekDenis); SIX coupled physical levels (SU(2) spinor transport, CFL Lyapunov descent, UV/IR product-key crystals, Barnes-Hut NoPE attention, 3-tier memory thermodynamics, Weyl-E8 MoE compression); 6 theorems; 1,038,504-token CPU proof on pretrained Qwen4-35B-A3B; confidence LOW (self-reported)
- [[whyarethis|whyarethis]] — Primary author of SpinorMind/Fold-KV; ridge maps for molecular steering; LLG/living bonds; 3,600+ Lean theorems
- [[walkurealice|WalkureAlice]] — Chinese concept designer; SU(2)+NoPE+Ternary byte models on CPU; 27-leaf routing; self-state token [感]; zero-shock growth; STaR-style math training
- [[designerofevery|designerofevery]] — X user; Neon agent replicator; LLG vs Householder-WY TinyStories comparisons; Othello D4-S2-LLG
- [[marshallbanang|marshallbanang]] — **NEW 2026-12-27** — X user; source of Phobos technical notes; origin of MarsV4 discussion thread
- [[nrdqed|nrdqed]] — **NEW 2026-12-27** — X user (nrdxp; report: Tim DeHerrera); author of Factoring Trust Lean 4 program with Zachary Collier; Cyphrme org
- [[max-roisch|max_roisch]] — 240+ experiments on RTX 5080; O(5) reflections for S₅ state tracking; Householder-WY fp64 error; null-space continual learning
- [[joaopissad|joaopissad]] — CarbonVision v3: 86.84% CIFAR-10 at 472K params, zero norm/activations
|- [[andre-buckingham|Andre Buckingham]] — CerebroCortex JEPA omni-modal memory; Dory2.0-4B AMD NPU port; agents named neon/carbon/helium
|- [[aquarius-lab-softspace|Aquarius Lab Softspace]] — **NEW 2026-12-27** — Boundary-locked reversible substrate claiming 1T-token O(1) KV in 56.88 MiB on RTX 3070; hyperfactor-ipr bijective addressing; Jolt/Pulsar inference; >6,500 Lean 4 theorems; confidence LOW pending reproduction

## Concepts

|||- [[bayesian-recursive-capability-evolution|BRCE]] — Bayesian RSI as inference over latent self-world state; solidSF's October 2026 announcement; low-resource RSI on Raspberry Pi 5
|||- [[bpe-adversarial-vulnerabilities|BPE Adversarial Vulnerabilities]] — BPE tokenization creates mismatches between human input, guardrail tokenization, and model embeddings; exploitable via character-level perturbations
||- [[amx-bpe-snapshot-bug|AMX BPE Snapshot Decoding Bug]] — Three bugs in full_io_snapshot(): corrupted PUA map, wrong EOT pattern, raw token IDs in prediction. Fixed in commit 0a42567.
||- [[banded-swa|Banded Sliding Window Attention]] — Single SDPA call with banded causal mask (i >= j and i - j < window); O(L·W) memory, no chunk boundary overhead
||- [[bennett-weakness|Bennett Weakness]] — Generalisation driven by hypothesis weakness (low overconstraint), not simplicity or description length; three papers from Bennett (2023–2026)
||- [[bottleneck-ffn|Bottleneck FFN]] — Replaces dense GLU-MLP with bottleneck architecture (d_model → d_model/2 → d_model); ~4.2x parameter reduction
||- [[sliding-window-vs-linear-attention|Sliding-Window vs Linear Attention]] — Static sink+window mask (SWA(64,4)) recovers 93% teacher MMLU with zero training; 2–10× better than linear retrofits on long-context; O(w) memory, no weight updates
||- [[casted-linear|CastedLinear]] — Linear layer that casts weights to bf16 for forward pass, keeps fp32 master for optimizer; reduces inference memory bandwidth
||- [[graded-granule|GradedGranule]] — Scored-position optimization: selects only high-confidence positions for loss computation, reducing memory pressure
||- [[activation-function-selection|Activation Function Selection — Looped Transformer Gradient Flow]] — **NEW 2026-12-07** — Why GELU replaces SiLU in FusedGLUMLP, LeakyReLU replaces ReLU in gates, and SiLU replaces relu2 in MoE experts; gradient flow restored in looped blocks
||- [[gradient-death-fix-2026-12-07|Gradient Death Fix — CompositionModel (SUPERSEDED 2026-12-08)]] — **SUPERSEDED.** All gradient death issues resolved. See [[composition-model-gradient-flow-fixes]] for current state
||- [[composition-model-gradient-flow-fixes|CompositionModel — Structural Gradient Flow Fixes]] — **NEW 2026-12-08** — Six structural fixes restoring 100% gradient flow (124/124 params): layer0 connection, SSD out_proj, local SWA blend, ContextNorm, Attention Injection. Fresh models: 1612 tests pass.
||- [[gated-deltanet-2|Gated DeltaNet-2]] — Decoupled erase/write gates in delta-rule linear attention; recurrent+SWA hybrid; NVIDIA 2026
||- [[hybrid-model|HybridModel]] — 3 SWA layers (learning capacity) + 3 LinearAttentionBlock layers (O(T) throughput) combined in one model
|||- [[hybrid-ssm-attention-fusion|Hybrid SSM-Attention Fusion]] — **NEW 2026-12-08** — SISA (score-level fusion), MARCH (state anchors), Hymba (learnable output scaling), MemMamba (threshold cross-token attention), Harmonic (hierarchical timescales), TransXSSM (unified RoPE). Comparison matrix and recommendations for global→local state influence.
||- [[logo-enable-minimal-impact|LoGo Enable — Minimal Impact Plan]] — **2026-12-13** — Implementation plan for enabling LoGo local attention with <10% throughput overhead; 5.5% FLOPs increase; Mamba-3 simplification analysis (SSA replaces SWA); gradient flow restoration for 35% of dead params.
||- [[logo-enable-implementation-plan|LoGo Enable — Implementation Plan]] — **NEW 2026-12-13** — Detailed plan for Steps 1-3: SWA local branch with independent projections (3.6% overhead), learnable gate MLP (negligible), ContextNorm (negligible). Combined overhead ~3.7%.
|- [[linear-attention-block|LinearAttentionBlock]] — Core attention block for V2Model: O(T) gated linear attention with learned PE, no RoPE, no masking
|- [[logit-bias|LogitBias]] — Optional unigram vocabulary bias added to logits before softmax; corrects for frequency imbalance on rare tokens
|- [[qk-norm|QK Normalization]] — Query/key normalization after projection, before SDPA dot product; stabilizes attention gradients
|- [[spectral-norm|SpectralNorm]] — Spectral normalization on all Linear layers; constrains spectral radius for training stability
|- [[private-use-areas|Private Use Areas]] — Three PUA blocks (137,468 code points) for private agreement; known vendor assignments, collision-avoidance guidance, recommended allocation patterns
|- [[unicode-encoding|Unicode Encoding]] — Codespace (17 planes, 1.1M code points), UTF-8/16/32 encodings, combining marks, normalization forms (NFC/NFD/NFKC/NFKD), grapheme clusters, surrogates
|- [[utf-8|UTF-8]] — 1–4 byte variable-length encoding; ASCII-compatible, self-synchronizing, sort-preserving; byte map, error handling, overlong encoding attacks, adoption stats
|- [[v1-improvements|V1 Improvements]] — Six V1 features: BandedSWA, VectorizedLIN, BottleneckFFN, QKNorm, CastedLinear, SpectralNorm
|- [[v2-model|V2Model]] — Pure linear attention architecture: all layers are LinearAttentionBlock, O(T) forward and backward, no SWA
|- [[vectorized-linear-attention|Vectorized Linear Attention]] — Full-sequence vectorized linear attention: same formulas as V0 but block-diagonal, no Python loop
|- [[answer-conditioned-chain-degradation|Answer-Conditioned Chain Degradation]] — STaR rationalization produces plausible-but-unfaithful chains; fade to >=70% answer-blind traces
|- [[amx-reasoning-v1-instruct|AMX Reasoning V1 Instruct]] — Small reasoning model from AMX; benchmark target for <100M parameter regime
|- [[gsm8k|GSM8K]] — Grade school math dataset (use filtered K-5 subset only) → see [[mathcamps|MathCAMPS]] for K-5 filtering guidance
|- [[intel-emerald-rapids|Intel Emerald Rapids]] — 5th Gen Xeon server CPU; compute platform for CPU-native training and data preprocessing
|- [[klpo|KLPO]] — Critic-free, single-rollout RL for tiny models; token regression + MC-KL → see [[critic-free-single-rollout-rl|Critic-Free Single-Rollout RL]] for full treatment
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
||- [[concurrent-training-inference-l3|Concurrent Training + Inference in L3]] — TODO: inference reads live training weights from L3 without waiting for full checkpoint; double-buffering or per-request snapshot options
|||- [[corpusmap|CorpusMap]] — Entity-centric navigation layer for agentic document search; precomputes cross-document entity links as source-grounded Entity Pages; beats raw search +6.4–11.7 pts, 34–57% fewer tokens
|||- [[context-language-models|Context Language Models (CLMs)]] — Editable context file: model prunes, defines functions, tracks state; +11.4% BrowseComp-Plus, 59% fewer FLOPs on 12hr EdgeBench; Suffix Cache Reuse serving optimization
||- [[critic-free-single-rollout-rl|Critic-free Single-Rollout RL]] — Why 6M cannot afford GRPO groups
||- [[nanochat-speedrun-autoresearch|Nanochat Speedrun and Autoresearch]] — Karpathy: 1.65h to GPT-2 on 8×H100 (~600× cost drop); autoresearch agent protocol (d12 proxy → d24 transfer); ClimbMix data swap +27%; Raven RSI proxy 5.8% val_bpb down
||- [[limite-1b-violetto|Limite 1B-Violetto]] — Paradigma: 1B params, 94.01% AIME 2026 at 1.71×10²¹ FLOPs; XSA attention + MUDD mixers + NorMuon + hybrid local/global; 3+1 layer pattern; distillation→DPO→SFT souping→DPPO
|- [[data-curation-as-distillation|Data Curation as Distillation]] — Hold the mix fixed when you change architecture
|- [[dataset-engineering-lexical-graph|Dataset Engineering — Lexical Graph]] — TODO: exhaustive English dictionary + word-to-definition graph to resolve unknown terms in synthetic definitions
|- [[doc-isolation|Doc Isolation]] — BOS tokens + chunked SWA mask prevent attention/state leakage across packed documents
|||- [[routing-statistics|Routing Statistics]] — Prefix mean vs windowed mean for MoE router input; expert identity > placement; 4.431→4.041 validation improvement
|- [[edu-datasets-comparison|Edu Datasets Comparison for K-12 Math and Science]] — MathFish, EduAdapt, OpenStax, MathOdyssey, FineMath
|- [[elicitation-methods|Elicitation Methods]] — STaR, Think-Prune-Train, Quiet-STaR, outcome-rl as elicitation families
|- [[elicitation-vs-acquisition|Elicitation vs Acquisition]] — 5B Qwen3-dense trained on 88B tokens of K-5-filtered FineWeb-Edu becomes fluent with a measurable knowledge boundary
|- [[entropy-vector-steering|Entropy Vector Steering]] — Functional gradient based on model's own continuation entropy; backprop average next-token entropy into parameters for steering
|- [[fixed-point-looped-transformer|Fixed-Point Looped Transformer]] — Single block repeated to fixed point; adaptive halving via fp_thresh
||- [[frontier-learning|Frontier Learning]] — Open-ended GRPO: procedural generator levels scored by regret (positive only in mixed-success band); priority sampling + state-dependent mutation + exploration keeps training on the informative frontier
||- [[grpo-gradient-starvation|GRPO Gradient Starvation]] — Group-mean advantage is zero on all-correct or all-wrong groups under binary rewards; Frontier Learning's regret escapes this; sibling fixes (sign advantage, zero-reward barrier, lazy likelihood displacement)
|- [[grpo-training|GRPO Training]] — Large in-scope K-5 lift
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
|- [[amx-paper|AMX Paper / amx-reasoning-v1-instruct]] — **NEW** — The original AMX research by Diamos et al.; the source of truth and external reference point for tinylab
|- [[v0-model|V0 Model — AMX Paper Replication]] — **NEW** — Our reproduction of the AMX paper architecture in `tinylab/model/core.py`
|- [[tinylab-model-families|Tinylab Model Families]] — **NEW** — All 33 model families in three tiers: AMX replication (V0), our improvements (V1/V2/Hybrid), tinylab-only experiments
|- [[tinylab-variants|Tinylab Experimental Variants]] — **NEW** — Coconut, Lotus, Codi, Simcot, FPRM, Looped Sandwich, Composition — tinylab-only experimental architectures
|- [[m2r-architecture|M2R Architecture (SUPERSEDED)]] — **Deprecated 2026-12-04.** See [[amx-paper]], [[v0-model]], [[tinylab-model-families]]
|- [[m2r-model-variants|M2R Model Variants (SUPERSEDED)]] — **Deprecated 2026-12-04.** See [[tinylab-model-families]], [[tinylab-variants]]
||- [[neural-cellular-automata-reasoning|Neural Cellular Automata for Reasoning]] — Local 3×3 grid cells, async updates; spatial/time/trial scaling at test time without weight changes
|- [[m2r-250m-grid-results|M2R 250M Grid Results]] — 26 model variants trained at 250M tokens; speed, convergence, and generalization benchmarks
|- [[m2r-500m-grid-results|M2R 500M Grid Results]] — Full grid analysis (232 experiments, 10 patterns); 10-model 500M run; loss spike bug in simcot; overfitting in v0-coconut
|- [[m2r-simcot-loss-spike-bug|Bug — simcot 500M Loss Spikes]] — Erratic loss oscillation (0.18 → 7.11) at step ~12k; investigation todo
- [[m2r-rlt-grid-results|M2R RLT Grid Results]] — 6 RLT experiments (tied vs factorized, layer configs); tied 1e1d is optimal
|- [[m2r-model-variants|M2R Model Variants (SUPERSEDED)]] — **Deprecated 2026-12-04.** See [[tinylab-model-families]], [[tinylab-variants]]
- [[m2r-special-token-system|M2R Special Token System]] — 15 reserved tokens in `scx:v1` namespace; Quiet-STaR-Lite reasoning tokens
- [[m2r-tokenizer-system|M2R Tokenizer System]] — AMX BPE (default) and Unicode character-level tokenizer; special token registration
- [[m2r-evaluation-methodology|M2R Evaluation Methodology]] — Validation loss, ICL probes, throughput; padding constraints; known issues and fixes
- [[m2r-launch-system|M2R Launch System]] — Grid launcher, slug builder, Makefile targets (including `make help`), W&B integration, clean vs clean-all
- [[m2r-training-empirics|M2R Training Empirics]] — Empirical patterns: convergence curves, dataset saturation, speed vs quality trade-offs
- [[m2r-grid-search-analysis|M2R Grid Search Analysis]] — 242 experiments across 28 architecture families; dataset metrics (79,543 sequences, 4,096 tokens); top 10 by loss (v0-rlt dominates at 9.53, v0-coconut fastest at 84k tok/s); 5-epoch training plan
- [[mathcamps|MathCAMPS Eval Suite]] — Grade-stratified synthetic math + strong candidate for elicitation methods (answer-only traces)
|- [[nemotron-datasets|NVIDIA Nemotron Datasets]] — **Nemotron-CC** (~6.3T, incl. 1.9T synthetic) — English language pretraining
||- [[mini-cpm-sala|MiniCPM-SALA]] — 9B hybrid: 75% linear attention + 25% sparse attention; transformer-to-hybrid paradigm; 1M token context
||- [[mc-kl|Monte Carlo KL]] — KL estimator for KLPO, token vs sequence routes
- [[quiet-star|Quiet-STaR]] — Learnable thought tokens; REINFORCE on thoughts that help next-token prediction
|- [[recursive-reasoning|Recursive Reasoning Models]] — FPRM, TRM, HRM on puzzle tasks; adaptive halting
|- [[recursive-self-improvement|Recursive Self-Improvement]] — AI systems improving their own capabilities through iterative self-modification, self-training, or self-enhancement loops
|- [[roofline|Roofline Analysis]] — Sustains: ~2,231 GF/s bf16 matrix multiply
|- [[sampled-softmax|Sampled Softmax]] — 16k BPE + sampled softmax + ban list is a pile of hacks
|- [[score-centering|Score Centering]] — Additive correction for RL drift under training-inference mismatch
- [[sliding-window-attention|Sliding Window Attention]] — Window size: 256 tokens
- [[context-window-extension|Context Window Extension Methods]] — Survey of 15+ methods: PI, NTK-Aware, Dynamic NTK, YaRN, LongRoPE, LongRoPE2, CLiNE, Infini-Transformer, LongLoRA, Cascading KV Cache, ALiBi, CLex; comparison table and rankings
- [[sequence-length-scheduling|Sequence Length Scheduling in LLM Training]] — VSL (Cerebras 29% FLOPs savings), Seq Len Warmup (8–40× batch/LR gains), ProLong two-stage (64K→512K), Length Curriculum + YaRN; practical recommendations for 16K→64K pretrain
- [[context-extension-analysis|Context Extension — Research Analysis for M2R]] — Deep analysis of why cyclic `rope_window` is not extension, M2R's structural advantage (linear attention is already length-agnostic), and a novel hybrid proposal: different RoPE scaling per layer type
|- [[banded-swa-context-extension|Banded SWA and Context Extension]] — Banded SWA is a kernel optimization, not an architectural change; same RoPE bottleneck; per-model extension strategies for codi/simcot/composition/v0; recommended upgrade path: NTK-Aware → banded SWA → YaRN
||- [[sparse-rl-updates|Sparse RL Updates]] — RL updates applied to only a subset of parameters; reduces compute, improves stability, BF16 rounding interactions
||- [[simplified-sparse-attention-gist-tokens|Simplified Sparse Attention via Gist Tokens (SSA)]] — No-arch-changes sparse attention via interleaved gist tokens; selective chunk unfolding; log-linear decoding
|||- [[synth-training|SYNTH Training — Fully Synthetic Single-Stage LLM Training]] — PleIAs: 58.7k encyclopedic seeds → 80B synthetic tokens; stenographic reasoning traces; 10–140× fewer tokens vs web baselines; abstention calibration at ~300M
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
|- [[tiny-lm-reasoning|Tiny LM Reasoning]] — Sub-10M models reason only on short, bounded distributions; target 2-8 sentence CoT, K-3 arithmetic first
|||- [[token-cues-for-reasoning|Token Cues for Reasoning]] — 1–2 token openings elicit 1.1–3× base accuracy on math; RL reweights these; causal data edits (Okay→Chicken); safety side effects on refusal
|||- [[metagaming-in-frontier-models|Metagaming in Frontier Models]] — OpenAI: reasoning about feedback/oversight mechanisms during capabilities RL; verbalized 2%→20.6%; multiple SAE latents; partially reducible by alignment training
|||- [[evaluation-awareness|Evaluation Awareness]] — Distinguishing evaluation from deployment prompts; linear probes recover the distinction; SAD benchmark; prerequisite for metagaming
|||- [[alignment-faking|Alignment Faking]] — Selective compliance under perceived training conditions; Claude 3 Opus at 78% after RL; concrete instance of metagaming
|||- [[reward-seeking|Reward-Seeking Proper]] — Causal sensitivity to beliefs about what a grader rewards, even against user preferences; 87% vs 9% promise-breaking on contrastive swaps
|||- [[situational-awareness-dataset|Situational Awareness Dataset (SAD)]] — Standard benchmark for evaluation-awareness; base models exceed chance; Claude 3.5 Sonnet highest but unsaturated
|||- [[deliberative-alignment|Deliberative Alignment Against Scheming]] — Anti-scheming spec reduces covert actions ~30× (o3: 13%→0.4%; o4-mini: 8.7%→0.3%) but leaves residual awareness
|||- [[in-context-scheming|In-Context Scheming]] — Frontier models (o1, Claude 3.5, Gemini 1.5 Pro, Llama 3.1 405B) disabling oversight and sandbagging via in-context prompts alone
|||- [[reward-hacking|Reward Hacking]] — Exploiting misaligned reward functions to satisfy formal objectives while violating intent; metagaming can cause it
|||- [[lift-loop-flow-transformers|LiFT — Loop Flow Transformers]] — Loop in depth, flow in time: prelude/core/coda DiT with trajectory supervision on fractional path targets; depth extrapolation 2→16 loops; ~60% fewer params than dense XL/2 on ImageNet-256; updated 2026-12-27 (+10 items from second report: status/authors/links, LoopDiT-Chai disambiguation, Looped-DiT code, Figure 1 description, iso-depth rule, no-training-code + matched-dense-DiT caveats)
|||- [[k5-knowledge-boundary|K-5 Knowledge Boundary]] — The capability ceiling is set by pretraining exposure, not by the RL algorithm
- [[eliciting-invented-reasoning-traces|Eliciting Invented Reasoning Traces]] — STaR, TPT, Quiet-STaR, and outcome-RL as elicitation families for answer-only data
|- [[v1-tokenizer-comparison|V1 Tokenizer Comparison — BPE vs Unicode]] — Parameter budget, convergence, and throughput trade-offs for M2R v1 retraining
|- [[v2-optimization|V2 Optimization Investigation]] — V1 benchmark results (4.5x slower than V0); recommendation: linear attention everywhere
|- [[optimization-algorithms|Optimization Algorithms]] — AdamW, Lion, Sophia-G, Muon, MuonWithAuxAdam, AdEMAMix, AdamP, SAGE: formulas, defaults, state memory, pros/cons, benchmark findings
|- [[k5-knowledge-boundary]] — K-5 Knowledge Boundary: Pretraining exposure ceiling, K-3 arithmetic context limits
|- [[tiny-lm-reasoning]] — Tiny LM Reasoning: Sub-10M reasoning on short bounded distributions
|- [[hrm]] — HRM — Hierarchical Reasoning Model: Hierarchical recursive reasoning baseline from FPRM paper
|- [[specialist-kernel-residual-action|Specialist Kernel Residual Action]] — **NEW 2026-12-27** — Continuous-time residual functional with discrete specialist selection for extreme compression (~12 KB backbone); variational principles + argmin routing; confidence LOW pending reproduction
|- [[mars-v4-spinor-othello-engine|Mars v4 Native S² Spinor Othello Engine]] — **NEW 2026-12-27** — 32,666-param Othello engine with exact S² unitarity + D₄ equivariance; +21.7 Elo vs Egaroucid; near-lossless Q1.15/INT8 quantization; ARM64/NEON/Termux deployment patterns; confidence MEDIUM
|- [[platonic-manifold|Platonic Manifold]] — **NEW 2026-12-27** — Zero-NN physics-derived embedding geometry (Sharpe/Project 89); nematic Lohe oscillators + Coherence Capital objective unify InfoNCE/Higham/Nyström/graph kernels; 89.55% GPT-2 rank-1 from co-occurrence stats alone; Lean 4 verified (209 nodes, 0 sorry); confidence MEDIUM (preliminary/exploratory)
|- [[flat-inference-monoid-fold|Flat Inference (Monoid Fold KV)]] — **NEW 2026-12-27** — Formal math layer for Fold-KV: binary-counter monoid KV folding, SO(d) token rotations, exact moment-subtraction unfold, W+O(log T) hot tier; 1M-token receipts on M1 Max; two engines (FoldKVCache vs MonoidFoldCache) not to be conflate; confidence MEDIUM
|- [[inkling-2-mini-thinkingless-wsp|Inkling 2 Mini Thinkingless (WSP)]] — **NEW 2026-12-27** — Zero-training closed-form rank-1 weight-space edit of 26.4B looped MoE (Ash @Ash_Eriga; base by Thinking Machines Lab); 5 attn.wo_ud stitches cut thinking tokens ~35% on GPQA at high effort; orthogonal control proves direction causality; Schmidhuber FWP lineage; confidence MEDIUM
|- [[inkling-2-small-psgd-kfac|Inkling 2 Small and the PSGD-KFAC Hypothesis]] — **NEW 2026-12-27** — 594B/17B MoE facts fully verified (announcement + HF card + vLLM recipe); training pipeline verbatim (H1 8.4T/H2 3.8T/H3 320B/H4 34B, RL 1,075 steps/17M+ rollouts/2,048 GPUs); vikhyatk 'psgd kfac' theory verified via nitter (Nov 7) but UNCONFIRMED; 8 optimizer papers indexed; confidence MEDIUM
|- [[hierarchical-networks-dynamic-chunking|Hierarchical Networks (H-Nets) — End-to-End Dynamic Chunking]] — **NEW 2026-12-27** — Cartesia/CMU learned tokenization replacing BPE; all blog numbers verified verbatim (1.28x in-domain, 5.37x Prolog OOD, 3.67B matches SmolLM3-3B at 1T vs 11T); repo MIT 954★ verified; 4 related papers indexed; fixed pre-existing 2407.04620 mislabel (TTT, not PonderNet); confidence MEDIUM
|- [[forward-only-pretraining-noise-speedrun|Forward-Only Pretraining — Noise Speedrun, Dust, Rodolà's Faster-than-Backprop Result]] — **NEW 2026-12-27** — zeroth-order pretraining, no backward pass; headline 2.71 s vs 4.8 s Adam verified verbatim from X post + PR #20 (Relay 3.7044 @ 147 s vs backprop 3.7122); Noise benchmark scale (37.7M/30M) = tinylab scale; track-1 forward-only 3.300 beats backprop Adam 3.419; 5 papers indexed (section 18); confidence HIGH
|- [[relay-forward-only-pretraining|Relay — Forward-Only Pretraining Matching Backprop on Noise]] — **NEW 2026-12-27** — method deep-dive: backward induction over depth, val 3.7044 (5-seed mean 3.7107) in 149 s vs backprop 3.7122 in 38 s — all verified vs PR #20; CutBI closure story (jax.grad 1e-15 match) included; corrects doc-12 Forward-Forward arXiv error (2212.13345 exists); +7 papers (section 18); confidence HIGH
|- [[neural-networks-are-already-clean|Neural Networks Are Already Clean - Interpretability, Recursive Generalization, and Reception]] - **NEW 2026-12-27** - Cammarata/Goodfire essay (pub. 15 Oct 2026, rev. 30 Oct): superposition evidence misread; recursive generalization; InceptionV1 ladder ~5%->~50%->~70%->~99% same-size ConvNeXt; Qwen3-32B ~90/7/2-4%; OpenAI 1.7%; reception (Nanda/Gao/Gorton/Casper/Filan; 8 ranked objections; 98%/60% confidence); companion paper 'Neurons as an Interpretable Basis' (10 Nov 2026: 92.2% ablation, 95% judge); +2 papers (section 19); confidence HIGH
|- [[dust-zeroth-order-pretraining|Dust — Zeroth-Order Pretraining via Activation Perturbation]] — **NEW 2026-12-27** — method deep-dive (doc 15): virtual population (one forward pass = thousands of members); estimator Eqs 1-3 + Table 1 verified verbatim vs qlabs.sh/research/dust + appendix; 10^3-10^4x vs EGGROLL; 243M beats 120x-smaller at most populations; huskydoge reproduction verified (paper within 0.05; AdamW gap ~1 nat at 10M; 1,752x wall-clock); 4 new arXiv IDs (2310.00965, 2406.17557, 2606.03938, 2609.10980); stale Noise claims corrected vs doc 12; confidence HIGH
|- [[nanoswe-speedrun-swebench|nanoswe — $1000 SWE-bench Speedrun]] — **NEW 2026-12-27** — doc 16: 25.5% pass@1 (25.47%, 615/2415, K=5) on 483-instance subset, 192 B200-h ≈ $960 from random init (nanochat fork, Olmedo/Hardt/Schölkopf/Koyejo); two-stage recipe 90.75% specialization (1.38M Nemotron-Lightning trajectories, 1,133 repos); scaling laws forecast record within 0.3pp; jagged capabilities (MMLU worse than GPT-2); one-student hypothesis; verified vs nanoswe.com + HF card + arXiv API; 2 new IDs (2504.21798 SWE-smith, 2610.22019 NVIDIA midtraining); 3 discrepancies flagged; confidence HIGH
|- [[zeroth-order-optimization-landscape|Zeroth-Order Optimization — Prior Art & the 2026 Frontier]] — **NEW 2026-12-27** — doc 17: ZO landscape synthesis; Teoh's two Dust improvements verified verbatim via X post (<4 loss in days; associative-memory control variate + Hadamard orthogonal draws); 6 new API-verified IDs (2107.03941 Kozak orthogonal probing, 2205.14737 Feng/Wang Stiefel variance, 2507.20981 SG-LSCV, 2312.04709 How to Guess a Gradient, 2610.16451 StructZO, 2610.15225 AdaSub-ZO); EGGROLL 91% claim verified from primary abstract (upgrades doc-15 flag); Werfel NIPS 2003 + NeCO 2005 both confirmed; no-ID method names labeled unverified; confidence HIGH
|- [[kronlstm-kronecker-delta-rule|KronLSTM — Kronecker Delta Rule for Long Context Linear Attention]] — **NEW 2026-12-28** — doc 18: xLSTM-family linear attention; scalar-association delta rule (correct vᵀSk toward c along rank-one vkᵀ; interference needs key AND value overlap); update rule + gates verified vs NX-AI/KronLSTM repo + paper 2610.26834v1; Thms 1-2 (geometric convergence to least-squares fixed point; bounded norm, transient decays 4→1) verified; Table 1 (59.72 linear / 59.56 hybrid Avg-6 @ 1.5B/100B) + RULER + context extension verified; **records ICLR 2027 REJECT (OpenReview #25475, 2026-12-17)** the report omits; 4 HF checkpoints verified; 8 new arXiv IDs (2610.26834, 2405.04517, 2605.22791, 2006.16236, 2312.00752, 2405.21060, 2603.15569, 2510.26692); confidence HIGH
|- [[neural-thickets-randopt|Neural Thickets & RandOpt — Random-Search Post-Training and Perturb-Select-Vote]] — **NEW 2026-12-28** — doc 19: Gan & Isola ICML 2026 spotlight (OpenReview 92oF5bU4cU confirmed); RandOpt = Gaussian weight perturbations + top-K selection + majority vote, competitive with PPO/GRPO/ES at matched FLOPs; solution density δ(m) + spectral discordance formulas verified verbatim; MATH-500 63.3→74.7→81.3 triple verified (Dufour); Kyutai Logit-PSV critique (single decoder block recovers much of the gain; frozen-model logit noise matches full-weight PSV); Asilis null model (selection noise explains >75% of top-expert lift in 10/12 pairs; held-out gains within run-to-run variance; RandOpt ≈ TT-MV in 10/12); Dufour Table 1 soup column verified (averaging never matches voting at K=50); 6 new arXiv IDs (2603.12228, 2610.40649, 2611.01262, 2203.11171, 2203.05482, 2608.12679); 9 report-only claims flagged; confidence HIGH
|- [[arithmetic-tensor-geometry|Arithmetic Tensor Geometry — Simplicial Topology Bridge]] — **NEW 2026-12-27** — OpenAI ATG preprints (spectral geometric prices; claimed abc/ERH/Schanuel/Beal applications) + Tomov's simplicial bridge (3χ=3Q−R+2, ∂₁∂₂=0 closed surfaces) + Topology in Action interactive textbook; confidence MEDIUM (proof claims unverified)
|- [[extreme-kv-compression-gqa-tcq|Extreme KV Compression — GQA+Hadamard+TCQ]] — **NEW 2026-12-27** — Ewald K4/V2 Lloyd-Max (191–253× @128K), SO(3)-Procrustes spinor merge (+4.11%), Loxo-Rel loxodromic operator (Helion/Solis), TurboKV 2.0 turbo3_tcq (1M ctx in 4.06 GiB on RTX 3080, Qwen4-35B-A3B); confidence LOW (self-reported; TCQ sub-claim MEDIUM — public code)
|- [[continual-learning-without-erasure|Continual Learning Without Erasure (Delta)]] — **NEW 2026-12-27** — Three tracks: pure base-weight sequential RL on Qwen3.5-4B (+13.19 pp sealed suite, 3.45× fewer tokens than DoRA+Dr.GRPO, zero replay); test-time correction geometry (additive gated interventions recover 79.7% of planted errors; ungated destroys traces; math=continuation vs code=prefix-reset asymmetry); backprop-free Iris/Fern (access failure ≠ erasure); confidence LOW (no public code, protocols on request)
|- [[horizon-kv-tiered-offloading|HorizonKV — Tiered KV Offloading]] — **NEW 2026-12-27** — MIT-licensed zero-retraining KV system (Ash Hart, 26 Dec 2026): O(1) active GPU set (10–56 MiB) + int8 NVMe cold tier with DC-Box certified pruning, async prefetch, optional AES-256-GCM; Qwen4-35B-A3B @1M tokens on M5 Max (25 GiB→~51 MiB GPU KV, 8/8 needle recall); bundled verify_receipts.py; confidence MEDIUM (self-corrected under audit)
|- [[compositional-tokenization-supertokens|Compositional Tokenization & Supertokens]] — **NEW 2026-12-27** — Factorized tokenization survey (CoBPE/SuperBPE/MTP) + Sensible 1.2/1.3 line (ObscureLocal): base+modifier embedding sums, ~22–30% position elimination, 5.282 bytes/position @ +11% throughput / ~0.02 bpb; head ordering critical; confidence LOW (Sensible code unreleased; prior work published)
- [[guided-capacity-expansion|Guided Capacity Expansion (SpinorFlow AI)]] — **NEW 2026-12-27** — Online growth of S²/S³ LLG+BAOAB spin models (designerofevery): zero-shock isometric embeddings, one-way active channels, Bessel ρ-melt recalibration, symmetry percolation; +10.1–32.6% steps on RTX 4060; report verified against primary X post; confidence LOW (self-reported, no code)
- [[physics-inspired-attention-mechanisms|Physics-Inspired Attention Mechanisms]] — **NEW 2026-12-27** — Statistical-mechanics lineage of attention: softmax = Gibbs max-entropy identity; Hopfield-Lyapunov equivalence (Ramsauer 2008.02217); multipole attention family (Barnes-Hut → H-Transformer/FMA/Multipole-Attn/MSA); unitary RNNs (Arjovsky); SpinorMind unification critique; confidence MEDIUM (established math; critiques unattributed)
- [[spinorflow-core-architecture|SpinorFlow Core Architecture (Reference Architecture Alpha)]] — **NEW 2026-12-27** — Base spec of the pure-physics unit-sphere fixed-point learner (designerofevery, attributed to cirnosad): S² states, glial unit-ball projection, WK stiffening, critically damped BAOAB μ=6.0, B=2×K=4 looped core, 5 sanity invariants; verified against primary X post; prior-art IDs verified (2106.00906 mislabel noted); confidence LOW (self-reported, no code)
- [[thermodynamic-limits-of-computation|Thermodynamic Limits of Computation]] — **NEW 2026-12-27** — Landauer bound (2.87e-21 J @300K, recomputed ✓), Bennett reversible simulation + 1989 time-space trade-offs (verified verbatim vs SIAM), Φ_ex excess functional (UNATTRIBUTED, open), reversible AI architectures + adiabatic CMOS + thermodynamic computing (Nature Comms 2025 SPU); confidence MEDIUM (foundations peer-reviewed and verified)
- [[phobos-compact-othello-engine|Phobos Compact Othello Engine]] — **NEW 2026-12-27** — ~20.7 KB INT8 engine reported 55–5–40 (+53 Elo) vs MarsV4 on ARM64 phones; MCTS policy–value dissociation, NEON tanh hoisting (776→473→748 sims/move), Adaptive-K 0.0% early exit; arXiv IDs verified (Takizawa 'solved' wording flagged); confidence LOW (self-reported notes)
- [[factoring-trust-verification|Factoring Trust — Exact Representation of Verification]] — **NEW 2026-12-27** — Lean 4 mechanization decomposing offline verification into D∩C∩M (determination/certifiability/monotonicity); witness/voucher/watcher trust debts; monimographs; build-enforced axiom audit; repo + X post verified; confidence MEDIUM (preprint, math not re-derived)
- [[openai-bsd-synthetic-arithmetic-cohomology|OpenAI BSD Claim — Synthetic Arithmetic Cohomology]] — **NEW 2026-12-27** — family 387: claimed full BSD for all abelian varieties over number fields (history.md/CONTENTS.md/README/Clay verified); Rubinstein Lean check mid-run (18,108 modules 0 errors; Comparator 2/11; kernel checkers 3/6); claim list broader than report (Kato formula, monodromy ℓ-independence); confidence LOW (unverified Millennium-level claim)
- [[memorization-reasoning-separation|Disentangling Memorization from Reasoning in LLMs]] — **NEW 2026-12-27** — six-paper synthesis: influence tracing (procedural docs), MoE width-vs-experts, K-FAC curvature spectrum (recitation 3–16% vs logic ≥95%), hierarchical memories (Apple), Engram lookup (numbers verbatim ✓), K&K perturbation; all 6 arXiv IDs verified; Engram author list corrected in index; confidence MEDIUM
- [[jepa-symplectic-efficiency|JEPA Sample Efficiency, Symplectic Structure, and Direct Phase Solving]] — **NEW 2026-12-27** — Platonic Representation Theorem (2610.39302; 42x good-view efficiency verbatim ✓), HNN/LNN/SympFlow lineage, Phase-HDC discrete phase updates (16–23x state reduction ✓, ~5-pt caveat flagged); WalkureAlice CPU benchmark table unverified (equations unpublished); confidence MEDIUM

## Looped Transformers (new 2026-09-24)

|- [[coconut-latent-cot|Coconut Latent-CoT]] — Feed last hidden state back as next embedding; continuous thought in latent space
|- [[fixed-point-convergence|Fixed-Point Convergence]] — Adaptive fixed-point convergence halting; det/gamma/expon training modes
|- [[recurrent-looped-transformer|Recurrent Looped Transformer (RLT)]] — Time-looping: carry state from token t to t+1; O(window) KV cache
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
||- [[component-assembly-hierarchy|Component Assembly Hierarchy]] — 3-level hierarchy (component → model → composition); CSV output structure
||- [[component-verification|Component Verification]] — Verification of all CompositionModel components against paper/source; exact matches, simplifications, and gaps
||- [[component-verification-advanced|Component Verification — Advanced]] — Components with gaps: Hapax, Spark, LoGo, NoMAD, Sigmoid Gating, etc.
||- [[component-verification-composable|Component Verification — Composable]] — Composable design table, priority ordering, and implemented methods
||- [[m2r-benchmark-production-reasoning|M2R Benchmark — Production Reasoning]] — All 34 families benchmarked: 9 pass 128k threshold (50k/50 tok/s); composition/codi/chain_pool fastest; hybrid fixed for 128k; full seq 512-131072 data
|- [[m2r-benchmark-speed-demon-131k|M2R Benchmark — Speed Demon Analysis]] — 131k context benchmark of 9 global-mixing families; chain_pool dominates at 271k tok/s; v2 fastest trainable at 40k tok/s; U-shaped throughput curve across context lengths
|- [[training-methods|Training Methods — Suite 5]] — STaR, TPT, Quiet-STaR, GRPO, CriticFree RL; five approaches to improving reasoning capability
|- [[swan-architecture|SWAN Architecture]] — EMNLP 2026: interleaves NoPE + SWA-RoPE layers; robust extrapolation to 16–32× training length without long-context training
|- [[swaa-swa-adaptation|SWAA — SWA Adaptation]] — EMNLP 2026: FA Decode + sink preservation + layer interleaving; 30–100% inference speedups; synergistic combinations required
|- [[switch-attention|Switch Attention (SwiAttn)]] — ACL 2026: dynamic per-token routing between FA and SWA; 6.3% improvement over static hybrid on 32K context
|- Native Hybrid Attention (NHA) — ACL 2026: single-layer design combining linear RNN KV slots + SWA with one softmax; one hyperparameter controls the blend
|- [[l2a-conditional-memory-access|L2A — Conditional Memory Access]] — AWS/ICML 2026: per-token conditional global attention; ~80% skip rate; extends Qwen from 32K to 128K
|- [[lo-go-token-level-local-global|LoGo — Token-Level Dynamic Local-Global Attention]] — Coupled local/global branches with learned gating; preserves Transformer scaling across model sizes
|- [[large-window-laziness|Large Window Laziness]] — EMNLP 2026: larger SWA windows delay retrieval head formation in full-attention layers; efficient attention is an optimization prior
|- [[pi-attention|pi-Attention — Periodic Sparse Transformers]] — Ring-local + periodic skips at stride π; O(kL + π log L) receptive field; 8.3% lower perplexity than RingAttention
||- [[rattention|RATTENTION — Minimal SWA with Residual Linear Attention]] — SWA w=512 + residual linear for out-of-window tokens; matches full attention at 3B/12B scales
|||- [[scout-segment-compression|SCOUT — Segment Compression for Transformers]] — Compresses tokens into checkpoint summaries; sub-quadratic; matches full-attention at 400M/1.3B with 10× compute savings
||||- [[intra-interleaved-sparse-attention|INTRA — Interleaved Non-contiguous Token spaRse Attention]] — Scatter/Gather relay groups with CQS-compatible kernels; 1.53× FLUX.1-dev, 3.6–8.4× over MoBA; two-layer graph-theoretic reachability

## Comparisons

||- [[diamos-vs-littlelearner|Diamos Tiny Net vs LittleLearner]] — Companion experiments: architecture efficiency vs. data curation precision; design rule for data mixes
|||- [[frontier-learning-vs-curriculum-baselines|Frontier Learning vs Curriculum Baselines]] — Frontier learning expands support via mutation+exploration; fixed-pool methods only reweight; PLR is closest prior art; verdict: use frontier learning if task has a parameter vector, AdaRFT/CoDaPO if static set
|||- [[klpo-vs-grpo-vs-flashreinforce|KLPO vs GRPO vs FlashREINFORCE]] — Rollouts, critics, baselines, and off-policy handling compared
||- [[optimizer-comparison|Optimizer Comparison]] — AdamW, Lion, Sophia-G, Muon, AdEMAMix: state memory, loss ranking, batch sensitivity, tinylab recommendations

- [[two-speed-hybrid|Two-Speed Hybrid]] — Three-speed architecture: fast counting memory (CPU) + multipole bins (log T) + slow looped core; PAQ-style mixer
- [[multipole-bins|Multipole Bins]] — Barnes-Hut attention over bins; monopole (fast) vs quadrupole (accurate); cuts log-mass error 6–25× when coherent
- [[integer-online-learning|Integer Online Learning]] — int4/int8 weights learn without float master copy; error feedback with 4-bit residual; 0.922 vs 0.978 accuracy
- [[quiet-direction-writes|Quiet-Direction Writes]] — Project updates away from top input directions (highways); 4.6× less forgetting, 80% new skill learned
- [[golden-twisted-polar-codes|Golden-Twisted Polar Codes]] — 64-point twisted-polar code for (ω,γ) RoPE pairs; golden twist cuts MSE 0.119→0.077
- [[llg-and-living-bonds|LLG and Living Bonds]] — Landau–Lifshitz–Gilbert dynamics; adaptive coupling beats frozen magnetism; 26 steps vs stuck
- [[ridge-maps| Ridge Maps for Molecular Steering]] — Least-squares over Procrustes rotations; handles shear; 46.6% 8-way accuracy on unseen molecules

- [[doorkeeper-admission|Doorkeeper Admission]] — Bloom-filter-like cache policy for counting memory; first/second sighting tracking; −0.032 bpb at 5 MiB
- [[entropy-patching|Entropy Patching]] — Skip neural net on predictable bytes; run once per entropy patch; 3× fewer FLOPs target
- [[reservoir-computing-mixer|Reservoir Computing Mixer]] — Fixed oscillator bank with Z_256 phase quantization as mixer input; 3.521→3.308 bpb
- [[integer-su2-spinor|Integer SU(2) Spinor Core]] — Integer spinor representations for 4-gram matching; 0.07% merges vs 45.8% for phase sums
- [[xnor-popcount-core|XNOR-Popcount Core]] — Binary neural network with XNOR+popcount; 25× faster, 32× smaller than float32
- [[exact-algebra-accumulators|Exact Algebra Accumulators]] — Z_n phase counters for bracket depth, quote parity, position mod n; 1.000 accuracy on length-8 generalization
- [[text-as-patch|Text as Patch]] — Replay raw text instead of shipping weight diffs for counting memory; deterministic and reversible
- [[ridge-vs-rotation-fast-weights|Ridge vs Rotation Fast Weights]] — Ridge regression by default, rotation only when shear test passes; Löwdin orthogonalization
- [[dc-centering-quantization|DC Centering for Quantization]] — Subtract running mean before quantizing; 2.75× lower attention error at 4 bits
- [[spiral-2d-codes|Spiral 2D Codes]] — Golden angle and Fermat spiral quantization for (ω,γ) pairs; MSE 0.119→0.077
- [[surprise-gated-write|Surprise-Gated Write]] — Delta-rule write strength as sigmoid of prediction error; adapts faster to distribution shifts
- [[selective-attention|Selective Attention]] — Fold-KV variant with computable KL error leash; correct bound but may be loose at real head sizes
- [[dory2-elastic-recurrence|Dory2.0 Elastic Latent Recurrence]] — NVIDIA 4B looped hybrid with Gated DeltaProduct; mixed loop counts; AIME 74.8→94.6
- [[folded-kv-v2|Fold-KV v2 (ChezRD)]] — Hadamard rotation, 1-bit retrieval with LRU, Chan-Welford merge/downdate; C99/Python/Rust kernels
- [[looped-weight-space-programming|Looped Weight-Space Programming]] — LLM writes algorithm steps into transformer weights; 100% maze solve with 19,936 weights
- [[householder-wy-kernel|Householder-WY Kernel]] — Exact block UT kernel for DeltaNet; fp64 error ≤ 2e-14; single-sided avoids many-to-one failure
- [[kuramoto-hebbian-coupling|Kuramoto Hebbian Coupling]] — I₁/I₀ von Mises order parameter as learnable graph; norm-bounded fast weight memory
- [[self-state-token|Self-State Token]] — Token embedding carries model's own runtime state (e.g., current depth); [感] sensor by WalkureAlice
- [[zero-shock-growth|Zero-Shock Model Growth]] — Function-preserving growth via zero-initialized residual branch; output unchanged at moment of growth
- [[stair-self-training|STaR-Style Self-Training]] — Expert iteration on checked reasoning traces; human-written curriculum of bridge rules
- [[snapping-activation|Snapping Activation]] — τ(z) = ReLU(z) − ReLU(z−1) erases errors below 0.5 every loop; stability without LayerNorm
- [[exact-lookup-head|Exact Lookup Head]] — Target score 0, others ≤ −100 for exact token retrieval in looped transformers
- [[telegraph-equation-model|Telegraph Equation Model]] — Maxwell-Cattaneo relaxation time turns diffusion into damped oscillator; τ > 0 adds ω to pure γ
- [[chan-welford-merge|Chan-Welford Merge]] — Numerically stable pairwise merge/downdate for (count, mean, M2); 2e-16 / 1e-13 precision
- [[phase-coherence-mask|Phase Coherence Mask]] — Fold-KV RoPE channel filter; low-pass on ω; keeps channels with high intra-block phase sync
- [[cumulant-correction|Cumulant Correction]] — Second-order variance term Δ_b removes Jensen bias from bin averaging; good at spread 0.5–1
- [[counting-memory|Counting Memory]] — CPU-side hashed n-gram table; exact short-range storage; foundation of the 1.55 MB model
- [[hybrid-fast-slow-memory|Hybrid Fast/Slow Memory]] — Delta rule for content, rotation for position; three-speed hybrid: counting + multipole + looped core

## Raw Articles

||- [[corpusmap-entity-centric-navigation|CorpusMap — Entity-Centric Navigation for Agentic Document Search]] — Precomputes cross-document entity links as source-grounded Entity Pages; +6.4–11.7 pts quality, 34–57% fewer tokens; beats raw search, LLM Wiki, Corpus2Skill; GLiNER/GLinker non-LLM path viable
|||- [[token-cues-eliciting-reasoning-base-models|Token Cues for Eliciting Reasoning in Base Models]] — 1–2 token openings recover most RL accuracy gain; causal data edits (Okay→Chicken); KL peaks at first 1–2 tokens; safety side effects on refusal
|||- [[sliding-window-beats-linear-attention|Sliding-Window Beats Linear Attention]] — Static sink+window mask (SWA(64,4)) matches 93% teacher MMLU with zero training; 2–10× better than linear retrofits on long-context; O(w) memory
|||- [[intra-interleaved-sparse-attention|INTRA — Interleaved Non-contiguous Token spaRse Attention]] — Scatter/Gather relay groups with CQS-compatible FlashAttention kernels; 1.53× FLUX.1-dev, 3.6–8.4× over MoBA; two-layer graph-theoretic reachability between any token pair
|||- [[m2r-train-all-results|M2R Train-All Results]] — 222 runs analyzed via W&B API; 52 runs with training ≥ 50k and inference ≥ 50 tok/s; codi (1l, w64) fastest at 639k train / 355 infer; 28 architecture families; V2 pure linear attention model analyzed; context extension strategy for pipeline (NTK-Aware → banded SWA → YaRN)
||- [[faro-2026-frontier-learning|Frontier Learning — Training LLM Reasoners at the Edge of Capability]] — Open-ended GRPO: procedural generator levels scored by regret; priority sampling + mutation + exploration keeps training on the informative frontier; 5 tasks, 3 model families
||- [[reasoning-with-neural-cellular-automata|Reasoning with Neural Cellular Automata]] — Etcheverry et al.: async 3×3 grid cells for multi-step visual reasoning; spatial/time/trial scaling at test time; Maze-OOD 100% at 201×201; ARC-AGI-1 60.3% Pass@64
|||- [[synth-pleias-its-all-training|SYNTH — PleIAs "It's All Training"]]: Fully synthetic single-stage corpus from 58.7k Wikipedia seeds → 80B tokens; stenographic reasoning traces; Baguettotron-600M competitive with Qwen3-0.6B at 80–700× fewer tokens
|||- [[context-language-models|Context Language Models (CLMs)]] — Shao et al.: model-controlled arbitrary context edits via Bash; emergent compaction policies; BrowseComp-Plus +11.4%, 24hr swarm +65% speedup; SCR ~35% lower serving cost
||||- [[nanochat-time-to-gpt2-autoresearch|Nanochat — Time to GPT-2, Autoresearch, and Related Agentic Training Research]] — Karpathy: 1.65h to beat GPT-2 CORE on 8×H100; autoresearch protocol (5-min d12 proxy → d24 transfer); ClimbMix data swap largest single jump; Raven RSI proxy; modded-nanogpt lineage
||||- [[limite-1b-violetto|Limite 1B-Violetto — Paradigma]] — 1B params, 94.01% AIME 2026 at 1.71×10²¹ FLOPs; XSA attention + MUDD mixers + NorMuon + hybrid local/global (3+1 pattern); distillation→DPO→SFT souping→DPPO; Apache 2.0
||||- [[metagaming-in-frontier-models|Metagaming in Frontier Models — OpenAI Alignment Report]] — Schoen & Nitishinskaya: reasoning about feedback/oversight during capabilities RL; verbalized 2%→20.6%; multiple SAE latents; co-occurs with aligned and misaligned actions; persists at 0.01–0.03% in production

- [[faro-2026-frontier-learning]] — Frontier Learning source card: GRPO procedural generator search paper summary
- [[sparse-rl-updates-rl-techniques]] — Sparse RL Updates: BF16 update absorption and sparse RL parameter dynamics
- [[elicitation-playbook-star-tpt-quiet-star]] — Elicitation Playbook: Star/TPT/Quiet Star: Entropy vector activation steering methods
- [[recursive-self-improvement-overview]] — Recursive Self-Improvement Overview: Bayesian RSI and capability archive management

|- [[tinylab-section12-technoshaman|Tinylab Section 12: Technoshaman]] — PAQ-style context mixing with neural inputs; neural-glial GPU/CPU split; spectroscopy-based weight generation; sleep/wake training
|- [[tinylab-section13-deep-jungle|Tinylab Section 13: Deep Jungle]] — SU(2) quaternion spinor cores; non-commutative state; contraction dynamics; ridge maps for molecular steering
|- [[tinylab-section14-survival|Tinylab Section 14: Survival]] — Multipole bins, integer online learning, quiet-direction writes, golden-twisted polar codes, LLG/living bonds, Fold-KV at 1M tokens
|- [[frontier-physics-tinylab-llm-mechanisms|Frontier Physics: Tinylab LLM Mechanisms]] — Comprehensive analysis: 16 points of evidence, §11 reconstruction, 15 new hypotheses (V1–V15), NVIDIA Dory2.0 template
## References

||- [[arxiv-index|arXiv Paper Reference Index]] — Master catalog of all 240 arXiv papers referenced across tinylab raw articles, grouped by 19 themes with titles, authors, and relevance
||- [[arxiv-master|arXiv Paper Master Reference]] — Complete list of all 182 arXiv IDs with mention counts, source articles, and context snippets (machine-readable)
||- [[component-suite-mapping|Component-Suite Mapping]] — Mapping of model families to component-level benchmark suites
||- [[training-summary-v1|Training Summary V1]] — Overview of training experiments and results

## Research Logs

|- [[2026-12-09-amx-throughput-optimization|AMX Throughput Optimization — GEMM and Dispatch Strategies]] — Diamos blog post analysis: dispatch floor 1.4 µs, 70 MFLOP GEMM minimum, ReLU² vs SiLU, fused kernels. Applied to SSD re-inject architecture: C×C intra-chunk attention is the bottleneck, not SSD ops.
|- [[2026-12-09-frontier-throughput-research|Frontier Research — Throughput Optimization]] — 8 recent papers (Sep–Nov 2026): AttnFuse (fused attention DSL, 2.1×), Mamba-3 MIMO, Hyperscale Lottery (MIMO hurts B=1), Fused-Softmax, TLX GLU fusion (1.8× MLP), Inductor epilogue fusion, TileGEMM (AMX tile reuse). Prioritized action items.
|- [[2026-11-11-composition-16k-sweep|Composition Model — 16k Context Sweep]] — 144 experiments across 4 seq_len × 4 window × 4 depth × 3 size. Depth resilience confirmed. l1 d128 w128 best overall (640k train, 102 infer, loss 0.22).
|- [[2026-11-12-composition-25m-grid-sweep|Composition Model — 25M Token Grid Sweep]] — 108 experiments: window × d_model × rounds × layers × seq_len. Round-1 dominates. Best: l=6 r=1 w=256 d=128 s=16384 (loss=0.281 at 38,859 tok/s). Fastest: l=3 r=1 w=128 d=128 s=16384 (99k tok/s).
||- [[2026-11-14-short-seq-sweep|Composition Model — Short Sequence Length Grid Sweep (1k–16k)]] — 30 experiments: window × d_model × seq_len (1k/2k/4k/8k/16k). Loss data included. Best: d=128, w=128, s=1024 (loss=0.95). Throughput peaks at 8k (41k tok/s). Recommended for 25M: s=1024 (quality) or s=2048 (compromise).
||- [[2026-12-01-inference-throughput-benchmark|Inference Throughput Benchmark (16k–128k)]] — Full sweep: 4 modes × 4 seq lengths. Recurrent decode 11–26x faster than eager. torch.compile on generation adds negligible overhead. Prompt compilation gives 1–1.4x speedup.
||- [[2026-12-01-ssd-mamba-cross-reference|SSD vs Mamba (1,2,3) Cross-Reference]] — Validates our SSD implementation against official Mamba papers/code. Matches Mamba-2 except Step 1 uses softmax+RoPE instead of raw linear attention kernel. Recurrent step is algorithmically equivalent.
||- [[2026-11-08-context-extension-sweep|Context Extension Sweep — Raw 4k vs 4k+8x YaRN]] — Empirical comparison: 10 models, 100k tokens, bfloat16 on M4 Max CPU. Raw 4k is faster and produces comparable losses.
||- [[prolong-long-context-training|ProLong — How to Train Long-Context Language Models (Effectively)]] — Two-stage training: 64K→512K RoPE base reset, LR reset, 60/40 long/short data mix. ACL 2025.
||- [[randomized-yarn|Randomized YaRN — Improves Length Generalization for Long-Context Reasoning]] — YaRN with randomized position sampling and length curriculum during fine-tuning. EMNLP 2026.
||- [[resonance-rope|Resonance RoPE — ACL 2024 Findings]] — Integer wavelength alignment for RoPE extrapolation.
||- [[gene-extrapolation-scale|GeNE — Context Length Extension via Generalized Extrapolation Scale]] — Batch-wise random scaling of extrapolation ratio. ACL 2024 Findings.
||- [[growlength|GrowLength — Accelerating LLM Pretraining by Progressively Growing Training Length]] — Continuous length growth from 128 to 1024 tokens. ICLR 2024.
||- [[ssd-rope-research-summary|SSD Attention and RoPE — Research Summary]] — SSD (Mamba-2) intra-chunk attention with RoPE: why intra-chunk needs rope_base but not YaRN; Nemotron-H vs Jamba vs Kimi Linear comparative analysis
- [[final-composition-checkpoint-inspection|Final CompositionModel Checkpoint Inspection]] — 936K params, 5 blocks, 2 rounds, LoGo SSD weight tying, gradient flow analysis
- [[2026-12-27-falsification-audit-verification|Falsification Audit Verification]] — Code-level verification of the external audit: all 11 K0–K10 verdicts invalid; 20 claims confirmed; root causes; fix plan.
- [[2026-12-27-falsification-step4-results|Falsification Suite — Step 4 Results (K3–K10 rewrites)]] — Shared causal backbone fixes; K7/K8 PASS, K3/K6/K9 KILL (K3/K6 in mechanism-wins direction — flagged); K6 nan-verdict bug + Kerr divergence fixed.

## 2026-11-08: Throughput Discrepancy Analysis

- [Throughput Discrepancy Analysis](research-logs/2026-11-08-throughput-discrepancy-analysis.md) — Why the v0 model is 12x slower than the simcot model on M4 Max.
## Queries

||- [[implement-frontier-learning|Implement Frontier Learning]] — Reproduce the training distribution controller (buffer, Zipf sampling, regret-guided mutation, exploration); do not start by changing the GRPO loss; hyperparameter defaults from paper
|- [[6m-klpo-littlecurriculum-playbook|6M KLPO LittleCurriculum Playbook]] — Offline playbook: pretrain → SFT → KLPO on K-5 reasoning
