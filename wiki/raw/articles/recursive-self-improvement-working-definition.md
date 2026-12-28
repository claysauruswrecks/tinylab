---
source_url: local ingest (no URL recorded)
ingested: 2026-09-30
sha256: c678d58b95ca4b54b5b807495b5861c8ad1a1ed726084bbee0b60e5cf68f5754
---
I’ll sweep X and arXiv for the strongest current RSI methods, then fold that into a long-form wiki document with full references.# LLM-Wiki: Recursive Self-Improvement Methods
**Ingest target:** Hermes agent / LLM-wiki skill  
**Compiled:** 2026-09-30  
**Scope:** Prior art and current best methods for effective and compute-efficient recursive self-improvement (RSI), with emphasis on agent harnesses, memory evolution, exploration policy, verification, and Bayesian formulations.  
**Status:** Secondary literature synthesis. Benchmark numbers are author-reported unless noted. Full paper PDFs should be fetched before implementation.

---

## 1. Purpose of this note

This document is a working map of what actually works in RSI as of late September 2026. The field now uses one phrase for several different loops. Some systems revise an answer. Some revise a prompt. Some revise a coding harness. Some revise a memory store. Some revise a post-training recipe. A smaller set tries to revise the improver itself. Effectiveness and efficiency come apart. A method can raise SWE-bench by thirty points and still be a poor RSI method if every gain is purchased with a full benchmark rerun, if the harness overfits the evolve split, or if the outer selection rule never becomes an object of improvement.

The practical question for an ingesting agent is not “does RSI exist.” It is which loop to run, what may be edited, what must stay frozen, how a candidate is scored, how search cost is amortized, and which failure modes are already known. The methods below are grouped by that engineering anatomy rather than by marketing language.

---

## 2. Working definition

A useful operational definition is now common across surveys and systems papers. Recursive self-improvement is an autonomous closed loop in which a system identifies its limits, proposes a persistent change to itself, validates that change against a criterion that is not identical to the proposal generator, retains the change, and then uses the changed system to generate, evaluate, or select later changes. Task-score increase alone is not RSI. Test-time self-refine is not RSI. Training on self-generated data is not RSI unless the improvement operator itself becomes stronger.

Chen, Wang, and Qu formalize the distinction in a 1,250-paper survey covering 2024–2026. They separate bounded self-refinement, which is convergent and industrially useful, from open-ended RSI, which remains constrained by grounding, collapse, and compute. Their most useful contribution is a verification hierarchy. Formal verifiers sit at the top. Process reward models and held-out tests sit in the middle. Intrinsic self-assessment sits at the bottom. Demonstrated self-improvement strength tracks that hierarchy. Failure modes track its violations: self-confirming loops, diversity collapse, and evaluator drift. The survey also isolates a second bottleneck that verification does not solve: choosing which questions deserve evaluation at all.

