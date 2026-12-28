---
title: amx-reasoning-v1-instruct
created: 2026-09-07
updated: 2026-12-27
type: entity
tags: [model, architecture, amx, tiny-models, cpu-native, qa, reasoning]
sources: [raw/articles/outrageously-small-amx-lm-wiki-brief.md]
confidence: high
state: draft
---

# amx-reasoning-v1-instruct

## Overview
A ~3.3M active-parameter causal LM checkpoint released by greg-diamos in September 2026. Trained end-to-end on one Intel AMX core, showing early emergence of basic reasoning and usable passage-grounded QA after ~5.4B tokens. See [[diamos-vs-littlelearner|Diamos Tiny Net vs LittleLearner]] for a side-by-side with the LittleLearner program. The training code is in greg-tiny-moe-reasoning.

## Model Card
- **Repo:** amx-reasoning-v1-instruct on [Hugging Face](https://huggingface.co/gdiamos/amx-reasoning-v1-instruct) (Apache-2.0)
- **Size:** 7,492,448 stored params / 3,315,552 active params per token
- **Weights:** 15 MB bf16 (`model.safetensors`)
- **Vocab:** 16,384 BPE tokens
- **Model type:** `tinylab` (custom, not Hugging Face Transformers-native)
- **Context:** 4096 tokens

## Architecture
- **Layers:** 6, interleaved `lin`/`swa`: `[lin, swa, swa, lin, swa, lin]`
- **d_model:** 256
- **d_ff:** 640
- **Attention:** GQA-ish (2 query heads / 1 KV head), `d_head=32`
- **swa layers:** Sliding-window attention, window=256
- **lin layers:** Log-decay linear attention, `d_state=32`
- **Activation:** ReLU² (squared ReLU), not SwiGLU
- **Norm:** RMSNorm, eps=1e-6
- **Positional encoding:** RoPE, base=10000
- **Embeddings:** Tied readout
- **doc_isolation:** true (prevents cross-document state leakage in packed sequences)

## Key Discrepancy
The shipped instruct checkpoint is a **dense hybrid linear/SWA transformer** (`n_experts=0`). But the pretrain experiments used a **block-routed MoE** with E=128 experts. Leftover MoE knobs in config (`n_experts`, `route_block`, `grow_by`) hint the trainer still speaks MoE even though this checkpoint does not use it.

## Training Lineage
Three-stage training total ~5.41B tokens:

| Stage | Tokens | Result |
|---|---:|---|
| Pretrain | 4.91B | Teacher-forced top-1: 43.4%. Cannot generate — repetition within ~5 tokens |
| Instruction SFT | 250M | Stop-on-EOT: 0% → 52.5%. Dolly F1: 0.3% → 12.8% |
| QA SFT (this ckpt) | 250M | Passage-grounded QA + abstention |

## Evaluation Results (greedy + ban list)
| Dataset | n | EM | F1 | Notes |
|---|---:|---:|---:|---|
| DROP | 200 | 25.0% | 27.3% | Drops majority baseline: 7.5% EM |
| SQuAD v2 | 200 | 18.1% | 24.2% | 31.2% over-abstain, 62.9% missed unanswerables |
| Dolly | 79 | 1.3% | 11.1% | 30.4% over-abstain |
| **All** | 479 | **18.2%** | **23.2%** | Overall |

Vocab mask (800 banned token IDs) lifts EM 15.3→18.2, F1 19.6→23.2.

## Key Failure
The model **retrieves and compares but does not calculate**. DROP miss example: "How many years did Manipur raid the Upper Chindwin region?" → model outputs `4` vs reference `46`. Dates present in passage, subtraction not performed.

## Pre-Training Failures (Invisible in Loss Curve)
The pretrained model collapsed into an absorbing state within ~5 free-running tokens (entropy 0.0005). Four failures were found only by looking at something other than loss — none visible in the loss curve. See the Diamos blog post for full details (no wiki page exists).

1. **128 experts collapsed into one function** — RMSNorm participation ratio = 1.0/384 for every MoE layer. Router input constant, all experts saw same rank-one input. Permutation ablation (random reassign experts, watch loss not move) catches this in minutes.
2. **Zero-initialized expert insertion not function-preserving under top-k** — inserted row still participates in ranking, displaces k-th ranked expert. Fix: grow by splitting (duplicate, jitter router rows, clone optimizer state).
3. **Routing statistic dominated everything** — prefix mean vs windowed mean moved flat validation 4.431→4.041. Expert identity matters enormously, placement doesn't.
4. **147 vocabulary rows eating the decoder** — zero-count tokens ('ballo', 'Frequently') became attractors because sampled softmax never draws them for downward gradient. Fix: count threshold at 32.

> "At this scale every run is cheap enough to repeat, but no run is big enough to hide a defect under scale. Print the generations."

## Post-Training Pipeline (Four Rounds)
The pretrained model was unusable. No decode-time trick (top-k, top-p, min-p, temperature) works on a distribution concentrated at entropy 0.0005. Only training fixed it — and no single round produced a usable model. The sequence did.

| Round | Failure | Effect |
|---|---|---|
| 1. Instruction SFT | cannot stop or generate | stop-on-EOT 0 → 52.5% |
| 2. QA SFT | no extractive skill | EM 0 → 13.9%, but 57.7% over-abstention |
| 3. Abstention rebalance | refuses when it knows | over-abstention 57.7 → 19.8% |
| 4. Vocabulary fix | junk-token answers | EM 15.3 → 18.2%, F1 19.6 → 23.2% |

## Author Caveat
- Claude Code co-wrote architecture, experiments, and the paper
- Diamos says Claude "not as good as a great MLE at debugging MoE"
- Main points and numbers are correct; prose is "a bit LLMy"
- Title clickbait is "a tradition in ML" (inversion of Shazeer et al. *Outrageously Large Neural Networks*)

## Prompt Contract
```
{question}

{passage}
```
Model already emits BOS — do not prepend. Stop on `EOT`. Greedy only. `thinking=False`.

## Related
- [[m2r-architecture]] — the model family
- intel-emerald-rapids — training hardware
- [[cpu-native-training]] — methodology
- [[tiny-models-emergence]] — emergence claims
- [[sampled-softmax]] — training technique used
- [[vocab-surgery]] — open problem noted by author
- [[littlelearner-project]] — companion experiment (inverse question)

<!-- merged from concepts/amx-reasoning-v1-instruct.md (archived 2026-12-27) -->

## Key Details

- **Model family:** AMX Reasoning V1
- **Type:** Instruct (instruction-tuned variant)
- **Scale:** Very small — the brief describes it as "outrageously small," consistent with the <100M parameter regime
- **Domain:** Structured reasoning, math, and instruction following
- **Relation to project:** Serves as a benchmark target and architectural reference for the TinyLab reasoning pipeline

## Position in the AMX Lineup

The AMX Reasoning V1 family includes both base and instruct variants. The instruct version is fine-tuned on instruction-response pairs to improve compliance with user prompts and structured output formats. It is one of several small models being studied for their reasoning capabilities relative to parameter count.

## Relevance to TinyLab

AMX Reasoning V1 Instruct is part of the competitive landscape for tiny-model reasoning. The TinyLab project studies whether small models (6M–100M params) can elicit reasoning behavior through careful data curation, training methodology, and post-training — and AMX serves as a comparable reference point.

## Resources

- Source material: [outrageously-small-amx-lm-wiki-brief.md](../raw/articles/outrageously-small-amx-lm-wiki-brief.md)

## See Also

- [[architecture-search-methodology]]
- [[no-positional-encoding]]
- [[yarn-rope-extension]]
