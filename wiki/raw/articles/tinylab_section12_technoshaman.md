---
source_url: local ingest (no URL recorded)
ingested: 2026-12-26
sha256: 78ee22b79f8ba4fb73e4a7891730e63ddf8aba4bae228d4d7c9f68aa90a5aa39
---
# §12. Technoshaman path: bolder hypotheses and a falsifiable experiment ladder

*Companion to [tinylab_llm_mechanisms.md](tinylab_llm_mechanisms.md). §11 there reconstructed the most plausible design behind the posts. This document goes further off the trail on purpose: each idea here is bolder and less supported, but each one comes with a cheap test that can kill it. Nothing here has been run inside tinylab, and nothing has been pushed to the repo.*

## 12.0 How to read this

**Evidence labels** (same meaning as in the main report):
- **verified here**: I ran it on this box; the numbers come from [analysis/s12_checks_output.txt](analysis/s12_checks_output.txt).
- **established**: published and replicated work (linked).
- **my inference**: my reasoning from the posts and the literature.
- **speculative**: a guess that fits the hints; no direct evidence.

**Speculation rating** for each hypothesis: **grounded** (close published analogues work), **plausible** (parts are published; the combination is new), **bold** (fits the hints, little support), **wild** (fun, probably wrong, but cheap to test).

**Checks.** [analysis/s12_checks.py](analysis/s12_checks.py) → [output](analysis/s12_checks_output.txt). It uses [analysis/s12_cm.c](analysis/s12_cm.c), a variant of the §11 context-mixing model [analysis/cm_tiny.c](analysis/cm_tiny.c) with growable tables, an optional APM stage and per-byte cost statistics. Text: *War and Peace* ([analysis/pg2600.txt](analysis/pg2600.txt), 3.36 MB), online, bpb reported on the last 10%.

**Starting point (from §11).** A two-speed hybrid:
1. a **fast counting memory**: hashed n-gram tables + match model, updated per byte with no gradients;
2. a **slow neural core**: a ~1.5M-parameter int8 byte model, one block looped K times, norm-free (ω, γ) rotate-and-damp state;
3. a **mixer**: per-byte gated logistic mixing of the two.

Every hypothesis below changes or extends one of these three parts.

**Citations.** Every arXiv ID below was checked against the arXiv API on 2026-12-26 and resolves to the title shown in §12.6. Other URLs were fetched and returned the page named. The two DOIs were followed to the publisher; the publisher pages answered with 403/503 to the fetch, so for those only the DOI redirect is confirmed.

---

## 12.1 The hypotheses

### H1. Two clocks: the memory learns while awake, the net absorbs it while asleep

