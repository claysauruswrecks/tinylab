# Wiki Index

> Content catalog. Every wiki page listed under its type with a one-line summary.
> Last updated: 2026-09-23 | Total pages: 56

## Entities
<!-- Alphabetical within section -->

- [[amx-reasoning-v1-instruct|amx-reasoning-v1-instruct]] — **Repo:** [[gdiamos/amx-reasoning-v1-instruct]] on Hugging Face (Apache-2.0)
- [[elicitation-playbook|Elicitation Playbook]] — Staged 4-step protocol (STaR → TPT → GRPO → Quiet-STaR) for eliciting reasoning from answer-only MathCAMPS data
- [[fprm|FPRM — Fixed-Point Reasoning Model]] — Non-hierarchical looped Transformer; adaptive halting via fixed-point convergence (Movahedi et al., 2026)
- [[greg-diamos|Gregory Diamos]] — CUDA / SM architect at **NVIDIA**, worked on SIMT independent thread scheduling on Volta architecture
- [[greg-tiny-moe-reasoning|greg/tiny-moe-reasoning]] — [[amx-reasoning-v1-instruct]] — trained model using this code
- [[intel-emerald-rapids|Intel Emerald Rapids (5th Gen Xeon)]] — 64 cores (Platinum 8592 example)
- [[klpo|KLPO]] — Critic-free, single-rollout RL for tiny models; token regression + MC-KL
- [[klpo-littlecurriculum-6m-reasoning|KLPO on LittleCurriculum for 6M]] — Implementable 4-week recipe for 6M reasoning with KLPO
- [[littlelearner-project|LittleLearner Project]] — **Paper:** arXiv:2608.13545
- [[mathodyssey|MathOdyssey]] — Small, high-quality held-out evaluation dataset; 387 expert problems with detailed solutions
- [[special-token-design|Special Token Design]] — Collision-resistant naming, atomic vs. string tokens, the `<|scx:v1:...|>` protocol
- [[talkie-1930|Talkie-1930]] — **No** digital computers, Python, or post-1930 events in pretrain — contamination-free vs modern benchmarks

## Concepts

