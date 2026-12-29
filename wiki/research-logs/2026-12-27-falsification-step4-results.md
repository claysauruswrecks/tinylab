---
title: Falsification Suite — Step 4 Results (K3–K10 rewrites)
created: 2026-12-27
updated: 2026-12-28
type: research-log
tags: [transformer, baseline, verified, energy, model, drift]
sources: []
---
# Falsification Suite — Step 4 Results (K3–K10 rewrites)

**Date:** 2026-12-27
**Scope:** Audit fix plan step 4 — K3, K6, K7, K8, K9, K10 rewrites. Steps 1–3 (infrastructure + K0/K1/K2/K4/K5) already committed (`14b5e83`, `0135b38`).
**Commits:** `0bdde04` (code + K3/K6/K7/K8/K9 results); K10 result pending at time of writing.
**Protocol:** all neural tests use the shared corpus (`falsification/data.py`, pg100/2600/2701/1342, 10,669,259 bytes), 256K train / 64K test, overlap 0.0028 (32-byte windows), seed 42, deterministic. K3/K6/K7 share one causal backbone (`falsification/seq_backbone.py`) so the mechanism under test is the only difference between arms.

## Results

| Test | Verdict | Key numbers | Note |
|---|---|---|---|
| K3 integer phase | **KILL** | neural gap 0.4287 bpb; z256 3.3960 vs float 3.8247 | Mechanism WINS; `abs()` criterion is direction-blind — see flag F1 |
| K6 Kerr channels | **KILL** | gap 0.3449 bpb; Kerr 3.4798 @ 329,088 params vs plain 3.8247 @ 377,472 | Mechanism WINS at 0.87x params — see flag F1 |
| K7 Z256 phases | **PASS** | gap 0.0017 bpb (≤ 0.05) | Z256-STE is a drop-in for float phase in the shared backbone |
| K8 rotational fast weight | **PASS** | rotational better by 0.7199 bpb; ‖RᵀR−I‖ = 3.6e-4 vs delta-rule violation 1.3e6 | Holds at 4x length: +0.25 bpb vs delta +0.62 |
| K9 spectral genome | **KILL** | genome +0.1828 bpb worse than matched dense (ratio 0.98) | Clean mechanism failure — see flag F3 |
| K10 resonance pruning | **PASS** | energy beats random by +0.0019 bpb (at 75%; random wins at 25%/50%); all prunings improve bpb by 0.08–0.11 | Weak pass — margin is noise-level; see flag F6 |

## What was fixed per test

