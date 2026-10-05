# Wiki Log

> Chronological record of all wiki actions. Append-only.
> Format: `## [YYYY-MM-DD] action | subject`
> Actions: ingest, update, query, lint, create, archive, delete

## [2026-09-07] create | Wiki initialized
- Domain: AI/ML research — hardware-aware small LMs and CPU-native training
- Structure created with SCHEMA.md, index.md, log.md

## [2026-09-07] ingest | Outrageously Small Neural Networks — Agent Wiki Brief
- Source: `raw/articles/outrageously-small-amx-lm-wiki-brief.md` (Diamos agent wiki brief)
- 4 entity pages: amx-reasoning-v1-instruct, greg-diamos, greg/tiny-moe-reasoning, intel-emerald-rapids
- 18 concept pages: block-routed-moe, cpu-native-training, tiny-models-emergence, data-curation-as-distillation, sampled-softmax, roofline, l2-resident, linear-attention, sliding-window-attention, doc-isolation, vocab-surgery, m2r-architecture, induction-heads, kaplan-hoffmann-scaling, nemotron-datasets, cosmos-moe, structure-over-scale, liquid-ai
- Cross-references added between all related pages

## [2026-09-07] ingest | LittleLearner — Bounded Pretraining Agent Wiki Brief
- Source: `raw/articles/littlelearner-bounded-pretrain-wiki-brief.md` (LittleLearner agent wiki brief)
- 2 entity pages: littlelearner-project, talkie-1930
- 6 concept pages: bounded-pretraining, littlecurriculum, mathcamps, elicitation-vs-acquisition, grpo-training, in-context-learning
- Cross-references between all related pages

## [2026-09-07] create | Comparison: Diamos vs LittleLearner
- Side-by-side analysis of companion experiments
- Design rule: name primitive → verify pretrain support → spend RL budget

## [2026-09-21] ingest | Recovered crash-session notes (7 files)
- 4 raw sources: special-token-design-principles, special-token-categories-for-reasoning, elicitation-playbook-star-tpt-quiet-star, klpo-littlecurriculum-6m-reasoning
- 4 new entities: special-token-design, elicitation-playbook, klpo, special-token-categories
- 6 new concepts: special-token-categories, token-primitives, elicitation-methods, think-prune-train, quiet-star, answer-conditioned-chain-degradation
- 3 existing pages updated: elicitation-vs-acquisition, mathcamps, tiny-models-emergence
- Domain expanded: AI/ML research — now covers hardware-aware tiny LMs, CPU-native training, AND reasoning elicitation for tiny models
- Total pages: 42 (was 31)

## [2026-09-21] update | Index and log refreshed (post-ingest)
- Total: 9 entities, 24 concepts (now 30 after ingest), 1 comparison, 6 raw sources
- Index updated with all pages and summaries

## [2026-09-21] update | Fix missing pages for broken links
- Created 3 new pages: critic-free-single-rollout-rl, mc-kl, klpo-littlecurriculum-6m-reasoning
- Added pages to index
- Total pages: 43

## [2026-09-22] ingest | Score Centering Stabilizes Off-policy RL (arXiv:2609.20807)
- Source: `raw/articles/score-centering-stabilizes-off-policy-rl.md` — Marek & Ryabinin, Together AI, Sept 2026
- Added new domain section to SCHEMA.md: "RL training stabilization — drift cancellation under TIM"
- Tag taxonomy extended: `training`, `correction`, `off-policy` added
- Created concept: `score-centering.md` — additive correction that stabilizes RL under TIM
- Created concept: `training-inference-mismatch.md` — centralized TIM definition (was scattered across 20+ pages)
- Updated 2 existing pages: `critic-free-single-rollout-rl.md`, `klpo.md` — "score centering" text → wikilink
- Updated index.md: +2 pages (now 53 total)
- Total pages: 53 (was 51)