- [[bpe-adversarial-vulnerabilities|BPE Adversarial Vulnerabilities]] — BPE tokenization creates mismatches between human input, guardrail tokenization, and model embeddings; exploitable via character-level perturbations
- [[answer-conditioned-chain-degradation|Answer-Conditioned Chain Degradation]] — STaR rationalization produces plausible-but-unfaithful chains; fade to >=70% answer-blind traces
- [[block-routed-moe|Block-Routed Mixture of Experts]] — **Block routing:** one routing decision per block (e.g., 1024 tokens)
- [[bounded-pretraining|Bounded Pretraining]] — **Validation:** filter quality must be checked against independent grade-labeled corpora
- [[cosmos-moe|CoSMoEs]] — 200M / 1.4B active parameters
- [[cpu-native-training|CPU-Native Training]] — Train: **6,616 tok/s** on one Emerald Rapids AMX core
- [[critic-free-single-rollout-rl|Critic-free Single-Rollout RL]] — Why 6M cannot afford GRPO groups
- [[data-curation-as-distillation|Data Curation as Distillation]] — Hold the mix fixed when you change architecture
- [[doc-isolation|Doc Isolation]] — Training window packs many documents
- [[edu-datasets-comparison|Edu Datasets Comparison for K-12 Math and Science]] — MathFish, EduAdapt, OpenStax, MathOdyssey, FineMath
- [[elicitation-methods|Elicitation Methods]] — STaR, Think-Prune-Train, Quiet-STaR, outcome-RL as elicitation families
- [[elicitation-vs-acquisition|Elicitation vs Acquisition]] — 5B Qwen3-dense trained on 88B tokens of K-5-filtered FineWeb-Edu becomes fluent with a measurable knowledge boundary
- [[fixed-point-looped-transformer|Fixed-Point Looped Transformer]] — Single block repeated to fixed point; adaptive halving via fp_thresh
- [[grpo-training|GRPO Training]] — Large in-scope K-5 lift
- [[hrm|HRM — Hierarchical Reasoning Model]] — Hierarchical baseline; compares against non-hierarchical FPRM
- [[in-context-learning|In-Context Learning (ICL)]] — Zero-shot ~34.0% in-scope
- [[induction-heads|Induction Heads / In-Context Learning]] — Olsson et al., Anthropic: induction heads and ICL circuits
- [[kaplan-hoffmann-scaling|Kaplan / Hoffmann Scaling Laws]] — Kaplan/Hoffmann: optimize for train-optimal loss (Chinchilla-optimal compute allocation)
- [[l2-resident|L2-Cache-Resident Inference]] — Plain bf16 weights at these sizes (15 MB bf16 for entire model) are easily cache-resident
- [[l3-cache-optimization|L3-Cache Optimization for CPU Training]] — Activation checkpointing, mixed precision, d_ff reduction, RoPE looping to reduce memory pressure during training
- [[linear-attention|Linear Attention]] — Log-decay linear attention
- [[liquid-ai|Liquid AI / Liquid Neural Nets]] — [[cpu-native-training]] — the methodology
- [[likely-path-worked-math-then-tpt|Likely Path — Natural Worked Math Then TPT]] — Phase A (FineMath-4+) → Phase B (MathCAMPS TPT)
- [[littlecurriculum|LittleCurriculum Filter]] — **HF:** https://huggingface.co/datasets/littlelearner/LittleCurriculum — 88B tokens, 5-stage precision-first K-5 filter
- [[m2r-architecture|M2R Architecture]] — 6 layers: `[lin, swa, swa, lin, swa, lin]`
- [[mathcamps|MathCAMPS Eval Suite]] — Grade-stratified synthetic math + strong candidate for elicitation methods (answer-only traces)
- [[nemotron-datasets|NVIDIA Nemotron Datasets]] — **Nemotron-CC** (~6.3T, incl. 1.9T synthetic) — English language pretraining
- [[mc-kl|Monte Carlo KL]] — KL estimator for KLPO, token vs sequence routes
- [[quiet-star|Quiet-STaR]] — Learnable thought tokens; REINFORCE on thoughts that help next-token prediction
- [[recursive-reasoning|Recursive Reasoning Models]] — FPRM, TRM, HRM on puzzle tasks; adaptive halting
- [[roofline|Roofline Analysis]] — Sustains: ~2,231 GF/s bf16 matrix multiply
- [[sampled-softmax|Sampled Softmax]] — 16k BPE + sampled softmax + ban list is a pile of hacks
- [[score-centering|Score Centering]] — Additive correction for RL drift under training-inference mismatch
- [[sliding-window-attention|Sliding Window Attention]] — Window size: 256 tokens
- [[special-token-categories|Special Token Categories for Reasoning]] — High-value token types: reasoning boundary, verification, tool calls, planning, uncertainty
- [[structure-over-scale|Structure Over Scale]] — Same "CPU is the cluster" bet
- [[training-inference-mismatch|Training-Inference Mismatch (TIM)]] — Why RL is sensitive to trainer/sampler differences; drift is the cause
- [[think-prune-train|Think–Prune–Train]] — TPT loop: sample, prune by gold match, SFT; no RL required
- [[tiny-models-emergence|Tiny Models — Emergence of Reasoning]] — Do not compare to GPT-2-small trained on WebText and call it a contradiction
- [[token-primitives|Token Primitives and Atomicity]] — String delimiter vs. atomic tokenizer token; `skip_special_tokens` pitfalls
- [[trm|TRM — Tiny Recursive Model]] — Hierarchical baseline with multi-layer, singlez, and hier6 variants
- [[vocab-surgery|Vocab Surgery]] — 16,384 BPE vocabulary

## Comparisons

- [[diamos-vs-littlelearner|Diamos Tiny Net vs LittleLearner — Companion Experiments]] — **Damos:** Curation is the lever — isolate X, watch it appear

## Queries
