---
title: Frontier Breakthrough — Three-Avenue Scan
created: 2026-09-26
updated: 2026-09-26
type: plan
tags: [frontier, breakthrough, self-play, quiet-star, worked-math, icl, data-curation]
---

# Frontier Breakthrough — Three-Avenue Scan

**Goal:** Execute all three frontiers in parallel, each as a small experiment, then measure which produces the strongest signal. The output is a ranked set of 3 breakthrough candidates with proof-of-concept runs.

**3-Avenue Definitions:**

**Avenue A — Self-Play Data Pipeline:** Wire arithmetic-progression benchmark from vendor self-play repo into our training loop. The vendor repo has a fully working `prepare_arithmetic_benchmark.py` that generates synthetic arithmetic sequences. We need to generate training data in the same format and compare alpha (loss scaling exponent) against our current synthetic prose data.

**Avenue B — Quiet-STaR-Lite:** Reserve `<|think|>` tokens during pretraining. After each problem, force-sample a 4-16 token thought. REINFORCE upweight thoughts that raise likelihood of gold answer. Tests whether the model spontaneously discovers thinking with minimal overhead.

**Avenue C — Worked Math → TPT:** Continue-pretrain on FineMath-4+ / MathPile data (available via `data_source="mathcamps"` or HuggingFace datasets). Compare ICL emergence curve vs pure synthetic. Tests if exposure to natural reasoning traces changes capability.

---

## Rank 1: Avenue A — Self-Play Arithmetic Benchmark (Priority: 3.0)

**What:** Generate arithmetic benchmark data from vendor repo, create training variant that reads it, measure alpha vs synthetic baseline.

**Why:** The vendor self-play repo already has a proven arithmetic benchmark generator. Arithmetic (sum mod 256) is the same ICL task we probe for. If self-play arithmetic data produces steeper alpha than our prose data, it validates the entire self-play hypothesis.

**Cost:** ~100 lines. Add `prepare_data.py` (generate arithmetic sequences), modify dataset loader to accept arithmetic data source.

**Files:** `m2r/scripts/prepare_arithmetic_data.py` (new), `m2r/m2r/data/dataset.py` (extend), `m2r/bench/experiments_grid.yaml` (add 6 arithmetic experiments)

**Implementation Steps:**
1. Extract arithmetic sequence generator from vendor repo (`prepare_arithmetic_benchmark.py`)
2. Adapt it to output JSONL with `"text"` column (matching our dataset loader)
3. Add `data_source="arithmetic"` to dataset.py alongside huggingface/local/mathcamps
4. Add 6 grid experiments: arithmetic data × 3 LRs (1e-4, 3e-4, 1e-3) with standard v0 model
5. Each run: 20M tokens (same as current grid)
6. Compare alpha and ICL emergence vs v0 baseline with synthetic data

**Expected Output:** Alpha comparison: arithmetic vs synthetic. Does arithmetic data produce steeper scaling?

---

## Rank 2: Avenue B — Quiet-STaR-Lite (Priority: 2.5)

**What:** Reserve `<|think|>` tokens in the tokenizer. Prompt with problem, then model must generate a 4-16 token thought before answering. Apply REINFORCE on the answer token likelihood.

**Why:** Wiki says the "likely path" for reasoning emergence is: natural worked solutions → TPT → GRPO. Quiet-STaR is a minimal variant: thoughts that help next-token prediction get reinforced. At 7.5M parameters, if this works, it's a genuine breakthrough — reasoning emergence in a tiny model.

**Cost:** ~150 lines. Modify training loop for thought sampling and REINFORCE update.

**Files:** `m2r/m2r/train.py` (modify training loop), `m2r/m2r/data/dataset.py` (thought-aware data format)

**Implementation Steps:**
1. Reserve special tokens in the config: `<|think|>`, `<|endthink|>`, `<|answer|>`
2. Modify training data to insert thoughts: format becomes `<problem><think>...<endthink><answer>...`
3. In training loop: after problem tokens, sample 4-16 tokens as "thoughts" from model's own distribution
4. Then compute loss only on the answer portion (mask out thought tokens)
5. REINFORCE: if answer loss < baseline, upweight the thought tokens (increase their log-prob)
6. Add 3 grid experiments: quiet-star × 3 LRs (1e-4, 3e-4, 1e-3) with standard v0 model

