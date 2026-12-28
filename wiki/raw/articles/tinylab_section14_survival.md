---
source_url: local ingest (no URL recorded)
ingested: 2026-12-26
sha256: 080fc288441e57d574f38a16b8fa49569f3573de5f6d1f72a06488d8d7c51475
---
# §14. Bonus survival round: nine more posts, nine more cheap kills

*Companion to [tinylab_llm_mechanisms.md](tinylab_llm_mechanisms.md), [§12](tinylab_section12_technoshaman.md) and [§13](tinylab_section13_deep_jungle.md). Same method as before: read each post and everything it links, say what it literally claims, what it hints at, and the closest real mechanism. Then turn the useful parts into CPU-only hypotheses, each with a kill rule, and run the cheap checks here. Nothing here has run inside tinylab; nothing was pushed.*

## 14.0 Sources, labels and checks

**Sources.**
- All nine posts, the authors' own replies in each thread, the quoted posts and 7 images: [sources/x_batch14.json](sources/x_batch14.json) (41 posts) and sources/media/b14_*.
- Every linked README or page, saved as fetched: [sources/links14/](sources/links14/).
- All post times below are Pacific (PT).

**Evidence labels (as before):** **shown in code**, **verified here**, **logs or benchmarks** (author-published numbers I did not rerun), **screenshot table**, **author assertion only**, **contradicted**, **my inference**, **established**, **could not access**.

**Checks.**
- [analysis/s14_checks.py](analysis/s14_checks.py) → [analysis/s14_checks_output.txt](analysis/s14_checks_output.txt): numpy checks M1, Q1, Q2, E1, E2, W1, L1, Z1, T1, about 6 s on one CPU core.
- The patch-size check D1 uses [analysis/s13_cm.c](analysis/s13_cm.c) with the new DIFF=1 switch → [analysis/s14_diff_out.txt](analysis/s14_diff_out.txt).

---

## 14.1 Post by post

