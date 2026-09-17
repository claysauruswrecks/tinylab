# Wiki Index

> Content catalog. Every wiki page listed under its type with a one-line summary.
> Last updated: 2026-09-07 | Total pages: 31

## Entities
<!-- Alphabetical within section -->
- [[amx-reasoning-v1-instruct|amx-reasoning-v1-instruct]] — **Repo:** [[gdiamos/amx-reasoning-v1-instruct]] on Hugging Face (Apache-2.0)
- [[greg-diamos|Gregory Diamos]] — CUDA / SM architect at **NVIDIA**, worked on SIMT independent thread scheduling on Volta architecture
- [[greg-tiny-moe-reasoning|greg/tiny-moe-reasoning]] — [[amx-reasoning-v1-instruct]] — trained model using this code
- [[intel-emerald-rapids|Intel Emerald Rapids (5th Gen Xeon)]] — 64 cores (Platinum 8592 example)
- [[littlelearner-project|LittleLearner Project]] — **Paper:** arXiv:2608.13545
- [[talkie-1930|Talkie-1930]] — **No** digital computers, Python, or post-1930 events in pretrain — contamination-free vs modern benchmarks

## Concepts

- [[block-routed-moe|Block-Routed Mixture of Experts]] — **Block routing:** one routing decision per block (e.g., 1024 tokens)
- [[bounded-pretraining|Bounded Pretraining]] — **Validation:** filter quality must be checked against independent grade-labeled corpora
- [[cosmos-moe|CoSMoEs]] — 200M / 1.4B active parameters
- [[cpu-native-training|CPU-Native Training]] — Train: **6,616 tok/s** on one Emerald Rapids AMX core
- [[data-curation-as-distillation|Data Curation as Distillation]] — Hold the mix fixed when you change architecture
- [[doc-isolation|Doc Isolation]] — Training window packs many documents
- [[elicitation-vs-acquisition|Elicitation vs Acquisition]] — 5B Qwen3-dense trained on 88B tokens of K-5-filtered FineWeb-Edu becomes fluent with a measurable knowledge boundary
- [[grpo-training|GRPO Training]] — Large in-scope K-5 lift
- [[in-context-learning|In-Context Learning (ICL)]] — Zero-shot ~34.0% in-scope
- [[induction-heads|Induction Heads / In-Context Learning]] — Olsson et al., Anthropic: induction heads and ICL circuits
- [[kaplan-hoffmann-scaling|Kaplan / Hoffmann Scaling Laws]] — Kaplan/Hoffmann: optimize for train-optimal loss (Chinchilla-optimal compute allocation)
- [[l2-resident|L2-Cache-Resident Inference]] — Plain bf16 weights at these sizes (15 MB bf16 for entire model) are easily cache-resident
- [[linear-attention|Linear Attention]] — Log-decay linear attention
- [[liquid-ai|Liquid AI / Liquid Neural Nets]] — [[cpu-native-training]] — the methodology
- [[littlecurriculum|LittleCurriculum Filter]] — 91% K-5 pretrain
- [[m2r-architecture|M2R Architecture]] — 6 layers: `[lin, swa, swa, lin, swa, lin]`
- [[mathcamps|MathCAMPS Eval Suite]] — Pass@k matters: curves flatten before 1024, so the Grade-8 miss is a **support problem**, not a decoding-budget problem
- [[nemotron-datasets|NVIDIA Nemotron Datasets]] — **Nemotron-CC** (~6.3T, incl. 1.9T synthetic) — English language pretraining
- [[roofline|Roofline Analysis]] — Sustains: ~2,231 GF/s bf16 matrix multiply
- [[sampled-softmax|Sampled Softmax]] — 16k BPE + sampled softmax + ban list is a pile of hacks
- [[sliding-window-attention|Sliding Window Attention]] — Window size: 256 tokens
- [[structure-over-scale|Structure Over Scale]] — Same "CPU is the cluster" bet
- [[tiny-models-emergence|Tiny Models — Emergence of Reasoning]] — Do not compare to GPT-2-small trained on WebText and call it a contradiction
- [[vocab-surgery|Vocab Surgery]] — 16,384 BPE vocabulary

## Comparisons

- [[diamos-vs-littlelearner|Diamos Tiny Net vs LittleLearner — Companion Experiments]] — **Damos:** Curation is the lever — isolate X, watch it appear

## Queries
