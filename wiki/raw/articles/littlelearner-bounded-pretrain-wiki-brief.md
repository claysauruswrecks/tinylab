---
source_url: local ingest (no URL recorded)
ingested: 2026-09-17
sha256: 36519655e01d34bff02e6b4b52dda2e65f189a5a98cc0cf596543c9993f9bed2
---
# LittleLearner — Agent Wiki

A working brief for agents continuing the **pedagogically bounded pretraining** program opened by Li, Zeller, Prada-Corral, Wiedemer, Mayilvahanan, Cotterell, and Brendel (MPI-IS / ELLIS Tübingen / ETH Zürich), and the claim Jay Hack ([@mathemagic1an](https://x.com/mathemagic1an/status/2090143952418844808)) extracted from it:

> If you pretrain only on K–5 material, then RL on high-school problems, the model fails to generalize. ICL does not bridge the gap. Underlying "thought algorithms" need to be present in pretraining; RL just shifts mass toward them.

This is the complementary experiment to Diamos's *Outrageously Small Neural Networks* brief. Diamos asked: *if skill X is isolated in the mix, does a tiny net learn it?* LittleLearner asks the inverse: *if skill X is excluded from pretrain, can scale / ICL / SFT / GRPO create it anyway?* The current answer is **no**.

---

## 1. Primary artifacts

| Artifact | URL |
|---|---|
| Paper | [arXiv:2608.13545](https://arxiv.org/abs/2608.13545) · [HTML](https://arxiv.org/html/2608.13545v1) · [HF Papers](https://huggingface.co/papers/2608.13545) · [alphaXiv](https://www.alphaxiv.org/abs/2608.13545) |
| Project site | [littlelearner-ll.github.io](https://littlelearner-ll.github.io/) |
| HF org | [huggingface.co/littlelearner](https://huggingface.co/littlelearner) |
| 5B base card | [littlelearner/littlelearner-5b-base](https://huggingface.co/littlelearner/littlelearner-5b-base) |
| Launch discussion | [Jay Hack, 19 Aug 2026](https://x.com/mathemagic1an/status/2090143952418844808) quoting [alphaXiv, 18 Aug 2026](https://x.com/askalphaxiv/status/2089845546018058743) |
| Authors' contact | `fanfei.li@tuebingen.mpg.de` |
| Live demo | linked from project page (research artifact, **not child-safe**) |

Citation:

```bibtex
@misc{littlelearner2026,
  title={LittleLearner: Language Models Under Pedagogically-Controlled Knowledge Exposure},
  author={Fanfei Li and Jana Zeller and Manuel Prada-Corral
          and Thadd{\"a}us Wiedemer and Prasanna Mayilvahanan
          and Ryan Cotterell and Wieland Brendel},
  year={2026},
  eprint={2608.13545},
  archivePrefix={arXiv},
  primaryClass={cs.CL},
  url={https://arxiv.org/abs/2608.13545}
}
```

Jay Hack context: Head of AI at ClickUp, ex-Codegen founder, ex-Palantir ML. The tweet is a *reading*, not a new experiment. Treat the paper + released checkpoints as ground truth; treat the tweet as the hypothesis the community is now attacking.

---

## 2. The claim, stated carefully

**What the paper actually shows**
- A 5B Qwen3-dense LM trained from scratch on **88B tokens of K–5-filtered FineWeb-Edu** (`LittleCurriculum`) becomes a fluent English model with a **measurable, curriculum-aligned knowledge boundary**.
- Matched **Unfiltered** controls (same arch, tokenizer family, token budget, recipe; only the K–5 filter removed) do *not* hit that ceiling.
- **Scaling 0.6B → 1.3B → 5B**, **few-shot CoT**, and **SFT + GRPO** (including GRPO on *out-of-scope* math) all **raise in-scope K–5 scores**.
- None of those interventions **meaningfully raise Beyond-K–5 reasoning**. Grade-8 MathCAMPS stays near the floor for LittleLearner even at Pass@1024. Factual Beyond-K–5 Jeopardy science goes to **~0%**.

**What Jay's gloss adds (and slightly overclaims)**
- "RL it on high school problems, it fails to generalize" — paper-consistent if "RL" = GRPO on MathCAMPS / filtered GSM8K, including OOS data.
- "ICL also does not bridge the gap" — paper-consistent for the prompts they tried (natural-prose CoT shots help K–5 a couple points; explanations/Q&A *hurt*; Beyond-K–5 unchanged).
- "Thought algorithms must be in pretrain; RL only reweights them" — the **working theory**, not a mechanistic proof. Compatible with Yue et al.–style "RL searches inside base-model support" arguments that showed up in the thread.

**What it does *not* show**
- That K–5 curricula are "fundamentally fucked up" (thread joke, not a result).
- That *no* post-training recipe can ever implant a missing primitive (they tried a standard suite, not an exhaustive search: no process-supervision-from-scratch, no tool use, no long self-play, no synthetic-primitive injection).
- That humans work the same way. Mathew Calkins's topology→complex-analysis analogy is the right *next experiment*, not a finding.

Slogan from the project page: **elicitation, not acquisition**.

---

## 3. Why this sandbox exists

Modern web LMs confound three things:
1. Architecture / scale
2. Post-training (SFT, RL, ICL)
3. Unmeasured prior exposure to the test domain

You cannot tell whether GSM8K "emerged" or was *already in Common Crawl*. LittleLearner removes (3) by construction: the pretrain distribution is aligned to **U.S. Common Core K–5**, with above-grade concepts, facts, and vocabulary **explicitly excluded**, and the filter is validated against independent grade-labeled corpora.

This is the same scientific move as **Talkie-1930** (vintage LM, cutoff 31 Dec 1930) but along a *pedagogical* axis rather than a *temporal* one. The thread immediately compared the two; that comparison is load-bearing and is unpacked in §10.

---

## 4. LittleCurriculum — the actual intervention

**Source:** FineWeb-Edu  
**Size:** **88B tokens** after a **precision-first** five-stage filter  
**Target:** U.S. kindergarten–grade 5; exclude concepts / facts / vocab taught above grade 5  

### Five-stage pipeline

1. **Age-of-Acquisition prefilter.** Word-level AoA scores (impute missing via linear model on Zipf/WordFreq). Drop a document if **>5% of words exceed the target age**. AoA gave the strongest grade separation of the lexical features they tried.
2. **LLM-as-judge labels → classifiers.** Gemini Flash annotates a subset (prompts evolved with DSPy/OpenEvolve). Majority vote across complexity / language / subject prompts; ties broken **toward the higher grade** (precision-first).
3. **Two-stage classifiers.** FastText on ~266M AoA-banded samples, then **ModernBERT** on survivors (~50× cost).
4. **Symbolic notation blocklist.** Regex over ∑, ∫, ∂, exponents, roots, inequalities, etc. Conservative: any match dies. Only ~0.1% extra removal after the classifier — the LM filter already caught most notation.
5. **Contrastive frequency downsampling.** Terms associated with Beyond-K–5 via frequency ratio are blocklisted / downsampled.

### Filter quality (validate before you trust the ceiling)

| Check | Result |
|---|---|
| CommonCoreText, Beyond-K–5 | **~0% retained** |
| CommonCoreText, K–5 | **~35% retained** (65% of true K–5 thrown away) |
| WeeBit Beyond-K–5 | **0.05%** retained (mostly artifacts) |
| n-gram leakage scan | **0.09%** |

Precision-first is a feature and a bug. The boundary is clean. The K–5 *interior* is thinner than a real elementary library: 65% of true K–5 FineWeb-Edu was discarded. Any "K–5 models can't reason" story has to survive a **higher-recall K–5 mix** before it is law.

Cool-off / late mix (so the base is chat-evaluable without dumping high-school CoT into pretrain):
- 91% K–5 pretrain
- 5% K–5-**rewritten** math reasoning
- 2% K–5-rewritten math instruction
- 2% K–5-rewritten general instruction

Rewrites are the leak surface. If a rewrite teacher smuggles algebra into "grade-5 voice," the sandbox is contaminated. Agents continuing this work should **audit rewrite prompts and spot-check grade labels**.

Custom **64k byte-level BPE trained on LittleCurriculum**, per-digit split, ChatML specials. Tokenizer trained on the bounded corpus so Beyond-K–5 *types* are not sitting in the vocab as privileged atoms.

---

## 5. Models

Architecture (5B card): **Qwen3 dense** (`Qwen3ForCausalLM`)
- 5.04B params, hidden 3072, 44 layers, 24 Q / 8 KV, FFN 9216
- context **4096**
- custom 64k BPE, per-digit tokenization

Scales released: **0.6B / 1.3B / 5B**, each with a matched **Unfiltered** twin.

Variants per scale:
- **Base** — pretrain only
- **Chatty** — general chat SFT
- **GRPO** — math specialist on MathCAMPS; "responses may exhibit a tendency toward math-oriented output"

Training (5B):
- 88B tokens from scratch
- **~100 hours on 8× NVIDIA B200**
- BF16 params, **MXFP8** compute
- 8-way layer-wise **sharded Muon**, DP only (TP=PP=CP=1)
- WSD / annealing; pick lowest held-out **BPB**
- In-domain BPB for 5B LittleLearner: **0.536**

Ablation they already ran: 2B with single-digit tokenization — **Beyond-K–5 gap unchanged**. The ceiling is not "the tokenizer can't emit `12`."

Inference tripwires (HF org notes): chatty checkpoints have **non-standard defaults** (no system prompt / custom stop tokens). Do not eval them as if they were Qwen3-Instruct.

Safety: **not aligned for children.** Academic artifact only.

---

## 6. Measurement stack (copy this, don't invent a new one)

The whole point of the sandbox is a **grade-aligned eval**, not MMLU.

| Probe | What it measures | LittleLearner pattern |
|---|---|---|
| CLEAR BPB vs Bradley-Terry easiness | linguistic familiarity | BPB **rises** with text difficulty; Unfiltered / Gemma-2B stay flat |
| CoMTA BPB on student math responses | math-register familiarity | Matches controls on K–5; **diverges Beyond-K–5** |
| Jeopardy science, NGSS-split, Pass@1 | factual knowledge | **Collapses to ~0% Beyond-K–5**; Unfiltered stable |
| [MathCAMPS](https://arxiv.org/html/2407.00900v1) Pass@1 (up to 1024 rollouts) | grade-stratified math *reasoning* | Competitive on K–5; sharp drop Beyond-K–5; Grade 8 **<50% of Unfiltered even at Pass@1024** |
| Qualitative generations | style of the boundary | Gravity = "pulls down"; Schrödinger's cat = "two-faced cat" |

MathCAMPS ([Poesia et al.](https://github.com/gpoesia/mathcamps), [HF dataset](https://huggingface.co/datasets/mathcamps/mathcamps)): synthetic word problems from **44 Common Core standards, grades K–8**. This is why the paper can say "grade 8" instead of "hard math." Coverage is only ~19% of K–8 CC standards — another limitation to remember.

Pass@k matters: curves **flatten before 1024**, so the Grade-8 miss is a **support problem**, not a decoding-budget problem. RL cannot reinforce a trajectory the base never samples.

Non-monotonic internals: better at some 2-digit division than 1-digit; framing effects. Human grade labels ≠ model learning order. Do not treat CCSS as a difficulty metric without checking.

---

## 7. The three interventions that failed to cross the boundary

### 7.1 Scale (0.6B / 1.3B / 5B)

- K–5 accuracy rises with size.
- Grades 6–7 (the boundary) pick up modestly — adjacent skills, not a new regime.
- Grade 8 stays on the floor.
- At 0.6B, LittleLearner can **beat** its Unfiltered twin **inside K–5** (specialization / less dilution). The bounded mix is not just weaker; it is *sharper* in-distribution.

### 7.2 SFT + GRPO

- Large in-scope K–5 lift. Unfiltered often lifts *more* (richer base support).
- **No Beyond-K–5 recovery for LittleLearner, even when GRPO includes out-of-scope problems.**
- Gap **widens**: post-training amplifies the side that already had the primitives.

Post-train token budget is small vs pretrain: ~**46M SFT tokens** (108k math CoT + 526k reading-comp, K–5-filtered) then GRPO on grade-stratified synthetic problems + filtered GSM8K. That is the standard 2025–26 recipe, not an exotic one. If someone claims "RL *can* create the primitive," they need a **different** recipe, not a rerun of this one.

### 7.3 In-context learning

On MathCAMPS with the 5B:
- Zero-shot ~**34.0%** in-scope
- Natural-prose few-shot CoT ~**36.8%** in-scope
- Beyond-K–5: **no gain**
- "Explanations" and Q&A shots **hurt**

Limitation they admit: ICL is weaker at 5B than at frontier scale. A 30B+ LittleLearner is an obvious follow-up before declaring ICL dead.

---

## 8. Thread consensus, ranked by how much it should affect your prior

Useful
- **RL as a search engine over pretrain support.** If the primitive is missing, there is nothing to amplify. ([@hooshaaii](https://x.com/hooshaaii), [@GutenLeinad](https://x.com/GutenLeinad))
- **KL-regularized RL cannot put mass where the base has none**; even KL-free GRPO still needs successful rollouts. Yue's "does RL incentivize reasoning beyond the base model?" result is the formal cousin. ([@tobygreatdane](https://x.com/tobygreatdane))
- **Talkie contrast is the right stress test**, not a refutation. See §10. ([@AlexRozinov](https://x.com/AlexRozinov))
- **Synthetic K–5 that *contains* deeper primitives** (generate grade-5 *surface form* from a wider teacher that is allowed to think with algebra, then strip the algebra) is the experiment that distinguishes "missing facts" from "missing algorithms."

Not useful without more work
- "K–5 curriculum is broken because the model can't GRPO into algebra." Human K–5 is a *stage*, not a closed world. Humans get grades 6–12.
- "Just sample teacher trajectories and distill, then RL magically works." That **injects the primitive through the teacher**. It abandons the sandbox rather than testing it.

---

## 9. Connection to the Diamos tiny-net program

Keep these two results in the same working memory:

| | Diamos AMX tiny net | LittleLearner |
|---|---|---|
| Question | If X is **in** the mix, how small/fast can the net be and still acquire X? | If X is **out** of the mix, can post-training create X? |
| Data stance | Curation is the lever; isolate X, watch it appear by ~259M tokens | Curation is the ceiling; exclude X, watch scale/ICL/RL fail |
| Post-train | SFT teaches *stopping*, not new algorithms | SFT/GRPO teach *using* K–5, not crossing K–5 |
| Practical moral | Distill hard skills into tiny CPU models on purpose | You cannot RL your way around a pretrain hole |

Together they recommend a design rule for agents building data mixes:

1. **Name the primitive** (induction, positional shift, two-digit add, algebraic manipulation, proof by contradiction, …).
2. **Verify it has support in pretrain** (skill-sliced counts, not vibes).
3. **Only then** spend RL budget amplifying it.
4. If step 2 fails, **change the mix or add a tool**, don't "GRPO harder."

---

## 10. Talkie-1930 — why the contrast is not a contradiction

[Talkie](https://talkie-lm.com/) (Levine / Duvenaud / Radford line; 13B, **260B tokens of pre-1931 English**, books / newspapers / journals / patents / case law; cutoff 31 Dec 1930 for U.S. public domain).

Facts that matter:
- No digital computers, no Python, no post-1930 events — contamination-free vs modern benches.
- With Python **in-context**, vintage models get **non-zero HumanEval pass@100**, and the rate **rises with scale** (still far below web models).
- Separate line: [`ricdomolm/talkie-1930-coder`](https://huggingface.co/ricdomolm/talkie-1930-coder) SFT on SWE-smith trajectories → SWE-bench-Verified-Working-Harbor pass@1 **~4.5%**. That *is* post-train implanting a modern skill, but the teacher trajectories carry the missing syntax.

Why Talkie can be "RL'd into coding" while LittleLearner cannot be "RL'd into grade 8" is the open scientific question. Leading hypotheses, testable:

1. **Primitive richness.** 1930 scientific prose + patents + case law already contain variables, cases, algorithms, formal definitions, multi-step arguments. K–5 FineWeb-Edu, precision-filtered, may be *procedure and narrative* with thin algorithmic depth. Rozinov's guess.
2. **Surface vs algorithm.** Python is a *new notation for old algorithms* (conditionals, loops, state). Grade-8 CCSS items (linear equations, functions, irrational numbers) may be *new algorithms*, not new spellings.
3. **Teacher leakage.** Talkie-coder is SFT on modern agent traces. LittleLearner GRPO on OOS math still needs the base to sample a correct trace. Different post-train *kind*.
4. **Scale and tokens.** Talkie 13B / 260B vs LittleLearner 5B / 88B. Not matched.
5. **Filter harshness.** LittleCurriculum throws away 65% of true K–5. A "high-recall elementary + 1930-science" mix might look more like Talkie.

**Do not treat "Talkie codes, therefore LittleLearner is wrong."** Treat it as the **ablation menu**.

---

## 11. High-value next experiments

1. **Primitive-injected K–5.** Same filter on *facts and vocab*, but allow synthetic traces that use forbidden algorithms internally and emit grade-5 language. Does Beyond-K–5 GRPO start working? Separates knowledge from procedure.
2. **High-recall LittleCurriculum.** Relax stage 2–3 until K–5 retention is 80%+ at the cost of 1–2% Beyond-K–5 leakage. Re-measure the Grade-8 floor. If the floor moves, the original ceiling was filter-starvation.
3. **Talkie-matched control.** Train a 5B on *unfiltered FineWeb-Edu minus post-1930 + minus code* and retry MathCAMPS OOS vs HumanEval ICL. Puts pedagogical vs temporal bounds on one plot.
4. **Calkins transfer.** Pretrain on topology + real analysis (or only on K–5 *plus* one formal system) and test complex analysis / algebra. Cleaner than "K–5 vs high school."
5. **Scale the sandbox to 30B+.** Authors flag ICL-at-5B as a caveat. If ICL still fails at 30B, Jay's claim hardens.
6. **Process supervision from a frozen teacher that is itself LittleLearner.** If a K–5 model cannot even *imitate* a grade-8 trace token-by-token, support is empty. If it can imitate but not GRPO, the issue is exploration, not representation.
7. **Tool / ALU / CAS head.** Give LittleLearner a calculator and a rewrite engine. If DROP-style arithmetic and grade-6 algebra appear, the missing thing was an operator, not a thought.
8. **Continual unlock.** After K–5 pretrain, add *only* negative numbers, then *only* variables, measure representation change (probing, SAE, grade-split BPB). The paper lists this as future work; it is the interpretability goldmine.
9. **Pass@k as the RL admission test.** Before spending GRPO, plot Pass@1…1024 on the target grade. If the curve is dead, do not RL.
10. **Mix-slice telemetry.** Publish token counts per CC standard in LittleCurriculum. Without that, "algebra was absent" is an assumption.

---

## 12. Engineering notes for Hermes / forks

```text
Project: littlelearner-bounded-pretrain
North star: measure which capabilities are elicitations of pretrain
  support vs genuine post-train acquisition, under a validated
  K-5 knowledge boundary.

Canonical objects:
- LittleCurriculum: 88B tok, FineWeb-Edu, 5-stage precision filter
  (AoA → Gemini-Flash LLM-J → FastText+ModernBERT → symbol regex
  → contrastive frequency). ~0% Beyond-K-5 on CommonCoreText,
  35% K-5 recall.
- LittleLearner: Qwen3-dense 0.6B/1.3B/5B from scratch, custom 64k
  BPE, 8xB200, Muon, MXFP8. Unfiltered twins required for every plot.
- Eval: MathCAMPS by grade + CLEAR BPB + CoMTA BPB + NGSS Jeopardy.
  Report Pass@k to 1024 before claiming an RL ceiling.

Headline result:
  scale / few-shot CoT / SFT+GRPO (even on OOS math) lift K-5
  and do not lift Grade-8. Elicitation, not acquisition.

Do not confuse with Talkie-1930 (temporal bound, richer formal
prose, coding via ICL/SFT). Use it as a contrastive control.

Code/weights: huggingface.co/littlelearner
Paper: arXiv:2608.13545
Tweet-level hypothesis: x.com/mathemagic1an/status/2090143952418844808
```

Eval hygiene
- Always pair LittleLearner-X with Unfiltered-X.
- Never few-shot with grade-8 worked examples and then call the result "zero contamination."
- Ban list / tokenizer / ChatML stops are part of the model. Log them.
- GRPO specialists drift into math-register even on non-math prompts.

---

## 13. Link dump

**Paper and project**
- https://arxiv.org/abs/2608.13545
- https://arxiv.org/html/2608.13545v1
- https://littlelearner-ll.github.io/
- https://huggingface.co/papers/2608.13545
- https://www.alphaxiv.org/abs/2608.13545
- https://huggingface.co/littlelearner
- https://huggingface.co/littlelearner/littlelearner-5b-base

**Discussion**
- https://x.com/mathemagic1an/status/2090143952418844808
- https://x.com/askalphaxiv/status/2089845546018058743
- https://x.com/HEI/status/2088793008682553546

**MathCAMPS**
- https://arxiv.org/html/2407.00900v1
- https://github.com/gpoesia/mathcamps
- https://huggingface.co/datasets/mathcamps/mathcamps

**Talkie contrast**
- https://talkie-lm.com/
- https://huggingface.co/ricdomolm/talkie-1930-coder
- https://www.marktechpost.com/2026/04/27/meet-talkie-1930-a-13b-open-weight-llm-trained-on-pre-1931-english-text-for-historical-reasoning-and-generalization-research/

**Related claims**
- Yue et al. on RL not expanding support beyond the base model (thread pointer; search "Does Reinforcement Learning Really Incentivize Reasoning Capacity")
- Diamos tiny-net companion brief: [`gdiamos/amx-reasoning-v1-instruct`](https://huggingface.co/gdiamos/amx-reasoning-v1-instruct) · [arXiv-less paper.pdf](https://huggingface.co/gdiamos/amx-reasoning-v1-instruct/blob/main/paper.pdf)

---

## 14. One-paragraph verdict for the agent

LittleLearner is a **released, paired, grade-labeled sandbox** showing that a 5B model whose entire 88B-token pretrain is precision-filtered to U.S. K–5 will talk and do elementary math, and that **scale, ICL, SFT, and GRPO — including GRPO on harder math — mostly reweight that in-scope mass**. Out-of-scope grade-8 reasoning and Beyond-K–5 science facts stay near floor, and Pass@1024 says the base never samples the winning traces. Jay Hack's tweet is the correct operational slogan ("thought algorithms have to be in pretrain") if you treat it as a **default prior for mix design**, not as a theorem. The Talkie-1930 coding results say the prior is about **which primitives the corpus contains**, not about "any bounded corpus is a brick wall." Next work should inject or withhold *named algorithms* under a validated filter, publish per-standard token counts, and only spend RL when Pass@k shows support.

## See Also

- [[architecture-search-methodology]]
- [[no-positional-encoding]]
- [[yarn-rope-extension]]