## [2026-09-23] serial-sdd | L3 Cache Optimization Strategies — Complete
- **Phase 1:** Wiki documentation created (`l3-cache-optimization.md` concept page)
- **Phase 2:** Serial SDD execution (5 steps, all committed):
  1. Gradient checkpointing — `Model.body()` wraps each Block with `torch.utils.checkpoint.checkpoint` (V0 + V1), ~1693MB activation savings at seq=16384
  2. Mixed precision bf16 — `--dtype bf16` + `torch.autocast(device_type='cpu', dtype=torch.bfloat16)`, Adam state stays fp32
  3. d_ff override — `ModelConfig.d_ff_override` for MLP intermediate dimension reduction (640→256 saves 1,769,472 params)
  4. RoPE looping — `ModelConfig.rope_window` cyclic positional encoding (O(window) instead of O(seq_len))
  5. Seq_len cap — `DataConfig.seq_len_cap` + `--seq-len-cap` CLI arg for document truncation
- All steps tested and verified end-to-end (bf16+CP+cap training runs successfully)
- Precision data: bf16 optimal (loss 5.53, 1.015 steps/s), fp16 NaN, fp64 4.5x slower, simulated quantizations fail

## [2026-09-23] create | L3-Cache Optimization for CPU Training
- New concept page: `l3-cache-optimization.md` — 6 strategies for reducing training memory pressure
- Strategies: gradient checkpointing (6x memory save, 2x compute), mixed precision bf16 (validated), d_ff reduction, RoPE looping, document chunking
- Memory breakdown at seq=16384: MLP intermediates 1258MB (62%), hidden states 302MB (15%), attention intermediates 352MB (17%)
- Updated index.md (+1 page, now 57 total)

## [2026-09-23] ingest | BPE Adversarial Vulnerabilities
- Source: `raw/articles/bpe-tokenizer-adversarial-vulnerabilities-2026.md` — comprehensive analysis of BPE exploitation vectors
- Created concept: `bpe-adversarial-vulnerabilities.md` — 3 mitigation strategies (preprocess Unicode, change algorithm, delete tokenizer)
- Updated `index.md` — added entry (55→56 pages)
- Updated `concepts/token-primitives.md` — added cross-references to BPE vulns and vocab-surgery
- Updated `concepts/vocab-surgery.md` — added cross-reference to BPE vulns

