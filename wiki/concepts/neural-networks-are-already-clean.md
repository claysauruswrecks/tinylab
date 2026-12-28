---
title: Neural Networks Are Already Clean — Interpretability, Recursive Generalization, and Reception
created: 2026-12-27
updated: 2026-12-27
type: concept
tags: [interpretability, mechanistic-interpretability, superposition, polysemanticity, sae, recursive-generalization, monosemanticity, neuron-audit, ai-research]
sources: [raw/articles/neural-networks-already-clean-report-2026.md]
confidence: high
related: [forward-only-pretraining-noise-speedrun, relay-forward-only-pretraining, frontier-repetition-suppression]
---

# Neural Networks Are Already Clean — Interpretability, Recursive Generalization, and Reception

**Nick Cammarata** (Goodfire), *"Neural Networks Are Already Clean"* ([already-clean.goodfire.com](https://already-clean.goodfire.com), published 15 Oct 2026, revised 30 Oct 2026): an informal research essay arguing that the field's canonical evidence for polysemanticity and superposition **was misread** — driven by weak tools, older architectures, and incomplete analysis. What looked like arbitrary packing was mostly **recursive generalization** (related offshoots), "which is much less concerning": "We can study networks directly, instead of first untangling them. Neural networks are already clean." Source: user-provided report (doc 14, 2026-12-27); essay, reception, and companion paper all verified verbatim against primary sources. This is the interpretability-side companion to [[forward-only-pretraining-noise-speedrun]] and [[relay-forward-only-pretraining]].

## Thesis

- **Two approaches to mechanistic interpretability**: (1) rapid *normal science* on the network itself — neurons, circuits, data flow, agentic-scale experiments; (2) extracting hypothesized features with ever-sophisticated reconstruction objectives. The field began with (1) and fell back to (2) because networks "seemed to be tangled knots."
- **Superposition as a learning principle**: "when a neural network runs out of neurons, it stops grouping related things together and instead begins folding unrelated things together, simply because they don't interfere" — the knot metaphor; SAEs are the tool to unfold the knot.
- **The re-read**: superposition was the wrong explanation for InceptionV1 — architectural problems made later layers overflow, and weak tools amplified it. With ordinary improvements and **no change to model size or training data**, 99–100% of InceptionV1 last-layer neurons are easily interpretable.
- "Across hundreds of cases like these, nothing shook my belief in superposition. It just kept moving." (The essay is not anti-superposition in general — see the geometric-vs-principle distinction below.)

## Key numbers (verified verbatim against the essay)

| Claim | Numbers | Notes |
|---|---|---|
| InceptionV1 last-layer legibility ladder | ~5% (Cammarata's recollection, era tools) / ~0% (others, e.g. Gorton's estimate) → ~50% with better tools on the same net → ~70% retrained with modern regularization → **~99% same-size ConvNeXt** | Essay: "In the ConvNeXt of the same size, it's about 99%." The report's "parameter-matched ConvNeXt" claim is **correct** — this session's earlier "ConvNeXt vs InceptionV1 naming error" flag was itself wrong and is retracted here |
| Qwen3-32B preliminary audit | ~90% of neuron poles one primary job; ~7% two related jobs; ~2–4% not yet understood | Essay's own caveats: threshold-dependent; considering only strong activations "closer to 97% non-arbitrary mixtures, but these are relatively small samples"; similar results "up to trillions of parameters, like Kimi K3" (future paper) |
| OpenAI automated interpretability (2023) | ~1.7% of neurons legible | "Language Models Can Explain Neurons in Language Models" (Bills, Cammarata, Mossing et al.); essay: "about 1.7% of neurons interpretable by our most generous measure"; Cammarata "started" the project |
| Towards Monosemanticity (2023) | median neuron scored 0 on a 14-point rubric | Report's "near zero median rubric scores" consistent |
| Scale test | InceptionV1-architecture versions across a 300× size range "broadly legible at every scale"; DINOv2 (arXiv 2304.07193) at 10×+ has more pose neurons but "many of them are still generalized" | Generalization persists with scale; smaller models cover coarser concepts rather than folding unrelated things |

## Canonical examples re-read (verified)

- **Cat-faces / car-fronts neuron** → shared **V-shape** pattern ("a V versus an O" at the poles); interpreters biased toward noun-groups; neurons are "better understood as a verb than a noun"; tests: shinkansens, pool tables. (Essay's car-neuron ID: 4c:447, assembled from 4b car-part neurons.)
- **Zoom In superposition circuit (2019, Olah & Cammarata)**: car feature "spreading" to dog neurons — re-read as ordinary generalization/composition; "nothing reads that combination"; "no one has published a second circuit with the right shape."
- **iy → diy → "do it yourself"** — the recursive-generalization example; first hinted as "conjoined features" in Multimodal Neurons (Distill 2021).
- **Geology neuron → Cesium JS library; enemy neuron → Russian poem about enemies; Srinivasen neuron → UniProt.**
- **Colorado neuron**: commas store a running summary of Colorado context ("**summary motif**" — attention collects on punctuation); steering → model wants to go hiking; strongest after "green chile."
- **Health-SEO-spam-sign neuron**: needed a broader dataset. **"pr" neuron**: Base64 URLs + Bengali — decode/translate → "pr" words.
- **Weak activations**: Trump neuron (MAGA hats), Titanic neuron (voyages, steam engines; its "unrelated jobs" = detecting "boat" comes next — the tool only looked backward).
- **Long-context neurons** looked polysemantic because early analysis used only ~2 paragraphs of context.

## Recursive generalization vs superposition

- Generalization groups similar things (local prediction); superposition groups unrelated things (non-local prediction). "Superposition is the one the field bet on and, until recently, so did I. But I now think recursive generalization was basically right."
- "Generalization is fractal" — explanations can zoom in recursively.
- **The geometric-vs-principle distinction** (decisive for the debate): "more features than dimensions" is geometry — even monosemantic nets satisfy it via composition. The essay targets the *learning principle* (packing unrelated things); an appendix addresses the geometric reading.
- Five candidate causes of apparent polysemanticity ("Superposition of the Gaps"): bad tools, bad explanations, bad learning, recursive generalization, superposition. Tool-error examples: SwiGLU double-negative regime, unread saliency knob, feature-viz reward hacking.

## Reception and objections (verified)

Sources: reactions page ([alreadyclean.novcog.us.com/reactions](https://alreadyclean.novcog.us.com/reactions)) + coverage article ([smallaimodel.substack.com](https://smallaimodel.substack.com/p/are-neural-networks-already-clean)); LessWrong counter-post: "Neural networks are not already clean."

- **Neel Nanda** (DeepMind, formerly Anthropic): "I still think superposition is real and this work doesn't really affect my cruxes"; also "not a significant update to the big picture of interpretability." Residual-stream representational superposition very likely; LMs hold more facts than neurons; weak activations probably carry superposed info; vision results may not transfer; essay defines monosemantic too loosely (he conceded this is "fair" in discussion); credited neuron-based attribution graphs; agentic neuron interpretation underexplored. Crossposted to LessWrong (top comment).
- **Leo Gao** (scaled SAEs to GPT-4): people over-updating; "if you can't simulate a neuron you haven't really explained it"; longer post in works. Cammarata: could be convinced otherwise on simulation scores; Curt Tigges agreed Gao was right.
- **Liv Gorton** (whose InceptionV1 work the essay cites; 15-post thread): superposition is a claim about **geometry** (more features than dimensions), not unrelated concepts sharing a neuron; recursive generalization describes learning dynamics and doesn't compete with superposition; cited a Transluce paper. Cammarata's reply: the features framing is too flexible; the car-to-dogs circuit is ordinary generalization; offered to review her post.
- **Stephen Casper** (Harvard Kennedy School): "Understanding 90% of the behavior of 90% of neurons does not translate to understanding 81% of the network"; "hype until further notice"; Goodfire has a history of overhyping.
- **Daniel Filan**: questioned confidence it's a breakthrough; interpretability results have looked good before. **Jake Mendel**: few empirical results; history of overclaiming.
- **Eight ranked objections** (coverage article): (1) argues against a version of superposition the theory doesn't need (geometric point); (2) facts outnumber neurons — Cammarata's answer: weak activations are ablatable, memorization is local; (3) who checks the agents — labels produced/graded by AI agents, no rigorous public definition of "interpretable"; (4) neurons aren't the network (Casper's 90%×90%; HN: what if the unexplained 2–4% are the important hubs; Thane Ruthenis: reimplement InceptionV1); (5) it isn't new (Transluce's Arora et al.; activation atlas; polytope paper; Adam Scherlis 2024; Tigges acknowledged Transluce); (6) hype/conflict of interest (Goodfire's commercial stake; Casper, Alex Gibson, HN); (7) paper not out (90% preliminary and threshold-dependent); (8) alignment relevance (Yudkowsky, Roko Mijic, David Manheim, Jan Kulveit: readable neurons ≠ global guarantees; Holly Elmore: interpretability could accelerate capabilities).
- **Cammarata's stated confidence**: ~98% there is good news; ~60% that simple methods go all the way; the essay's ~85% figure is a different question ("nearly everything comes from generalization"); companion paper "maybe a few weeks" (published 10 Nov 2026); on alignment: too early to say.
- **The central untested claim** (coverage article, "The question the evidence cannot answer"): recursive generalization is a claim about **history** — how a neuron came to do what it does. Everything released shows neurons at end of training; narrowing, reuse, shared weights, and capacity pressure are all compatible with the same endpoint, including the superposition story the essay sets out to replace. Distinguishing them requires measurements **during training**; neither the essay nor the critics have run such an experiment.

## Companion paper: "Neurons as an Interpretable Basis" (verified)

Tigges, Kowal, McGrath, Lewis, Cammarata (Goodfire), [goodfire.com/research/neurons-as-an-interpretable-basis](https://www.goodfire.com/research/neurons-as-an-interpretable-basis), **10 Nov 2026** (the report listed it as "expected" — outdated). Studies **Qwen3.6-35B-A3B**; a "neuron" = MLP hidden unit after SiLU. Three properties:

1. **Neurons are already functionally sparse** — ablating the 92.2% weakest MoE neuron activations per forward pass (top-320 of 4,096 routed neurons, router-weighted; p97/p3 extremes kept) gives a sparse model very close to the original: only **1.2–2.2 pt** log-likelihood degradation without generated reasoning. A light fine-tune (**<0.001%** of original pretraining+post-training; 91M SFT + 9M RL tokens) restores full reasoning performance.
2. **Few semantic groupings (modes)** — the majority of neurons have one mode, or a single overwhelmingly causally significant mode.
3. **Agent-driven neuron descriptions work** — natural-language descriptions let a judge model predict firing at **95% accuracy** vs random text; the description simulates token-by-token behavior, recovering **73%** of restorable ablation damage; it writes text that drives firing stronger than anything in a 10B-token corpus.

Example neurons: Turkish 'ne' ('what', layer 0); Czech 'Ne' / 'Neuro Camp' (layer 39); Serbo-Croatian 'Ne' = 'not' (layer 38).

## Report vs sources — discrepancies and corrections

1. **ConvNeXt ~99% — VERIFIED** (essay says ConvNeXt explicitly). This session's earlier flag of a "naming error" was wrong; retracted.
2. **"Two tracks"** (report §4): the Noise repo has **three** tracks — validation loss, speedrun to target (4.2 → later 3.5), open architecture (doc 12 verified). The report omits the open-architecture track.
3. **"Relay ... Explicitly inspired by ideas in the Cammarata essay"**: PR #20 makes **no** Cammarata/essay mention. The verified inspiration is @spicylemonade's Boost→Cut (17 Oct 2026: "Inspired by Nick Cammarata's interpretability essay ... 2.3x speedup"). The essay influenced Noise-track work; the Relay PR itself does not cite it.
4. **"technical companion paper expected"**: published 10 Nov 2026 (above).
5. **Unverified minor report details**: the "GPT-4 to explain GPT-2 neurons" model pair (essay names the project + 1.7% but not the pair); the "4e:55" neuron ID for the cat/car example (essay's verified car-neuron ID is 4c:447); "block-sparse featurizers."
6. **Relay numbers consistent within rounding**: report "3.704 in 2.5 min" = PR #20's 149 s; "Boost→Cut 3.945 in 7.6 min" vs PR's 3.9465 @ 460 s (7.7 min) — matches doc 13's flagged rounding.

## Verification status (2026-12-27)

| Item | Status |
|---|---|
| Essay text, thesis, ladder, examples, Qwen3-32B audit, OpenAI 1.7%, Monosemanticity 0/14, DINOv2-at-scale | ✓ verified verbatim (essay cache) |
| Essay dates (published 15 Oct 2026, rev. 30 Oct 2026) | ✓ verified |
| Reception quotes + 8 objections + Cammarata answers | ✓ verified (reactions page + coverage article caches) |
| Companion paper (authors, date, all numbers, example neurons) | ✓ verified (goodfire research page cache) |
| arXiv 2304.07193 (DINOv2), 2504.14218 (Repeat Curse, v3) | ✓ API-verified |
| Relay-inspiration attribution | ⚠ report overstates; PR #20 silent (see corrections #3) |
| GPT-4/GPT-2 pair; "4e:55"; block-sparse featurizers | ⚠ not independently verified |

## Relevance to tinylab

1. **The geometric-vs-principle distinction matters for SAE work**: [[frontier-repetition-suppression]] uses SAE repetition features (2504.14218). Gorton/Nanda's point: "more features than dimensions" is compatible with monosemantic neurons — SAE feature counts do not settle the superposition question. When auditing repetition features, record whether the claim is geometric or about learning dynamics.
2. **The untested historical claim is an experiment tinylab can run**: track neuron semantics across training checkpoints. Recursive generalization predicts local, followable growth; superposition predicts non-local jumps. tinylab's periodic-snapshot discipline (every 100 steps) already captures what is needed.
3. **The companion paper's ablation protocol is a reusable neuron-audit method**: router-weighted top-K activation sparsification + fine-tune-to-restore applies directly to tinylab MoE families (cosmos-moe, block-routed-moe) as a "what do we actually need" measurement.
4. **Judge-model firing prediction (95%)** is a cheap automated neuron-audit tool: generate natural-language descriptions, score predictive power against random text.
5. **"Neurons are verbs, not nouns"**: when auditing tinylab neurons, describe the distinction a neuron draws (V vs O), not the noun-group it fires on — the essay identifies noun-group framing as the biggest source of misattributed polysemanticity.
6. **Direct-vs-SAE comparison is an open empirical question** (report §6.4): the essay claims many SAE features are near-copies of neurons; testable on tinylab models by comparing neuron-level and SAE-level circuit reconstructions.

## See Also

[[forward-only-pretraining-noise-speedrun]] · [[relay-forward-only-pretraining]] · [[frontier-repetition-suppression]]
