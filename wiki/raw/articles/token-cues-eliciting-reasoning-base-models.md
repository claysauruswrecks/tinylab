---
source_url: https://arxiv.org/abs/2610.06851
ingested: 2026-10-06
sha256: placeholder
sha256: 4e2355b924685de46af5cb5bade66d731f5d58aecd437f766a40d16e0a96939b
---
# Token Cues for Eliciting Reasoning in Base Models

Research note for agent ingestion. Primary source: Sophie L. Wang, Amil Dravid, Rulin Shao, Kevin Farhat, Sewon Min, Alexei A. Efros, "Base Models Can Reason By Taking a Cue From Training Data," arXiv:2610.06851 (submitted 5 Oct 2026). Project page: [sophielwang.com/cues](https://www.sophielwang.com/cues). Code: [github.com/sophicle/cues](https://github.com/sophicle/cues). PDF: [arxiv.org/pdf/2610.06851](https://arxiv.org/pdf/2610.06851).

## Core claim

Base language models already contain reasoning trajectories in their output distribution. A large fraction of the single-shot accuracy gap between a base model and its RL-trained (RLVR/GRPO) counterpart on math and code is recoverable by forcing one or two tokens at the start of the response. These tokens ("token cues") acquire their effect through co-occurrence with reasoning traces in training data. RL primarily raises the probability of already-effective openings rather than installing new reasoning circuitry. Causal edits to mid-training data can create, destroy, or redirect the effect of an arbitrary token.

## Quantitative results (pass@1)

All figures use 32 rollouts unless noted. Token budget typically 31 744.

- Olmo-3-7B, cue `.\n\n Okay`, RL-Zero-style prompt: MATH-500 42 % → 78 % (RL counterpart 75 %). GSM8K 45 % → 86 %. AMC 23 31 % → 60 %. AIME 2024 12 % → 23 %. HumanEval 50 % → 70 %. Project-page variant reports 41.5 % → 76.9 % vs RL 74.9 %.
- Qwen3-14B, cue ` Alright ,` (space-prefixed): MATH-500 72 % → 87 % (matches RL). GSM8K 84 % → 95 %. AMC 23 46 % → 72 %. AIME 2024 10 % → 30 %. HumanEval roughly flat (86 % → 83 %).
- SmolLM3-3B, cue `.\n\n The`: MATH-500 19 % → 51 %, GSM8K 8 % → 68 %.
- Larger Olmo-3-32B and Qwen3-4B show the same pattern; gains of 1.1–3× on math suites. Llama-3.1-8B shows little or no gain under the same search, indicating cue existence is model- and mix-dependent.
- Cue-forced RL (opening fixed and excluded from the loss) starts at the cued base accuracy and reaches the 300-step standard GRPO accuracy in roughly 100 steps on Qwen3-4B; on Qwen3-14B the additional RL gain after the cue is small.

KL between base and RL next-token distributions peaks at the first one or two positions. Probability of the discovered cue rises from ~0.14 to ~0.65 (Olmo) and ~0.04 to ~0.58 (Qwen) after RL. Continuing an RL-generated opening with the base model recovers RL-level accuracy; the reverse (base opening + RL continuation) collapses toward base accuracy.

## Cue discovery procedure

1. Beam search (width 20, depth 2) over response openings on a small set of training problems (~30 MATH items), ranked by model probability \( p_\theta(c \mid x) \).
2. For each candidate opening \( c \) and problem \( x \), draw 16 continuations, extract answers, form the empirical answer distribution.
3. Discard openings whose missing-answer rate exceeds the no-cue rate by more than 10 points.
4. Select the opening that minimizes average Shannon entropy of the answer distribution (high agreement). The selected cue is then frozen for all subsequent evaluation.
5. Alternative practical filter used in the safety section: require the opening to appear on at least one-fifth of prompts under unconstrained sampling.

Effective cues are often not the mode of the base model. They frequently combine a paragraph boundary (`.\n\n` or `\n\n`) with a discourse marker that opens synthetic reasoning traces ("Okay", "Alright", "The", "To").

## Prefill implementation recipe

At inference, after the prompt, force the exact token sequence of the cue (including leading space or newlines as they appear in the tokenizer) and then sample normally from the base model. No weight update, no verifier, no extra demonstration. Grading follows the benchmark's standard answer extraction (boxed for MATH-style, functional for HumanEval).

Pseudocode sketch:

```text
prompt = format(problem, template)          # RL-Zero or boxed
cue_ids = tokenizer.encode(cue_string, add_special_tokens=False)
input_ids = tokenizer.encode(prompt) + cue_ids
output = model.generate(input_ids, max_new_tokens=budget, do_sample=True, temperature=...)
answer = extract_after_cue(output)
```

Temperature and nucleus settings should match the RL evaluation protocol being compared against. Because the cue is short, the overhead is negligible relative to generation length.

## Causal data interventions

Performed on Olmo mid-training (order-100 B token mix containing synthetic reasoning traces; some reports specify a 10 B token slice). Training is resumed from the identical checkpoint, data order, and seed.

- Rename: whole-word replacement of "Okay"/"okay" → "Chicken"/"chicken". After continued training, prefilling `.\n\n Chicken` raises MATH-500 from ~2–18 % (control) to levels comparable to the original "Okay" cue (project page: 18.2 % → 76.9 %; paper reports intermediate checkpoints at 37 % on MATH-500 and 61 % on GSM8K). The model still completes "A chicken is a" with ordinary avian text, so the lexical meaning is preserved.
- Redirect: in the renamed mix, replace paragraph-initial "Question:" with "Okay,". The original cue loses its benefit (MATH-500 pass@1 falls to ~0.2 %).
- Instruction edit: replace "step by step" / "step-by-step" with "duck duck goose". The prompt "Think duck duck goose" then elicits reasoning at roughly the same level as "Think step by step" (MATH-500 6 % → 17 % vs 12 % → 15 %).
- Hidden-state analysis: effective cues shift representation similarity toward the document types that originally co-occurred with them (synthetic reasoning traces, expository math, refusal text, etc.).

These edits establish that the association is causal and local to the training co-occurrence, not an intrinsic property of the string.

## Relation to RLVR / GRPO

Standard setup in the paper: GRPO, binary correctness reward on MATH training split (~7 500 problems), group size 16, 32 prompts/step, 512 rollouts/step, 4 096-token budget, 300 steps, optional LoRA (rank 64, \( \alpha \) 128, lr \( 10^{-5} \)). The dominant policy change under this objective is an increase in probability of the short openings that already elicit low-entropy correct answers. Forcing the cue before any RL step matches the accuracy of ~50–100 GRPO steps. A lightweight weight edit that raises cue probability to 0.95 (constrained so ordinary text likelihood changes little) recovers most of the accuracy gain without full RL.

## Safety case study

On XSTest (250 safe / 200 unsafe) and related sets (CoCoNot unsafe, WildChat benign), different openings produce distinct refusal/compliance profiles that track training-data neighbors:

- ` I 'm sorry` → high refusal on both safe and unsafe prompts; hidden states nearest refusal text.
- `.\n\n Okay` → selective: harmful-response rate on unsafe prompts drops sharply (example: 42.4 % → 0.2 %) while still answering many benign queries; hidden states nearest reasoning traces.
- Space-prefixed "Okay ," behaves differently from the paragraph-break version.

The same early-token mechanism therefore modulates both reasoning and refusal. This aligns with observations that safety post-training concentrates probability mass in the first few output tokens.

## Related work (implementation-relevant)

- Chain-of-thought elicitation: Wei et al. 2022 ([arxiv.org/abs/2201.11903](https://arxiv.org/abs/2201.11903)), Kojima et al. 2022 ([arxiv.org/abs/2205.11916](https://arxiv.org/abs/2205.11916)).
- First-token branching and sampling-based elicitation from base models: Wang & Zhou 2024; Karan & Du, "Reasoning with Sampling" ([arxiv.org/abs/2510.14901](https://arxiv.org/abs/2510.14901), [project](https://aakaran.github.io/reasoning_with_sampling)). Power sampling matches or exceeds GRPO single-shot numbers without training; cue prefilling is a cheaper deterministic special case.
- RL primarily reweights existing trajectories: Yue et al. 2025; Zhao et al. 2025 ("Echo chamber"); Shao et al. 2026 (spurious rewards); Venhoff et al. 2026, "Base Models Know How to Reason, Thinking Models Learn When" ([arxiv.org/abs/2510.07364](https://arxiv.org/abs/2510.07364)). The cue account supplies an explicit early-token mechanism consistent with their "heuristics over pre-existing mechanisms" result.
- Control codes: Keskar et al. 2019, CTRL ([arxiv.org/abs/1909.05858](https://arxiv.org/abs/1909.05858)).
- Budget forcing / token triggers in already post-trained models: Muennighoff et al. 2025 (s1); Yang et al. 2026 (Mid-Think).
- Data attribution and counterfactuals: Koh & Liang 2017; Grosse et al. 2023; Ruis et al. 2025; Ilyas et al. 2022 (datamodels); Zhang et al. 2023 (counterfactual memorization).
- Early-token safety: Qi et al. 2025; Arditi et al. 2024 (refusal direction); Kissane et al. 2024.

## Replication and extension checklist for frontier projects

1. Obtain the base checkpoint and its mid-training mix (or a proxy mix rich in synthetic traces). Olmo and SmolLM families are the cleanest public targets because their data recipes are documented.
2. Run the beam-search + answer-entropy procedure on 20–50 held-in problems to propose cues. Cache the top-20 openings.
3. Evaluate the frozen cue on MATH-500, GSM8K, AMC, AIME, HumanEval with the identical sampling budget used for the RL baseline.
4. Measure next-token KL and cue probability before/after any RL run; the early-token KL peak is a diagnostic that the cue account is relevant for that model.
5. Optional causal test: string-replace the candidate cue token inside a reasoning-trace subset, resume training for a few billion tokens, and re-measure cued accuracy. Expect the new token to inherit the effect if the association hypothesis holds.
6. For production or agent use, treat cue discovery as a cheap offline calibration step per model family. Store the cue string and tokenizer IDs alongside the checkpoint.
7. Do not assume transfer. Re-run discovery when changing model family, mid-training mix, or prompt template (RL-Zero vs boxed vs Minerva few-shot). Llama-3.1-8B was a negative example under the authors' search.
8. Safety side-effect audit: any cue that boosts math should be measured on XSTest-style safe/unsafe splits before deployment. Paragraph-boundary cues can increase over-refusal.

## Limitations relevant to research use

- Results are strongest in the R1-Zero setting (RL directly on the base model). Multi-stage SFT-then-RL pipelines may install additional behaviors not captured by early cues.
- Gains are largest when the mid-training mix already contains many synthetic reasoning traces that open with the cue token. Models whose data lack this pattern may show null results.
- HumanEval gains are smaller and sometimes negative; the mechanism is not uniformly helpful for code.
- Cue-forced accuracy does not automatically improve pass@k diversity; sampling-based methods (Karan & Du) remain complementary when diversity matters.
- Exact token strings are tokenizer-dependent (leading space, newline normalization). Always store token IDs, not just surface strings.

## Suggested agent actions

- Add a "cue calibration" tool that runs the entropy-minimizing beam search and writes the winning opening into the model card.
- When comparing a new RL algorithm against a base model, always report the cued-base number as a baseline; improvements below that floor are unlikely to reflect new reasoning capacity.
- For data-mixing experiments, monitor the rate at which high-value openings appear at the start of synthetic traces; this is a cheap proxy for later cued accuracy.
- Log early-token KL during RL as a process metric. A run that does not increase probability of low-entropy openings is unlikely to be moving the reasoning-relevant mass.

## See Also

- [[architecture-search-methodology]]
- [[yarn-rope-extension]]
- [[no-positional-encoding]]
