---
source_url: local ingest (no URL recorded)
ingested: 2026-09-30
sha256: 414f729111db1aa08f3bf90239a1fb24bb5444a07edd5862d07921717f1eb46e
---
The idea is a self-play loop that searches for *programs* rather than just predicting bytes. The SPP paper trains a forward model: generate Brainfuck, emit bytes, predict those bytes. Cephaloform flips the second role into an inverse model: given a *partially observed* byte string, emit a program that reconstructs the full string. That inverse model is then a reusable “masked model of any 8-bit process” whose hypotheses are executable code.

## How the loop can actually work

Treat the environment as a bounded Brainfuck-like UTM \(U\), the same family used by SPP and by Grau-Moya et al.’s BrainPhoque machine: tape cells \(\bmod 256\), step and output budgets, unmatched brackets as no-ops so every string is a valid program.

Two roles (or two heads of one swarm):

1. **Generator** samples a program \(p\) and optional input tape \(\omega\), then runs \(y = U(p,\omega) \in \{0,\dots,255\}^T\).
2. **Reverse-engineer** sees a masked observation \(\tilde{y} = m \odot y\) (random spans, periodic holes, or prefix-only) and emits \(\hat{p}\). Reward is *functional*, not token-level:
   \[
   r = \mathbf{1}\big[U(\hat{p},\omega')_{1:T} = y\big] - \lambda\,\ell(\hat{p})
   \]
   or a graded version: byte-match rate, plus a length penalty so the swarm approximates a Solomonoff prior \(2^{-\ell(p)}\) rather than dumping a lookup table.

That is program synthesis from incomplete traces, not next-byte prediction. Once the reverse-engineer is good, you freeze it and treat any 8-bit stream (audio, raw pixels, MIDI, DNA, packet captures) as a masked completion problem whose answer is a *program*. That is the “interpretable symbolic model” claim: the artifact is code you can run, mutate, and inspect, not a weight vector.

“Swarm” in Cephaloform’s other posts looks operational, not metaphorical: small models (they mentioned a 40M-active / 265M-total MoE and an A6000), many parallel rollouts, RL already prototyped on a 40M dense net, and talk of dropping a swarm architecture as Hugging Face `custom_code`. A practical design is many cheap specialists (some generate, some invert, some mutate high-reward programs) sharing a replay pool — the same fresh / mutate / replay pool SPP uses for the generator.

AZR is the closest *named* sibling: one model proposes code tasks and solves them with a Python executor as the only ground truth. Its three task types map cleanly onto this setup — deduction (run \(p\)), abduction (infer input from output), induction (infer \(p\) from I/O). Cephaloform’s reverse-engineer is AZR-style induction with a tinier language and *masked* rather than full I/O.

## Prior art to steal from

**Universal prediction / UTM pretraining.** Solomonoff induction says the right hypothesis for a string is a short program that prints it. Grau-Moya et al. (2024) amortize that into nets trained on BrainPhoque UTM streams. SPP adds self-play so the program prior is no longer uniform: the generator is RL-trained with a *learning-progress* reward (gradient of learner loss aligned with recent parameter change). That reward is the piece that stops the generator from emitting incompressible noise.

**Neural synthesis in Brainfuck.** Abolafia, Norouzi & Le (2018) already treat BF as the synthesis language and beat genetic algorithms with Priority Queue Training: keep the \(K\) best programs, train an RNN on them, sample more. That is a one-role ancestor of the generator. BF++ later adapts BF for POMDP / Gym-style RL. Do not start from Python; the 8-token alphabet is the point.

**Synthesis from traces, not just I/O.** Shin, Polosukhin & Song (2018) split Karel synthesis into “infer execution trace from I/O, then infer code from trace.” Masked bytes are a cheap, differentiable-adjacent stand-in for a trace: holes force the model to posit latent tape state. Query-based synthesis (generate informative I/O, then synthesize) is the dual of a generator that *chooses what to hide*.

**Self-play with a verifier, zero external data.** AZR (Zhao et al., 2025) and SPP (2026) are the two current templates. AZR’s learnability reward — propose tasks the solver gets right sometimes but not always — is safer than raw match rate, which collapses to `+.`. SPP’s progress reward is better when the inverse model is itself a learner whose loss landscape you can differentiate.

**Search, not just sampling.** SPP’s appendix already uses mutation and niche/replay ideas related to MAP-Elites. Classic genetic programming on BF, plus PQT’s priority queue, are the cheap baselines a swarm should beat before anyone claims “self-play.”

What is *not* prior art: using the trained inverter as a general masked model over natural 8-bit processes and reading the emitted BF as a scientific instrument. That is the novel claim, and it is the one that needs a hard evaluation.

## Research plan

**Phase 0 — freeze the machine.** Copy SPP/BrainPhoque semantics: 8 instructions + a few macros (clear cell, move, scan-to-zero), circular tape, hard step cap, always-halt. Add a masker: random contiguous holes at rates \(0.15, 0.4, 0.7\), plus a “prefix-only” condition. Log every \((p, \omega, y, \tilde{y}, \hat{p})\). Without a deterministic executor there is no reward.

**Phase 1 — single-pair baseline, synthetic only.** Two small transformers (or one shared backbone, two heads), random init. Generator: sample \(p\). Reverse-engineer: \(\tilde{y} \mapsto \hat{p}\). Start with *known* \(p\) as supervised warmup (teacher-forced inversion), then drop to RL with execution match + length penalty. Metrics: exact program recovery, exact output recovery, description length \(\ell(\hat{p})\) vs gzip of \(y\), and time-to-discover arithmetic / Fibonacci / geometric streams (SPP already showed the generator finds these). If inversion cannot recover a 20-token program from 30% holes, do not scale.

**Phase 2 — close the self-play loop.** Stop using ground-truth \(p\) as a label. Reward the generator with AZR-style learnability (neither 0% nor 100% invert success) or SPP-style progress of the inverter. Maintain a program pool: fresh samples, mutations of winners, replay. This is where “swarm” pays rent: many invert agents with different mask schedules, one shared pool.

**Phase 3 — treat the inverter as a masked model.** Freeze the reverse-engineer. Evaluate zero-shot on held-out *natural* 8-bit corpora SPP already uses (raw bytes of text, images, audio, melodies, DNA). Protocol: mask, invert to BF, execute, score reconstruction and bits-per-byte of the program vs a byte LM of the same size. The interesting number is not reconstruction accuracy; it is whether short programs *explain structure* (periodicity, run-length, simple filters) rather than memorizing.

**Phase 4 — interpretability audit.** Sample emitted programs on real data, pretty-print with macros, cluster by behavior. Ask: does the swarm rediscover known generators (linear congruential, cellular automata, simple grammars)? Measure stability: same stream, different masks, similar programs (normalized edit distance after macro-expansion). If programs are unique snowflakes every run, the “symbolic model” story is false.

**Phase 5 — scale and ablate only what moved the needle.** Model size, number of invert agents, mask curriculum, length penalty \(\lambda\), progress vs learnability reward, macros vs raw 8-instruction BF. Compare against: uniform-prior BF sampling (Grau-Moya), PQT, a byte BERT trained on the same synthetic \(y\), and SPP’s *forward* learner as a control.

## Failure modes to design against

- **Non-identifiability.** Infinitely many programs emit the same prefix. Length penalty and a Kolmogorov-style prior are mandatory; otherwise the swarm writes `.[.>]+` forever.
- **Sparse binary rewards.** Grade the reward (byte Hamming, then exact match bonus) and keep a supervised inversion warmup.
- **Unreadable programs.** Macros plus a post-hoc simplifier (SPP already shortens programs after the fact). Interpretability dies if you skip this.
- **Contingent facts.** SPP is explicit: UTM self-play only captures *computable structure*, not Wikipedia. Do not evaluate on factual QA.
- **Compute.** UTM steps dominate. Cap steps aggressively; batch the interpreter in C/Rust, not Python.

The shortest path to a paper is Phase 1–3 on a 10–50M model: show that masked inversion of self-generated BF streams produces programs that (a) reconstruct synthetic structure better than a same-size byte LM, and (b) transfer as a compressor/explainer on at least one natural 8-bit modality. Everything else is scale theater until that inversion actually works.
## See Also

- [[architecture-search-methodology]]
- [[sliding-window-attention]]
- [[banded-swa]]
