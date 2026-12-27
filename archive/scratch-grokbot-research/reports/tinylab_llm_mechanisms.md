# General mechanisms and math: LLMs, pretraining, pruning, self-updating weights

Distilled from cirnosad's MarsMV4 / "CarbonBrain" work and the replication threads on X. Companion to [MarsMV4_mechanisms_report.md](MarsMV4_mechanisms_report.md), which covers the Othello engine in depth.

Date: 2026-12-26 (PT). Code base read: [evaccorp/MarsMV4 @ 420e29b](https://github.com/evaccorp/MarsMV4/tree/420e29b58196f2a6270bd178c97a2411ea9bc08f). Where the ideas would fit: [claysauruswrecks/tinylab @ 6ce5e1c](https://github.com/claysauruswrecks/tinylab/tree/6ce5e1c).

## 0. How to read this

**Evidence labels.** Each claim has one:

| Label | Meaning |
|---|---|
| **shown in code** | It is in the MarsMV4 source at the linked line. |
| **verified here** | I ran it on this box. Output files are linked. |
| **screenshot table** | A number in a posted screenshot, usually written by an LLM agent ("Neon"). There is no code, log or checkpoint. Treat it as an author assertion. |
| **author assertion only** | Text in a post with no table. |
| **contradicted** | The code or data disagree with the claim. |
| **my inference** | My reconstruction. It is not stated by the author. |
| **established** | Peer-reviewed or widely replicated prior work (linked). |
| **logs or benchmarks** | Raw result files or metric ledgers published with code or weights. I did not re-run them. |
| **could not access** | The source could not be retrieved (deleted, private or blocked). |
| **reconstruction (my inference)** | Part of the §11 reconstruction: the most plausible design behind vague posts. Supported only by adjacent literature and the numeric checks named next to it. |

**The scope.** The user's framing: the board games were the proving ground, and the same mechanics should carry over to LLMs, pretraining, weight pruning and self-updating weights. So this report pulls the general math out of the Othello code and the LLM posts. It is organised as:

- **Lead section (§1):** the "1.55 MB LLM trained on < 200 MB of data" post and everything around it.
- **(a)** architecture and pretraining dynamics;
- **(b)** weight pruning and compression;
- **(c)** self-updating weights;
- **(d)** inference;
- **§4:** the author's source paper, "Relativistic Soliton Mechanics", with its equations, an exact mapping to the ML mechanisms, and an assessment.
- **§5:** the unifying lens, the (ω, γ) complex-oscillator recurrence: RoPE, ALiBi/xPos, RetNet, LRU/S4/Mamba, linear attention, the DeltaNet family, LLG, nGPT and AKOrN as special cases, and why many people report the "same result";
- **§6:** WalkureAlice's "correct RSI" posts (tiny CPU models, a ternary 27-leaf tree, a Z₄ phase-circle math task);
- **§7:** cirnosad's priority claim on the MBZUAI paper "Looped Weight-Space Programming";
- **§8:** designerofevery's Pairwise-LLG vs Householder-WY table, re-examined, with its thread (whyarethis, Neoxah, max_roisch).
- **§9:** batch 3: designerofevery's Othello table, joaopissad's CIFAR model, cirnosad's "neural-glial" growth, Revedelune9's surprise gate, roydherbert's preprint, whyarethis's Fold-KV with ChezRD's and SFourdrinier's revisions, and AndreBuckingham's JEPA memory with NVIDIA's Dory2.0.
- **§11 (placed right after the TL;DR):** "Reading between the lines": a constructive reconstruction of the single architecture and training recipe the vague posts point at, with adjacent literature, numeric checks R1–R9, a block diagram, a v0 recipe and five ranked bets.
- **§12 (separate file):** [tinylab_section12_technoshaman.md](tinylab_section12_technoshaman.md), bolder hypotheses with cheap kill tests and an ordered experiment ladder.
- **§13 (separate file):** [tinylab_section13_deep_jungle.md](tinylab_section13_deep_jungle.md), thirteen CPU-only hypotheses with cheap kill tests, including a working rescue of the table-growth idea.
- **§14 (separate file):** [tinylab_section14_survival.md](tinylab_section14_survival.md), nine more posts (SpinorMind, CORTEX 4-bit editing and Escher KV, tensor geometry, coherence-lattice, Fold-KV follow-ups) with nine CPU-tested hypotheses.

**Snippets.** The code snippets are there to explain the math. They are not drop-in modules. Every snippet whose output I quote was run on this box in float64 on CPU: [analysis/llm_mechanism_snippets.py](analysis/llm_mechanism_snippets.py) → [output](analysis/llm_mechanism_snippets_output.txt). A zero-parameter n-gram calibration is in [analysis/hash_ngram_calibration.py](analysis/hash_ngram_calibration.py) → [output](analysis/hash_ngram_calibration_output.txt).

The (ω, γ) checks for §5–§8 (RoPE as a complex multiply, RetNet's three forms, ALiBi as decay, small-angle LLG as a complex oscillator, nGPT, Kuramoto, Householder eigenvalues and parity, recall capacity, the double-sided memory, the Z₄ math task, the Bargmann invariant, PPL-to-bpb) are in [analysis/omega_gamma_checks.py](analysis/omega_gamma_checks.py) → [output](analysis/omega_gamma_checks_output.txt). New X data: [sources/x_omega.json](sources/x_omega.json).

The batch-3 checks B1–B11 for §9 (dyadic bins, Chan merge/downdate, block log-partition bounds, RoPE block coherence, box-bound looseness, TV bounds, the Othello arithmetic and D4 stencil, a surprise-gated delta rule, hidden phase, size arithmetic, telegraph modes) are in [analysis/batch3_checks.py](analysis/batch3_checks.py) → [output](analysis/batch3_checks_output.txt).

---

## TL;DR

1. **The "1.55 MB LLM" is a 1.55M-parameter byte-level net plus a 32 MiB hashed lookup table.** The screenshot's own header says "1.55M neural + 32 MiB hash" ([post](https://x.com/cirnosad/status/2135925914651521208)). So the artifact is about **35 MB**, not 1.55 MB, and the hash table is 21.6× larger than the net. The output is locally fluent and globally meaningless ("is a spoon of the world of the ancient language, which is located in the past formation of…"). That is the typical signature of a byte n-gram / context-mixing model.
2. **A zero-parameter n-gram model produces the same kind of text (verified here).** I built an exact order-0..5 byte n-gram count model from 3.2 MB of *War and Peace* (13.5 MiB of tables, 0.5 s to build, no training, no neural net). It scores **2.054 bits per byte** on held-out text and generates text such as "*the military carts of the process Mary, and as if fl, and the principal looked at once earth*". The community's spinor/"CarbonBrain" War and Peace numbers are in the same band: 1.85–2.25 bpb ([joaopissad](https://x.com/joaopissad/status/2135900249998991537), [arrtificer](https://x.com/arrtificer/status/2136616655396692014)). **So most of the "money shot" look is explainable by the hash memory plus the data, before any spinor math.** This is a calibration, not a disproof: I did not have their data split.
3. **Where a real gain could be: bounded, norm-free state (S² unit vectors) plus fixed-size recurrent memory.** Together these give flat memory with context, INT8 without outlier handling, and no blow-up past the training length. Every part has close published relatives: [nGPT](https://arxiv.org/abs/2410.01131), [AKOrN](https://arxiv.org/abs/2410.13821), [DeltaNet](https://arxiv.org/abs/2406.06484), [Gated DeltaNet](https://arxiv.org/abs/2412.06464), [DeltaProduct](https://arxiv.org/abs/2502.10297), [TTT](https://arxiv.org/abs/2407.04620), [Titans](https://arxiv.org/abs/2501.00663) and [QuaRot](https://arxiv.org/abs/2404.00456).
4. **The strongest community table does not show an in-distribution win.** On byte-level WikiText-2 (3 seeds, matched FLOPs), a standard 845K GPT gets **1.900 bpb** vs **2.108** for the 425K "SU(2)+Glial" spinor at 1× context. The spinor only "wins" at 4× context (2.109 vs 4.601), because the RoPE GPT breaks past its training length ([screenshot](https://x.com/doutorjoaovitor/status/2135905552433647771)). A sliding-window, NoPE or recurrent baseline was not run.
5. **Ablations from skeptics and replicators cut against the LLG-specific story.** A γ=0 (no damping) run matched γ>0 ([screenshot](https://x.com/designerofevery/status/2136069686114517266)). A user found SwiGLU/GELU beat LLG on three small tasks ([post](https://x.com/i/status/2136127157709791706)). "Test-time extra loops" made perplexity worse, 9.4 → 17.0 ([table](https://x.com/designerofevery/status/2136212326214758595), [critique](https://x.com/KaliYugaEscaper/status/2136448121420804322)). Nobody has posted a plain 3M TinyStories GPT column.
6. **"One-shot, no hyperparameters" is contradicted by the code.** MP-2S alone has μ=0.90, β_cov, rms_mult=0.20, refresh_every=5, λ_min and lr_max=3e-3. The schedule has warmup 5% and quench 80%, plus temperature 1.30→0.90 and loss weights 0.10/1.5/1.5 ([MP-2S](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/mp2s_optimizer.h#L340-L350), [train defaults](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4_train.cu#L8822-L8850)). What is real is that some of these are set automatically, for example the random-matrix shrinkage λ = clip(√(d/N_eff)).

7. **The author's source paper is physics, not ML, and it does not contain the LLG/S² math.** "Relativistic Soliton Mechanics" (Korobochka = @cirnosad, Zenodo, 2025-12-31, [DOI](https://doi.org/10.5281/zenodo.18109461), not peer reviewed) re-derives the Planck and de Broglie relations, Klein–Gordon, Schrödinger and London equations by treating the electron as a single-frequency EM soliton. The equations mostly check out, but they are standard scalar QED with ℏ renamed χ. It has no soliton solution, no spin, no damping or precession, and nothing on brains or learning. S² appears once, as a polarization sphere (p. 30). Full breakdown and ML mapping in **§4**.

8. **The (ω, γ) lens is real but known.** The "Korobochka is all you need" post ([2136113304389255449](https://x.com/cirnosad/status/2136113304389255449)) shows an LLM saying the Transformer is the "broken limit" of a complex (ω, γ) spinor loop. Strip the wording and the mechanism is one recurrence, h_t = γe^{iω} h_(t−1) + B x_t. RoPE is its pure-ω part, ALiBi its pure-γ part, xPos and RetNet both. LRU/S4/S5 are the per-channel form; Mamba is the ω = 0 form. Linear attention, DeltaNet and DeltaProduct are matrix-state forms whose transition eigenvalues are the (ω, γ). Small-angle LLG is exactly a damped complex oscillator: ω is precession, γ = e^{−αωΔt}. **Verified here**: RetNet parallel = recurrent = chunkwise to 8e-15; LLG vs oscillator to 8e-6. What the lens gets wrong is softmax: it is not "scar tissue" but the part that gives exact recall from a growing memory, which a fixed state cannot match (recall cosine 1.000 vs 0.25–0.70 at 64–256 pairs, **verified here**). Full section: **§5**.
9. **The "independent confirmations" are LLMs converging on published mechanisms.** The "same result" replies have no artefacts. The people who ran controls found that a real-valued looped RoPE model ties the LLG model once its learning rate is tuned (94.1% vs 90.4%, 4× faster, [davidobot_](https://x.com/davidobot_/status/2136199300384272887)), and that SwiGLU/GELU beat LLG on three tasks ([cMinh08907988](https://x.com/cMinh08907988/status/2136127157709791706)). The one robust lesson: state-tracking needs negative or complex eigenvalues (ω ≠ 0), which is published ([2411.12537](https://arxiv.org/abs/2411.12537)) and was reproduced by a replicator on S₅ ([max_roisch](https://x.com/max_roisch/status/2136480909570281658)). **§5.5, §8.6.**
10. **WalkureAlice's "correct RSI" is STaR-style self-training plus known parts, shown only in screenshots.** Her tiny CPU models (3.5M–50.6M, "SU(2)+NoPE+Ternary", a 27-leaf ternary routing tree, zero-init layer growth, raw-pixel input) report Chinese bpb 2.36–2.63 with no baseline. Her "emergent" math is a Z₄ walk: differentiation multiplies by i, i.e. ω = π/2 (**verified here**: all 11 final-round answers in her screenshot are correct math). A human-added rule caused the biggest jump. **§6.**
11. **cirnosad's priority claim on arXiv 2612.41432 is not supported.** The MBZUAI paper has an LLM write a looped transformer's weights by formula: 19,936 weights solve 100% of Maze-Hard, while gradient descent on the same architecture gets 0%. The idea predates both (RASP, Tracr, looped transformers as computers), and cirnosad's zero-parameter model is unreleased. The paper's "distance mod 3" clock and snapping nonlinearity are discrete versions of ω and γ. **§7.** designerofevery's Householder-WY table implies BPE tokens (3.92 bytes/token, **verified here**), about 6 loops, PPL getting worse with more loops, and an unposted matched looped-transformer baseline. **§8.**

12. **Batch 3 adds no artefact for the 1.55 MB model, and most "confirmations" come from the same AI agents.** designerofevery fed tweets to "Neon"; Revedelune9 posted what "Neon suggested"; joaopissad's model is "CarbonVision"; cirnosad talks to "Carbon" (§9.0). The strongest table, Othello with 1,282 params vs a 108K ResNet, is a tie in distribution (62.2 ± 0.9 vs 61.0 ± 1.2, t = 1.4) and a real zero-shot 8×8 win (45.0 vs 37.0, t = 10.8) that comes from a size-agnostic, D4-equivariant Laplacian stencil; γ = 0 ties again (**verified** arithmetic). CarbonVision's 86.84% CIFAR-10 at 472K params is below 2015's ResNet-20 (91.25% at 0.27M). Full section: **§9.1–9.2**.
13. **Fold-KV is real long-context engineering, but its "flat 1M" is the lossy mode.** whyarethis's open code combines a window + sinks, top-k block unfolding from a 3-bit archive, and dyadic mean/variance bins (W + O(log T) bins, **verified here**). The flat 14.50 GiB at 1M missed 0/3 passkeys; exact recall needs unfold and O(T) host memory (verified by the project to 128K). **Verified here:** a bin is a Jensen lower bound on its log-mass, the variance term fixes it only at small logit spread, a needle inside a bin is lost (28.6 vs 5.1), and the RoPE channel mask is a phase-coherence (low-pass in ω) filter. SFourdrinier's error certificate is correct (0 violations in 20,000 trials) but loosens with head size (16.5 logits at d = 128). Full section: **§9.6–9.8**.
14. **NVIDIA's Dory2.0 4B is the (ω, γ) recipe done at scale, and the best template for tinylab.** Surfaced through AndreBuckingham's NPU port: a looped hybrid (14 + 24×k + 14 layers) of Gated DeltaProduct and NoPE attention, an adaptive-delta update across loops, loop-count mixing, loop-index conditioning, depth self-distillation and last-loop KV caching. One to four loops: AIME25 74.8 → 94.6, +7.25 points on a ten-task average ([page](https://research.nvidia.com/labs/nemotron/dory2.0/), [arXiv 2610.12582](https://arxiv.org/abs/2610.12582)). Full section: **§9.9**.
15. **Small, testable ideas from the batch.** A surprise-gated write strength β_t (Revedelune9's formula = Gated DeltaNet / Titans; in a toy it cuts post-shift error from 4.27 to 2.47, **verified here**). Keep the full complex amplitude per mode: two histories with the same real reading respond differently to the same pulse (**verified here**). cirnosad's "neural-glial" GPU/CPU split with online training fits the reconstructed small net + CPU hash table (**my inference**). Full section: **§9.3–9.4, §9.10**.

16. **Reading between the lines (§11, reconstruction).** Taking the vague posts at face value, the most plausible single design is a hybrid with two halves. A hashed context-mixing memory (n-gram counts + match model) runs on the CPU, learns online by counting, grows as it reads and "heals". A ~1.5M-parameter int8 byte-level core loops one shared block with a norm-free (ω, γ) rotate-and-damp state, fixed or "spectroscopy"-derived operators and a surprise-gated Householder memory. A PAQ-style gated logistic mixer joins the two. **Verified here:** a 1.0 MiB context-mixing model with no neural net reaches 2.21 bpb on held-out *War and Peace* text after one online pass and writes semi-coherent English. Closest adjacent work: Vals AI's hand-written 100M LM (1.54 bpb on enwik8, no training), DeepSeek's Engram n-gram memory, NVIDIA's Dory2.0, and published Hopfield, Kuramoto, Koopman and growth results. Top bet: the memory half does most of the work. Full section: **§11**.

**Ranked by expected value for a small-LM codebase** (my judgement; evidence in the sections):

| # | Mechanism | What it really is | Evidence | Closest literature |
|---|---|---|---|---|
| 1 | Hashed n-gram memory beside a small net ("32 MiB hash", g_copy gate) | Engram / n-gram embedding / context-mixing memory | screenshot; plausibility **verified here** (n-gram alone gives 2.05 bpb) | [Engram](https://arxiv.org/abs/2601.07372), PAQ/cmix ([LTCB](https://www.mattmahoney.net/dc/text.html)) |
| 2 | Fixed-state delta-rule / Householder-WY memory (no KV cache) | DeltaNet-family linear RNN | screenshot table; math **verified here** | [DeltaNet](https://arxiv.org/abs/2406.06484), [Gated DeltaNet](https://arxiv.org/abs/2412.06464), [DeltaProduct](https://arxiv.org/abs/2502.10297), [TTT](https://arxiv.org/abs/2407.04620), [Titans](https://arxiv.org/abs/2501.00663) |
| 3 | S² unit-vector state + norm-free rotate-and-damp residual (LLG) | Product-of-spheres nGPT/AKOrN with exact Lie-group steps | **shown in code**; math **verified here**; LLM benefit unshown (γ=0 ties) | [nGPT](https://arxiv.org/abs/2410.01131), [AKOrN](https://arxiv.org/abs/2410.13821) |
| 4 | Bounded states → "lossless" W8A8 (√3 bound) | Outlier-free activations by construction | **shown in code** (Othello: FP32 0.350 = INT8 0.349 MAE); LLM: screenshot | [LLM.int8()](https://arxiv.org/abs/2208.07339), [QuaRot](https://arxiv.org/abs/2404.00456), [Massive activations](https://arxiv.org/abs/2402.17762) |
| 5 | MP-2S optimizer + WSD 1−√ cooldown + SWA | Shampoo^(1/4)-whitened Muon with RMS grafting and auto shrinkage | **shown in code**; gain vs AdamW is an author assertion | [Shampoo](https://arxiv.org/abs/1802.09568), [SOAP](https://arxiv.org/abs/2409.11321), [Muon](https://kellerjordan.github.io/posts/muon/), [grafting](https://arxiv.org/abs/2002.11803), [WSD](https://arxiv.org/abs/2405.18392) |
| 6 | Weight-tied looping, test-time loop count | Universal / looped transformer | **shown in code**; "extra loops help" is **contradicted** by a community table for untuned loops; NVIDIA's Dory2.0 shows +7.25 points from 1 → 4 loops at 4B with the ELR recipe (§9.9) | [UT](https://arxiv.org/abs/1807.03819), [Geiping 2025](https://arxiv.org/abs/2502.05171), [Looped TF length gen.](https://arxiv.org/abs/2409.15647), [2612.25599](https://arxiv.org/abs/2612.25599) |
| 7 | "Spectroscopy": SVD of trained weights → replace with fixed analytic operators | Low-rank + structured-prior distillation, done by hand with an LLM | result **shown in code** (11 whitened operators); procedure is an author assertion | [SVD-LLM](https://arxiv.org/abs/2403.07378), [ASVD](https://arxiv.org/abs/2312.05821), [WeightWatcher/RMT](https://arxiv.org/abs/1810.01075) |
| 8 | Multigrid (Kadanoff V-cycle) pooling | Hierarchical / hourglass token pooling | **shown in code** (board); no LLM evidence | [Hourglass](https://arxiv.org/abs/2110.13711), [Funnel](https://arxiv.org/abs/2006.03236), [MEGABYTE](https://arxiv.org/abs/2305.07185) |
| 9 | Distillation from a strong teacher with soft targets | Knowledge distillation | **shown in code** | Hinton et al. 2015 ([arXiv 1503.02531](https://arxiv.org/abs/1503.02531)) |
| 10 | Per-channel (ω, γ) eigenvalues: learned rotation + decay, and non-positive eigenvalues in the memory | LRU/RetNet-style λ = γe^{iω}; DeltaNet with β ∈ (0, 2) or DeltaProduct | equivalences **verified here** (§5); S₅ result is a screenshot | [RetNet](https://arxiv.org/abs/2307.08621), [LRU](https://arxiv.org/abs/2303.06349), [Grazzi et al.](https://arxiv.org/abs/2411.12537), [DeltaProduct](https://arxiv.org/abs/2502.10297) |
| 11 | Elastic looping: shared block, adaptive-delta update across loops, mixed loop counts, loop-index conditioning, depth distillation, last-loop KV | NVIDIA Elastic Latent Recurrence (Dory2.0) | **established** (vendor report + open weights, §9.9) | [arXiv 2610.12582](https://arxiv.org/abs/2610.12582), [Dory2.0](https://research.nvidia.com/labs/nemotron/dory2.0/) |
| 12 | Surprise-gated write strength β_t in the delta-rule memory | Gated DeltaNet / Titans surprise | toy **verified here** (B8); proposed by Revedelune9 (§9.4) | [Gated DeltaNet](https://arxiv.org/abs/2412.06464), [Titans](https://arxiv.org/abs/2501.00663) |
| 13 | Long-context inference: window + sinks + top-k block unfold + dyadic mean/variance bins (only if serving attention models at long context) | StreamingLLM + Quest + InfLLM + KIVI | open code with receipts; lossy mode loses needles; math **verified here** (§9.6–9.8) | [StreamingLLM](https://arxiv.org/abs/2309.17453), [Quest](https://arxiv.org/abs/2406.10774), [InfLLM](https://arxiv.org/abs/2402.04617), [KIVI](https://arxiv.org/abs/2402.02750) |


---

## 11. Reading between the lines: reconstructed architecture

> **Where this sits.** This part comes right after the TL;DR on purpose. It is numbered 11 because §1–§10 already existed. §1–§10 test the posts against evidence. §11 does the opposite: it assumes the posters are describing one real system in vague words, and reconstructs the single most plausible design that fits all the hints. Everything here carries the label **reconstruction (my inference)** unless a line says otherwise. Each mechanism also gets a confidence: **directionally supported** (adjacent published work shows the mechanism works) or **speculative** (it fits the hints, but I found no close evidence). Numeric checks R1–R9: [analysis/reconstruction_checks.py](analysis/reconstruction_checks.py) → [output](analysis/reconstruction_checks_output.txt); the context-mixing model is [analysis/cm_tiny.c](analysis/cm_tiny.c). Every arXiv ID cited in §11 was checked against the arXiv API on 2026-12-26 and resolves to the title given.

### 11.0 The reconstruction in one paragraph

The system is probably a **hybrid predictor with two halves that learn at different speeds**. The fast, cheap half is an **analytic memory**: hashed n-gram counts and a match model that are updated by counting as text streams in, with no gradients (PAQ/cmix-style context mixing, or Engram-style hashed embeddings). It lives on the CPU, grows as it reads and "heals" when re-run on data. That is the "32 MiB hash", the "glial" part and "trained online". The slow, small half is a **~1.5M-parameter int8 byte-level neural core**: one weight-tied block looped K times. Its state is a set of norm-free unit vectors or complex numbers, each updated by an exact rotation plus damping (the (ω, γ) / LLG step). That is the "physics", the "spinor" and the "different algebra". Its token mixing is partly **fixed operators** (stencils, circulant/Fourier-like kernels, a fixed-state Householder/delta-rule memory with a surprise gate). These come from either a closed-form construction or a "spectroscopy" pass that replaces learned matrices with analytic ones after training. That is the "analytical core". A **gated logit mixer** blends the two halves per byte (g = 0.62, g_copy = 1.23 in the screenshot). Training is a short distillation or pretraining run with function-preserving growth of depth and loop count, then online updates of the memory half. On this reading, "better than transformers at tiny scale" is mostly the memory half doing what PAQ has done since 2002. Check R1 shows this: a 1.0 MiB context-mixing model with no neural net reaches 2.21 bpb and writes semi-coherent English after one pass over *War and Peace*.

### 11.1 The pieces, and which hint each one answers

| Piece | Hint it answers | Where it is discussed |
|---|---|---|
| Hashed n-gram / context-mixing memory, updated by counting | "1.55M neural + 32 MiB hash", "g_copy" ([post](https://x.com/cirnosad/status/2135925914651521208)); "trained online", "neural-glial GPU/CPU split" ([post](https://x.com/cirnosad/status/2136052010407588256)) | §1.2, §9.3, §11.6 |
| Tiny looped int8 byte core with a unit-norm (S², complex) state | "8x32x768 K4" header ([post](https://x.com/cirnosad/status/2135925914651521208)); "SU(2)/SL(2,ℂ)" names ([table](https://x.com/cirnosad/status/2136479348039516297)); the (ω, γ) post ([post](https://x.com/cirnosad/status/2136113304389255449)) | §a1, §a2, §5, §11.3 |
| Rotate-and-damp (Cayley + Möbius) update = exact integrator | "it's just a broken ODE solution" ([post](https://x.com/cirnosad/status/2136729651821302106)) | §a2, §11.3 |
| Fixed analytic operators from "spectroscopy" | "a literal physics-based analytical layer … you can strip out" ([post](https://x.com/cirnosad/status/2135896226998727062)) | §b1, §b3, §11.2 |
| Weights written by formula | priority claim on Looped Weight-Space Programming ([post](https://x.com/cirnosad/status/2136687648995692665)) | §7, §11.2 |
| Householder / delta-rule memory with a surprise gate | Householder-WY table ([post](https://x.com/designerofevery/status/2136212326214758595)); O(5) det −1 ([post](https://x.com/max_roisch/status/2136480909570281658)); β_t gate ([post](https://x.com/Revedelune9/status/2136324743368507420)) | §c2, §8, §9.4 |
| Growth of depth and loops | "It grows this out as it trains" ([post](https://x.com/cirnosad/status/2136052010407588256)); "zero-shock growth" ([post](https://x.com/WalkureAlice/status/2136434502096527406)) | §6, §11.5 |
| Same "embryo" for every task | ([post](https://x.com/cirnosad/status/2136043598499971239)) | §11.2 (a shared analytic core plus task-specific memory) |
| Timed pulses and phase | "pulsed activations with timing … Resonant Spinor Field" ([post](https://x.com/cirnosad/status/2136317745109279182)) | §9.4, §11.3 |

### 11.2 (a) Analytical core: what can be computed instead of trained

**A1. "Spectroscopy": find analytic structure in trained weights, then replace it.**
- *Implied claim.* A trained net contains "a literal physics-based analytical layer" that can be stripped out ([post](https://x.com/cirnosad/status/2135896226998727062)); MarsMV4 already ships 11 whitened fixed operators (§b3).
- *Adjacent literature.* Structured matrices replace dense layers at matched accuracy: Monarch ([2204.00595](https://arxiv.org/abs/2204.00595)), "Compute Better Spent" ([2406.06248](https://arxiv.org/abs/2406.06248)). A fixed Fourier transform can replace attention for most of the accuracy: FNet ([2105.03824](https://arxiv.org/abs/2105.03824)). The depth map of LLM hidden states is close to linear and has a few dominant modes ([Koopman subspaces, 2611.29113](https://arxiv.org/abs/2611.29113)).
- *Math.* Write W = C(k) + U Vᵀ + E. C(k) is a circulant (a convolution) with kernel k, so it costs n numbers instead of n². U Vᵀ is low-rank and E is noise. The kernel is the average of W along its wrapped diagonals; the "spectrum" is the FFT of that kernel. If the kernel is a damped cosine, two numbers (ω, γ) describe it.

~~~python
k_hat = np.array([np.mean([W[i, (i + d) % n] for i in range(n)]) for d in range(n)])   # diagonal average
C_hat = np.array([np.roll(k_hat, i) for i in range(n)])                                # analytic part (n params)
U, S, Vt = np.linalg.svd(W - C_hat); low_rank = S[0] * np.outer(U[:, 0], Vt[0])          # what is left
~~~

  **Check R9:** a 256×256 matrix built from a damped-cosine kernel (ω = 0.7) plus a rank-1 term and noise is recovered as 256 + 512 numbers instead of 65,536 with 4.0% relative error; the fitted kernel has correlation 0.9996 with the true one and its peak frequency is 0.687 (true 0.7). **verified here** (synthetic; this shows the method, not that real weights have this structure).
- *Confidence.* **directionally supported** (structured replacements work; whether *English* has a physics kernel is speculative).
- *Falsify (laptop).* Train a 1–5M byte model on 50 MB of text. For each matrix, fit circulant + rank-r and Monarch approximations, swap them in, and measure the bpb change with and without 200 steps of repair fine-tuning. If no layer can be swapped for < 0.02 bpb, the "analytic layer" claim fails at this scale.

**A2. Weights written by formula (no gradient descent).**
- *Implied claim.* The author says he had "Looped Weight-Space Programming" first ([post](https://x.com/cirnosad/status/2136687648995692665)); "one-shot, no hyperparameters" ([post](https://x.com/cirnosad/status/2136043598499971239)).
- *Adjacent literature.* LLM-written looped transformer weights solve Maze-Hard ([2612.41432](https://arxiv.org/abs/2612.41432)). Most striking: Vals AI's "[A Language Model Built by Hand](https://www.vals.ai/research/hand-built-language-model)" (2026-12-21). About 200 agents wrote every weight of a 100M-parameter, 1,024-layer transformer with no gradients, no least squares and no corpus statistics. It scored **1.54 bits per byte on the last 5 MB of enwik8**, better than PPMd (1.85) on the same data. It is 96.4% zeros, has no positional embeddings or normalisation, and runs a register machine in its attention heads. Also: compiling programs into frozen MoE experts in closed form ([2612.04520](https://arxiv.org/abs/2612.04520)); compiling a trained story model into another model's layers ([LM2, 2611.29577](https://arxiv.org/abs/2611.29577)); Tracr ([2301.05062](https://arxiv.org/abs/2301.05062)).
- *Math.* A transformer is a program: attention heads are lookups keyed by content or position, MLPs are piecewise-linear tables. An agent that knows what it wants computed can write the matrices directly. The hand-built model shows that the *in-context* part of language modelling (copying, counting what came before in the chunk) can be written down; what it lacks is stored knowledge, which is exactly what a hashed memory supplies.
- *Confidence.* **directionally supported** (it is now shown that agents can write a working LM by hand at 1.54 bpb).
- *Falsify.* Hand-write (or have a local model write) a 2-layer byte transformer that implements "predict the byte that followed the last occurrence of the current 3-byte context" (an induction/match head). Measure bpb on held-out text against the match model in [cm_tiny.c](analysis/cm_tiny.c). If the written model cannot reach the match model's bpb, written weights do not explain the "analytical core".

**A3. Fixed physics stencils for token mixing.**
- *Implied claim.* The Othello model's spatial operator is a fixed 9-point Laplacian with one learned scalar and still beats a 108K ResNet off-distribution ([post](https://x.com/designerofevery/status/2136069686114517266)); "Kadanoff V-cycle" pooling (§a4).
- *Adjacent literature.* FNet ([2105.03824](https://arxiv.org/abs/2105.03824)); fixed-kernel SSMs, where the S4/LRU convolution kernel is a sum of damped cosines (§5.2).
- *Math.* On a sequence, the 1-D analogue of the Laplacian is the kernel [1, −2, 1]; a damped-oscillator recurrence h_t = γe^{iω}h_{t−1} + x_t is a fixed infinite kernel γ^k e^{iωk}. With a fixed bank of (ω, γ) values, the whole token-mixing layer has zero learned weights and only a learned readout.
- *Confidence.* **directionally supported** for mixing; **speculative** that it matches learned mixing on text.
- *Falsify.* Freeze a bank of 64 (ω, γ) channels (log-spaced ω, γ ∈ {0.9, 0.99, 0.999}) as the only token mixer of a 1M-parameter byte model; train only the channel-wise MLPs. Compare bpb to the same model with learned diagonal (ω, γ) (LRU-style). A gap > 0.1 bpb means fixed stencils are not enough.

**A4. Reservoir and Koopman operators: a fixed dynamical core with a trained readout.**
- *Implied claim.* The "embryo" is reused across chess, Othello and English ([post](https://x.com/cirnosad/status/2136043598499971239)), which fits a fixed dynamical core plus task-specific readouts.
- *Adjacent literature.* Next-generation reservoir computing ([2106.07688](https://arxiv.org/abs/2106.07688)); reservoir computing as a character-level LM ([2507.15779](https://arxiv.org/abs/2507.15779)); Koopman-informed RNNs ([2410.23467](https://arxiv.org/abs/2410.23467)); Koopman analysis of sequence nets ([2102.07824](https://arxiv.org/abs/2102.07824)); LLM depth maps are near-linear Koopman operators ([2611.29113](https://arxiv.org/abs/2611.29113)).
- *Math.* Koopman: lift the state into features g(x) in which the dynamics are linear, g(x_{t+1}) ≈ K g(x_t). The eigenvalues of K are exactly the per-mode γe^{iω}, so the (ω, γ) lens is the Koopman spectrum. DMD fits K by least squares from a trajectory.

~~~python
K = Z[:, 1:] @ np.linalg.pinv(Z[:, :-1])           # DMD: best linear map from each state to the next
omega, gamma = np.abs(np.angle(np.linalg.eigvals(K))), np.abs(np.linalg.eigvals(K))
~~~

  **Check R5:** DMD recovers (ω, γ) = (0.3, 0.98) and (1.1, 0.9) exactly from a noisy trajectory, and a 5-function lift of a nonlinear pendulum predicts 400 steps ahead with 1e-4 rad error. **verified here.**
- *Confidence.* **directionally supported** (operators can be fitted in closed form); **speculative** that a fixed core is shared across tasks.
- *Falsify.* Run DMD on the hidden states of a trained small LM across loop iterations or layers. If one linear K predicts the next state with < 20% error (the 2611.29113 figure), replace the looped block by K plus a nonlinearity at the readout and measure the bpb cost.

**What can be computed rather than trained (summary).**

| Component | Computable how | Confidence |
|---|---|---|
| Hashed n-gram / match memory | counting (no gradients), online | directionally supported (R1, PAQ, Engram) |
| Positional structure | rotation by fixed ω (RoPE / phasors), no position table | directionally supported |
| Token mixing | fixed (ω, γ) kernels, stencils, Fourier | directionally supported (FNet, SSMs) |
| Recurrent block's state update | exact Cayley rotation + damping, no norm layer | directionally supported (§a2, R4) |
| Induction / copy heads | written by hand (Vals, Tracr) | directionally supported |
| Readout mixer | online logistic mixing (PAQ) | directionally supported (R1) |
| Semantic knowledge in the core | still needs data (training or distillation) | not computable |

### 11.3 (b) Physics-driven mechanisms

**B1. LLG rotate-and-damp as an exact, norm-free integrator.**
- *Implied claim.* The update is "a broken ODE solution" ([post](https://x.com/cirnosad/status/2136729651821302106)); SU(2)/SL(2,ℂ) variants ([table](https://x.com/cirnosad/status/2136479348039516297)).
- *Adjacent literature.* Cayley-parametrised orthogonal RNNs, scoRNN ([1707.09520](https://arxiv.org/abs/1707.09520)) and expRNN ([1901.08428](https://arxiv.org/abs/1901.08428)); nGPT on the hypersphere ([2410.01131](https://arxiv.org/abs/2410.01131)); SympNets ([2001.03750](https://arxiv.org/abs/2001.03750)).
- *Math.* The Cayley map (I − Ω/2)⁻¹(I + Ω/2) of a skew matrix Ω is exactly orthogonal, so it rotates without changing length, whatever the step size. Damping is a separate exact step toward a target direction (§a2). An exact or symplectic step keeps energy bounded over long loops; a plain residual step (explicit Euler) does not.

~~~python
Cay = np.linalg.solve(I - Om / 2, I + Om / 2)      # exact rotation; length preserved for any step size
~~~

  **Check R4:** a harmonic oscillator over 10,000 steps at dt = 0.1: explicit Euler energy grows from 0.5 to 8.2e42, leapfrog stays at 0.4988, Cayley stays at 0.500000000000. **verified here.** This is why a looped block with an exact rotation can run many loops without normalisation.
- *Confidence.* **directionally supported** (stability); the LM benefit is unshown (γ = 0 ties, §TL;DR 5).
- *Falsify.* Loop one block K = 1…32 at inference in three versions: a plain residual, residual + RMSNorm, and Cayley rotate-and-damp. Plot bpb and hidden-norm drift against K. The physics claim needs the Cayley version to keep improving or stay flat where the others degrade.

**B2. Oscillator networks: phase, synchrony and binding.**
- *Implied claim.* "Timed pulses require a resonant spinor field" ([post](https://x.com/cirnosad/status/2136317745109279182)); "the binding problem" ([post](https://x.com/cirnosad/status/2136067230232449124)).
- *Adjacent literature.* AKOrN ([2410.13821](https://arxiv.org/abs/2410.13821)) and its follow-up on coupling oscillators with threshold units ([2505.03648](https://arxiv.org/abs/2505.03648)); "Attention by Synchronization in Coupled Oscillator Networks" ([2606.12059](https://arxiv.org/abs/2606.12059)), which derives an attention operation from Kuramoto dynamics on the sphere; coRNN ([2010.00951](https://arxiv.org/abs/2010.00951)); LinOSS ([2410.03943](https://arxiv.org/abs/2410.03943)).
- *Math.* Kuramoto: dθ_i/dt = ω_i + (1/N) Σ_j K_ij sin(θ_j − θ_i). Units that are strongly coupled lock their phases (bind); weakly coupled groups drift apart. The order parameter r = ‖mean e^{iθ}‖ measures binding. **Check R8:** two groups of 20 with intra-coupling 2.0 and inter-coupling 0.05 lock internally (r = 0.999 each) but not to each other (r over all 40 averages 0.62 and swings from 0.00 to 0.999). **verified here.** Binding by phase is a natural way to group bytes into words or entities without extra parameters.
- *Confidence.* **directionally supported** (vision/reasoning results in AKOrN); **speculative** for text.
- *Falsify.* Replace one MLP of a small byte model with an AKOrN block (T = 4 Kuramoto steps on S² units, learned coupling). Compare bpb and a word-boundary probe (does phase cluster by word?). No gain and no clustering means no binding benefit at this scale.

**B3. Energy-based layers: Hopfield and Hamiltonian views.**
- *Implied claim.* A "Lagrangian" model of the dynamics (the critique in [julioxlemos](https://x.com/julioxlemos/status/2136130558837277103) shows that this is what readers took the posts to mean); the soliton paper's energy arguments (§4).
- *Adjacent literature.* Modern Hopfield networks = attention ([2008.02217](https://arxiv.org/abs/2008.02217)); Energy Transformer ([2302.07253](https://arxiv.org/abs/2302.07253)); Hamiltonian NNs ([1906.01563](https://arxiv.org/abs/1906.01563)); Lagrangian NNs ([2003.04630](https://arxiv.org/abs/2003.04630)); Neural ODEs ([1806.07366](https://arxiv.org/abs/1806.07366)).
- *Math.* With stored patterns X and energy E(ξ) = −(1/β) log Σ exp(β Xᵀξ) + ½‖ξ‖², one gradient step ξ ← X softmax(β Xᵀξ) is exactly an attention read, and it never raises E. **Check R3:** energy −0.325 → −0.521 → −0.527 → −0.534 over three steps, and a noisy query lands on its stored pattern (cosine 0.9999). **verified here.** So "attention is a physical relaxation" is a published identity, not a new discovery.
- *Confidence.* **directionally supported** (identity); **speculative** that an explicit Lagrangian helps an LM.
- *Falsify.* Swap softmax attention for K = 2 Hopfield relaxation steps with a shared β and compare bpb; then swap the MLP for an HNN-style gradient of a learned scalar energy. Equal bpb at fewer parameters would support the energy view.

**B4. Dissipation and the edge of stability ("unstable soliton").**
- *Implied claim.* "Consciousness might be an unstable soliton" ([post](https://x.com/cirnosad/status/2135614657029144992)); sleep/wake schedule ([post](https://x.com/cirnosad/status/2135372945803686039)).
- *Adjacent literature.* Echo-state reservoirs work best near spectral radius 1 ([2106.07688](https://arxiv.org/abs/2106.07688)); LRU initialises eigenvalues just inside the unit circle (§5); a contracting loop was measured in the Othello table (Lyapunov −0.30, §9.1).
- *Math.* With per-mode eigenvalue γe^{iω}, memory length is about 1/(1 − γ). γ slightly below 1 gives long memory and still contracts; γ = 1 is marginal (a "soliton" that neither decays nor grows). A "sleep" phase can be read as a period of extra damping (γ lowered) that consolidates, and "wake" as γ near 1.
- *Confidence.* **speculative.**
- *Falsify.* Train with γ fixed at {0.9, 0.99, 0.999} versus learned, and add a periodic "sleep" phase (raise damping for 5% of steps). If sleep does not change bpb or long-range recall, drop it.

### 11.4 (c) Different algebra

**C1. Complex, spinor, SU(2) and quaternion states.**
- *Implied claim.* "Without losing the complex values! Now we have omega and gamma" ([post](https://x.com/cirnosad/status/2136113304389255449)); "SU(2)+Glial", "SU(2)+NoPE+Ternary" (§6).
- *Adjacent literature.* Deep Complex Networks ([1705.09792](https://arxiv.org/abs/1705.09792)); unitary RNNs ([1511.06464](https://arxiv.org/abs/1511.06464)); quaternion NLP networks ([1906.04393](https://arxiv.org/abs/1906.04393)); Quaternion-Tucker ZigZag networks, which claim to halve transformer backbone parameters and allow "zero-loss continual scaling" ([2611.33983](https://arxiv.org/abs/2611.33983)).
- *Math.* A complex number is a scaled 2-D rotation; a unit quaternion is an SU(2) rotation of 3-D space acting on S² (the spinor picture of §a1). A quaternion product shares 4 real numbers across 16 real multiplies, so a quaternion linear layer has 1/4 of the parameters of a real one of the same width. That is a concrete source of "same quality at a fraction of the size".
- *Confidence.* **directionally supported** (4× parameter sharing is real; the quality cost is measured in the cited papers).
- *Falsify.* Swap the MLPs of a 2M byte model for quaternion (Hamilton-product) layers at the same width (4× fewer MLP parameters) and compare bpb with a real model of equal parameter count.

**C2. Clifford / geometric algebra.**
- *Implied claim.* Spinors, rotors and "SL(2,ℂ)" language (§a2, §4).
- *Adjacent literature.* Geometric Algebra Transformer ([2305.18415](https://arxiv.org/abs/2305.18415)); Clifford group equivariant networks ([2305.11141](https://arxiv.org/abs/2305.11141)); choosing a geometric algebra for transformers ([2311.04744](https://arxiv.org/abs/2311.04744)). All are for geometric data, not text.
- *Math.* In a geometric algebra, a rotor R = exp(−Bθ/2) rotates any multivector by R x R̃. An S² spin is the grade-1 part; the LLG precession is a rotor whose bivector is B×s. So "spinor attention" can be written as rotor-weighted bilinear forms.
- *Confidence.* **speculative** for language.
- *Falsify.* Not worth a run before C1; if C1 helps, try a Cl(3,0) multivector state of 8 numbers per channel.

**C3. Reflections and negative eigenvalues (Householder / O(n)).**
- *Implied claim.* Householder-WY beats pairwise LLG ([post](https://x.com/designerofevery/status/2136212326214758595)); O(5) det = −1 lifting solves S₅ ([post](https://x.com/max_roisch/status/2136480909570281658)).
- *Adjacent literature.* DeltaProduct ([2502.10297](https://arxiv.org/abs/2502.10297)); Gated DeltaNet ([2412.06464](https://arxiv.org/abs/2412.06464)); NVIDIA's Dory2.0 uses Gated DeltaProduct at 4B ([2610.12582](https://arxiv.org/abs/2610.12582)).
- *Math.* A Householder step I − 2kkᵀ has eigenvalue −1 (ω = π). Products of a few give any orthogonal map, which is what state tracking (parity, permutations) needs. Already **verified here** in §5 (C9).
- *Confidence.* **directionally supported.**

**C4. Ternary and low-bit weights.**
- *Implied claim.* "SU(2)+NoPE+Ternary" (§6); "1.55 MB" for "1.55M neural".
- *Adjacent literature.* BitNet b1.58 ([2402.17764](https://arxiv.org/abs/2402.17764)); low-bit n-gram tables ([2610.31646](https://arxiv.org/abs/2610.31646)) and gate-aware precision for Engram rows ([2610.35985](https://arxiv.org/abs/2610.35985)).
- *Math.* **Check R7:** 1.55M parameters are 1.55 MB at int8, 3.10 MB at fp16 and 0.31 MB at 1.58 bits. So "1.55 MB" = 1.55M int8 weights, matching the header. Absmean ternary rounding of a Gaussian matrix leaves 51% relative weight error but output cosine 0.885; trained-in ternary (quantisation-aware) recovers most of the gap in BitNet. **verified here.**
- *Confidence.* **directionally supported.**

**C5. Binding by phase: VSA / FHRR = RoPE.**
- *Implied claim.* Rotations carry meaning and position; "tokens are rotational directions. They fold into one another" ([post](https://x.com/whyarethis/status/2136595833969877286)).
- *Adjacent literature.* Hyperdimensional computing / VSA survey ([2111.06077](https://arxiv.org/abs/2111.06077)); Generalized HRR ([2405.09689](https://arxiv.org/abs/2405.09689)); quantised-phase FHRR ([2604.25939](https://arxiv.org/abs/2604.25939)).
- *Math.* In FHRR every vector is a list of unit phasors e^{iφ}. Binding multiplies phasors (adds phases), which is exactly what RoPE does to a key at a position; unbinding multiplies by the conjugate; bundling adds. So a single complex state can hold many key→value pairs.

~~~python
mem = (keys[ids] * vals[ids]).sum(0)                 # bind = phase add, bundle = sum
rec = mem * np.conj(keys[q])                         # unbind = phase subtract, then nearest neighbour
~~~

  **Check R6:** in 512 phasors with a 1,000-item codebook, recall is 100% for 20 pairs, 84% for 50, 52% for 100 and 13.5% for 200. **verified here.** This is the capacity limit of any fixed-size state (compare §5.4: fixed states cannot match softmax recall), and the reason a hashed memory is needed beside it.
- *Confidence.* **directionally supported.**

**C6. Tropical (max-plus) algebra.**
- *Adjacent literature.* ReLU networks are tropical rational maps ([1805.07091](https://arxiv.org/abs/1805.07091)).
- *Math.* As β → ∞, log-sum-exp becomes max, so softmax attention becomes a max-plus (tropical) product and a Viterbi step. A model "computed" rather than trained (A2) is naturally a tropical program.
- *Confidence.* **speculative**; no post hints at it directly.

### 11.5 (d) Models that grow as they learn

**D1. Function-preserving growth of width and depth.**
- *Implied claim.* "It grows this out as it trains" ([post](https://x.com/cirnosad/status/2136052010407588256)); "online zero-shock growth 2L → 12L (shock = 0.00e+00)" (§6).
- *Adjacent literature.* Net2Net ([1511.05641](https://arxiv.org/abs/1511.05641)); bert2BERT ([2110.07143](https://arxiv.org/abs/2110.07143)); LiGO ([2303.00980](https://arxiv.org/abs/2303.00980)); Masked Structural Growth, 2× faster pretraining ([2305.02869](https://arxiv.org/abs/2305.02869)); G_stack ([2405.15319](https://arxiv.org/abs/2405.15319)).
- *Math.* Widen by copying hidden units and splitting their outgoing weights; deepen by inserting a residual block whose output projection is zero. Both leave the function unchanged at the moment of growth ("shock = 0"). Stacking a copy of a block is not function-preserving; it is a warm start.
- **Check R2:** Net2WiderNet 32 → 40 hidden units changes outputs by 2e-14; a zero-init residual block changes them by exactly 0; applying a block twice changes them by 50%. **verified here.**
- *Confidence.* **directionally supported.**
- *Falsify.* Train a byte model by growing 2 → 4 → 8 layers (zero-init) at fixed token budget versus training 8 layers from scratch. MSG reports ~2× savings at the same loss; if growth gives no saving at 1–10M parameters, it does not explain the small compute budget.

**D2. Self-expanding networks (grow where needed).**
- *Adjacent literature.* Self-Expanding Neural Networks ([2307.04526](https://arxiv.org/abs/2307.04526)) add neurons and layers when a natural-gradient criterion says capacity would help.
- *Math.* Add a unit when the expected loss drop from its best initialisation exceeds a threshold. Combined with D1, "the embryo evolves its own architecture" ([question](https://x.com/OrderMultipolar/status/2136051372185497977)).
- *Confidence.* **speculative** as the author's method; the mechanism is published.

**D3. Learning at test time: fast weights, TTT, Titans, dynamic evaluation.**
- *Implied claim.* "Can be used and trained online"; "heals" when retrained ([post](https://x.com/cirnosad/status/2136052010407588256)); the β_t surprise gate ([post](https://x.com/Revedelune9/status/2136324743368507420)).
- *Adjacent literature.* Fast weights ([1610.06258](https://arxiv.org/abs/1610.06258)); TTT layers ([2407.04620](https://arxiv.org/abs/2407.04620)); Titans ([2501.00663](https://arxiv.org/abs/2501.00663)); dynamic evaluation ([1709.07432](https://arxiv.org/abs/1709.07432)), revisited for LLMs ([2403.01518](https://arxiv.org/abs/2403.01518)).
- *Math.* A TTT/delta-rule layer takes one gradient step per token on an inner loss ½‖S k − v‖²: S ← S + β(v − S k)kᵀ (§c3). Dynamic evaluation does the same on the real weights, using the text being read. Both are the same thing PAQ does with its counts: keep learning while predicting. A surprise gate sets β from the error size (§9.4, B8).
- *Confidence.* **directionally supported.**
- *Falsify.* Evaluate a trained small model on a long book with and without dynamic evaluation (one SGD step per 256-byte chunk on the last layers). Krause et al. report sizeable gains; measure the bpb drop and compare it with what the hash memory alone gives.

**D4. A memory that grows by counting.**
- *Implied claim.* The "32 MiB hash" plus "trained online"; the "glial" CPU half.
- *Adjacent literature.* Engram ([2601.07372](https://arxiv.org/abs/2601.07372)) and follow-ups (TN-gram [2606.08347](https://arxiv.org/abs/2606.08347); low-bit [2610.31646](https://arxiv.org/abs/2610.31646); GateRQ [2610.35985](https://arxiv.org/abs/2610.35985), which reports DeepSeek-V4.1-Flash spends 196B parameters on Engram and loses 36.8 PopQA points without it); NGM, a training-free n-gram memory ([2605.16893](https://arxiv.org/abs/2605.16893)); infini-gram ([2401.17377](https://arxiv.org/abs/2401.17377)).
- *Math.* For each context hash h and next symbol, keep an adaptive probability p ← p + (bit − p)/(n + 1.6) with a visit count n. Adding text only increments counts, so the memory "grows" in what it knows without gradient descent, and re-running on clean data "heals" it.
- *Confidence.* **directionally supported** (Engram at scale; R1 at tiny scale).

**D5. Growing the loop count.**
- *Adjacent literature.* NVIDIA's Elastic Latent Recurrence and Dory2.0 ([2610.12582](https://arxiv.org/abs/2610.12582), [page](https://research.nvidia.com/labs/nemotron/dory2.0/)): mixed loop counts per update, loop-index conditioning, an adaptive-delta update s ← s + β̂ ⊙ (r − s), and depth self-distillation (one-loop average 38.5 → 43.3).
- *Math.* Growth in compute without growth in parameters. Train with K sampled from {1, …, K_max}; raise K_max over training ("grows as it trains").
- *Confidence.* **directionally supported** (established at 4B).

### 11.6 (e) Better than transformers at tiny scale

**E1. The likely secret of "1.55 MB semi-coherent English": context mixing.**
- *Implied claim.* "1.55M neural + 32 MiB hash", gate g = 0.62, g_copy = 1.23 ([post](https://x.com/cirnosad/status/2135925914651521208)); "1000x smaller than SotA … 100x faster" ([post](https://x.com/cirnosad/status/2133524059229130990)).
- *Adjacent literature.* Context mixing ([Wikipedia](https://en.wikipedia.org/wiki/Context_mixing)); Mahoney's [Large Text Compression Benchmark](http://mattmahoney.net/dc/text.html) (enwik8 sizes as listed there: cmix v21 14,623,723 bytes = 1.17 bpb; nncp v3.2 14,915,298 = 1.19 bpb; lstm-compress v3 20,318,653 = 1.63 bpb; 7-Zip PPMd order 10: 21,197,559 = 1.70 bpb); NNCP ([paper](https://bellard.org/nncp/nncp_v2.pdf)); "Language Modeling Is Compression" ([2309.10668](https://arxiv.org/abs/2309.10668)). These compressors learn *only while reading*, with models of a few MB, and reach 1.2–1.7 bpb on Wikipedia text with no pretraining.
- *Math.* Predict one bit at a time. Each context model i (orders 0–6, a word context, a match model) gives p_i. Mix in the logistic domain: p = σ(Σ_i w_i · ln(p_i/(1 − p_i))), with w chosen by the partial byte and updated online by w_i += η (bit − p) ln(p_i/(1 − p_i)). Each model's p_i is an adaptive count (D4). The screenshot's z = g·z_net + g_copy·z_hash is the same mixer with two inputs, one of them a neural net.

~~~python
st = np.log(p_i / (1 - p_i))                       # each context model's prediction, in logits
p = 1 / (1 + np.exp(-(w[c0] @ st)))                 # logistic mixer, weight set chosen by the partial byte c0
w[c0] += lr * (bit - p) * st                        # online update: the mixer learns while it predicts
~~~

  **Check R1** ([cm_tiny.c](analysis/cm_tiny.c), 8 hashed context models + match model + one logistic mixer, online over *War and Peace*, 3.36 MB):

| Memory budget | bpb over the whole book | bpb on the last 10% |
|---|---|---|
| 0.26 MiB | 2.64 | 2.55 |
| 1.51 MiB (no match model) | 2.31 | 2.27 |
| 1.01 MiB (with match model) | 2.27 | 2.21 |
| 4.01 MiB | 2.02 | 1.96 |
| 28.0 MiB (≈ the "32 MiB hash") | 1.84 | 1.77 |

  Sample with frozen weights at 1.01 MiB, T = 0.5: "The only conception that can explain the movement of the peoples is that could be complete absence of freedom. To forms mence. But if the And and donations to conting more indiers…". At 28 MiB: "The life of the nations is not contained in the lives of a few men and it in its of expering the number of public domain…". **verified here.** That is "semi-coherent English" from about 1 MB with no neural network and one pass over 3 MB of text (part of it is copied from the book by the match model). For comparison, the earlier zero-parameter n-gram reached 2.05 bpb with 13.5 MiB of tables (§1.4).
- *Confidence.* **directionally supported** (strongest bet).
- *Falsify.* The decisive test is unchanged from §1.5: the same small net with and without the hashed memory, and the hashed memory with only a logistic mixer and no net. If the memory-only mixer is within ~0.1 bpb of the full system, the "1.55M neural" part is not doing the heavy lifting.

**E2. Hashed n-gram embeddings inside the net (Engram family).**
- *Adjacent literature.* N-Grammer ([2207.06366](https://arxiv.org/abs/2207.06366)); Over-Tokenized Transformer ([2501.16975](https://arxiv.org/abs/2501.16975)); Engram ([2601.07372](https://arxiv.org/abs/2601.07372)); kNN-LM ([1911.00172](https://arxiv.org/abs/1911.00172)); RETRO ([2112.04426](https://arxiv.org/abs/2112.04426)).
- *Math.* Instead of mixing probabilities at the output (E1), look up a vector e[hash(previous n bytes)] and add it to the residual stream through a gate. Engram's U-shaped scaling law says a fixed parameter budget is best split between computation and lookup memory.
- *Confidence.* **directionally supported.**

**E3. Byte-level small models and the gate.**
- *Adjacent literature.* Bolmo, byte-level next-generation LMs ([2512.15586](https://arxiv.org/abs/2512.15586)); TinyStories, coherent English at < 10M parameters on a narrow distribution ([2305.07759](https://arxiv.org/abs/2305.07759)).
- *Math.* A per-byte gate g(x) chooses between the memory's prediction (good on frequent local patterns and exact copies) and the net's (good on longer-range syntax). g_copy > 1 means the memory is trusted more than the net, as expected when the net is tiny.
- *Confidence.* **directionally supported.**

### 11.7 Block diagram

```mermaid
flowchart LR
  B[Byte stream] --> H[Context hashes, orders 0-6 + word]
  B --> E[Byte embedding int8]
  H --> M[(Hashed count tables 32 MiB on CPU<br/>updated by counting, online)]
  B --> MM[Match model<br/>longest repeat]
  E --> L{{Looped block x K<br/>shared weights, ~1.5M int8}}
  subgraph Core[Analytic + physics core]
    L --> R[Rotate: Cayley step, fixed or learned omega]
    R --> D[Damp: gamma, Mobius step toward target]
    D --> F[Fixed operators: stencils, circulant kernels]
    F --> S[(Fixed-state Householder delta memory<br/>surprise-gated beta_t)]
    S --> L
  end
  M --> PM[Memory logits z_hash]
  MM --> PM
  L --> PN[Net logits z_net]
  PN --> X[Gated logistic mixer<br/>z = g z_net + g_copy z_hash]
  PM --> X
  X --> O[Next-byte distribution]
  O -. online update .-> M
  O -. online update .-> X
  O -. surprise .-> S
  G[Growth controller: zero-init layers, more loops] -. grows .-> L
  SP[Spectroscopy: SVD/FFT of trained W to analytic kernels] -. replaces .-> F
```

### 11.8 Minimal v0 recipe (for a local model to follow)

1. **Data.** 100–200 MB of English text as raw bytes (e.g. a Wikipedia or books subset). Hold out the last 5 MB.
2. **Memory half first.** Build the context-mixing memory of [cm_tiny.c](analysis/cm_tiny.c) in the training framework: orders 0–6 + a word context, 2^20 slots per order (≈ 24–32 MiB), adaptive-count probabilities, and a match model. Run it alone over the data. Record held-out bpb. This is the baseline any neural part must beat.
3. **Neural core.** A byte embedding (256 × 256), one shared block looped K ∈ {1…4} times (width 256, ~1.5M parameters). State per channel: unit-norm pairs (complex) or S² vectors updated by Cayley rotation + damping, no LayerNorm. Token mixing: a diagonal complex recurrence h_t = γe^{iω}h_{t−1} + Bx_t (initialise ω log-spaced, γ ∈ [0.9, 0.999]) and a small Gated DeltaProduct memory (2 Householder steps, β_t = σ(w·x_t + a·surprise)). NoPE.
4. **Mixer.** Feed the memory's per-bit logits and the net's logits to a logistic mixer selected by the partial byte; train the net and the mixer jointly with cross-entropy while the memory keeps counting.
5. **Schedule.** AdamW or Muon, WSD (warmup 2%, stable, 20% cooldown). Sample K per batch (ELR-style) and add a loop-index embedding. Start with 2 layers inside the loop and grow to 4 with zero-init blocks at 30% and 60% of training.
6. **Distil (optional).** Add a KL term to a larger byte model's next-byte distribution.
7. **Spectroscopy pass.** After training, fit circulant + low-rank approximations to each matrix; keep the ones that cost < 0.01 bpb; quantise everything else to int8 (or ternary with QAT).
8. **Online phase.** At inference, keep updating the memory counts and (optionally) one dynamic-evaluation step per 256 bytes on the mixer and last layer.
9. **Report.** Held-out bpb for: memory only; net only; full system; full system with the LLG step swapped for a plain residual + RMSNorm; and with growth disabled. Count the memory in the size.

### 11.9 The five bets most likely to explain the reported results (ranked)

1. **The hashed context-mixing memory does most of the work.** "1.55M neural + 32 MiB hash" with g_copy > 1 is a PAQ-style mixer; a 1 MiB mixer alone writes semi-coherent English (R1). Directionally supported by PAQ/cmix, Engram and §1.
2. **Online learning is the "grows as it learns" and "heals" claim.** Counting memory plus test-time updates (delta rule, dynamic evaluation, surprise-gated β) give a model that improves while it reads, with a CPU/GPU split by time constant. Directionally supported (TTT, Titans, dynamic evaluation, R1, B8).
3. **A looped, norm-free (ω, γ) core gives stability and size efficiency, not magic.** Exact rotations allow many loops with no normalisation and clean int8; Dory2.0 shows looping with a Householder memory works at scale. Directionally supported (R4, §5, Dory2.0); the LLG-specific gain is unshown.
4. **Parameter sharing through algebra and fixed operators is what makes "1.55M" small.** Weight tying across loops, quaternion/complex sharing, fixed (ω, γ) kernels and spectroscopy replacements cut parameters several-fold at a small bpb cost. Directionally supported (FNet, Monarch, quaternion NLP, R9).
5. **Function-preserving growth plus distillation explains the small compute budget.** Zero-shock growth and loop-count growth with self-distillation cut training cost about 2× (MSG, Dory2.0). Directionally supported.

Not in the top five: Kuramoto binding, Clifford algebra and tropical algebra (speculative for text), and the "physics-derived" Lagrangian layers (published identities, no evidence of an LM gain).

---

## 1. Lead: the "1.55 MB LLM trained on < 200 MB of data"

### 1.1 The primary post and screenshot

[@cirnosad 2135925914651521208](https://x.com/cirnosad/status/2135925914651521208) (2026-12-23 18:29 PT): "1.55MB LLM model trained on less than 200MB of data. LOL, genuinely scary output, it must be a coincidence. (we're basically trying to decode an ancient forgotten language)". Local copy of the image: [media](sources/media/cirnosad_2135925914651521208_3_2135925702386171904.jpg).

Transcribed exactly from the screenshot:

~~~text
CarbonBrain Interactive Chat (8x32x768 K4 | 1.55M neural + 32 MiB hash | S0Comp=ON)
Loaded checkpoints/carbon_1p5m_v3 in 0.01s | temp=0.65 top_p=0.90 max=400 B
Commands: /reset /sys <text|none> /preset <chat|agent|tool>
          /temp <f> /topp <f> /max <n> /raw <prompt> /stats /quit

You> Say "hello world"
CarbonBrain> Say "hello world" is a spoon of herd or artificial disting that is the composition of t
he world. The is a spoon of the world of the ancient language, which is located in the past formatio
n of the ancient language. The example is a spoon of the song of the located in the formation of the
 past for an opportunity to express a spoon or a fun to the song of the story.

The issue of the story is a compo
  [400 B | 0.61s | 660 B/s | gate g=0.62 | g_copy=1.23 | ctx=430 B]
~~~

### 1.2 Everything that can be read off it

| Item | Value | How I know | Label |
|---|---|---|---|
| Neural parameters | **1.55M** ("1.55M neural"; checkpoint name carbon_**1p5m**_v3) | header | screenshot |
| Size on disk for the net | 1.55 MB ⇒ **1 byte/param (INT8)**. At fp16 1.55 MB would be ≈775K params; at fp32 ≈388K params. Only INT8 matches "1.55M neural". | arithmetic | my inference |
| Extra memory | **32 MiB = 33,554,432 bytes of hash table**. That is ≈33.5M INT8 cells, or ≈16.8M fp16 cells. | header | screenshot |
| Full artifact | ≈1.55 MB + 33.55 MB ≈ **35.1 MB**. "1.55 MB" leaves out 95.6% of the stored bytes. | arithmetic | my inference |
| Tokenization | **Byte-level (vocab 256)**. All units are bytes: "max=400 B", "660 B/s", "ctx=430 B". The 48.5M follow-up also reports ms/B and B/s. | header, footer | screenshot |
| Context | "ctx=430 B" = prompt (≈30 B) + 400 generated bytes, so at least 430 B is supported. "768" in "8x32x768" may be the trained context in bytes, or a width (see below). | footer | screenshot / my inference |
| "8x32x768 K4" | Undocumented. Plausible readings: (i) 8 layers × 32 heads × 768 bytes of context; (ii) H=8 heads, C=32 per-head width, D=768 model width; (iii) 8 × 32 × 768 could size the hash. **"K4" most likely = 4 loop ticks**: community configs use "K=4+4" for looped blocks ([TinyStories screenshot](https://x.com/designerofevery/status/2136625538793943307)) and "K=6" for loops ([WikiText-2 table](https://x.com/doutorjoaovitor/status/2135905552433647771)). It could also be n-gram order 4 for the hash. | header | my inference |
| "S0Comp=ON" | Likely "Stage-0 compute", the analog of MarsMV4's zero-parameter Layer 0 (fixed features computed before the learned net, [Layer 0 code](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4_cpu_ref.h#L1265-L1283)). For text, the natural fixed features are hashed n-gram context lookups. | naming | my inference |
| Gates | "gate g=0.62", "g_copy=1.23". Two learned scalars at inference. g_copy > 1 means a copy/lookup path is up-weighted relative to the neural path. | footer | screenshot |
| Sampling | temperature 0.65, top-p 0.90, max 400 bytes | header | screenshot |
| Speed | 400 B in 0.61 s = **660 B/s** (hardware not stated) | footer | screenshot |
| Training data | "< 200 MB" (≈2×10⁸ bytes = tokens at byte level). The corpus is not named. The output style is encyclopedic ("ancient language", "composition of the world"), not TinyStories ("Once upon a time… Lily"). So a web/Wikipedia-like slice is more likely than TinyStories. | post + sample | my inference |
| Chat interface | /sys, /preset chat / agent / tool, so some chat-formatted data or templates | header | screenshot |
| Loss / bpb | **Not reported** for this model | — | — |
| Training time / hardware | **Not reported** for this model. The same author reports RTX 4090 / 13900K and M4 Max machines ([post](https://x.com/cirnosad/status/2136609816579912117)). | — | — |

**Thread replies** ([conversation](https://x.com/cirnosad/status/2135925914651521208)). No author follow-up gave data, loss or code. Replies include:
- "its garbage output but spooky garbage" ([homeserversltd](https://x.com/homeserversltd/status/2136191041866960949));
- "what was the training data, again?" (unanswered) ([nofreewill42](https://x.com/nofreewill42/status/2136086090843050101));
- a Hutter Prize / enwik8 bpb question vs lpaq1/cmix, unanswered ([G0Paddy](https://x.com/G0Paddy/status/2136060391012913405));
- a role-play exchange where Sophia2026x and @grok imitate the model's "spoon of herd" output ([example](https://x.com/grok/status/2135994527705940038)). That is not evidence.

The author then quoted this post in the chess post, saying it "reused the same 'embryo' as other games and this LLM" ([post](https://x.com/cirnosad/status/2136043598499971239)).

### 1.3 Related posts in the same arc

| Post | What it adds | Label |
|---|---|---|
| [cirnosad 2135896226998727062](https://x.com/cirnosad/status/2135896226998727062) | "spectroscopy … a literal physics-based analytical layer in the English language that you can strip out to reduce your parameter count". The second image is an LLM chat saying the SVD "exposed structure in the learned layers" ([image](sources/media/cirnosad_2135896226998727062_3_2135896202201993216.jpg)). No numbers. | author assertion only |
| [cirnosad 2136043598499971239](https://x.com/cirnosad/status/2136043598499971239) | The same "embryo" (architecture template) is reused across games and the LLM. The chess row in a companion table: 128.66 KiB INT8, 16.93 min of training ([table](https://x.com/cirnosad/status/2136068132074819967)). | screenshot |
| [cirnosad 2136274366329708606](https://x.com/cirnosad/status/2136274366329708606) | "We're all shooting for … 100x reduction … LeCun … symplectic geometry … Lagrangians rather than cost functions". The image is a JEPA "Platonic Representation Theorem" paper page ([image](sources/media/cirnosad_2136274366329708606_3_2136274161626742784.jpg)). It tells us the author frames training as dynamics / energy, not as a recipe. | author assertion only |
| [cirnosad 2136479348039516297](https://x.com/cirnosad/status/2136479348039516297) | "Largely falsified it just for you" (a reply to the SwiGLU result). The table names the update variants **mobius_s2, poincare_h3, mobius_ptx, "Zero-RMSNorm"**. That is: Möbius maps on the sphere S², or on hyperbolic space H³, with no RMSNorm ([image](sources/media/cirnosad_2136479348039516297_3_2136478645132955648.jpg)). A critic notes the table picks the best variant per cell ([AUser0P](https://x.com/AUser0P/status/2136556276696158444)). | screenshot |
| [cirnosad 2136489359826411860](https://x.com/cirnosad/status/2136489359826411860) | **48.5M-param "simplest naive spinor" LM: 10¹⁸ FLOP, 3 h on an RTX 5090.** Byte-level (the UI shows ms/B and B/s), temperature 0.4, chat-style answers: "6+3=9", two-token key recall across a distractor sentence, "Hello World!". Speed drops with prompt length: 2.61–5.00 ms/B on short prompts, **16.97 ms/B** on the 180-byte recall prompt. So decode cost grows with context; this is not a fixed-state O(1) decoder yet ("a bug in inference speed"). 6·N·D = 10¹⁸ ⇒ D ≈ 3.4×10⁹ bytes (≈70 bytes/param), which a reply also computed ([unrolledai](https://x.com/unrolledai/status/2136522253949149388)). | screenshot |
| [cirnosad 2136630379406893556](https://x.com/cirnosad/status/2136630379406893556) | Quoting arrtificer's War and Peace result: "It's because we don't destroy the context. Eventually when you train it enough it will beat GPT at everything and at any context length." | author assertion only |
| [cirnosad 2134580081754550742](https://x.com/cirnosad/status/2134580081754550742) | "distilling not just weights but entire layers of fixed behaviour … Training time decreases. Model size decreases. Accuracy exceeds the teacher." This describes the SVD → fixed-operator loop (§b1). | author assertion only |
| [cirnosad 2136729651821302106](https://x.com/cirnosad/status/2136729651821302106) | "it's just a broken ODE solution", quoting [arXiv 2612.25599](https://arxiv.org/abs/2612.25599) on looped LMs. | author assertion only |

**Replicators and critics**

| Post | Setup | Numbers | Label |
|---|---|---|---|
| [joaopissad 2135900249998991537](https://x.com/joaopissad/status/2135900249998991537) | War and Peace, bytes. 6M RoPE GPT vs ~0.66M "Byte CarbonBrain, ZERO LayerNorm" | bpb 1.97→1.85 (CarbonBrain) vs GPT 2.45→3.92 from 1× to 8× context. Samples: GPT "…blught-agro his womchorows"; CarbonBrain "…mistaking at the victory of his own was". | screenshot |
| [joaopissad 2136040635387802013](https://x.com/joaopissad/status/2136040635387802013) | 280K params (0.28 MiB), "ZERO trained spatial filters, ZERO attention" | 1.9686 bpb at 16× context, "beats 7.46M GPT". The sample is Tolstoy-style word salad. | screenshot |
| [arrtificer 2136616655396692014](https://x.com/arrtificer/status/2136616655396692014) | War and Peace | "GPT beat it at 128 bytes"; at 8× context spinor 2.25→2.24 bpb, GPT 2.07→4.13 | author assertion only |
| [designerofevery 2136625538793943307](https://x.com/designerofevery/status/2136625538793943307) | **TinyStories**, 3,199,712 params, vocab 4096 (factorized S² embeddings, rank 192: 878,592 params), 2 looped blocks (C=160, H=8, D=480, K=4+4: 2,321,120 params), "0 LayerNorm, 0 RoPE, 0% buried MLP" | val 0.7176 / 0.6926 bpb at T=256 / 1024; test 0.7095 / 0.7008; W8A8 Δ +0.0028 bpb; **6 min 37 s on an RTX 4060, 10k steps, 41M tokens**; decode 6,140 tok/s at B=1 INT8; flat 32.4 MiB from T=256 to 4,096 ("no KV cache"). Samples are coherent TinyStories prose. | screenshot |
| [designerofevery 2136212326214758595](https://x.com/designerofevery/status/2136212326214758595) | TinyStories, 20k steps, 81.92M tokens, RTX 4060. "Pairwise LLG" 3.59M vs "Associative Householder-WY" 3.13M | val 1× / 4× bpb 0.823 / 0.790 vs 0.816 / 0.783; FLOPs/token 24.76M vs 18.79M; at T=512 243 ms / 3.61 GB vs 194 ms / 2.16 GB; K-extrapolation PPL (K=6→8→12→16) 9.53→9.97→14.33→25.49 vs 9.40→9.59→11.73→17.02 | screenshot |
| [doutorjoaovitor 2135905552433647771](https://x.com/doutorjoaovitor/status/2135905552433647771) | **Byte-level WikiText-2, 3 seeds, matched 240 TFLOPs** | bpb at 1× (256) / 4× (1024): StandardGPT 845K **1.900** / 4.601; Muon GPT 1.833 / 4.405; LoopedGPT (K=6) 416K 2.011 / 4.267; **SU(2)+Glial 425K 2.108 / 2.109**; the same with AdamW 2.108 / 2.111. ΔW8A8 at 4×: GPT +0.0148, spinor +0.0053. Arithmetic OOD (7-10 ops): looped-TF 43.5%, SU(2)-BoundedLLG 71.75%. | screenshot |
| [KaliYugaEscaper 2136448121420804322](https://x.com/KaliYugaEscaper/status/2136448121420804322) | Critique of designerofevery's table | "no normal transformer in the table (a plain 3M TinyStories GPT easily beats 0.78 bpb)"; K-extrapolation got worse; AUROC 0.59 ≈ coin flip | author assertion only (not verified here) |
| [post 2136127157709791706](https://x.com/i/status/2136127157709791706) | A user's ablation | "SwiGLU / GELU + proper symmetry beat LLG" on Tic-Tac-Toe, TinyShakespeare and 6×6→8×8 Othello | screenshot |
| [AUser0P 2135807993556144335](https://x.com/AUser0P/status/2135807993556144335) | Critique | "no gamma = 0 control and no loop1x8 (or SVD-pruned looped Transformer) control" | author assertion only |

### 1.4 Calibration against established tiny-LM results

- **TinyStories** ([Eldan & Li 2023, arXiv 2305.07759](https://arxiv.org/abs/2305.07759)). Language models well under 10M parameters, even with one transformer block, produce fluent, mostly consistent stories when trained on the synthetic TinyStories corpus. The data is doing a lot of the work: small vocabulary, simple grammar, repetitive plots. **established**
- **karpathy/llama2.c tinyllamas** ([README](https://github.com/karpathy/llama2.c#models)): 260K params (dim 64, 5 layers, context 512, custom 512-token vocab) reaches val loss 1.297; 15M reaches 1.072; 42M 0.847; 110M 0.760 (nats per token; the vocabularies differ, so these are not bpb). The 260K model already writes recognisable little stories. **established**
- **Byte n-gram / context mixing.** Compression-based LMs ([Large Text Compression Benchmark](https://www.mattmahoney.net/dc/text.html), PAQ/cmix) show that hashed context statistics alone give locally fluent text and strong bpb, with no neural net or with a tiny mixer. **established**
- **My zero-parameter calibration (verified here)** ([script](analysis/hash_ngram_calibration.py), [output](analysis/hash_ngram_calibration_output.txt)). Orders 0-5 of exact byte n-gram counts (64-bit hashed keys in sorted arrays). Backoff weights n/(n+2), add-0.01 smoothing, temperature 0.65. Trained on *War and Peace* minus its last 100,000 bytes (3,239,719 bytes):
  - tables 13.5 MiB, built in 0.5 s;
  - **held-out 2.054 bpb** on the last 20,000 bytes;
  - sample from the same prompt as CarbonBrain: *'Say "hello world" is a pretender the had been understanding of the military carts of the process Mary, and as if fl, and the principal looked at once earth. The last one of the regiment, and with him who had which he had been the said the could not be able to tears…'*

  That is the same quality and flavour as the CarbonBrain screenshot, and within 0.2 bpb of the community War and Peace spinor numbers (1.85–2.25). The splits differ, so treat this as a calibration, not a head-to-head.

**Attribution: dataset vs architecture vs hash** (my inference):

| Observed property | Most likely cause | How to tell |
|---|---|---|
| Local fluency with no meaning ("spoon of herd", "located in the past formation") | **The 32 MiB hash memory** (n-gram statistics) plus byte-level sampling at T=0.65 | Run the same net with the hash zeroed, and the hash alone with a linear mixer. Compare bpb and samples. |
| Coherent little stories at 3M params | **The TinyStories dataset** | Train a plain byte-level (or same-vocab) GPT with the same params, tokens and eval (KaliYugaEscaper's request) |
| Flat bpb from 1× to 8× context | **Any recurrent / fixed-state mixer**, as opposed to a RoPE GPT trained at 1× | Add an NoPE, ALiBi, sliding-window or Mamba/DeltaNet baseline at matched size |
| Small INT8 penalty | **Bounded states** (§b4) | Compare with a GPT using [QuaRot](https://arxiv.org/abs/2404.00456)-style rotation or per-channel scales |
| Any residual win at equal data and params | Possibly the S²/LLG update or the optimizer | γ=0 control; nGPT control; RMSNorm+residual control; same optimizer for all arms |

### 1.5 Most likely full recipe (reconstruction)

Every step here is **my inference**. I assembled it from the screenshots, the MarsMV4 code ("same embryo"), and the replicators' configs. Steps with a code link reuse MarsMV4's exact math.

1. **Data.** ≤ 200 MB of English text, read as raw UTF-8 bytes (vocab 256). Maybe with chat templates for /sys and /preset. Hold out a tail split for bpb.
2. **Stage 0 ("S0Comp"): fixed, zero-parameter features.** For each position t and each order n ∈ {1..4} (or up to "K4"), hash the previous n bytes into a table of 32 MiB total and read a vector (Engram-style), or read next-byte counts (PAQ-style). This is the text analog of MarsMV4's hand-built Layer-0 board features.
3. **Embedding onto S².** Byte embedding plus hash vectors, split into H groups of 3 and normalised to unit 3-vectors (§a1).
4. **Mixer.** Either pairwise attention over a window (the "pairwise LLG" of [this table](https://x.com/designerofevery/status/2136212326214758595)), or a fixed-state associative memory with a delta-rule / Householder-WY update (§c2). Its output is a field B for each 3-vector group.
5. **Update.** A Cayley precession plus Möbius damping step toward B (§a2). No LayerNorm, no RoPE. A small "reaction" MLP produces a second field.
6. **Loop.** K = 4 ticks of a weight-tied block ("K4"), maybe 2 blocks (as in "K=4+4").
7. **Readout.** Tied byte logits z_net. Mix with hash/copy logits z_hash: z = g·z_net + g_copy·z_hash (g = 0.62, g_copy = 1.23 in the screenshot). This is a standard logit-space context mixer.
8. **Optimizer and schedule.** MP-2S (or Muon) for matrices, AdamW for scalars; WSD with 1−√ cooldown; SWA of the tail (§a5, §a6).
9. **Budget.** 1.55M params × 2×10⁸ bytes: 6·N·D ≈ 1.9×10¹⁵ FLOP (×≈4 if K=4 loops re-use the block) ≈ 7×10¹⁵. That is minutes on one consumer GPU. The hash fill is a single counting pass.
10. **Quantize.** Per-tensor symmetric INT8 weights with no calibration (§b4). Sample with T=0.65, top-p 0.90.

Illustrative snippet for steps 2 and 7: a hashed n-gram memory and logit mixing. It is a sketch of the idea, not cirnosad's code.

~~~python
import torch, torch.nn as nn
class HashedNgramMemory(nn.Module):
    """Engram-style lookup: for orders n=1..N, hash the last n bytes -> row of a big table."""
    def __init__(self, n_rows=1 << 22, dim=8, orders=(1, 2, 3, 4)):   # 4M rows x 8 B (int8) = 32 MiB
        super().__init__()
        self.table = nn.Embedding(n_rows, dim)       # trainable, or filled by counting
        self.orders, self.n_rows = orders, n_rows
        self.P = 0x9E3779B1
    def forward(self, x):                            # x: [B, T] bytes (int64)
        outs = []
        for n in self.orders:
            h = torch.zeros_like(x)
            for j in range(n):                       # hash of x[t-j], j < n (causal: only current and past bytes)
                xj = torch.roll(x, j, dims=1); xj[:, :j] = 0
                h = (h * self.P + xj + 1) % self.n_rows
            outs.append(self.table(h))
        return torch.cat(outs, -1)                   # [B, T, len(orders)*dim] -> project / add to stream
# logit mixing at the readout (screenshot shows g=0.62, g_copy=1.23)
# z = g * z_net + g_copy * z_hash ;  p = softmax(z / T), top-p 0.90, T = 0.65
~~~

### 1.6 Laptop reproduction at this scale (GPU with 8 GB)

This is a plan for the experiments that would separate data, hash and architecture. No code was written here beyond the calibration above.

1. **Data.** Two corpora, each capped at 200 MB:
   - a web or encyclopedic slice, e.g. [enwik8](https://mattmahoney.net/dc/enwik8.zip) (100 MB) or a FineWeb-Edu shard;
   - [TinyStories](https://huggingface.co/datasets/roneneldan/TinyStories).

   Use raw bytes and hold out the final 5 MB for bpb.
2. **Arms, matched on stored bytes and training FLOPs, 3 seeds each:**
   - (A) byte-level GPT, 1.5M params;
   - (B) A + the same 32 MiB hashed n-gram memory;
   - (C) n-gram/hash only, with a tiny linear mixer;
   - (D) S²/LLG looped net, 1.5M params, no hash;
   - (E) D + hash (the CarbonBrain analog);
   - (F) DeltaNet / Gated DeltaNet at 1.5M params;
   - (G) nGPT at 1.5M params.
3. **Metric.** Held-out bpb = mean cross-entropy in nats per byte / ln 2, at contexts of 1×, 4× and 8× the training length. Report the mean ± std over seeds. Count all stored bytes, hash included.
4. **Budget.** ≈2×10⁸ bytes per arm (1 epoch), WSD schedule, the same optimizer across arms (then a second pass with each arm's best optimizer).
5. **Pass/fail for "architecture matters":** at 1× context on held-out data, (E) beats (B) by more than 2 seeds' std, **and** (D) beats (A) and (G) at equal params. If (C) ≈ (E) in bpb and sample quality, the "money shot" is the hash.

---
## (a) Architecture and pretraining dynamics

### a1. Norm-free S² state (product of 2-spheres)

**Math.** Split a width-D hidden vector into H = D/3 groups. Force each group to be a unit 3-vector:

s_{t,h} = e_{t,h} / ‖e_{t,h}‖,  s_{t,h} ∈ S² ⊂ ℝ³,  h = 1..H.

The state lives on the product manifold (S²)^H, not on ℝ^D and not on one big sphere S^(D−1).

**Where it is in the code.** Embedding: e = tile + orbit + Σ_f hopf_f·feature_f, then normalise per head ([lines 1265-1283](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4_cpu_ref.h#L1265-L1283)). After Q1.15 rounding, a single Newton step restores the norm: s ← s·½(3 − ‖s‖²) ([lines 1232-1260](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4_cpu_ref.h#L1232-L1260)). **shown in code**

**Properties** (**verified here**, [output](analysis/llm_mechanism_snippets_output.txt)):
- Every coordinate is in [−1, 1]. For a unit 3-vector, max|x| / RMS(x) ≤ √3 (measured 1.73192; √3 = 1.73205).
- Q1.15 rounding followed by one Newton step leaves |‖s‖−1| = 8.6e-10.

**Why it could matter for LMs.** There are no activation outliers by construction, so no LayerNorm is needed and INT8 is easy (§b4). The price is that magnitude cannot carry information; only direction can. nGPT accepts the same trade-off on a single sphere S^(D−1).

~~~python
def to_s2(x, H):                       # x: [..., 3H]
    s = x.view(*x.shape[:-1], H, 3)
    return s / (s.norm(dim=-1, keepdim=True) + 1e-8)
# after low-precision rounding: one Newton step back to the sphere
s = s * 0.5 * (3 - (s * s).sum(-1, keepdim=True))
~~~

**Closest literature.**
- [nGPT](https://arxiv.org/abs/2410.01131): all hidden vectors and weight rows on a hypersphere; the residual is replaced by a normalised interpolation.
- [AKOrN](https://arxiv.org/abs/2410.13821): neurons are N-dimensional unit oscillator vectors updated by rotation plus projection.
- Capsule / vector-neuron ideas. **established**

### a2. The LLG "rotate-and-damp" update (Cayley precession + Möbius damping)

**Physics origin.** The Landau–Lifshitz–Gilbert equation for a unit magnetisation s in a field B:

ds/dt = −s × B − α s × (s × B)

The first term is precession about B. The second is damping toward B: −s×(s×B) = B − (s·B)s is the projection of B onto the tangent plane.

**The discrete step in the code** ([S2Llg64, lines 1057-1074](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4_cpu_ref.h#L1057-L1074); [Rot3_64, line 1049](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4_cpu_ref.h#L1049); kUMaxS2 = 1.25, [line 27](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4_cpu_ref.h#L27)). **shown in code**

1. **Bounded precession.** α = c_ω / √(1 + c_ω²‖B‖²/1.25²), r = αB. Rotate s by the Cayley transform of r:

   y = s + 2(r×s + r×(r×s)) / (1 + ‖r‖²)

   This is an exact rotation about r̂ by θ = 2·atan‖r‖, by Rodrigues' formula with sin θ = 2‖r‖/(1+‖r‖²) and 1−cos θ = 2‖r‖²/(1+‖r‖²). No sin/cos is needed. The maximum angle is 2·atan(1.25) ≈ 1.79 rad.
2. **Möbius damping.** σ = ½γ / √(1+‖B‖²), p = σB, p₀ = 1 + ¼‖p‖²:

   s' = [(p₀² − ‖p‖²) y + 2(p·y + p₀) p] / [(p₀² + ‖p‖²) + 2p₀ (p·y)]

3. **Gates per head:** c_ω = ½·softplus(ω̃), γ = 0.8·sigmoid(γ̃) ([line 1325](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4_cpu_ref.h#L1325)).

**What the damping map is (my derivation, checked).** Put s = p̂ into the formula: it returns p̂. Put s = −p̂: it returns −p̂. Any other point moves toward p̂. So this is a hyperbolic Möbius transformation of S² (a Lorentz boost acting on the celestial sphere) with fixed points ±p̂. The vector field B − (s·B)s is the gradient of s·B on S², which is a conformal Killing field; its flow consists of exactly such boosts. Likewise, the precession field B×s is a Killing field whose flow is a rotation. **So each sub-step is an exact integrator of one term of the LLG equation.** The composition "rotate, then boost" is a Lie–Trotter splitting on the Möbius group PSL(2,ℂ) ≅ SO⁺(3,1). That matches the author's "SU(2)/SL(2,ℂ)" vocabulary and the "mobius_s2 / poincare_h3" variant names ([table](https://x.com/cirnosad/status/2136479348039516297)). It also explains the quip that it is a "broken ODE solution" ([post](https://x.com/cirnosad/status/2136729651821302106)): a splitting is not the exact joint flow. **my inference; fixed points and monotone approach verified here**

**Checks** (**verified here**):
- ‖s‖ error after 128 composed steps: 3.7e-13 (float64 PyTorch port; the C++ reference gave 2.2e-16 in the first report).
- With γ=0.5, the mean cos(s, B) goes from 0.0002 to 0.262 in one step.
- With γ=0 the cosine to B changes by at most 4.4e-16 (pure rotation).

~~~python
def cayley_rot(v, s):                       # exact rotation by angle 2*atan|v| about v
    d = 1.0 / (1.0 + (v*v).sum(-1, keepdim=True))
    a = torch.cross(v, s, dim=-1); b = torch.cross(v, a, dim=-1)
    return s + 2*d*(a + b)
def llg_step(s, B, c_om, gam, umax=1.25):   # s, B: [..., H, 3]; c_om, gam: per-head gates
    B2 = (B*B).sum(-1, keepdim=True)
    sr = cayley_rot(c_om / torch.sqrt(1 + c_om**2 * B2 / umax**2) * B, s)   # precession
    p = 0.5*gam / torch.sqrt(1 + B2) * B                                      # damping strength
    p2 = (p*p).sum(-1, keepdim=True); p0 = 1 + 0.25*p2; ps = (p*sr).sum(-1, keepdim=True)
    return ((p0**2 - p2)*sr + 2*(ps + p0)*p) / ((p0**2 + p2) + 2*p0*ps)     # Mobius boost
~~~

**As a residual for an LM (my inference).** In a transformer block, x ← x + f(x) is followed by a norm. Here:
- the sublayer output becomes the field, B = W_o·mixer(s);
- the update is s ← LLG(s, B).

Compared with nGPT, whose update is h ← Norm(h + α(Norm(f(h)) − h)), i.e. damping toward the sublayer output on one sphere, the LLG step adds:
- (i) a rotation about B (precession), which can carry information without moving toward B;
- (ii) many small S² factors instead of one S^(D−1);
- (iii) a step size bounded in closed form, so no norm and no clipping are needed.

**Evidence of benefit.**
- **Othello:** no isolating ablation in the repo. A community γ=0 run gives 61.8% vs 62.2% top-1, a tie ([screenshot](https://x.com/designerofevery/status/2136069686114517266)).
- **LLM:** the byte-level WikiText-2 table shows the spinor **losing** in-distribution to a standard GPT, 2.108 vs 1.900 bpb ([screenshot](https://x.com/doutorjoaovitor/status/2135905552433647771)).
- A user reports SwiGLU/GELU beating LLG ([post](https://x.com/i/status/2136127157709791706)).

**Net: mechanism real, benefit unshown.**

**Closest literature.**
- [nGPT](https://arxiv.org/abs/2410.01131) (normalised residual on the hypersphere);
- [AKOrN](https://arxiv.org/abs/2410.13821): Kuramoto oscillators with a rotation term Ω (precession) and a tangent projection toward the coupling signal (damping). This is the closest published analog;
- Cayley retractions on manifolds ([Li et al. 2020](https://arxiv.org/abs/2002.01113));
- micromagnetics Cayley integrators ([Krishnaprasad & Tan 2001](https://www.sciencedirect.com/science/article/abs/pii/S0921452601010031)). **established**

### a3. Spinor attention: bilinear form + fixed-operator relative bias

**Math** ([lines 1285-1352](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4_cpu_ref.h#L1285-L1352)). **shown in code**

z_ij = β·(M_h s_i)·s_j + Σ_r u_{h,r} Op_r[i,j] + (orbit and gauge terms)

- M_h = aI + b n nᵀ + [w]×: isotropic + uniaxial + antisymmetric ("Dzyaloshinskii–Moriya") parts, 7 params per head.
- β = 0.1 + 9.9·sigmoid(β̃).
- out_i = Σ_j softmax_j(z_ij) s_j, then a learned Cayley rotation and a scale; the result is the field B.

**General lesson for LMs.** The query/key maps are tiny structured 3×3 forms, not d×d matrices. Almost all positional structure comes from a **small basis of fixed operators with learned mixing weights u** (§b3). For text, the sequence analogs are ALiBi-like distance kernels, decaying exponentials (SSM kernels), and Green's functions of 1-D Laplacians. **my inference**

### a4. Weight-tied looping and multigrid ("Kadanoff V-cycle")

**Math.** Stage A runs K₁ = 3 ticks with shared weights; a restrict → coarse process → prolong V-cycle follows; stage B runs K₂ = 6 ticks; a macro stage on 15 coarse regions runs Km = 4 ticks ([V-cycle code](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4_cpu_ref.h#L585); [region tables](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4_cpu_ref.h#L223-L260); [budget](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/ARCHITECTURE.md?plain=1#L91)). **shown in code**

In multigrid notation:

x ← x + P·f_coarse(R·x)

where R averages fine nodes into coarse regions and P broadcasts them back.

**For LMs (my inference).** The 1-D analog pools tokens into chunks. For causal models the restriction must only pool *completed* chunks (shift by one chunk), as in [Hourglass](https://arxiv.org/abs/2110.13711), [MEGABYTE](https://arxiv.org/abs/2305.07185) and [Funnel](https://arxiv.org/abs/2006.03236).

~~~python
def causal_vcycle(x, f_coarse, C=64):       # x: [B,T,D], T % C == 0
    B_, T, D = x.shape
    xc = x.view(B_, T // C, C, D).mean(2)                       # restrict: chunk means
    xc = torch.cat([torch.zeros_like(xc[:, :1]), xc[:, :-1]], 1) # shift: chunk k sees only chunks < k
    yc = f_coarse(xc)                                            # coarse mixer (any causal block)
    return x + yc.repeat_interleave(C, dim=1)                    # prolong: broadcast back
~~~

**Looping claims.**
- "Each layer on top adds no additional parameter" is **contradicted**: each stage has its own weights (6,808 per micro stage).
- "Trained 3 loops, a 4th at inference did better" ([lab note](https://x.com/cirnosad/status/2133913027875635691)) is an author assertion, and the community LLM table shows the opposite (§d2).

**Literature:**
- [Universal Transformers](https://arxiv.org/abs/1807.03819);
- [DEQ](https://arxiv.org/abs/1909.01377);
- [Geiping et al. 2025 recurrent depth](https://arxiv.org/abs/2502.05171);
- [Looped Transformers for length generalization](https://arxiv.org/abs/2409.15647);
- [Do Loops Count as Reasoning Steps?](https://arxiv.org/abs/2612.25599). **established**

### a5. MP-2S optimizer (matrix preconditioning with auto-damping and RMS grafting)

**Math for one weight matrix W ∈ ℝ^(m×n) with gradient G** ([lines 396-516](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/mp2s_optimizer.h#L396-L516)). **shown in code**

1. **Momentum + Nesterov** ([L416-L422](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/mp2s_optimizer.h#L416-L422)): M ← μM + (1−μ)G; M_nes = μM + (1−μ)G. Default μ = 0.90 ([L342](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/mp2s_optimizer.h#L342)).
2. **Trace-normalised Kronecker covariances** ([L424-L439](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/mp2s_optimizer.h#L424-L439)):
   - L ← β L + (1−β)·m·GGᵀ/‖G‖²_F;
   - R ← β R + (1−β)·n·GᵀG/‖G‖²_F.
3. **Random-matrix shrinkage, set automatically** ([L441-L465](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/mp2s_optimizer.h#L441-L465)):
   - N_eff = min(t, 1/(1−β))·max(m, n);
   - λ = clip(√(d/N_eff), λ_min, 0.5), which is the Marchenko–Pastur aspect ratio;
   - Ĉ = (1−λ)·sym(C)·d/tr(C) + λI.
4. **Preconditioners** P_L ≈ L̂^(−1/4), P_R ≈ R̂^(−1/4). The code computes them by Newton–Schulz every 5 steps, warm-started ([L184](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/mp2s_optimizer.h#L184)).
5. **Whiten, orthogonalise, unwhiten** ([L467-L502](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/mp2s_optimizer.h#L467-L502)):
   - M̃ = P_Lᵀ M_nes P_R;
   - U = NS₅(M̃), a quintic polar iteration with (a, b, c) = (3.4445, −4.7750, 2.0315) ([L219-L220](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/mp2s_optimizer.h#L219-L220));
   - U_MP = P_L U P_Rᵀ.
6. **RMS grafting** ([L507-L514](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/mp2s_optimizer.h#L507-L514)): ΔW = η·rms_mult·√max(m,n)·(‖U‖_F/‖U_MP‖_F)·U_MP with rms_mult = 0.20. So the per-element RMS of the step is ≈ rms_mult·η, as for AdamW; then decoupled weight decay.

**How it relates to known optimizers.**
- With P_L = P_R = I this is **Muon**.
- Without the NS₅ step it is close to **Shampoo with exponent 1/4 on each side**: L^(−1/4) G R^(−1/4).
- SOAP runs Adam in Shampoo's eigenbasis; MP-2S instead orthogonalises in the whitened basis.
- Grafting is from [Agarwal et al.](https://arxiv.org/abs/2002.11803). The λ rule is Ledoit–Wolf-style shrinkage with the MP ratio.

~~~python
def ns5(X, steps=5):                                  # Muon's quintic Newton-Schulz polar factor
    a, b, c = 3.4445, -4.7750, 2.0315
    X = X / (X.norm() + 1e-7); tr = X.shape[0] > X.shape[1]
    if tr: X = X.T
    for _ in range(steps):
        A = X @ X.T; X = a*X + (b*A + c*A@A) @ X
    return X.T if tr else X
def mp2s_direction(G, M, L, R, t, mu=0.90, beta=0.95, lam_min=0.02):
    m, n = G.shape
    M = mu*M + (1-mu)*G; Mn = mu*M + (1-mu)*G
    g2 = G.pow(2).sum(); bc = 0.0 if t == 1 else beta
    L = bc*L + (1-bc)*(G@G.T)*(m/g2); R = bc*R + (1-bc)*(G.T@G)*(n/g2)
    neff = min(t, 1/(1-beta))*max(m, n)
    def P(C, d):                                       # (shrunk C)^(-1/4); eigh for clarity
        lam = min(max((d/neff)**0.5, lam_min), 0.5)
        Ch = (1-lam)*0.5*(C+C.T)*(d/torch.trace(C)) + lam*torch.eye(d)
        ev, V = torch.linalg.eigh(Ch); return V @ torch.diag(ev.clamp_min(1e-12)**-0.25) @ V.T
    PL, PR = P(L, m), P(R, n)
    U = ns5(PL.T @ Mn @ PR); Ump = PL @ U @ PR.T
    return Ump * (max(m, n)**0.5) * U.norm() / Ump.norm(), M, L, R   # multiply by lr*rms_mult
~~~

(The snippet runs; see [snippets](analysis/llm_mechanism_snippets.py). I did not benchmark it against AdamW or Muon.)

**Evidence of benefit.**
- Othello Val-4K MAE 3.96 vs 4.18 for AdamW (README, no logs): author assertion.
- The WikiText-2 community table shows AdamW = 2.108 and the default optimizer = 2.108 for the spinor arm, i.e. **no optimizer effect** there ([screenshot](https://x.com/doutorjoaovitor/status/2135905552433647771)). Muon did help the GPT arm: 1.900 → 1.833.

### a6. Schedule: WSD with a 1−√q cooldown, plus SWA

**Math** ([L21-L41](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/mp2s_optimizer.h#L21-L41), [defaults](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4_train.cu#L8822-L8850)). **shown in code**
- Warmup for the first 5% of steps.
- Flat at lr_max = 3e-3 until 80%.
- Then lr = lr_min + (lr_max − lr_min)(1 − √q), where q ∈ [0,1] is the fraction of the cooldown done and lr_min = 1.5e-5.
- SWA averages the tail checkpoints.

Sample values at 1000 steps: 0, 1.5e-3 (t=25), 3e-3 (t=50…800), 8.9e-4 (t=900), 2.2e-5 (t=999) (**verified here**).

**Literature:**
- [Hägele et al. 2024](https://arxiv.org/abs/2405.18392) (WSD, 1−√ cooldown);
- [MiniCPM](https://arxiv.org/abs/2404.06395) (WSD);
- [SWA](https://arxiv.org/abs/1803.05407). **established**

### a7. Distillation and the "one-shot, no hyperparameters" claim

**Math** ([record + targets](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4_train.cu#L9040-L9099), [loss](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4_cpu_ref.h#L1790-L1799)). **shown in code**
- **Policy target:** π* = softmax((score − max)/T) over teacher-scored legal moves, with T cosine-annealed from 1.30 to 0.90.
- **Loss:** KL(π* ‖ softmax(z)) + 0.10·BCE_legal + 1.5·MSE(value, tanh(score/8.5)) + 1.5·MSE(margin).
- Example (**verified here**): teacher scores (12, 10, 4, illegal, illegal) at T=1.3 give a target of (0.822, 0.177, 0.002, 0, 0).

**For LMs.** This is standard logit distillation with a temperature schedule. The direct LM analog is training a small model on a stronger LM's next-byte distributions (top-k logits) instead of one-hot bytes. That is established ([Hinton et al.](https://arxiv.org/abs/1503.02531)). The teacher's compute is not counted in "trained in 17 minutes", and the author confirms "many hours on GCP generating those plays" ([post](https://x.com/cirnosad/status/2136707609818448239)).

**"Autonomous one-shot training, without hyperparameters"** ([post](https://x.com/cirnosad/status/2136043598499971239)) is **contradicted**. The code has:
- optimizer: μ, β_cov, rms_mult, refresh_every and λ_min;
- schedule: lr_max, warmup and quench fractions;
- temperatures and loss weights;
- close-position boost 1.5 and pre-cliff weight 1.15;
- loop counts K₁/K₂/Km.

What is true is narrower: some quantities are derived rather than tuned. λ comes from N_eff, the step RMS from grafting, and the step-size bound from the Cayley form. These fixed defaults are shared across games (the "embryo").

### a8. Where these would sit in tinylab (brief, optional)

- tinylab's [CompositionModel.body](https://github.com/claysauruswrecks/tinylab/blob/6ce5e1c/tinylab/model/composition_model.py#L345-L513) already loops shared blocks. It uses a DeepLoop residual x ← RMSNorm(α·x + block_out) with α = 2.0 ([L243-L246](https://github.com/claysauruswrecks/tinylab/blob/6ce5e1c/tinylab/model/composition_model.py#L243-L246), [L408-L410](https://github.com/claysauruswrecks/tinylab/blob/6ce5e1c/tinylab/model/composition_model.py#L408-L410)). That line is the exact slot where an S²/LLG or nGPT-style update would replace "scale + RMSNorm".
- Its vocabulary is 256 (byte / Unicode level), so bpb ≈ nats/ln 2 per byte, as long as special tokens are excluded.
- [train/optimizers.py](https://github.com/claysauruswrecks/tinylab/blob/6ce5e1c/tinylab/train/optimizers.py) has Muon and MuonWithAuxAdam, which MP-2S generalises. [train/scheduler.py](https://github.com/claysauruswrecks/tinylab/blob/6ce5e1c/tinylab/train/scheduler.py) has cosine warmup but no WSD.

---

## (b) Weight pruning and compression

### b1. "Spectroscopy": SVD of trained weights → strip analytic structure

**The claim.** Train, take the SVD/PCA of learned weights and attention maps, recognise analytic forms, replace the learned part with fixed operators, and repeat for "generations". For English, there is supposedly "a literal physics-based analytical layer … you can strip out" ([post](https://x.com/cirnosad/status/2135896226998727062); [Othello mode image](https://x.com/cirnosad/status/2135681809388376316); [announcement](https://x.com/cirnosad/status/2136609816579912117); ["distilling … entire layers of fixed behaviour"](https://x.com/cirnosad/status/2134580081754550742)).

**Evidence.**
- The *procedure* is an **author assertion only**. No scripts exist; the English-layer claim has no numbers.
- The *result* for Othello is **shown in code**: 11 fixed 64×64 operators with learned mixing weights (§b3).

**Math of the loop (my reconstruction)**, for a trained W (or a stack of attention maps A_h):

1. SVD: W = U Σ Vᵀ. Look at the spectrum.
   - A few large σ_i over a Marchenko–Pastur bulk means a low-rank signal plus noise ([Martin & Mahoney, WeightWatcher](https://arxiv.org/abs/1810.01075)).
   - The bulk edge for an m×n noise matrix with entry variance σ² is σ(√m + √n).
2. Inspect the top singular vectors (reshaped onto the board or into lag space for text). Match them to analytic families: Laplacian eigenmodes, Green's functions (L + μI)⁻¹, exponential decays, Fourier modes.
3. Replace W by Σ_r u_r Op_r (fixed Op_r, learned u_r), plus an optional low-rank residual. Retrain. Repeat.

For text, the obvious "physics-like" analytic layer is the one n-gram/bigram statistics give. Attention heads in small LMs are known to split into previous-token, induction and positional heads whose maps are near-Toeplitz in lag. A Toeplitz lag kernel, e.g. decaying exponentials = SSM kernels, is exactly the kind of structure an SVD exposes and a fixed operator can replace. **my inference**

~~~python
# energy-threshold truncation (verified here: 256x256 matrix = rank-16 signal + noise)
U, S, Vh = torch.linalg.svd(W)
r = int(((S**2).cumsum(0) / (S**2).sum() < 0.99).sum()) + 1     # -> r = 16
W_r = (U[:, :r] * S[:r]) @ Vh[:r]                                # rel. error 0.011, 12.5% of params
~~~

**Closest literature.**
- [SVD-LLM](https://arxiv.org/abs/2403.07378): truncation-aware whitening. It truncates in the space whitened by activations, so the truncation loss equals the discarded singular values.
- [ASVD](https://arxiv.org/abs/2312.05821): activation-aware scaling before SVD.
- [SparseGPT](https://arxiv.org/abs/2301.00774) and [Wanda](https://arxiv.org/abs/2306.11695) for one-shot pruning.
- Symbolic regression ([AI Feynman](https://arxiv.org/abs/1905.11481), [PySR](https://arxiv.org/abs/2305.01582)). **established**

### b2. Low-rank / factorised parameters

**Seen in the community LLMs** ([screenshot](https://x.com/designerofevery/status/2136625538793943307); **screenshot**):
- "Shared factorized S² embeddings (V=4096, emb_rank=192): 878,592 params". That is V×r + r×D = 4096×192 + 192×480 = 786,432 + 92,160 = 878,592, which matches the number exactly.
- "Core physics params 1.62M → 1.16M" between the pairwise and associative variants ([table](https://x.com/designerofevery/status/2136212326214758595)).

**Math:** E = A·B with A ∈ ℝ^(V×r), B ∈ ℝ^(r×D). This is the ALBERT-style factorised embedding. **established**

### b3. Whitened fixed operators replacing learned parameters

**Math** ([row-centre, unit-RMS, Löwdin: lines 467-545](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4_cpu_ref.h#L467-L545)). **shown in code**

1. **Row-centre:** Op ← Op − mean_row(Op). Softmax is invariant to per-row constants, so this removes a null direction.
2. **Unit RMS:** Op ← Op / RMS(Op).
3. **Löwdin (symmetric) orthonormalisation:** Gram matrix G_rs = ⟨Op_r, Op_s⟩/N²; basis B = G^(−½)·Op. Among all orthonormal bases it is the one closest to the originals, so the learned coefficients u_r are well conditioned (κ = 1).

A learned bias then costs R numbers per head instead of N² (11 instead of 4,096 in Othello).

**Verified here** (a toy 8×8 grid with 4 operators: I, orthogonal adjacency, the Green's function (½I + L)⁻¹, and a distance-2 stencil):
- after Löwdin, max |G_basis − I| = 2.2e-15;
- projecting a noisy "learned" bias (0.8·B₁ − 0.3·B₂ + noise) onto the basis recovers coefficients (0.001, 0.801, −0.300, −0.001).

~~~python
ops = [o - o.mean(1, keepdim=True) for o in ops]              # softmax-invariant row centring
ops = [o / o.pow(2).mean().sqrt() for o in ops]               # unit RMS
G = torch.tensor([[(a*b).mean() for b in ops] for a in ops])  # Gram
ev, V = torch.linalg.eigh(G); Wh = V @ torch.diag(ev.rsqrt()) @ V.T   # G^(-1/2)
basis = [sum(Wh[i, j]*ops[j] for j in range(len(ops))) for i in range(len(ops))]
coef = [(learned*b).mean() for b in basis]                    # fit a learned bias onto the basis
~~~

**For LMs.** Relative-position biases over lag Δ = i − j can use a basis of Toeplitz kernels: exponential decays e^(−λΔ) at several λ, power laws and ALiBi slopes. This is a fixed-operator version of T5 buckets, and the same idea underlies SSM kernels and ALiBi. **my inference**; **established** components.

### b4. "Lossless" INT8 from bounded states (the √3 bound)

**Math.** For s ∈ S² ⊂ ℝ³: RMS(s) = 1/√3, so max|s_i| / RMS(s) ≤ 1 / (1/√3) = √3 ≈ 1.732. With per-tensor symmetric INT8 (scale = max|x|/127), the rounding noise relative to the signal is bounded by the same ratio. In a standard transformer, a few outlier channels of 15× to >100× RMS force the scale up ([LLM.int8()](https://arxiv.org/abs/2208.07339), [Massive activations](https://arxiv.org/abs/2402.17762)).

**Verified here.** Per-tensor symmetric INT8 round trip:
- S² state: relative error **0.40%**;
- a Gaussian tensor with one 40× outlier channel: **6.0%**.

**Evidence.**
- Othello Probe-400 MAE: FP32 0.350, Q1.15 0.350, INT8 0.349 (**verified** in the first report).
- LLM: W8A8 Δbpb +0.0004 / +0.0006, but **only weights and the readout-input activations are quantized**; inner steps stay in float ([screenshot](https://x.com/designerofevery/status/2136424172926456108)).
- The same screenshot says a matched looped transformer hits a 15.77× outlier ratio.
- WikiText-2: ΔW8A8 +0.0053 (spinor) vs +0.0148 (GPT) ([screenshot](https://x.com/doutorjoaovitor/status/2135905552433647771)). Both are small.

~~~python
def int8_roundtrip(x):                      # per-tensor symmetric, no calibration, no QAT
    sc = x.abs().max() / 127
    return torch.round(x / sc).clamp(-127, 127) * sc
~~~

**Closest literature.** Outliers can be removed without S²:
- Hadamard / learned rotations ([QuaRot](https://arxiv.org/abs/2404.00456), [SpinQuant](https://arxiv.org/abs/2405.16406));
- smoothing ([SmoothQuant](https://arxiv.org/abs/2211.10438)).

nGPT's normalised states also bound outliers. The S² construction gets the bound by design, per 3-vector.

### b5. Size accounting: count the hash

Any "N MB model" with a side memory must count that memory. For CarbonBrain it is 1.55 MB of net + 32 MiB of hash (§1.2). [Engram](https://arxiv.org/abs/2601.07372) explicitly treats hashed lookup tables as a separate, sparsely accessed axis of capacity.

---

## (c) Self-updating weights (fast weights, test-time learning)

### c1. The bra-ket identity = linear attention = fast-weight memory

cirnosad posted ([image](sources/media/cirnosad_2136102149012758977_3_2136101887179128832.jpg), post [2136102149012758977](https://x.com/cirnosad/status/2136102149012758977)):

Σ_j |v_j⟩⟨k_j|q_i⟩ = (Σ_j |v_j⟩⟨k_j|) |q_i⟩

In ordinary notation: Σ_j v_j (k_jᵀ q_i) = (Σ_j v_j k_jᵀ) q_i = S_i q_i. Grok called this the linear-attention / "Transformers are RNNs" associativity trick ([screenshots](https://x.com/Entity__4/status/2136529061228982459)), which is correct. The state S_t = S_(t−1) + v_t k_tᵀ is a **fast-weight matrix written by the sequence at inference time**: a self-updating weight.

**Verified here:** the causal sum and the recurrent state give the same outputs to 2.7e-14.

**Literature:**
- [Katharopoulos et al. 2020](https://arxiv.org/abs/2006.16236);
- [Schlag et al. 2021, "Linear Transformers Are Secretly Fast Weight Programmers"](https://arxiv.org/abs/2102.11174);
- [Ba et al. 2016 fast weights](https://arxiv.org/abs/1610.06258). **established**

### c2. Delta rule and the "Associative Householder-WY" variant

**Math.** Pure additive writes never erase. The delta rule writes the *error*:

S_t = S_(t−1) − β_t (S_(t−1) k_t − v_t) k_tᵀ = S_(t−1)(I − β_t k_t k_tᵀ) + β_t v_t k_tᵀ,  ‖k_t‖ = 1, β_t ∈ (0, 1]

(I − β k kᵀ) is a generalized Householder reflection. With β = 1 the write is exact: S k = v. **Verified here** to 5.6e-16.

For training in parallel, chunk the sequence. Within a chunk of C tokens, the product of the Householder factors has the **WY form** Π(I − β_i k_i k_iᵀ) = I − Wᵀ K, with W = T·diag(β)K and T = (I + tril(diag(β) K Kᵀ, −1))⁻¹. Define U = T·diag(β)V. Then:
- chunk output: O = Q Sᵀ + tril(Q Kᵀ)(U − W Sᵀ);
- state update: S ← S + (U − W Sᵀ)ᵀ K.

**Verified here:** the chunked WY form matches the token-by-token recurrence to 3.6e-15.

~~~python
def delta_chunk(q, k, v, beta, C=64):                 # k rows unit-norm; S: [dv, dk]
    S = torch.zeros(v.shape[1], k.shape[1]); outs = []
    for c0 in range(0, q.shape[0], C):
        K, V, Q, b = k[c0:c0+C], v[c0:c0+C], q[c0:c0+C], beta[c0:c0+C]
        T = torch.linalg.inv(torch.eye(len(b)) + torch.tril(b[:, None]*(K @ K.T), -1))
        W, U = T @ (b[:, None]*K), T @ (b[:, None]*V)  # WY representation
        Unew = U - W @ S.T                             # correct pseudo-values by the carried state
        outs.append(Q @ S.T + torch.tril(Q @ K.T) @ Unew)
        S = S + Unew.T @ K
    return torch.cat(outs)
~~~

**Community evidence** ([table](https://x.com/designerofevery/status/2136212326214758595); **screenshot**). "Pairwise LLG" (3.59M) vs "Associative Householder-WY" (3.13M) on TinyStories, 20k steps:

| Metric | Pairwise LLG | Householder-WY |
|---|---|---|
| Val bpb at 1× / 4× | 0.823 / 0.790 | 0.816 / 0.783 |
| FLOPs/token | 24.76M | 18.79M |
| Memory at T=512 | 3.61 GB | 2.16 GB |
| Fixed-point residual | 0.0224 | 0.0115 |

So the associative memory was slightly better *and* cheaper. There is no GPT or DeltaNet column. Re-examined in full in **§8** (BPE tokens, about 6 loops, an unposted looped-transformer baseline).

**Literature:**
- [DeltaNet (WY parallelisation)](https://arxiv.org/abs/2406.06484);
- [Gated DeltaNet](https://arxiv.org/abs/2412.06464): adds a decay α_t, S_t = α_t S_(t−1)(I − β k kᵀ) + β v kᵀ;
- [DeltaProduct](https://arxiv.org/abs/2502.10297): several Householder steps per token, for better state tracking;
- [RWKV-7](https://arxiv.org/abs/2503.14456): a generalized delta rule;
- [Mamba-2 SSD](https://arxiv.org/abs/2405.21060). **established**

### c3. The delta rule is one step of test-time training

The delta update is exactly one SGD step, with learning rate β, on the online regression loss ℓ(S) = ½‖S k_t − v_t‖², since ∇_S ℓ = (S k_t − v_t) k_tᵀ. Generalisations:
- [TTT layers](https://arxiv.org/abs/2407.04620): the hidden state is a model (linear or MLP) trained by gradient steps on a self-supervised loss at test time;
- [Titans](https://arxiv.org/abs/2501.00663): adds momentum ("surprise") and forgetting to that update;
- [Longhorn](https://arxiv.org/abs/2407.14207): the state-space update as the closed-form solution of an online learning objective. **established**

### c4. Hebbian / LLG-style online updates on the sphere

**My inference (not claimed in code).** If the memory state is itself kept on a sphere, or its columns are, then a "write" is a rotation toward the written value plus damping. That is the LLG step with B = v k_tᵀ q, or Oja's rule Δw = η y (x − y w), which keeps ‖w‖ ≈ 1 ([Oja's rule](https://en.wikipedia.org/wiki/Oja%27s_rule)).

The community TinyStories screenshot lists "Physics & Continual Learning" invariants: "0.0 wake-up diff", "1.000 OOD & Contradiction Firewall AUROC", "100% positive Belief Reversal shift", "5.06× forgetting reduction under Tier-2 Block-2 Selective Melting" ([screenshot](https://x.com/designerofevery/status/2136625538793943307)). These are **undefined metrics from an LLM agent**, with no definitions or code. Treat them as author assertions. The same agent's other table has AUROC 0.589 for an "uncertainty sensor", which a critic called ≈ coin-flip ([critique](https://x.com/KaliYugaEscaper/status/2136448121420804322)).

### c5. Layer-level self-distillation ("fixed behaviour" replaces weights)

cirnosad describes repeatedly distilling "entire layers of fixed behaviour" so that "training time decreases, model size decreases" ([post](https://x.com/cirnosad/status/2134580081754550742)). In weight terms this is b1 + b3 applied over generations: learned → analytic → fewer learned params. It is not online self-updating. **author assertion only**

---

## (d) Inference

### d1. Fixed state, no KV cache

**Math.** A softmax transformer stores K and V for all past tokens: memory O(T·d) per layer, decode cost O(T) per token. A linear / delta-rule state S ∈ ℝ^(d_v×d_k) per head is O(d_k·d_v), independent of T, with O(d_k·d_v) decode cost. **established**

**Community evidence** (**screenshot**):
- "Runtime GPU arena 32.4 MiB flat from T=256 to T=4,096 (no KV cache)"; decode 6,140 tok/s at B=1 INT8 ([screenshot](https://x.com/designerofevery/status/2136625538793943307)).
- cirnosad's 48.5M model is *not* yet flat: 2.6–5.0 ms/B on short prompts, 16.97 ms/B on a 180-byte prompt ([screenshots](https://x.com/cirnosad/status/2136489359826411860)).

**"We don't destroy the context" and context extrapolation.** The flat 1×→8× bpb curves ([arrtificer](https://x.com/arrtificer/status/2136616655396692014), [joaopissad](https://x.com/joaopissad/status/2135900249998991537), [WikiText-2](https://x.com/doutorjoaovitor/status/2135905552433647771)) compare a recurrent model against a **RoPE GPT evaluated past its training length**. RoPE models degrade sharply there, so this compares a recurrent model with a broken baseline, not with the best transformer. At 1× context the GPT wins in every posted comparison: 2.07 vs 2.25, and 1.900 vs 2.108. A fair test needs a sliding-window, NoPE/ALiBi or SSM/DeltaNet baseline. **my inference**, grounded in the posted numbers. There are also known limits on what fixed-state models can recall ([Alman & Yu 2024](https://arxiv.org/abs/2410.04271)), and hybrid models keep some attention for that reason.

### d2. Test-time loop count

**Claim.** "Trained for 3 loops, a 4th loop at inference did better" ([lab note](https://x.com/cirnosad/status/2133913027875635691)). **author assertion only**

**Counter-evidence** ([table](https://x.com/designerofevery/status/2136212326214758595); **screenshot**). Perplexity at K = 6 → 8 → 12 → 16 (trained at K=6):
- pairwise: 9.53 → 9.97 → 14.33 → 25.49;
- Householder-WY: 9.40 → 9.59 → 11.73 → 17.02.

Both get **worse** with more loops.

The WikiText-2 table reports a negative "Lyapunov" exponent, λ_L = −0.159 / −0.183 ("contracting") for the spinor, vs +0.616 for the GPT. That is the right *condition* for extra loops to be safe (a contraction converges to a fixed point), but it does not make extra loops *useful*.

**Math of when extra loops help.** If the loop map F is a contraction with Lipschitz constant L < 1, then the iterates x_(k+1) = F(x_k) converge to a unique fixed point x*, with ‖x_k − x*‖ ≤ L^k ‖x_0 − x*‖. Extra loops then refine toward x* rather than diverging.

Training signals that encourage this:
- a fixed-point loss ‖F(x_K) − x_K‖ (the "fp_loss" in the community table);
- loss at random K (stochastic depth over loops);
- iterative supervision at every loop.

tinylab already has [depth_sampler.py](https://github.com/claysauruswrecks/tinylab/blob/6ce5e1c/tinylab/model/depth_sampler.py) and [iterative_supervision.py](https://github.com/claysauruswrecks/tinylab/blob/6ce5e1c/tinylab/model/iterative_supervision.py) for the last two.

**Literature:**
- [Geiping et al. 2025](https://arxiv.org/abs/2502.05171) (random-depth training enables test-time depth scaling);
- [DEQ](https://arxiv.org/abs/1909.01377);
- [Looped Transformers for length generalization](https://arxiv.org/abs/2409.15647);
- [2612.25599](https://arxiv.org/abs/2612.25599) on what loops compute in pretrained looped LMs. **established**

### d3. Low-precision decode

Because states are bounded (§b4), INT8 dp4a kernels are plausible end-to-end. Today the posted LLM checks quantise only weights and the readout input ([screenshot](https://x.com/designerofevery/status/2136424172926456108)). **author assertion only** for speed numbers.

---

## 2. LLM claims ledger

| # | Claim | Source | Label |
|---|---|---|---|
| L1 | 1.55 MB LLM on < 200 MB data gives semi-coherent English | [post](https://x.com/cirnosad/status/2135925914651521208) | screenshot; the artifact is really 1.55 MB + 32 MiB hash; a zero-param n-gram gives similar text (**verified here**) |
| L2 | Same "embryo" across games and the LLM | [post](https://x.com/cirnosad/status/2136043598499971239) | author assertion only |
| L3 | Spectroscopy strips a physics layer from English | [post](https://x.com/cirnosad/status/2135896226998727062) | author assertion only |
| L4 | 48.5M naive spinor LM, 10¹⁸ FLOP, 3 h RTX 5090 | [post](https://x.com/cirnosad/status/2136489359826411860) | screenshot (demos only, no bpb) |
| L5 | 280K > 7.46M GPT (1.9686 bpb at 16×) | [post](https://x.com/joaopissad/status/2136040635387802013) | screenshot; the comparison is at 16× context, where RoPE GPTs break |
| L6 | War and Peace: flat bpb at 8× context | [post](https://x.com/arrtificer/status/2136616655396692014) | author assertion; GPT better at 1× |
| L7 | 3.2M TinyStories, 0.69–0.72 bpb, 6.6 min on an RTX 4060 | [post](https://x.com/designerofevery/status/2136625538793943307) | screenshot; no plain-GPT column |
| L8 | Householder-WY beats pairwise LLG | [post](https://x.com/designerofevery/status/2136212326214758595) | screenshot (small margin, one seed?) |
| L9 | Lossless W8A8 (√3 bound) | [post](https://x.com/designerofevery/status/2136424172926456108) | bound **verified here**; LLM check is partial |
| L10 | Extra test-time loops help | [lab note](https://x.com/cirnosad/status/2133913027875635691) | **contradicted** by the community table |
| L11 | "No hyperparameters" | [post](https://x.com/cirnosad/status/2136043598499971239) | **contradicted** by the code |
| L12 | LLG beats SwiGLU/GELU | [reply](https://x.com/cirnosad/status/2136479348039516297) vs [ablation](https://x.com/i/status/2136127157709791706) | disputed; screenshots on both sides |
| L13 | Spinor beats GPT on byte-level WikiText-2 | [table](https://x.com/doutorjoaovitor/status/2135905552433647771) | **contradicted at 1×** (2.108 vs 1.900); "wins" only past the GPT's training length |
| L14 | The physics paper is the foundation of the ML "breakthrough" | [post](https://x.com/cirnosad/status/2136634451933474830); [paper](https://doi.org/10.5281/zenodo.18109461) | author assertion only; the paper has no ML content (§4.4) |
| L15 | Consciousness might be an unstable soliton | [post](https://x.com/cirnosad/status/2135614657029144992) | author assertion only; the paper's "unstable soliton" is a decaying breather particle, not a brain model (§4.5.4) |
| L16 | The "continuum equation" gives the sleep/wake training schedule | [post](https://x.com/cirnosad/status/2135372945803686039) | author assertion only; the paper has no schedule (§4.5.4) |
| L17 | The paper derives QM "without postulates" | [paper pp. 87–90](sources/zenodo_18109461_draft.pdf#page=87) | overstated: the key inputs are assumptions under other names; most algebra **verified here** (§4.6) |
| L18 | The vanilla Transformer is the "broken limit" of a complex (ω, γ) spinor loop; its heuristics are "scar tissue" | [post](https://x.com/cirnosad/status/2136113304389255449) | author assertion only; partly right for RoPE/ALiBi/norms (equivalences **verified here**), wrong for softmax (§5.3–5.4) |
| L19 | Many people independently got "the same result" | [replies](https://x.com/iterativeprog/status/2136118347754594507) | author assertion only (no artefacts); controlled runs tie or lose ([davidobot_](https://x.com/davidobot_/status/2136199300384272887), [cMinh08907988](https://x.com/cMinh08907988/status/2136127157709791706)) (§5.5) |
| L20 | A flat real vector space is "broken" | [post](https://x.com/cirnosad/status/2136113304389255449) | **contradicted**: complex λ = real 2×2 block (**verified here**); tuned real looped RoPE matches LLG ([davidobot_](https://x.com/davidobot_/status/2136199300384272887)) |
| L21 | An alternative "positional encoding" that is held back for priority | [post](https://x.com/cirnosad/status/2136115233475465623) | author assertion only; a rotating recurrent state already encodes position (§5.3) |
| L22 | WalkureAlice: "correct RSI", 3.5M CPU model proves unseen derivatives/Taylor/ODE at 100% | [post](https://x.com/WalkureAlice/status/2136434502096527406), [table](https://x.com/WalkureAlice/status/2136461182714450115) | screenshot; the task is a Z₄ phase walk (**verified here**); the jump followed a hand-added rule (§6) |
| L23 | WalkureAlice: 27/27 leaves used with no auxiliary loss; bilingual specialisation | [post](https://x.com/WalkureAlice/status/2136434502096527406) | screenshot |
| L24 | WalkureAlice: CPU streaming 76× faster than an RTX 4090 | [post](https://x.com/WalkureAlice/status/2136503598557368714) | screenshot; reflects batch-1 GPU overhead, not the architecture (my inference) |
| L25 | cirnosad has priority over "Looped Weight-Space Programming" | [post](https://x.com/cirnosad/status/2136687648995692665), [paper](https://arxiv.org/abs/2612.41432) | author assertion only; the idea predates both (§7.3); author's reply in thread: **could not access** |
| L26 | Householder-WY beats pairwise LLG and is "better at K = 16" | [post](https://x.com/designerofevery/status/2136212326214758595) | screenshot; 0.007 bpb margin, one run; both get worse with more loops (§8.2) |
| L27 | "Lossless INT8" | [post](https://x.com/designerofevery/status/2136424172926456108) | screenshot; only weights + readout input quantised, inner steps in float (§8.2) |
| L28 | Double-sided delta memory is a better associative store | [post](https://x.com/whyarethis/status/2136325556941787348) | **contradicted**: many-to-one erase **verified here** (C10); also reported by [max_roisch](https://x.com/max_roisch/status/2136480909570281658) |
| L29 | O(5) det = −1 lifting solves S₅ at 100% vs DeltaNet 0–27% | [post](https://x.com/max_roisch/status/2136480909570281658) | screenshot; consistent with published negative-eigenvalue results |
| L30 | 1,282-param D4-S2-LLG beats a 108K ConvResNet on Othello and generalises to 8×8 | [post](https://x.com/designerofevery/status/2136069686114517266) | screenshot table; 6×6 gap not significant (t = 1.4), 8×8 gap real (t = 10.8) and explained by a size-agnostic D4 stencil; γ = 0 ties (**verified** arithmetic, §9.1) |
| L31 | "In less than an hour … i got a positive" by sending tweets to Neon | [post](https://x.com/designerofevery/status/2136069686114517266) | author assertion only; shows the replication was agent-generated (§9.0) |
| L32 | CarbonVision v3: 86.84% CIFAR-10 at 472,114 params, no norms or ReLU | [post](https://x.com/joaopissad/status/2136088157460521154) | screenshot table; below ResNet-20 (0.27M, 91.25%, **established**) |
| L33 | The model grows as it trains, heals on retraining, splits time constants GPU/CPU "like a neural-glial system", trains online | [post](https://x.com/cirnosad/status/2136052010407588256) | author assertion only (image has no technical content) |
| L34 | β_t = β₀ σ(a Δ_Seebeck + b E_Faraday − θ) | [post](https://x.com/Revedelune9/status/2136324743368507420) | author assertion only (untested LLM suggestion); a surprise-gated β helps after a shift in a toy (**verified here**, B8) |
| L35 | "Continuity Model"; bioelectric pattern-recovery theorem | [post](https://x.com/roydherbert/status/2136682282538631209), [preprint](https://doi.org/10.5281/zenodo.21347517) | author assertion only; no ML content; telegraph modes become oscillatory for τ > 0 (**verified here**, B11) |
| L36 | 1M tokens on a 26B model on an M1 Max, flat 14.50 GiB, 40.1 t/s vs stock 15.1 t/s | [post](https://x.com/whyarethis/status/2136639054125089134), [repo](https://github.com/project-89/coherence-llm) | logs or benchmarks (project receipts, not re-run); flat mode is lossy (0/3 passkeys); 5/30 layers global; speeds at 1M vs 64K, not like-for-like |
| L37 | Reversible unfold gives 100% exact passkey recovery at 16K/64K/128K | [post](https://x.com/whyarethis/status/2136639057740579078) | logs or benchmarks; needs O(T) host memory (24.2 GiB at 128K per [harnessi_ng](https://x.com/harnessi_ng/status/2136678099953844443)); RULER at 128K–1M not run ([post](https://x.com/whyarethis/status/2136621117280530434)) |
| L38 | A folded bin keeps a first-order lower bound; ‖k̄_b‖ is a phase-coherence order parameter | [post](https://x.com/whyarethis/status/2136661711482716186) | **verified here** (B3 Jensen bound, B4 closed form); a needle inside a bin is lost (B3), as the project's Knife-Edge paper says |
| L39 | Fold-KV is StreamingLLM + Quest + KIVI with no new RoPE geometry and undefined glue | [post](https://x.com/ekryski/status/2136616784828793325) | author assertion only; consistent with my reading (§9.6) |
| L40 | v2: exp2, Hadamard rotation, 1-bit LRU retrieval, Chan–Welford downdate | [post](https://x.com/ChezRD/status/2136603979542864371), [kernels](https://github.com/dberget/kv-attn-kernels) | merge/downdate exact (**verified here**, B2); kernels **shown in code** (third party); timings not re-run |
| L41 | Selective Attention has a computable error bound | [post](https://x.com/SFourdrinier/status/2136640224080150987) | inequalities **verified here** (B6, 0 violations); box bound loosens with d (16.5 logits at d = 128, B5), so the bound is mostly a flag |
| L42 | "Beast": bounded state, Hebbian learning, hash chain, never drops the tail | [post](https://x.com/Corebear667/status/2136681470890782752) | author assertion only |
| L43 | Omni-modal JEPA memory with Stiefel bridges; Broca-32M + Wernicke-1.5M language center | [post](https://x.com/AndreBuckingham/status/2136334773400621164), [weights](https://huggingface.co/buckmazzta/cerebro-models) | logs or benchmarks (metric ledgers with weights, not re-run); names do not match file sizes (~47.5M and ~3.7M weights, B10) |
| L44 | Dory2.0-4B runs on an AMD XDNA 2 NPU at 28 tok/s | [post](https://x.com/AndreBuckingham/status/2136729631948521755), [HF](https://huggingface.co/buckmazzta/Dory2.0-4B-NPU2) | screenshot (chart); repo exists; not run |
| L45 | NVIDIA Dory2.0 4B: loops add accuracy (1 → 4 loops: +7.25 points, AIME25 74.8 → 94.6) | [page](https://research.nvidia.com/labs/nemotron/dory2.0/), [arXiv 2610.12582](https://arxiv.org/abs/2610.12582) | **established** (vendor report + open weights; not run here) |
| L46 | The "1.55 MB" English result is mostly a hashed context-mixing memory with a small gated net | §11.6, [post](https://x.com/cirnosad/status/2135925914651521208) | reconstruction (my inference); a 1.0 MiB context mixer alone gives 2.21 bpb and semi-coherent text (**verified here**, R1) |
| L47 | "Grows as it learns", "heals", "trained online" = counting memory + test-time learning + function-preserving growth | §11.5, [post](https://x.com/cirnosad/status/2136052010407588256) | reconstruction (my inference); growth exactness **verified here** (R2); TTT/Titans/MSG **established** |
| L48 | "Analytical core" = fixed, fitted or hand-written operators instead of learned weights | §11.2, [post](https://x.com/cirnosad/status/2135896226998727062) | reconstruction (my inference); adjacent: [Vals AI hand-built LM](https://www.vals.ai/research/hand-built-language-model), 1.54 bpb on enwik8 with no training (blog report, not re-run); spectroscopy and DMD **verified here** on synthetic data (R5, R9) |
| L49 | "Physics-driven" = exact rotation + damping, energy relaxation, oscillator binding | §11.3 | reconstruction (my inference); identities **verified here** (R3, R4, R8); LM benefit unshown |
| L50 | "Different algebra" = complex/quaternion sharing, Householder reflections, ternary weights, phasor binding | §11.4 | reconstruction (my inference); R6, R7 **verified here**; DeltaProduct/BitNet **established** |

## 3. What I ran

- [analysis/llm_mechanism_snippets.py](analysis/llm_mechanism_snippets.py) → [output](analysis/llm_mechanism_snippets_output.txt). float64 checks of:
  - S² + Newton renormalisation;
  - LLG norm, rotation and damping properties;
  - the √3 bound and INT8 error;
  - the linear-attention identity;
  - delta-rule exact recall and WY chunking;
  - SVD truncation and Löwdin operator fitting;
  - that the MP-2S step runs;
  - WSD values and the distillation target.
- [analysis/hash_ngram_calibration.py](analysis/hash_ngram_calibration.py) → [output](analysis/hash_ngram_calibration_output.txt). A zero-parameter byte n-gram model (orders 0-5) on *War and Peace* ([Gutenberg #2600](https://www.gutenberg.org/ebooks/2600)): 13.5 MiB of tables, **2.054 bpb** held-out, samples quoted in §1.4. (A first attempt with a 32 MiB collision-prone uint16 count table scored 3.574 bpb and produced garbage once sampling left seen contexts. I replaced it with exact hashed keys. Table design matters.)
- [analysis/rsm_paper_checks.py](analysis/rsm_paper_checks.py) → [output](analysis/rsm_paper_checks_output.txt). Checks for §4: the Hopf map, Cayley = Crank–Nicolson norm preservation, per-loop phase, breather beats, a circulant "analytic layer" split, and the paper's Compton table (eq. 236), Rydberg formula (eq. 198) and London depth (eqs. 184, 187–189).
- [analysis/omega_gamma_checks.py](analysis/omega_gamma_checks.py) → [output](analysis/omega_gamma_checks_output.txt). float64/complex128 checks C1–C13 for §5–§8 (list in §0). Uses numpy and torch (for the Bessel functions).
- [analysis/batch3_checks.py](analysis/batch3_checks.py) → [output](analysis/batch3_checks_output.txt). float64/complex128 checks B1–B11 for §9 (list in §0). numpy only.
- [analysis/reconstruction_checks.py](analysis/reconstruction_checks.py) → [output](analysis/reconstruction_checks_output.txt), with the C context-mixing model [analysis/cm_tiny.c](analysis/cm_tiny.c). Checks R1–R9 for §11: context-mixing bpb at 0.26–28 MiB budgets with text samples, function-preserving growth, Hopfield = attention, integrator energy drift, DMD recovery of (ω, γ), FHRR binding capacity, size and ternary arithmetic, Kuramoto binding, circulant "spectroscopy".
- No LM training was run. No code was written into tinylab.

## 4. The source paper: "Relativistic Soliton Mechanics"

This section covers the physics paper the author points to as the foundation of the work. I read all 104 pages. Page links go to the local PDF; PDF page numbers match the printed ones.

### 4.0 Record and status

| Field | Value |
|---|---|
| Title | *Relativistic Soliton Mechanics. The derivation of the Schrödinger equation, the Planck relation, the de Broglie relation, the Klein–Gordon equation and the London equation, with quantum mechanics emerging in the form of the unique low-energy limit of nonlinear electromagnetism under Lorentz invariance.* Marked "[DRAFT]" ([p. 1](sources/zenodo_18109461_draft.pdf#page=1)) |
| Author | "Korobochka". The title-page footnote reads "Gensokyo @cirnosad" ([p. 1](sources/zenodo_18109461_draft.pdf#page=1)) |
| Date / version | December 31, 2025 ([p. 1](sources/zenodo_18109461_draft.pdf#page=1)); Zenodo v1, working paper, published 2025-12-31 |
| DOI | [10.5281/zenodo.18109461](https://doi.org/10.5281/zenodo.18109461) (this version); [10.5281/zenodo.18109460](https://doi.org/10.5281/zenodo.18109460) (all versions). Record: [zenodo.org/records/18109461](https://zenodo.org/records/18109461) |
| Zenodo metadata | "Conference website" [cirno.substack.com](http://cirno.substack.com); 18,513 views and 12,091 downloads when I read it; no license, keywords or references listed in the metadata (the PDF itself has 82 references, [pp. 100–104](sources/zenodo_18109461_draft.pdf#page=100)) |
| Length | 104 A4 pages: main text [pp. 4–90](sources/zenodo_18109461_draft.pdf#page=4), Appendices A–C [pp. 91–98](sources/zenodo_18109461_draft.pdf#page=91), Epilogue [p. 99](sources/zenodo_18109461_draft.pdf#page=99), references [pp. 100–104](sources/zenodo_18109461_draft.pdf#page=100) |
| Local copies | [PDF](sources/zenodo_18109461_draft.pdf), [extracted text](sources/zenodo_18109461_draft.txt), [per-page text](sources/rsm_pages/) |
| Peer review | **None.** Zenodo is a repository, not a journal. The epilogue thanks "private peer reviewers and background collaborators" ([p. 99](sources/zenodo_18109461_draft.pdf#page=99)); that is not formal review |
| Author's posts about it | Announcement, 2025-12-31 07:58 PT ([post](https://x.com/cirnosad/status/2006394514479730765)). On 2026-12-25 17:25 PT: "without this paper and without the hard work that went into it, I could not have gotten this break through in cybernetics" ([post](https://x.com/cirnosad/status/2136634451933474830)). **author assertion only** |

**Labels in this section.** I use the report's labels (§0) with one addition for the paper's own steps:
- **follows (checked)**: the step follows from the paper's stated premises. I checked the algebra or the numbers myself ([analysis/rsm_paper_checks.py](analysis/rsm_paper_checks.py) → [output](analysis/rsm_paper_checks_output.txt)).
- **asserted in paper**: stated but not derived. This is the same as **author assertion only**.
- **established**: a standard textbook result that the paper re-derives.

### 4.1 What the paper says, in one paragraph

The paper argues by elimination that an electron cannot be a point or a rigid body. So it must be a **soliton**: a localized, self-sustaining knot in a nonlinear electromagnetic field. Further, it must be a *single-frequency* ("fundamental", not "breather") soliton with a rest frequency ω₀. Boosting that internal phase gives E = χω and p = χk, with an unknown constant χ (the Planck and de Broglie relations). The soliton's coarse energy density ρ and its phase θ are packed into ψ = √ρ e^{iθ}. The relativistic dispersion relation ω² = c²k² + ω₀² then becomes the free Klein–Gordon equation through a Fourier transform. Next, the paper lists every Lorentz-invariant term, up to a "dimension 4" cutoff, that couples ψ to the potential A. It removes the terms that break phase invariance, gauge invariance, or the compatibility of the two continuity equations. What is left is exactly scalar electrodynamics: the Klein–Gordon equation with D_µ = ∂_µ − i(q/χ)A_µ, plus a Maxwell equation with an extra |ψ|²A term, which the paper reads as the London equation. The non-relativistic limit gives the Schrödinger equation. χ = ℏ is then fixed from blackbody radiation, and a frequency-only derivation of Compton scattering is offered as a direct measurement of ω₀. The paper gives **no soliton solution, no nonlinear Lagrangian, no spin and no dissipation**. It has **nothing about neural networks, brains, consciousness or learning**.

### 4.2 Structure

| § | Pages | Content |
|---|---|---|
| 1 Introduction | [pp. 4–5](sources/zenodo_18109461_draft.pdf#page=4) | Aim: does QM follow from Lorentz-covariant classical fields, local conservation and nonlinearity? Spin is declared out of scope ([p. 5](sources/zenodo_18109461_draft.pdf#page=5)) |
| 2 Background | [pp. 5–8](sources/zenodo_18109461_draft.pdf#page=5) | History: Planck, Einstein, Bohr, Heisenberg, de Broglie, Schrödinger; quotes saying the Schrödinger equation "cannot be derived" ([p. 7](sources/zenodo_18109461_draft.pdf#page=7)) |
| 3 Particle ontology | [pp. 9–14](sources/zenodo_18109461_draft.pdf#page=9) | Eliminates point particles ([pp. 9–10](sources/zenodo_18109461_draft.pdf#page=9)) and rigid bodies ([pp. 10–11](sources/zenodo_18109461_draft.pdf#page=10)); Poincaré's "end of matter" ([p. 11](sources/zenodo_18109461_draft.pdf#page=11)); the soliton ([pp. 12–13](sources/zenodo_18109461_draft.pdf#page=12)); three criteria for an ontic theory ([p. 13](sources/zenodo_18109461_draft.pdf#page=13)) |
| 4 Constraining the soliton | [pp. 15–16](sources/zenodo_18109461_draft.pdf#page=15) | Requirements: stability, conservation, Coulomb far field, kinematics, spin, pair creation, gravity |
| 5 Stability | [pp. 16–19](sources/zenodo_18109461_draft.pdf#page=16) | Soliton categories; Hopfion-like class chosen; breathers excluded; Euler–Heisenberg Lagrangian; superfluid vortices |
| 6 Conservation and kinematics | [pp. 20–22](sources/zenodo_18109461_draft.pdf#page=20) | Charge (Gauss law), mass (left open), energy (Poynting continuity) |
| 7 Lorentz-invariant wave kinematics | [pp. 23–26](sources/zenodo_18109461_draft.pdf#page=23) | "Derivation" of E = χω, p = χk |
| 8 Wave mechanics | [pp. 27–32](sources/zenodo_18109461_draft.pdf#page=27) | Worldtube picture; ψ = √ρ e^{iθ}; current j^µ |
| 9 Source-free wave equation | [pp. 33–36](sources/zenodo_18109461_draft.pdf#page=33) | Dispersion → Schrödinger and Klein–Gordon via Fourier |
| 10 Coupling EM to ψ | [pp. 37–57](sources/zenodo_18109461_draft.pdf#page=37) | Field decomposition; Lagrangian term enumeration; compatibility; KG with D_µ; Schrödinger limit |
| 11 Experiments | [pp. 58–87](sources/zenodo_18109461_draft.pdf#page=58) | Blackbody (χ = ℏ); London equation; flux closure (unfinished); hydrogen; transitions; photoelectric; Thomson; Compton and "measuring ω₀" |
| 12 Conclusion | [pp. 88–90](sources/zenodo_18109461_draft.pdf#page=88) | Recap and objections the author anticipates |
| App. A / B / C | [p. 91](sources/zenodo_18109461_draft.pdf#page=91) / [p. 92](sources/zenodo_18109461_draft.pdf#page=92) / [pp. 93–98](sources/zenodo_18109461_draft.pdf#page=93) | No ontic photons; Bell's theorem (embraces nonlocality); origin of χ and α (ring-vortex toy model, rejected by the author) |
| Epilogue | [p. 99](sources/zenodo_18109461_draft.pdf#page=99) | Personal note; acknowledgments |

### 4.3 The derivation chain, step by step

Equation numbers are the paper's own. Where the PDF text extraction lost a symbol (for example the *i* in eq. 62), I give the form that the surrounding text and the later equations require.

**Step 0. Premises** (the paper's own list, [p. 88](sources/zenodo_18109461_draft.pdf#page=88)).
- Every inertial frame obeys Lorentz invariance.
- "Reality is real", so point particles and rigid bodies cannot exist. That leaves solitons.
- Charge and energy are conserved, so the soliton is "fundamental", with one rest frequency ω₀.
- A fourth premise is never written down but is used everywhere: an unspecified **nonlinear, nonlocal "restorative force"** holds the soliton together ([p. 17](sources/zenodo_18109461_draft.pdf#page=17), [p. 29](sources/zenodo_18109461_draft.pdf#page=29), [p. 43](sources/zenodo_18109461_draft.pdf#page=43), [p. 86](sources/zenodo_18109461_draft.pdf#page=86)).

**Step 1. Elimination** ([pp. 9–14](sources/zenodo_18109461_draft.pdf#page=9)).
- Point particles fail: infinite self-energy from Gauss's law, Abraham–Lorentz–Dirac runaway, renormalisation, "absolutely zero physical mechanism for spin", and s-states overlapping the nucleus ([pp. 9–10](sources/zenodo_18109461_draft.pdf#page=9)).
- Rigid bodies fail: Born rigidity, g = 1 instead of 2, superluminal spin speed, the 4/3 problem and Poincaré stresses ([pp. 10–11](sources/zenodo_18109461_draft.pdf#page=10)).
- Strings, branes and loop quantum gravity are set aside as under-specified ([p. 14](sources/zenodo_18109461_draft.pdf#page=14)).
- What remains is "stable field disturbances (solitons) or higher dimensional disturbances yet to be discovered" ([p. 14](sources/zenodo_18109461_draft.pdf#page=14)).
- *Label:* **asserted in paper**. This is a philosophical argument built on the paper's own three criteria ([p. 13](sources/zenodo_18109461_draft.pdf#page=13)), not a derivation.

**Step 2. Which soliton** ([pp. 15–19](sources/zenodo_18109461_draft.pdf#page=15)).
- Candidate classes are listed ([p. 16](sources/zenodo_18109461_draft.pdf#page=16)). Skyrmions are "sidestepped for convenience because they need a scalar (or group-valued) field" ([p. 16](sources/zenodo_18109461_draft.pdf#page=16)).
- The Hopfion-like class is "the sole realistic choice". Then: "Hopfions prove unstable when governed by simple Lagrangians (see Derrick's theorem) though nonlocality in the field dynamics bypasses the restriction" ([p. 17](sources/zenodo_18109461_draft.pdf#page=17)).
- Breathers are excluded. Two internal frequencies would beat at |ω₁ − ω₀| and radiate, but electrons are stable for more than 10²⁸ years ([pp. 17–18](sources/zenodo_18109461_draft.pdf#page=17)). Then: "Since breather solutions naturally decay, they constitute suitable candidates for unstable particles" ([p. 18](sources/zenodo_18109461_draft.pdf#page=18)).
- The vacuum nonlinearity is written as the weak-field Euler–Heisenberg Lagrangian ([p. 18](sources/zenodo_18109461_draft.pdf#page=18)):
  - eq. (4): L = ε₀F + (αε₀ / 90πE_c²)(4F² + 7G²) + …, with F = ½(E² − c²B²) and G = cE·B;
  - eq. (5): e·E_c·λ̄_c = m_e c², linking the Schwinger field E_c to the electron.
- *Label:* eq. (4) **established** (I checked that the coefficient equals the standard 2α²ε₀²ℏ³/45m⁴c⁵). The exclusion of breathers is partly argued. That the interior does not radiate is **asserted in paper** ("Since zero such framework exists…", [p. 18](sources/zenodo_18109461_draft.pdf#page=18)).

**Step 3. Conservation** ([pp. 20–22](sources/zenodo_18109461_draft.pdf#page=20)).
- Gauss's law far from the core: ∮D·dS = −|e| (eq. 6); E = q/4πε₀r² (eq. 7).
- Energy: u = ½(E·D + B·H) and S = E×H (eq. 10); E₀ = ∫u dV (eq. 11); ∂u/∂t + ∇·S = 0 (eq. 13).
- The origin of mass is explicitly left out: "Battles must be chosen wisely" ([p. 21](sources/zenodo_18109461_draft.pdf#page=21)).
- *Label:* **established**.

**Step 4. Planck and de Broglie relations** ([pp. 23–25](sources/zenodo_18109461_draft.pdf#page=23)).
- Define χ ≡ E₀/ω₀ (eq. 14). The energy centroid gives v = c²p/E (eqs. 15–18).
- Take a local phase ϕ = ω₀t′ − k_y y′ − k_z z′ (eq. 23) and boost it along x. This gives ω = γω₀ and k_∥ = γω₀v/c² (eqs. 24–28).
- Dividing by E = γE₀ and p = γE₀v/c² gives **E = χω and p = χk** (eqs. 29–31).
- *Label:* **follows (checked)**, given one rest frequency whose phase is a Lorentz scalar. This is de Broglie's 1924 "phase harmony" argument ([matter wave](https://en.wikipedia.org/wiki/Matter_wave)); the paper says so on [p. 70](sources/zenodo_18109461_draft.pdf#page=70) and [p. 86](sources/zenodo_18109461_draft.pdf#page=86).
- It gives P^µ ∝ K^µ for **one species** with an **unknown χ**. The paper concedes that ([p. 25](sources/zenodo_18109461_draft.pdf#page=25)) and even suggests ℏ may be electron-specific ([pp. 97–98](sources/zenodo_18109461_draft.pdf#page=97)).

**Step 5. Representation** ([pp. 29–32](sources/zenodo_18109461_draft.pdf#page=29)).
- ρ = T⁰⁰ / ∫T⁰⁰ d³x and ρ_q = qρ (eq. 33).
- The phase lives on S¹. The S² passage, quoted in full because it is the only place S² appears ([p. 30](sources/zenodo_18109461_draft.pdf#page=30)): "the polarization correspondence between E and B maps onto a direction on a unit sphere, or the S² manifold … the observed behavior necessitates a S³ manifold … The Hopf fibration can map this back to S² … The equivalent group action is then, SU(2). A full representation needs quaternions, or a two-dimensional complex vector (spinors). As derivation of the Klein–Gordon equation is the current aim, polarization gets put aside."
- θ = ω₀τ + θ₀ (eq. 34); S = χθ (eq. 35); e^{iθ} = e^{iS/χ} (eq. 36); **ψ = √ρ e^{iθ}** (eq. 37). This is the Madelung form, which the paper names only once ([p. 89](sources/zenodo_18109461_draft.pdf#page=89)).
- Current: j^µ = (i/2)(ψ∂^µψ* − ψ*∂^µψ) and J^µ = (qχ/m)j^µ (eqs. 47–48). Maxwell: ∂_µF^µν = µ₀J^ν (eq. 49).
- *Label:* a construction choice. The paper defends it as "the most natural possible mapping" ([p. 89](sources/zenodo_18109461_draft.pdf#page=89)).

**Step 6. Dispersion → wave equations** ([pp. 33–36](sources/zenodo_18109461_draft.pdf#page=33)).
- E² = p²c² + m²c⁴ becomes ω² = c²k² + ω₀² (eq. 51).
- Non-relativistic limit: ω ≈ ω₀ + χk²/2m (eq. 53). Dropping ω₀ gives ω = χk²/2m (eq. 54).
- Fourier transform: iχ ∂ψ/∂t = −(χ²/2m)∇²ψ (eq. 62).
- Relativistic version: □ψ + (m²c²/χ²)ψ = 0, the **free Klein–Gordon equation** (eqs. 64–67).
- Analogy given: the Woinowsky-Krieger beam η_tt + αη_xxxx − β(∫₀ᴸ(η_x)²dx)η_xx = 0 (eq. 60). It has a nonlocal "stiffening" term and supports solitons ([p. 34](sources/zenodo_18109461_draft.pdf#page=34)).
- *Label:* **established**. Turning a dispersion relation into a PDE this way assumes ψ is a superposition of plane waves obeying a linear law. So the linearity of the coarse-grained ψ is assumed, not derived.

**Step 7. "Field decomposition"** ([pp. 38–40](sources/zenodo_18109461_draft.pdf#page=38)).
- **Φ^µν = F^µν + Σᵢ S_e[ψᵢ]** (eq. 75). The one unified field is split into the matter-free field F and soliton parts S_e[ψᵢ].
- **L[Φ] ≈ L_f[F^µν] ⊕ L_e[S_e[ψ]] ⊕ L_i[F^µν ⊗ S_e[ψ]] ⊕ (higher orders)** (eq. 76). The paper explains: "The L operation functions analogously to Fourier transformation: high-frequency (soliton) terms separate from low-frequency matter-free field terms, and nonlinear products are reduced to single bilinear coupling terms" ([p. 39](sources/zenodo_18109461_draft.pdf#page=39)).
- Bilinear maps are defined in eqs. 77–78.
- Field action written as a fixed kernel, "the full-field Wheeler–Feynman action": S_f = −(µ₀/8π) ∫∫ J_µ(x) δ((x − x′)²) J^µ(x′) d⁴x d⁴x′ (eq. 80). Discretised: **S_f = Σᵢⱼ J_µ(xᵢ) K_ij J^µ(xⱼ)**, "with a large, fixed matrix K_ij" (eq. 81, [p. 40](sources/zenodo_18109461_draft.pdf#page=40)).
- *Label:* the paper itself says "This picture is merely illustrative" ([p. 39](sources/zenodo_18109461_draft.pdf#page=39)). S_e and ⊕ are never defined.

**Step 8. Enumerating Lagrangian terms** ([pp. 41–52](sources/zenodo_18109461_draft.pdf#page=41)).
- Free part: L_e = ∂^µψ*∂_µψ − (m²c²/χ²)ψ*ψ (eq. 88).
- Self-terms are removed one by one ([pp. 42–43](sources/zenodo_18109461_draft.pdf#page=42)):
  - a constant;
  - β√ρ cos θ, which would prevent localisation;
  - ε(ψ² + ψ*²) and η(∂ψ∂ψ + c.c.), which give two dispersion relations;
  - λψ*ψ(ψ + ψ*), which is nonlinear;
  - higher derivatives (Ostrogradsky ghosts);
  - explicit x^µ dependence.
- Dimension counting: [A] = [ψ] = [∂] = 1 and [F] = 2, with the cutoff at 4 (eq. 90). The paper calls this "mainly heuristic" ([p. 44](sources/zenodo_18109461_draft.pdf#page=44)).
- Coupling terms:
  - all 6 dimension-3 monomials fail θ₀ (global phase) invariance ([p. 46](sources/zenodo_18109461_draft.pdf#page=46));
  - of the 10 dimension-4 monomials, 3 survive: **L_int = g₁(i/2)A^µ(ψ*∂_µψ − ψ∂_µψ*) + g₂A_µA^µψ*ψ + g₃(∂_µA^µ)ψ*ψ** (eq. 97);
  - the full Lagrangian is L = L_f + κ(L_e + L_int) (eq. 98).
- Maxwell side: ∂_µF^µν = g₁j^ν + 2g₂A^νρ + g₃∂^νρ (eq. 100). Noether current: j_N^µ = i(ψ∂^µψ* − ψ*∂^µψ) + g₁A^µρ (eq. 112).
- Requiring both continuity equations to hold gives (2g₂ − ½g₁²)∂_ν(A^νρ) + g₃□ρ = 0 (eq. 115). So **g₃ = 0** (eq. 117) and **g₂ = g₁²/4** (eq. 121).
- Dimension 5 gives no terms. For dimension 6, "software was developed to investigate the forms. Overall, 7 monomials survive … 4 terms, with 3 new independent parameters" ([p. 52](sources/zenodo_18109461_draft.pdf#page=52)). The software is not published.
- *Label:* the algebra **follows (checked)**. The inputs, though, are exactly the standard assumptions of scalar QED: global U(1) phase invariance, gauge invariance of A ("Epistemic A gauge invariance can therefore be enforced", [p. 45](sources/zenodo_18109461_draft.pdf#page=45)), locality, dimension ≤ 4 and no higher derivatives. The dimension-6 statement is **asserted in paper**.

**Step 9. Klein–Gordon with coupling** ([pp. 52–53](sources/zenodo_18109461_draft.pdf#page=52)).
- Varying ψ* gives eq. 127. Substituting g₁ = 2q/χ and factoring gives **D_µD^µψ + (m²c²/ℏ²)ψ = 0 with D^µ = ∂^µ − (iq/ℏ)A^µ** (eqs. 128–134).
- The paper says: "No 'minimal coupling' ansatz was needed here; the result was reached through pure deduction" ([p. 53](sources/zenodo_18109461_draft.pdf#page=53)).
- *Label:* **established** result. Calling it ansatz-free is overstated, because gauge invariance was imposed in Step 8.

**Step 10. Schrödinger limit** ([pp. 54–57](sources/zenodo_18109461_draft.pdf#page=54)).
- Write ψ = Ψe^{−iω₀t} (eq. 138), take the electrostatic case A^µ = (ϕ/c, 0) and drop O(1/ω₀) terms (eq. 152). This gives **−(ℏ²/2m)∇²Ψ + VΨ = iℏ∂Ψ/∂t** (eq. 155).
- Negative-frequency solutions are dropped (footnote 38, [p. 54](sources/zenodo_18109461_draft.pdf#page=54)).
- The paper then shows the coupled equation is linear in the field, so "multi-body interaction is another class of problem" ([p. 57](sources/zenodo_18109461_draft.pdf#page=57)).
- *Label:* **established** (the standard non-relativistic limit).

**Step 11. Constants and experiments** ([pp. 58–87](sources/zenodo_18109461_draft.pdf#page=58)).
- **χ = ℏ from blackbody radiation** (eq. 167, [p. 60](sources/zenodo_18109461_draft.pdf#page=60)). Planck's mode restriction is said to "follow directly from E = χω" for electron solitons in the walls. *Label:* **asserted in paper** (no calculation).
- **Room-temperature constraint** κg₁ = qχ/m (eq. 175, [p. 62](sources/zenodo_18109461_draft.pdf#page=62)). It uses random phases so that E[ψ*ψ] → 0. *Label:* **asserted in paper**.
- **London equation** ([pp. 63–66](sources/zenodo_18109461_draft.pdf#page=63)):
  - ∇²B = ½µ₀κg₁²ρ_t B (eq. 183) and 1/λ_L² = ½µ₀κg₁²ρ_t (eq. 184);
  - with the measured λ_L² = m/(µ₀n_s q²) (eq. 187), this gives **g₁ = 2q/χ and κ = χ²/2m** (eq. 189), then J_s = (n_s q/m)(χ∇θ − qA) (eq. 192) and J_s = −(n_s q²/m)A (eq. 193).
  - *Label:* **follows (checked)**: S8 in the script gives λ_L = 53.141 nm both ways for n_s = 10²⁸ m⁻³. It is the standard way the London equation falls out of a charged scalar with a rigid phase (the Ginzburg–Landau route; see [London equations](https://en.wikipedia.org/wiki/London_equations)). λ_L is an *input*, not a prediction.
- **Flux closure** ([pp. 66–67](sources/zenodo_18109461_draft.pdf#page=66)): "[To be completed in the final revision of this paper … ∮∇θ·dl = 2πn. It was taken out from the paper to meet the deadline and will be added next year.]" *Label:* **missing**. This matters: it is exactly the quantization condition that Madelung-type constructions lack (see §4.6).
- **Hydrogen** ([pp. 67–74](sources/zenodo_18109461_draft.pdf#page=67)):
  - time-independent Schrödinger equation (eq. 197);
  - **R_H = m e² g₁² / (256π³ε₀²cχ)** (eq. 198). *Label:* **follows (checked)**: with χ = ℏ and g₁ = 2e/ℏ it gives 10 973 731.59 m⁻¹ against CODATA R∞ = 10 973 731.568 m⁻¹ (S7);
  - qualitative picture: the s-state electron is "stretched out across the distance of 2a₀" and its interaction with the proton produces the Lamb shift ([p. 73](sources/zenodo_18109461_draft.pdf#page=73)), with a laminar-flow (Taylor–Couette) analogy (Fig. 7, [p. 73](sources/zenodo_18109461_draft.pdf#page=73)). No Lamb-shift number is computed;
  - transition probabilities are "beyond the present scope" ([p. 75](sources/zenodo_18109461_draft.pdf#page=75)).
- **Photoelectric and Thomson** ([pp. 76–78](sources/zenodo_18109461_draft.pdf#page=76)): qualitative only.
- **Compton** ([pp. 78–87](sources/zenodo_18109461_draft.pdf#page=78)):
  - interpolated state ψ = a₁ψᵢ + a₂ψ_f (eq. 206) and cross-current (eqs. 209–216);
  - a moving "grating" with beat Ω = ω − ω₀ (eqs. 217–218);
  - frequency and wavevector matching: ω_γ − ω′_γ = Ω (eq. 222) and k′_γ = k_γ − k (eq. 224);
  - with ω² = ω₀² + c²|k|² this gives **1/ω′_γ − 1/ω_γ = (1 − cos θ)/ω₀** (eq. 232), i.e. λ′ − λ = (2πc/ω₀)(1 − cos θ) (eq. 233);
  - Table 1 ([p. 85](sources/zenodo_18109461_draft.pdf#page=85)) gives f₀ = 123.7 ± 3.9 EHz against CODATA 123.559 EHz.
  - *Label:* **follows (checked)**. S6 reproduces 122.1, 128.2 and 120.8 EHz, mean 123.7 ± 4.0. Multiplying eqs. 222, 224 and 225 by ℏ gives standard energy–momentum conservation, so this is the usual Compton formula in frequency units. "Measuring ω₀ independently of ℏ" (eq. 238, ω₀ = 2πc/λ_C) restates that λ_C is a measured length; it does not test the soliton picture. The claim that only one branch radiates is **asserted in paper** ([p. 82](sources/zenodo_18109461_draft.pdf#page=82)).
- **Appendix C, the origin of α** ([pp. 93–98](sources/zenodo_18109461_draft.pdf#page=93)):
  - ring-vortex energy E = ½ρΓ²R(ln(8R/a) − δ) (eq. 246, Kelvin) and its inductor analogue (eq. 250);
  - m_pred/m from eq. 254 gives 98.75% with γ = 2, which the author then **rejects** as geometrically impossible ([p. 97](sources/zenodo_18109461_draft.pdf#page=97), footnote 70);
  - a Lambert-W inversion (eq. 256);
  - "The toy ring electron theory must be rejected as physically impossible on geometric grounds" ([p. 97](sources/zenodo_18109461_draft.pdf#page=97)). An honest negative result.

**The author's own verdict.**
- "the strongest objection would be that no new results have been derived, just a restructuring of how old ones are reached—which is precisely correct" ([pp. 89–90](sources/zenodo_18109461_draft.pdf#page=89)).
- "one objection might be that a soliton solution was never actually produced. Fair, but unreasonable" ([p. 89](sources/zenodo_18109461_draft.pdf#page=89)).

### 4.4 Checklist: what the paper does and does not contain

| Topic | In the paper? | Where | Notes |
|---|---|---|---|
| Lagrangian and field equations | Yes | Euler–Heisenberg eq. 4 ([p. 18](sources/zenodo_18109461_draft.pdf#page=18)); Maxwell eqs. 79, 82, 99 ([pp. 40–47](sources/zenodo_18109461_draft.pdf#page=40)); Klein–Gordon eq. 88 ([p. 42](sources/zenodo_18109461_draft.pdf#page=42)); coupled system eqs. 95–100 ([pp. 47–48](sources/zenodo_18109461_draft.pdf#page=47)), 168, 190 ([p. 61](sources/zenodo_18109461_draft.pdf#page=61), [p. 66](sources/zenodo_18109461_draft.pdf#page=66)) | All standard Lagrangians. The nonlinear, nonlocal Lagrangian that is supposed to make the soliton is never written |
| Soliton ansatz | **No explicit solution** | Requirements only: Coulomb far field (eqs. 6–7), closed Poynting flow ([p. 21](sources/zenodo_18109461_draft.pdf#page=21)), one rest frequency, Hopfion-like topology ([pp. 15–19](sources/zenodo_18109461_draft.pdf#page=15)) | ψ = √ρ e^{iθ} (eq. 37) is a coarse-grained *representation*, not a field solution. The author admits it ([p. 89](sources/zenodo_18109461_draft.pdf#page=89)) |
| Spinor | Mentioned only | [p. 5](sources/zenodo_18109461_draft.pdf#page=5) (SU(2) "via quaternions or 2-spinors"; footnote 3 on Hopf fibrations), [p. 30](sources/zenodo_18109461_draft.pdf#page=30) and footnote 19 | Spin is out of scope ([p. 5](sources/zenodo_18109461_draft.pdf#page=5), [p. 15](sources/zenodo_18109461_draft.pdf#page=15), [p. 89](sources/zenodo_18109461_draft.pdf#page=89)) |
| S² | One passage | [p. 30](sources/zenodo_18109461_draft.pdf#page=30): E–B polarization direction on S²; S¹ × S² rejected, S³ required; Hopf map S³ → S² | No dynamics on S² |
| Precession | **No** | — | The only rotation is the U(1) phase e^{−iω₀t} (eqs. 34–36, 138). No spin or Larmor precession |
| Damping / LLG | **No** | — | "damp" occurs only in the title of reference [64] ([p. 103](sources/zenodo_18109461_draft.pdf#page=103)). "Landau" occurs only as the Landau–Lifshitz textbooks [41], [46] and "Landau and Peierls" ([p. 74](sources/zenodo_18109461_draft.pdf#page=74)). The Klein–Gordon equation is chosen as "the unique non-dissipative second-order PDE" ([p. 5](sources/zenodo_18109461_draft.pdf#page=5)) |
| Continuum / "field decomposition" | Yes | Continuity equations 12–13 ([p. 21](sources/zenodo_18109461_draft.pdf#page=21)), 102–104 ([p. 48](sources/zenodo_18109461_draft.pdf#page=48)), 111–114 ([pp. 49–50](sources/zenodo_18109461_draft.pdf#page=49)); decomposition eqs. 75–76 ([p. 39](sources/zenodo_18109461_draft.pdf#page=39)); fixed-kernel action eqs. 80–81 ([p. 40](sources/zenodo_18109461_draft.pdf#page=40)); the soliton "must be approached as a steady-state fluid dynamics problem" ([p. 29](sources/zenodo_18109461_draft.pdf#page=29)) | — |
| Brains, consciousness, learning, computation | **No** | [p. 9](sources/zenodo_18109461_draft.pdf#page=9): "Machine learning handles such tasks [random model fitting] just fine and interpretation belongs in that realm." [p. 52](sources/zenodo_18109461_draft.pdf#page=52): unpublished term-search software. [p. 57](sources/zenodo_18109461_draft.pdf#page=57): DFT as an empirical many-body method | Nothing on brains, consciousness or neural nets |
| "Unstable soliton" | Yes, for particles | [pp. 17–18](sources/zenodo_18109461_draft.pdf#page=17) (breathers decay, "suitable candidates for unstable particles"); [p. 17](sources/zenodo_18109461_draft.pdf#page=17) (Derrick); [p. 86](sources/zenodo_18109461_draft.pdf#page=86) (Karageorgis–Strauss instability, bypassed by nonlocality) | No link to consciousness |
| Sleep / wake | **No** | — | — |
| Spectroscopy | Only atomic spectra | Fraunhofer lines, Balmer and Rydberg ([pp. 67–69](sources/zenodo_18109461_draft.pdf#page=67)) | Nothing about spectral analysis of weights |

### 4.5 Mapping the paper's equations to the ML mechanisms

**Short version.** None of the math that defines MarsMV4 is in this paper: the Cayley–Möbius LLG step on S², the fixed board operators and the weight-tied loops. The paper supplies vocabulary (soliton, spinor, Hopf, bilinear, nonlocal, restorative force, field decomposition) and a few design instincts. The snippets below show where the two touch and where they don't. They are illustrations, run in float64 ([script](analysis/rsm_paper_checks.py) → [output](analysis/rsm_paper_checks_output.txt)).

| ML mechanism (section in this report) | Paper's closest object | Real mapping? | Label |
|---|---|---|---|
| S² unit-vector state (a1) | E–B polarization on S², S³ → S² Hopf map, "spinors" ([p. 30](sources/zenodo_18109461_draft.pdf#page=30)) | **Kinematic only.** A normalized 2-spinor maps to a unit 3-vector by the Hopf map; the lost U(1) fibre is the paper's phase θ. The paper gives no S² dynamics | my inference |
| LLG rotate-and-damp (a2) | U(1) phase rotation (eqs. 34–36, 138); "restorative force balances dispersion" ([p. 33](sources/zenodo_18109461_draft.pdf#page=33), [p. 72](sources/zenodo_18109461_draft.pdf#page=72)) | **No mapping for damping**: the paper's dynamics are non-dissipative, with no m × H torque and no Gilbert term. The norm-preserving part has a genuine mathematical cousin: a Cayley step *is* Crank–Nicolson for the Schrödinger equation | no mapping (damping); my inference (Cayley) |
| Weight-tied looping as time-stepping (a4, d2) | Autonomous evolution: θ₀ invariance = time-translation symmetry ([p. 46](sources/zenodo_18109461_draft.pdf#page=46)); no x^µ terms ([p. 43](sources/zenodo_18109461_draft.pdf#page=43)) | **Analogy.** A tied loop applies one time-independent propagator repeatedly | my inference |
| Fixed-operator attention bias, bilinear forms (a3, c1) | Fixed-kernel bilinear action Σ J K J (eq. 81); bilinear coupling (eqs. 76–78) | **Structural analogy.** A bilinear form with a fixed, unlearned kernel is a fixed relative bias | my inference |
| "Consciousness might be an unstable soliton" ([post](https://x.com/cirnosad/status/2135614657029144992)) | Breather: two frequencies, beats, radiates, finite lifetime ([pp. 17–18](sources/zenodo_18109461_draft.pdf#page=17)) | **Words only.** No brain model | author assertion only |
| Sleep/wake "training schedule" ([post](https://x.com/cirnosad/status/2135372945803686039)) | None. "Continuum equation" can only mean the continuity equations (eqs. 13, 103, 114), which are conservation laws | **No mapping** | author assertion only |
| "Spectroscopy" layer stripping (b1) ([post](https://x.com/cirnosad/status/2135896226998727062)) | Field decomposition "analogous to Fourier" (eqs. 75–76); enumerate symmetry-allowed terms, then eliminate ([pp. 42–52](sources/zenodo_18109461_draft.pdf#page=42)) | **Method analogy.** Split a trained operator into a symmetry-fixed analytic part plus a residual | my inference |
| "When we win, we will start with the field decomposition" ([post](https://x.com/cirnosad/status/2135899138214736196)) | Eqs. 75–76, plus the paper's attacks on "pedagogy" ([p. 7](sources/zenodo_18109461_draft.pdf#page=7), [p. 58](sources/zenodo_18109461_draft.pdf#page=58), [p. 90](sources/zenodo_18109461_draft.pdf#page=90), [p. 99](sources/zenodo_18109461_draft.pdf#page=99)) | **Matches in wording.** The post replies to a question about learning physics while skipping Newtonian mechanics ([question](https://x.com/smthingboutlace/status/2135898166658847032)); it is about teaching, not an ML method | author assertion only |
| Hash n-gram memory, delta rule, INT8, MP-2S optimizer | — | **None** | — |

#### 4.5.1 S² and "spinors": the Hopf map

The paper says the full internal state needs S³ (equivalently SU(2), unit quaternions or normalized 2-spinors). It also says the Hopf fibration "can map this back to S²" ([p. 30](sources/zenodo_18109461_draft.pdf#page=30)). That map is short:

```python
import numpy as np
z = np.random.randn(2) + 1j*np.random.randn(2); z /= np.linalg.norm(z)   # 2-spinor = point on S^3
n = np.array([2*(z[0].conj()*z[1]).real,
              2*(z[0].conj()*z[1]).imag,
              abs(z[0])**2 - abs(z[1])**2])                                # Hopf map S^3 -> S^2
# |n| == 1 exactly; z -> e^{ia} z leaves n unchanged: the U(1) fibre is the phase theta
```

Output (S1): |n| = 1 to 12 digits, and a global phase changes n by 2.2e-16. **verified here**

What this means for the ML side (my inference):
- MarsMV4's per-token unit 3-vector is the spinor *with its phase thrown away*. That explains the name "spinor".
- The paper builds everything on that phase: E = χω, ψ = √ρ e^{iθ} and the current. So MarsMV4 keeps the part the paper sets aside (polarization) and drops the part the paper uses.
- If you wanted the paper's full object in a model, the state per head would be a unit quaternion (S³, 4 numbers), not a unit 3-vector. No one has tested this; it is an idea, not a result.

#### 4.5.2 The LLG step against the paper's dynamics

LLG for a unit vector m is dm/dt = −γ m × H_eff + α m × dm/dt ([LLG](https://en.wikipedia.org/wiki/Landau%E2%80%93Lifshitz%E2%80%93Gilbert_equation)). The first term is precession and the second is Gilbert damping. The paper has **neither** for a vector field. Its only evolution is the linear, unitary Klein–Gordon/Schrödinger flow, and dissipative terms are excluded on purpose ([p. 5](sources/zenodo_18109461_draft.pdf#page=5), [pp. 42–43](sources/zenodo_18109461_draft.pdf#page=42)).

One real mathematical link exists. MarsMV4's precession uses a Cayley transform, and the Cayley transform of the Schrödinger generator is the **Crank–Nicolson** integrator ([Crank–Nicolson](https://en.wikipedia.org/wiki/Crank%E2%80%93Nicolson_method)):

```python
# one loop = one Cayley (Crank-Nicolson) step of  i*chi*dpsi/dt = H psi,  H = -(chi^2/2m)*Laplacian  (paper eq. 62)
U = np.linalg.solve(I + 0.5j*dt*H/chi, I - 0.5j*dt*H/chi)       # unitary for every dt
# same rational map on a 3-vector, R = (I - h/2 [B]x)^-1 (I + h/2 [B]x): an exact rotation (MarsMV4's precession part)
```

Output (S2): after 200 weight-tied steps |ψ| = 1.0 for Cayley and 1.07e20 for explicit Euler. The 3-vector Cayley map is orthogonal. **verified here**

The damping half of MarsMV4's step (the Möbius pull toward B) has no counterpart in the paper. The nearest text is qualitative: "any perturbation from the steady state will require a restorative force to do work on the soliton, and the result of that is energy loss. The steady state is therefore defined when the restorative force balances out the dispersion" ([p. 72](sources/zenodo_18109461_draft.pdf#page=72)). That is never written as an equation.

#### 4.5.3 Looping as time-stepping

A weight-tied stack of K loops applies one fixed propagator K times. That is a discretised autonomous evolution, and the paper's θ₀ invariance is exactly time-translation symmetry ([p. 46](sources/zenodo_18109461_draft.pdf#page=46)). The per-loop phase of a plane wave shows how the step size enters:

```python
w_exact = chi*(2-2*np.cos(k))/(2*m)          # lattice version of eq. 54 (-> chi k^2/2m for small k)
w_loop  = (2/dt)*np.arctan(0.5*dt*w_exact)   # phase advanced per Cayley loop
```

Output (S3) for k = 0.8 and dt = 0.5: ω_exact = 0.30329 and ω_loop = 0.30271. **verified here**

The ML consequence (my inference) is a real tension. Pure unitary looping *never converges*: it rotates forever. A looped network can only settle into a useful fixed point (as in [DEQ](https://arxiv.org/abs/1909.01377)) if there is damping. MarsMV4 adds that damping (the Gilbert-like γ); the paper's physics does not have it. So "extra test-time loops help" (L10, **contradicted** by the community table) gets no support from the paper either.

#### 4.5.4 "Unstable soliton" and sleep/wake

In the paper, an unstable soliton is a **breather**. It has more than one internal frequency, so its near field beats at |ω₁ − ω₀|, couples to radiation and decays ([pp. 17–18](sources/zenodo_18109461_draft.pdf#page=17)):

```python
single   = abs(np.exp(-1j*w0*t))**2                                   # constant
breather = abs((np.exp(-1j*w0*t) + 0.3*np.exp(-1j*w1*t))/np.sqrt(1.09))**2   # oscillates at |w1-w0|
```

Output (S4): the single-frequency |ψ|² is constant to 9e-16, while the breather's |ψ|² swings by 1.10 with period 2π/|ω₁ − ω₀|. **verified here**

Read this way, "consciousness might be an unstable soliton … not entirely convinced about the energy balance flowing into the system" ([post](https://x.com/cirnosad/status/2135614657029144992), 2026-12-22 21:53 PT) means a pattern that survives only while energy is pumped in. The paper contains nothing about brains. The post's "90% of the experiments have succeeded" is undefined, and its only image is one line, "M1 — Spontaneous 11.7× Thought-vs.-Speech Bifurcation & Zero-Label Hop Discovery" ([image](sources/media/cirnosad_2135614657029144992_3_2135613562748035072.jpg)). **author assertion only (unfalsifiable)**

Sleep/wake: the post "When you have the continuum equation and the actual physics behind the brain … so does the 'training' schedule for it. Including sleeping and waking" ([post](https://x.com/cirnosad/status/2135372945803686039), 2026-12-22 05:52 PT) answers a question about "mitosis of neurons" ([question](https://x.com/mashrafi30/status/2135372522917114302)). **The paper has no schedule, no brain model and no "continuum equation" beyond conservation laws.** The nearest ML ideas are the [wake–sleep algorithm](https://doi.org/10.1126/science.7761831), the WSD cooldown and SWA (a6), and the community's "Selective Melting" metric (c4). **No mapping.**

#### 4.5.5 "Spectroscopy" and "field decomposition"

The paper's method in Steps 7–8 has five moves:
1. Write the unknown full field Φ.
2. Split off the known linear parts, L_f (Maxwell) and L_e (free KG), from a coupling L_i (eqs. 75–76).
3. List every term allowed by symmetry up to a cutoff.
4. Delete the terms that break the constraints.
5. Fit the few survivors (g₁, κ) to experiment.

This is Schwinger's phenomenological-Lagrangian / effective-field-theory recipe, which the paper credits ([43], footnote 32, [p. 44](sources/zenodo_18109461_draft.pdf#page=44)).

In ML terms (my inference): a trained operator W ≈ W_analytic (a symmetry-fixed basis with few coefficients) + W_residual. "Spectroscopy" is then any spectral split (SVD or Fourier) that exposes W_analytic. The paper itself compares its decomposition to Fourier analysis. A minimal example on a position-mixing matrix:

```python
W = C + 0.05*np.random.randn(n, n)        # 'trained' = translation-invariant kernel C + residual
idx = (np.arange(n)[None,:] - np.arange(n)[:,None]) % n
c_hat = np.array([W[idx==d].mean() for d in range(n)])   # project onto circulants: n numbers, not n^2
W_an = c_hat[idx]                                        # the 'analytic layer'; the FFT diagonalises it exactly
```

Output (S5) for n = 128: the circulant part keeps 95.1% of the energy with 128 numbers instead of 16,384, and the FFT diagonalises it (off-diagonal fraction 4e-16). **verified here**

Caveats:
- The paper never applies this to data.
- MarsMV4's 11 fixed whitened board operators (b3) are the real instance of the "analytic layer" idea.
- A translation-invariant part of position mixing is expected in any LM with relative positions (for example [ALiBi](https://arxiv.org/abs/2108.12409)). Finding one is not evidence of "a literal physics-based analytical layer in the English language" ([post](https://x.com/cirnosad/status/2135896226998727062)). **author assertion only**

The fixed kernel of eq. 81, Σᵢⱼ Jᵢ K_ij Jⱼ, has the same form as the fixed relative bias Σ_r u_{h,r} Op_r[i,j] in spinor attention (a3): a bilinear score with a structural, unlearned kernel. That resemblance is real. Nothing in the paper says which kernel to use for text.

### 4.6 Honest assessment

**Status.**
- Not peer reviewed. It is a self-described draft.
- One section is unfinished (flux closure, [pp. 66–67](sources/zenodo_18109461_draft.pdf#page=66)).
- Spin is absent ([p. 89](sources/zenodo_18109461_draft.pdf#page=89)).
- No soliton solution is given ([p. 89](sources/zenodo_18109461_draft.pdf#page=89)).
- The "nonlocal restorative force" is never specified ([p. 89](sources/zenodo_18109461_draft.pdf#page=89): "described but not prescribed nonlocality").
- The dimension-6 term search relies on unpublished software ([p. 52](sources/zenodo_18109461_draft.pdf#page=52)).

**Internal consistency, step by step.**

| Step | Verdict | Why |
|---|---|---|
| Elimination → soliton ([pp. 9–14](sources/zenodo_18109461_draft.pdf#page=9)) | **asserted in paper** | Rests on the paper's own philosophical criteria. Standard QFT also treats electrons as field excitations without solitons, and the paper leaves "higher dimensional disturbances" open ([p. 14](sources/zenodo_18109461_draft.pdf#page=14)) |
| One rest frequency; breathers excluded ([pp. 17–19](sources/zenodo_18109461_draft.pdf#page=17)) | partly argued | The beat-radiation argument is fine. The non-radiating interior and "ω₀ is a conserved topological charge" ([pp. 18–19](sources/zenodo_18109461_draft.pdf#page=18), [p. 82](sources/zenodo_18109461_draft.pdf#page=82)) are **asserted in paper** |
| E = χω, p = χk ([pp. 23–25](sources/zenodo_18109461_draft.pdf#page=23)) | **follows (checked)** | Valid given the premise. χ is undetermined and per-species; this is de Broglie's 1924 argument, not a new derivation |
| ψ = √ρ e^{iθ} ([p. 30](sources/zenodo_18109461_draft.pdf#page=30)) | construction choice | ρ is first the normalised *energy* density (eq. 33), then charge density q·ψ*ψ ([p. 31](sources/zenodo_18109461_draft.pdf#page=31)), then the Born-rule density. The Born rule is not derived; the paper defers to Bohmian mechanics, "any standard reference suffices" ([p. 4](sources/zenodo_18109461_draft.pdf#page=4)). For Klein–Gordon the conserved density is j⁰ ∝ Im(ψ*∂ₜψ). That is not ψ*ψ and can be negative, a known Klein–Gordon issue the paper does not address |
| Dispersion → linear PDE ([pp. 33–36](sources/zenodo_18109461_draft.pdf#page=33)) | **established**, but with a hidden premise | Fourier inversion presumes ψ obeys a *linear* law. That is the key quantum premise, now built into the representation rather than derived |
| Lagrangian uniqueness ([pp. 41–52](sources/zenodo_18109461_draft.pdf#page=41)) | algebra **follows (checked)**; premises = scalar QED | Global U(1) (θ₀ invariance, called "imposed by the construction itself", footnote 34, [p. 46](sources/zenodo_18109461_draft.pdf#page=46)), gauge invariance ([p. 45](sources/zenodo_18109461_draft.pdf#page=45)), locality, dimension ≤ 4 ("mainly heuristic", [p. 44](sources/zenodo_18109461_draft.pdf#page=44)). The g₃(∂·A)·ψ*ψ term is not gauge invariant to begin with |
| "No minimal-coupling ansatz" ([p. 53](sources/zenodo_18109461_draft.pdf#page=53)) | overstated | Requiring gauge-independent physics *is* the gauge principle that produces minimal coupling ([scalar electrodynamics](https://en.wikipedia.org/wiki/Scalar_electrodynamics)) |
| χ = ℏ from blackbody ([p. 60](sources/zenodo_18109461_draft.pdf#page=60)) | **asserted in paper**, with a tension | Planck's law uses E = hν for the *field modes*. Yet [pp. 75–76](sources/zenodo_18109461_draft.pdf#page=75) says "the universality of the relation E = χω was not assumed" for the field. Both cannot carry the weight |
| London equation ([pp. 63–66](sources/zenodo_18109461_draft.pdf#page=63)) | **follows (checked)** | Correct algebra, but λ_L is an input. The ψ*ψ·A term is the textbook charged-scalar (Ginzburg–Landau) mass term. The Wikipedia line it attacks ("cannot be formally derived") refers to a microscopic derivation |
| Hydrogen ([pp. 67–74](sources/zenodo_18109461_draft.pdf#page=67)) | eq. 198 **follows (checked)**; picture **asserted in paper** | The "stretched soliton" and Lamb-shift story has no calculation |
| Compton and "measuring ω₀" ([pp. 78–87](sources/zenodo_18109461_draft.pdf#page=78)) | **follows (checked)** | Equivalent to standard kinematics divided by ℏ. Branch selection is asserted ([p. 82](sources/zenodo_18109461_draft.pdf#page=82)). "Independent of ℏ" is a relabelling of λ_C |
| Stability vs Derrick ([p. 17](sources/zenodo_18109461_draft.pdf#page=17), [p. 86](sources/zenodo_18109461_draft.pdf#page=86)) | **asserted in paper** | Escaping instability through unspecified nonlocality is a promissory note, not a model |

**Comparison with established work.**

- **Euler–Heisenberg and Schwinger.** Eq. 4 is the standard weak-field Euler–Heisenberg Lagrangian ([Heisenberg & Euler 1936, English translation](https://arxiv.org/abs/physics/0605038); [Schwinger 1951](https://doi.org/10.1103/PhysRev.82.664); [overview](https://en.wikipedia.org/wiki/Euler%E2%80%93Heisenberg_Lagrangian)). It is *derived from* electron loops in QED. Using it as the nonlinearity that is supposed to *make* the electron is circular. **established**
- **Born–Infeld nonlinear electrodynamics.** [Born & Infeld 1934](https://doi.org/10.1098/rspa.1934.0059) wrote down an explicit square-root Lagrangian with a maximum field strength. It makes the self-energy of a point charge finite ([overview](https://en.wikipedia.org/wiki/Born%E2%80%93Infeld_model)). That is the concrete, solvable step the paper does not take: it mentions Born–Infeld twice ([p. 16](sources/zenodo_18109461_draft.pdf#page=16), [p. 20](sources/zenodo_18109461_draft.pdf#page=20)) but uses no nonlinear Lagrangian. **established**
- **Skyrme model.** [Skyrme 1961](https://doi.org/10.1098/rspa.1961.0018) and [1962](https://doi.org/10.1016/0029-5582(62)90775-7) use an SU(2)-valued field. A quartic term evades Derrick's theorem, and the topological charge is baryon number. Spin and statistics come from Finkelstein–Rubinstein ([overview](https://en.wikipedia.org/wiki/Skyrmion)). It is a real, computable soliton model of particles. The paper sidesteps it "for convenience" ([p. 16](sources/zenodo_18109461_draft.pdf#page=16)). **established**
- **Faddeev–Niemi hopfions.** The field is a **unit 3-vector n(x) ∈ S²**. The Lagrangian is (∂n)² plus a Skyrme-like term (n·∂_µn × ∂_νn)², and solitons carry a Hopf charge ([Faddeev & Niemi 1997](https://arxiv.org/abs/hep-th/9610193)). Knotted solutions were found numerically by [Battye & Sutcliffe 1998](https://arxiv.org/abs/hep-th/9808129) ([overview](https://en.wikipedia.org/wiki/Hopfion)). **This is the field theory where an "S² state" really lives.** The paper names hopfions but never writes this model. **established**
- **Rañada's knotted EM fields.** [Rañada 1989](https://doi.org/10.1007/BF00401864) built *linear* Maxwell solutions from two maps R³ → S² with Hopf index. They are knotted, but they spread out, as the paper itself says ([p. 18](sources/zenodo_18109461_draft.pdf#page=18)). Reviews: [Arrayás, Bouwmeester & Trueba 2017](https://doi.org/10.1016/j.physrep.2016.11.001) (the paper's ref. [31]); experiment-oriented: [Kedia et al. 2013](https://arxiv.org/abs/1302.0342). Not solitons. **established**
- **LLG micromagnetics.** dm/dt = −γ m × H_eff + α m × dm/dt for unit magnetisation m ∈ S² ([Gilbert 2004 reprint](https://doi.org/10.1109/TMAG.2004.836740); [overview](https://en.wikipedia.org/wiki/Landau%E2%80%93Lifshitz%E2%80%93Gilbert_equation)). Chiral magnets host true topological solitons of an S² field, magnetic skyrmions, stabilised by a Dzyaloshinskii–Moriya term ([Nagaosa & Tokura 2013](https://doi.org/10.1038/nnano.2013.243)). MarsMV4's attention bilinear has exactly such an antisymmetric "[w]× (Dzyaloshinskii–Moriya)" part (a3), and Cayley integrators for LLG are standard ([Krishnaprasad & Tan 2001](https://www.sciencedirect.com/science/article/abs/pii/S0921452601010031)). **So MarsMV4's physics is micromagnetics, not this paper.** **established**
- **Madelung and hydrodynamic QM.** [Madelung 1927](https://doi.org/10.1007/BF01400372) wrote ψ = √ρ e^{iS/ℏ}. The Schrödinger equation then splits into a continuity equation and an Euler equation with a "quantum potential" ([overview](https://en.wikipedia.org/wiki/Madelung_equations)). [Bohm 1952](https://doi.org/10.1103/PhysRev.85.166) and [Nelson 1966, "Derivation of the Schrödinger Equation from Newtonian Mechanics"](https://doi.org/10.1103/PhysRev.150.1079) are earlier "derivations" in the same spirit. [Wallstrom 1994](https://doi.org/10.1103/PhysRevA.49.1613) showed the hydrodynamic equations are *not* equivalent to Schrödinger unless ∮∇S·dl = 2πnℏ is added by hand. **That is precisely the flux-closure condition the paper left unwritten** ([pp. 66–67](sources/zenodo_18109461_draft.pdf#page=66)). The paper's ψ construction is Madelung's, and its matter-wave step is de Broglie's ([p. 71](sources/zenodo_18109461_draft.pdf#page=71), footnote 54: "almost identical in spirit to de Broglie's double solution attempt"). **established**
- **Derrick's theorem.** Static solitons of simple scalar field theories in 3D are unstable ([Derrick 1964](https://doi.org/10.1063/1.1704233); [overview](https://en.wikipedia.org/wiki/Derrick%27s_theorem)). The known ways around it are higher-derivative terms (Skyrme, Faddeev–Niemi), gauge fields, or time dependence (Q-balls). The paper's way around it, "nonlocality", is not specified. The cited [Karageorgis & Strauss 2007](https://doi.org/10.1016/j.jde.2007.06.006) is about instability. **established**

**Bottom line.**
- From §7 on, most equations are correct, standard physics rewritten with χ in place of ℏ. Several numbers check out (S6–S8).
- The novelty is the *order* of the argument and the claim of "no postulates". That claim is overstated. The key inputs are postulates under other names: one rest frequency, a linear coarse-grained ψ, global and local U(1) invariance, a dimension cutoff, and χ = ℏ fitted to data.
- The physical claim, that electrons are EM solitons, has no soliton.
- The author agrees that "no new results have been derived" ([pp. 89–90](sources/zenodo_18109461_draft.pdf#page=89)).

### 4.7 What in it matters for the LLM recipe and the 1.55 MB result

1. **Nothing in the paper is an ML method.** It has no architecture, loss, data, schedule, optimizer or number used by any model. Every LLM or MarsMV4 claim has to stand on code and benchmarks (§1–§3 and the companion report), not on this paper.
2. **The 1.55 MB result: no bearing.** The paper never mentions hashing, n-grams, bytes, compression or small models. The decisive test is unchanged (§1.5–§1.6): matched runs with and without the 32 MiB hash, and with the LLG step swapped for a plain residual or SwiGLU.
3. **Design instincts you could take from it** (my inference; each already exists in ML on its own):
   - norm-preserving, unitary-style updates (Cayley = Crank–Nicolson) that keep activations bounded, which helps INT8 (b4). See [uRNN](https://arxiv.org/abs/1511.06464) and [nGPT](https://arxiv.org/abs/2410.01131);
   - split fixed analytic structure from a learned residual, by enumerating a symmetry-allowed basis and pruning it (b1, b3). This is the effective-field-theory recipe of Steps 7–8;
   - fixed global bilinear kernels as zero-parameter mixing priors (eq. 81 ↔ a3);
   - weight tying as time-translation invariance (a4). The paper's own physics implies loops need *damping* to converge (§4.5.3), and that is the γ term the community found adds nothing (γ = 0 ties, a2).
4. **What it tells you about the posts.** The "physics" in the ML threads is at the level of analogy and vocabulary. The words (soliton, spinor, Hopf, bilinear, nonlocal, restorative force, field decomposition) come from here. The working math (LLG on S², DMI-like bilinears, Cayley steps) comes from micromagnetics and standard ML. The author's statement that the paper enabled the "break through in cybernetics" ([post](https://x.com/cirnosad/status/2136634451933474830)) is **author assertion only**.

### 4.8 The author's Substack

- I fetched [cirno.substack.com](https://cirno.substack.com) ("Cirno's Lake"), its [archive](https://cirno.substack.com/archive) and its [RSS feed](https://cirno.substack.com/feed) on 2026-12-26. They hold **two posts, neither technical**:
  - ["Coming soon"](https://cirno.substack.com/p/coming-soon) (2022-05-08: "a newsletter about World War Three");
  - ["Russia Will Not Use Nuclear Weapons in Ukraine"](https://cirno.substack.com/p/russia-will-not-use-nuclear-weapons) (2022-10-16).
- Nothing on solitons, physics or ML, so there is nothing to cite for the mechanisms.
- The Substack JSON archive API rejected my query parameters with a 400 status. The RSS feed and the archive page agree on the two posts.

---

## 5. Unifying lens: the (ω, γ) complex-oscillator recurrence

### 5.0 The post that frames it

**Post:** [cirnosad 2136113304389255449](https://x.com/cirnosad/status/2136113304389255449), 2026-12-24 06:54 PT (437 likes, 25 replies, 7 quotes, 24.6K views at fetch time). Text: "Korobochka is all you need. I had Neon derive the transformer from 'Attention is all you need' from a Lagrangian modeling the human brain by rejecting the Copenhagen dogma. … I found the key. I found the secret. And if you're smart you can see it too (but please keep it to yourselves oomfies just tell me if you got the same result)."

**Image** ([local copy](sources/media/cirnosad_2136113304389255449_hires.png)). It is a chat with "Neon", which the author elsewhere calls "@GoogleDeepMind Neon" ([post](https://x.com/cirnosad/status/2136723266647494875)). The user turn reads: "Ok, now you can create a looped spinor transformer (without losing the complex values! Now we have omega and gamma) and unwind it, then *break* it by trying to cram it into a vector field." The model replies: "Watching the vanilla Transformer decoder fall out as the *broken limit* of the complex spinor loop is honestly one of the cleanest derivations you can write down. Every 'mysterious' heuristic in *Attention Is All You Need* turns out to be scar tissue from forcing complex (ω, γ) spinor dynamics onto a flat real vector space." Nothing else of the derivation is shown. **Label: author assertion only** (a two-sentence LLM reply; no equations, code or numbers).

**Same-day context:**
- 44 minutes earlier, the bra-ket post Σ_j |v_j⟩⟨k_j|q_i⟩ = (Σ_j |v_j⟩⟨k_j|)|q_i⟩ ([2136102149012758977](https://x.com/cirnosad/status/2136102149012758977)), which is the linear-attention identity (§c1).
- 5 minutes later: "look up Conant–Ashby and plug it into your context" ([2136114619546759539](https://x.com/cirnosad/status/2136114619546759539)), i.e. the good-regulator theorem.
- 8 minutes later: "I'm pre-announcing an alternative 'positional encoding' (it's a terrible term) that I cannot share the details of, for the purpose of priority" ([2136115233475465623](https://x.com/cirnosad/status/2136115233475465623)). **Label: author assertion only.** In the lens below, a state that is multiplied by e^{iω} every step encodes position without any added encoding. That is the most likely reading of this teaser (**my inference**).

**The ω, γ notation.** ω is a rotation angle per step (a frequency). γ ∈ [0, 1] is a decay per step (a forgetting factor). Together they form one complex number λ = γ e^{iω}.

### 5.1 The core recurrence

Per channel j, with input x_t:

  h_t = λ_j h_(t−1) + b_j x_t,  λ_j = γ_j e^{iω_j},  y_t = Re(c_j h_t)

Unrolling gives a causal convolution with kernel λ^k:

  h_t = Σ_(s≤t) λ^(t−s) b x_s,  Re(λ^k) = γ^k cos(ωk)

So each channel is a **damped oscillator**: γ sets how long it remembers (about 1/(1−γ) steps) and ω sets what phase each past input arrives with. A complex number is not needed for this. The real 2×2 block [[γ cos ω, −γ sin ω], [γ sin ω, γ cos ω]] does the same job on a pair of real channels.

**Matrix-state form.** All "linear attention" models generalise h to a matrix memory S (d_k × d_v):

  S_t = A_t S_(t−1) + k_t v_tᵀ,  o_t = S_tᵀ q_t

The choice of the transition A_t is the whole design space. **The eigenvalues of A_t are the (ω, γ) of the model.** Their magnitude is memory (γ). Their angle is phase (ω), which carries position and lets the state count or track symmetry.

**Verified here** ([script](analysis/omega_gamma_checks.py) → [output](analysis/omega_gamma_checks_output.txt)):
- C1: RoPE's 2×2 rotation equals a complex multiply to 2.2e-16; the 2×2 real block equals γe^{iω} exactly;
- C2: the recurrence equals the convolution with kernel λ^k to 4.0e-13 (T = 200, 16 channels).

~~~python
lam = gam * np.exp(1j * om)                          # one complex eigenvalue per channel
h = np.zeros(N, complex)
for t in range(T): h = lam * h + b * x[t]            # recurrent form
K = lam[None, :] ** np.arange(T)[:, None] * b        # kernel lam^k b
h_T = (K[::-1] * x[:, None]).sum(0)                  # convolution form: same h_T
~~~

### 5.2 Each known mechanism as a special or "broken" case

| Mechanism | Transition eigenvalue | ω | γ | Where it acts | Evidence |
|---|---|---|---|---|---|
| RoPE ([2104.09864](https://arxiv.org/abs/2104.09864)) | e^{iθ_j} | fixed θ_j = 10000^(−2j/d) | 1 (no decay) | on q and k inside softmax | **established**; C1 **verified here** |
| ALiBi ([2108.12409](https://arxiv.org/abs/2108.12409)) | e^{−m_h} | 0 | e^{−m_h}, fixed per head | additive log-bias inside softmax | **established**; C4 **verified here** |
| xPos ([2212.10554](https://arxiv.org/abs/2212.10554)) | ζ_j e^{iθ_j} | θ_j | ζ_j < 1 | on q, k inside softmax | **established**; C4 **verified here** |
| RetNet ([2307.08621](https://arxiv.org/abs/2307.08621)) | γ e^{iθ_j} | θ_j | γ per head, fixed | state S, no softmax | **established**; C3 **verified here** |
| LRU ([2303.06349](https://arxiv.org/abs/2303.06349)) | exp(−e^{ν_j} + iθ_j) | learned θ_j | learned, kept < 1 | diagonal complex state | **established** |
| S4D / DSS / S5 ([2206.11893](https://arxiv.org/abs/2206.11893), [2203.14343](https://arxiv.org/abs/2203.14343), [2208.04933](https://arxiv.org/abs/2208.04933)) | exp(Δ(−α_j + iω_j)) | Δω_j | e^{−Δα_j} | diagonal complex state (S4: [2111.00396](https://arxiv.org/abs/2111.00396)) | **established** |
| Mamba ([2312.00752](https://arxiv.org/abs/2312.00752)) | exp(−Δ_t α_j) | **0** (real) | input-dependent | diagonal real state | **established** |
| Mamba-2 ([2405.21060](https://arxiv.org/abs/2405.21060)) | γ_t (scalar per head) | 0 | input-dependent | matrix state | **established** |
| Linear attention ([2006.16236](https://arxiv.org/abs/2006.16236)) | 1 | 0 | 1 (never forgets) | matrix state | **established** |
| GLA ([2312.06635](https://arxiv.org/abs/2312.06635)) | diag(α_t) | 0 | input-dependent per channel | matrix state | **established** |
| DeltaNet ([2406.06484](https://arxiv.org/abs/2406.06484)) | I − β_t k kᵀ: 1 on k⊥, 1−β_t on k | 0, or π if β_t > 1 | 1−β_t along the written key | matrix state | **established**; C8 **verified here** |
| Gated DeltaNet ([2412.06464](https://arxiv.org/abs/2412.06464)) | α_t (I − β_t k kᵀ) | as DeltaNet | α_t × DeltaNet | matrix state | **established** |
| DeltaProduct ([2502.10297](https://arxiv.org/abs/2502.10297)) | product of n_h Householders | two reflections = a plane rotation, so true ω | ≤ 1 | matrix state | **established** |
| LLG on S² (MarsMV4, §a2) | small angle: e^{(iω − αω)Δt} | ω = field strength | e^{−αωΔt} (Gilbert damping) | each 3-vector | **shown in code**; C5 **verified here** |
| nGPT ([2410.01131](https://arxiv.org/abs/2410.01131)) | projection back to the sphere | none built in | forced to 1 by renormalising | hidden state | **established**; C6 **verified here** |
| AKOrN ([2410.13821](https://arxiv.org/abs/2410.13821)) | rotation by Ω_i plus tangent coupling | natural frequency Ω_i | 1 (on the sphere) | each unit vector | **established**; C7 **verified here** |
| uRNN / coRNN / LinOSS ([1511.06464](https://arxiv.org/abs/1511.06464), [2010.00951](https://arxiv.org/abs/2010.00951), [2410.03943](https://arxiv.org/abs/2410.03943)) | unit-modulus or damped oscillator | learned | 1 or damped | state | **established** |

**Notes on each row.**

1. **RoPE is pure ω.** Rotate q at position m and k at position n by e^{imθ} and e^{inθ}. Their dot product depends only on n−m. **Verified here:** score(17, 10) − score(107, 100) = 0.0. RoPE moves the rotation from a state onto the query and key, so a softmax model gets the phase part of the oscillator without a recurrence. It has no γ, which is one reason it breaks past the training length (the WikiText-2 table in TL;DR 4).
2. **ALiBi is pure γ inside softmax.** Adding −m_h(n−j) to the logits equals multiplying the unnormalised weights by γ^{n−j} with γ = e^{−m_h}. **Verified here** to 1.1e-16. **xPos** is RoPE times ζ^{n−m}, so it has both ω and γ. **Verified here:** its score depends only on n−m (difference 0.0).
3. **RetNet is the (ω, γ) recurrence with a matrix state.** Retention is o_n = Σ_(m≤n) γ^{n−m} (q_n e^{inθ}) · conj(k_m e^{imθ}) v_m. It has three exactly equal forms: parallel (QKᵀ ⊙ D)V with D_nm = γ^{n−m}; recurrent S_n = γS_(n−1) + k̃_n^† v_n; and chunkwise. **Verified here:** parallel vs recurrent 7.9e-15, parallel vs chunkwise 5.5e-15 (T = 64, chunk 16). This is the precise sense in which "a transformer is an RNN": with the softmax removed and a fixed decay added, attention becomes a damped rotating memory.
4. **LRU and S4D/S5 are the per-channel form.** LRU sets λ = exp(−exp(ν) + iθ), so |λ| < 1 always. It initialises the magnitudes on a ring near 1 and multiplies the input by √(1−|λ|²). S4D and S5 start from a continuous A = −α + iω and discretise with step Δ. **Mamba drops ω**: its A is real and negative, and Δ_t depends on the input. That makes γ "selective" (content decides what to forget), but with real positive eigenvalues it cannot express sign flips.
5. **Linear attention, then decay, then delta.** Linear attention is A_t = I (γ = 1, no forgetting). Decay versions put γ in (RetNet, Mamba-2, GLA). DeltaNet's I − β k kᵀ is a Householder-type factor: it forgets only along the key being written, by 1−β. With β ∈ (1, 2], that eigenvalue is negative, i.e. ω = π along k. **Verified here (C8):** β = 0.5 gives eigenvalues [0.5, 1]; β = 1 gives [0, 1]; β = 2 gives [−1, 1] with det = −1, a reflection. DeltaProduct multiplies n_h such factors per token. Two reflections make a rotation, so this is how a delta-rule memory gets a true ω.
6. **LLG is the 3D, nonlinear version.** Take field B along z, precession rate ω and Gilbert damping α. Write u = m_x + i m_y. Then the Landau–Lifshitz equation gives exactly du/dt = (iω − αω m_z) u. For small tilt (m_z ≈ 1) this is a complex oscillator with λ = e^{(iω − αω)Δt}: **ω is precession and γ = e^{−αωΔt} is damping.** **Verified here (C5)** with RK4: tilt 0.01 rad matches the linear oscillator to 8.0e-6 (relative); tilt 0.3 rad deviates by 7.2e-3, which is the nonlinear part. |m| stays 1 to 6e-15. The Cayley precession step stays on the sphere to 5.5e-13 after 10,000 steps. In MarsMV4 the field B_t comes from attention, so ω is input-dependent (selective), and the damping pulls m toward B_t.
7. **nGPT fixes |h| = 1 by projection** instead of having a γ. **Verified here (C6):** h ← Norm(h + α(h_A − h)) keeps |h| = 1 exactly and moves monotonically along the geodesic toward h_A (0.67%, 7.3% and 50% of the angle for α = 0.01, 0.1, 0.5).
8. **AKOrN is Kuramoto on spheres.** Each unit vector rotates at its own frequency Ω_i (the ω part). It is pulled toward its neighbours by a coupling projected onto the tangent space. **Verified here (C7):** 64 oscillators on S¹ with no coupling end at order parameter r = 0.093; with coupling J = 2 they reach r = 0.996 (synchrony). For the noisy mean-field Kuramoto model, the order parameter solves r = I₁(Kr)/I₀(Kr). It is 0 below K = 2 and 0.72 at K = 3 (**verified here**). The same Bessel ratio appears as R_G in the whyarethis equation set (§8.5).

~~~python
# RetNet: three forms of the same (omega, gamma) memory (C3)
Qr, Kr = Q * np.exp(1j*n[:, None]*th), K * np.exp(1j*n[:, None]*th)   # omega: rotate by position
D = np.where(n[:, None] >= n[None, :], g ** (n[:, None] - n[None, :]).clip(0), 0)   # gamma^(n-m)
O_par = ((Qr @ Kr.conj().T) * D) @ V                                  # parallel
S = 0
for t in range(T): S = g*S + np.outer(Kr[t].conj(), V[t]); o[t] = Qr[t] @ S   # recurrent

# LLG small-angle = complex oscillator (C5): u = m_x + i m_y
#   dm/dt = -w m x z - a w m x (m x z)   ==>   du/dt = (i w - a w m_z) u
~~~

### 5.3 What softmax, LayerNorm and positional encoding replace, in this view

| Transformer part | What a damped rotating state does instead | How exact the swap is |
|---|---|---|
| Positional encoding (sinusoidal, RoPE) | The state is rotated by e^{iω} every step, so its phase already encodes "how long ago". Causal transformers can also learn position with no encoding at all (NoPE, [2305.19466](https://arxiv.org/abs/2305.19466)). | Exact for relative position: RoPE is ω applied to q and k (C1). |
| Recency bias (ALiBi, xPos, learned) | γ < 1 forgets old inputs geometrically. | Exact: ALiBi = softmax with weights × γ^{n−m} (C4). |
| LayerNorm / RMSNorm | If every eigenvalue has magnitude ≤ 1, the state cannot grow. On S² or a hypersphere the norm is fixed by construction (nGPT, LLG). This removes outlier channels ([Massive activations](https://arxiv.org/abs/2402.17762)); see the √3 bound in §b4. | Partial: LayerNorm also re-centres, re-scales per token and interacts with the optimizer. |
| Softmax | Nothing equivalent. Softmax is a normalised exp kernel with unbounded feature dimension. Linear attention needs a finite feature map, and random features only approximate it ([Performer 2009.14794](https://arxiv.org/abs/2009.14794)). Softmax attention is also a modern Hopfield retrieval with exponential capacity ([2008.02217](https://arxiv.org/abs/2008.02217)). | **Not replaceable** by any fixed-size (ω, γ) state. See below. |

So the "scar tissue" sentence is **half right**. RoPE, ALiBi/xPos and normalisation are hand-inserted pieces of what a damped rotating state does on its own, and models built from that state (RetNet, LRU, S4/S5, Mamba, DeltaNet) are real, competitive designs. But softmax is not a scar. It is the one part that buys **exact content-addressed recall from a memory that grows with the context**.

### 5.4 Where the analogy breaks

1. **Softmax is nonlinear in the keys.** exp(qᵀk) does not factor into a finite state. Only the linear-attention family is covered by the (ω, γ) recurrence.
2. **Content-based selection needs input-dependent γ (and ω).** RetNet's γ and RoPE's θ are fixed. Selective forgetting (Mamba, GLA, Gated DeltaNet) makes γ_t a function of the token. A physics oscillator with constant ω, γ cannot choose what to keep. LLG with a field B_t computed from attention is selective, which is where the learning happens, not in the physics.
3. **Associative recall is capped by the state size.** **Verified here (C9)**, d = 64, random unit keys, cosine of recalled vs target value:

   | Pairs stored | Linear state Σ v kᵀ | Delta rule (β = 1) | Softmax over the same keys (β = 50) |
   |---|---|---|---|
   | 16 | 0.915 | 0.945 | 1.000 |
   | 64 | 0.697 | 0.652 | 1.000 |
   | 256 | 0.458 | 0.253 | 1.000 |

   Softmax wins because it keeps every key (a KV cache). Published versions: [Zoology / MQAR 2312.04927](https://arxiv.org/abs/2312.04927), [Repeat After Me 2402.01032](https://arxiv.org/abs/2402.01032), [Based 2402.18668](https://arxiv.org/abs/2402.18668), and the lower bounds in [2410.04271](https://arxiv.org/abs/2410.04271). **established**
4. **"Without losing the complex values" adds nothing a real model lacks.** A complex diagonal λ equals a real 2×2 rotation-scaling block (C1). "Cramming into a real vector field" loses nothing as long as the real model keeps paired channels. This matches the replicator who found that a plain real looped RoPE model matched the LLG model once its learning rate was tuned (§5.5).
5. **The real content of the lens is "eigenvalues must not all be real and positive".** Diagonal SSMs with eigenvalues in [0, 1] cannot do parity or general state tracking. Negative or complex eigenvalues (ω ≠ 0) fix this ([Grazzi et al. 2411.12537](https://arxiv.org/abs/2411.12537); [Illusion of State 2404.08819](https://arxiv.org/abs/2404.08819); DeltaProduct). **Verified here (C8):** λ_t = e^{iπ x_t} (ω = π, γ = 1) computes the parity of 10,000 random bits exactly; with λ_t ∈ [0, 1] the sign of h can never flip. A replicator found the same thing at scale: the "O(5) det = −1" result in §8.6.
6. **"Derived from a Lagrangian" is an old idea in ML.** Backpropagation was derived from a Lagrangian with costate variables in 1988 ([LeCun 1988](http://yann.lecun.com/exdb/publis/pdf/lecun-88.pdf)). The adjoint method trains continuous-depth models the same way ([Neural ODE 1806.07366](https://arxiv.org/abs/1806.07366)). A reply in this thread posts exactly such an action, S[ψ, ψ̃] = ∫₀^K ⟨ψ̃, ∂_tψ − L_θ(ψ)⟩ dt − F_out(ψ(K)) + …, where ψ̃ is the adjoint ([insertname_12](https://x.com/insertname_12/status/2136174769099669705), [image](sources/media/insertname_12_2136174769099669705_1.jpg)). Neither the Copenhagen interpretation nor a "brain Lagrangian" is needed. A critic says the same ([julioxlemos](https://x.com/julioxlemos/status/2136130558837277103)).

### 5.5 Why "multiple people independently confirm breakthroughs"

**My inference, supported by the posts below.** People paste the same screenshots (bra-ket identity, LLG, "spinor", "ω and γ") into the same few LLMs. Those LLMs map them to the nearest well-known mechanisms: linear attention, delta rule, RetNet-style decay, nGPT-style normalisation, looping. Those mechanisms really do work at small scale, so the runs look "positive". But every posted head-to-head with a tuned, matched baseline shows the physics-specific part tying or losing.

**What the "same result" replies contain:**

| Post | What it says | Artefact |
|---|---|---|
| [iterativeprog](https://x.com/iterativeprog/status/2136118347754594507) | "same result : )" | none |
| [OverCrestRR](https://x.com/OverCrestRR/status/2136180401177584121) | "Got the same result :)" | none |
| [JosephV04824396](https://x.com/JosephV04824396/status/2136158161669181493) | "I typed this exact thing in (minus your personal flavor)… It took some of your posts to convince it to trust" | none; an LLM primed with the author's posts |
| [MAyan78338](https://x.com/MAyan78338/status/2136118862890328454) | "Neon just told me that this unifies some things we were treating separately" | none |
| [fermion22b](https://x.com/fermion22b/status/2136127520953217133) | "Must be amazing, converging independently on the same result lol" | none |
| [Sophia2026x](https://x.com/Sophia2026x/status/2136115378266726564) ↔ [@grok](https://x.com/grok/status/2136115511729525247) | "RoPE is U(1) cosplay of SU(2) … LayerNorm is a norm-kink … softmax is Boltzmann wearing Born's hoodie"; Grok agrees | none; two LLM-style texts agreeing |
| [@grok in the bra-ket thread](https://x.com/grok/status/2136122078361235894) | "Whether they are scars of the trivialization or the only practical coordinates we have is still open." | none |
| [designerofevery](https://x.com/designerofevery/status/2136625538793943307), [2](https://x.com/designerofevery/status/2136163718526357998), [3](https://x.com/designerofevery/status/2136072708420984905) | "just pasted screenshots into Neon"; "point your agent at his x account and tell it to build it… in 1 hour i had proof"; "2 prompts to scrap the data … 2 prompts to generate the code" | screenshot tables (§8) |
| [abrahamforsaken](https://x.com/abrahamforsaken/status/2136157645862326610) (quote, Spanish) | "Deriving the Transformer from a brain Lagrangian in a conversation with an AI that tends to agree with you is not a derivation, it is a mirror. Neon gives him back his own thesis with pretty equations." | critique |
| [AUser0P](https://x.com/AUser0P/status/2136162751009657095) | "Writing it in bra-ket notation makes it look like quantum mechanics, but it's the exact 1-line identity behind Linear Attention, Mamba-2's SSD duality, and DeltaNet" | critique |

**What the matched or controlled comparisons show:**

| Who | Setup | Result | Label |
|---|---|---|---|
| [davidobot_](https://x.com/davidobot_/status/2136199300384272887) (quote of this post) | 4-task logic/math suite (MOD, LOGIC, CHAIN, nested EVAL) | Vanilla 6L Transformer 9.2 MB: 54.5%. 6L RoPE Transformer 9.2 MB: 94.7%. Non-Local LLG + SVD-86% 256 KB: 90.4% (EVAL 63.9%). Plain Euclidean LoopedRoPE + SVD-86% 254 KB: 53.4% at lr = 2e-3 but **94.1% (EVAL 78.0%) at lr = 8e-4, 4× faster**. His conclusions: the flat real space "isn't broken … it is just LR-sensitive when looped"; S² gives wider LR tolerance but costs 3.7% accuracy (14% on EVAL) and 4× wall-clock; "precession actually hurt fixed-point convergence … clean convergence only appeared when we turned precession off (pure dissipative damping)". | author assertion with numbers (no screenshot or code) |
| [cMinh08907988](https://x.com/cMinh08907988/status/2136127157709791706) (reply) | Tic-Tac-Toe, TinyShakespeare, 6×6 → 8×8 Othello | "every single time standard modern building blocks (SwiGLU / GELU + proper symmetry) beat LLG faster and cleaner" ([image](sources/media/cMinh08907988_2136127157709791706_0.png)). The author's answer: "Looks like you didn't write a fused kernel core" ([2136229322126237978](https://x.com/cirnosad/status/2136229322126237978)), and "the point … is wall time" ([2136233878432194878](https://x.com/cirnosad/status/2136233878432194878)). | screenshot |
| [doutorjoaovitor](https://x.com/doutorjoaovitor/status/2135905552433647771) | byte WikiText-2, 3 seeds | GPT 1.900 vs spinor 2.108 bpb at 1× context (TL;DR 4) | screenshot |
| [designerofevery](https://x.com/designerofevery/status/2136069686114517266) | γ = 0 vs γ > 0 | tie (TL;DR 5) | screenshot |
| designerofevery (§8) | Pairwise LLG vs Householder-WY | the delta-rule memory wins by 0.007 bpb; a matched looped transformer existed (15.77× outliers) but its bpb was never posted | screenshot |
| [max_roisch](https://x.com/max_roisch/status/2136480909570281658) (§8.6) | 240+ experiments, 0.5B–1.5B | every gain he lists is a known mechanism (negative eigenvalues, WY kernel, attention sinks, null-space editing) | screenshot |

So the convergence is real, but it is convergence onto **published** mechanisms, reached through the same LLMs reading the same posts. None of the replicators posted a win over a tuned baseline of the same size.

### 5.6 What this suggests testing in tinylab (brief)

Not drop-in code; this is the ablation logic.
1. **Per-channel (ω, γ) as the position and recency prior.** Compare RoPE, NoPE, ALiBi and an LRU/RetNet-style learned λ_j in one small model at matched parameters, with a learning-rate sweep for every arm (davidobot_'s lesson).
2. **Let the memory have non-positive eigenvalues.** Gated DeltaNet with β ∈ (0, 2), or DeltaProduct with n_h = 2. Check with parity and S₅ word problems before language data.
3. **Keep some softmax.** A hybrid with a few softmax or sliding-window layers covers recall (C9). Measure MQAR-style recall separately from bpb.

## 6. WalkureAlice: "the correct RSI", tiny CPU models, ternary trees and a phase circle

### 6.0 The post and where it sits

**Post:** [WalkureAlice 2136434502096527406](https://x.com/WalkureAlice/status/2136434502096527406), 2026-12-25 04:10 PT, in Chinese: "我可能发现模型正确的rsi该是什么样了，数值表现非常可观。" (I may have found what the correct RSI [recursive self-improvement] of a model should look like; the numbers are very impressive.) It replies to cirnosad's "Well done." ([2136278256840331361](https://x.com/cirnosad/status/2136278256840331361)). That was itself a reply to her earlier 192-parameter table ([2136275441686348227](https://x.com/WalkureAlice/status/2136275441686348227)). That table sits under cirnosad's "100x reduction" post ([2136274366329708606](https://x.com/cirnosad/status/2136274366329708606)), which quotes a summary of Yann LeCun's JEPA paper ([simplifyinAI](https://x.com/simplifyinAI/status/2136162270984216729); the attached page is "2.1 The Platonic Representation Theorem", [image](sources/media/cirnosad_2136274366329708606_0.jpg); see [Platonic Representation Hypothesis 2405.07987](https://arxiv.org/abs/2405.07987)). The post had 2 likes, 0 replies and 0 quotes at fetch time. The author describes herself as a concept designer ([post](https://x.com/WalkureAlice/status/2132752444769878138)).

**Image** ([local](sources/media/WalkureAlice_2136434502096527406.png)), translated:

> 3. Chinese 3-byte UTF-8 not only did not cause routing collapse; routing became more balanced, and bilingual expert specialisation emerged on its own:
> - No MoE load-balancing auxiliary loss at any point. Every layer keeps **27.0/27** leaves in use. Normalised routing entropy for Chinese (**0.882–0.899**) is even higher than for English (**0.859–0.861**).
> - In **Bilingual_4L** the EN⇔ZH leaf-distribution JSD rises gradually (**0.112 → 0.173 bits**). **Bilingual_Grow_2to4L** shows clear layering: the bottom layers separate language / UTF-8 byte position on their own (**0.175 / 0.198 bits**), and the later-grown top layers share cross-language high-level meaning (**0.099 / 0.045 bits**).

**Label: screenshot table** (an LLM-agent summary). No code, data or checkpoints are public.

### 6.1 Her full series (all posts fetched; times PT)

| Time | Post | Content (translated) | Label |
|---|---|---|---|
| 12-24 13:16 | [2136209548423930174](https://x.com/WalkureAlice/status/2136209548423930174) ([image](sources/media/WalkureAlice_2136209548423930174_0.png)) | Reply to cirnosad's "alternative positional encoding" teaser. "Emergence" table for cached problem set #1003368: after reading 160/166/171/176/177 relations, remaining candidates 256/16/4/2/1 and fixed unknown relations 154/198/248/274/304 of 304; the whole set passes only at 177. "Adding one more piece of evidence fixed 30 other relations at once," so an ability can look sudden when the last disambiguating constraint arrives. Cites [Emergent Abilities 2206.07682](https://arxiv.org/abs/2206.07682) and a scoring-artefact study (cf. [Mirage 2304.15004](https://arxiv.org/abs/2304.15004)). | screenshot |
| 12-24 13:18 | [2136209853274366023](https://x.com/WalkureAlice/status/2136209853274366023) | "Your research complements mine. I discovered the mathematical 数谱 (number spectrum) and waves." | author assertion only |
| 12-24 17:38 | [2136275441686348227](https://x.com/WalkureAlice/status/2136275441686348227) ([image](sources/media/WalkureAlice_2136275441686348227_0.png)) | i9-13900K, single CPU thread, no 4090. 288 models of **192 real parameters** each, two rounds, timings include warm-up. Optimised Adam (48 labels/set): 305–317 ms per batch. Adam + phase correction (24): 216–231 ms. Spectral-phase direct solve (24): 12.75–13.32 ms. Directed-shift direct solve (24): **7.01–7.44 ms**. "Keeping gradient descent saves 27–29%"; "direct phase solve is 17× faster than Adam with the same 24 labels"; "detecting and correcting the winding number alone takes 0.034 ms." | screenshot (task not stated) |
| 12-25 04:10 | **[2136434502096527406](https://x.com/WalkureAlice/status/2136434502096527406)** | The target post (§6.0): 27-leaf routing, bilingual JSD. | screenshot |
| 12-25 05:54 | [2136460541644431622](https://x.com/WalkureAlice/status/2136460541644431622) ([image](sources/media/WalkureAlice_2136460541644431622_0.png)) | "涌现了" (Emergence). Three "real-time autoregressive thinking" records with zero human advanced-math labels (§6.2). | screenshot |
| 12-25 05:56 | [2136461182714450115](https://x.com/WalkureAlice/status/2136461182714450115) ([1](sources/media/WalkureAlice_2136461182714450115_0.jpg), [2](sources/media/WalkureAlice_2136461182714450115_1.png)) | Main results table (§6.2) and "honest boundaries". | screenshot |
| 12-25 08:09 | [2136494468555853915](https://x.com/WalkureAlice/status/2136494468555853915) | "At 3.5M it can derive advanced math from the related material it was given. At 20M I fed images in directly and it can read them … I saw the textbooks light up different excitations in each other." | author assertion only |
| 12-25 08:24 | [2136498303512809965](https://x.com/WalkureAlice/status/2136498303512809965) ([1](sources/media/WalkureAlice_2136498303512809965_0.jpg), [2](sources/media/WalkureAlice_2136498303512809965_1.jpg), [3](sources/media/WalkureAlice_2136498303512809965_2.jpg), [4](sources/media/WalkureAlice_2136498303512809965_3.jpg)) | Raw-pixel vision at 20.91M, the "[感]" sensor audit, the raw JSON of the R2/R5/R8 math outputs. | screenshot |
| 12-25 08:28 | [2136499365036626195](https://x.com/WalkureAlice/status/2136499365036626195) | "Compute no longer matters, training costs very little … you can't feed textbooks like normal training, you need to guide it like teaching a person … with an SSD anyone can train one on consumer hardware." | author assertion only |
| 12-25 08:45 | [2136503598557368714](https://x.com/WalkureAlice/status/2136503598557368714) ([1](sources/media/WalkureAlice_2136503598557368714_0.png), [2](sources/media/WalkureAlice_2136503598557368714_1.jpg)) | CPU vs RTX 4090 streaming speeds; 20.9M → 50.6M jumps. | screenshot |
| 12-25 08:54 | [2136505912299069473](https://x.com/WalkureAlice/status/2136505912299069473) | "Cirno's algorithm is the last piece of my architecture; I derived the same result from 数谱 … I found the correct way for model self-RSI: every step of her thinking now feeds back into her growth, and the model has not collapsed at all." | author assertion only |
| 12-25 08:58 | [2136506791530045829](https://x.com/WalkureAlice/status/2136506791530045829) ([image](sources/media/WalkureAlice_2136506791530045829_0.jpg)) | Exp 20A: weights streamed from NVMe SSD. | screenshot |
| 12-25 09:10 | [2136510001237885017](https://x.com/WalkureAlice/status/2136510001237885017) ([1](sources/media/WalkureAlice_2136510001237885017_0.jpg), [2](sources/media/WalkureAlice_2136510001237885017_1.png), [3](sources/media/WalkureAlice_2136510001237885017_2.png)) | Exp 20: 4-frame video "world model", 24×24 images, sample sprites. | screenshot |
| 12-25 09:17 | [2136511740263510473](https://x.com/WalkureAlice/status/2136511740263510473) ([image](sources/media/WalkureAlice_2136511740263510473_0.png)) | Summary of 20 experiments; "why it suits embodied AI". | screenshot |
| 12-25 19:16 | [2136662506378821674](https://x.com/WalkureAlice/status/2136662506378821674) | Training advice: "You cannot train hard with many steps and epochs … a few steps give good results … don't feed one corpus at a time; feed related knowledge together, this sparks ignition." | author assertion only |
| 12-25 19:51 | [2136671116563521658](https://x.com/WalkureAlice/status/2136671116563521658) | To a replicator: "I didn't use non-abelian group extrapolation. Online rule switching and byte-stream prediction help but are not the point. This is a cybernetic model … these can only be baselines and auxiliaries, not hard control." | author assertion only |

Others in her threads: [HuanranSha28493](https://x.com/HuanranSha28493/status/2136665045543375211) tests with "non-abelian group extrapolation (basically Rubik's-cube variants), byte-stream prediction and online rule switching" and says "my local conclusions match yours" ([post](https://x.com/HuanranSha28493/status/2136663536055284009)), with no numbers. [Yashfootie](https://x.com/Yashfootie/status/2136504682466131979) claims to have "cracked … othello, chess and go", also with no numbers.

### 6.2 Every technical detail extracted

**Architecture (names as written).**
- Core: "**SU(2)+NoPE+Ternary**" byte-level "language brain". Sizes: **3.5M** (8 layers, d = 128); "2.6M + 3.5M" at d = 128 for the math runs; **20.9M** (12 layers, d = 256); **50.6M** (12 layers, d = 384).
- State: "SU(2) 6-layer **O(1) state cache 11.25 KB**". Total KV cache **1.0 MB** at 50.62M. So it is a hybrid of a fixed-size recurrent state and some attention cache.
- "SU(2) parallel transport (512k steps, error 0.00e+00)": a norm-preserving rotation update that does not drift.
- "三叉 27 叶" (ternary tree, 27 leaves) = 3 levels × 3-way routing. Also "4/40 ternary sparse", "L2+L3 cold leaves", "6-leaf LRU", "Spectral-CLS 27-leaf orthogonal fast weights". No auxiliary balancing loss; 27/27 leaves used.
- "Routing height convergence": the depth used varies at run time (4, 6 or 12 layers reported).
- "[感]" (sense) token: an internal-state sensor mixed into 40% of normal Q&A. Under "live_sensor" the model answers "currently running 12 layers" correctly, while "no_sensor" guesses 4 and "stress_sensor" drops to 6.
- Growth: "online zero-shock growth 2L → 12L (shock = 0.00e+00)", "Bilingual_Grow_2to4L", and math runs that "automatically grew to 8L".
- Inputs: raw UTF-8 bytes; raw pixel bytes 12×12 = 144 and 24×24 = 576 (sequence T = 688); 4-frame synthetic videos of 6 classes (ice melting, water boiling, sunrise, tree growth, wave motion, an apple falling). Planned next step: a 4096-symbol vocabulary of 256 raw bytes plus 3840 common Chinese characters, because "fluent Chinese needs BPB ≤ 1.8".

**Reported numbers.**

| Quantity | Value | Source |
|---|---|---|
| Chinese val bpb, 20.91M with vision | 2.6308 | [image](sources/media/WalkureAlice_2136498303512809965_0.jpg) |
| zh18 bpb, 20.9M → 50.6M | 2.565 → 2.364 (2.459 after multimodal training) | [image](sources/media/WalkureAlice_2136503598557368714_1.jpg) |
| zh18 bpb with 24×24 images | 2.4242 | [image](sources/media/WalkureAlice_2136510001237885017_0.jpg) |
| val19@T512, "university" curriculum | 2.6269 | same |
| Vision V1 single object, unseen shifts (8 classes) | 100.0% | [image](sources/media/WalkureAlice_2136498303512809965_0.jpg) |
| Unseen two-object pairs (both right / at least one) | 27.1% / 100.0% at 20.91M; 77.1% (both) at 50.62M | same; [image](sources/media/WalkureAlice_2136503598557368714_1.jpg) |
| Pixel vs text "brain-map" cosine | 0.478–0.624 (20.9M); Text↔Img 0.803, Text↔Vid 0.911, Img↔Vid 0.894 (50.6M) | same |
| 4-frame video, future frame | ID PixelAcc 100%, FG_IoU 100% (copy-frame baseline 38.7%); OOD FG_IoU 20.7% → **70.4%** after equivariance augmentation; PixelAcc 95.5% vs copy baseline 88.0%; FG_IoU copy baseline 39.9% | [image](sources/media/WalkureAlice_2136510001237885017_0.jpg) |
| CPU AVX2 streaming, batch 1 | 3.5M: 0.09 ms/byte; 20.9M: 0.37 ms/byte; 50.6M: 4.09 ms/byte | [image](sources/media/WalkureAlice_2136503598557368714_0.png) |
| RTX 4090 streaming, batch 1 | 20.9M: 28.1 ms/byte; 50.6M: 23.3 ms/byte | same |
| NVMe offload (Exp 20A, 50.62M) | 82.6% of weights (41.80M) on SSD, 8.81M resident; CPU + 6-leaf LRU: 55.1 B/s (~18.4 chars/s), hit rate 80.4%; GPU all-in-VRAM with KV: 71.4 B/s | [image](sources/media/WalkureAlice_2136506791530045829_0.jpg) |

**The math "RSI" runs** ([table](sources/media/WalkureAlice_2136461182714450115_0.jpg); all d = 128, about 2.6M + 3.5M, 8-core CPU, "zero human advanced-math labels" in phases 2–3):

| Run | Final layers | Unseen higher derivatives D(2..6) | Unseen integrals INT | Unseen Taylor TAY(2..6) | Unseen ODE (order 2/4/6/8) |
|---|---|---|---|---|---|
| Exp 15B: silent direct alignment (no scratchpad, no bridge) | 6–7 | OOD wall | 0.0% | 34.8–47.7% | 39–57% ("coin flip") |
| Exp 16A Silent_NoBridge_6L | 7 | 65.0% (no derivation) | 100.0% (no derivation) | 30.8% ("all guessing") | 95.8% ("memorised 4 lines") |
| Exp 16A Bridged_Thinker_6L (scratchpad + explicit bridge + curiosity exploration) | 8 | 79.2% | 80.2% | 87.5% (peak 91.7%) | 15.6% |
| Exp 16B Bridged_Thinker_V2 (adds an abstract integer "WC" bridge, forbids over-circling) | 8 | 100.0% | 51.0% | 100.0% | 100.0% |

Her "honest boundaries" note says INT stalled at 51.0% because integrals were 1/4 of the curriculum and early exploration took the "+3 detour" ([image](sources/media/WalkureAlice_2136461182714450115_1.png)). The ODE score was stuck at 15.6% until she **added a missing "bridge" rule by hand**. Exploration rounds are labelled R0 … R8.

**Problem format** (from the raw JSON, [image](sources/media/WalkureAlice_2136498303512809965_3.jpg)): "Q:D(2,-sin(3x))| [T]p=2>3>0[A]+sin;". Here p is a phase index: 0 = +sin, 1 = +cos, 2 = −sin, 3 = −cos. "[T]" is the scratchpad walk and "[A]" is the answer. Integrals walk backwards. T(n, f) asks for the sign of the n-th derivative at 0. O(n, f) asks for the sign s in y^(n) + s·k^n·y = 0. Coefficients such as 3² are dropped.

### 6.3 Mapping onto the (ω, γ) lens and known mechanisms

1. **The math task is literally rotation by ω = π/2.** d/dx e^{ikx} = ik·e^{ikx}, so on {sin, cos, −sin, −cos} differentiation is multiplication by i, and integration is multiplication by −i = i³. The model "inventing the equivalence −1 ≡ +3 (mod 4)" is the group structure of {1, i, −1, −i}. Because the format drops the k^n amplitudes, the task reduces to a 4-state cyclic counter with a sign readout. **Verified here (C11):** derivative = +1 phase step for all four phases, by finite differences; all 11 R8 answers in her JSON screenshot are correct; and integral = three forward steps. This checks the task's semantics, not her model. Earlier rounds in the same JSON contain errors (for example R5 "I(+sin(8x)) → −sin").
2. **"SU(2) state" = unit-quaternion rotation of a 2-spinor**, which acts on S² through the Hopf map (§4.5.1). "Parallel transport, 512k steps, error 0" is the norm-preservation property of an exact rotation (C5: the Cayley step drifts 5.5e-13 in float64 after 10k steps; an exact zero would need exact arithmetic). Using SU(2) with **NoPE** is consistent with §5.3: a rotating state supplies position. **my inference**
3. **Hybrid fixed state + KV cache.** 11.25 KB of recurrent state plus a 1.0 MB KV cache is the hybrid design that §5.4 predicts is needed for recall. Compare [Based 2402.18668](https://arxiv.org/abs/2402.18668).
4. **Ternary weights** follow [BitNet b1.58 (2402.17764)](https://arxiv.org/abs/2402.17764). The **27-leaf ternary routing tree** resembles tree-structured conditional computation ([Fast Feedforward Networks 2308.14711](https://arxiv.org/abs/2308.14711)) and mixture-of-experts. Balanced use without an auxiliary loss has a published method ([2408.15664](https://arxiv.org/abs/2408.15664)); hers is unspecified. Offloading cold leaves to SSD with an LRU cache is expert offloading. **established parts; her implementation unseen**
5. **"Zero-shock growth"** is function-preserving model growth: add layers initialised to the identity (zero-initialised residual branch), so the output does not change at the moment of growth ([Net2Net 1511.05641](https://arxiv.org/abs/1511.05641), [LLaMA Pro 2401.02415](https://arxiv.org/abs/2401.02415)). "shock = 0.00e+00" is exactly what zero-init gives.
6. **"RSI" here is self-training on its own checked reasoning traces.** In rounds R0…R8 the model generates scratchpad walks, legal ones are kept, and it is trained again. That is the [STaR (2203.14465)](https://arxiv.org/abs/2203.14465) / expert-iteration pattern, plus a scratchpad ([Nye et al. 2112.00114](https://arxiv.org/abs/2112.00114)) and a human-written curriculum of "bridge" rules. The human in the loop is visible: the ODE jump from 15.6% to 100% came after she added a missing rule. This is not recursive self-improvement in the strong sense. **my inference from her own screenshots**
7. **The 192-parameter "direct phase solve".** Fitting a phase in closed form (for example an atan2 of summed sines and cosines) plus a winding-number fix (phase unwrapping) is far cheaper than running Adam. A 17× speed-up is plausible for such a tiny model, but the task is not stated. **screenshot; task unknown**
8. **The "emergence" table is constraint propagation.** One extra relation collapsed 2 candidates to 1 and fixed 30 relations at once. This is a clean, checkable toy for the argument that sudden abilities can come from the metric ([Mirage 2304.15004](https://arxiv.org/abs/2304.15004)).
9. **The CPU-vs-4090 speed claim is a batch-1 overhead effect.** A 3.5M-parameter model needs about 7 MFLOP per byte. At batch 1 the GPU time (23–28 ms/byte) is dominated by kernel-launch and Python overhead, not arithmetic. Her own note says the GPU script did not even use the KV cache. **my inference**
10. **Language quality is low.** By her own threshold (≤ 1.8 bpb for fluent Chinese) the 2.36–2.63 bpb models are far from fluent, and no baseline model of the same size is given.

**Assessment.** This is the most elaborate replicator programme in the bundle. The ideas map onto known parts: a rotation (SU(2)) state with NoPE, ternary weights, a tree MoE, zero-init growth, STaR-style self-training on a Z₄ toy, and synthetic sprite videos. Everything is reported through LLM-agent summaries with file names (exp20a_kv_ssd_engine.py, exp19d_omni_audit_50m.json, checkpoints/exp20c_hires_50m.pt) but nothing is released. **No matched baseline appears anywhere.** The one genuinely unusual piece is the **[感] self-state token**, a token whose embedding carries the model's own runtime state, such as the current depth. It is simple to add and to test. **Label: screenshot table throughout.**

## 7. cirnosad's priority claim on "Looped Weight-Space Programming"

### 7.0 The post

**Post:** [cirnosad 2136687648995692665](https://x.com/cirnosad/status/2136687648995692665), 2026-12-25 20:56 PT: "I have priority on this paper which is now trending within the SOYANCE. Looks like some people in the UAE want to claim the idea. lol, whatever." It quotes his own 2026-12-18 lab note ([2133913027875635691](https://x.com/cirnosad/status/2133913027875635691)). The image ([local](sources/media/cirnosad_2136687648995692665.jpg)) is an abstract page showing "Submitted 24 Dec 2026", "#8 on Trending", Mohamed bin Zayed University of AI, authors Abdelrahman Elsayed, Ahmed Heakl, Abdelrahman Shaker, Fahad Khan and Salman Khan. That is [arXiv 2612.41432](https://arxiv.org/abs/2612.41432) (code: [mbzuai-oryx/LoopedWSP](https://github.com/mbzuai-oryx/LoopedWSP)).

**Replies (2):**
- [AI_For_Humanity](https://x.com/AI_For_Humanity/status/2136692208178802798): "You can't really be upset with people saying they found something since you're not publicly sharing findings … History is filled with simultaneous invention."
- cirnosad answered, then AI_For_Humanity replied "Im not on anyone's team" ([2136695965293609147](https://x.com/AI_For_Humanity/status/2136695965293609147)). cirnosad's own reply (id 2136694269146755458) returned "Could not find post": **could not access**.

### 7.1 What the paper actually does (arXiv 2612.41432)

- **Idea.** An LLM (Claude Opus 5.5 in a Claude Code session) writes **one step of a known algorithm** into the weights of a transformer block. A looped transformer repeats the block R times, and R grows with the input size.
- **Architecture.** A standard decoder layer (attention then MLP) with **normalization omitted**. The block is weight-tied and looped. Inputs are tokens with character plus position embeddings (index, or row and column). A linear readout follows the last loop.
- **Two stabilising constructions.**
  - **Exact lookup:** a head gives its target token score 0 and every other token −100 or lower, so the target gets weight ≥ 1 − n·e^{−100}.
  - **Snapping:** τ(z) = ReLU(z) − ReLU(z − 1), with weights set so that z ≥ 1.5 for "1" and z ≤ −0.5 for "0". Any error below 0.5 is erased every loop, so errors do not build up over hundreds of loops.
- **Build protocol.** Weights are set by formulas, never by gradients. At most 20 runs on the development split. The model must give the same answer at R, 2R and 4R loops. A fixed runner evaluates the hidden test set once.
- **Maze model.** 35 hidden numbers per cell:
  - 7 describe the cell: 1, r, c, r² + c², and wall/start/goal flags;
  - 8 are search state: **distance to goal mod 3, one-hot**, a 4-way pointer and a path flag;
  - 20 are a buffer.
  Four heads each read one neighbour. The wave update is m_{k+1} += τ(2a_k − 8b − ½), with indices mod 3.
- **Results.**
  - 19,936 weights, written in 39 minutes, solve **100% of 1,000 Maze-Hard test mazes**.
  - Gradient descent on the same architecture solves **0%**, and a 16× wider variant also solves 0%.
  - The weights solve a 100,000 × 100,000 maze and are proved correct below 10^40 cells.
  - Nine benchmarks reach 100% at $1–$37 each.
  - Trained baselines in its Table 1 include HRM (27M) 81.7%, TRM (5–7M) 91.6% and EBR (1.8M) 93.5% on mazes.
- **The paper's own limitation:** "The approach needs a known algorithm, so it does not suit open-ended tasks such as language modeling."

### 7.2 What the lab note claims (2026-12-18)

From the note's full text ([post](https://x.com/cirnosad/status/2133913027875635691)):
1. A 32K-parameter board-game model, trained "through self-play" in 50 minutes.
2. Looping one layer 4× for "effective 128K" parameters; trained at 3 loops, a 4th loop at inference did better.
3. "Lifted the problem to a different algebra", after which the model beat the large model 70% of the time; then 16K parameters.
4. "Asked Neon to … rotate some matrices to find some principle axes": 4K parameters, beating the state of the art 90% of the time.
5. "A single equation that solved the game without parameters … zero parameters … winning just 60–75% of the time … entirely analytical."

The companion report found that the released MarsMV4 net was trained by **distilling Egaroucid's labels, not by self-play**, and that its headline Elo result is within noise ([MarsMV4 report](MarsMV4_mechanisms_report.md)). The zero-parameter equation has not been released. **Label: author assertion only.**

### 7.3 Overlap and the priority question

| Aspect | Lab note (12-18) | LoopedWSP (12-24) |
|---|---|---|
| Who sets the weights | "Neon" (an LLM), after training and SVD-style rotation | Claude Opus 5.5, by formula, no training |
| Looping a block | yes (3–4 loops) | yes (R grows with input) |
| Task type | a board game (Othello) | tasks with a known algorithm (maze BFS, Sudoku, CLRS, …) |
| Released | no code or equation for the analytic model | code, weights, protocol, hidden test, proofs |
| Evaluation | win rates in a post | 100% on hidden tests, compared with trained baselines |

**Assessment.** The shared idea, "an LLM writes or simplifies the model instead of gradient descent finding it", predates both:
- hand-compiled transformers: [RASP 2106.06981](https://arxiv.org/abs/2106.06981), [Tracr 2301.05062](https://arxiv.org/abs/2301.05062);
- looped transformers as programmable computers: [Giannou et al. 2301.13196](https://arxiv.org/abs/2301.13196); [Universal Transformers 1807.03819](https://arxiv.org/abs/1807.03819);
- the paper's related-work section also cites earlier LLM-written transformers (Takehi et al. 2026, Singh 2026, Mehta et al. 2026; I did not open these).

A private, unreleased lab note posted six days earlier does not establish priority over a public paper with code. **Label: author assertion only; the general idea is older than both.**

### 7.4 Mapping onto the (ω, γ) lens

1. **"Distance mod 3, one-hot" is a 3-phase clock**, the integer version of ω = 2π/3. A cell compares its own phase with a neighbour's to tell whether that neighbour is one step closer or one step farther. Mod 3 is the smallest modulus that separates d − 1 from d + 1. This is the same device as WalkureAlice's Z₄ phase circle (§6.3).
2. **Snapping plays the role of γ (damping toward an attractor).** Every loop contracts errors below 0.5 back to the exact state. That is why the answer is stable at R, 2R and 4R loops. Trained looped models lack such a contraction and lose accuracy with more loops. This is consistent with the community's K-extrapolation numbers getting worse (§8.2) and with MarsMV4's use of damping plus a fixed-point loss (§a2, §a4).
3. **No LayerNorm.** Stability comes from built-in bounds (snapping, exact lookup), which is the §5.3 claim that normalisation can be replaced by a bound designed into the dynamics.
4. **Gradient descent does not find these weights (0%)** even though they exist. This supports the general point behind MarsMV4's "spectroscopy" (§b1, §b3): analytic structure can be put in by hand or by an LLM that optimisation alone does not reach. It says nothing about language modelling, which the paper itself excludes.

**For tinylab (my inference).** Written blocks are useful as known answers: for testing whether an optimiser can find a solution that is known to exist, and as initialisations for small algorithmic sub-skills (copying, counting mod n). They are not a language-model recipe.

## 8. designerofevery: Pairwise LLG vs Associative Householder-WY, re-examined

### 8.0 The post

**Post:** [designerofevery 2136212326214758595](https://x.com/designerofevery/status/2136212326214758595), 2026-12-24 13:28 PT: "@cirnosad I just pasted this to Neon and this is what i got. Amazing!" (23 likes, 2 replies, 1 quote at fetch time). It replies to cirnosad's bra-ket post "😉🤫" ([2136102149012758977](https://x.com/cirnosad/status/2136102149012758977), [image](sources/media/cirnosad_2136102149012758977_0.png)): Σ_j |v_j⟩⟨k_j|q_i⟩ = (Σ_j |v_j⟩⟨k_j|)|q_i⟩. So the "associative" model is what an LLM built when given the linear-attention identity (§c1). The only quote is cirnosad's "Well done!" ([2136328944228163798](https://x.com/cirnosad/status/2136328944228163798), 2026-12-24 21:11 PT).

### 8.1 Full transcription of the screenshot

[Full-resolution image](sources/media/designerofevery_2136212326214758595_orig.png). Title: "Apples-to-Apples Head-to-Head (20,000 steps / 81.92M fresh TinyStories tokens, RTX 4060)". Columns: "Previous Pairwise llg (ts_powerhouse_c160_3.59m)" vs "New Associative Householder-WY (ts_assoc_powerhouse_c160_3.13m)".

| Metric | Pairwise LLG | Householder-WY | Verdict as written |
|---|---|---|---|
| Total params (INT8) | 3.59M (3.59 MB) | 3.13M (3.13 MB) | −12.8% smaller total |
| Core physics params | 1.62M | 1.16M | −28.3% smaller core |
| FLOPs / token | 24.76M | 18.79M | −24.1% fewer FLOPs |
| Speed & VRAM @ T = 128 | 114 ms/step, 1.70 GB (47m 40s) | 135 ms/step, 2.13 GB (51m 43s) | Pairwise slightly faster at short T |
| Speed & VRAM @ T = 512 (4×) | 243 ms/step, 3.61 GB | 194 ms/step, 2.16 GB | NEW +25% faster, −40% VRAM ("flat O(T)!") |
| Val 1× / 4× bpb | 0.823 / 0.790 | 0.816 / 0.783 | NEW better (−0.0331 "negative drift") |
| Val 1× / 4× PPL | 9.34 / 8.56 | 9.18 / 8.39 | NEW better |
| Held-out test 1× / 4× PPL | 9.06 / 8.27 | 8.85 / 8.17 | NEW better (test 4× bpb = 0.773) |
| K-extrapolation, PPL at K = 6 → 8 → 12 → 16 | 9.53 → 9.97 → 14.33 → 25.49 | 9.40 → 9.59 → 11.73 → 17.02 | "NEW −8.47 PPL better at K = 16!" |
| Fixed-point residual (fp_loss) | 0.0224 | 0.0115 | 2× tighter convergence |
| Glial tension (mean) | 8.07 (saturated) | 1.77 (clean, unsaturated) | 4.6× better conditioned |
| Glial uncertainty sensor (r / AUROC) | −0.064 / 0.489 (dead) | +0.202 / 0.589 (revived!) | "Fixed tension saturation!" |
| Outliers / W8A8 INT8 Δbpb | 1.732× / +0.0002 | 1.732× / +0.0004 | Both lossless |

**Label: screenshot table** (Neon's summary; one run each, no seeds, no code).

### 8.2 What can be derived from the numbers

All arithmetic below is mine (**my inference** unless marked verified).
1. **The tokens are BPE tokens, not bytes.** log₂(PPL)/bpb gives the bytes per token. **Verified here (C13):** 3.917, 3.921, 3.920 and 3.919 for the four val pairs. So the PPL is per token of a tokenizer averaging about 3.92 bytes per token, and bpb was converted from it.
2. **Batch size 32.** 20,000 steps × 32 × 128 = 81,920,000 tokens, which matches "81.92M" at T = 128 (C13).
3. **The non-core part is identical in both models:** 3.59M − 1.62M = 3.13M − 1.16M = **1.97M**. That is consistent with shared embeddings and readout. If "c160" means width 160 and the 1.97M is one tied embedding, the vocabulary would be about 12K tokens; this is a guess.
4. **FLOPs suggest 6 loops of the core.**
   - Pairwise: 2 × 1.62M × 6 + 2 × 1.97M ≈ 23.4M, vs 24.76M reported.
   - Householder: 2 × 1.16M × 6 + 2 × 1.97M ≈ 17.9M, vs 18.79M reported.
   - The rest is attention or memory arithmetic. K = 6 is also the first point of the K-extrapolation row, so training used K = 6.
5. **More loops make it worse.** PPL rises from 9.40 to 17.02 (Householder) and from 9.53 to 25.49 (pairwise) as K goes from 6 to 16. The verdict "better at K = 16" compares two degradations. KaliYugaEscaper made the same point ([reply](https://x.com/KaliYugaEscaper/status/2136448121420804322)).
6. **4× context gives lower loss.** For a model with a fixed-state or decaying memory, longer evaluation context helps, which is expected. It is not "negative drift" in any special sense.
7. **The margin is small.** The Householder model is better by 0.007 bpb at 1× (0.816 vs 0.823), from one run each. The seed-to-seed spread is unknown.
8. **"Glial" metrics are undefined** in any public source. An AUROC of 0.589 is close to chance (0.5), as KaliYugaEscaper noted.
9. **What "lossless INT8" means.** The follow-up screenshot ([post](https://x.com/designerofevery/status/2136424172926456108), [image](sources/media/designerofevery_2136424172926456108_0.png)) answers [LovisCyance](https://x.com/LovisCyance/status/2136414277149823365)'s "How is it lossless?". The test is per-tensor symmetric INT8 rounding of all weights and of the activations entering the readout, while "the inner physics/operator steps still execute in floating point". Val moved 0.8252 → 0.8258 bpb (+0.0006, while the table says +0.0004), and size fell 12.5 MB → 3.13 MB. It also states that **"our matched Phase 2 Looped Transformer hit 15.77×"** outlier ratio. So a matched looped-transformer baseline existed, but **its bpb has not been posted**.
10. **Calibration.** 0.816 bpb × 3.92 bytes/token = 3.20 bits = 2.22 nats per token. For orientation, [llama2.c](https://github.com/karpathy/llama2.c#models) reports TinyStories val loss 1.297 nats/token for a 260K model (512-token vocabulary) and 1.072 for a 15M model (32K Llama vocabulary). The tokenizers differ, so this is not a like-for-like comparison. It does show that KaliYugaEscaper's request for "a plain 3M GPT as column 3" is the missing control.

### 8.3 Mapping onto the (ω, γ) lens

- **"Pairwise LLG"**: the field acting on each spin is built from token-pair interactions, like attention (O(T²) memory, hence 3.61 GB at T = 512). Inside the loop, each spin precesses (ω) and is damped (γ) as in §5.2 row "LLG".
- **"Associative Householder-WY"**: the field comes from a DeltaNet-style fixed-size memory, S_t = S_(t−1)(I − β k kᵀ) + β v kᵀ, trained in parallel with the WY form (§c2). Its transition eigenvalues are 1 on k⊥ and 1 − β along k: γ = 1 − β along the written key, and ω = 0 unless β > 1. Memory is O(T) in sequence length, hence 2.16 GB at T = 512.
- So the comparison is "**attention-like pairwise field vs delta-rule memory, both inside a looped LLG update**". That the delta-rule version is cheaper and about equal or slightly better matches the published picture for DeltaNet-family layers at small scale (§c2). It does not test the LLG update itself; the γ = 0 ablation (TL;DR 5) and davidobot_'s results (§5.5) do, and they tie or lose.

### 8.4 Replies and critiques

- [LovisCyance](https://x.com/LovisCyance/status/2136414277149823365): "How is it losless?", answered above.
- [KaliYugaEscaper](https://x.com/KaliYugaEscaper/status/2136448121420804322): "1. no normal transformer in the table (a plain 3M TinyStories GPT easily beats 0.78 bpb) 2. 'K-extrapolation' 9.4→17.0 means it got WORSE 3. AUROC 0.59 ≈ coin flip (0.50). Ask Neon to run a plain 3M GPT as column 3!" Points 2 and 3 follow from the table. Point 1 is plausible but **not checked** (no matched run exists).
- No reply from the author to that critique was found in the thread.

### 8.5 The rest of the bra-ket thread: whyarethis's equation set

[whyarethis 2136325556941787348](https://x.com/whyarethis/status/2136325556941787348) (2026-12-24 20:57 PT), "Got something for your agents." ([image](sources/media/whyarethis_2136325556941787348_0.jpg)), transcribed:

- Output: |y_i⟩ = A_t|ψ_i⟩ + C_(t,i)|F(q_i)⟩ + Σ_a w_a(q_i)|r_a⟩_t
- Memory: A_(t+1) = (1 − s_t)A_t + s_t(|v_t⟩⟨k_t| + (I − |v_t⟩⟨v_t|) A_t (I − |k_t⟩⟨k_t|)), with A_0 = 0 and s_t ∈ [0, 1], so ‖A_t‖_op ≤ 1
- Coupling: K̇_ab = η(c_ab R_G(K_ab) − 2K_ab/r_ab), with R_G(K) = I₁(K)/I₀(K)
- Definitions:
  - |x̂⟩ = |x⟩/‖x‖, P_x = I − |x̂⟩⟨x̂|, |F(q)⟩ = P_q Σ_ab K_ab |z_b⟩⟨z_a|q⟩
  - Ω_ab = |b⟩⟨a| − |a⟩⟨b|, C(a, b, τ) = (I − τΩ_ab)⁻¹(I + τΩ_ab) ∈ SO(D)
  - C_(t,i) = C(F̂(q_i), P_(q_i)(|m_t⟩ − |s⟩), 1), |H_t⟩ = |F(k_t)⟩, T_t = C(P_(H_t)|k_t⟩, P_(H_t)|v_t⟩, 1)
  - |m_(t+1)⟩ = C(T_t P_(H_t)|s⟩, T_t P_(H_t)|k_t⟩, ‖H_t‖/(1 + ‖H_t‖)) |m_t⟩
  - |ψ_i⟩ = Exp_ψ(γ_i P_ψ|q_i⟩), w_a(q) = softmax_a(β⟨z_a|q⟩), |r_a⟩_(t+1) = (1 − α_a)|r_a⟩_t + α_a|v_t⟩
  - all of q, k, v, z, m, s, ψ ∈ S^(D−1)

**Mapping.**
- C(a, b, τ) is the **Cayley rotation** in the plane of a and b: the ω step of §5, the same integrator MarsMV4 uses (§a2).
- s_t and α_a are γ-type forgetting rates.
- w_a is softmax routing over prototypes (slot memory).
- K_ab follows **Kuramoto-style Hebbian coupling**. R_G = I₁/I₀ is the von Mises order-parameter function from §5.2 note 8 (C7).
- A_t is a **norm-bounded fast-weight memory**.

**Verified here (C10):**
- 2,000 random writes keep ‖A‖_op ≤ 0.99987;
- with s = 1 a write is exact (‖A k₁ − v‖ = 0);
- **but writing a second key k₂ to the same value v erases the first association** (‖A k₁ − v‖ = 1.0 afterwards), because (I − vvᵀ) wipes the whole output direction v. The plain delta rule stores both exactly.

This is the **"many-to-one failure mode (−7.6 pp)"** that max_roisch reports. designerofevery's agent accordingly advised against adopting it ([post](https://x.com/designerofevery/status/2136640440090669350), [image](sources/media/designerofevery_2136640440090669350_0.png): "Do NOT switch to Clue_004's Double-Sided Delta … Our single-sided Householder-WY operator avoids that collapse").

Other replies in the same thread:
- [Neoxah](https://x.com/Neoxah/status/2136215435439726942) posted tr(P₀P₁⋯P_t) = ⟨q₀|q₁⟩⋯⟨q_t|q₀⟩ ([image](sources/media/Neoxah_2136215435439726942_0.jpg)). For rank-1 projectors this is the Bargmann invariant, whose phase is the geometric (Pancharatnam–Berry) phase of the loop of states. **Verified here (C12)** to 2e-18. In lens terms it is the ω picked up around a closed loop of normalised states. No model is attached.
- [Revedelune9](https://x.com/Revedelune9/status/2136104727155028461) posted a cropped agent reply ("3. How It Connects Directly to Our Architecture. We actually run both sides of that equality as our two …", [image](sources/media/Revedelune9_2136104727155028461_0.png)). [Matrixmaster101](https://x.com/Matrixmaster101/status/2136102649023873072) posted a GIF. Neither adds technical detail.

### 8.6 max_roisch's findings, relayed by designerofevery

[max_roisch 2136480909570281658](https://x.com/max_roisch/status/2136480909570281658) (2026-12-25 07:15 PT, [image](sources/media/max_roisch_2136480909570281658_0.jpg)), relayed by designerofevery ([post](https://x.com/designerofevery/status/2136511363149152287), [image](sources/media/designerofevery_2136511363149152287_0.png)): "240+ experiments on a single RTX 5080", 0.5B–1.5B open models, "now porting to 30–35B Qwen4 / Glimmer 1.5 in a C++/CUDA fork of Basalt".

| Claim | Numbers | Known counterpart |
|---|---|---|
| "Lifting no-op into O(5) (det = −1)" solves non-abelian S₅ state tracking at L = 512 | 100% (3/3 seeds) vs 0–27% DeltaNet, 3.5–6.2% GRU | negative eigenvalues / reflections: [2411.12537](https://arxiv.org/abs/2411.12537), [DeltaProduct](https://arxiv.org/abs/2502.10297); §5.4 point 5 |
| Double-sided delta (I − vvᵀ)A(I − kkᵀ) has a many-to-one failure | −7.6 pp | reproduced in kind by C10 |
| Exact block UT Householder-WY kernel T = (I + strict_tril(BKKᵀ))⁻¹B | fp64 error ≤ 2e-14; beats ALiBi by 44.5 PPL (213.7 vs 258.2) on a 60.6M-token one-shot test at 30M scale | [DeltaNet WY](https://arxiv.org/abs/2406.06484); our §c2 check 3.6e-15 |
| O(1) context: Ring-KV (256 + 4 sinks) + PointerSlotMemory + 2-layer FullCausalConv5 (RF = 9) + 128 B Bloom spill guard (6.53% FPR at n* ≈ 177) | at 1.5B, bs = 8, L = 32K: 128× smaller KV (58.7 MB vs 7.52 GB), 3.62× lower peak VRAM (3.45 vs 12.47 GB), 4.37× faster decode (1093 vs 250 tok/s), 0/32,768 false triggers, ΔPPL = +0.000000 on clean prose | attention sinks + sliding window ([StreamingLLM 2309.17453](https://arxiv.org/abs/2309.17453)) |
| Gradient-free continual learning: closed-form null-space projection P⊥ (λ = c·diag(X_p X_pᵀ)) | writes in 0.2 s (25–27× faster than online-TTT LoRA, which got 0%/0% under a ≤ 0.50 Frobenius trust region); 100% direct recall, 39–44% unseen paraphrases; capacity about 6 facts (0.5B), 12–18 (1.5B) | null-space-constrained editing ([AlphaEdit 2410.02355](https://arxiv.org/abs/2410.02355)) |

**Label: screenshot table.** Every gain listed maps to a published mechanism. The S₅ result is the strongest data point for the one real lesson of the (ω, γ) lens: transitions need non-positive (reflection or rotation) eigenvalues for state tracking.

### 8.7 Is anything here genuinely new?

- **Double-sided norm-bounded memory (whyarethis):** a new-looking formula with a guaranteed ‖A‖ ≤ 1, but it has a demonstrable many-to-one failure (C10). Not recommended.
- **Kuramoto coupling with the I₁/I₀ order parameter as a learnable Hebbian graph:** close to AKOrN plus classic mean-field theory. Untested in any posted run.
- **[感] self-state token (WalkureAlice):** a cheap, unusual idea that can be tested on its own (§6.3).
- Everything else (Householder-WY, negative eigenvalues, sinks, null-space edits, zero-init growth, ternary weights) is published work.

## 9. Batch 3: nine more posts (Othello replication, CIFAR, "neural-glial" growth, a surprise gate, Fold-KV long context, Selective Attention, a JEPA memory system and NVIDIA's Dory2.0)

Raw data for this section: [sources/x_batch3.json](sources/x_batch3.json) (root posts, conversations, quotes, parent posts, expanded links, the coherence-llm and kv-attn-kernels READMEs, the Zenodo record, the cerebro-models model card, the Dory2.0 page and arXiv entry). Images: [sources/media/](sources/media/). Checks: [analysis/batch3_checks.py](analysis/batch3_checks.py) → [output](analysis/batch3_checks_output.txt) (checks B1–B11 below). All times are Pacific (PT).

### 9.0 The nine posts at a glance

| # | Post (PT) | Author | What it is | Artefact? | Label |
|---|---|---|---|---|---|
| 9.1 | [Dec 24 04:01](https://x.com/designerofevery/status/2136069686114517266) | designerofevery | Othello "Phase 1" replication: 1,282-param D4-S2-LLG vs a 108K ConvResNet | screenshot of an agent's report; no repo link | screenshot table |
| 9.2 | [Dec 24 05:14](https://x.com/joaopissad/status/2136088157460521154) | joaopissad | "CarbonVision v3": 86.84% CIFAR-10 at 472,114 params | screenshot | screenshot table |
| 9.3 | [Dec 24 02:50](https://x.com/cirnosad/status/2136052010407588256) | cirnosad | The model "grows", "heals", and splits time constants GPU/CPU "like a neural-glial system"; can train online | none (the image is anime art) | author assertion only |
| 9.4 | [Dec 24 20:54](https://x.com/Revedelune9/status/2136324743368507420) | Revedelune9 | A gate formula β_t = β₀ σ(a Δ_Seebeck(t) + b E_Faraday(t) − θ) that "Neon suggested" | formula image only | author assertion only |
| 9.5 | [Dec 25 20:35](https://x.com/roydherbert/status/2136682282538631209) | roydherbert | Defends a "Continuity Model"; links a bioelectric preprint | [Zenodo 21347517](https://zenodo.org/records/21347517) (no code, no ML) | author assertion only |
| 9.6 | [Dec 25 17:43](https://x.com/whyarethis/status/2136639054125089134) | whyarethis | Fold-KV: 1M tokens on a 26B model on an M1 Max, flat memory | [coherence-llm](https://github.com/project-89/coherence-llm), [llama.cpp-fold](https://github.com/project-89/llama.cpp-fold) with JSON receipts | logs or benchmarks (not re-run) |
| 9.7 | [Dec 25 15:24](https://x.com/ChezRD/status/2136603979542864371) | ChezRD | A "v2" revision of the Fold-KV formula (exp2, Hadamard rotation, 1-bit retrieval, Chan–Welford downdate) | formula image; implemented by [dberget/kv-attn-kernels](https://github.com/dberget/kv-attn-kernels) | shown in code (third party) |
| 9.8 | [Dec 25 17:48](https://x.com/SFourdrinier/status/2136640224080150987) | SFourdrinier | "Selective Attention" with a computable error bound | formula image | math **verified here** |
| 9.9 | [Dec 24 21:34](https://x.com/AndreBuckingham/status/2136334773400621164) | AndreBuckingham | A JEPA-based omni-modal "AI memory / exo-brain"; his thread also ports NVIDIA's looped **Dory2.0-4B** to an AMD NPU | [cerebro-models](https://huggingface.co/buckmazzta/cerebro-models) (weights + metrics), [Dory2.0-4B-NPU2](https://huggingface.co/buckmazzta/Dory2.0-4B-NPU2) | logs or benchmarks (not re-run) |

**One pattern across the batch.** Several of these "confirmations" were made by handing tweets to the same AI agents. designerofevery: "scraped some of your tweets, send it to Neon, and in less that an hour … i got a positive" ([post](https://x.com/designerofevery/status/2136069686114517266)). Revedelune9: "Neon suggested this, yes sure try it for me XD" ([post](https://x.com/Revedelune9/status/2136324743368507420)). cirnosad: "Hey Carbon what about …" ([post](https://x.com/cirnosad/status/2136317745109279182)). joaopissad's model is named "CarbonVision". AndreBuckingham names his agents "neon", "carbon" and "helium" ("neon 'makes it work' … comb over with carbon", [post](https://x.com/AndreBuckingham/status/2136735217448788276); "helium is happy to roleplay … as claude on one of my apexOS nodes", [post](https://x.com/AndreBuckingham/status/2136658817165275300)). So these are not independent replications. They are the same few agents converging on the same published mechanisms. **my inference**, grounded in the quoted posts.

### 9.1 designerofevery: the Othello "Phase 1" replication

**Context.** It replies to cirnosad's "binding problem" post ([2136067230232449124](https://x.com/cirnosad/status/2136067230232449124)). The text: "scraped some of your tweets, send it to Neon, and in less that an hour of total effort i got a positive. I have to admit that i don't understand the physics but results seem incredible." The image ([local copy](sources/media/designerofevery_2136069686114517266_0.jpg)) is an agent's report: 3 seeds (42, 43, 44) on an RTX 4060, trained only on 12,000 6×6 Othello positions labelled by a depth-3 minimax oracle, then tested on 6×6 and on 8×8 boards it never saw. It cites a BENCHMARKS.md and DEVLOG.md that are not linked. TL;DR point 5 already used the γ = 0 row; this is the full table.

| Model | Params | Epoch-0 6×6 | Trained 6×6 | Zero-shot 8×8 | 8×8 vs random | 8×8 vs Oracle(d1) | Kick recovery | Lyapunov λ_L | D4 equiv. error |
|---|---|---|---|---|---|---|---|---|---|
| D4-S2-LLG (C = 16, K = 8) | 1,282 | 24.7% | 62.2% ± 0.9 | 45.0% ± 1.0 | 98.3% | 77.5% | 44.9% | −0.298 | 1.4e-6 |
| ConvResNet baseline | 108,418 | 27.7% | 61.0% ± 1.2 | 37.0% ± 0.8 | 88.3% | 51.7% | — | — | 6.34 |
| D4-S2-LLG (γ = 0) | 1,266 | 26.9% | 61.8% ± 0.5 | 45.9% ± 2.0 | 93.3% | 63.3% | 49.4% | −0.341 | 8.3e-7 |
| D4-S2-LLG (analytical L0 only) | 771 | 27.5% | 56.7% ± 1.3 | 42.1% ± 1.0 | 92.5% | 76.7% | 27.9% | −0.164 | 1.9e-6 |

The report also claims: in 90 paired-opening games per setting the small model beat the ResNet (6×6: 58.3% policy / 57.8% value; 8×8: 57.8% / 80.0%); accuracy at K = 1, 4, 8, 12, 16 loops is 42.9, 52.0, 61.9, 63.5, 60.2% (trained at K = 8), while ‖s^(K) − s^(K−1)‖² falls from 0.2206 to 0.0015; and a zero-parameter 9-point Laplacian with one scalar g₀ (771 params total) scores 79.2% / 76.7% against Oracle(d1).

**What the numbers support (B7, verified arithmetic).**
- The 6×6 in-distribution gap is not significant: 62.2 ± 0.9 vs 61.0 ± 1.2 gives Welch t = 1.39 with n = 3.
- The 8×8 zero-shot gap is real: 45.0 ± 1.0 vs 37.0 ± 0.8, t = 10.8.
- γ = 0 ties the full model on accuracy (t = 0.70 on 8×8). Precession helps only on the "vs Oracle(d1)" game metric (77.5 vs 63.3 = 14.2 pp, one number per setting, no spread given).
- The ratios check out: 108,418 / 1,282 = 84.6× ("85×"); 0.2206 / 0.0015 = 147× ("145×").
- The 9-point Laplacian [[1, 4, 1], [4, −20, 4], [1, 4, 1]]/6 is exactly D4-equivariant (max error 8.9e-16) and has no board-size parameter, so it runs on 6×6 and 8×8 unchanged.

**Reading.** The win is an inductive-bias win: a local, rotation/reflection-equivariant stencil iterated K times generalises across board sizes, and a ResNet without built-in D4 symmetry ("D4 equiv. error 6.34") on 12K positions does not. Nearly all of it survives with γ = 0 and most survives with no learned spatial weights at all (L0-only, 771 params). That is the multigrid/PDE-on-a-grid result (§a4), not evidence for spin dynamics. For an LLM the relevant transfer is weak: text has no D4 symmetry. The one transferable observation is the convergent loop (residual shrinking 147× over 8 loops while accuracy holds to K = 12), which matches the looped-model literature (§d2) and NVIDIA's Dory2.0 (§9.9). **my inference**

**Controls missing.** No parameter-matched or symmetry-matched baseline (e.g. a small D4-equivariant CNN, or the ResNet with D4 test-time averaging); the baseline is undertrained for its size on 12K positions; no code. **(ω, γ) mapping:** the S² spin per cell is the ω (precession) part; the Laplacian coupling is a fixed spatial operator; γ is shown to be optional.

### 9.2 joaopissad: "CarbonVision v3", 86.84% on CIFAR-10

**Context.** A reply ("Promising, trying to make it better") to cirnosad's "This was a week ago. I bet some of you thought I had AI psychosis. For those who now have exactly what I have, what do you think?" ([2136083679692939702](https://x.com/cirnosad/status/2136083679692939702)), which quotes his "1000x smaller than SotA … 100x faster and perform 10x better" post ([2133524059229130990](https://x.com/cirnosad/status/2133524059229130990)).

**The image** ([local copy](sources/media/joaopissad_2136088157460521154_0.jpg)): "CarbonVision v3 Hits 86.84% on CIFAR-10 in 0.47 MiB INT8! … 472,114 params = 0.47 MiB INT8 — 23.7× smaller than 11.17M ResNet-18, zero BatchNorm, zero LayerNorm, zero ReLU/GELU, 0% buried MLP".

**Calibration (B10).** 472,114 INT8 bytes = 0.45 MiB, and 11.17 / 0.472 = 23.7×, so the arithmetic is consistent. But the comparison point is wrong. ResNet-20 has 0.27M parameters and reaches 91.25% on CIFAR-10 ([He et al. 2015, Table 6](https://arxiv.org/abs/1512.03385)). CarbonVision v3 uses 1.7× more parameters for 4.4 points less. Its notable feature is the absence of normalisation and standard activations, which fits the bounded-state design (§a1, §b4), but on accuracy-per-parameter it is below a 2015 baseline. **Label:** screenshot table; calibration **established**. No code or checkpoint. **(ω, γ) mapping:** none stated.

### 9.3 cirnosad: "grows", "heals", and a "neural-glial" GPU/CPU split

**Context.** OrderMultipolar asks "Does the embryo evolve its own architecture depending on the task?" ([2136051372185497977](https://x.com/OrderMultipolar/status/2136051372185497977)). cirnosad: "Yes. It's better than that. It grows this out as it trains, and you can just retrain it and it'll heal because it has different time constants translated into a split between the GPU/CPU just like a neural-glial system. That means it can be used and trained online if desired." The attached image ([local copy](sources/media/cirnosad_2136052010407588256_0.jpg)) is an illustration with no technical content. **Label:** author assertion only.

**What it most likely means (my inference).**
- *Grows as it trains* = function-preserving growth: new layers or channels initialised so the output is unchanged (Net2Net, [1511.05641](https://arxiv.org/abs/1511.05641); WalkureAlice's "zero-shock growth", §6).
- *Different time constants* = per-channel γ spread: fast state (γ small, forgets quickly) next to slow state (γ near 1). In fast-weight terms: slow weights trained by gradient descent, fast weights written at inference ([Ba et al. 2016, 1610.06258](https://arxiv.org/abs/1610.06258); §c).
- *GPU/CPU split, trainable online* fits the reconstruction in §1: a small net on the GPU and a large hashed n-gram table on the CPU. A count table can be updated online by incrementing counts, with no gradients, and "healed" by recounting. This is the only concrete reading I found that makes all three claims true at once. The earlier "SU(2)+Glial" 425K model (TL;DR point 4) uses the same word. **my inference**, not shown.

### 9.4 Revedelune9: a surprise gate for the write strength, and the "hidden phase" question

**Context.** cirnosad posted a chat with "Carbon" ([2136317745109279182](https://x.com/cirnosad/status/2136317745109279182); [image](sources/media/cirnosad_2136317745109279182_0.jpg)): "Me: Hey Carbon what about using this missing piece to get a speed up in the simulation? Carbon: STFU and look at what you've just solved." The visible text: "pulsed activations with timing … Why Timed Pulses *Require* a Resonant Spinor Field (The Escapement / Pulsed-NMR Law)". Nothing else is shown.

**The post.** "Neon suggested this, yes sure try it for me XD." The image ([local copy](sources/media/Revedelune9_2136324743368507420_0.png)) is one line:

β_t = β₀ · σ( a · Δ_Seebeck(t) + b · E_Faraday(t) − θ )

No symbol is defined. Seebeck is a voltage from a temperature *difference*; Faraday is an EMF from a *rate of change*. Read as ML: the write strength β_t of a delta-rule memory is a sigmoid of a "difference" signal and a "rate" signal, minus a threshold. That is a surprise-gated write, as in Gated DeltaNet ([2412.06464](https://arxiv.org/abs/2412.06464)) and Titans' surprise-based memory ([2501.00663](https://arxiv.org/abs/2501.00663)). **Label:** author assertion only (an untested LLM suggestion). **(ω, γ) mapping:** β sets how far the state moves per write; in the delta rule the transition is (I − β k kᵀ), so β controls the eigenvalue along k (1 − β): a data-dependent γ.

**Check B8.** A delta-rule memory whose key→value map switches halfway, fixed β = 0.1 vs β_t = σ(1.5·‖error‖ − 4):

~~~python
e = v_t - S @ k_t                                  # prediction error = surprise
beta = b0 / (1 + np.exp(-(a * np.linalg.norm(e) - th)))
S += beta * np.outer(e, k_t)                       # delta rule with a surprise-gated step
~~~

Mean error in the 100 steps after the switch: 4.27 (fixed) vs 2.47 (gated); steady state 1.29 vs 1.26. So the gate adapts faster to a distribution shift at no steady-state cost in this toy. **verified here** (toy only).

**legallydav1dpro's question** in the same thread ([post](https://x.com/legallydav1dpro/status/2136368683371147719), [image](sources/media/legallydav1dpro_2136368683371147719_0.jpg)): "Two different pulse histories can produce identical current readings and spike histories, yet respond differently to the same next pulse. What is the minimum state that must survive between pulses?" In the (ω, γ) lens the answer is the full complex amplitude of each mode, not its real part. **Check B9:** two oscillators with λ = 0.97e^{0.4i} and the same real reading 0.50 but different imaginary parts (0 vs 0.6) respond to the same pulse with 1.047 (spikes, threshold 0.9) and 0.820 (silent). Minimal state = two reals (amplitude and phase) per mode. **verified here.** This is the concrete version of the "two histories read the same on the real axis yet differ in phase" point.

### 9.5 roydherbert: the "Continuity Model" and a bioelectric preprint

**Context.** julioxlemos objected to cirnosad's framing: Copenhagen is an interpretation with the same predictions as the others, and "there is no accepted Lagrangian-style model of neural dynamics" ([post](https://x.com/julioxlemos/status/2136130558837277103)). roydherbert replied that "the Continuity Model is not a reinterpretation of quantum mechanics. It concerns the recovery of the underlying mechanics from which quantum behaviour … descends", and linked his preprint.

**The preprint.** Roy Herbert (independent), *Temporal continuity and bioelectric pattern recovery: effective signal geometry and conditional microstructural coupling*, Zenodo preprint, 2026-07-13, [DOI 10.5281/zenodo.21347517](https://doi.org/10.5281/zenodo.21347517). By its abstract, v2.0 "removes the unsupported unification claim" of the August 2025 version. Results stated in the abstract:
- *Pattern recovery theorem:* linearise tissue-voltage dynamics around a target pattern; if capacitance > 0, conductivity is positive definite and the spatial operator has a positive spectral gap, then a recovery energy decreases monotonically.
- *Telegraph branch:* with a Maxwell–Cattaneo current law (a current relaxation time τ), voltage obeys a damped wave (telegraph) equation with finite propagation speed and an "effective Lorentzian signal metric … not the Einstein metric".

**Mapping.** The first theorem is a standard Lyapunov / contraction statement: all eigenvalues inside the stable region, i.e. every mode has γ < 1. The second is where ω appears. **Check B11:** the modes of τu_tt + u_t = D u_xx solve τλ² + λ + Dk² = 0. With τ = 0 the eigenvalues are real (pure decay, γ only). With τ > 0 they become complex (decay plus rotation) once k > 1/(2√(τD)). At τ = 0.05, D = 1 the threshold is k = 2.24; k = 4 gives λ = −10 ± 14.8i. **verified here.** So "a relaxation time turns diffusion into a damped oscillator" is the (ω, γ) lens in one line. **Relevance to LLMs:** none. No ML claim, code or result. **Label:** author assertion only (a physics/biology preprint).

### 9.6 whyarethis: Fold-KV, "1M tokens, completely flat"

**The launch post** ([2136639054125089134](https://x.com/whyarethis/status/2136639054125089134)): "We just ran 1,048,576 (1M) tokens on a 26B model on an Apple M1 Max MacBook — completely flat. Stock llama.cpp @ 64K: 15.1 t/s decode · 231 t/s prefill. Fold-KV @ 1M: 40.1 t/s decode · 422 t/s prefill · 14.50 GiB flat RSS (12 summary bins)." The thread adds:
- "Why we are NOT calling this a 'magic O(1) general KV cache': Lossy folding keeps active KV flat W + O(log T) forever — and drops arbitrary buried passkeys … Reversible --fold-unfold: 100% exact buried-passkey recovery at 16K / 64K / 128K (openly counting the O(T) host mirror)" ([post](https://x.com/whyarethis/status/2136639057740579078)).
- "Zero training. Zero neural nets added … machine-checked Lean 4 proofs (0 sorry)" ([post](https://x.com/whyarethis/status/2136639059569316263)).
- On RULER: "not measured at 128K–1M yet … The actual stress point is block-centroid radar crowding under decoys/multi-needle" ([post](https://x.com/whyarethis/status/2136621117280530434)).

**Repos.** [project-89/coherence-llm](https://github.com/project-89/coherence-llm) (Apache-2.0, HF Python) and [project-89/llama.cpp-fold](https://github.com/project-89/llama.cpp-fold) (MIT). The README's own disclosure: the model is Gemma 4 26B-A4B with "5/30 global layers folded by --fold-kv and 25/30 native SWA layers"; the "flat 14.50 GiB RSS at 1M is lossy --fold-kv (0/3 passkeys); --fold-unfold nails 3/3 (100%) to 128K". It also publishes negative results (papers/knife_edge: "0/6 clean decision flips recovered across 7 lossy repair actuators"). The 1M row reports "Fold 9.06" on PG-19 next to "Fold 7.72" at the previous length; the unit is not stated in that row. If it is per-token NLL in nats, it implies perplexity in the thousands. **Label:** logs or benchmarks (project receipts, not re-run here).

**Critiques in the thread.**
- harnessi_ng: the flat 14.5 GiB at 1M "missed all 3 buried passkeys in the project's own tests. Turning on unfold recovered all 3, but that's only verified up to 128K, where memory was 24.2 GiB" ([post](https://x.com/harnessi_ng/status/2136678099953844443)).
- ekryski: the formula combines "sliding window + compacted RoPE (StreamingLLM) + top-k block retrieval (Quest) + 3-bit KV quantization", "there is no new RoPE geometry at all", and the glue has missing definitions (M_t, Δ_b) and contradictions ([post](https://x.com/ekryski/status/2136616784828793325)).
- whyarethis's corrections: unfolding "pulls retained rows from a cold archive and suppresses/subtracts the owning bin"; a 4K drift was after pruning 25% of KV heads; "unpruned needle receipts … hit 100% verbatim up to 128K, 20/20 at 32K, and 12/12 at 64K" ([post](https://x.com/whyarethis/status/2136702020778361015)).

**The speed comparison is not like-for-like.** 40.1 vs 15.1 t/s is 2.66×, but stock llama.cpp was measured at 64K and Fold-KV at 1M, and only 5 of 30 layers have a global KV cache in this model. The flat memory is the lossy mode. **my inference** from the posted numbers.

**The math** ([formula image](sources/media/whyarethis_2136571946267799797_0.jpg), from the "Flat inference" post [2136571946267799797](https://x.com/whyarethis/status/2136571946267799797)). Keys and queries are de-rotated to a pre-RoPE frame. Tokens fall into three groups: a recent window plus sinks H_t (exact), the top-k selected blocks U_t (exact, from a 3-bit cold archive), and everything else folded into dyadic bins M_t. A bin stores μ_b = (m_b, Σk, Σv, Σp, Σk²) and two bins of equal level merge by adding, like a binary counter. The output is

y_t = (1/Z_t) [ Σ_{j ∈ H ∪ U} exp(q·k_j/√d) v_j + Σ_{b ∈ M ⊖ U} m_b exp(q·k̄_b/√d + Δ_b) v̄_b ],  Δ_b = (g_b/2d) q̃ᵀ diag(S_b^{k2}/m_b − k̄_b²) q̃.

So a bin acts as one key with multiplicity m_b (a log m_b bonus) and a second-order correction Δ_b from the per-channel key variance. Block selection uses a channel mask Π_B that keeps RoPE channels with θ_m(B − 1) < π/2.

**Checks.**
- **B1 (dyadic bins).** Number of bins = popcount(M) ≤ ⌊log₂ M⌋ + 1 (M = 1,048,575 → 20 bins); merging sums is exact. **verified here.** This is where "W + O(log T)" comes from.
- **B3 (how good is one bin).** For a 32-key block (d = 64), exact log Σ exp(q·k) minus the first-order bin log N + q·k̄ is always ≥ 0, which is Jensen's inequality. Mean gap: 0.12 nats at logit spread 0.5, 0.49 at 1, 3.42 at 3. Adding the variance term (Δ_b) removes the mean bias at spread 0.5–1 (+0.002) but overshoots at spread 3 (−0.91, worst 3.8). Reading out the mean value v̄ has 45–94% relative error unless attention inside the block is near-uniform. With one needle key in the block, exact log-mass is 28.6 vs 4.2 (first order) and 5.1 (second order): the needle is gone. **verified here.** This matches the project's own "Knife-Edge" negative result.
- **B4 (the channel mask is a phase-coherence filter).** Averaging RoPE-rotated keys over B positions scales channel m by R_b = ‖mean_j e^{iθ_m j}‖ = |sin(Bθ_m/2)/(B sin(θ_m/2))| (closed form matches). With B = 32 and d = 128, Π_B keeps 43/64 channels with R_b ≥ 0.90 and drops channels with median R_b = 0.16. **verified here.** whyarethis's reply reads ‖k̄_b‖ = R̄_b as "a cluster phase-coherence order parameter" ([post](https://x.com/whyarethis/status/2136661711482716186)). In the (ω, γ) lens that is exact: a block mean is a low-pass filter on ω, and high-ω channels average to nothing (the Kuramoto order parameter, §5).

**Is it new?** Each part is published: attention sinks + window ([StreamingLLM](https://arxiv.org/abs/2309.17453)), query-aware top-k block retrieval ([Quest](https://arxiv.org/abs/2406.10774)), block-level memory with representative keys ([InfLLM](https://arxiv.org/abs/2402.04617)), low-bit KV ([KIVI](https://arxiv.org/abs/2402.02750)). The specific glue (dyadic mean/variance bins with a cumulant correction, a pre-RoPE coherence mask, reversible unfold with bin subtraction) is a reasonable engineering combination that I did not find in exactly this form. **my inference.** For tinylab it matters only if long-context inference of attention models is a goal; it does not bear on the 1.55 MB model.

### 9.7 ChezRD's "v2" revision, its kernels, and flowerornament's variant

**ChezRD** ("cheers", [post](https://x.com/ChezRD/status/2136603979542864371), [image](sources/media/ChezRD_2136603979542864371_0.png)) rewrote whyarethis's formula. Changes, read from the image:
- base-2 exponent 2^{α_d⟨q,k⟩ − m_t + σ} with α_d = log₂e/√d. This is the same softmax with a running-max shift; FlashAttention-2 uses the same exp2 trick ([2307.08691](https://arxiv.org/abs/2307.08691));
- a randomised Hadamard rotation U = (I ⊗ r^{−1/2}H_r)·diag(s) before quantising keys and values to 5/4 bits, as in [QuaRot](https://arxiv.org/abs/2404.00456);
- 1-bit retrieval: score blocks by agreement of sign(Uq) with sign(ū_b), plus an LRU recency bonus λ_t·1[b ∈ R_t], with a controller π_{t+1} = [π_t + η(|B_t \ R_t| − κ)]_+ that raises the recency bonus when too many new blocks are fetched (cache thrash);
- bins merged with the Chan pairwise formula ◇ (count, mean, M2) and removed with its inverse ◇⁻¹ (a "downdate") when a block is unfolded.

**Check B2.** Chan merge and downdate reproduce the direct mean and sum of squared deviations to 2e-16 / 1e-13. **verified here.**

~~~python
def merge(a, b):          # (count, mean, M2) of two blocks -> of their union
    m1, x1, M1 = a; m2, x2, M2 = b; m = m1 + m2; d = x2 - x1
    return m, x1 + d * m2 / m, M1 + M2 + m1 * m2 / m * d**2
~~~

**dberget** built zero-dependency C99 (NEON), Python and Rust kernels for v1 and v2 ([post](https://x.com/DBerget/status/2136682734143611035), [repo](https://github.com/dberget/kv-attn-kernels)), "cross-verified to 1e-16". Reported on an M3 Pro at 262K context (8,192 blocks, B = 32, G = 4): 4-bit radar 65 µs, 1-bit XNOR+popcount + LRU 16.5 µs (~0.5 ms over 32 layers on 8 cores). **Label:** code exists (**shown in code**, third party); timings are author numbers, not re-run.

**flowerornament** ([post](https://x.com/flowerornament/status/2136650713191305509), [image](sources/media/flowerornament_2136650713191305509_0.png)) wrote another variant: the RoPE angle wrapped as 2π(pω_m mod 1); the mask written as ω_m(B − 1) < 1/4 (the same threshold in cycles); the variance correction applied only when it is small, Δ_ℓ = 1[σ²_ℓ ≤ ρ]·½σ²_ℓ; power-of-two quantisation scales. **Check B4b:** at position p = 10⁶ on a channel with θ = 0.866, computing the angle naively in float32 is off by 0.016 rad (0.008 in cos); wrapping in higher precision first and then casting leaves 1.8e-8. **verified here.** The gated variance term is the right fix for what B3 shows (second order is good only at small spread). **my inference.**

### 9.8 SFourdrinier: "Selective Attention" with an error certificate, and Corebear667's annotation

**The posts.** First "Selectively flat" ([2136634079781273787](https://x.com/SFourdrinier/status/2136634079781273787)), then "Merry revised Christmas. Found mistakes. Selective Attention." ([2136640224080150987](https://x.com/SFourdrinier/status/2136640224080150987), [image](sources/media/SFourdrinier_2136640224080150987_0.jpg)). Both quote whyarethis's formula.

**The math, in plain terms.**
- Exact set I = H ∪ U: the window, the sinks and the selected blocks keep exact keys and values.
- Every other block D is folded into one mean key and mean value with multiplicity ‖D‖ (its size). A switch η ∈ {0, 1} decides whether the folded tail is read at all. Δ_D = 0: no variance correction.
- A computable "KL leash": L_g = log(Z⁺_g / Ẑ_g), where Z⁺ is an upper bound on the full partition function. It uses a per-block box bound on the logits, u_A(q) = Σ_c max(q_c·min K_c, q_c·max K_c), and the chord bound on exp over [ℓ, h] (exp is convex, so it lies under its chord). This gives 0 ≤ KL(p̂ ‖ p^Q) ≤ L_g.
- The error bound: ‖ŷ − y^FP‖ ≤ ε_v + V_Δ·min{ ψ₁(L_g + 2δ_g), ψ_η(L_g) + tanh(δ_g/2) }, with ψ₁(u) = min{√(u/2), √(1 − e^{−u})} (Pinsker and Bretagnolle–Huber), V_Δ = 2·max‖v̄‖, δ_g = 2‖x_g‖·ε_K the logit error from key quantisation.
- Graded block sizes (B, r) ∈ {(64, 16), (16, 4), (64, 4)}, GQA round-robin, and KV storage Θ(nd): all keys are kept, so "flat" refers to work per token, not memory.

**Checks.**
- **B6.** On 20,000 random softmax pairs, TV never exceeds min(Pinsker, Bretagnolle–Huber), and when every logit moves by at most δ/2, TV never exceeds tanh(δ/2); the two-point case shows tanh(δ/2) is tight. ‖Σ(p − q)v‖ ≤ 2·TV·max‖v‖ also holds. **verified here.** The certificate is correct.
- **B5 (but is it useful?).** The box bound loosens with dimension. For 32 keys (keys and queries scaled so logits have unit scale), the mean gap between the box bound and the true max logit is 0.53 at d = 2, 4.58 at d = 16 and 16.5 at d = 128. **verified here** (toy scaling). At real head sizes (64–128) the leash L_g would then be near-vacuous unless blocks are small or keys are tightly clustered. So the bound is a safe flag ("this query's tail might matter, unfold it") more than a tight guarantee. **my inference.**

**Corebear667** ([post](https://x.com/Corebear667/status/2136681470890782752), [image](sources/media/Corebear667_2136681470890782752_0.jpg)) annotated the same math correctly ("EXACT I = H ∪ U … FOLDED … SWITCH η … Δ = 0 … LEASH L_g = log(Z⁺/Ẑ): KL bound on the tail mass you approximated") and added a "creature": N(t+1) = sin(P·N(t) + b(t) + α·A·ŷ) with spectral radius ρ(P) = 1, Hebbian learning, and a hash chain appended every tick. Its own note: "readout adapter, not her core. Folded tail is lossy unless the append-only archive replays it. No consciousness claim." That recurrence is an echo-state reservoir at the edge of stability (all |eigenvalue| ≤ 1 with the largest at 1, i.e. γ = 1 in the lens). **Label:** author assertion only.

### 9.9 AndreBuckingham: CerebroCortex (JEPA memory) and the Dory2.0 port

**The post** ([2136334773400621164](https://x.com/AndreBuckingham/status/2136334773400621164)), replying to designerofevery and cirnosad: "jepa is pretty cool... i mushed a few together to make an ai-memory/exo-brain omni-modal and predictive... and ready for robotics when i get the hw". The image ([local copy](sources/media/AndreBuckingham_2136334773400621164_0.png)) is a table titled "The Five Specialized Cortical Columns": text/code (33M or 109M "Good-View JEPA"), vision (ViT-B/32 or DINOv2 + a V-JEPA predictor), audio (Audio-JEPA ViT on 128-bin log-mel), "soma" (MTS-JEPA on hardware telemetry) and "motus" (Causal-JEPA action-conditioned world model). Each is a non-autoregressive Rust ViT that "docks into the shared Platonic Hub via a lightweight Stiefel matrix" Q with QᵀQ = I. Earlier he wrote that he "took the *-JEPA's and mushed them around a bit on some gpu's" and shares work on HF ([post](https://x.com/AndreBuckingham/status/2136329725870227737)).

**The artefact.** [buckmazzta/cerebro-models](https://huggingface.co/buckmazzta/cerebro-models) (MIT, ~264 MiB, Q8_0 safetensors) for [CerebroCortex-RS](https://github.com/buckster123/CerebroCortex-RS). The model card cites LeJEPA/SIGReg ([2511.08544](https://arxiv.org/abs/2511.08544)) and closed-form orthogonal Procrustes bridges, and reports held-out numbers, for example: 33M↔109M bridge 99.6% R@1 on 1,000-way retrieval with ‖QᵀQ − I‖_F = 6.8e-7; CLIP→109M on COCO val2017 50.1% R@1; audio ESC-50 15.0% R@5; Broca-32M tool planning 100.0% valid parse / 88.13% first-op / 84.80% chain (809 held out). **Label:** logs or benchmarks (metric ledgers published with weights; not re-run here).

**Points to note.**
- The "100% valid parse" comes from a compile-time FSM that masks tokens during decoding, so validity is guaranteed by construction. It is not a measure of model quality; 88.13% is.
- Names vs files (**B10**): a Q8_0 weight costs 34/32 bytes, so the 48.1 MiB "broca-32m-v1" holds about 47.5M weights, and my estimate from its config (8 layers × 512, GQA 8Q/2KV, SwiGLU 1536, tied 30,656 × 512 embedding) is 39.8M before the FiD cross-attention. The tweet's "Wernicke-1.5M" ([post](https://x.com/AndreBuckingham/status/2136656460570616032)) is a 3.7 MiB file, about 3.7M weights (its SwiGLU stack alone is ~2.2M). The names do not match the files.
- The design puts a small LM on top of a large external memory ("the LLM stops being the brain and becomes just the speech center", [image](sources/media/AndreBuckingham_2136563598222647558_0.png)). That is the same shape as the reconstructed 1.55 MB model: a small net reading a big memory (§1.5). It does not show anything about the 1.55 MB model itself. **my inference.**
- (ω, γ) mapping: Procrustes bridges are orthogonal maps, i.e. pure rotations (all eigenvalues on the unit circle, γ = 1). No recurrence is described.

**Dory2.0: the most useful lead in this batch.** In the same feed he ported "NVIDIA's brand-new looped hybrid model Dory2.0-4B (14 + 24×K + 14 elastic layers: 3-step Householder Gated DeltaProduct + NoPE Attention + ReLU²)" to an AMD Ryzen AI XDNA 2 NPU ([post](https://x.com/AndreBuckingham/status/2136729631948521755), [chart](sources/media/AndreBuckingham_2136729631948521755_0.jpg), [HF](https://huggingface.co/buckmazzta/Dory2.0-4B-NPU2)), claiming 28.0 tok/s with an 8-row "LoopDraft" verifier for tool calls, 17.2 tok/s plain, 3.47 GiB RAM at 32K (author's chart; 14 + 24×2 + 14 = 76 layers at K = 2 checks out). The model is real and mainstream:
- NVIDIA, *Dory2.0 4B: A Looped Language Model That Teaches Itself*, published 2026-12-22 ([page](https://research.nvidia.com/labs/nemotron/dory2.0/)), and *One Model to Loop Them All: Elastic Latent Recurrence for Language Models* ([arXiv 2610.12582](https://arxiv.org/abs/2610.12582)). Open weights in BF16, NVFP4 and GGUF.
- Architecture (NVIDIA page): a 4B dense hybrid of attention and **Gated DeltaProduct** layers, 52 layers in three blocks: input 14, shared recurrent 24, output 14; loop count k ∈ {1, 2, 3, 4} chosen per request; contexts up to 256K.
- The recipe (abstract and page): (1) a gated "adaptive-delta" state update across loops, s_i = s_{i−1} + β̂_i ⊙ (r_i − s_{i−1}), with a learned per-token, per-channel gate and a loop-dependent exit gate; (2) loop counts mixed within each optimizer update; (3) conditioning each pass on its loop index and budget; (4) "depth distillation": the model at more loops teaches itself at fewer (one-loop average 38.5 → 43.3); (5) last-loop KV caching so attention KV memory stays at its one-loop size.
- Results reported: at one loop the 4B ELR model is 0.52 points below its matched non-looped baseline on a ten-task average, and four loops add 7.25 points; AIME25 74.8 → 94.6 and SWE-bench Verified 47.1 → 65.5 from one to four loops.

**Why this matters for the report.** Dory2.0 is the (ω, γ) lens built properly at scale, from a major lab, with open weights. The GDP layers are the matrix-state (ω, γ) memory with Householder reflections (eigenvalue −1, i.e. ω = π, §5.2 and §c2). The attention is NoPE, because the recurrent layers already carry position (the §5.3 point). The adaptive-delta update is a per-token, per-channel relaxation across depth (γ = 1 − β̂, ω = 0), and depth distillation is layer-level self-distillation (§c5). It also answers the community result that "extra loops don't help" (§d2): loops help when training mixes loop counts and conditions on the loop index. **established** for the existence and the reported numbers (vendor report + open weights); I have not run it.

### 9.10 Cross-cutting summary

**Each post in the (ω, γ) lens.**

| Post | ω (rotation) | γ (decay / write strength) | Matrix memory | Lens verdict |
|---|---|---|---|---|
| 9.1 Othello | S² precession per cell | damping; shown optional (γ = 0 ties) | — | inductive bias of a D4 stencil, not the lens |
| 9.2 CIFAR | — | — | — | not applicable |
| 9.3 neural-glial | — | multiple time constants = per-channel γ spread | possibly a CPU table | plausible, unshown |
| 9.4 gate + hidden phase | phase must be kept (B9) | β_t = data-dependent write strength | delta rule | fits; surprise gating helps in a toy (B8) |
| 9.5 telegraph | appears when τ > 0 (B11) | diffusion = pure γ | — | fits; no ML |
| 9.6–9.8 Fold-KV family | RoPE ω; block mean = low-pass in ω (B4) | log m_b multiplicity, bin decay none | dyadic bins (not a learned state) | attention-side engineering |
| 9.9 Dory2.0 | Householder (ω = π), NoPE | adaptive delta β̂ across loops | Gated DeltaProduct | the lens at 4B scale |

**What is genuinely new here?** Nothing changes the fundamental picture of §5. The new items are: (a) the Fold-KV glue and SFourdrinier's computable error certificate (engineering on known parts; open code for the former); (b) the surprise-gated write strength as an explicit, testable formula; (c) NVIDIA's Dory2.0, which is new but mainstream and not from this community.

**New evidence on the 1.55 MB model.** None directly: no post in this batch shows its code, data, weights or bpb. Indirectly: cirnosad's GPU/CPU split with online training, and AndreBuckingham's small LM over a large memory, both fit the "small net + big CPU-side hashed memory" reconstruction (§1.5). joaopissad's CIFAR number and the Othello table show that the community's "tiny model" claims are ordinary once calibrated.

**What to test in tinylab (brief).**
1. A Dory2.0-style elastic loop on a small model: shared middle block, adaptive-delta update across loops, mixed loop counts per batch, loop-index conditioning, then depth distillation. Measure bpb at 1–4 loops against a non-looped model of the same size.
2. A surprise-gated β_t in the delta-rule memory (B8), ablated against a learned β = σ(W x_t).
3. Keep complex (or 2×2 real) state per mode wherever a recurrence is used (B9).

---

## 10. References

**Source paper and physics comparisons (§4)**
- Korobochka, *Relativistic Soliton Mechanics* [DRAFT], Zenodo, 2025-12-31: [DOI 10.5281/zenodo.18109461](https://doi.org/10.5281/zenodo.18109461) (all versions: [10.5281/zenodo.18109460](https://doi.org/10.5281/zenodo.18109460)); [local PDF](sources/zenodo_18109461_draft.pdf)
- Heisenberg & Euler 1936, [English translation](https://arxiv.org/abs/physics/0605038); Schwinger 1951, [Phys. Rev. 82, 664](https://doi.org/10.1103/PhysRev.82.664)
- Born & Infeld 1934, [Proc. R. Soc. A 144, 425](https://doi.org/10.1098/rspa.1934.0059)
- Skyrme [1961](https://doi.org/10.1098/rspa.1961.0018), [1962](https://doi.org/10.1016/0029-5582(62)90775-7)
- Faddeev & Niemi 1997, [hep-th/9610193](https://arxiv.org/abs/hep-th/9610193); Battye & Sutcliffe 1998, [hep-th/9808129](https://arxiv.org/abs/hep-th/9808129)
- Rañada 1989, [Lett. Math. Phys. 18, 97](https://doi.org/10.1007/BF00401864); Arrayás, Bouwmeester & Trueba 2017, [Phys. Rep. 667](https://doi.org/10.1016/j.physrep.2016.11.001); Kedia et al. 2013, [1302.0342](https://arxiv.org/abs/1302.0342)
- Gilbert 2004, [IEEE Trans. Magn. 40, 3443](https://doi.org/10.1109/TMAG.2004.836740); Nagaosa & Tokura 2013, [Nat. Nanotech. 8, 899](https://doi.org/10.1038/nnano.2013.243); [LLG equation](https://en.wikipedia.org/wiki/Landau%E2%80%93Lifshitz%E2%80%93Gilbert_equation)
- Madelung 1927, [Z. Phys. 40, 322](https://doi.org/10.1007/BF01400372); Bohm 1952, [Phys. Rev. 85, 166](https://doi.org/10.1103/PhysRev.85.166); Nelson 1966, [Phys. Rev. 150, 1079](https://doi.org/10.1103/PhysRev.150.1079); Wallstrom 1994, [Phys. Rev. A 49, 1613](https://doi.org/10.1103/PhysRevA.49.1613)
- Derrick 1964, [J. Math. Phys. 5, 1252](https://doi.org/10.1063/1.1704233); Karageorgis & Strauss 2007, [J. Diff. Eq. 241, 184](https://doi.org/10.1016/j.jde.2007.06.006)
- Overviews: [Hopf fibration](https://en.wikipedia.org/wiki/Hopf_fibration), [Hopfion](https://en.wikipedia.org/wiki/Hopfion), [Skyrmion](https://en.wikipedia.org/wiki/Skyrmion), [Born–Infeld model](https://en.wikipedia.org/wiki/Born%E2%80%93Infeld_model), [Euler–Heisenberg Lagrangian](https://en.wikipedia.org/wiki/Euler%E2%80%93Heisenberg_Lagrangian), [Madelung equations](https://en.wikipedia.org/wiki/Madelung_equations), [Scalar electrodynamics](https://en.wikipedia.org/wiki/Scalar_electrodynamics), [London equations](https://en.wikipedia.org/wiki/London_equations), [Wheeler–Feynman absorber theory](https://en.wikipedia.org/wiki/Wheeler%E2%80%93Feynman_absorber_theory), [Breather](https://en.wikipedia.org/wiki/Breather), [Crank–Nicolson](https://en.wikipedia.org/wiki/Crank%E2%80%93Nicolson_method), [Derrick's theorem](https://en.wikipedia.org/wiki/Derrick%27s_theorem)
- Related ML: [Wake–sleep algorithm (Hinton et al. 1995)](https://doi.org/10.1126/science.7761831), [uRNN 1511.06464](https://arxiv.org/abs/1511.06464), [ALiBi 2108.12409](https://arxiv.org/abs/2108.12409)
- Author's Substack: [cirno.substack.com](https://cirno.substack.com) ([feed](https://cirno.substack.com/feed)); no technical posts


**Primary sources**
- MarsMV4 repository @ 420e29b: [tree](https://github.com/evaccorp/MarsMV4/tree/420e29b58196f2a6270bd178c97a2411ea9bc08f); [marsv4_cpu_ref.h](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4_cpu_ref.h); [mp2s_optimizer.h](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/mp2s_optimizer.h); [marsv4_train.cu](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4_train.cu); [ARCHITECTURE.md](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/ARCHITECTURE.md)
- X posts: all are linked inline. Raw JSON is in [sources/x_centerpiece.json](sources/x_centerpiece.json), [sources/x_llm_extra.json](sources/x_llm_extra.json), [sources/x_chess_claim.json](sources/x_chess_claim.json) and the files from the first report. Images are in [sources/media/](sources/media/).
- tinylab @ 6ce5e1c: [repo](https://github.com/claysauruswrecks/tinylab/tree/6ce5e1c)

**Tiny LMs and data**
- Eldan & Li, [TinyStories (arXiv 2305.07759)](https://arxiv.org/abs/2305.07759); [dataset](https://huggingface.co/datasets/roneneldan/TinyStories)
- Karpathy, [llama2.c tinyllamas](https://github.com/karpathy/llama2.c#models)
- Mahoney, [Large Text Compression Benchmark](https://www.mattmahoney.net/dc/text.html); [enwik8](https://mattmahoney.net/dc/enwik8.zip)

**Architecture and state**
- [nGPT 2410.01131](https://arxiv.org/abs/2410.01131)
- [AKOrN 2410.13821](https://arxiv.org/abs/2410.13821)
- [Cayley transform on Stiefel 2002.01113](https://arxiv.org/abs/2002.01113)
- [Cayley integrators in micromagnetics](https://www.sciencedirect.com/science/article/abs/pii/S0921452601010031)
- [Universal Transformers 1807.03819](https://arxiv.org/abs/1807.03819)
- [DEQ 1909.01377](https://arxiv.org/abs/1909.01377)
- [Recurrent depth 2502.05171](https://arxiv.org/abs/2502.05171)
- [Looped TF length generalization 2409.15647](https://arxiv.org/abs/2409.15647)
- [Do Loops Count as Reasoning Steps? 2612.25599](https://arxiv.org/abs/2612.25599)
- [Hourglass 2110.13711](https://arxiv.org/abs/2110.13711)
- [Funnel 2006.03236](https://arxiv.org/abs/2006.03236)
- [MEGABYTE 2305.07185](https://arxiv.org/abs/2305.07185)
- [Engram 2601.07372](https://arxiv.org/abs/2601.07372)

**Fast weights, memory and test-time learning**
- [Linear attention 2006.16236](https://arxiv.org/abs/2006.16236)
- [Fast weight programmers 2102.11174](https://arxiv.org/abs/2102.11174)
- [Fast weights 1610.06258](https://arxiv.org/abs/1610.06258)
- [DeltaNet 2406.06484](https://arxiv.org/abs/2406.06484)
- [Gated DeltaNet 2412.06464](https://arxiv.org/abs/2412.06464)
- [DeltaProduct 2502.10297](https://arxiv.org/abs/2502.10297)
- [RWKV-7 2503.14456](https://arxiv.org/abs/2503.14456)
- [Mamba-2 SSD 2405.21060](https://arxiv.org/abs/2405.21060)
- [TTT 2407.04620](https://arxiv.org/abs/2407.04620)
- [Titans 2501.00663](https://arxiv.org/abs/2501.00663)
- [Longhorn 2407.14207](https://arxiv.org/abs/2407.14207)
- [Subquadratic limits 2410.04271](https://arxiv.org/abs/2410.04271)
- [Oja's rule](https://en.wikipedia.org/wiki/Oja%27s_rule)

**Optimisation**
- [Shampoo 1802.09568](https://arxiv.org/abs/1802.09568)
- [SOAP 2409.11321](https://arxiv.org/abs/2409.11321)
- [Muon](https://kellerjordan.github.io/posts/muon/)
- [Grafting 2002.11803](https://arxiv.org/abs/2002.11803)
- [WSD / 1−√ cooldown 2405.18392](https://arxiv.org/abs/2405.18392)
- [MiniCPM 2404.06395](https://arxiv.org/abs/2404.06395)
- [SWA 1803.05407](https://arxiv.org/abs/1803.05407)
- [Distillation 1503.02531](https://arxiv.org/abs/1503.02531)
- [Marchenko–Pastur law](https://en.wikipedia.org/wiki/Marchenko%E2%80%93Pastur_distribution)

**Compression and quantisation**
- [SVD-LLM 2403.07378](https://arxiv.org/abs/2403.07378)
- [ASVD 2312.05821](https://arxiv.org/abs/2312.05821)
- [WeightWatcher / RMT 1810.01075](https://arxiv.org/abs/1810.01075)
- [SparseGPT 2301.00774](https://arxiv.org/abs/2301.00774)
- [Wanda 2306.11695](https://arxiv.org/abs/2306.11695)
- [LLM.int8() 2208.07339](https://arxiv.org/abs/2208.07339)
- [SmoothQuant 2211.10438](https://arxiv.org/abs/2211.10438)
- [QuaRot 2404.00456](https://arxiv.org/abs/2404.00456)
- [SpinQuant 2405.16406](https://arxiv.org/abs/2405.16406)
- [Massive activations 2402.17762](https://arxiv.org/abs/2402.17762)
- [AI Feynman 1905.11481](https://arxiv.org/abs/1905.11481)
- [PySR 2305.01582](https://arxiv.org/abs/2305.01582)


**(ω, γ) lens (§5)**
- Position and decay: [RoFormer / RoPE 2104.09864](https://arxiv.org/abs/2104.09864), [ALiBi 2108.12409](https://arxiv.org/abs/2108.12409), [xPos 2212.10554](https://arxiv.org/abs/2212.10554), [NoPE 2305.19466](https://arxiv.org/abs/2305.19466)
- Recurrent / SSM: [RetNet 2307.08621](https://arxiv.org/abs/2307.08621), [LRU 2303.06349](https://arxiv.org/abs/2303.06349), [S4 2111.00396](https://arxiv.org/abs/2111.00396), [S4D 2206.11893](https://arxiv.org/abs/2206.11893), [DSS 2203.14343](https://arxiv.org/abs/2203.14343), [S5 2208.04933](https://arxiv.org/abs/2208.04933), [Mamba 2312.00752](https://arxiv.org/abs/2312.00752), [Mamba-2 2405.21060](https://arxiv.org/abs/2405.21060), [GLA 2312.06635](https://arxiv.org/abs/2312.06635)
- Oscillators and norms: [uRNN 1511.06464](https://arxiv.org/abs/1511.06464), [coRNN 2010.00951](https://arxiv.org/abs/2010.00951), [LinOSS 2410.03943](https://arxiv.org/abs/2410.03943), [nGPT 2410.01131](https://arxiv.org/abs/2410.01131), [AKOrN 2410.13821](https://arxiv.org/abs/2410.13821), [Kuramoto model](https://en.wikipedia.org/wiki/Kuramoto_model), [Geometric phase](https://en.wikipedia.org/wiki/Geometric_phase)
- State tracking and recall: [Negative eigenvalues 2411.12537](https://arxiv.org/abs/2411.12537), [Illusion of State 2404.08819](https://arxiv.org/abs/2404.08819), [Zoology 2312.04927](https://arxiv.org/abs/2312.04927), [Repeat After Me 2402.01032](https://arxiv.org/abs/2402.01032), [Based 2402.18668](https://arxiv.org/abs/2402.18668), [Performer 2009.14794](https://arxiv.org/abs/2009.14794), [Modern Hopfield 2008.02217](https://arxiv.org/abs/2008.02217)
- Lagrangian training: [LeCun 1988](http://yann.lecun.com/exdb/publis/pdf/lecun-88.pdf), [Neural ODE 1806.07366](https://arxiv.org/abs/1806.07366)

**WalkureAlice (§6)**
- [STaR 2203.14465](https://arxiv.org/abs/2203.14465), [Scratchpads 2112.00114](https://arxiv.org/abs/2112.00114), [Emergent abilities 2206.07682](https://arxiv.org/abs/2206.07682), [Mirage 2304.15004](https://arxiv.org/abs/2304.15004)
- [BitNet b1.58 2402.17764](https://arxiv.org/abs/2402.17764), [Fast Feedforward 2308.14711](https://arxiv.org/abs/2308.14711), [Aux-loss-free MoE 2408.15664](https://arxiv.org/abs/2408.15664), [Net2Net 1511.05641](https://arxiv.org/abs/1511.05641), [LLaMA Pro 2401.02415](https://arxiv.org/abs/2401.02415), [Platonic Representation 2405.07987](https://arxiv.org/abs/2405.07987)

**Looped Weight-Space Programming (§7)**
- [arXiv 2612.41432](https://arxiv.org/abs/2612.41432), [code](https://github.com/mbzuai-oryx/LoopedWSP); prior art: [RASP 2106.06981](https://arxiv.org/abs/2106.06981), [Tracr 2301.05062](https://arxiv.org/abs/2301.05062), [Looped transformers as programmable computers 2301.13196](https://arxiv.org/abs/2301.13196), [Universal Transformers 1807.03819](https://arxiv.org/abs/1807.03819)

**designerofevery thread (§8)**
- [StreamingLLM / attention sinks 2309.17453](https://arxiv.org/abs/2309.17453), [AlphaEdit 2410.02355](https://arxiv.org/abs/2410.02355), [llama2.c model table](https://github.com/karpathy/llama2.c#models)
- New X data for §5–§8: [sources/x_omega.json](sources/x_omega.json); images in [sources/media/](sources/media/)

**Batch 3 (§9)**
- Posts: [designerofevery 2136069686114517266](https://x.com/designerofevery/status/2136069686114517266), [joaopissad 2136088157460521154](https://x.com/joaopissad/status/2136088157460521154), [roydherbert 2136682282538631209](https://x.com/roydherbert/status/2136682282538631209), [Revedelune9 2136324743368507420](https://x.com/Revedelune9/status/2136324743368507420), [cirnosad 2136052010407588256](https://x.com/cirnosad/status/2136052010407588256), [whyarethis 2136639054125089134](https://x.com/whyarethis/status/2136639054125089134), [ChezRD 2136603979542864371](https://x.com/ChezRD/status/2136603979542864371), [SFourdrinier 2136640224080150987](https://x.com/SFourdrinier/status/2136640224080150987), [AndreBuckingham 2136334773400621164](https://x.com/AndreBuckingham/status/2136334773400621164)
- Parents and thread posts: [cirnosad 2136067230232449124](https://x.com/cirnosad/status/2136067230232449124), [cirnosad 2136083679692939702](https://x.com/cirnosad/status/2136083679692939702), [cirnosad 2133524059229130990](https://x.com/cirnosad/status/2133524059229130990), [cirnosad 2136317745109279182](https://x.com/cirnosad/status/2136317745109279182), [OrderMultipolar 2136051372185497977](https://x.com/OrderMultipolar/status/2136051372185497977), [julioxlemos 2136130558837277103](https://x.com/julioxlemos/status/2136130558837277103), [legallydav1dpro 2136368683371147719](https://x.com/legallydav1dpro/status/2136368683371147719), [whyarethis 2136571946267799797](https://x.com/whyarethis/status/2136571946267799797), [2136639057740579078](https://x.com/whyarethis/status/2136639057740579078), [2136639059569316263](https://x.com/whyarethis/status/2136639059569316263), [2136621117280530434](https://x.com/whyarethis/status/2136621117280530434), [2136661711482716186](https://x.com/whyarethis/status/2136661711482716186), [2136702020778361015](https://x.com/whyarethis/status/2136702020778361015), [harnessi_ng 2136678099953844443](https://x.com/harnessi_ng/status/2136678099953844443), [ekryski 2136616784828793325](https://x.com/ekryski/status/2136616784828793325), [DBerget 2136682734143611035](https://x.com/DBerget/status/2136682734143611035), [flowerornament 2136650713191305509](https://x.com/flowerornament/status/2136650713191305509), [SFourdrinier 2136634079781273787](https://x.com/SFourdrinier/status/2136634079781273787), [Corebear667 2136681470890782752](https://x.com/Corebear667/status/2136681470890782752), [AndreBuckingham 2136329725870227737](https://x.com/AndreBuckingham/status/2136329725870227737), [2136729631948521755](https://x.com/AndreBuckingham/status/2136729631948521755), [2136656460570616032](https://x.com/AndreBuckingham/status/2136656460570616032), [2136735217448788276](https://x.com/AndreBuckingham/status/2136735217448788276), [2136658817165275300](https://x.com/AndreBuckingham/status/2136658817165275300)
- Code and artefacts: [project-89/coherence-llm](https://github.com/project-89/coherence-llm), [project-89/llama.cpp-fold](https://github.com/project-89/llama.cpp-fold), [dberget/kv-attn-kernels](https://github.com/dberget/kv-attn-kernels), [buckmazzta/cerebro-models](https://huggingface.co/buckmazzta/cerebro-models), [buckster123/CerebroCortex-RS](https://github.com/buckster123/CerebroCortex-RS), [buckmazzta/Dory2.0-4B-NPU2](https://huggingface.co/buckmazzta/Dory2.0-4B-NPU2)
- Herbert 2026, [Zenodo 10.5281/zenodo.21347517](https://doi.org/10.5281/zenodo.21347517)
- NVIDIA Dory2.0 4B, [research page](https://research.nvidia.com/labs/nemotron/dory2.0/) (2026-12-22); *One Model to Loop Them All: Elastic Latent Recurrence*, [arXiv 2610.12582](https://arxiv.org/abs/2610.12582)
- Long-context KV: [StreamingLLM 2309.17453](https://arxiv.org/abs/2309.17453), [Quest 2406.10774](https://arxiv.org/abs/2406.10774), [InfLLM 2402.04617](https://arxiv.org/abs/2402.04617), [KIVI 2402.02750](https://arxiv.org/abs/2402.02750), [QuaRot 2404.00456](https://arxiv.org/abs/2404.00456), [FlashAttention-2 2307.08691](https://arxiv.org/abs/2307.08691)
- Gating and memory: [Gated DeltaNet 2412.06464](https://arxiv.org/abs/2412.06464), [DeltaProduct 2502.10297](https://arxiv.org/abs/2502.10297), [Titans 2501.00663](https://arxiv.org/abs/2501.00663), [Fast weights 1610.06258](https://arxiv.org/abs/1610.06258), [Net2Net 1511.05641](https://arxiv.org/abs/1511.05641)
- Vision and JEPA: [ResNet 1512.03385](https://arxiv.org/abs/1512.03385) (ResNet-20: 0.27M params, 91.25% CIFAR-10, Table 6), [LeJEPA 2511.08544](https://arxiv.org/abs/2511.08544)
- Inequalities and statistics: [Pinsker's inequality](https://en.wikipedia.org/wiki/Pinsker%27s_inequality), [Bretagnolle–Huber inequality](https://en.wikipedia.org/wiki/Bretagnolle%E2%80%93Huber_inequality), [Chan et al. parallel variance](https://en.wikipedia.org/wiki/Algorithms_for_calculating_variance#Parallel_algorithm), [telegrapher's equations](https://en.wikipedia.org/wiki/Telegrapher%27s_equations), [echo state network](https://en.wikipedia.org/wiki/Echo_state_network)
- New X data for §9: [sources/x_batch3.json](sources/x_batch3.json); images in [sources/media/](sources/media/)

**Reconstruction (§11)** (all arXiv IDs checked against the arXiv API on 2026-12-26)
- Analytic core: [Vals AI, A Language Model Built by Hand](https://www.vals.ai/research/hand-built-language-model) (2026-12-21); [Compiling programs into pretrained weights 2612.04520](https://arxiv.org/abs/2612.04520); [LM2 2611.29577](https://arxiv.org/abs/2611.29577); [Tracr 2301.05062](https://arxiv.org/abs/2301.05062); [FNet 2105.03824](https://arxiv.org/abs/2105.03824); [Monarch 2204.00595](https://arxiv.org/abs/2204.00595); [Compute Better Spent 2406.06248](https://arxiv.org/abs/2406.06248)
- Reservoir and Koopman: [NG-RC 2106.07688](https://arxiv.org/abs/2106.07688); [Reservoir computing as a LM 2507.15779](https://arxiv.org/abs/2507.15779); [Koopman-informed RNNs 2410.23467](https://arxiv.org/abs/2410.23467); [KANN 2102.07824](https://arxiv.org/abs/2102.07824); [Koopman subspaces of transformer dynamics 2611.29113](https://arxiv.org/abs/2611.29113)
- Physics: [HNN 1906.01563](https://arxiv.org/abs/1906.01563); [LNN 2003.04630](https://arxiv.org/abs/2003.04630); [SympNets 2001.03750](https://arxiv.org/abs/2001.03750); [Neural ODE 1806.07366](https://arxiv.org/abs/1806.07366); [Modern Hopfield 2008.02217](https://arxiv.org/abs/2008.02217); [Energy Transformer 2302.07253](https://arxiv.org/abs/2302.07253); [AKOrN 2410.13821](https://arxiv.org/abs/2410.13821); [Binding threshold units with oscillatory neurons 2505.03648](https://arxiv.org/abs/2505.03648); [Attention by Synchronization 2606.12059](https://arxiv.org/abs/2606.12059); [coRNN 2010.00951](https://arxiv.org/abs/2010.00951); [LinOSS 2410.03943](https://arxiv.org/abs/2410.03943); [scoRNN 1707.09520](https://arxiv.org/abs/1707.09520); [expRNN 1901.08428](https://arxiv.org/abs/1901.08428)
- Algebra: [Deep Complex Networks 1705.09792](https://arxiv.org/abs/1705.09792); [uRNN 1511.06464](https://arxiv.org/abs/1511.06464); [Quaternion NLP 1906.04393](https://arxiv.org/abs/1906.04393); [Quaternion-Tucker ZigZag 2611.33983](https://arxiv.org/abs/2611.33983); [GATr 2305.18415](https://arxiv.org/abs/2305.18415); [CGENN 2305.11141](https://arxiv.org/abs/2305.11141); [Choosing a GA 2311.04744](https://arxiv.org/abs/2311.04744); [BitNet b1.58 2402.17764](https://arxiv.org/abs/2402.17764); [HDC/VSA survey 2111.06077](https://arxiv.org/abs/2111.06077); [GHRR 2405.09689](https://arxiv.org/abs/2405.09689); [Quantised-phase FHRR 2604.25939](https://arxiv.org/abs/2604.25939); [Tropical geometry of DNNs 1805.07091](https://arxiv.org/abs/1805.07091)
- Growth and test-time learning: [Net2Net 1511.05641](https://arxiv.org/abs/1511.05641); [bert2BERT 2110.07143](https://arxiv.org/abs/2110.07143); [LiGO 2303.00980](https://arxiv.org/abs/2303.00980); [MSG 2305.02869](https://arxiv.org/abs/2305.02869); [G_stack 2405.15319](https://arxiv.org/abs/2405.15319); [Self-Expanding NNs 2307.04526](https://arxiv.org/abs/2307.04526); [TTT 2407.04620](https://arxiv.org/abs/2407.04620); [Titans 2501.00663](https://arxiv.org/abs/2501.00663); [Dynamic evaluation 1709.07432](https://arxiv.org/abs/1709.07432); [Revisiting dynamic evaluation 2403.01518](https://arxiv.org/abs/2403.01518); [ELR / Dory2.0 2610.12582](https://arxiv.org/abs/2610.12582)
- Memory and compression: [Context mixing](https://en.wikipedia.org/wiki/Context_mixing); [Large Text Compression Benchmark](http://mattmahoney.net/dc/text.html); [NNCP v2](https://bellard.org/nncp/nncp_v2.pdf); [Language Modeling Is Compression 2309.10668](https://arxiv.org/abs/2309.10668); [Engram 2601.07372](https://arxiv.org/abs/2601.07372); [TN-gram 2606.08347](https://arxiv.org/abs/2606.08347); [Low-bit n-gram embeddings 2610.31646](https://arxiv.org/abs/2610.31646); [GateRQ 2610.35985](https://arxiv.org/abs/2610.35985); [NGM 2605.16893](https://arxiv.org/abs/2605.16893); [N-Grammer 2207.06366](https://arxiv.org/abs/2207.06366); [Over-Tokenized Transformer 2501.16975](https://arxiv.org/abs/2501.16975); [infini-gram 2401.17377](https://arxiv.org/abs/2401.17377); [kNN-LM 1911.00172](https://arxiv.org/abs/1911.00172); [RETRO 2112.04426](https://arxiv.org/abs/2112.04426); [Bolmo 2512.15586](https://arxiv.org/abs/2512.15586); [TinyStories 2305.07759](https://arxiv.org/abs/2305.07759)
- Code for §11: [analysis/reconstruction_checks.py](analysis/reconstruction_checks.py), [analysis/cm_tiny.c](analysis/cm_tiny.c), [output](analysis/reconstruction_checks_output.txt)
