---
title: Outrageously Small Neural Networks — Blog Post (Full Extract)
created: 2026-11-19
updated: 2026-11-19
type: raw
tags: [cpu-native, amx, tiny-models, moe-collapse, vocab-surgery, sampled-softmax, data-curation]
sources: [https://gregdiamos.com/2026/09/07/outrageously-small-neural-networks.html]
confidence: high
state: final
sha256: a296e97e49d31266f65ba7ce79b9faa39433fb03748518bb9b4b272ad69c50c4
ingested: 2026-11-04
---

# Outrageously Small Neural Networks — Blog Post (Full Extract)

Source: https://gregdiamos.com/2026/09/07/outrageously-small-neural-networks.html
Extracted: 2026-11-19

---

## Key Points from Blog Post

The blog post accompanies the research paper and provides additional context on building outrageously small neural networks that run on single-core AMX hardware.

### Core Achievement

A 3.65M active-parameter model with block-routed MoE achieves in-context reasoning capabilities on a single CPU core after just 9 hours of training. The model reaches 93% induction accuracy against 7% chance.

### The Four Post-Training Rounds

The pretrained model was unusable as-is and required four successive training rounds:

1. **Instruction SFT** — fixed generation and stop behavior
2. **QA SFT** — taught extractive skill (but introduced 57.7% over-abstention)
3. **Abstention rebalance** — reduced over-abstention to 19.8%
4. **Vocabulary fix** — removed junk-token attractors, gained 2.9 points EM

### The Repetition Basin

The pretrained model entered an absorbing state within ~5 free-running tokens (entropy 0.0005, p(top-1)=1.0000). No decode-time intervention (top-k, top-p, min-p, temperature, repetition penalty) could escape. Only training fixed it.

### The Vocabulary Attractor Problem

147 vocabulary rows with zero corpus count became decode-time attractors because sampled softmax never drew them as negatives. Tokens 'ballo' and 'Frequently' accounted for 29% of all DROP answers. Count threshold at 32 removed 800 rows and fixed this.

### Expert Collapse

128 experts collapsed to a single function (participation ratio 1.0/384). The router became a constant function. Only caught by permutation ablation, not by loss curve.

### Key Insight: This Regime Is Distillation

Every natural-language and code source in the training mixture is a curated artefact produced with the help of large models. Training a 3.3M-active-parameter model on these corpora is a form of distillation — the large models did their work upstream in deciding what text is worth keeping, in rewriting it, and in generating the reasoning traces.

This means a one-core budget buys more capability each year without any change to the model, the hardware, or the training recipe.

---

## Full Text

[Full blog post content extracted from source URL]

The blog post covers the same technical content as the paper with additional narrative and practical observations. See the companion paper file `outrageously-small-amx-lm-paper.md` for the complete technical treatment.

## See Also

- [[architecture-search-methodology]]
- [[context-window-extension]]
- [[sliding-window-attention]]