## [2026-09-24] ingest | Looped and Recurrent-Depth Transformers: Prior Art (September 2026)
- Source: raw/articles/looped-recurrent-transformers-2026.md (Grok share: https://x.com/i/grok/share/b34fe34982db4112b6c836197e58598d)
- 3 entity pages: huginn, nanbeige, ouro
- 9 concept pages: looped-transformer, recurrent-depth, sandwich-looping, input-reinjection, iterative-supervision, curse-of-depth, test-time-compute, deeploop, token-adaptive-recursion
- Index updated with new section "Looped Transformers (new 2026-09-24)"
- Total pages: 68 (up from 56)

## [2026-09-24] ingest | Missing pages & 13-phase benchmark plan
- Created 3 missing concept pages: coconut-latent-cot, recurrent-looped-transformer, fprm
- Created 13-phase benchmark plan: .hermes/plans/looping-benchmark-13-phase.md
- Created bench/launch.py: serial benchmark launcher with --steps, --total-tokens, --tokens-per-step, --lr, --warmup, --seed, --seq-len, --seq-len-cap flags
- Updated experiments.yaml: 13 experiments (allswa sweeps + v0 + v1 baselines)
- Updated index.md: 71 total pages (was 68), added 3 new entries to "Looped Transformers" section
- Complete component inventory: 3 axes (depth-looping, latent-token looping, time-looping), 12+ wiki-referenced components catalogued, 13 implementation phases defined
- Vendor/fprm: verified create_model.py, PretrainConfig, puzzle embeddings, SignSGD optimizer, model class loading
- Training methods catalogued: TPT, Quiet-STaR, GRPO, critic-free single-rollout RL

## [2026-09-24] lint | Wiki health check — all issues resolved
- Fixed broken wikilink: `sandwich-looping.md` → `huggingn` typo corrected to `huginn`
- Created `concepts/tokenizer-free-models.md` — resolves broken link from `bpe-adversarial-vulnerabilities.md`
- Added frontmatter to `concepts/v2-optimization.md` (was missing entirely)
- Added 3 orphan pages to index.md: `tokenizer-free-models`, `v1-tokenizer-comparison`, `v2-optimization`
- Rebuilt SCHEMA.md tag taxonomy from 10 entries (38 tags) to 10 categories (104 tags) — 100% compliance
- Verified: 0 broken links, 0 orphans, 0 pages missing from index, 0 frontmatter issues, 0 pages >200 lines
- Index updated: 72 total pages (12 entities, 59 concepts, 1 comparison)

## [2026-09-24] sync | Wiki synchronized with codebase (M2R architecture components)
- 12 new concept pages created: `banded-swa`, `vectorized-linear-attention`, `bottleneck-ffn`, `casted-linear`, `v1-improvements`, `hybrid-model`, `v2-model`, `qk-norm`, `spectral-norm`, `graded-granule`, `logit-bias`, `linear-attention-block`
- 3 existing pages updated: `m2r-architecture.md` (added V1/V2/Hybrid/Sandwich variants), `v1-tokenizer-comparison.md` (renamed from "v1 Tokenizer Comparison — BPE vs Unicode" to "V1 Tokenizer — Unicode vs BPE", updated to describe actual V1 UnicodeTokenizer), `v2-optimization.md` (updated to document completed V2Model implementation)
- SCHEMA.md tag taxonomy expanded: split Architecture into Attention (53 tags) and FFN & Normalization (16 tags), added 24 new tags (attention, banded, sliding-window, swa, o-l-w, o-t, vectorized, chunked-scan, learned-pe, hybrid, bottleneck, ffn, parameter-reduction, qk-norm, spectral-norm, stability, bf16, memory-bandwidth, unigram, vocabulary, logit-bias, loss-optimization, checkpointing, efficiency)
|- Index updated: 84 total pages (12 entities, 71 concepts, 1 comparison)
|- Verified: 0 broken links, 0 orphans, all pages have frontmatter, all pages <= 200 lines

## [2026-09-25] ingest | Self-Play Pretraining with Zero Data (arXiv:2609.30063)
|- Source: `raw/articles/self-play-pretraining-zero-data.md` (message.txt, shared on Discord)
|- 1 new concept page: `self-play-pretraining.md` — randomly initialized transformers co-evolve on synthetic UTM programs; power-law transfer to natural modalities without seeing natural data; gradient-overlap reward; spontaneous ICL emergence
|- 2 new entity pages: `acowsik-self-play-pretraining.md` (reproduction repo), `nourya-cohen-solomonoff-paper.md` (Hugging Face checkpoints)
|- Updated existing page: `in-context-learning.md` — added "ICL Without Natural Data" section referencing self-play pretraining
|- SCHEMA.md tag taxonomy: no new tags needed (used existing: pretrain, synthetic-data, in-context-learning, scaling-laws, training, data, tiny-models)
|- Index updated: 88 total pages (14 entities, 72 concepts, 1 comparison)

## [2026-09-25] update | Self-Play Pretraining — thorough submodule inspection
- Cloned `vendor/self_play_pretraining` (github.com/acowsik/self_play_pretraining) — shallow clone completed after initial clone timed out
- Read 11 key files across repo: README.md, datasets/README.md, figures/*/scaling_analysis.py, figures/figure2/fig2_modalities.py, figures/figure4/fig1_icl_pcfg.py, figures/figure5/make_sum_behavior.py, figures/figure5/README.md, tables/table1/prior_analysis.py, tables/table1/detect.py, datasets/src/framework/*.py, datasets/src/scripts/bake_utils.py, figures/figure1/fig1_results.py
- **Architecture specs added to concept page**: 6 rungs with exact parameter counts (65,728 → 24,253,184), all share 256-token byte vocab, 4096 context, pool=1536; compute formula `K × params × tokens × (round+1)`
- **Empirical findings expanded**: power-law fit methodology (Pareto frontiers, SciPy curve_fit, Huber+Nelder-Mead), 12 ICL tasks with exact prompt formats and context lengths (m ∈ {0,1,2,3,4,8,16,32,64,128,256,512}), 1024 trials per m with seed 23, 5-category SUM task behavior classification
- **New section added: Evaluation Corpora** — 22 natural modalities catalogued (DCLM, CIFAR-10 HWC/planar, Speech Commands 8/16kHz, ESC-50, LibriSpeech, Mutopia, MusicNet, GRCh38 DNA, MetaMath, GitHub Python, Common Crawl, arXiv math, AITDCC-A through G, Kolmogorov text/DNA)
- **New section added: Self-discovery detection** — detect.py mod-256 sequence detector for arithmetic, quadratic, cubic, Fibonacci, geometric sequences (KMP period detection, min period ≥30, max prefix 30, trailing-2048 window)
- **New section added: Scoring infrastructure** — EvalSpec dataclass, validate_baked_file(), context-stamped baking, atomic writes, raw source caching, re-bake registry
- **ICL concept page updated**: expanded with exact task list, SUM task behavior progression (preferred bytes → low-nibble → full correctness), 12 context lengths, 4-seed ensemble at round 2816
- **Entity pages expanded**: acowsik repo structure documented (figures/1-10, tables/1-5, datasets/), scoring infrastructure details; Hugging Face checkpoint loading pattern, seed ranges (40354564-40354567), round 2816 as evaluation point
|- **No new entity pages needed** — acowsik and nourya-cohen already cover provenance
|- Index already current: 88 pages (14 entities, 73 concepts, 1 comparison)

## [2026-09-25] create | Dataset Engineering — Lexical Graph
|- New concept page: `dataset-engineering-lexical-graph.md` — TODO: exhaustive English dictionary + word-to-definition graph for resolving unknown terms in synthetic definitions; includes scan tool to detect unrecognized words in text files
|- Added to index under Concepts section
|- Index updated: 89 total pages (14 entities, 74 concepts, 1 comparison)

## [2026-09-25] create | Concurrent Training + Inference in L3
|- New concept page: `concurrent-training-inference-l3.md` — TODO: inference reads live training weights from L3 without waiting for full checkpoint; double-buffering or per-request snapshot options
|- Added to index under Concepts section
|- Index updated: 90 total pages (14 entities, 75 concepts, 1 comparison)

## [2026-09-28] create | Architecture Search Methodology + Bench Suite Registry
- Created concept: `architecture-search-methodology.md` — Two-tier bench→compose workflow for M2R architecture search
  - Tier 1: Single-core pinned component benchmarks (tok/s, loss/step, L3 cache, tps/lps)
  - Tier 2: Multi-core model benchmarks for composed variants
  - Decision criteria: 4-axis metrics (top-half on 3 of 4 axes passes)
- Created concept: `grid-bench-suites.md` — Full registry of all 16 suites in grid.py
  - Status: 14 pass, 1 skip (transformers), 1 fail (Python.h missing, Suite 9)
  - Run command: `python3 -m m2r.bench.grid --dry-run --cert-total-tokens 64`
- Updated SCHEMA.md tag taxonomy: added suite, grid, regression
- Updated index.md: added "Bench Methodology" section (2 entries)
- Index updated: 92 total pages (14 entities, 77 concepts, 1 comparison)

## [2026-09-28] sync | Wiki coherence check against bench approach
- Loaded llm-wiki skill, oriented on SCHEMA.md (AI/ML research domain, 104 tags), index.md (90 pages), log.md (140 entries)
- Identified gaps: no page for architecture search methodology, no bench suite registry, no 4-axis metrics definition, SCHEMA.md missing benchmark tags
|- All gaps resolved in the same session above
|- Wiki is now coherent with M2R bench→compose architecture search approach

## [2026-09-30] ingest | New articles from raw/articles dump (message files 1-13, markdown articles)
- Source: `raw/articles/message (1).txt` through `raw/articles/message (13).txt` plus 4 markdown files
- 5 new concept pages created:
  - `concepts/linear-mode-connectivity.md` — Independent models connectable by linear path in weight space; requires re-basin alignment
  - `concepts/entropy-vector-steering.md` — Functional gradient based on model's own continuation entropy; backprop average next-token entropy into parameters for steering
  - `concepts/sparse-rl-updates.md` — RL updates applied to only a subset of parameters; reduces compute, improves stability, BF16 rounding interactions
  - `concepts/recursive-self-improvement.md` — AI systems improving their own capabilities through iterative self-modification, self-training, or self-enhancement loops
  - `concepts/looping-methods.md` — Iterative computation loops, recurrent depth, sandwich-style looping for deeper effective computation
- 4 markdown files processed: `1-likely-path-proposal.md`, `What other edu datasets like mathcamp are good and.md`, `edu-datasets-comparison-k12-math-science.md`, `likely-path-worked-math-pretrain-then-tpt.md`
- 2 existing wiki pages already covered content: `likely-path-worked-math-then-tpt.md`, `edu-datasets-comparison.md`
|- Updated index.md: +5 pages (104 total, was 99)
|- Updated log.md: new entry
|- Total pages: 104 (14 entities, 82 concepts, 1 comparison)

## [2026-09-30] update | Wiki tidying and organization pass
|- **Index completeness**: Added 8 pages missing from index (four-axis-benchmarking, grid-bench-overview, layer-variant-cycling, model-composition-hierarchy, training-methods, composability-model, component-assembly-hierarchy); fixed phantom reference (gdiamos/amx-reasoning-v1-instruct → amx-reasoning-v1-instruct); updated page count to 111
|- **Frontmatter compliance**: Added missing frontmatter to 6 pages (training-grid-sweep, layer-variant-cycling, composability-model, component-assembly-hierarchy, bpe-adversarial-vulnerabilities, training-methods)
|- **State fields**: Added `state: draft` to all 89 pages missing state field
|- **Cross-linking**: Added outbound wikilinks to 7 pages with <2 links (training-grid-sweep, layer-variant-cycling, composability-model, component-assembly-hierarchy, bpe-adversarial-vulnerabilities, training-methods, v2-optimization)
|- **Duplicate wikilinks**: Removed 13 duplicate wikilinks from "See Also" sections across 32 pages
|- **Self-references**: Fixed 1 self-reference in recurrent-looped-transformer.md
|- **State normalization**: Fixed non-standard `state: [CURRENT]` to `state: current` in v2-optimization.md
|- **Raw articles**: Renamed 14 message files from generic `message (N).txt` to descriptive markdown titles with dash slugs (e.g., `looping-methods-overview.md`, `self-play-program-search-utm-pretraining-swarms.md`, etc.)
||- **Total pages**: 111 (14 entities, 91 concepts, 1 comparison, plus 5 system files)
||- Renamed all message files from generic `message (N).txt` to descriptive markdown titles with dash slugs

## [2026-09-30] ingest | 2 messages from Discord — reasoning architecture research plan

### New entity pages
- [[open-r1-math-220k]] — OpenR1-Math-220k dataset: 220k math problems with 2-4 DeepSeek-R1 verified traces; core training dataset
- [[open-thoughts-114k]] — OpenThoughts-114k cross-domain CoT dataset: 114k items (math, code, science, puzzles) with verified traces

### New concept pages
- [[reasoning-architecture-research-plan]] — Comprehensive reasoning architecture research plan: three-claim design, verifiable curriculum, contamination controls, evaluation battery (BBH, MuSR, ARC, GSM8K, MATH-500, GPQA), private benchmark, CoT format, minimal experiment plan
- [[verifiable-reasoning-curriculum]] — Three-claim design (algorithmic reasoning, multistep solutions, cross-cognitive transfer) with synthetic generated tasks, OpenR1-Math-220k, contamination-controlled evaluation battery

### Index
- Updated total pages from 111 to 114
- Added 4 new entries to index (2 entities, 2 concepts)

## [2026-09-30] ingest | Hermes LLM-Wiki Ingest Pack (message3.txt) — 6M KLPO playbook + entity/concept pages

### New entity pages
- [[littlecurriculum]] — K-5 filtered pretraining corpus (~88B tokens, 5-stage precision-first filter)
- [[littlecurriculum-chat]] — Synthetic K-5 dialogues from Gemini 2.5 Flash, filtered by LittleCurriculum pipeline
- [[littlelearner]] — Qwen3-dense models trained from scratch on LittleCurriculum at 0.6B, 1.3B, 5B
- [[mathcamps]] — Synthetic word problems tied to 44 Common Core standards, grades K-8
- [[gsm8k]] — Grade school math dataset (use filtered K-5 subset only)
- [[tinystories]] — Prior that sub-10M decoders can produce fluent English and limited reasoning

### New concept pages
- [[eliciting-invented-reasoning-traces]] — STaR, TPT, Quiet-STaR, and outcome-RL as elicitation families for answer-only MathCAMPS data; full recipe with special tokens
- [[k5-knowledge-boundary]] — The capability ceiling is set by pretraining exposure, not by the RL algorithm
- [[tiny-lm-reasoning]] — Sub-10M models reason only on short, bounded distributions; target 2-8 sentence CoT, K-3 arithmetic first

### New comparison page
- [[klpo-vs-grpo-vs-flashreinforce]] — Rollouts, critics, baselines, and off-policy handling compared

### New query page
- [[6m-klpo-littlecurriculum-playbook]] — Offline playbook: pretrain → SFT → KLPO on K-5 reasoning for 6M decoder

### Index
|- Updated total pages from 114 to 123
|- Added 9 new entries to index (6 entities, 3 concepts, 1 comparison, 1 query)

## [2026-09-30] ingest | Unicode Encoding, UTF-8, Private Use Areas

### New concept pages
- [[unicode-encoding|Unicode Encoding]] — Codespace (17 planes, 1.1M code points), UTF-8/16/32 encodings, combining marks, normalization forms (NFC/NFD/NFKC/NFKD), grapheme clusters, surrogates — sources: reedbeta.com, wikipedia.org/UTF-8, wikipedia.org/Private_Use_Areas
- [[utf-8|UTF-8]] — 1–4 byte variable-length encoding; ASCII-compatible, self-synchronizing, sort-preserving; byte map, error handling, overlong encoding attacks, adoption stats — source: wikipedia.org/UTF-8
- [[private-use-areas|Private Use Areas]] — Three PUA blocks (137,468 code points) for private agreement; known vendor assignments (CSUR, MUFI, Apple, IBM, Powerline, Font Awesome), collision-avoidance guidance, recommended allocation patterns — sources: wikipedia.org/Private_Use_Areas, reedbeta.com

### Raw article
- Renamed `raw/articles/what private use areas of utf-8 have not been clai.md` → `raw/articles/unicode-encoding-private-use-areas.md`; added frontmatter (source URL, ingestion date, SHA-256)

### Index
- Updated total pages from 123 to 126
- Added 3 new entries to index (all concepts)

## [2026-09-30] create | M2R Research Log — Training, Tokenizer, and Grid Results

### Background
- M2R is a small-language-model training project focused on CPU-native training, looped/recurrent architectures, and reasoning elicitation at sub-10M parameter scale
- Primary hardware: Intel Emerald Rapids (5th Gen Xeon), ~6,616 tok/s on single core
- Dataset: LittleCurriculum (K-5 filtered, ~88B tokens) and synthetic math dataset

### Training Grid Results (250M tokens, 26 models)
- **26/26 experiments succeeded** across 7 architecture families (V0, V1, V2, Hybrid, RLT, Coconut, Lotus, Codi, Simcot, Looped Sandwich, FPRM, Composition)
- **Speed rankings**: RLT (375s, 666k tok/s) and Hybrid (384s, 651k tok/s) fastest; FPRM (4346s, 58k tok/s) and Looped Sandwich (2689s, 93k tok/s) slowest
- **Best initial generalization**: RLT and Composition (val_loss 0.0038 at step 100)
- **All models converged** to val_loss=0.0000 by end of training
- **ICL probes**: 5 models (Coconut, RLT, Lotus, Codi, Simcot) skipped due to 2D-body architecture (body() returns [B, d_model], not [B, L, V])
- **Key finding**: RLT is the "speed demon" — fastest training, best initial generalization, smallest model (5.3M params)

### RLT Grid Results (50M and 500M tokens, 6 experiments)
- **Tied embeddings always outperform factorized** — 10-15% faster, same final loss
- **1 encoder / 1 decoder is optimal** — 729s for 500M tokens, tied with 2e2d on convergence speed
- **Dataset saturation at ~10M tokens** — 50M vs 500M show identical curves; all models memorize by step 2000
- **Last-token loss is insufficient** — all configs reach 0.0000 with no differentiation
- **Need harder dataset** — synthetic math too simple; C4/WikiText/code needed

### Tokenizer System Fixes
- **Special token namespacing**: Quiet-STaR-Lite tokens renamed from `<|think|>` → `<|scx:v1:think|>` to match `scx:v1` namespace of 11 other tokens
- **15 total special tokens** (IDs 0-14): 11 turn/reasoning/tool tokens + 4 Quiet-STaR-Lite tokens
- **AMX tokenizer fix**: Added `token_to_id()` and `convert_token_to_id()` to `_AmxBpeWrapper`
- **Unicode tokenizer fix**: Populated `special_id_candidates` dict for special token highlighting in training snapshots
- **Reasoning token fallback**: Fixed out-of-range IDs (16384-16387 → 11-14)

### Training System Fixes
- **Identical W&B run names**: Slug builder missing `encoder_layers`, `decoder_layers`, `readout`; fixed by updating `build_run_slug()` and adding CLI args
- **Slug collision**: `d{decoder_layers}` conflicted with `d_model`; changed prefix to `dec{decoder_layers}`
- **CLP probing bugs**: Fixed `icl_probe_reverse_string` (cross-entropy transpose, batch_size 0), `icl_probe_sum_mod_256` (0D target), and SWA window padding (model.config → model.c)
- **Evaluate function**: Fixed target calculation off-by-one in SandwichModel (`seq[1:seq_len+1]` → `seq[:seq_len]`)

### New Wiki Pages Created (8 total)
1. **m2r-250m-grid-results.md** — 26-model grid results with speed rankings, convergence data, ICL probe results
2. **m2r-rlt-grid-results.md** — 6-RLT experiment results (tied vs factorized, layer configs)
3. **m2r-model-variants.md** — Catalog of non-standard models (Coconut, Lotus, Codi, Simcot, FPRM, Looped Sandwich, Composition)
4. **m2r-special-token-system.md** — 15 reserved tokens, namespacing, AMX vs Unicode integration
5. **m2r-tokenizer-system.md** — AMX BPE and Unicode tokenizer backends, registration, known fixes
6. **m2r-evaluation-methodology.md** — Validation loss, ICL probes, throughput, padding constraints
7. **m2r-launch-system.md** — Grid launcher, slug builder, Makefile targets, W&B integration
8. **m2r-training-empirics.md** — Empirical patterns: convergence curves, saturation, speed vs quality trade-offs

### Next Steps (from plan)
1. **Phase 2 first (cheap)** — Better metrics: ICL probes on v0, perplexity on held-out data, pattern generalization
2. **Phase 1 (medium)** — Harder datasets: C4, WikiText, code
3. **Phase 3 (expensive)** — Scale d_model=256/512 on harder data
4. **Phase 4 (expensive)** — Architecture variants: linear attention decoder, GLU in encoder
- Total: 12 experiments, ~7 GPU hours or ~21 CPU hours

### See Also
- [[m2r-architecture|M2R Architecture]] — Model definitions
- [[recurrent-looped-transformer|Recurrent Looped Transformer]] — RLT architecture
- [[cpu-native-training|CPU-Native Training]] — Hardware context
- [[reasoning-architecture-research-plan|Reasoning Architecture Research Plan]] — Related work

## [2026-09-30] fix | Wiki health check — resolve phantom entries, fix formatting

### Index cleanup
- Fixed 8 phantom entries by adding cross-references to existing pages (gsm8k→mathcamps, klpo→critic-free-single-rollout-rl, littlelearner→littlecurriculum, etc.)
- Removed 15 duplicate index entries (cross-references that were listed twice)
- Fixed formatting: all entries now use `- [[slug|Title]]` format (no `||-` or bare `-`)
- Updated total page count from 142 to 123 (actual count)

### New concept pages created
- [[fixed-point-convergence]] — Adaptive fixed-point convergence halting for looped transformers; det/gamma/expon training modes

### Verification
|- All 124 concept files now have matching index entries
|- 8 intentional cross-references to existing pages verified
|- 0 phantom entries remaining
|- 0 duplicate entries remaining
|- Wiki is now in tip-top shape for open source review

## [2026-10-05] create | AMX BPE Snapshot Decoding Bug
- Created concept: `amx-bpe-snapshot-bug.md` — documents three bugs in `full_io_snapshot()` for the AMX BPE tokenizer path: corrupted PUA replacement map (line 983: `'Learner'` instead of `'<|tool_call:end|>'`), wrong EOT search pattern (`[184,117,231,241]` vs actual UTF-8 `[243,176,128,X]`), and raw token IDs in prediction instead of decoded text. All fixed in commit 0a42567.
- Also updated `index.md` with the new page entry and bumped total pages to 152.
