# Whitepaper Refactor: FastSimCoT Research Paper

**Goal:** Refactor the FastSimCoT whitepaper to meet frontier AI research standards — novel innovation clearly explained from high-level concepts down to exhaustive low-level implementation details, written in clear Simplified Technical English.

**Architecture:** Three serial subagent phases. Phase 1 reviews against source code. Phase 2 rewrites the paper. Phase 3 verifies accuracy and STE compliance.

**Tech Stack:** Python, markdown, ASD-STE100 simplified technical English.

---

## Phase 1: Deep Architectural Review

**Why:** The current whitepaper is shallow. It lacks rigorous architectural analysis, correct parameter counts, accurate training dynamics, and proper comparison methodology. A thorough review against source code and training logs is required before rewriting.

**Task:** Review the current whitepaper against the actual source code and training logs. Identify every factual error, every missing detail, every section that needs expansion.

**Files to read:**
- `/Users/couchetard/openagent-workspace/private/littlemachines/docs/whitepaper_fastsimcot.md` (current paper)
- `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/model/fast_simcot_model.py` (FastSimCoT source)
- `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/model/simcot_model.py` (SimCoT source)
- `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/model/lotus_model.py` (Lotus source)
- `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/model/coconut_model.py` (Coconut source - baseline)
- `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/model/codi_model.py` (Codi source)
- `/Users/couchetard/openagent-workspace/private/littlemachines/scripts/train_fastsimcot_v3.py` (v3 training script)
- `/Users/couchetard/openagent-workspace/private/littlemachines/scripts/train_fastsimcot_v4.py` (v4 training script)
- `/Users/couchetard/openagent-workspace/private/littlemachines/wandb-data/fastsimcot_v3.log` (v3 training log)
- `/Users/couchetard/openagent-workspace/private/littlemachines/wandb-data/fastsimcot_v4.log` (v4 training log)
- `/Users/couchetard/openagent-workspace/private/littlemachines/wandb-data/simcot_math_ls0.05.log` (SimCoT + LS log)

**Review Criteria Checklist:**
1. Parameter count accuracy — verify against `stored_params()` method in each model
2. Architecture diagram correctness — verify against actual model structure
3. Training dynamics accuracy — verify against actual log data (val_loss at each milestone)
4. Throughput numbers accuracy — verify against actual run summaries
5. Missing sections — identify what frontier papers include that this paper lacks (e.g., ablation studies, statistical significance, theoretical analysis, limitations)
6. Hyperparameter justification — does the paper explain WHY each choice was made?
7. Error analysis — does the paper discuss what went wrong and how it was fixed?
8. Comparison fairness — are all models compared on equal footing?
9. STE compliance — check for jargon, passive voice, marketing language
10. Novelty claim — does the paper clearly articulate what is novel vs what is borrowed?

**Output:** Write findings to `/Users/couchetard/openagent-workspace/private/littlemachines/.hermes/plans/whitepaper_refactor_review_notes.md`. Include:
- Section-by-section critique
- List of factual errors with corrections
- List of missing content with recommendations
- Recommended paper structure for the rewrite

**Constraints:**
- Read ALL files listed above before writing findings
- Do not assume any numbers — verify against source and logs
- Be specific about line numbers in source files
- Note every instance of vague language or unsupported claims

---

## Phase 2: Complete Paper Rewrite

**Why:** Phase 1 review will reveal all gaps and errors. Phase 2 will produce a complete, frontier-quality paper.

**Task:** Rewrite the entire whitepaper based on Phase 1 review findings. The paper must meet frontier AI research standards.

**Input:** Read `/Users/couchetard/openagent-workspace/private/littlemachines/.hermes/plans/whitepaper_refactor_review_notes.md` for the review findings. Read all source files and training logs for ground truth.

**Requirements for the rewrite:**

### Paper Structure (follow this exactly):
1. **Title and Abstract** — One paragraph, under 250 words. State the problem, the solution, and the key results.
2. **Introduction** — Context (why structured memory matters for reasoning), gap in existing work (AMX v0 collapse, SimCoT inefficiency), contribution statement (FastSimCoT: single-path, 1000x better, 185k tok/s).
3. **Related Work** — SimCoT, Lotus, AMX v0, Coconut, Codi. For each: architecture summary, parameter count, throughput, limitations. Use a comparison table.
4. **FastSimCoT Architecture** — This is the core section. Must include:
   - High-level overview with architecture diagram (ASCII art)
   - Detailed component breakdown: embedding, SWA blocks, GRU cell, readout, normalization
   - Mathematical formulation of each component
   - Parameter count derivation with exact formulas
   - Comparison to SimCoT (side-by-side structural comparison)
   - Why single-path works (theoretical intuition)