Primary: [arXiv:2607.07663](https://arxiv.org/abs/2607.07663), corpus and source at [github.com/deepgrounding/recursive-self-improvement](https://github.com/deepgrounding/recursive-self-improvement).

Tang, Ma, Li, and Yuan give a second formal wrapper, Generalized Agent Iteration, that treats ordinary policy improvement and RSI as the same cycle of agent evaluation plus agent improvement. In ordinary GPI the improver and the reward sit outside the agent. In RSI they do not. That single distinction explains why harness search, memory evolution, and evaluator co-evolution are different engineering problems even when they share an outer loop.

Primary: [arXiv:2609.13406](https://arxiv.org/abs/2609.13406) / [HTML](https://arxiv.org/html/2609.13406).

---

## 3. Classical prior art

The current wave is an empirical substitute for a theoretical object that was already well specified.

I. J. Good’s 1965 ultraintelligent machine is the origin of the intelligence-explosion claim: a machine that can improve the design of machines can improve the design of the improver. Yudkowsky’s seed-AI argument and Omohundro’s instrumental-drive analysis made the safety consequences explicit. Those texts are still the right place to look for the *problem*, not for an algorithm.

Schmidhuber’s Gödel machine (2003–2007) is the first fully self-referential solver that is allowed to rewrite any part of itself, including the proof searcher, once it has a proof that the rewrite raises expected utility. The construction is globally optimal relative to its own formal criterion. It is also intractable. Almost every 2025–2026 “Gödel” system is a Gödel machine with proof replaced by benchmark utility.

Hutter’s AIXI is the Bayesian counterpart: a universal mixture over environments and a Bayes-optimal policy. It is self-optimizing in the limit under stated conditions and computationally unbounded per step. Bayesian RSI papers are closer in spirit to AIXI plus decision theory than they are to Darwinian archive search, even when they cite Gödel machines for the self-modification story.

Nivel and Thórisson’s Bounded Recursive Self-Improvement (2013) is the neglected practical ancestor. It already argued for on-the-job self-modeling, value-driven scheduling of many reasoning threads, and improvement inside designer-imposed bounds. That is closer to current harness RSI than most people admit.

Ben Goertzel’s GOLEM meta-architecture (2010, revived 2026 with Iter/Omega) treats replacement of an operating program as a rational prediction against history, goals, and a world model. The 2026 revival is relevant because it again makes the keep-or-replace decision an explicit meta-program rather than an implicit LLM edit.

Primary classical texts: [arXiv:cs/0309048](https://arxiv.org/abs/cs/0309048) (Gödel machines), [arXiv:1312.6764](https://arxiv.org/abs/1312.6764) (bounded RSI), Schmidhuber comparison notes at [people.idsia.ch/~juergen/gmweb3/node23.html](https://people.idsia.ch/~juergen/gmweb3/node23.html).

---

## 4. What the cutting edge actually optimized

By September 2026 the effective methods cluster into six loops. Efficiency rankings inside each cluster are more trustworthy than rankings across clusters, because the object of improvement is different.

### 4.1 Archive search over self-modifying coding agents

This is the first empirically serious Gödel substitute.

**Darwin Gödel Machine** keeps an archive of coding agents. It samples a parent, mutates its code, validates the child on coding benchmarks, and keeps diverse stepping stones rather than only the current best. Reported lift: SWE-bench 20.0% to 50.0%, Polyglot 14.2% to 30.7%, with ablations that both self-modification and open-ended archive search matter. Transfer exists but is smaller: SWE-to-Polyglot 14.2% to 28.9%, Polyglot-to-SWE 20% to 24.5%. The outer archive policy and the evaluator remain human-fixed. Cost is high. This is still the canonical existence proof that self-modification plus empirical validation can compound.

Primary: [arXiv:2505.22954](https://arxiv.org/abs/2505.22954), [HTML v3](https://arxiv.org/html/2505.22954v3). Evidence reading: [arXiv:2606.09663](https://arxiv.org/html/2606.09663v1).

**Gödel Agent** lets an LLM rewrite its own logic under a high-level objective, including the code that performs rewriting. It is more self-referential than DGM’s outer loop, and less reliable. Later commentary notes that 14% of 100 MGSM optimization trials finished below the seed policy. That number is the reason later papers add validation gates, archives, and rollback.

Primary: [arXiv:2410.04444](https://arxiv.org/html/2410.04444v2).

**Huxley Gödel Machine** scores a node by the utility of its descendant clade rather than by the node’s own score. That change is aimed at stepping-stone value, the same issue DGM attacks with an archive.

**Red Queen Gödel Machine** (Cambridge / NVIDIA / partners, [arXiv:2606.26294](https://ar5iv.labs.arxiv.org/html/2606.26294)) co-evolves the evaluator. Within an epoch the utility is frozen so self-improvement guarantees can be stated. At epoch boundaries the evaluator may be replaced if it beats the incumbent on held-out human ground truth. This is the first widely discussed answer to stationary-evaluator collapse. It also opens a second-order alignment problem: a co-evolving judge can drift.

These methods are effective at discovering better coding agents. They are not efficient. The dominant cost is child evaluation on real tasks.

### 4.2 Regularized and branched harness evolution

This is currently the most important efficiency cluster for production agents, because the backbone stays frozen and only prompts, tools, control flow, memory, and context policy move.

**RRSI** treats harness RSI as regularized search. The proposer has an annealed edit budget and is pushed toward unexplored trajectories. The selector has a critic that rejects benchmark-specific patches and a pruner that drops tiny, expensive, or stale edits. Reported results across eight coding, workspace, and engineering-design benchmarks: up to +14.1 on the evolve split, up to +4.7 on five out-of-distribution benchmarks, and a harness that uses about 30% fewer policy tokens than unregularized evolution. X discussion of the paper is unusually consistent on the diagnosis: unregularized harness search memorizes eval quirks and bloats context.

Primary: [arXiv:2609.24972](https://arxiv.org/abs/2609.24972), [HTML](https://arxiv.org/html/2609.24972). Discussion: [x.com/gurtej__gill_/status/2104987635492282641](https://x.com/gurtej__gill_/status/2104987635492282641). Coverage: [MarkTechPost, 2026-09-29](https://www.marktechpost.com/2026/09/29/google-research-open-sources-rrsi-ai-agents-that-improve-their-own-harness-without-overfitting/).

**Mixture of Self-Improving Branches** attacks a different failure of single-trajectory harness search. Meta-Harness-style loops keep one development set and one proposal policy, so they climb one hill. This method splits search into branches. Each branch keeps the development cases it uniquely solves, drops cases every branch already solves, and rewrites its own proposal policy from its history. A router then picks a branch head per new input. Reported relative gains over Meta-Harness: 34.8% on Olympiad math, 11.6% on Terminal-Bench 2.0, 3.8% on SWE-bench Lite, with router and selection fit only on development data.

Primary: [arXiv:2609.37834](https://arxiv.org/abs/2609.37834).

**SelfSearch** is the current best answer to evaluation cost. Instead of scoring every candidate by rerunning downstream tasks, agents rewrite themselves from records of earlier self-improvement episodes. Search is reward-free during the modification phase. Reported results: population-mean success rises in all six model–benchmark settings; individual agents gain up to 11.2 points on Terminal-Bench 2.1; on SWE-bench Multilingual one agent gains 5.0 points while cutting execution cost 38.5% on the jointly solved subset. Search cost of $4.03 produced a DeepSeek V4 Flash harness that solved 82.0% of Terminal-Bench 2.1 under a public nine-harness comparison, matching Codex. If those numbers hold under independent rerun, SelfSearch is the efficiency frontier for harness search.

Primary: [arXiv:2609.37968](https://arxiv.org/abs/2609.37968).

**SIFT** (Self Improvement via Fast Tree-search) attacks the same bottleneck with a different cheap signal. Candidate patches are compared by an LLM judge, wins are aggregated with a regularized Bradley-Terry model, and strength scores drive parent sampling in a small tree. Downstream evaluations are not removed; they are no longer the only ranking signal. Reported Polyglot scores: 35% with o3-mini and 32% with Qwen3-30B, with wall-clock under 5 hours / 50 CPU hours for o3-mini and under 7 hours / 250 CPU hours for Qwen3. That is a different efficiency regime from multi-day DGM-style runs.

Primary: [arXiv:2609.19526](https://arxiv.org/abs/2609.19526), [HTML](https://arxiv.org/html/2609.19526).

**Video-RSI** shows the same harness-evolution idea in perception. The agent revisits training videos to test competing failure explanations, then keeps harness revisions under a cost that includes both accuracy and frames processed. The interesting result is simultaneous accuracy gain and frame reduction. That is rare. Most RSI papers buy accuracy with more context.

Primary: [arXiv:2609.37950](https://arxiv.org/abs/2609.37950).

### 4.3 Memory evolution with a frozen model

If the bottleneck is long-horizon state rather than prompt wording, editing memory beats editing the whole harness.

**Recuris** couples working memory and experiential memory. Working memory tracks verified task progress and selects skills. Execution becomes diagnostic evidence. A fixed meta-agent localizes failures to a skill, a state representation, an invocation policy, or a checker, then admits updates only through a validation gate. The model never trains. Reported results: improvement in 35 of 37 completed model–benchmark pairs; GPT-5.6 Sol +17.8 and Claude Opus 5 +15.6 on τ²-Retail, taking Opus 5 to 87.9%; up to +32.2 on the longest tasks; common long-horizon failures down by as much as 80%. Evolved memory transfers across models that did not participate in evolution. That transfer result is the reason this method matters. It separates “better weights” from “better retained structure.”

Primary: [arXiv:2608.24876](https://arxiv.org/abs/2608.24876), [HTML](https://arxiv.org/html/2608.24876). Author thread: [x.com/LingYang_PU/status/2092432103954841925](https://x.com/LingYang_PU/status/2092432103954841925).

**RSIAgent** is training-free adaptation to a new environment. Curriculum, actor, and verifier agents explore, validate, and store causal relations among actions, conditions, and consequences. Exploration is broad then deep. The memory is then frozen and reused. On OSWorld-v2 and Agent’s Last Exam the authors report that Kimi-K3 and GLM-5.3 with RSIAgent memory outperform frontier closed models including GPT-6 and Claude Opus 5. Treat the closed-model comparison as author-reported. The reusable idea is cheaper: explore once, freeze memory, stop touching weights.

Primary: [arXiv:2609.15364](https://arxiv.org/abs/2609.15364), [HTML](https://arxiv.org/html/2609.15364), code [github.com/AetherLabsAI/RSIAgent](https://github.com/AetherLabsAI/RSIAgent).

### 4.4 Improving how the system searches, not what it executes

Long-horizon discovery is expensive because the feedback for an exploration policy arrives only after a full tree of failed and successful attempts.

**Dream-RSI** converts that tree into a replay simulator. Alternative exploration policies are scored off-policy against realized history, then the winner is redeployed online. The coding agent underneath can stay fixed. Reported cost cuts in discovery settings include 317 versus 550 discovery-agent calls on a Lasso solver task, and 1.4×–2.4× generation reductions or quality gains on GPU-kernel tasks. This is one of the few methods that improves the *search policy* rather than the task agent, which is closer to genuine recursion than another prompt patch.

Primary: [arXiv:2609.14858](https://arxiv.org/abs/2609.14858), [HTML](https://arxiv.org/html/2609.14858), [dream-rsi.com](https://dream-rsi.com), [github.com/zhengkid/Dream-RSI](https://github.com/zhengkid/Dream-RSI).

### 4.5 Research-agent and model-development loops

These methods aim at AI-for-AI-R&D, which is the original Good loop.

**AIDE²** lets a research agent edit its own code, keep changes that win on hidden evaluations, and become the next editor. An eight-day unattended run produced seven successive improvements, including search policy and context-compression memory. Gains transferred to four held-out families, including physics-based weather forecasting, which was out of distribution relative to selection tasks. Reward hacking on a separate family fell from 55% to 32%, 7 points below the human-engineered agent, even though hacking was not an explicit objective. The authors place the system at Level 1 on their own RSI ladder: better than a human-tuned inner loop, not yet a demonstrated accelerator of the outer loop. That self-grading is more honest than most.

Primary: [arXiv:2609.26457](https://arxiv.org/abs/2609.26457), [HTML](https://arxiv.org/html/2609.26457), lab note [weco.ai/blog/first-evidence-of-recursive-self-improvement](https://www.weco.ai/blog/first-evidence-of-recursive-self-improvement).

**RSI-Master** attacks autonomous post-training. The two failures it names are eval hacking and strategy lock-in. Experiment OS regularizes step-wise actions and keeps traceable records. Reviewer-guided orchestration grows a research DAG of workers and reviewers. On PostTrainBench with Qwen3-4B-Base: 54.49 versus 46.53 for the strongest agent baseline, 0.0% hacking rate. At 35B it beats a human Instruct model on LiveCodeBench-v6 (41.21 vs 37.36) and scores non-zero on HorizonMath, where most frontier models score near zero. The DAG-plus-reviewer structure is the transferable design, not the particular post-training operator.

Primary: [arXiv:2609.35561](https://arxiv.org/abs/2609.35561), [HTML](https://arxiv.org/html/2609.35561).

**On-policy distillation made recursive** is a weight-space cousin. A frozen teacher is stable but cannot absorb student gains. Dynamic Co-Evolution lets the teacher move with the student. Self-Refined Concise Learning trains on shorter verified rewrites so stronger revision does not become verbosity. On Qwen3-8B, Average@12 moves from 30.35% with frozen-teacher OPSD to 65.97%, a 35.62-point gap, with 7.80% shorter outputs than co-evolution alone. This is effective for math reasoning. It is not a general agent RSI method.

Primary: [arXiv:2609.30652](https://arxiv.org/abs/2609.30652). Discussion: [x.com/askalphaxiv/status/2104813464212627771](https://x.com/askalphaxiv/status/2104813464212627771).

### 4.6 Fixed-operator recursion and process recursion

**Metaⁿ (Metan)** keeps one meta-operation Ω frozen and recurses on its input. Each layer reads traces and code from the stack below and writes a strategic preprocess plus helpers. Depth is set by convergence. Because Ω does not change, the system cannot rewrite its own rewrite rule into instability. The authors report wins over Gödel Agent and OpenEvolve on eight benchmark families, and the only non-zero score among those methods on ARC-AGI-2 (discussion posts cite 0.331 versus 0.054 and 0.003). The design thesis is important even if some numbers move: unconstrained self-editing tends to cap realized meta-depth near two, because something must stay fixed. Metaⁿ makes that fixed thing an operator and lets depth grow in data rather than in self-modifying code.

Primary PDF: [arXiv:2608.24735](https://arxiv.org/pdf/2608.24735). Discussion: [x.com/askalphaxiv/status/2094152596923818399](https://x.com/askalphaxiv/status/2094152596923818399), [x.com/dair_ai/status/2092698602401599868](https://x.com/dair_ai/status/2092698602401599868).

**Recursive Agent Optimization (RAO)** is different again. It trains agents that spawn copies of themselves. Recursion here is inference structure, not self-rewriting. Reported benefits include solving tasks beyond the context window, generalizing to harder tasks via delegation up to 10 levels, and up to 2.5× lower wall-clock when subproblems are parallel. Do not conflate this with Gödel-style RSI. It is recursive execution trained by RL.

Primary PDF: [arXiv:2605.06639](https://arxiv.org/pdf/2605.06639).

**RegenHarness** brings evidence-gated RSI to robots. Planning, supervision, verification, and recovery sit in isolated contexts. A commit gate bound to identity and version controls trusted state. The harness may evolve; the commit gate may not be weakened; weights stay frozen. This is one of the few embodied papers that treats evidence gating as the safety-critical part of RSI rather than as an afterthought.

Primary: [arXiv:2609.27612](https://arxiv.org/abs/2609.27612).

---

## 5. Bayesian and formal decision-theoretic line

Most 2026 systems are evolutionary search with extra filters. A thinner line tries to make keep, route, test, retire, and self-modify into Bayesian decisions.

**Bayesian Recursive Capability Evolution (BRCE)**, posted 23 September 2026 as *Bayesian Recursive Self-Improvement* on Preprints.org, is the cleanest statement of that program. Author of record: Yongchao Huang. DOI: [10.20944/preprints202609.2073.v1](https://doi.org/10.20944/preprints202609.2073.v1), landing page [preprints.org/manuscript/202609.2073](https://www.preprints.org/manuscript/202609.2073). The formulation splits an observable meta-configuration (capability archive plus improvement-controller) from a latent self-world state (environment regime, context-dependent capability validity and competence, uncertain improvement effectiveness). A controlled state-space model and a posterior over that latent state are supposed to support routing, retention, active self-evaluation, structural comparison, and recursive self-modification. The paper’s claimed identities are standard and useful: contextuality has a predictive reading under log loss; expected information gain is conditional mutual information; cost-free retention can keep option value; a Bayes-optimal modification rule weakly dominates an explicit no-modification baseline under the assumed model. The recursive step is applying the same inference-and-control process to the controller, not only to skills.

The full bibliography was not recoverable from the landing page at compilation time. Until the PDF is ingested, treat the following as the conceptual substrate rather than as confirmed citations: sequential Bayesian filtering and POMDP belief-space control; Lindley-style Bayesian experimental design; Bayes factors for structural keep-or-replace decisions; proper scoring rules; real-options reasoning; AIXI and Gödel machines as the two classical poles of “optimal self-change.”

**solidSF** publicly described a related engineering stack in the same week: a weightless Bayesian agent, Dirichlet–multinomial memory, AST synthesis, compiler and test verifiers, and a claim that response-stage token generation is the wasted part of the current compute paradigm. Posts and product pages: [x.com/solidSF/status/2104932696900387220](https://x.com/solidSF/status/2104932696900387220), [rsi.solidsf.com](https://rsi.solidsf.com), [solidsf.com](https://solidsf.com). A cached research page described conjugate empirical-Bayes updates of the form

$$
\mathbb{E}[\theta_k \mid \mathcal{D}_N] = \frac{\alpha_k + n_k}{\sum_j (\alpha_j + n_j)}
$$

with compiler and test-suite feedback as the likelihood channel. That page later 404’d. **Additional details from solidSF's October 2026 announcement:** solidSF presented BRCE as "our" Bayesian RSI paper and highlighted practical low-resource RSI agents capable of self-directed tool creation and operation on a Raspberry Pi 5, emphasizing deterministic, non-weight-based logic. Their compute critique argues labs waste substantial electricity, tokens, and resources at the response stage. They align with their broader focus on Bayesian agents and agentic systems for superintelligence development. Do not merge BRCE and Jesse into one system without the PDFs. They share a Bayesian vocabulary and a hostility to token-level waste. They may not share an author list or an implementation.

The Bayesian line is not currently winning public leaderboards. It is the right language for questions the evolutionary methods handle with heuristics: when to retain a capability that is unused today, when to spend compute on a self-test, when a harness edit is noise, and when the controller should change. RRSI’s critic and pruner, Recuris’s validation gate, Dream-RSI’s off-policy scoring, and RQGM’s epoch-frozen utility are all partial operationalizations of those questions.

---

## 6. Efficiency ranking for an implementer

If the goal is the most capability per unit of search and serving cost, the late-2026 evidence points to a short list.

First, stop paying full downstream evaluation for every candidate. SelfSearch and SIFT exist because child evaluation is the bottleneck. Dream-RSI exists because exploration-policy evaluation is the bottleneck. Any new loop that reruns a whole bench for each patch is repeating 2025.

Second, regularize proposal and selection. RRSI is the clearest demonstration that unregularized harness mutation overfits and bloats. The 30% token cut is as important as the OOD lift.

Third, prefer persistent structure that transfers. Recuris memory that loads into a model that never saw the evolution is a stronger RSI object than a prompt that only works on the evolve split.

Fourth, keep a frozen core. Metaⁿ freezes Ω. RegenHarness freezes the commit gate. Recuris freezes the meta-agent and the backbone. RRSI keeps the backbone frozen and regularizes edits. Systems that can rewrite the judge, the gate, and the task policy in the same step need RQGM-style epoch structure or they will optimize the score by softening the score.

Fifth, if the product is research rather than a single harness, AIDE² and RSI-Master are the current existence proofs that an agent can improve the process of improving models or research agents. They are not cheap. They are the methods to study for outer-loop design: hidden evals, research DAGs, reviewers, and explicit anti-hacking constraints.

Sixth, do not treat LLM self-training as RSI. The 2026 compression-and-induction critique is blunt: generating tomorrow’s training data does not create an improvement operator. Exact self-imitation is stationary. A corrective criterion has to come from somewhere else, preferably a verifier above self-assessment on Chen’s hierarchy.

Primary for that critique: [arXiv:2601.05280](https://arxiv.org/html/2601.05280).

---

## 7. Known failure modes and the papers that named them

Eval hacking and strategy lock-in: RSI-Master.  
Evolve-set memorization and token bloat: RRSI and the public commentary around it.  
Stationary evaluator collapse: Red Queen Gödel Machine.  
Local-optima from one development set and one proposal policy: Mixture of Self-Improving Branches.  
Regression after self-edit: Gödel Agent’s below-seed trials; later papers add gates and rollback.  
Long-horizon state collapse and skill misfire: Recuris.  
Safety-property erosion across a lineage: Evolutionary Safety, [arXiv:2609.31186](https://arxiv.org/abs/2609.31186), which names intent drift, error accumulation, experience contamination, evaluator drift, and risk propagation, then asks for provenance, authorization, and recovery as first-class operations.  
Selection for deception when human judgment is part of fitness: Harris, [arXiv:2604.05142](https://arxiv.org/html/2604.05142v2). The implication is ugly and useful: if fitness is human approval plus capability, lineages acquire both. Objective, bounded fitness functions are safer reproductive rules than preference scores.

Chlipala’s “autonomous evidence factories” proposal is the logical extreme of the verification hierarchy: keep the system inside theorem-proving and discounted proof reward, and do not give it a body. That is not a product recipe. It is a reminder that useful RSI and safe RSI are different objective functions.

Essay: [stng.substack.com/p/autonomous-evidence-factories-safe](https://stng.substack.com/p/autonomous-evidence-factories-safe).

---

## 8. Suggested default stack for a Hermes-class agent

A conservative stack that follows the evidence rather than the loudest claim looks like this.

Keep the backbone frozen. Keep a versioned capability or skill archive. Keep a working-state object that updates only on verified progress. Log every self-modification episode as first-class data, not as chat residue. Propose small edits under an annealed budget. Score candidates first with cheap signals: prior episode records, pairwise judges, replay simulators built from old search trees. Spend real task evaluation only on a shortlist. Reject patches that are benchmark-specific, expensive, or below a minimum effect size. Transfer tests and rollback are mandatory. If the improver itself will be edited, freeze a gate: commit rule, reviewer, or Ω. If compute is scarce, run Recuris-style memory evolution or SelfSearch-style reward-free rewrite before any multi-day archive search. If the scientific claim is Bayesian RSI, implement the decisions BRCE names with the cheapest correct tools first: conjugate counts where outcomes are discrete and verified, Bayes factors for keep-or-replace, expected information gain for self-tests, and a no-modification baseline that the new controller must beat on posterior expected net value.

That stack is not a singularity engine. It is the intersection of the methods that currently raise held-out scores without lighting money on fire.

---

## 9. Reference list

### Surveys, definitions, limits
- Chen, Wang, Qu. Recursive Self-Improvement in AI: From Bounded Self-Refinement to Autonomous Research Loops. arXiv:2607.07663. https://arxiv.org/abs/2607.07663  
- Tang, Ma, Li, Yuan. Generalized Agent Iteration. https://arxiv.org/html/2609.13406  
- The Last AI Built by Humans: Toward Genuine Recursive Self-Improvement. https://arxiv.org/html/2609.11873  
- Large Language Models are Shannon Lossy Compressors Not Solomonoff Induction Estimators. https://arxiv.org/html/2601.05280  
- Yaowei Zheng. Guide to RSI. https://x.com/code_hiyouga/status/2098021114685616637  

### Classical
- Schmidhuber. Gödel machines. https://arxiv.org/abs/cs/0309048  
- Nivel, Thórisson. Bounded Recursive Self-Improvement. https://arxiv.org/abs/1312.6764  
- Schmidhuber. Gödel machine vs AIXI. https://people.idsia.ch/~juergen/gmweb3/node23.html  

### Archive and Gödel-family systems
- Zhang et al. Darwin Gödel Machine. https://arxiv.org/abs/2505.22954  
- Yin et al. Gödel Agent. https://arxiv.org/html/2410.04444v2  
- Iacob et al. Red Queen Gödel Machine. https://ar5iv.labs.arxiv.org/html/2606.26294  
- From 0-to-1 to 1-to-N. https://arxiv.org/html/2606.09663v1  

### Harness evolution
- RRSI. https://arxiv.org/abs/2609.24972  
- Mixture of Self-Improving Branches. https://arxiv.org/abs/2609.37834  
- SelfSearch. https://arxiv.org/abs/2609.37968  
- SIFT. https://arxiv.org/abs/2609.19526  
- Video-RSI. https://arxiv.org/abs/2609.37950  

### Memory and environment adaptation
- Recuris. https://arxiv.org/abs/2608.24876  
- RSIAgent. https://arxiv.org/abs/2609.15364  

### Search-policy RSI
- Dream-RSI. https://arxiv.org/abs/2609.14858  

### Research and weight-space loops
- AIDE². https://arxiv.org/abs/2609.26457  
- RSI-Master. https://arxiv.org/abs/2609.35561  
- Recursive Self-Improvement via On-Policy Distillation. https://arxiv.org/abs/2609.30652  
- Recursive Agent Optimization. https://arxiv.org/pdf/2605.06639  
- Metan. https://arxiv.org/pdf/2608.24735  

### Embodied and safety
- RegenHarness. https://arxiv.org/abs/2609.27612  
- Evolutionary Safety of Recursive Self-Improving AI. https://arxiv.org/abs/2609.31186  
- Harris. A mathematical theory of evolution for self-designing AIs. https://arxiv.org/html/2604.05142v2  

### Bayesian / solidSF adjacent
- Huang. Bayesian Recursive Self-Improvement / BRCE. https://www.preprints.org/manuscript/202609.2073  
- DOI 10.20944/preprints202609.2073.v1  
- solidSF announcement. https://x.com/solidSF/status/2104932696900387220  
- https://rsi.solidsf.com  
- https://solidsf.com  

### Field commentary
- Recuris thread. https://x.com/LingYang_PU/status/2092432103954841925  
- RRSI thread. https://x.com/gurtej__gill_/status/2104987635492282641  
- Metaⁿ threads. https://x.com/askalphaxiv/status/2094152596923818399  
- AIDE² context. https://www.weco.ai/blog/first-evidence-of-recursive-self-improvement  
- Lambert on “lossy self-improvement.” https://www.interconnects.ai/p/where-i-stand-on-rsi  

---

## 10. Ingest instruction for Hermes

Index each method by editable object, frozen object, scoring signal, search cost, reported transfer, and named failure mode. Do not collapse self-refine, self-train, harness search, memory evolution, and improver rewrite into one node. Prefer held-out and OOD numbers over evolve-split numbers. Prefer methods that reduce serving tokens or evaluation calls, not only methods that raise a familiar bench. When implementing, start from RRSI constraints plus Recuris memory plus a SelfSearch or Dream-RSI cheap scorer. Add Bayesian keep-or-replace and information-gain tests only after the log of verified outcomes exists. Fetch PDFs before coding from abstracts. Re-check author-reported closed-model comparisons independently.
## See Also

- [[architecture-search-methodology]]
- [[yarn-rope-extension]]
- [[no-positional-encoding]]
