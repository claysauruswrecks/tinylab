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

## [2026-09-21] update | Index and log refreshed (post-ingest)
- Total: 9 entities, 24 concepts (now 30 after ingest), 1 comparison, 6 raw sources
- Index updated with all pages and summaries

## [2026-09-21] ingest | Recovered crash-session notes (7 files)
- 4 raw sources: special-token-design-principles, special-token-categories-for-reasoning, elicitation-playbook-star-tpt-quiet-star, klpo-littlecurriculum-6m-reasoning
- 4 new entities: special-token-design, elicitation-playbook, klpo, special-token-categories
- 6 new concepts: special-token-categories, token-primitives, elicitation-methods, think-prune-train, quiet-star, answer-conditioned-chain-degradation
- 3 existing pages updated: elicitation-vs-acquisition, mathcamps, tiny-models-emergence
- Domain expanded: AI/ML research — now covers hardware-aware tiny LMs, CPU-native training, AND reasoning elicitation for tiny models
- Total pages: 42 (was 31)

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