**Plain English.** The hints are "trained online", a "neural-glial GPU/CPU split" and a sleep/wake schedule ([post](https://x.com/cirnosad/status/2136052010407588256), [post](https://x.com/cirnosad/status/2135372945803686039)). My reading: the counting memory is the fast "hippocampus" that learns every byte. Periodically the system "sleeps". It replays text, distils the memory's predictions into the net (the slow "neocortex") and then frees memory rows the net now predicts on its own. The memory stays small, the net slowly absorbs stable knowledge, and new text is learned instantly.

**Math.** Let p_M be the memory's next-byte distribution and p_N the net's. During sleep, minimise KL(p_M ‖ p_N) on replayed contexts. Then drop a memory row r when the net agrees with it: KL(p_M(·|r) ‖ p_N(·|r)) < ε. The size of the memory is then about the number of contexts the net has not learned yet.

**Why it might work.** This is the complementary-learning-systems idea ([McClelland et al. 1995, DOI 10.1037/0033-295X.102.3.419](https://doi.org/10.1037/0033-295X.102.3.419)). Sleep-like replay reduces forgetting in neural nets ([Tadros et al. 2022, DOI 10.1038/s41467-022-34938-7](https://doi.org/10.1038/s41467-022-34938-7); [2402.10956](https://arxiv.org/abs/2402.10956); [2606.08447](https://arxiv.org/abs/2606.08447)). Dynamic evaluation shows online learning helps LMs ([1709.07432](https://arxiv.org/abs/1709.07432)).

**Check S4 (verified here).** As a proxy for "rows the net already knows", I used a lower-order model. On the first 1 MB of the book, 5,516 order-3 contexts occur at least 8 times. Only 16 of them (0.3%), covering 3.2% of their occurrences, add less than 0.05 bit over their order-2 backoff. So a *simple* backoff absorbs almost nothing. The pruning gain must come from the net knowing much more than an order-2 model. **my inference:** consolidation is only worth it if the net is clearly better than short n-grams on the contexts being pruned.

**Falsification test (laptop).** Train the hybrid on 100 MB. Every 10 MB, run a 2-minute "sleep": replay 1 MB of memory-predicted distributions, distil into the net, and prune rows with KL < 0.05 bit. *Prediction:* the memory shrinks by ≥ 30% with ≤ 0.01 bpb loss. *Kill:* pruned rows < 10%, or bpb rises > 0.02.

**Rating:** plausible.

### H2. Zero-shock memory growth (the table grows like linear hashing)

**Plain English.** "It grows this out as it trains." The memory could start small and double its tables whenever they fill. A new slot copies its parent slot on first touch, so predictions do not change at the instant of growth. This is the memory version of zero-init layer growth.

**Math.** Index = hash(ctx) & mask. Growing doubles mask (one more hash bit). On a miss in the larger table, copy from index & (mask >> 1). This is the idea behind [linear hashing](https://en.wikipedia.org/wiki/Linear_hashing): split buckets as the table fills.

~~~c
uint32_t full = hv & mask;
if (n[full] == 0)                      /* first touch after growth: inherit the parent slot */
    for (uint32_t m = mask >> 1; m >= mask0; m >>= 1)
        if (n[hv & m]) { p[full] = p[hv & m]; n[full] = n[hv & m]; break; }
~~~

**Check S1 (verified here).** On the last 10% of the book:

| Tables | Final size | bpb, last 10% |
|---|---|---|
| fixed | 1.0 MiB | 2.205 |
| fixed | 3.5 MiB | 1.981 |
| fixed | 28 MiB | 1.767 |
| grown from 0.26 MiB, 7 doublings | 28 MiB | 1.817 |
| grown from 1.0 MiB, 5 doublings | 28 MiB | 1.803 |

Growth works mechanically but ends 0.04–0.05 bpb worse than a fixed table of the final size. The likely cause: children inherit their parent's collisions, so early, polluted statistics are copied into many slots. The tables also filled fast; most doublings happened early in the book. **my inference.**

**Falsification test.** Add 8-bit check tags to each slot so inherited rows can be told apart, and copy only when the tag matches. *Prediction:* the gap to a fixed table closes to < 0.01 bpb. *Kill:* the gap stays > 0.02 bpb with tags. Then growth only saves memory early and should be dropped.

**Rating:** grounded (mechanics); the naive version is **already partly falsified here** (0.04–0.05 bpb cost).

### H3. Surprise-routed compute: the net only thinks about hard bytes

**Plain English.** A tiny net cannot be "100x faster" ([post](https://x.com/cirnosad/status/2133524059229130990)) if it runs on every byte. It can be if the memory handles most bytes and the looped net runs, with more loops, only where the memory is unsure.

**Math.** Let s_t = memory entropy (or the mixer's confidence) at byte t. Run the net with K_t = 0 if s_t < τ, else K_t = 1 + ⌊c·s_t⌋ loops. This is adaptive computation time ([1603.08983](https://arxiv.org/abs/1603.08983)), PonderNet ([2107.05407](https://arxiv.org/abs/2107.05407)), Mixture-of-Depths ([2404.02258](https://arxiv.org/abs/2404.02258)) and Mixture-of-Recursions ([2507.10524](https://arxiv.org/abs/2507.10524)), but the router is the memory's own uncertainty rather than a learned gate. [2610.32246](https://arxiv.org/abs/2610.32246) asks whether halting heads really save compute in looped LMs, which is exactly what this test must answer.

**Check S1, cost statistics (verified here).** With 28 MiB of tables, 28.3% of bytes cost < 0.25 bit, 39.3% < 0.5 bit and 51.3% < 1 bit, and the hardest 20% of bytes carry 58.3% of all bits. At 1 MiB the shares are 16.7%, 27.5%, 40.9% and 51.7%. So a bigger memory makes more bytes "easy".

**Falsification test.** In the hybrid, skip the net when the memory's predicted byte has p > 0.8, and use the memory alone. *Prediction:* skip ≥ 35% of bytes for ≤ 0.01 bpb loss. *Kill:* loss > 0.03 bpb at a 25% skip rate.

**Rating:** grounded.

### H4. A different algebra: the core runs in integer phase arithmetic (Z₂₅₆)

**Plain English.** "Different implementation of algebra" may be literal. If every state channel is a unit phasor, it can be stored as an 8-bit angle, a ∈ {0…255}. A rotation is then integer addition mod 256, which is exact forever. Reading out cos/sin is a 256-entry lookup table. So loops never drift, the state is int8 with no quantisation error by construction, and "lossless INT8" (§b4) becomes literally true for the phase part.

**Math.** φ_{t+1} = (φ_t + ω_q + Δ(x_t)) mod 256, with an integer ω_q per channel and an input-driven phase kick Δ. Magnitude (γ) is kept separately, e.g. as a 4-bit log-amplitude. Binding (VSA/FHRR) is also phase addition ([2604.25939](https://arxiv.org/abs/2604.25939)).

**Check S2 (verified here).** One million rotations by 37/256 of a turn: the Z₂₅₆ state is exact. Repeated float32 complex multiplication ends with magnitude 0.9758 (−2.4%) and a 0.0022 rad angle error. Exact rotation removes the need for re-normalisation, at the cost of a 1.4° grid.

**Falsification test.** Train a diagonal complex recurrence (LRU-style, [2303.06349](https://arxiv.org/abs/2303.06349)) byte model of ~1.5M parameters twice: float phases, and phases quantised to 8 bits with a straight-through estimator (magnitudes 4-bit). *Prediction:* within 0.03 bpb. *Kill:* gap > 0.05 bpb.

**Rating:** plausible.

### H5. Kerr channels: amplitude-dependent frequency as the only nonlinearity ("soliton tokens")

**Plain English.** In optics, a strong pulse shifts its own phase (self-phase modulation). With the right balance against dispersion, it forms a soliton that keeps its shape. In a recurrent cell, let each channel rotate faster when its amplitude is larger. Then a linear (ω, γ) recurrence gains a nonlinearity that never blows up, because the nonlinearity only changes phase, never length. Bytes that "matter" become stable, localised packets: soliton tokens.

**Math.** h_t = γ · e^{i(ω + κ·amp(h_{t−1})²)} · h_{t−1} + B x_t. The magnitude still obeys the linear bound amp(h) ≤ max amp(Bx) / (1 − γ), whatever κ is. Coupling neighbouring channels (a fixed stencil, §11 A3) plays the role of dispersion. See [self-phase modulation](https://en.wikipedia.org/wiki/Self-phase_modulation) and the [nonlinear Schrödinger equation](https://en.wikipedia.org/wiki/Nonlinear_Schr%C3%B6dinger_equation). RNNs have been used to model exactly this fibre dynamics ([2004.14126](https://arxiv.org/abs/2004.14126)).

~~~python
h = gam * np.exp(1j * (om + kappa * abs(h)**2)) * h + x_t     # rotate faster when louder; length still bounded
~~~

**Check S5 (verified here).** Feed the same random input x and 2x. With κ = 0 the responses are identical up to scale (cosine 1.000). With κ = 0.05 the cosine is 0.138, and with κ = 0.2 it is 0.036. So amplitude is turned into phase, a strong nonlinearity. The maximum amplitude stayed at 14–16, under the linear bound of 111.

**Falsification test.** Replace the MLP of a small looped byte model with Kerr channel mixing (κ learned per channel, plus a fixed 3-tap channel stencil). Compare with the same model with its MLP at equal parameter count. *Prediction:* within 0.05 bpb at 30% fewer parameters. *Kill:* gap > 0.1 bpb, or training unstable for every κ initialisation.

**Rating:** bold.

### H6. Breathers: two close frequencies give long memory for free

**Plain English.** "Consciousness might be an unstable soliton" ([post](https://x.com/cirnosad/status/2135614657029144992)). The paper's [breather](https://en.wikipedia.org/wiki/Breather) is a two-frequency soliton (§4). Two channels with nearly equal ω produce a slow beat. That gives a long timescale (period 2π/Δω) without pushing γ towards 1, which is the usual hard part of long memory (§5).

**Math.** e^{iω t} + e^{i(ω+Δ)t} has envelope 2·|cos(Δt/2)|, period 2π/Δ. A content signal written into the phase difference survives as long as both channels survive, and is read out by their product.

**Check S6 (verified here).** ω = 1, Δ = 0.02: predicted beat period 314.2 steps; measured 314.2 steps.

**Falsification test.** In the H4/H5 recurrence, tie half the channels into pairs with ω₂ = ω₁ + Δ (Δ learned, initialised log-spaced in [1e-3, 1e-1]). Test bpb and a long-range copy probe (recall a byte 512 positions back). *Prediction:* better copy accuracy at equal parameters. *Kill:* no gain on the probe and no bpb gain > 0.01.

**Rating:** wild.

### H7. Self-updating weights as rotations (LLG on the weights)

**Plain English.** "Self-updating weights" plus the LLG spin picture: let a fast-weight matrix be a rotation that is rotated a little toward each new (key, value) pair. Because it stays a rotation exactly, it can update forever without exploding or fading. This is the weight-space version of the LLG precession step.

**Math.** With the current rotation R, key k and target v: A = ½(v (Rk)ᵀ − (Rk) vᵀ) is skew-symmetric (a "torque"), and R ← Cay(ηA)·R, where Cay(X) = (I − X/2)⁻¹(I + X/2). This is a Riemannian gradient step for orthogonal Procrustes; its cousins are [Oja's rule](https://en.wikipedia.org/wiki/Oja%27s_rule) and orthogonal RNN parametrisations (expRNN, §11).

~~~python
y = R @ k; A = 0.5 * (np.outer(v, y) - np.outer(y, v))          # torque that turns R k toward v
R = np.linalg.solve(I - eta * A / 2, I + eta * A / 2) @ R          # exact rotation update
~~~

**Check S3 (verified here).** Learning an unknown 16×16 rotation from 3,000 noisy pairs: error ‖R − R_true‖ falls 5.87 → 4.21 → 0.178 → 0.176 (steps 0, 100, 1000, 2999), and ‖RᵀR − I‖ stays ≤ 9e-14. The delta rule on the same stream ends at 0.271 and is no longer orthogonal (‖SᵀS − I‖ = 0.43). When the true map is a rotation, the rotation memory is more accurate and keeps its structure. It cannot store a non-orthogonal map; that is the trade-off.

**Falsification test.** In the core, replace the delta-rule memory (§c2) by H7 for half of the heads. *Prediction:* equal bpb and better stability at long context (no norm drift past 4× training length). *Kill:* bpb worse by > 0.02 at training length.

**Rating:** plausible.

### H8. Spectral genome: weights generated from a few modes

**Plain English.** The "spectroscopy" posts may run backwards too. Instead of finding analytic structure after training, train only a small "genome" (a few (ω, γ) kernels plus low-rank factors per matrix) and generate the full weights from it. Then 1.55M stored numbers could describe a much larger effective net.

**Math.** W = Σ_m a_m·C(k_{ω_m, γ_m}) + U Vᵀ, where C(k) is a circulant of the damped-cosine kernel k_j = γ^j cos(ω j). Parameters per n×n matrix: 3M + 2nr instead of n².

**Why it might work.** Hypernetworks ([1609.09106](https://arxiv.org/abs/1609.09106)); most weights are predictable from a few ([1306.0543](https://arxiv.org/abs/1306.0543)); training in a compressed weight space ([2112.15545](https://arxiv.org/abs/2112.15545)); transformers trained in cosine-coefficient space ([2604.04440](https://arxiv.org/abs/2604.04440)). §11 R9 showed recovery of such structure on synthetic data only.

**Falsification test.** For a 4-layer byte model at width 512, parameterise each matrix as 16 kernels + rank 16 (about 17k parameters instead of 262k). Compare with a dense model at the same *stored* parameter count (narrower). *Prediction:* the genome model wins by ≥ 0.03 bpb. *Kill:* it loses, or ties at more compute.

**Rating:** bold.

### H9. Resonance pruning: prune modes, not weights

**Plain English.** If the core is a bank of (ω, γ) modes, prune whole modes whose contribution is small. "Spectroscopy" is then a pruning method: look at the spectrum, cut the weak lines.

**Math.** For channel m, energy E_m = (readout weight)² · mean(amp(h_m)²). Fast-decaying modes (small γ) and weak modes go first. Fit the layer-to-layer map with DMD (Koopman, [2611.29113](https://arxiv.org/abs/2611.29113)) to find modes of a trained net. Compare with magnitude/lottery pruning ([1803.03635](https://arxiv.org/abs/1803.03635)) and movement pruning ([2005.07683](https://arxiv.org/abs/2005.07683)).

**Falsification test.** Train a 1.5M (ω, γ) core; prune 25/50/75% of channels by E_m versus at random; fine-tune 500 steps each. *Prediction:* E_m-pruning keeps bpb within 0.03 at 50%. *Kill:* E_m is no better than random pruning.

**Rating:** plausible.

### H10. No attention at all: mixer + memory + oscillators replace it

**Plain English.** The boldest version of "better than transformers": the per-byte mixer is the attention. Exact recall of earlier text comes from the match model and the hashed memory. Smooth context comes from the (ω, γ) recurrence. The mixer picks between them per byte. No softmax over the past.

**Math.** p(x_t) = σ(Σ_i w_i(c_t)·logit_i), with inputs {n-gram orders, match model, net}. Weights w_i are chosen by a small context c_t (partial byte, memory confidence, loop index) and updated online. This is PAQ-style context mixing (§11 E1) with a neural input; the closest published framing is "Language Modeling Is Compression" ([2309.10668](https://arxiv.org/abs/2309.10668)). Engram shows hashed lookup is a separate axis of capacity at scale ([2601.07372](https://arxiv.org/abs/2601.07372)).

**Falsification test.** Same byte data and the same total budget (2.7M net parameters + 32 MiB table, counted): (a) tinylab's CompositionV3 at 2.7M; (b) CompositionV3 + the same hashed memory + mixer; (c) the attention-free hybrid. *Prediction:* (c) is within 0.03 bpb of (b) at ≥ 3× less compute per byte. *Kill:* (b) beats (c) by > 0.05 bpb. Then attention still matters at this size.

**Rating:** bold.

### H11. Folding by synchrony: tokens that phase-lock merge

**Plain English.** whyarethis's Fold-KV merges old tokens into bins (§9.6), and AKOrN binds units by phase (§11 B2). Combined: let tokens whose oscillator phases lock (a Kuramoto cluster) fold into one state, so the context compresses itself by meaning, not by position.

**Math.** Kuramoto order parameter of a candidate group, r = amp(mean e^{iθ_j}) (§5, §9.6 B4). Fold the group when r > 0.95 into its mean key/value with multiplicity (§9.6). AKOrN ([2410.13821](https://arxiv.org/abs/2410.13821)); attention by synchronization ([2606.12059](https://arxiv.org/abs/2606.12059)).

**Falsification test.** Only relevant if long context is a goal. On a 32K passkey + decoy harness, compare phase-lock folding with fixed dyadic bins at the same active memory. *Prediction:* better recall at equal memory. *Kill:* no better than dyadic bins.

**Rating:** wild.

---

## 12.2 Summary of hypotheses

| # | Hypothesis | Rating | Check here | Kill criterion |
|---|---|---|---|---|
| H1 | Two clocks: memory learns awake, net absorbs it in sleep | plausible | S4: only 0.3% of order-3 rows redundant vs order-2 | pruned rows < 10% or bpb +0.02 |
| H2 | Zero-shock memory growth (copy-on-miss doubling) | grounded; naive form partly falsified | S1: grown 1.80–1.82 vs fixed 1.77 bpb | gap > 0.02 bpb even with check tags |
| H3 | Surprise-routed compute | grounded | S1: 39% of bytes < 0.5 bit; hardest 20% carry 58% of bits | > 0.03 bpb loss at 25% skip |
| H4 | Z₂₅₆ integer phase algebra | plausible | S2: exact vs float32 magnitude 0.976 after 1M steps | 8-bit phases > 0.05 bpb worse |
| H5 | Kerr channels as the only nonlinearity | bold | S5: cosine(x, 2x) 1.000 → 0.138 at κ = 0.05, bounded | > 0.1 bpb worse than MLP at equal params |
| H6 | Breather pairs for long memory | wild | S6: beat period 314.2 = 2π/Δ | no gain on 512-back copy probe |
| H7 | Rotational self-updating weights | plausible | S3: error 0.176 vs delta 0.271; orthogonal to 1e-13 | bpb > 0.02 worse at training length |
| H8 | Spectral genome weights | bold | none new (§11 R9 synthetic) | loses to an equal-storage dense model |
| H9 | Resonance pruning | plausible | none new | no better than random pruning |
| H10 | No attention: mixer + memory + oscillators | bold | none new (§11 R1 memory-only numbers) | transformer + memory beats it by > 0.05 |
| H11 | Folding by synchrony | wild | none new | no better than dyadic bins |

---

## 12.3 The blaze path (each rung decides the next)

**Setting.** Data: the first 100 MB of enwik8 (or a books subset), held-out last 5 MB, raw bytes. Hardware: one laptop GPU with 8 GB (e.g. RTX 4060/4070 class) or an M-series Mac. FLOP estimate for a model with N parameters on D bytes: 6·N·D. For N = 1.5M and D = 100M that is 9e14 FLOPs, roughly 10–40 minutes at a realistic 1–2 TFLOP/s for tiny models. The counting memory runs on the CPU at about 3 MB/s in [cm_tiny.c](analysis/cm_tiny.c), so 100 MB takes about 35 s.

**Mapping onto tinylab** (local clone [tinylab_src/](tinylab_src/), read-only here; never push):
- hashed memory: extend tinylab/model/lookup_ffn.py (it already has hashed embeddings, arXiv [2403.07221](https://arxiv.org/abs/2403.07221)) with an n-gram count table that emits byte logits;
- (ω, γ) core: a complex diagonal variant beside tinylab/model/ssd.py (Mamba-3 SSD), inside tinylab/model/loop_block.py;
- loop counts and routing: tinylab/model/depth_sampler.py and tinylab/model/mor_router.py (Mixture-of-Recursions);
- easy-token masking already exists in tinylab/model/hapax.py (induction-predictable tokens, [2511.05743](https://arxiv.org/abs/2511.05743)); H3 is its inference-time twin;
- growing expert bank: tinylab/model/moe.py has grow(); H2-style function-preserving growth fits there;
- configs: new YAML files under experiments/, run through the existing train CLI and Makefile targets.

| Rung | Experiment | Budget | Go if | Else |
|---|---|---|---|---|
| R0 | Memory only: cm_tiny-style mixer, 32 MiB, on the 100 MB | 1 CPU min, 40 MiB RAM | always (sets the bar, expected ~1.7–1.9 bpb) | — |
| R1 | Net only: tinylab CompositionV3 at ~1.5M and 2.7M params, bytes | 9e14–1.6e15 FLOPs, ~30–60 min, < 2 GB GPU | always (second bar) | — |
| R2 | Hybrid: R1 net + R0 memory + logistic mixer (H10 b) | as R1 + 1 CPU min | hybrid ≤ min(R0, R1) − 0.05 bpb | stop: bet 1 of §11 is dead; write it up |
| R3 | Surprise routing (H3) on the R2 hybrid | inference only, minutes | ≥ 35% skip at ≤ 0.01 bpb | keep the net on every byte |
| R4 | Core swap: (ω, γ) complex recurrence instead of SSD; then + Kerr (H5) + breather pairs (H6) | 3 runs × R1 budget | any variant ≥ 0.02 bpb better at equal params | keep SSD; drop H5/H6 |
| R5 | Z₂₅₆ phases (H4) on the best R4 core | 1 × R1 | gap ≤ 0.03 bpb | keep float phases |
| R6 | Rotational fast weights (H7) vs delta memory | 2 × R1 | equal bpb and no drift at 4× length | keep delta rule |
| R7 | Growth: memory tags (H2) and net growth 2→4 layers | 2 × R1 | growth saves ≥ 30% compute at equal bpb | train at full size |
| R8 | Sleep consolidation (H1) + resonance pruning (H9) | 2 × R1 + sleeps | memory −30% and net −50% channels at ≤ 0.02 bpb | keep the full memory |
| R9 | Attention-free hybrid (H10 c) vs R2 | 1 × R1 | within 0.03 bpb at ≥ 3× less compute/byte | keep attention |
| R10 | Spectral genome (H8) | 2 × R1 | beats equal-storage dense by ≥ 0.03 | drop |
| R11 | Folding by synchrony (H11) | long-context harness, hours | better recall than dyadic bins | drop |

Total if every rung runs: about 15–20 × R1, i.e. one or two days on one laptop GPU. The ladder is ordered so that the first three rungs (under 2 hours) decide whether the rest is worth doing.

**What to log in every run.** Held-out bpb; total stored bytes (net + memory, counted); FLOPs per byte; share of bytes where the net ran; for loops, bpb at K = 1…4; seed (at least 2 seeds for any claimed gain under 0.03 bpb).

---

## 12.4 Minimal code shapes (not drop-in)

Mixer input from the memory and the net, per bit (the §11 E1 mixer with a neural input):

~~~python
inputs = np.array([logit_order0, logit_order1, ..., logit_match, logit_net, 0.3])  # all in log-odds
p = 1 / (1 + np.exp(-(w[c0] @ inputs)))      # weight set chosen by the partial byte c0
w[c0] += lr * (bit - p) * inputs             # learns while predicting
~~~

Surprise router (H3):

~~~python
if mem_top_prob > 0.8: logits = mem_logits             # easy byte: memory alone
else: logits = mix(mem_logits, net(x, K=1 + int(c * mem_entropy)))
~~~

Phase core step (H4 + H5), integer phases with a lookup table:

~~~python
phase = (phase + omega_q + kick(x_t) + (kappa_q * amp_q**2 >> 8)) & 255   # Z_256 arithmetic
re, im = COS[phase] * amp, SIN[phase] * amp                                  # 256-entry tables
~~~

---

## 12.5 What would change my mind fastest

- If R2 fails (the hybrid is not ≥ 0.05 bpb better than both halves), the core of §11 and of most of §12 is wrong, and the "1.55 MB" result needs a different explanation.
- If R4 shows plain SSD ≥ every (ω, γ) variant, the physics flavour is decoration and the gains (if any) come from the memory and the mixer.
- If R3 cannot skip ≥ 25% of bytes cheaply, "100× faster" claims cannot come from routing.

---

## 12.6 References (verified)

arXiv (all resolved on 2026-12-26):
- [1603.08983](https://arxiv.org/abs/1603.08983) Adaptive Computation Time for Recurrent Neural Networks
- [2107.05407](https://arxiv.org/abs/2107.05407) PonderNet: Learning to Ponder
- [2404.02258](https://arxiv.org/abs/2404.02258) Mixture-of-Depths
- [2507.10524](https://arxiv.org/abs/2507.10524) Mixture-of-Recursions
- [2610.32246](https://arxiv.org/abs/2610.32246) Do Halting Heads Really Save Compute in Looped Language Models?
- [2603.01914](https://arxiv.org/abs/2603.01914) AdaPonderLM: Gated Pondering Language Models with Token-Wise Adaptive Depth
- [1609.09106](https://arxiv.org/abs/1609.09106) HyperNetworks
- [1306.0543](https://arxiv.org/abs/1306.0543) Predicting Parameters in Deep Learning
- [2112.15545](https://arxiv.org/abs/2112.15545) Training and Generating Neural Networks in Compressed Weight Space
- [2604.04440](https://arxiv.org/abs/2604.04440) Training Transformers in Cosine Coefficient Space
- [1803.03635](https://arxiv.org/abs/1803.03635) The Lottery Ticket Hypothesis
- [2005.07683](https://arxiv.org/abs/2005.07683) Movement Pruning
- [2004.14126](https://arxiv.org/abs/2004.14126) Predicting ultrafast nonlinear dynamics in fibre optics with a recurrent neural network
- [2402.10956](https://arxiv.org/abs/2402.10956) Sleep-Like Unsupervised Replay Improves Performance when Data are Limited or Unbalanced
- [2606.08447](https://arxiv.org/abs/2606.08447) Not Just After One: Sleep-Inspired Replay Prevents Catastrophic Forgetting After Sequential Tasks
- [2303.06349](https://arxiv.org/abs/2303.06349) Resurrecting Recurrent Neural Networks for Long Sequences (LRU)
- [1807.03819](https://arxiv.org/abs/1807.03819) Universal Transformers
- [2604.25939](https://arxiv.org/abs/2604.25939) How Much Precision Does FHRR Need?
- [2410.13821](https://arxiv.org/abs/2410.13821) Artificial Kuramoto Oscillatory Neurons
- [2606.12059](https://arxiv.org/abs/2606.12059) Attention by Synchronization in Coupled Oscillator Networks
- [1709.07432](https://arxiv.org/abs/1709.07432) Dynamic Evaluation of Neural Sequence Models
- [2601.07372](https://arxiv.org/abs/2601.07372) Conditional Memory via Scalable Lookup (Engram)
- [2305.02869](https://arxiv.org/abs/2305.02869) Masked Structural Growth
- [2611.29113](https://arxiv.org/abs/2611.29113) Decoding Transformer Dynamics via Koopman Subspaces
- [2309.10668](https://arxiv.org/abs/2309.10668) Language Modeling Is Compression
- [2403.07221](https://arxiv.org/abs/2403.07221) LookupFFN (used by tinylab)
- [2511.05743](https://arxiv.org/abs/2511.05743) In-Context Learning Beyond Copying (tinylab's Hapax reference)

Other sources:
- McClelland, McNaughton & O'Reilly 1995, complementary learning systems: [DOI 10.1037/0033-295X.102.3.419](https://doi.org/10.1037/0033-295X.102.3.419) (DOI redirect confirmed; publisher page returned 403 to the fetch)
- Tadros et al. 2022, sleep-like replay: [DOI 10.1038/s41467-022-34938-7](https://doi.org/10.1038/s41467-022-34938-7) (DOI redirect confirmed; publisher page returned 503 to the fetch)
- [Linear hashing](https://en.wikipedia.org/wiki/Linear_hashing), [Self-phase modulation](https://en.wikipedia.org/wiki/Self-phase_modulation), [Nonlinear Schrödinger equation](https://en.wikipedia.org/wiki/Nonlinear_Schr%C3%B6dinger_equation), [Breather](https://en.wikipedia.org/wiki/Breather), [Oja's rule](https://en.wikipedia.org/wiki/Oja%27s_rule) (Wikipedia)
- [Secondary estimation, from PPMZ SEE to PAQ APM](http://cbloomrants.blogspot.com/2018/05/secondary-estimation-from-ppmz-see-to.html) (cbloom rants): the APM stage tested in S1 (gain < 0.003 bpb here)
- [Large Text Compression Benchmark](http://mattmahoney.net/dc/text.html); [Vals AI, A Language Model Built by Hand](https://www.vals.ai/research/hand-built-language-model); [NVIDIA Dory2.0](https://research.nvidia.com/labs/nemotron/dory2.0/)
- Posts: [cirnosad 2136052010407588256](https://x.com/cirnosad/status/2136052010407588256), [2135372945803686039](https://x.com/cirnosad/status/2135372945803686039), [2133524059229130990](https://x.com/cirnosad/status/2133524059229130990), [2135614657029144992](https://x.com/cirnosad/status/2135614657029144992)

Files for §12: [tinylab_section12_technoshaman.md](tinylab_section12_technoshaman.md) (this file), [analysis/s12_checks.py](analysis/s12_checks.py), [analysis/s12_cm.c](analysis/s12_cm.c), [analysis/s12_checks_output.txt](analysis/s12_checks_output.txt).