**K3** (`k3_integer_phase.py`): fake recurrence → shared causal backbone; repeated-block corpus → real corpus. Math test fixed (flag F2): the old float check accumulated 37/256-of-a-turn in float64 — 37/256 = 37·2⁻⁸ is dyadic, so the accumulation was exact integer arithmetic in disguise and could never drift. New test accumulates 2π·37/256 rad in float32 (the neural arm's actual arithmetic): **int drift 0 (exact, asserted), float32 drift 2.79e-02 rad over 1M steps**. Kill criteria verbatim: `int_drift > 0.01` OR `abs(z256 − float) > 0.05`.

**K6** (`k6_kerr_channels.py`): per-position phase (no cross-time mixing) → shared causal backbone. Two further fixes found during the re-run:
1. The unbounded quadratic feedback `delta = ω + κ·|h|²` diverged to nan (gradient through |h|² grows with |h|; BPTT exploded). Replaced with saturating feedback `delta = ω + κ·a/(1+a)`, a = |h| — bounded in [0,1), monotone, derivative ≤ 1. Same mechanism (amplitude-dependent phase), trainable. **Documented deviation from the plan's literal formula — see flag F4.**
2. Verdict logic: the first re-run printed `PASS` on a nan gap (`kill = gap > 0.1` is False for nan). Now nan-safe: a diverged arm is always KILL, JSON writes `null` + `"diverged": true` instead of invalid `NaN`.

**K7** (`k7_z256_phases.py`): token-independent per-channel phase parameter → shared causal backbone with Z256-STE quantized phase increments (straight-through estimator, since integer phase has no gradient). Result: gap 0.0017 bpb — 8-bit phase quantization is a drop-in for float phase here.

**K8** (`k8_rotational_fast_weight.py`): four audit bugs fixed — `self.lr` was unused (now scales the Cayley generator `A = 0.5·lr·(v yᵀ − y vᵀ)/B`); `k = v = x` (now separate W_k/W_v); `R.data` was a never-reset trained Parameter (now reset per sequence); `abs(gap)` kill (now signed: rotation worse by > 0.02 at train length). Orthogonality check: Cayley rotation keeps ‖RᵀR−I‖ = 3.6e-4; the delta-rule arm's state violates orthogonality by 1.3e6 and drifts 1139 from identity.

**K9** (`k9_spectral_genome.py` — the file `run_all.py` maps to test 9; `k9_ffn.py` is orphaned): untrained pointwise models → the sound `SpectralGenomeLinear` kernel parameterization (damped-cosine kernels, low-rank) inside a causal transformer, at matched stored-parameter budget (genome 81,584 @ d=128 vs dense 83,584 @ d=64, ratio 0.98), real corpus, genuine training. Old contradictory criteria (code's `<0.05` vs docstring's `>0.1`) resolved to a single signed threshold — see flag F3.

**K10** (`k10_resonance_pruning.py`): pruning zeroed only omega/gamma while B/to_d still passed signal (now permanent `mode_mask` zeroes both input and output blocks); real-valued "rotation" was amplitude decay (now complex state with true cos/sin rotation); `abs()` threshold killed improvements (now signed: kill only if 50% pruning degrades by > 0.03, and energy pruning must beat random). `mode_energy`/`prune_mask` now read the model's `n_modes` instead of the module global (the earlier smoke crash was a harness artifact from overriding `N_MODES` after import; verified fixed). Result: baseline 3.3801; energy @25/50/75% = 3.3024/3.2853/3.2672 vs random 3.2923/3.2772/3.2691. Energy beats random only at 75%, by +0.0019 bpb — PASS by the letter of the criterion (best improvement > 0), but the margin is noise-level (flag F6). Every pruning level improves bpb over baseline by 0.08–0.11: on a 256K-token corpus, removing modes regularizes more than it hurts.

## Flags and decisions (need review)

**F1 — K3 and K6 kill in the mechanism-wins direction.** Both tests use `abs(mechanism − control)` gaps with the plan's verbatim thresholds, so a mechanism that is *better* than the control by more than the threshold also kills. K3: z256 beats float by 0.4287. K6: saturating Kerr beats plain by 0.3449 at 0.87x params. Faithful to the plan's wording ("not a drop-in match"), but the direction matters for the port decision: these are not mechanism failures, they are mechanism *differences* — in a favorable direction. Candidate reading: quantized/bounded phase dynamics act as regularizers on small-data byte LMs. Single seed, small corpus — needs a second seed and a larger corpus before anyone builds on it. Criteria were NOT changed (comparability with the plan); flagged instead.

**F2 — K3 math test could not drift.** Fixed as described above. The old `float_drift: 0.0` in the first K3 run was structural, not a measurement.

**F3 — K9 threshold choice.** The original file contradicted itself (code: kill if diff < 0.05; docstring: kill if > 0.1). The rewrite uses one signed criterion: kill if `genome − dense > 0.05` (positive = genome worse). If 0.1 is preferred, the verdict for the actual result (+0.1828) does not change — it kills either way.

**F4 — K6 mechanism deviation.** The plan's literal `κ·amp²` feedback is untrainable as written (diverges). The saturating form `κ·a/(1+a)` preserves the mechanism's qualitative claim (amplitude-dependent phase) and is documented in the module docstring and the results JSON description.

**F5 — `run_all.py` prints "Early exit: Phase 1 killed the hypothesis" but does not exit** (no `break` at line 112–113). Behavior is benign for the planned re-run (K3 kills in Phase 1; a real early exit would skip K4–K10), but the message is misleading. Left unchanged; noted here.

**F6 — K10 passes by a noise-level margin.** Energy pruning beats random by +0.0019 bpb at 75% only; random is better at 25% (−0.0101) and 50% (−0.0081). The criterion ("energy must beat random somewhere") passes, but a 0.002 bpb single-seed margin does not distinguish the methods. Do not build on "energy pruning > random" from this result.

## Suite status after step 4 + step 5 re-run

**All 11 tests re-run with fixed code: 8 PASS, 3 KILL.**
PASS: K0, K1, K2, K4, K5 (`0135b38`), K7, K8, K10 (this step).
KILL: K3, K6, K9 (this step) — K3/K6 in the mechanism-wins direction (flag F1), K9 a clean mechanism failure.

**Step 5 complete:** full `run_all.py` re-run (2026-12-27, commit `a9c8e47`): 11/11 tests executed, 8 passed / 3 killed / 0 errors; `summary.json` matches the individual runs; every metric reproduces exactly (only timing fields differ). `run_all.py` exit code 1 is its expected "killed hypotheses exist" signal, not a failure. Legacy voided-suite JSONs untracked in `1ddd8f3`.

**Port decision input:** the audit's "hold the C/C++ port" condition is lifted for verdict validity. K9 is a genuine mechanism failure (do not port). K3/K6 mechanisms win on one seed/corpus (flag F1) — not portable on this evidence; needs a second seed and a larger corpus first.

**Second-pass update (2026-12-28):** the review's hold on K1 and K5 is resolved — both were genuine criterion defects, now fixed and re-run, and both hypotheses are now KILLed on the merits (K5: skipping via memory confidence costs 6x the kill threshold at 25% skip; K1: no cap beats the uncapped control). Neither is portable. The suite stands at 6 PASS / 5 KILL; the remaining PASSes (K0, K2, K4, K7, K8, K10) were reviewed as clean, with K10's margin noise-level (flag F6).

---

## Review follow-up — second pass (2026-12-28)

An external review of the `a9c8e47` run flagged two of the eight PASS verdicts as invalid: K5 "passed without actually testing anything" and K1 "logged PASS because every arm spiked," while the uncapped arm did better on both average bpb and spike. Both claims were verified against the source and the results JSONs before acting. Both criteria were fixed and re-run.

### Claim 1 — K5 passed without testing anything. VERIFIED.

The routing rule skipped the net only when CountMemory's top next-byte probability exceeded an absolute threshold (0.5–0.9). On English text the memory's top probability has median 0.079, p90 0.23, max 0.66 — the thresholds never fired. Max skip rate across the whole sweep: 0.076% (50 of 65,472 tokens at threshold 0.5; zero above 0.6). `best_config` and `kill_config` were both null and the verdict fell through to PASS (`kill_verdict = kill is not None`). The test never exercised skipping at the 25%/35% rates its own criteria name.

**Fix (two parts).**
1. The sweep now includes percentile cuts of the memory-confidence distribution (p50/p65/p75/p90), which target skip rates directly. The absolute thresholds are kept for comparability with the plan's literal rule.
2. The verdict is now three-way. A run whose max skip rate never reaches the 25% the criteria need is INCONCLUSIVE (exit 2; `run_all.py` maps it to a new "inconclusive" status), never PASS. The vacuous default is gone.

**Result (re-run, seed 42): KILL.** The percentile sweep reaches the target rates exactly. Skipping the net on the most-confident tokens is expensive, not free:

| Config | Skip rate | bpb change vs hybrid (3.3869) |
|---|---|---|
| abs>0.5 … abs>0.9 | 0.0–0.1% | +0.0002 … 0.0000 |
| p90 | 10.0% | +0.0615 |
| p75 | 25.0% | +0.1840 |
| p65 | 35.0% | +0.2885 |
| p50 | 50.0% | +0.4563 |

The plan's kill criterion (≥25% skip at >0.03 bpb loss) fires at every percentile config: +0.184 at 25% skip is 6x the threshold. The "net only needs to think about hard bytes" claim (§12 H3) is falsified — n-gram confidence is not a proxy for easiness; even where the memory is most confident, the net contributes real value. The old PASS was vacuous; this KILL is real.

### Claim 2 — K1's PASS did not test whether decay helps. VERIFIED.

The original criterion was `kill = max_spike <= 0.02` — an existence test ("does any arm spike at the switch?"). Every arm spikes (the domain switch is real), so it always PASSed, even though the uncapped control dominated both capped arms on average bpb (3.0997 vs 3.5874 / 4.0193) AND on spike (0.3761 vs 0.4358 / 0.4409). The computed `recovery_window` was never used by the verdict.

**Fix — directional criterion.** The spike-existence check is kept as a precondition (if no arm spikes, there is no switch shock to forgive and the hypothesis is moot → KILL, as before). On top of it: some capped arm must beat the uncapped control on post-switch adaptation — strictly smaller `max_spike`, OR strictly earlier `recovery_window` with avg bpb within `DECAY_QUALITY_TOL` (0.05) of the control. The second clause matters: recovering faster to a much worse plateau is stabilizing at a lower ceiling, not helping. The verdict fields (`any_spike`, `spike_gain`, `recovery_gain`, `decay_helps`) are recorded in the results JSON.

**Result (re-run, seed 42): KILL.** Numbers reproduce the `a9c8e47` run exactly (deterministic; only timing differs):

| Arm | Avg bpb | Max spike | Recovery window |
|---|---|---|---|
| cap=60 | 4.0193 | 0.4409 | 72 |
| cap=120 | 3.5874 | 0.4358 | 76 |
| cap=inf (control) | 3.0997 | 0.3761 | 76 |

No capped arm beats the control on spike (0.4358/0.4409 > 0.3761). On recovery: cap=120 recovers at the same window as the control; cap=60 recovers earlier (window 72) but its average bpb (4.0193) is far above the control + tolerance — the quality clause correctly rejects it, because faster recovery to a much worse plateau is a lower ceiling, not help. `decay_helps = false` → KILL. The decay hypothesis (§13 H8/J13) is falsified on this corpus: at 50K contexts/order, capping the count table strictly hurts across a topic switch.

### Suite status after the second pass

Full `run_all.py` re-run (2026-12-28, commit `e2e679a`): 11/11 executed, **6 PASS / 5 KILL / 0 inconclusive / 0 errors** (`summary.json` committed). PASS: K0, K2, K4, K7, K8, K10. KILL: K1, K3, K5, K6, K9. The only status changes vs `a9c8e47` are the two fixed tests (K1, K5: passed → killed); every other metric reproduces exactly. `run_all.py` exit code 1 remains the expected "killed hypotheses exist" signal.