5. **Training Methodology** — Dataset, hyperparameters, training loop, loss function, evaluation protocol. Explain WHY each choice was made.
6. **Experimental Results** — Performance comparison table, training dynamics plots (describe in text), ablation study (v3 vs v4), statistical significance.
7. **Analysis and Discussion** — Speed vs intelligence trade-off, parameter efficiency, L3 cache analysis, limitations of the approach, failure modes observed.
8. **Conclusion** — Summary of contributions, practical implications.
9. **Future Work** — Specific, actionable next steps.
10. **Appendix** — Model files, reproduction commands, full training logs.

### Writing Standards:
- Use ASD-STE100 simplified technical English (active voice, short sentences, no jargon without definition)
- Every claim must be backed by a number or a citation
- No marketing language ("powerful", "seamless", "cutting-edge")
- Define all acronyms on first use
- Use tables and lists for comparisons
- Include mathematical notation where it clarifies, not where it obscures

### Content Requirements:
- Include the actual GRU cell equations
- Include the SWA attention mechanism description
- Include the readout computation
- Include the full parameter count breakdown
- Include the training loss progression curves (described in text)
- Include error analysis (what went wrong during development, how it was fixed)
- Include the mode collapse diagnosis and fix (label smoothing)
- Include the dtype constraint (bf16 stalls on CPU, fp32 required)

**Output:** Write the complete paper to `/Users/couchetard/openagent-workspace/private/littlemachines/docs/whitepaper_fastsimcot.md` (overwrite).

**Constraints:**
- Do not invent any numbers — use only verified data from source and logs
- Do not claim novelty for ideas that exist in SimCoT/Lotus/Coconut
- Be honest about limitations and open questions
- Write in clear, direct English — no fluff, no filler
- Every section must have substance — no empty paragraphs

---

## Phase 3: Verification and STE Compliance

**Why:** Phase 2 produces the rewrite. Phase 3 verifies every claim against source code and training logs, checks STE compliance, and ensures no fabricated data.

**Task:** Verify the rewritten paper against ground truth. Check every number, every claim, every equation.

**Files to read:**
- `/Users/couchetard/openagent-workspace/private/littlemachines/docs/whitepaper_fastsimcot.md` (rewritten paper)
- `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/model/fast_simcot_model.py`
- `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/model/simcot_model.py`
- `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/model/lotus_model.py`
- `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/model/coconut_model.py`
- `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/model/codi_model.py`
- `/Users/couchetard/openagent-workspace/private/littlemachines/scripts/train_fastsimcot_v3.py`
- `/Users/couchetard/openagent-workspace/private/littlemachines/scripts/train_fastsimcot_v4.py`
- `/Users/couchetard/openagent-workspace/private/littlemachines/wandb-data/fastsimcot_v3.log`
- `/Users/couchetard/openagent-workspace/private/littlemachines/wandb-data/fastsimcot_v4.log`
- `/Users/couchetard/openagent-workspace/private/littlemachines/wandb-data/simcot_math_ls0.05.log`

**Verification Checklist:**
1. **Parameter counts** — Verify every parameter count in the paper against `stored_params()` output
2. **Throughput numbers** — Verify every throughput number against training log summaries
3. **Val loss values** — Verify every val loss value against training logs
4. **Architecture diagrams** — Verify ASCII diagrams against actual model structure
5. **GRU equations** — Verify GRU equations against actual GRU cell implementation
6. **Readout computation** — Verify readout equations against actual readout layer
7. **Training hyperparameters** — Verify every hyperparameter against training scripts
8. **Dataset name** — Verify dataset path and name
9. **STE compliance** — Check for passive voice, marketing language, undefined acronyms, long sentences, phrasal verbs, nominalization
10. **Factual accuracy** — No fabricated numbers, no invented claims, no misattribution of ideas

**Output:** Write verification report to `/Users/couchetard/openagent-workspace/private/littlemachines/.hermes/plans/whitepaper_refactor_verification.md`. Include:
- Pass/fail for each checklist item
- Specific corrections needed (with line numbers)
- STE violations found (with examples and suggested fixes)
- Overall quality assessment

**Constraints:**
- Do not skip any checklist item
- Be specific about errors — include exact text and exact correction
- If a claim cannot be verified from source code or logs, flag it as unverified
- Check STE rules: active voice, ≤20 words per sentence, no phrasal verbs, no marketing adjectives