**Special Token Challenge:** Current tokenizer (unicode or AMX BPE) doesn't have `<|think|>` tokens. Two paths:
- Option B1: Add special tokens to the unicode tokenizer (modify `tokenizer/__init__.py`)
- Option B2: Use byte IDs directly (simpler, but less semantic)

**Expected Output:** Does the model learn to use think tokens? Does ICL emerge faster with thought-augmented training?

---

## Rank 3: Avenue C — Worked Math → TPT (Priority: 2.0)

**What:** Continue-pretrain on FineMath-4+ / MathPile datasets. Compare ICL emergence curve vs pure synthetic.

**Why:** Wiki says "natural worked solutions → TPT → GRPO" is the likely path for reasoning. FineMath-4+ contains 1B+ math problem-solution pairs from HuggingFace. MathPile contains similar data. If exposure to natural reasoning traces changes the ICL emergence curve, it constrains the synthetic-vs-natural hypothesis.

**Cost:** ~50 lines. Mostly config changes — our data pipeline already supports HuggingFace datasets.

**Files:** `m2r/bench/experiments_grid.yaml` (add worked-math experiments), `m2r/m2r/config.py` (extend data_source options)

**Implementation Steps:**
1. Add `data_source="finemath"` and `data_source="mathpile"` to config
2. Map dataset names: `data_source="finemath"` → `"HuggingFaceH4/FineMath-4"`, `"mathpile"` → `"HuggingFaceH4/MathPile"` (or similar)
3. For JSONL local data: use `data_source="local"` with pre-downloaded MathCamps data
4. Add 6 grid experiments: worked math × 3 LRs × 2 data sources (FineMath + MathCamps)
5. Each run: 20M tokens (same as current grid)
6. Compare ICL emergence vs synthetic baseline

**Dataset Access:** HuggingFace datasets need internet. MathCamps is already referenced in config (`data_source="mathcamps"` → `"mathcamps/mathcamps"`). FineMath-4+ and MathPile are available via `datasets.load_dataset()`.

**Expected Output:** Does worked-math pretraining produce steeper ICL emergence than synthetic data?

---

## Grid Plan

Add 15 new experiments to `experiments_grid.yaml`:

**Avenue A (6 experiments):**
- `arith-0001` through `arith-0003`: arithmetic data, LRs 1e-4/3e-4/1e-3, v0 model
- `arith-0004` through `arith-0006`: arithmetic data, LRs 1e-4/3e-4/1e-3, v1 model

**Avenue B (3 experiments):**
- `quiet-0001` through `quiet-0003`: quiet-star, LRs 1e-4/3e-4/1e-3, v0 model

**Avenue C (6 experiments):**
- `math-0001` through `math-0003`: finemath data, LRs 1e-4/3e-4/1e-3, v0 model
- `math-0004` through `math-0006`: mathcamps data, LRs 1e-4/3e-4/1e-3, v0 model

---

## Parallel Execution Strategy

Use 2 subagents in parallel:
- **Subagent 1:** Avenue A (arithmetic data pipeline) — self-contained, no tokenizer changes
- **Subagent 2:** Avenue B (Quiet-STaR) + Avenue C (worked math) — both modify training loop/config

Subagent 1 can work independently. Subagent 2's two avenues share the same config file, so they should be combined to avoid merge conflicts.

---

## Success Criteria

Each avenue is a "breakthrough" if it produces at least one of:
1. **Steeper alpha** than baseline (more capability per token)
2. **Earlier ICL emergence** (reverse string / sum mod 256 at lower compute)
3. **New emergent capability** (model does something it couldn't do with baseline data)

If no avenue meets these criteria, the negative result is still valuable: it constrains the self-play hypothesis and informs the next cycle.