| # | Post (PT) | Author | One-line claim | Main evidence |
|---|---|---|---|---|
| 14.1 | [Dec 25 12:22](https://x.com/Dachnicess/status/2136558269262959003) | Dachnicess | SpinorMind: SU(2) precession + Lyapunov contraction + Barnes-Hut multipole memory give "1M+ tokens in flat O(1) time on a laptop CPU" | repo README and paper exist; numbers are author assertion |
| 14.2 | [Dec 16 10:06](https://x.com/unifiedenergy11/status/2133262519238005196) | unifiedenergy11 | A frozen 43K-parameter "organ" moved between Qwen, SmolLM2 and OLMo-2 gives 100% on multi-step reasoning | README with JSON receipts; not rerun |
| 14.3 | [Dec 25 12:05](https://x.com/whyarethis/status/2136553919228879168) | whyarethis | Rigid Procrustes rotations hit a metric-distortion limit; switched to small ridge maps, with Löwdin orthogonalisation when stacking | author assertion; matches checks here |
| 14.4 | [Dec 24 03:40](https://x.com/unifiedenergy11/status/2136064521248645230) | unifiedenergy11 | 40 skills written into one 4-bit model on a CPU, 95.5% of weights bit-identical, by protecting 64 "highway" channels | PR exists; numbers are author assertion |
| 14.5 | [Dec 25 07:00](https://x.com/mmaaz_98/status/2136477083387748812) | mmaaz_98 | OpenAI's "tensor geometry" is conic duality; the ω ≤ 9/4 bound comes from a 3-variable convex problem | blog post; arithmetic verified here |
| 14.6 | [Dec 25 06:44](https://x.com/unifiedenergy11/status/2136473221385924748) | unifiedenergy11 | Golden-ratio-twisted polar codes for KV pairs; key mean-centering cuts error 1,073×; reversible 4-bit "brain diffs" | pages exist; numbers are author assertion |
| 14.7 | [Dec 23 21:04](https://x.com/whyarethis/status/2135964784529179126) | whyarethis | "True story", quoting cirnosad: "The key governing equation of the brain is the Landau–Lifshitz–Gilbert equation"; screenshot: living bonds beat a frozen magnet | screenshots |
| 14.8 | [Dec 23 09:19](https://x.com/whyarethis/status/2135787394112856217) | whyarethis | "Over 3600 Lean theorems" on oscillator physics, intelligence and transformers | repos exist; count could not be checked |
| 14.9 | [Dec 25 17:43](https://x.com/whyarethis/status/2136639054125089134) | whyarethis | Fold-KV at 1M tokens on an M1 Max (already §9.6); new here: the thread caveats and the "cumulant" reading of fold bins | README benchmarks; §9.6 |

### 14.1 Dachnicess: "Spinor Fields Are All Attention Needed" (SpinorMind)

**Literal claim.** The X article says transformers are "a coarse emulator of physical field dynamics". Its method is "Unified SU(2) spinor precession, Lyapunov contraction, and astrophysical Barnes-Hut multipole memory — proving 1M+ token context in flat O(1) time on a single laptop CPU", with code at [SachekDenis/SpinorMind](https://github.com/SachekDenis/SpinorMind) (exists, MIT).

The [README](https://raw.githubusercontent.com/SachekDenis/SpinorMind/HEAD/README.md) goes further:
- a *pre-trained* 35B MoE model (Qwen4-35B-A3B) runs at 1,038,504 tokens in 5.6–7.6 GB of laptop RAM;
- 41.1–41.8 tok/s decode on a 16 GB CPU-only laptop;
- 6/6 needles where dense attention gets 4/6.

The [paper](https://raw.githubusercontent.com/SachekDenis/SpinorMind/HEAD/paper/SPINORMIND_PAPER.md) frames five "levels": LLG precession + Gilbert damping on a spinor state, a Lyapunov free-energy descent loop, UV/IR spectral split with spinor-LSH episodic memory, Barnes-Hut attention in the NoPE subspace, and a three-tier RAM/VRAM/NVMe memory. **Evidence:** repo, paper and a results JSON exist; **author assertion only** for every number (I did not run it, and the large-model runs need hardware this box lacks).

**What it is hinting at.** The 1M-token result is a *runtime for an existing transformer*, not a new tiny model. Its pieces are named after physics, but each has a plain ML twin:
- Barnes-Hut far-field multipoles = cluster/block summaries of old keys (Quest [2406.10774](https://arxiv.org/abs/2406.10774), Fast Multipole Attention [2310.11960](https://arxiv.org/abs/2310.11960), H-Transformer-1D [2107.11906](https://arxiv.org/abs/2107.11906)); the physics origin is the [Barnes–Hut simulation](https://en.wikipedia.org/wiki/Barnes%E2%80%93Hut_simulation) and the [fast multipole method](https://en.wikipedia.org/wiki/Fast_multipole_method);
- the "entropy-adaptive top-P budget" K = clamp(⌈2.2·e^H⌉, 40, K_max) is entropy-routed compute (§12 H3, §13 J5);
- the LLG precession/damping split is the (ω, γ) rotate-and-damp of §11, in the [LLG](https://en.wikipedia.org/wiki/Landau%E2%80%93Lifshitz%E2%80%93Gilbert_equation) form.

**What it changes.** Independent support for §13 J6 (non-commutative spinor state) and for entropy-budgeted compute. Its multipole memory is the same object as Fold-KV's bins (14.9), so I test both together in **V1** (check M1).

### 14.2 unifiedenergy11: a 43K-parameter reasoning "organ" moved between models

**Literal claim.** "We just trained a tiny 43,000-parameter reasoning 'organ' inside Qwen2.5-7B, froze 100% of its weights, unplugged it, and plugged it into Llama (SmolLM2) and OLMo-2. Both models jumped straight to 100.0% on deep multi-step reasoning without changing a single base weight." The thread adds "Tiny 172 KB geometric cores plug onto a shared RMSNorm bus with ~0.00000 bits collateral KL" ([reply](https://x.com/unifiedenergy11/status/2133262995631243527); [Paper III page](https://jacksonjp0311-gif.github.io/cortex-artificial-cognition/modular-geometric-brain.html), exists).

The [CORTEX README](https://raw.githubusercontent.com/jacksonjp0311-gif/cortex-artificial-cognition/HEAD/README.md) names the task. The core is a "43,031-param ℤ₈ core" scored on a "ℤ₈ ledger", modular arithmetic at chain lengths L = 4, 6, 8, after training on L ≤ 3. The same README keeps its own limits: "1-bit outcome-only socket training stalls at 41.7–51.0%", and "3 literal guards do not extrapolate zero-shot to unseen arithmetic/negation guards (58.3%)". **Evidence:** **logs or benchmarks** (JSON receipts in the repo, not rerun). "Deep multi-step reasoning" means a synthetic mod-8 chain, not general reasoning (**my inference**, from the README wording).

**What it is hinting at.** A small *exact algebra module* (a cyclic-group accumulator) bolted onto a frozen language model generalises to longer chains because its algebra is right, not because it is big. The closest work is model stitching ([2106.07682](https://arxiv.org/abs/2106.07682)) and relative representations ([2209.15430](https://arxiv.org/abs/2209.15430)), where a module transfers if the interface is normalised (here, the RMSNorm output).

**What it changes.** This is the "analytical core" idea in its most literal form: a ℤₙ phase accumulator as one more expert next to the counting memory (**V8**, check Z1). It links to §12 H4 (Z₂₅₆ phase).

### 14.3 whyarethis: from Procrustes rotations to ridge maps

**Literal claim.** In reply to a question about Wahba/Procrustes ([thread root](https://x.com/whyarethis/status/2136467861401190670)), he writes: "on subtle positional isomers, strict rigid rotations hit a metric-distortion obstruction (also formalized in Lean), plus the LLM's internal trait plane rotates sharply token-to-token. So … our newest 3-dial molecular steering swaps global Procrustes for tiny linear ridge maps into 1D/2D subspaces (and tests Löwdin orthogonalization when stacking them)." The root post's image is the abstract of "A Molecule Without Its Name" (Project 89 working paper v0.6.0), which reports "46.6% and 29.7% baseline-subtracted 8-way accuracy" on 600 unseen molecules (**screenshot table**). **Evidence:** **author assertion only** for the Lean claims.

**Closest mechanism.** [Wahba's problem](https://en.wikipedia.org/wiki/Wahba%27s_problem) / [orthogonal Procrustes](https://en.wikipedia.org/wiki/Orthogonal_Procrustes_problem) gives the best *rotation*. A ridge map is unconstrained least squares. Löwdin (symmetric) orthogonalisation, S^(−1/2)·V, is the orthonormal set closest to the original vectors (see [orthogonalization](https://en.wikipedia.org/wiki/Orthogonalization) and [polar decomposition](https://en.wikipedia.org/wiki/Polar_decomposition)).

**What it changes.** It is independent agreement with §13 J9: rotations for transformations, least squares for facts. Check W1 makes the limit concrete: once the true map has any shear, a rotation has an error floor that grows linearly with the shear (**V6**).

### 14.4 unifiedenergy11: 40 skills into one 4-bit model, on a CPU

**Literal claim.**
- "We just taught one 4-bit model 40 new skills in a row on a regular CPU (0 MB GPU VRAM, zero 16-bit master weights). 95.5% of the model never moved a single bit."
- "Standard rounding erases 70–99% of any update. Stochastic rounding saves the update but sprays static", and "92% of the model's general intelligence travels down just 4% of its pathways (64 main highways)".
- Their method locks "all three doors at once (output skill direction + input skill doorway + the 64 benign highways)". They report "101.8% retention", "29.8x less highway damage" and "20.4x less highway damage" over 40 sequential skills.

The code is [Blackfrost-AI/Ablagent PR #5](https://github.com/Blackfrost-AI/Ablagent/pull/5) ("feat(codecs): add native 4-bit MXFP4Block32Codec and GGUFQ4KCodec with mse_opt and Joint Bilateral 1-ULP absorption"; the page exists, merge state not read), with [paper XVI](https://jacksonjp0311-gif.github.io/cortex-artificial-cognition/unified-4bit-plasticity.html) and the [merge-gguf toolkit](https://jacksonjp0311-gif.github.io/cortex-artificial-cognition/merge-gguf.html) (both exist). In a [reply](https://x.com/unifiedenergy11/status/2136068769432674727) they explain that each edit flips "~0.1% to 4.5% of codes … by 1 ULP", and that inference speed is unchanged (llama.cpp "47.8 tok/s merged vs 44.7 tok/s stock"). **Evidence:** **author assertion only** (not rerun).

**Closest mechanisms.**
- *Salient channels:* a few input channels dominate (LLM.int8 [2208.07339](https://arxiv.org/abs/2208.07339), AWQ [2306.00978](https://arxiv.org/abs/2306.00978)).
- *Error feedback in rounding:* GPTQ [2210.17323](https://arxiv.org/abs/2210.17323); error-feedback SGD [1901.09847](https://arxiv.org/abs/1901.09847); stochastic rounding [1502.02551](https://arxiv.org/abs/1502.02551).
- *Writing in directions that old knowledge does not use:* OGD [1910.07104](https://arxiv.org/abs/1910.07104), AlphaEdit null-space editing [2410.02355](https://arxiv.org/abs/2410.02355), EWC [1612.00796](https://arxiv.org/abs/1612.00796).

**What it changes.** This is the most useful post for "self-updating int8 weights on a CPU". Checks Q1 and Q2 show:
- integer weights can learn online without a float master copy if they keep a small error-feedback residual (**V2**);
- quiet-direction writes cut forgetting about 4.6×, but at a real cost to the new skill (**V3**).

One caveat: an error-feedback residual is itself a per-weight state, a small master copy. In Q1 a 4-bit residual works as well as a float one.

### 14.5 mmaaz_98: tensor geometry as conic duality

**Literal claim.**
- "OpenAI's tensor geometry is closely linked to optimization … The 'price' of a tensor is like shadow prices from linear programming."
- The blog post: [An optimization view on tensor geometry](https://www.mmaaz.ca/writings/tensorgeometry.html).
- The thread: "Matmul of 2x2 matrices is defined by a certain order-3 tensor … you can get an upper bound on the dual optimum by solving the following 3-variable convex problem, which yields the bound w <= 9/4."

The blog links OpenAI preprints in [openai/math](https://github.com/openai/math) (repo exists; for example the [matrix-multiplication-exponent preprint](https://github.com/openai/math/blob/main/preprints/The-matrix-multiplication-exponent-is-nine-fourths-November-24-2026/paper.pdf) returns 200). **Evidence:** the mathematics claims in those preprints are **could not assess** (not my field to verify, and not checked here). The arithmetic in the post's screenshots is **verified here** (check T1):
- the M(n) tensor code computes matmul for n = 2, 3;
- Strassen's 7 rank-one terms rebuild M(2) exactly, so ω ≤ log₂7 = 2.807 ([Strassen algorithm](https://en.wikipedia.org/wiki/Strassen_algorithm));
- a grid search confirms max 2(a + b + c) = 2.2500 under the stated constraint, matching 9/4 at a = b = c = 3/8, as the AM-HM argument in the screenshot says. The post's "dual certificate" idea is the conic form of [Farkas' lemma](https://en.wikipedia.org/wiki/Farkas%27_lemma).

**What it is hinting at, for us.** Little that is actionable for a tiny LM. "Different implementation of algebra" here means certificates of *impossibility* (dual points), not faster training. **my inference:** if ω really were 9/4, it would not help a 1.5M-parameter model on a CPU; fast-matmul algorithms only win at sizes far above ours. No hypothesis is drawn from this post.

### 14.6 unifiedenergy11: golden-twisted polar codes, key centering and reversible "brain diffs"

**Literal claim.** The [thread](https://x.com/unifiedenergy11/status/2136473268194349535) makes these claims:
- *Polar codes:* "2D Polar 3-bit Untwisted: 212.53% MSE ripple … 2D E3P Golden (3-bit, τ = φ^-1): 31.81% ripple (6.7x lower than untwisted)".
- *Key centering:* "Because softmax_t(q · (k_t - μ) + q · μ) == softmax_t(q · (k_t - μ)), centering K … rescues Qwen2.5-7B from uncentered NF4 collapse (PPL 1449.3 …)". The headline post says this "cut 7B KV error by 1,073x".
- *LUT decode:* a "1 KB FP16 lookup table … ran 2.1x faster than NF4 nibble-unpacking".
- *Reversible patches:* a ".escherdiff" patch of 76.5 KB (0.934% of the base) with "100% bit-exact rollback".
- *Honest limit (theirs):* "native rocBLAS FP16 … stays faster until a register-fused HIP/GGML kernel is written".

Pages: [Paper XX report](https://jacksonjp0311-gif.github.io/cortex-artificial-cognition/escher-rope-kv-and-brain-diffs.html) and [Paper XX markdown](https://github.com/jacksonjp0311-gif/cortex-artificial-cognition/blob/main/docs/PAPER_XX_ESCHER_ROPE_KV_AND_BRAIN_DIFFS.md) (both exist). **Evidence:** the centering identity is **established** (softmax is shift-invariant). Everything else is **author assertion only**.

**Closest mechanisms.**
- KV quantisation with per-channel key handling: KIVI [2402.02750](https://arxiv.org/abs/2402.02750) and KVQuant [2401.18079](https://arxiv.org/abs/2401.18079); KVQuant quantises keys *pre-RoPE*, as Fold-KV does.
- Hadamard rotation: QuaRot [2404.00456](https://arxiv.org/abs/2404.00456).
- Polar KV codes: PolarQuant [2502.02617](https://arxiv.org/abs/2502.02617).
- Golden-angle point sets: [golden angle](https://en.wikipedia.org/wiki/Golden_angle), the Vogel/[Fermat spiral](https://en.wikipedia.org/wiki/Fermat%27s_spiral) and Fibonacci lattices ([0912.4540](https://arxiv.org/abs/0912.4540)).

**Checks.**
- *E1 (verified here).* 64-point codes for 2D Gaussian pairs.
  - The golden twist cuts MSE from 0.119 (untwisted polar) to 0.077, close to a Vogel spiral (0.078) and k-means (0.060).
  - It reduces rotation ripple only from 76% to 60%, about the same as a square grid (62%). The 6.7× ripple claim is **not reproduced** with my metric (std/mean of error over rotation angle, per radius); their metric may differ.
  - **my inference:** the twist is mostly a better 2D code (fewer aligned spokes), not a rotation-invariance trick.
- *E2 (verified here).* With a bias of 30 in 4 of 64 key dimensions and per-channel 4-bit scales, centering before quantisation cuts attention-output error 2.75× (mean over 200 trials). The 1,073× figure needs much larger bias, or per-tensor scales.
- *D1 (verified here; brain diffs for a counting memory).* Streaming the last 1% of *War and Peace* (33.6 KB) through the 32 MiB memory changed 5.86% of all slots. A naive patch (index + value) would be about 2.8 MiB, 86× larger than the text that caused it. The last 10% (336 KB) changed 25.8% of slots (about 12.4 MiB).
  - **my inference:** for a deterministic counting memory, the cheapest reversible "skill patch" is the text itself plus a replay (**V9**).
  - Diffs pay off only for gradient-trained weights, where the data is large and the change is small.

**What it changes.** It adds polar codes for 2D state pairs ((ω, γ) channels, RoPE pairs), DC removal before quantising, and a clear answer on patches.

### 14.7 whyarethis: "True story" (LLG is the brain's equation; living bonds)

**Literal claim.** He quotes cirnosad ([2135909410451190079](https://x.com/cirnosad/status/2135909410451190079)): "The key governing equation of the brain is the Landau–Lifshitz–Gilbert equation. Now you all know. Think about what it MEANS." His screenshot ([b14_2135964781324677120.jpg](sources/media/b14_2135964781324677120.jpg)) is a coherence-lattice page:
- "Three: Living bonds strictly beat classical frozen magnetism";
- "Because the classical Landau–Lifshitz–Gilbert equation keeps its bonds frozen in cement, a frozen magnet can get permanently trapped inside a stale habit";
- turning on the "living bond law … melts a stale contradicted bond completely to zero";
- marked "PROVEN (Lean 4), 0 sorry".

cirnosad's attached image ([b14_2135905067005812736.png](sources/media/b14_2135905067005812736.png)) is a **screenshot table**:
- Exp 02 (byte-level WikiText-2): the 845K StandardGPT reaches 1.900 bpb against 2.108 for the 425K SU(2)+Glial model. The main report already covers this (TL;DR point 4).
- New here, Exp 01c (hierarchical eval mod 5, about 101K parameters): Looped-TF reaches 43.50% OOD (7–10 ops) and 29.8% at depth 10. SU(2)-Overdamped-FixPt reaches 71.00% / 47.2%, and SU(2)-BoundedLLG + SympLLG 71.75% / 52.2%.

In the thread he adds: "Currently working on a system that learns with backprop or gradient descent. Getting so close now." ([reply](https://x.com/whyarethis/status/2135970283324657774)). In the Fold-KV thread he says the opposite: "I just did away with KV caches and neural networks and gradient descent completely" ([reply](https://x.com/whyarethis/status/2136660983359869416)). So "with" may be a typo for "without" (**my inference**).

**Closest mechanism.** Adaptive (plastic) coupling in oscillator and spin networks: [adaptive dynamical networks, 2304.05652](https://arxiv.org/abs/2304.05652); [Kuramoto model](https://en.wikipedia.org/wiki/Kuramoto_model); Hebbian [Hopfield networks](https://en.wikipedia.org/wiki/Hopfield_network).

**Check L1 (verified here).** In 64 ±1 spins with Hebbian bonds storing pattern A, the world switches to pattern B, but only through a weak field (0.5):
- frozen bonds stay stuck (overlap with B is +0.25, never 0.99);
- bonds that learn the network's *own* state also stay stuck (+0.25);
- bonds that simply *decay* reach B in 35 steps;
- bonds that learn the *drive* reach it in 26 steps.

**my inference:** most of the "living bond" advantage is forgetting. Self-reinforcing plasticity makes the stale-habit problem worse, not better. The mod-5 table (looped TF vs SU(2) at about 101K parameters) is the strongest hint so far that a contracting, rotation-based loop extrapolates better in depth. It is a **screenshot table** with no code.

### 14.8 whyarethis: "Over 3600 Lean theorems"

**Literal claim.** "Over 3600 Lean theorems all related to oscillator physics, intelligence, transformers, and a general law of self-organization and learning. Point your agent at this and get started." The link is [project-89/coherence-lattice](https://github.com/project-89/coherence-lattice) (exists).

Its [README](https://raw.githubusercontent.com/project-89/coherence-lattice/HEAD/README.md) states the hypothesis ("Intelligence is a scale-independent physical process…", "Coherence Ascent") and the ethos ("No Neural Networks in the Substrate"). It also says plainly: "The paper's 15 modules list 300 theorems and 209 registered nodes. Experimental performance is measured separately."

The [coherence-llm README](https://raw.githubusercontent.com/project-89/coherence-llm/HEAD/README.md) cites "3,637 proven theorems, 0 sorry" in [project-89/Foundation](https://github.com/project-89/Foundation), whose GitHub page describes "3,096 nodes, 0 sorry". **Evidence:** the theorem count **could not be checked** (I did not build the Lean project; the GitHub API answered 403 to the fetch).

**What it means for us.** Lean proofs here certify algebraic identities and inequalities about chosen dynamics. They do not show that a model predicts text well, and the README says so itself. Useful takeaway: their "Coherence Ascent" is a Lyapunov argument for *joint* state-and-bond dynamics, the formal version of "the model and its memory improve together" (§11). **my inference.**

### 14.9 whyarethis: Fold-KV at 1M tokens (building on §9.6)

§9.6 covers the launch numbers and the fairness of the speed comparison. New from this thread and the linked READMEs:

- **Lossy vs reversible (author, [reply](https://x.com/whyarethis/status/2136639057740579078)).** "Lossy folding keeps active KV flat W + O(log T) forever — and drops arbitrary buried passkeys … So we pair flat active KV with reversible unfold … (openly counting the O(T) host mirror)". The reversible mode gets "100% exact buried-passkey recovery at 16K / 64K / 128K".
- **README numbers.** The [llama.cpp-fold README](https://raw.githubusercontent.com/project-89/llama.cpp-fold/HEAD/README.md) matches the post: 422 t/s prefill, 40.07 t/s decode and 14.50 GiB RSS with 12 bins on Gemma 4 26B-A4B (Q4_0), plus "3/3 (100%) exact verbatim buried-needle recovery up to 131,072 (128K) tokens" with --fold-unfold. **logs or benchmarks**.
- **A deployment hold from the author's own umbrella repo.** The coherence-lattice README says: "Deployment hold on df1494949. The Fold-KV audit found three runtime defects affecting position scaling, rollback and model support … adding Fold to linear RoPE saved cache space but failed to improve prediction loss over RoPE alone." It also calls llama.cpp-fold a "private … fork … pending public release", while the post links it as public (the GitHub page loads).
- **The cumulant reading (author, [reply](https://x.com/whyarethis/status/2136661711482716186)).** "MonoidFold (floor) is algebraically identical to coherence-damped K-Attention (β_eff,b = β·R̄_b + log N_b) — and keeping R̄_b is what preserves the exact 1st-order cumulant lower bound (with c3l adding the 2nd-order ½β² qᵀΣ_b q curvature)". This is the [cumulant](https://en.wikipedia.org/wiki/Cumulant) expansion of a bin's log-sum-exp. It is the same thing as SpinorMind's monopole/quadrupole "multipoles" (14.1).

**Check M1 (verified here).** 64 bins of 64 keys (d = 64), comparing exact per-bin log-mass against two approximations:
- monopole: log N + β·q·μ;
- quadrupole: the monopole plus ½β²·qᵀΣq.

| Key noise in a bin | Coherence R̄ | Monopole log-mass error | Quadrupole log-mass error | Bin-mass TV, mono → quad |
|---|---|---|---|---|
| 0.25 | 0.97 | 0.126 | 0.005 | 0.008 → 0.002 |
| 0.5 | 0.89 | 0.486 | 0.039 | 0.036 → 0.018 |
| 1.0 | 0.71 | 1.821 | 0.286 | 0.165 → 0.129 |
| 2.0 | 0.46 | 5.697 | 2.136 | 0.546 → 0.504 |

The second-order term cuts log-mass error 6–25× when bins are coherent (R̄ ≥ 0.7). It stops helping when R̄ is about 0.5, which is where "unfold" becomes necessary. That matches the author's "knife-edge" description.

---

## 14.2 New hypotheses (CPU only)

Numbering continues from §13 as V1–V9. Each builds on the §11 two-speed hybrid (counting memory + slow looped core + mixer).

### V1. Multipole bins: an O(log T) long memory for the slow core

**Statement.** Give the looped core a long-range memory of binary-counter bins (sizes 1, 2, 4, …). Each bin stores the mean key/value, the count and a rank-r covariance factor of its keys. Attention over bins uses log N_b + β·q·μ_b + ½β²·‖F_bᵀq‖². Unfold a bin to exact keys only when its coherence R̄_b is low and its mass is high.

**Math.** log Σ_{k∈b} e^{β q·k} ≈ log N_b + β q·μ_b + ½β² qᵀΣ_b q + O(β³); Σ_b ≈ F_b F_bᵀ (rank r).

~~~python
mass_b = np.log(N_b) + beta * q @ mu_b + 0.5 * beta**2 * np.sum((F_b.T @ q)**2)   # per-bin log-mass
~~~

**Check M1 (verified here):** see the table in 14.9.
**CPU test.** A 1.5M byte model with window 256 plus 12 bins, on 20 MB of text with a 64K passkey probe. Compare monopole, rank-4 quadrupole and exact attention. *Prediction:* quadrupole bins recover ≥ 50% of the bpb gap between window-only and exact, at < 2% of exact attention's memory. *Kill:* quadrupole ≤ monopole + 0.005 bpb.
**Rating:** plausible.

### V2. Integer weights that learn online without a float master copy (error feedback)

**Statement.** Store the core's weights as int4/int8 codes. Each update adds into a small per-weight residual, and the code moves one step only when the residual crosses half a step.

**Math.** z = w + Δ + r; w′ = round(z/s)·s; r′ = z − w′. Here r can be stored in 4 bits.

**Check Q1 (verified here).** Online logistic regression, d = 64, 4-bit weights on a 1/8 grid, 20k steps; test accuracy:
- fp32: 0.978;
- nearest rounding: 0.502 (no update survives);
- stochastic rounding: 0.818;
- error feedback: 0.921;
- error feedback with a 4-bit residual: 0.922.

Codes change about 2–4% of weights per step.

**CPU test.** Train the tinylab 1.5M net online on 20 MB with int8 weights plus a 4-bit residual, against an fp32 master. *Prediction:* ≤ 0.02 bpb worse, and 2–3× less optimiser memory. *Kill:* > 0.05 bpb worse.
**Rating:** grounded.

### V3. Write new skills into quiet directions

**Statement.** When learning online from new text, project weight updates away from the top input directions of what the model already knows (its "highways").

**Math.** g′ = (I − P_k P_kᵀ) g, where P_k holds the top-k eigenvectors of the old input covariance (as in OGD and AlphaEdit).

**Check Q2 (verified here).** Linear model, d = 64. The old task lives on 8 high-variance directions; the new skill is mostly in quiet directions.

| Update rule | Old-task MSE (was 0.010) | New-task MSE (was 116.1) |
|---|---|---|
| unconstrained | 22.55 | 0.010 |
| quiet directions only | 4.93 | 17.54 |

So forgetting drops 4.6×, but the new skill is learned only partly: the part of it that conflicts on the highways cannot be learned at all. It is a trade-off, not a free lunch.

**CPU test.** Stream text A (10 MB of fiction), then B (10 MB of code), with the tinylab net plus the memory. *Prediction:* the quiet-direction projection (k = 32 per layer) keeps A's bpb within 0.02 of its pre-B value while getting ≥ 80% of B's gain. *Kill:* < 50% of B's gain, or no less forgetting than plain SGD with replay of 1% of A.
**Rating:** plausible.

### V4. Golden-twisted polar codes for 2D state pairs

**Statement.** Quantise each (ω, γ) complex channel, or RoPE pair, as one 2D point from a 64-point twisted-polar or spiral codebook, decoded through a lookup table, instead of two 3-bit scalars.

**Check E1 (verified here).**
- MSE: square grid 0.113, untwisted polar 0.119, golden twist 0.077, Vogel spiral 0.078, k-means 0.060.
- Ripple over rotation: 62%, 76%, 60%, 62% and 61%.

**CPU test.** Quantise the complex state of a trained (ω, γ) core at 6 bits per pair, two ways. *Prediction:* the spiral code costs ≤ 0.01 bpb against fp16, while the square grid costs ≥ 0.02. *Kill:* the difference between codes is < 0.005 bpb.
**Rating:** plausible.

### V5. Remove the DC part before quantising anything

**Statement.** Subtract a running mean from keys, states and memory logits before quantising, and add it back (or drop it, where softmax ignores it).

**Check E2 (verified here).** Centering cuts attention-output error 2.75× at 4 bits with a 30-unit bias in 4 of 64 dimensions.
**CPU test.** int4 KV in the tinylab net at 4K context. *Prediction:* centering recovers ≥ 50% of the int4 bpb loss. *Kill:* < 10%.
**Rating:** grounded.

### V6. Use rotations only when the map is a rotation

**Statement.** For fast weights and cross-model maps, fit a ridge map by default and use a rotation only when a cheap shear test says the map is nearly orthogonal. When stacking several learned directions, orthogonalise them with Löwdin's S^(−1/2), not Gram-Schmidt.

**Check W1 (verified here).** n = 32, 256 noisy pairs, relative test error:

| Shear in the true map | Ridge | Best rotation |
|---|---|---|
| 0.0 | 0.019 | 0.013 |
| 0.1 | 0.019 | 0.053 |
| 0.2 | 0.019 | 0.106 |
| 0.4 | 0.019 | 0.212 |

Stacking 3 overlapping directions (mean cosine 0.71): Gram-Schmidt leaves the first vector unchanged and moves the others by 0.83 and 0.87. Löwdin moves each by 0.47–0.58, sharing the change evenly.

**CPU test.** In the §13 J9 split, add the shear test (ratio of singular values of the ridge map). *Prediction:* the gated mix beats both pure rules by ≥ 0.005 bpb. *Kill:* no difference.
**Rating:** grounded (the math); plausible (the gain).

### V7. Living bonds are mostly forgetting

**Statement.** In an oscillator or spin core with plastic couplings, the useful part of "living bonds" is decay (plus learning from the input drive), not self-reinforcing Hebbian learning.

**Check L1 (verified here).** Steps for the network to switch to the new pattern:
- frozen bonds: never;
- self-Hebbian bonds: never;
- decay only: 35 steps;
- learning from the drive: 26 steps.

**CPU test.** In the counting memory, compare a fixed count cap of 60 (the current rule) with caps of 30 and 255, and with an exponential decay of counts, on text that changes topic (*War and Peace* then a code file). *Prediction:* a small cap or decay wins on the switch by ≥ 0.02 bpb in the first 100 KB after it. *Kill:* < 0.005 bpb.
**Rating:** plausible.

### V8. Exact algebra organs as mixer inputs

**Statement.** Add small exact group accumulators (ℤₙ phase counters keyed by learned token classes) as extra inputs to the mixer. They cover what n-gram counts cannot: running parity, bracket depth, column position mod n, quote state.

**Check Z1 (verified here).** On running sums mod 8, trained on length ≤ 3 and tested on length 8:
- a ℤ₈ accumulator whose token phases are learned from length-1 examples scores 1.000;
- a linear softmax on token counts scores 0.418 on training lengths and 0.136 on length 8 (chance 0.125).

**CPU test.** Add 4 accumulators (bracket depth, quote parity, line-position mod 16, sentence-position mod 8) to s13_cm on the book and on a code corpus. *Prediction:* ≥ 0.01 bpb on code, ≥ 0.003 on prose. *Kill:* < 0.002 on both.
**Rating:** plausible.

### V9. For a counting memory, the text is the patch

**Statement.** Do not ship weight diffs for the memory. Ship (or keep) the raw text and replay it, which is deterministic and exactly reversible from a checkpoint. Keep weight diffs for the slow net only.

**Check D1 (verified here).** 33.6 KB of new text changed 5.86% of a 24 MiB table, about 2.8 MiB as a naive patch (86× the text). 336 KB changed 25.8% of it.
**CPU test.** Build both a patch (zstd-compressed index + value) and a replay for 1 MB of new text. *Prediction:* replay is ≥ 10× smaller and runs in < 2 s. *Kill:* the compressed patch is smaller than the zstd-compressed text.
**Rating:** grounded.

---

## 14.3 Summary

| # | Hypothesis | Rating | Check here | Kill rule |
|---|---|---|---|---|
| V1 | Multipole bins for long memory | plausible | quadrupole cuts bin error 6–25× when coherence ≥ 0.7; no help at 0.46 | quadrupole ≤ monopole + 0.005 bpb |
| V2 | Int weights + error-feedback residual | grounded | 0.922 vs fp32 0.978; nearest 0.502; stochastic 0.818 | > 0.05 bpb worse than fp32 master |
| V3 | Quiet-direction writes | plausible | forgetting 22.55 → 4.93 MSE, new skill only partly learned | < 50% of the new-text gain |
| V4 | Golden/spiral 2D codes | plausible | MSE 0.119 → 0.077; ripple 76% → 60% | code choice changes bpb < 0.005 |
| V5 | Remove DC before quantising | grounded | 2.75× lower attention error | < 10% of the int4 loss recovered |
| V6 | Ridge by default, rotation when orthogonal | grounded/plausible | rotation error 0.013 → 0.212 as shear goes 0 → 0.4; ridge 0.019 | gated mix no better than either |
| V7 | Living bonds = forgetting + drive | plausible | frozen and self-Hebbian never switch; decay 35 steps; drive 26 | < 0.005 bpb after a topic switch |
| V8 | Exact ℤₙ organs as mixer inputs | plausible | length-8 accuracy 1.000 vs 0.136 | < 0.002 bpb on prose and code |
| V9 | Text is the patch for counting memory | grounded | 33.6 KB of text changes 5.86% of slots (about 2.8 MiB) | compressed patch smaller than compressed text |

---

## 14.4 How this changes §11–§13

1. **The two-speed hybrid gains a third, middle speed.** SpinorMind's multipoles and Fold-KV's bins are the same object: a cumulant summary of the past. With a second-order term it is accurate exactly when bins are coherent (M1). So the stack becomes:
   - counting memory: exact, short-range, instant;
   - multipole bins: long-range, approximate, O(log T);
   - the slow looped core: reasoning.

   That fits the posts' claims of "1M tokens" far better than any single recurrent state.
2. **Self-updating weights on a CPU are realistic in integer form,** with a small error-feedback residual (Q1). This replaces §11's assumption that online updates need float weights. Doorkeeper-style gating (§13 J2) and quiet-direction projection (Q2) are the same idea at two levels: be selective about *what* gets written.
3. **Rotations are not the universal memory.** Three independent signals agree: whyarethis's switch to ridge maps, §13 C10, and W1 here. In the spinor core (§13 J6), rotations should carry *position and transformation*, while least-squares (delta-rule) memories carry *content*.
4. **"Living" plasticity is mostly decay** (L1). This connects to §13 J3, where a second fast rate per slot failed at equal memory: a cheap cap on counts may be all the "living" we need (V7).
5. **Exact small algebra beats big approximate algebra on structured counting** (Z1). It is the clearest concrete form yet of the "analytical core" in the posts, and it slots into the existing mixer.
6. **Two deflations to keep in view.**
   - Fold-KV's own umbrella repo has it on a deployment hold, and reports that Fold did not improve loss over RoPE alone.
   - The 1,073× key-centering gain and 6.7× ripple gain did not reproduce at that size here (2.75× and about 1.3×).

---

## 14.5 New rungs for the CPU ladder (continuing §13.3)

| Rung | Experiment | Budget | Go if | Else | tinylab files |
|---|---|---|---|---|---|
| K11 | Exact ℤₙ organs (V8) in s13_cm, prose + code | 0.2 CPU-h | ≥ 0.003 bpb on prose or ≥ 0.01 on code | drop | lookup_ffn.py (as a mixer input); hybrid_model.py |
| K12 | Count cap / decay sweep at a topic switch (V7) | 0.2 CPU-h | ≥ 0.02 bpb right after the switch | keep cap 60 | memory module beside lookup_ffn.py |
| K13 | Replay vs patch (V9) | 0.1 CPU-h | replay ≥ 10× smaller | ship patches | train/ (checkpointing) |
| K14 | Int8 + 4-bit-residual online training (V2) on the 1.5M net | 1 CPU-h | ≤ 0.02 bpb vs fp32 | keep fp32 master | tinylab/train/optimizers.py |
| K15 | Quiet-direction writes (V3) on a fiction → code stream | 1 CPU-h | A within 0.02, B ≥ 80% of its gain | replay 1% of old text instead | tinylab/train/optimizers.py |
| K16 | Multipole bins (V1) on 20 MB + 64K passkey | 2 CPU-h | ≥ 50% of the window-to-exact gap at < 2% memory | window + exact sinks only | logo_attention.py, nope_attention.py, loop_block.py |
| K17 | DC-centred int4 state and KV (V5) + spiral 2D codes (V4) | 0.5 CPU-h | ≥ 50% of the int4 loss recovered | per-channel int8 | ssd.py (complex state), logo_attention.py (KV) |
| K18 | Shear-gated rotation vs ridge fast weights (V6) | 1 CPU-h | ≥ 0.005 bpb over both | delta rule only | linear_attention.py, lin_attn.py |

These add about 6 CPU-hours. Run K11–K13 first: they need no neural training and finish in under 30 minutes.

---

## 14.6 References (verified)

arXiv (each ID resolved through the arXiv API on 2026-12-26):
- [2406.10774](https://arxiv.org/abs/2406.10774) Quest: Query-Aware Sparsity for Efficient Long-Context LLM Inference
- [2310.11960](https://arxiv.org/abs/2310.11960) Fast Multipole Attention
- [2107.11906](https://arxiv.org/abs/2107.11906) H-Transformer-1D
- [2309.17453](https://arxiv.org/abs/2309.17453) Efficient Streaming Language Models with Attention Sinks
- [2106.07682](https://arxiv.org/abs/2106.07682) Revisiting Model Stitching to Compare Neural Representations
- [2209.15430](https://arxiv.org/abs/2209.15430) Relative representations enable zero-shot latent space communication
- [2208.07339](https://arxiv.org/abs/2208.07339) LLM.int8()
- [2306.00978](https://arxiv.org/abs/2306.00978) AWQ
- [2210.17323](https://arxiv.org/abs/2210.17323) GPTQ
- [1901.09847](https://arxiv.org/abs/1901.09847) Error Feedback Fixes SignSGD and other Gradient Compression Schemes
- [1502.02551](https://arxiv.org/abs/1502.02551) Deep Learning with Limited Numerical Precision
- [1910.07104](https://arxiv.org/abs/1910.07104) Orthogonal Gradient Descent for Continual Learning
- [2410.02355](https://arxiv.org/abs/2410.02355) AlphaEdit: Null-Space Constrained Knowledge Editing for Language Models
- [1612.00796](https://arxiv.org/abs/1612.00796) Overcoming catastrophic forgetting in neural networks
- [2402.02750](https://arxiv.org/abs/2402.02750) KIVI
- [2401.18079](https://arxiv.org/abs/2401.18079) KVQuant
- [2404.00456](https://arxiv.org/abs/2404.00456) QuaRot
- [2502.02617](https://arxiv.org/abs/2502.02617) PolarQuant: Quantizing KV Caches with Polar Transformation
- [0912.4540](https://arxiv.org/abs/0912.4540) Measurement of areas on a sphere using Fibonacci and latitude–longitude lattices
- [2304.05652](https://arxiv.org/abs/2304.05652) Adaptive Dynamical Networks

Wikipedia (each returned 200): [Barnes–Hut simulation](https://en.wikipedia.org/wiki/Barnes%E2%80%93Hut_simulation), [Fast multipole method](https://en.wikipedia.org/wiki/Fast_multipole_method), [Cumulant](https://en.wikipedia.org/wiki/Cumulant), [Wahba's problem](https://en.wikipedia.org/wiki/Wahba%27s_problem), [Orthogonal Procrustes problem](https://en.wikipedia.org/wiki/Orthogonal_Procrustes_problem), [Orthogonalization](https://en.wikipedia.org/wiki/Orthogonalization), [Polar decomposition](https://en.wikipedia.org/wiki/Polar_decomposition), [Golden angle](https://en.wikipedia.org/wiki/Golden_angle), [Fermat's spiral](https://en.wikipedia.org/wiki/Fermat%27s_spiral), [Strassen algorithm](https://en.wikipedia.org/wiki/Strassen_algorithm), [Farkas' lemma](https://en.wikipedia.org/wiki/Farkas%27_lemma), [Landau–Lifshitz–Gilbert equation](https://en.wikipedia.org/wiki/Landau%E2%80%93Lifshitz%E2%80%93Gilbert_equation), [Kuramoto model](https://en.wikipedia.org/wiki/Kuramoto_model), [Hopfield network](https://en.wikipedia.org/wiki/Hopfield_network).

Primary sources linked from the posts (each page loaded):
- [SachekDenis/SpinorMind](https://github.com/SachekDenis/SpinorMind)
- [project-89/coherence-lattice](https://github.com/project-89/coherence-lattice), [project-89/coherence-llm](https://github.com/project-89/coherence-llm), [project-89/llama.cpp-fold](https://github.com/project-89/llama.cpp-fold), [project-89/Foundation](https://github.com/project-89/Foundation)
- [Blackfrost-AI/Ablagent PR #5](https://github.com/Blackfrost-AI/Ablagent/pull/5)
- CORTEX pages: [modular geometric brain](https://jacksonjp0311-gif.github.io/cortex-artificial-cognition/modular-geometric-brain.html), [4-bit plasticity](https://jacksonjp0311-gif.github.io/cortex-artificial-cognition/unified-4bit-plasticity.html), [merge-gguf](https://jacksonjp0311-gif.github.io/cortex-artificial-cognition/merge-gguf.html), [Paper XX](https://jacksonjp0311-gif.github.io/cortex-artificial-cognition/escher-rope-kv-and-brain-diffs.html)
- [mmaaz.ca tensor geometry](https://www.mmaaz.ca/writings/tensorgeometry.html), [openai/math](https://github.com/openai/math)

Files for §14: this file, [analysis/s14_checks.py](analysis/s14_checks.py), [analysis/s14_checks_output.txt](analysis/s14_checks_output.txt), [analysis/s14_diff_out.txt](analysis/s14_diff_out.txt), [sources/x_batch14.json](sources/x_batch14.json), [sources/links14/](sources/links14/) and sources/media/b14_*.
