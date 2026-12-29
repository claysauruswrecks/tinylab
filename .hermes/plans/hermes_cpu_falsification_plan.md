# Hermes plan: CPU falsification round 2 (Phase 0 fixes + K11–K34)

**For:** Hermes (coding agent) · **Written by:** BIGDAWG, 2026-12-28 · **Repo state read:** `origin/master` @ `7d3f18a` (the last falsification change is `1ddd8f3`, and the result JSONs are from the `a9c8e47` full run).
**Scope:** CPU only, offline after the Gutenberg cache is filled, and only new or changed files under `falsification/` plus one research log in `wiki/research-logs/`. Don't edit `tinylab/model/`; import from it read-only.
**Style:** same as the existing suite. One `kNN_slug.py` per test, a `main()`, a `results/kNN_slug.json`, and a verdict exit code that [run_all.py](https://github.com/claysauruswrecks/tinylab/blob/master/falsification/run_all.py) understands. Match the conventions of [the first plan](https://github.com/claysauruswrecks/tinylab/blob/master/.hermes/plans/cpu-falsification-plan.md) and the 2026-12-27 logs ([audit verification](https://github.com/claysauruswrecks/tinylab/blob/master/wiki/research-logs/2026-12-27-falsification-audit-verification.md), [step-4 results](https://github.com/claysauruswrecks/tinylab/blob/master/wiki/research-logs/2026-12-27-falsification-step4-results.md), [final results (void banner)](https://github.com/claysauruswrecks/tinylab/blob/master/wiki/research-logs/2026-12-27-falsification-suite-final-results.md)).

Every number in this plan was checked against the repo files or our report files. Thresholds marked **(plan choice)** are mine; every other threshold comes from the report section cited next to it.

---

## 0. TL;DR for Hermes

1. **Phase 0 (do first, about 12 CPU-h):** add a shared `harness.py` with three seeds, a paired noise rule and three verdicts (PASS / KILL / INCONCLUSIVE). Add exit code 3 to `run_all.py`. Fix the verdict logic of K1, K2, K3, K5, K6, K8 and K10. Rerun K0–K10 with 3 seeds and a 1 MiB neural option.
2. **Phase 1 (about 6 CPU-h): the decisions tinylab needs next.**
   - K19: context-selected PAQ mixer vs K4's scalar gate.
   - K20: J6 spinor core vs positional phase core.
   - K13: V9 replay vs patch, as stated in the report.
   - K21 and K22: J1 tag-checked growth and the J2 doorkeeper.
   - K12: V7 decay sweep.
   - K11: V8 exact ℤₙ organs.
   - K34: online / dynamic evaluation.
3. **Phases 2–3 (about 27 CPU-h):** every other UNTESTED CPU-feasible hypothesis from §11–§14, 24 new tests in all (K11–K34).
4. **IDs:** K11–K18 reuse the [§14.5 rung names](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section14_survival.md#145-new-rungs-for-the-cpu-ladder-continuing-133) with the same meaning. K19–K34 are new. The §13 ladder's own "K0–K10" are called **§13-K0…§13-K10** in this document so they never clash with repo IDs.

---

## 1. Where the suite stands (verified from `falsification/results/*.json`)

All runs used seed 42 only, the shared corpus of 10,669,259 bytes, and for neural tests 256 KiB train / 64 KiB test with 32-byte-window overlap 0.0028.

| Repo test | File | Logged verdict | Key numbers | What is actually wrong |
|---|---|---|---|---|
| K0 memory baseline | [`falsification/k0_memory_baseline.py`](https://github.com/claysauruswrecks/tinylab/blob/master/falsification/k0_memory_baseline.py) | PASS | order-5 hashed n-gram **1.8904 bpb @ 33.54 MiB** (order 4: 1.9796 @ 11.18 MiB); kill line 2.0 | nothing major; deterministic, so "seeds" must be corpus rotations |
| K1 count-cap decay | [`falsification/k1_count_cap_decay.py`](https://github.com/claysauruswrecks/tinylab/blob/master/falsification/k1_count_cap_decay.py) | PASS | avg bpb on domain B: cap=60 **4.0193**, cap=120 **3.5874**, cap=∞ **3.0997**; spikes 0.4409 / 0.4358 / 0.3761 | the PASS rule (`kill = max_spike <= 0.02`) only asks whether a spike exists. **Uncapped wins.** This should be a KILL of "decay helps" |
| K2 replay vs patch | [`falsification/k2_replay_vs_patch.py`](https://github.com/claysauruswrecks/tinylab/blob/master/falsification/k2_replay_vs_patch.py) | PASS (60.9×) | best replay order-2 2.9879 bpb @ 172,048 B vs best patch ctx-4 3.5905 @ 10,485,740 B; `quality_comparable: false` | ratio taken at **unequal** quality. At equal quality, `replay_order_4` and `patch_ctx_4` are both 3.590502904029294 bpb, at 2,484,566 B vs 10,485,740 B = **4.22×, under the 10× bar**. The identical bpb also shows both arms are the same predictor stored two ways, so K2 does not test [§14 V9](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section14_survival.md#v9-for-a-counting-memory-the-text-is-the-patch) as written |
| K3 integer phase | [`falsification/k3_integer_phase.py`](https://github.com/claysauruswrecks/tinylab/blob/master/falsification/k3_integer_phase.py) | KILL | math: int drift 0, float32 drift 2.79e-2 rad over 1M steps; neural: z256 **3.3960** vs float **3.8247** | `abs()` gap: it killed a mechanism that **won by 0.4287** |
| K4 hybrid | [`falsification/k4_hybrid.py`](https://github.com/claysauruswrecks/tinylab/blob/master/falsification/k4_hybrid.py) | PASS | memory-only 5.2280, net-only 2.9304, hybrid **2.5674** (gain 0.3630), gate α (net weight) 0.0909, net 952,064 params | memory fit on only 256 KiB (5.23 bpb, while K0 gets 1.89 with the full train split), so the [§11.0](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_llm_mechanisms.md#110-the-reconstruction-in-one-paragraph) operating point (strong memory + small net) is untested |
| K5 surprise routing | [`falsification/k5_surprise_routing.py`](https://github.com/claysauruswrecks/tinylab/blob/master/falsification/k5_surprise_routing.py) | PASS | max skip **0.076 %** (50 of 65,472 tokens at threshold 0.5; 0 at 0.7–0.9); `best_config` = `kill_config` = null | PASS by default. Root cause: `CountMemory.predict` ([`falsification/memory_model.py`](https://github.com/claysauruswrecks/tinylab/blob/master/falsification/memory_model.py)) mixes all orders, including order 0, and adds smoothing, so its top-1 probability almost never passes 0.5 |
| K6 Kerr channels | [`falsification/k6_kerr_channels.py`](https://github.com/claysauruswrecks/tinylab/blob/master/falsification/k6_kerr_channels.py) | KILL | Kerr **3.4798** @ 329,088 params vs plain **3.8247** @ 377,472 (ratio 0.872) | `abs()` gap: killed a mechanism that **won by 0.3449**. Uses saturating feedback κ·a/(1+a) (flag F4). [§12 H5](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section12_technoshaman.md#h5-kerr-channels-amplitude-dependent-frequency-as-the-only-nonlinearity-soliton-tokens) asked for 30 % fewer params; this run used 12.8 % fewer |
| K7 Z256 phases | [`falsification/k7_z256_phases.py`](https://github.com/claysauruswrecks/tinylab/blob/master/falsification/k7_z256_phases.py) | PASS | gap **0.0017** bpb (Z256-STE 3.8230 vs float 3.8247) | single seed only |
| K8 rotational fast weight | [`falsification/k8_rotational_fast_weight.py`](https://github.com/claysauruswrecks/tinylab/blob/master/falsification/k8_rotational_fast_weight.py) | PASS | rotation **3.6027** vs delta **4.3226**; at 4× length 3.8547 vs 4.9432; delta state ‖RᵀR−I‖ 1.29e6 | **new finding:** the delta arm is an unstable baseline. Keys are not L2-normalised and there is no β gate, so the state blew up. Both arms also update the state through `self.R.data`, so no gradient flows through the fast-weight state (slow weights never learn to *write*) |
| K9 spectral genome | [`falsification/k9_spectral_genome.py`](https://github.com/claysauruswrecks/tinylab/blob/master/falsification/k9_spectral_genome.py) | KILL | genome 3.6518 @ 81,584 vs dense 3.4690 @ 83,584 (+0.1828) | clean kill; only seeds are missing |
| K10 resonance pruning | [`falsification/k10_resonance_pruning.py`](https://github.com/claysauruswrecks/tinylab/blob/master/falsification/k10_resonance_pruning.py) | PASS | baseline 3.3801; energy vs random: 25 % 3.3024 vs 3.2923, 50 % 3.2853 vs 3.2772, 75 % 3.2672 vs 3.2691 | energy beats random only at 75 %, by 0.0019 (noise level, flag F6), and loses at 25 % and 50 %. Every pruning level *improves* on the baseline, which points to an overfit/undertrained baseline at 256 KiB |

Other facts that matter for the plan:
- Every neural test uses `train = corpus[:256K]` and `test = corpus[256K:320K]`. Because `load_corpus(100, 2600, 2701, 1342)` starts with Shakespeare, **all neural train and test text is early Shakespeare.**
- Eight **orphan files** are not in `run_all.TESTS` but still claim K-IDs: `k10_architecture.py`, `k2_table_size_scaling.py`, `k3_order_comparison.py`, `k5_ssd_only.py`, `k6_lstm_vs_ssd.py`, `k7_position_encoding.py`, `k8_dropout.py` and `k9_ffn.py`.
- Docstring citations are wrong in four places:
  - K1 cites "§13 H8 (J13)", but decay is [§14 V7](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section14_survival.md#v7-living-bonds-are-mostly-forgetting).
  - K2 cites "§13 H12 / V9", but §13 has no H12.
  - K7 cites "§14 K11", but §14's K11 is V8.
  - K10 cites "§12 H10, §14 K13", but resonance pruning is [§12 H9](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section12_technoshaman.md#h9-resonance-pruning-prune-modes-not-weights) and §14's K13 is V9.
- The archive already holds the C context mixers our report checks used:
  - [`archive/scratch-grokbot-research/code/cm_tiny.c`](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/code/cm_tiny.c)
  - [`archive/scratch-grokbot-research/code/s12_cm.c`](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/code/s12_cm.c)
  - [`archive/scratch-grokbot-research/code/s13_cm.c`](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/code/s13_cm.c) (growth modes, 8-bit tags, doorkeeper, dual rate, extra contexts, `MATCH2`, `LLG_R`, `DIFF`, and a mixer whose weight set is chosen by the partial byte)
  - [`archive/scratch-grokbot-research/code/s13_popcount.c`](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/code/s13_popcount.c)
  
  Reuse these for the memory-side tests instead of the slow pure-Python `CountMemory`.
- Thread count: the suite hard-codes 12 threads. Our audit box has 8 cores. Read the count from `os.cpu_count()` and log it.

---

## 2. ID namespaces (read once, then use repo IDs only)

| Namespace | Where | Meaning in this plan |
|---|---|---|
| Repo **K0–K10** | `falsification/k0…k10_*.py` | unchanged |
| §12 ladder **R0–R11** | [§12.3](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section12_technoshaman.md#123-the-blaze-path-each-rung-decides-the-next) | cited as "§12 R#" |
| Old Hermes plan **R0–R10** | `.hermes/plans/cpu-falsification-plan.md` | rung labels for repo K0–K10; retired |
| §13 ladder **K0–K10** | [§13.3](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section13_deep_jungle.md#133-cpu-only-experiment-ladder-each-rung-decides-the-next) | cited as **§13-K#**. Example: §13-K7 = "spinor core J6 vs positional phase core, ≥ 0.03 bpb", which is repo **K20**, not repo K7 |
| §14 ladder **K11–K18** | [§14.5](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section14_survival.md#145-new-rungs-for-the-cpu-ladder-continuing-133) | **adopted as repo IDs with the same meaning** (K11 = V8 … K18 = V6) |
| New **K19–K34** | this plan | the rest of the untested items |

---

## 3. Coverage map (every hypothesis → status)

Status key:
- **TESTED**: a repo test covers it (verdict and caveat given).
- **KILLED-§13**: our own CPU check in §13 already falsified the simple form.
- **OUT**: out of scope for a CPU falsification suite.
- **UNTESTED**: nothing covers it yet; the new test ID is given.

| ID | Hypothesis | Status | Evidence / where | Action |
|---|---|---|---|---|
| [§11 bet 1](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_llm_mechanisms.md#119-the-five-bets-most-likely-to-explain-the-reported-results-ranked) | hashed CM memory does most of the work | TESTED K0 PASS | 1.8904 bpb @ 33.54 MiB < 2.0 | Phase 0: corpus-rotation seeds |
| [§11 two-speed hybrid](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_llm_mechanisms.md#110-the-reconstruction-in-one-paragraph) | memory + net + mixer beats both | TESTED K4 PASS (weak memory) | hybrid 2.5674 vs net 2.9304; memory fit on 256 KiB | Phase 0: **K4-big** (memory fit on full train) |
| [§11.8 step 4](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_llm_mechanisms.md#118-minimal-v0-recipe-for-a-local-model-to-follow), [§12.4](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section12_technoshaman.md#124-minimal-code-shapes-not-drop-in), [§1.5](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_llm_mechanisms.md#15-most-likely-full-recipe-reconstruction) | PAQ mixer with context-selected weights | UNTESTED | K4 uses one scalar gate | **K19** |
| [§11.8 step 8](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_llm_mechanisms.md#118-minimal-v0-recipe-for-a-local-model-to-follow), [§11 bet 2](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_llm_mechanisms.md#119-the-five-bets-most-likely-to-explain-the-reported-results-ranked) | online phase: memory keeps counting + dynamic eval | UNTESTED | — | **K34** |
| [§11.8 step 5](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_llm_mechanisms.md#118-minimal-v0-recipe-for-a-local-model-to-follow), [§11 bet 5](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_llm_mechanisms.md#119-the-five-bets-most-likely-to-explain-the-reported-results-ranked) | function-preserving depth/loop growth; bpb at K = 1…4 | UNTESTED | — | **K32** |
| [§11.8 step 7](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_llm_mechanisms.md#118-minimal-v0-recipe-for-a-local-model-to-follow) | post-training "spectroscopy" (circulant + low-rank replacement) | UNTESTED (K9 only tests a genome trained from scratch) | — | **K33** |
| [§11.8 step 6](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_llm_mechanisms.md#118-minimal-v0-recipe-for-a-local-model-to-follow) | distillation from a larger byte model | OUT | needs a teacher model; not a mechanism claim | none |
| [§11.8 step 3](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_llm_mechanisms.md#118-minimal-v0-recipe-for-a-local-model-to-follow) | delta memory with surprise-gated β | partly (K8 delta arm, no β, unstable) | — | Phase 0 K8 fix + optional arm in **K18** |
| [§12 H1](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section12_technoshaman.md#h1-two-clocks-the-memory-learns-while-awake-the-net-absorbs-it-while-asleep) | two clocks: sleep consolidation | UNTESTED | report check S4 only | **K28** |
| [§12 H2](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section12_technoshaman.md#h2-zero-shock-memory-growth-the-table-grows-like-linear-hashing) | zero-shock memory growth | memory side → J1 (our check S1: naive +0.04–0.05 bpb); net side UNTESTED | — | **K21** (memory), **K32** (net) |
| [§12 H3](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section12_technoshaman.md#h3-surprise-routed-compute-the-net-only-thinks-about-hard-bytes) | surprise-routed compute | TESTED K5, **invalid PASS** | max skip 0.076 % | Phase 0 K5 fix |
| [§12 H4](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section12_technoshaman.md#h4-a-different-algebra-the-core-runs-in-integer-phase-arithmetic-z₂₅₆) | Z₂₅₆ integer phases | TESTED K3 (math PASS; neural "KILL" in the mechanism-wins direction) + K7 PASS (0.0017) | 4-bit magnitudes untested | Phase 0 signed gap + seeds; 4-bit magnitudes in **K17** |
| [§12 H5](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section12_technoshaman.md#h5-kerr-channels-amplitude-dependent-frequency-as-the-only-nonlinearity-soliton-tokens) | Kerr channels | TESTED K6 "KILL" in the wins direction | 0.872 param ratio, not 0.70 | Phase 0 signed gap + 0.70 arm |
| [§12 H6](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section12_technoshaman.md#h6-breathers-two-close-frequencies-give-long-memory-for-free) | breather pairs, long memory | UNTESTED | report check S6 only | **K29** |
| [§12 H7](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section12_technoshaman.md#h7-self-updating-weights-as-rotations-llg-on-the-weights) | rotational fast weights | TESTED K8 PASS (**weak baseline**) | delta arm unstable | Phase 0 K8 fix |
| [§12 H8](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section12_technoshaman.md#h8-spectral-genome-weights-generated-from-a-few-modes) | spectral genome | TESTED K9 KILL | +0.1828 bpb | Phase 0 seeds only |
| [§12 H9](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section12_technoshaman.md#h9-resonance-pruning-prune-modes-not-weights) | resonance pruning | TESTED K10 PASS (noise-level) | +0.0019 at 75 % only | Phase 0 seeds + 1 MiB |
| [§12 H10](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section12_technoshaman.md#h10-no-attention-at-all-mixer--memory--oscillators-replace-it) | no attention: mixer + memory + oscillators | UNTESTED | — | **K30** |
| [§12 H11](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section12_technoshaman.md#h11-folding-by-synchrony-tokens-that-phase-lock-merge) | folding by synchrony | OUT (deferred) | needs a 32K passkey + decoy harness; rated wild; only matters for long context | revisit after K16 |
| [§13 J1](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section13_deep_jungle.md#j1-growth-that-forgets-its-parents-the-rescue-of-12-h2) | growth that forgets its parents (tags) | UNTESTED in repo | §13 C1: tag-checked copy +0.0005 | **K21** |
| [§13 J2](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section13_deep_jungle.md#j2-a-doorkeeper-the-memory-learns-what-is-worth-remembering) | doorkeeper admission | UNTESTED in repo | §13 C2: −0.032 @ 5 MiB, −0.015 @ 42 MiB | **K22** |
| [§13 J3](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section13_deep_jungle.md#j3-two-clocks-inside-every-slot-dual-rate-counters) | dual-rate counters per slot | **KILLED-§13** | C3: about 0.02 worse at equal memory | optional rescue **K31** |
| [§13 J4](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section13_deep_jungle.md#j4-oscillator-phase-contexts-a-physical-hash-of-the-long-past) | oscillator-phase contexts | **KILLED-§13** | C4: ≤ 0.0012 gain (kill < 0.005 met) | none |
| [§13 J5](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section13_deep_jungle.md#j5-entropy-patches-the-net-thinks-once-per-patch-not-once-per-byte) | entropy patches | UNTESTED | C5: τ = 3 bits → 24.9 % boundaries, 67.1 % of bits | **K25** |
| [§13 J6](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section13_deep_jungle.md#j6-spinor-core-su2-states-in-integers-order-aware-for-free) | integer SU(2) spinor core | UNTESTED | helpers only: [`falsification/su2_phases.py`](https://github.com/claysauruswrecks/tinylab/blob/master/falsification/su2_phases.py), [`falsification/spinor_mechanisms.py`](https://github.com/claysauruswrecks/tinylab/blob/master/falsification/spinor_mechanisms.py) (Cayley on S², LLG step, norm check). C6: 4-gram merge **0.069 %** (SU(2), 8 bit) vs **45.8 %** (Z₂₅₆ phase sum) | **K20** |
| [§13 J7](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section13_deep_jungle.md#j7-a-bit-sliced-core-xnor-and-popcount-instead-of-floats) | XNOR-popcount core | UNTESTED | C7: 25× faster, 32× smaller | **K26** |
| [§13 J8](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section13_deep_jungle.md#j8-a-phase-reservoir-with-an-online-readout-no-backprop-through-time) | phase reservoir + online readout | UNTESTED | helper `PhaseReservoir` in [`falsification/complex_oscillators.py`](https://github.com/claysauruswrecks/tinylab/blob/master/falsification/complex_oscillators.py); C9: 3.521 → 3.308 | **K24** |
| [§13 J9](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section13_deep_jungle.md#j9-split-self-updating-weights-by-job-rotations-for-maps-delta-rule-for-facts) | rotations for maps, delta for facts | UNTESTED | C10 | **K18** |
| [§13 J10](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section13_deep_jungle.md#j10-llg-mixer-mixer-weights-that-precess-on-a-sphere) | LLG sphere mixer | **KILLED-§13** | C8: +0.0006 to +0.003 (worse) | none |
| [§13 J11](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section13_deep_jungle.md#j11-many-solitons-several-match-pointers-at-once) | several match pointers | **KILLED-§13** (simple form) | C11: +0.019 @ 4 MiB (worse) | optional rescue **K31** |
| [§13 J12](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section13_deep_jungle.md#j12-a-logic-core-tsetlin-clauses-instead-of-matrix-math) | Tsetlin logic core | UNTESTED | not run | **K27** |
| [§13 J13](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section13_deep_jungle.md#j13-grow-sideways-not-longer-add-sparse-contexts-as-the-model-learns) | sideways growth with sparse contexts | UNTESTED | C4 control: skip context −0.0137 @ 4 MiB | **K23** |
| [§14 V1](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section14_survival.md#v1-multipole-bins-an-olog-t-long-memory-for-the-slow-core) | multipole bins | UNTESTED | helper `MultipoleBins` in [`falsification/advanced_mechanisms.py`](https://github.com/claysauruswrecks/tinylab/blob/master/falsification/advanced_mechanisms.py) | **K16** |
| [§14 V2](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section14_survival.md#v2-integer-weights-that-learn-online-without-a-float-master-copy-error-feedback) | int weights + error-feedback residual | UNTESTED | helpers in [`falsification/quantization.py`](https://github.com/claysauruswrecks/tinylab/blob/master/falsification/quantization.py); Q1: 0.922 vs fp32 0.978 | **K14** |
| [§14 V3](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section14_survival.md#v3-write-new-skills-into-quiet-directions) | quiet-direction writes | UNTESTED | Q2 | **K15** |
| [§14 V4](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section14_survival.md#v4-golden-twisted-polar-codes-for-2d-state-pairs) | golden/spiral 2D codes | UNTESTED | E1 | **K17** |
| [§14 V5](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section14_survival.md#v5-remove-the-dc-part-before-quantising-anything) | remove DC before quantising | UNTESTED | helper `mean_center_keys_for_quantization` | **K17** |
| [§14 V6](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section14_survival.md#v6-use-rotations-only-when-the-map-is-a-rotation) | ridge by default, rotation when orthogonal | UNTESTED | W1 | **K18** |
| [§14 V7](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section14_survival.md#v7-living-bonds-are-mostly-forgetting) | living bonds = forgetting | PARTIAL via K1 (caps 60/120/∞ on `CountMemory`; uncapped best) | no cap 30/255, no exponential decay, no "first 100 KB after switch" metric | Phase 0 K1 fix + **K12** |
| [§14 V8](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section14_survival.md#v8-exact-algebra-organs-as-mixer-inputs) | exact ℤₙ organs as mixer inputs | UNTESTED | Z1 | **K11** |
| [§14 V9](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section14_survival.md#v9-for-a-counting-memory-the-text-is-the-patch) | for a counting memory, the text is the patch | **not tested as stated** (K2 tests something else) | D1: 33.6 KB of text changed 5.86 % of a 24 MiB table | **K13** |

Count: 24 new tests (K11–K34). Two items are OUT (H11 deferred, §11 distillation). Four are already KILLED-§13 (J3, J4, J10, J11); J3 and J11 get one optional rescue test (K31), as the §13 ladder (§13-K10) suggests.

---
## 4. Phase 0a — shared infrastructure (build before any new test)

### 4.1 `falsification/harness.py` (new): seeds, noise rule, verdict, JSON, exit

Rules every test follows:
- **Seeds:** neural tests run seeds **42, 43, 44**. Memory/C tests are deterministic, so their three "seeds" are **corpus rotations**: book orders (100, 2600, 2701, 1342), (2600, 2701, 1342, 100) and (2701, 1342, 100, 2600). The scored tail is then different text each time.
- **Paired noise rule:** for each seed s, the gain is g_s = bpb_baseline − bpb_treatment (positive means the treatment is better). The effect counts as **above noise** only if all g_s have the same sign **and** |mean g| > 2 · std(g) / √n.
- **Three verdicts:**
  - PASS (exit 0) when the mean gain reaches the PASS threshold and is above noise.
  - KILL (exit 1) when the mean gain is below the KILL threshold, an arm diverges, or a metric is NaN/inf.
  - INCONCLUSIVE (exit **3**) otherwise.
  
  Keep the old boolean `"kill"` field for back-compatibility.

~~~python
# falsification/harness.py — shape, not drop-in
SEEDS = (42, 43, 44)
EXIT = {"PASS": 0, "KILL": 1, "INCONCLUSIVE": 3}

def paired_gain(base: list[float], treat: list[float]) -> dict:
    g = [b - t for b, t in zip(base, treat, strict=True)]        # >0 = treatment better (lower bpb)
    m = statistics.fmean(g)
    s = statistics.stdev(g) if len(g) > 1 else float("inf")
    same = all(x > 0 for x in g) or all(x < 0 for x in g)
    return {"gains": g, "mean": m, "std": s,
            "above_noise": same and abs(m) > 2 * s / math.sqrt(len(g))}

def decide(gain: dict, pass_at: float, kill_below: float) -> tuple[str, str]:
    if not all(math.isfinite(x) for x in gain["gains"]):
        return "KILL", "non-finite metric (diverged arm)"
    if gain["mean"] >= pass_at and gain["above_noise"]:
        return "PASS", f"mean gain {gain['mean']:+.4f} >= {pass_at} and above noise"
    if gain["mean"] < kill_below:
        return "KILL", f"mean gain {gain['mean']:+.4f} < {kill_below}"
    return "INCONCLUSIVE", f"mean gain {gain['mean']:+.4f}, noise rule {gain['above_noise']}"

def finish(name: str, payload: dict, verdict: str, reason: str) -> NoReturn:
    payload |= {"verdict": verdict, "verdict_reason": reason, "kill": verdict == "KILL",
                "git_commit": git_sha(), "cpu_threads": torch.get_num_threads()}
    (RESULTS / f"{name}.json").write_text(json.dumps(payload, indent=2, allow_nan=False))
    print(f"\n  VERDICT: {verdict} — {reason}")
    sys.exit(EXIT[verdict])
~~~

`allow_nan=False` makes a NaN crash the run instead of being written into the JSON (the K6 NaN-PASS bug). Also add hygiene helpers that every test calls:
- `assert_split(train, test)`: `train is not test`, `len(test) > 0`, `overlap_fraction(train, test) < 0.01`, and the value is logged.
- `assert_causal(model)`: change byte t+1 of an input and check that the logits at positions ≤ t don't change (max abs diff < 1e-6).
- `assert_mixing(model)`: change byte t−5 and check that logits at t **do** change (diff > 1e-4). This guards against the audit's "zero sequence mixing" bug.
- `count_params(model)` and `param_ratio`; `memory_bytes` for tables.
- `corpus_sha256(bytes)`.

### 4.2 `run_all.py` changes

- `TESTS`: add 11–34. `PHASES`: "Phase 0 (re-runs)", "Phase 1", "Phase 2", "Phase 3", matching §7 below.
- Map exit 3 to `"inconclusive"`. Print it, and count it as neither passed nor killed.
- **A test that returns from `main()` without `sys.exit` is an ERROR, not a PASS.** Today `run_test` returns normally and the test gets logged as passed; that is exactly how K2 lied to the harness before the audit.
- Fix flag F5: either `break` on the Phase 1 early exit or delete the message.
- Title: "K0 through K34". Put verdict counts for all three states in `summary.json`.
- Move the eight orphan `k*_*.py` files to `falsification/legacy/` so no two files claim one K-ID.

### 4.3 Memory harness for the C tests: `falsification/cm/` (new)

- Copy [`archive/scratch-grokbot-research/code/s13_cm.c`](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/code/s13_cm.c) to `falsification/cm/cm_harness.c`. Compile it on first use with `cc -O2 -o cm_harness cm_harness.c -lm`, cache the binary, and log the `cc --version` line.
- Keep its CLI: `FILE NBYTES BUDGET GROW START TAGS DOOR DUAL EXTRA HOLDOUT`. Add new features as environment flags, the same way `MATCH2`, `LLG_R` and `DIFF` already work.
- Add one machine-readable last line, `RESULT {json}`, with bpb_tail, bytes_scored, table_bytes, elapsed_s and the flags.
- The Python wrapper `falsification/cm/cm.py` writes the corpus from `data.py` to `data/cache/<sha>.bin`, runs the binary, parses `RESULT`, and checks the return code.
- **Protocol (compression-standard, prequential):** stream the whole corpus and score bpb on the last 10 % (`HOLDOUT 0.1`, as in the §13 checks). Every byte is predicted before it is learned. That is valid held-out scoring for an online learner, but it must be **identical across arms**.
- Log `overlap_fraction(head, tail)` anyway. The tail of the default rotation is the end of Moby Dick plus Pride and Prejudice.

### 4.4 Data additions in [`falsification/data.py`](https://github.com/claysauruswrecks/tinylab/blob/master/falsification/data.py)

- `load_code_corpus(max_bytes=8 MiB)`: concatenate the sorted `*.py` files under `sysconfig.get_paths()["stdlib"]`, separated by `\n\n`. Log the Python version and the sha256.
  - Use the stdlib, **not** tinylab's own code, which changes with every commit.
  - K11, K12 and K15 need this for a code domain.
- `neural_split(train_bytes, test_bytes, offset=0)`: the current slicing, plus an optional **out-of-book test slice** (64 KiB taken 1 MiB into War and Peace). Report both slices. Verdicts use the in-book slice, so results stay comparable to K0–K10.
- Training sizes:
  - **Smoke:** 256 KiB train, 1 seed. Used only to debug.
  - **Verdict:** **1 MiB** train, 3 seeds.
  - **Confirm:** 4 MiB train, 2 seeds, only for a PASS that is about to be ported.
  
  Memory tests always use the full stream.

### 4.5 Checkpoints

K17, K25, K30 and K33 reuse trained nets. Add `--save-ckpt` to the K4/K19 and K7 training paths, writing to `falsification/results/ckpt/<test>_<seed>.pt` (add it to `.gitignore`), and log the sha256 of each checkpoint in the JSON.

### 4.6 Required JSON fields for every test (old and new)

`test, description, covers (e.g. ["§13 J6", "§13-K7"]), seeds, train_bytes, test_bytes, corpus_sha256, overlap_fraction, arms: {name: {per_seed_bpb, mean_bpb, std_bpb, n_params | memory_bytes, flops_per_byte?}}, param_ratio | byte_ratio, gain (paired_gain output), thresholds: {pass_at, kill_below}, verdict, verdict_reason, kill, git_commit, cpu_threads, elapsed_s`.

---

## 5. Phase 0b — fixes to existing tests (exact criterion changes)

Each fix is a small diff in the existing file. Rerun K0–K10 with 3 seeds at 256 KiB (for comparability with `a9c8e47`), then at 1 MiB for K3, K4, K6, K7, K8 and K10.

| Test | Current rule (verified in code) | New rule | Notes |
|---|---|---|---|
| **K1** | `kill = max_spike <= 0.02` (a spike in *any* arm passes) | Arms cap = 30, 60, 120, 255, ∞. Gain = avg_bpb(∞) − avg_bpb(best cap) over domain B. **PASS** if gain ≥ 0.005 (plan choice) and above noise; **KILL** if every capped arm's avg bpb ≥ the uncapped arm's (today: 3.5874 and 4.0193 vs 3.0997 → **KILL**); otherwise INCONCLUSIVE. Report spike existence, but it is not the verdict. | Seeds = the switch pairs Shakespeare→novels, novels→Shakespeare and War and Peace→code (K12 does the full V7 sweep). Note: `CountMemory` eviction at 50,000 contexts is itself a forgetting mechanism, which confounds the caps. Log evictions per window. |
| **K2** | ratio taken at the best replay vs the closest patch; `quality_comparable` is only reported | Compare **only at equal quality**: pairs with abs(bpb_replay − bpb_patch) ≤ 0.01. **PASS** if storage ratio ≥ 10× at equal quality; **KILL** if no equal-quality pair reaches 10×. With today's numbers that is 4.22× (order 4 vs ctx 4) → **KILL**. If no equal-quality pair exists → INCONCLUSIVE. Also compress both with `lzma` (preset 9) and report the compressed ratio. | Rename the description to "count-table vs raw-context storage at equal quality". It does **not** test V9 (K13 does). Note that replay bpb gets worse with order (2.99 → 3.59 → 5.41 for orders 2/4/6), which means the high orders have no backoff. Report this; don't fix it here. |
| **K3** | `gap = abs(z256 − float)`; `neural_kill = gap > 0.05` | Signed gap = bpb_z256 − bpb_float. Neural **KILL** if mean gap > +0.05 (Z256 worse). PASS if the mean gap is ≤ +0.03 (the [§12 H4](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section12_technoshaman.md#h4-a-different-algebra-the-core-runs-in-integer-phase-arithmetic-z₂₅₆) prediction). INCONCLUSIVE in between. The math part is unchanged (int drift must be exactly 0). | Today's −0.4287 would be a PASS. Add an "int256 magnitude 4-bit" arm (the H4 spec says magnitudes are 4-bit) and report it. |
| **K4** | memory fit on 256 KiB; scalar gate | Unchanged rule (hybrid ≤ best single − 0.05 to PASS; KILL if the hybrid is worse than the best single). Add **K4-big**: `HashNGramBaseline(order=5)` fit on the **full train split (10.4 MB)**, net trained on 1 MiB. Report both. | K4-big is the §11 operating point: the memory sees all text and the net sees what the CPU allows. It is also the baseline for K19, K30 and K34. Watch the hybrid's gain shrink when the memory gets strong; that is the real question. |
| **K5** | PASS when `kill_config is None` (null when nothing is skipped) | (1) Use a calibrated, confident memory: the K4-big memory, or `cm.py` probabilities, **not** `CountMemory(smoothing=1.0)`. (2) Besides fixed thresholds 0.5–0.99, route by **quantile**: skip the q % most confident bytes, q ∈ {10, 25, 35, 50}, so the skip rate is controlled. (3) Baseline = the learned K4/K19 mixer, not a 0.5/0.5 average. Verdict: **PASS** if some config skips ≥ 35 % with Δbpb ≤ +0.01 (above noise); **KILL** if at 25 % skip the best config loses > 0.03; **INCONCLUSIVE** if the skip rate never reaches 25 %. Never PASS by default. | Name the field `skip_pct` (today's `skip_rate` is a percentage). Log net FLOPs saved = skip share × net FLOPs per byte. |
| **K6** | `gap = abs(kerr − plain)`; `kill = diverged or not gap <= 0.1` | Signed gap = bpb_kerr − bpb_plain. **KILL** if diverged or mean gap > +0.1. **PASS** if mean gap ≤ +0.05 at param ratio ≤ 0.70 (the [§12 H5](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section12_technoshaman.md#h5-kerr-channels-amplitude-dependent-frequency-as-the-only-nonlinearity-soliton-tokens) prediction). Otherwise INCONCLUSIVE. Add an arm with param ratio 0.70 (narrower Kerr) next to today's 0.872. | Keep the saturating form (flag F4) and say so in the JSON. Today's −0.3449 at 0.872 would be INCONCLUSIVE until the 0.70 arm runs. |
| **K7** | `kill = gap > 0.05` (already signed) | Unchanged thresholds; 3 seeds; PASS needs mean gap ≤ 0.03 ([§12 H4](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section12_technoshaman.md#h4-a-different-algebra-the-core-runs-in-integer-phase-arithmetic-z₂₅₆)), KILL > 0.05, INCONCLUSIVE in between. | — |
| **K8** | `kill = gap > 0.02` (signed), against an unstable delta arm | Fix the **baseline** first: L2-normalise keys, β_t = σ(w_β·x_t) ∈ (0, 1), S ← S + β_t (v_t − S k_t) k_tᵀ, S₀ = 0. Let gradients flow through the state (out-of-place updates, no `.data`), in **both** arms. Rule: KILL if rotation is worse by > 0.02 at training length; PASS if it is within 0.02 or better **and** its 4×-length degradation is smaller than delta's. | Drop "orthogonality violation" as a delta-arm metric (a delta memory is not supposed to be orthogonal). Report ‖S‖ drift instead. This test may flip, because today's 0.72 margin is against a blown-up baseline. |
| **K9** | `kill = gap > 0.05` (signed) | Unchanged; 3 seeds. | Lowest priority rerun. |
| **K10** | PASS if energy beats random *anywhere* (best_improvement > 0) | Per seed, gain_50 = bpb_random@50 % − bpb_energy@50 %. **PASS** if the mean gain_50 ≥ 0.005 (plan choice) and above noise, and energy@50 % is within 0.03 of the unpruned baseline ([§12 H9](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section12_technoshaman.md#h9-resonance-pruning-prune-modes-not-weights)). **KILL** if the mean gain_50 < 0.001. Else INCONCLUSIVE. Run at 1 MiB. | At 256 KiB every pruning *improved* bpb by 0.08–0.11, so the baseline is overfit. A 1 MiB run fixes the baseline before judging the pruning. |
| all | `SEED = 42` only | 3 seeds via `harness.SEEDS`; mean ± std in the JSON; verdict via `decide()` | — |
| docstrings | wrong section citations (§1) | Fix the citations: K1 → V7, K2 → "storage at equal quality" (and V9 → K13), K7 → H4, K10 → H9 | — |

---
## 6. New tests (Phase 1–3)

Template for every spec:
- **Covers:** the report hypothesis.
- **Hypothesis:** one sentence.
- **Arms:** baseline vs treatment, with the budget match.
- **Data:** what text and how much.
- **Metric:** what gets scored.
- **Verdict:** the PASS / KILL thresholds.
- **CPU:** expected time.
- **File:** the new file name.
- **Notes & pitfalls:** implementation details and traps.
- **Outcome → tinylab:** what each result means.

"Gain" always means bpb_baseline − bpb_treatment, averaged over 3 seeds with the noise rule from §4.1. CPU-hours are estimates for the 12-core machine, scaled from measured runs (K4 173 s, K3 405 s, K6 473 s, K7 435 s, K8 121 s, K9 236 s, K10 1,174 s at 256 KiB and one seed). Multiply by about 1.5 on an 8-core box.

### Phase 1 — decides what goes into tinylab next

#### K19 — Context-selected PAQ mixer vs K4 scalar gate
- **Covers:** [§11.8 step 4](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_llm_mechanisms.md#118-minimal-v0-recipe-for-a-local-model-to-follow), [§12.4](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section12_technoshaman.md#124-minimal-code-shapes-not-drop-in) (mixer shape), [§1.5](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_llm_mechanisms.md#15-most-likely-full-recipe-reconstruction). This is the mixer half of the §11 two-speed hybrid.
- **Hypothesis:** a mixer whose weight set is picked by a small context beats K4's single learned gate by ≥ 0.01 bpb, with the same net and the same memory.
- **Arms (same net checkpoint, same memory, same data):**
  - **A** K4 gate: `α·net_logits + (1−α)·mem_logits`.
  - **B** log-linear mixer with context-selected weights: `logits = Σ_i w[c, i] · log p_i + b[c]`.
    - Inputs p_i: the net, the memory's per-order distributions for orders 1–5, and the order-0 distribution.
    - Context c: (highest memory order with ≥ 2 counts, 0–5) × (class of the last byte: lower, upper, digit, space, newline, punctuation, other) = 42 weight sets.
    - Trained jointly with the net, or on a frozen net for speed.
  - **C** B plus online updates at test time: one SGD step on w after each byte is scored (prequential).
  
  Mixer parameters (42 × 8 floats) are counted, but they are negligible next to 952,064.
- **Data:** K4-big setup. The memory is fit on the full train split, the net trains on 1 MiB, and the test is 64 KiB. Also run the "weak memory" setting (memory fit on the same 1 MiB) and report it; the verdict uses the strong setting.
- **Metric:** test bpb.
- **Verdict:** gain = bpb_A − min(bpb_B, bpb_C). **PASS ≥ 0.01** and above noise. **KILL < 0.005** (plan choice). INCONCLUSIVE in between, which also means don't port.
- **CPU:** about 1.5 h (3 seeds × one net training; the mixers are cheap).
- **File:** `k19_context_mixer.py`.
- **Notes & pitfalls:**
  - Alignment: memory inputs at position t use bytes ≤ t to predict t+1, exactly like the net (K4 audit bug #3).
  - Floor every p_i at 1e-6 and renormalise before `log`.
  - Initialise `w[c] = [1, 0, …]` on the net input, plus a small value on the memory, so B starts at the net-only solution.
  - Don't let C see the target before scoring it.
  - Bit-level PAQ mixing (stretch/squash per bit, weights chosen by the partial byte, as in `s13_cm.c`) is the faithful form. If B and C are both INCONCLUSIVE, add it as arm D before calling KILL.
- **Outcome → tinylab:** PASS: the new hybrid model file uses a context-selected mixer. KILL: keep the scalar gate (simpler C port).

~~~python
# arm B, shape only
c = order_hit[t] * 7 + byte_class[x[t]]                      # [B, T] int in [0, 42)
inp = torch.stack([net_logp, *mem_logp_by_order], dim=-1)    # [B, T, 256, n_in], all log-probs
logits = (inp * W[c].unsqueeze(-2)).sum(-1) + bias[c].unsqueeze(-1)
loss = F.cross_entropy(logits.reshape(-1, 256), y.reshape(-1))   # all positions
~~~

#### K20 — J6 integer SU(2) spinor core vs positional complex-phase core
- **Covers:** [§13 J6](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section13_deep_jungle.md#j6-spinor-core-su2-states-in-integers-order-aware-for-free) = §13-K7. This is **not** repo K7.
- **Hypothesis (math part):** a product of unit quaternions is order-aware, so it keeps distinct 4-grams apart, while a commutative phase sum merges them.
- **Hypothesis (neural part):** that order-awareness makes a quaternion core ≥ 0.03 bpb better than a positional complex-phase core at equal parameters.
- **Part 1 — math gate:**
  - On the shared corpus's distinct 4-grams, compute the **merge rate**: the share of distinct 4-grams whose code collides with another distinct 4-gram. Codes:
    - (a) Z₂₅₆ phase sum: 4 channels, random integer phase per byte.
    - (b) SU(2) product of random unit quaternions per byte, quantised to 8 bits per component.
    - (c) the same at 6 bits.
    - (d) affine Z₂₅₆ (odd multiplier per step), as a control.
  - Our check on War and Peace (C6, 60,985 distinct 4-grams): 64.1 % share a byte multiset with another 4-gram; phase sum merges **45.8 %**; SU(2) 8-bit **0.069 %**; 6-bit 4.7 %; affine 0.002 %.
  - **Gate:** KILL the order-awareness claim if SU(2)-8bit merge ≥ 0.1 × the phase-sum merge rate (plan choice). The corpus is about 3× larger than the book, so expect somewhat higher rates for all codes.
  - Use `qmul` from [`falsification/su2_phases.py`](https://github.com/claysauruswrecks/tinylab/blob/master/falsification/su2_phases.py), but **not** `compare_collision_rates`: it samples random sequences, not corpus 4-grams.
- **Part 2 — neural arms (equal parameters):**
  - **Q (spinor):** C_q = 64 quaternion channels. Each byte has a learned 3-vector per channel, turned into a unit quaternion by the exponential map. The state is s_t = s_{t−1} ⊗ q(x_t), starting at the identity, reset every 64-byte chunk like `seq_backbone`. A linear readout maps the 4·C_q components to 256 logits. Params: 256·64·3 + 4·64·256 + 256 = **114,944**.
  - **P (positional phase):** h_t = γ ⊙ e^{iω} ⊙ h_{t−1} + e^{iφ(x_t)}, with learned φ per byte and channel and learned ω, γ per channel (γ = σ(·)). The readout maps [Re h; Im h] to 256 logits. C_p = 149 gives 256·149 + 2·149 + 2·149·256 + 256 = **114,986** params (ratio 1.0004).
  - Also report P at C_p = 64 (the literal J6 wording "64 complex channels"), but don't use it for the verdict.
  - Optional: a third arm with a quaternion mode inside `seq_backbone.PhaseBlock` (`mode="quat"`) against `"plain"`, to test the mechanism inside the shared causal backbone.
- **Data:** 1 MiB train / 64 KiB test, 3 seeds (J6 asked for 10 MB; use 4 MiB to confirm a PASS).
- **Metric:** test bpb.
- **Verdict:** gain = bpb_P − bpb_Q. **PASS ≥ 0.03** and above noise ([§13 J6](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section13_deep_jungle.md#j6-spinor-core-su2-states-in-integers-order-aware-for-free) prediction). **KILL if gain < 0.01** (within 0.01, or worse). INCONCLUSIVE in between; per §13-K7 that means "keep complex phases".
- **CPU:** about 2 h. The math part takes minutes.
- **File:** `k20_spinor_core.py`.
- **Notes & pitfalls:**
  - The Hamilton product must be out-of-place, so gradients flow through it.
  - Check the norm: ‖s_t‖ − 1 < 1e-5 after 64 steps (fp32), and log it.
  - Run `assert_mixing`: a pure product **is** order-aware, while a pure phase sum without ω would not be. The P arm's e^{iω} rotation is what makes it positional; confirm with `assert_mixing` on both arms.
  - Both readouts are linear, on purpose: the test is about the state algebra, not the depth.
- **Outcome → tinylab:**
  - PASS: a quaternion state is worth a `mode` in the new model's looped core.
  - KILL: order-awareness can come from the cheap affine/positional form, and "spinor" in the posts is branding. Keep complex phases.

~~~python
def qmul(a, b):                     # [..., 4] Hamilton product (non-commutative, norm-preserving)
    w1, x1, y1, z1 = a.unbind(-1); w2, x2, y2, z2 = b.unbind(-1)
    return torch.stack((w1*w2 - x1*x2 - y1*y2 - z1*z2, w1*x2 + x1*w2 + y1*z2 - z1*y2,
                        w1*y2 - x1*z2 + y1*w2 + z1*x2, w1*z2 + x1*y2 - y1*x2 + z1*w2), -1)
def exp_quat(v):                    # v: [..., 3] -> unit quaternion
    th = v.norm(dim=-1, keepdim=True).clamp_min(1e-8)
    return torch.cat((th.cos(), th.sin() * v / th), -1)
s = s.new_zeros(B, C, 4); s[..., 0] = 1
for t in range(T):
    s = qmul(s, exp_quat(V[x[:, t]]))          # V: Parameter [256, C, 3]
    feats.append(s.reshape(B, -1))
~~~

#### K13 — V9: replay the text instead of shipping a table patch
- **Covers:** [§14 V9](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section14_survival.md#v9-for-a-counting-memory-the-text-is-the-patch), §14 rung K13 (the same ID).
- **Hypothesis:** for a counting memory, the new text, compressed, is ≥ 10× smaller than a compressed diff of the table it changes, and replaying it rebuilds the table exactly.
- **Arms:**
  - Patch = `lzma` (preset 9) of sorted (slot index delta, new value) pairs for every changed slot.
  - Replay = `lzma` of the new text. Rebuild by streaming it into a copy of S0.
- **Data:** S0 = the cm table after the corpus minus its last 1 MiB. New text = 33.6 KB, 336 KB and 1 MiB from the tail (the D1 sizes plus V9's 1 MB). Use a 24 MiB table to match D1.
- **Metric:** byte sizes; replay wall time; whether the rebuild is bit-exact (sha256 of all tables after replay == after the original run).
- **Verdict:** **PASS** if compressed replay ≤ compressed patch / 10 at 1 MiB, replay takes < 2 s, and the rebuild is bit-exact. **KILL** if the compressed patch ≤ the compressed text ([§14 V9](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section14_survival.md#v9-for-a-counting-memory-the-text-is-the-patch) kill). INCONCLUSIVE otherwise. A rebuild that is not bit-exact is always KILL.
- **CPU:** about 0.2 h.
- **File:** `k13_replay_text_patch.py` (uses `cm.py` with `DIFF=1` plus a new `DUMP=path` flag that writes the tables).
- **Pitfalls:**
  - Determinism needs a fixed hash seed and no time-based state in the C code; check it by running twice.
  - Count the match-model table and mixer weights in "state", not only the count tables.
- **Outcome → tinylab:** PASS: the memory's checkpoint/update format is "base table + text log". Weight diffs are only for the net.

#### K21 — J1: tag-checked growth that forgets its parents
- **Covers:** [§13 J1](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section13_deep_jungle.md#j1-growth-that-forgets-its-parents-the-rescue-of-12-h2), §13-K1, and the memory side of [§12 H2](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section12_technoshaman.md#h2-zero-shock-memory-growth-the-table-grows-like-linear-hashing).
- **Hypothesis:** growing the tables 1 → 32 MiB by doubling, with 8-bit check tags and copy-only-on-tag-match, ends within 0.005 bpb of a fixed tagged table of the final size.
- **Arms (all `cm.py`):**
  - fixed tagged 32 MiB (GROW 0, TAGS 1);
  - naive copy (GROW 1);
  - tag-checked copy (GROW 2, TAGS 1);
  - no inheritance (GROW 3).
  
  Equal final memory.
- **Data:** the full corpus stream, 3 rotations, tail 10 %.
- **Verdict:** gap = bpb_grow2 − bpb_fixed. **PASS if gap ≤ 0.005** (§13-K1). **KILL if gap > 0.01** ([§13 J1](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section13_deep_jungle.md#j1-growth-that-forgets-its-parents-the-rescue-of-12-h2) kill rule). INCONCLUSIVE in between.
- **Reference (C1, War and Peace):** naive +0.0356, no inheritance +0.0038, tag-checked +0.0005.
- **CPU:** about 0.3 h.
- **File:** `k21_tagged_growth.py`.
- **Pitfall:** at 10.7 MB the tables may stop filling before 32 MiB. Log the doubling positions and the fill share; if no doubling happens after 25 % of the stream, report INCONCLUSIVE.
- **Outcome:** PASS: the memory can start small and grow (a "grows as it learns" mechanism that costs nothing).

#### K22 — J2: doorkeeper admission at equal memory
- **Covers:** [§13 J2](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section13_deep_jungle.md#j2-a-doorkeeper-the-memory-learns-what-is-worth-remembering).
- **Hypothesis:** a TinyLFU-style doorkeeper (admit a context into a tagged slot only on its second sighting) beats tags alone by ≥ 0.005 bpb at equal total memory.
- **Arms:** TAGS 1 vs TAGS 1 + DOOR 1, at 4, 8 and 32 MiB. The doorkeeper's bit array is counted in the budget.
- **Verdict:** **PASS** if gain ≥ 0.005 at ≥ 1 size, above noise, and not worse by > 0.005 at any size. **KILL** if gain < 0.005 at every size ([§13 J2](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section13_deep_jungle.md#j2-a-doorkeeper-the-memory-learns-what-is-worth-remembering) kill rule).
- **Reference (C2):** −0.032 bpb at 5 MiB, −0.015 at 42 MiB.
- **CPU:** about 0.5 h. **File:** `k22_doorkeeper.py`.
- **Pitfall:** the C2 comparisons used an interpolated "plain" curve. Here, run real equal-budget arms.

#### K12 — V7: count cap and decay sweep at a real topic switch
- **Covers:** [§14 V7](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section14_survival.md#v7-living-bonds-are-mostly-forgetting), §14 rung K12 (the same ID). The memory side extends repo K1.
- **Hypothesis:** a small count cap or an exponential count decay wins ≥ 0.02 bpb in the first 100 KB after a topic switch, against the current cap of 60.
- **Arms:** cm adaptive-rate counters with cap 30, 60, 255, and exponential decay (n ← ⌊λ·n⌋ on each update, λ ∈ {0.98, 0.995}). Add a `CAP=` / `DECAY=` environment flag to the harness.
- **Data:** three switch streams: War and Peace → code corpus (the V7 spec), Shakespeare → novels (the K1 split), novels → Shakespeare.
- **Metric:** bpb over the first 100 KB after the switch, plus bpb over the whole second domain.
- **Verdict:** **PASS** if the best non-60 arm wins ≥ 0.02 in the first 100 KB (above noise across the 3 streams) and is not worse than cap 60 by > 0.005 over the whole second domain. **KILL** if the post-switch gain is < 0.005 ([§14 V7](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section14_survival.md#v7-living-bonds-are-mostly-forgetting) kill).
- **CPU:** about 0.3 h. **File:** `k12_count_decay_sweep.py`.
- **Note:** repo K1 already showed "no cap" beating caps on `CountMemory`, which points toward KILL. Run it anyway, because `CountMemory` is a much weaker memory (3.10 bpb) than the cm harness.

#### K11 — V8: exact ℤₙ organs as mixer inputs
- **Covers:** [§14 V8](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section14_survival.md#v8-exact-algebra-organs-as-mixer-inputs), §14 rung K11 (the same ID).
- **Hypothesis:** four exact group accumulators add ≥ 0.003 bpb on prose or ≥ 0.01 on code. The four: bracket depth (clamped 0–15), quote parity, line position mod 16, sentence position mod 8.
- **Arms:** cm harness vs cm harness + 4 organ tables. Each organ table is hashed from (organ state, last byte) and feeds the mixer like any other context. Equal total memory: the organ tables come out of the same budget.
- **Data:** the shared prose corpus and the code corpus (§4.4), separately, each with 3 rotations or slices.
- **Verdict:** **PASS** if gain ≥ 0.003 on prose or ≥ 0.01 on code (§14 K11). **KILL** if < 0.002 on both ([§14 V8](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section14_survival.md#v8-exact-algebra-organs-as-mixer-inputs) kill). INCONCLUSIVE otherwise.
- **CPU:** about 0.3 h. **File:** `k11_zn_organs.py`.
- **Pitfall:** an organ state must depend only on bytes ≤ t. Update it in `ctx_update` **after** the byte is scored, like the hashes.

#### K34 — Online phase: keep counting and dynamic evaluation
- **Covers:** [§11.8 step 8](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_llm_mechanisms.md#118-minimal-v0-recipe-for-a-local-model-to-follow), [§11 bet 2](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_llm_mechanisms.md#119-the-five-bets-most-likely-to-explain-the-reported-results-ranked) (online learning is the "grows as it learns / heals" claim).
- **Hypothesis:** at test time, updating the memory counts plus one SGD step per 256 bytes on the mixer and the last net layer improves the hybrid by ≥ 0.02 bpb (plan choice).
- **Arms (K19 best mixer, frozen):**
  - static hybrid;
  - memory keeps counting on the test stream (prequential);
  - that plus dynamic evaluation of the mixer and last layer every 256 bytes (lr from a 3-value sweep on a validation slice taken from train).
- **Data:** K4-big setup. Test = 64 KiB in-book **and** 64 KiB out-of-book (the domain shift is where online learning should matter).
- **Verdict:** gain of the full online arm over static on the out-of-book slice. **PASS ≥ 0.02**; **KILL < 0.005** (plan choice). Report the in-book numbers too.
- **CPU:** about 0.75 h. **File:** `k34_online_dynamic_eval.py`.
- **Pitfalls:**
  - Every byte is scored **before** any update that has seen it.
  - Reset the net and memory to the checkpoint between slices and seeds.
- **Reference:** dynamic evaluation, [1709.07432](https://arxiv.org/abs/1709.07432).

### Phase 2 — mechanism refinements (run after Phase 1)

#### K18 — J9 + V6: split fast weights by job; shear-gated rotation vs ridge
- **Covers:** [§13 J9](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section13_deep_jungle.md#j9-split-self-updating-weights-by-job-rotations-for-maps-delta-rule-for-facts) = §13-K8, [§14 V6](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section14_survival.md#v6-use-rotations-only-when-the-map-is-a-rotation) = §14 rung K18 (the same ID), and [§11.8 step 3](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_llm_mechanisms.md#118-minimal-v0-recipe-for-a-local-model-to-follow) (β-gated delta).
- **Hypothesis:** a model with one rotation head (for transformations) and one delta head (for facts) beats both uniform setups by ≥ 0.01 bpb. A gate that prefers the rotation readout when the map looks orthogonal beats both pure rules by ≥ 0.005.
- **Arms:** built on the **fixed** K8 harness (normalised keys, β gate, gradients through the state), at equal parameters:
  - 2 delta heads;
  - 2 rotation heads;
  - split (1 + 1);
  - gated: both heads read the same (k, v), and the output is y = g·y_rot + (1−g)·y_delta with g = σ(a·(1 − κ̂) + b), where κ̂ = 1 − σ_min/σ_max of the delta state (the shear test, recomputed every 16 steps with `torch.linalg.svdvals`, no gradient).
  
  J9's "then swap them" is meaningless when both heads see the same inputs, so it is dropped. Record that in the JSON.
- **Data:** 1 MiB / 64 KiB, 3 seeds. Also run at 4× length.
- **Verdict:**
  - J9: gain = best uniform − split. **PASS ≥ 0.01** ([§13 J9](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section13_deep_jungle.md#j9-split-self-updating-weights-by-job-rotations-for-maps-delta-rule-for-facts) prediction); **KILL < 0.003** (plan choice for "no difference").
  - V6: gain = min(pure) − gated. **PASS ≥ 0.005** ([§14 V6](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section14_survival.md#v6-use-rotations-only-when-the-map-is-a-rotation)); KILL < 0.002.
  - The JSON carries two sub-verdicts. The exit code is PASS if either passes, KILL if both kill, else INCONCLUSIVE.
- **CPU:** about 2 h. **File:** `k18_fast_weight_split.py`.
- **Reference (C10):** delta recall 1.000 vs rotation 0.752 at K = 64; rotation wins only when the true map is a rotation.

#### K14 — V2: int8 weights + 4-bit error-feedback residual, online
- **Covers:** [§14 V2](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section14_survival.md#v2-integer-weights-that-learn-online-without-a-float-master-copy-error-feedback), §14 rung K14 (the same ID).
- **Hypothesis:** online training with int8 weight codes plus a 4-bit residual is ≤ 0.02 bpb worse than an fp32 master.
- **Arms (K4 net, 952,064 params, Adam with fp32 moments in all arms):**
  - fp32 master;
  - int8 nearest rounding (expected to stall, the Q1 "0.502" analogue);
  - int8 stochastic rounding;
  - int8 + error feedback with a 4-bit residual.
- **Data:** one online pass over 2 MiB (prequential bpb over the last 20 %) plus the held-out 64 KiB. 3 seeds.
- **Verdict:** gap = bpb_EF − bpb_fp32. **PASS ≤ 0.02**; **KILL > 0.05** ([§14 V2](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section14_survival.md#v2-integer-weights-that-learn-online-without-a-float-master-copy-error-feedback)); INCONCLUSIVE in between.
- **Also log:** the share of codes that change per step (Q1 saw 2–4 %), and optimiser + weight bytes per arm.
  
  Don't claim the "2–3× less optimiser memory" part. That needs 8-bit moments, which are out of scope here.
- **CPU:** about 1.5 h. **File:** `k14_int8_error_feedback.py`; reuse [`falsification/quantization.py`](https://github.com/claysauruswrecks/tinylab/blob/master/falsification/quantization.py) `quantize_error_feedback` as the reference.

~~~python
# per tensor: int8 code q, scale s fixed at init (absmax/127), residual r on a 4-bit grid of step s/16
z = s * q.float() + delta + r                       # delta = optimiser step computed in fp32
q = torch.clamp(torch.round(z / s), -127, 127)
r = torch.clamp(z - s * q, -s / 2, s / 2)
r = torch.round(r / (s / 16)) * (s / 16)
~~~

#### K24 — J8: phase reservoir as one more mixer input
- **Covers:** [§13 J8](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section13_deep_jungle.md#j8-a-phase-reservoir-with-an-online-readout-no-backprop-through-time) = §13-K3.
- **Hypothesis:** a fixed oscillator bank with an online readout adds ≥ 0.01 bpb as a mixer input at 32 MiB.
- **Arms:** cm harness at 32 MiB vs the same with a reservoir input.
  - Reservoir: 128 oscillators, int8 Z₂₅₆ phases, cos/sin from a 256-entry LUT, ω log-spaced, γ ∈ [0.9, 0.999].
  - Readout: a **per-bit** logistic model over [cos φ, sin φ, bias], with the weight set chosen by the partial byte (like the mixer), trained online.
  - The readout weights (255 × 257 floats ≈ 262 KB) come out of the table budget.
- **Data:** the full stream, 3 rotations.
- **Verdict:** **PASS ≥ 0.01**; **KILL < 0.003** ([§13 J8](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section13_deep_jungle.md#j8-a-phase-reservoir-with-an-online-readout-no-backprop-through-time)).
- **CPU:** about 0.75 h. **File:** `k24_reservoir_mixer_input.py` (C code goes in `cm_harness.c` behind `RESERVOIR=1`).
- **Reference (C9, 300 KB, numpy):** last byte + phases 3.308 vs last byte only 3.521, but it loses to order-2 counts (3.011). Expect a small gain.

#### K23 — J13: grow sideways with new context shapes
- **Covers:** [§13 J13](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section13_deep_jungle.md#j13-grow-sideways-not-longer-add-sparse-contexts-as-the-model-learns) = §13-K2.
- **Hypothesis:** shadow-testing 16 candidate context shapes and adding up to 6 during the stream (each new mixer weight zero-initialised) beats the fixed 8-table model by ≥ 0.01 bpb at equal final memory.
- **Candidate shapes:** skips of 1–3 bytes, sparse masks, a word bigram, column position + last byte, and similar.
- **Shadow mode:** every 1 MiB, each candidate runs in a small table and feeds a shadow mixer whose output is not used. Keep the one with the largest shadow log-loss gain if it is > 0.002 bit/byte.
- **Verdict:** **PASS ≥ 0.01** (§13-K2 go rule; the J13 prediction was 0.02); **KILL < 0.005** ([§13 J13](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section13_deep_jungle.md#j13-grow-sideways-not-longer-add-sparse-contexts-as-the-model-learns)).
- **Control:** the fixed model with the hindsight-best 6 shapes. This separates "the right shapes" from "growing online".
- **CPU:** about 1.5 h. **File:** `k23_sideways_growth.py`. **Depends on** K21/K22 (the growth and tag code).
- **Pitfall:** zero-init means adding a shape must not change the next prediction. Assert identical p for the byte right after each addition.

#### K30 — H10: attention-free hybrid vs attention hybrid
- **Covers:** [§12 H10](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section12_technoshaman.md#h10-no-attention-at-all-mixer--memory--oscillators-replace-it) = §12 R9.
- **Hypothesis:** memory + mixer + an oscillator core is within 0.03 bpb of memory + mixer + an attention net, at ≥ 3× less compute per byte.
- **Arms (same memory, same K19 mixer, matched net params about 952K):**
  - (b) the K4 `Model` (SWA d256 l3 w64);
  - (c) the `seq_backbone` phase core, using the best mode from Phase 0 (plain, int256 or kerr), with d chosen to match params within 2 %.
- **Metric:** test bpb; FLOPs per byte from `torch.utils.flop_counter.FlopCounterMode` on one 64-byte chunk.
- **Verdict:** **PASS** if bpb_c − bpb_b ≤ 0.03 and FLOPs_b / FLOPs_c ≥ 3. **KILL** if bpb_c − bpb_b > 0.05 ([§12 H10](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section12_technoshaman.md#h10-no-attention-at-all-mixer--memory--oscillators-replace-it) kill). INCONCLUSIVE otherwise.
- **CPU:** about 2.5 h. **File:** `k30_attention_free_hybrid.py`.
- **Pitfall:** the backbone's Python time loop makes wall-clock misleading. Judge FLOPs, not seconds, and log both.

#### K17 — V5 + V4: centre before quantising; spiral 2D codes
- **Covers:** [§14 V5](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section14_survival.md#v5-remove-the-dc-part-before-quantising-anything), [§14 V4](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section14_survival.md#v4-golden-twisted-polar-codes-for-2d-state-pairs), §14 rung K17 (the same ID), and [§12 H4](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section12_technoshaman.md#h4-a-different-algebra-the-core-runs-in-integer-phase-arithmetic-z₂₅₆)'s 4-bit magnitudes.
- **Hypotheses:**
  - (a) subtracting a running mean from keys/values before int4 quantisation recovers ≥ 50 % of the int4 bpb loss;
  - (b) a 64-point golden/Vogel-spiral codebook for each complex state pair costs ≤ 0.01 bpb against fp, while a 3+3-bit square grid costs ≥ 0.02.
- **Arms (inference only, on saved checkpoints):**
  - (a) a self-contained 2-layer attention byte model (T = 1,024) with fp32, int4 and int4-centred KV. Use the attention model trained for K16 if it exists. Don't patch `tinylab/model`.
  - (b) the trained K7/K3 `seq_backbone` state, quantised per step to: fp, square 3+3 bits, golden-twisted polar, and Vogel spiral, all at 6 bits per pair, after normalising each channel by its RMS.
- **Verdict:**
  - (a) **PASS** if recovered share ≥ 50 %; **KILL** if < 10 % ([§14 V5](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section14_survival.md#v5-remove-the-dc-part-before-quantising-anything)). INCONCLUSIVE if the int4 loss is < 0.005 bpb (nothing to recover).
  - (b) **PASS** if spiral − fp ≤ 0.01 and square − spiral ≥ 0.005. **KILL** if all codes are within 0.005 of each other ([§14 V4](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section14_survival.md#v4-golden-twisted-polar-codes-for-2d-state-pairs) kill).
- **CPU:** about 0.75 h. **File:** `k17_dc_center_spiral_codes.py`; helper `mean_center_keys_for_quantization` in [`falsification/quantization.py`](https://github.com/claysauruswrecks/tinylab/blob/master/falsification/quantization.py).
- **Reference:** E2 (2.75× lower attention error); E1 (MSE square 0.113, golden 0.077, Vogel 0.078).

#### K31 — Rescues of J3 and J11 (optional)
- **Covers:** [§13 J3](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section13_deep_jungle.md#j3-two-clocks-inside-every-slot-dual-rate-counters), [§13 J11](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section13_deep_jungle.md#j11-many-solitons-several-match-pointers-at-once), §13-K10.
- **Hypothesis:**
  - (a) a second, fast rate only in orders 0–2 (not in every slot) helps;
  - (b) two match pointers (the most recent and the longest) from **one** match table help.
- **Arms:** `DUAL_ORDERS=0-2` and `MATCH2_ONE_TABLE=1` flags vs plain, at 4 and 32 MiB, equal memory.
- **Verdict:** **PASS ≥ 0.005** at either size (§13-K10 go rule); otherwise **KILL** (leave them dead).
- **CPU:** about 0.3 h. **File:** `k31_dual_rate_match_rescue.py`.

#### K33 — Post-training spectroscopy (circulant + low-rank replacement)
- **Covers:** [§11.8 step 7](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_llm_mechanisms.md#118-minimal-v0-recipe-for-a-local-model-to-follow). K9 already killed the genome trained from scratch; this tests the post-hoc version.
- **Hypothesis:** after training, ≥ 30 % of the net's stored matrix parameters can be replaced by circulant + rank-16 fits at ≤ 0.01 bpb total cost (plan choice).
- **Method:**
  - For each `nn.Linear` in the K4-big net, fit the best circulant (average along wrapped diagonals) plus a rank-16 SVD of the residual.
  - Replace matrices greedily, cheapest Δbpb first (measured on a validation slice from train), until the cumulative Δbpb reaches 0.01.
  - Report the replaced share of stored params, and test bpb.
- **Verdict:** **PASS** if share ≥ 30 % at test Δbpb ≤ 0.01. **KILL** if share < 10 %. INCONCLUSIVE in between.
- **CPU:** about 0.5 h. **File:** `k33_spectroscopy_replacement.py`.
- **Pitfall:** rectangular matrices need a block-circulant fit. Log which matrices were replaced.

### Phase 3 — bold or expensive (run if Phases 1–2 justify them)

#### K15 — V3: write new skills into quiet directions
- **Covers:** [§14 V3](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section14_survival.md#v3-write-new-skills-into-quiet-directions), §14 rung K15 (the same ID).
- **Hypothesis:** projecting gradients away from the top-32 input directions of old text keeps the old text's bpb within 0.02 while still getting ≥ 80 % of the new text's gain.
- **Arms (K4 net, trained on A = 1 MiB Shakespeare, then trained on B = 1 MiB code):**
  - plain SGD on B;
  - SGD on B + replay of 1 % of A;
  - quiet-direction projection, k = 32 per `Linear`.
- **Metric:** forgetting = bpb_A(after) − bpb_A(before). B gain = bpb_B(before) − bpb_B(after), shown as a share of plain SGD's B gain.
- **Verdict:** **PASS** if forgetting ≤ 0.02 and B gain ≥ 80 %. **KILL** if B gain < 50 %, or forgetting is not lower than with 1 % replay ([§14 V3](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section14_survival.md#v3-write-new-skills-into-quiet-directions) kill). INCONCLUSIVE otherwise.
- **CPU:** about 1.5 h. **File:** `k15_quiet_direction_writes.py`. **Depends on:** the code corpus (§4.4).
- **Reference (Q2):** forgetting 22.55 → 4.93 MSE, but the new skill was only partly learned.

~~~python
# after A: input covariance per Linear, from forward hooks over A
evals, evecs = torch.linalg.eigh(C)              # C = X^T X / n, shape [in, in]
P = evecs[:, -32:]                               # top-32 "highways"
# while training on B, after loss.backward():
W.grad -= (W.grad @ P) @ P.T                     # g' = g (I - P P^T), W is [out, in]
~~~

#### K28 — H1: sleep consolidation (two clocks)
- **Covers:** [§12 H1](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section12_technoshaman.md#h1-two-clocks-the-memory-learns-while-awake-the-net-absorbs-it-while-asleep), §12 R8 (memory part).
- **Hypothesis:** periodic "sleep" (distil the memory's predictions into the net, then drop rows the net already matches) shrinks the memory by ≥ 30 % at ≤ 0.01 bpb cost.
- **Arms:**
  - hybrid without sleep;
  - hybrid with 4 sleeps over the stream. Each sleep: replay 1 MiB of contexts, minimise KL(p_M ‖ p_N), then prune rows where KL(p_M(·|r) ‖ p_N(·|r)) < 0.05 bit.
- **Verdict:** **PASS** if rows pruned ≥ 30 % and Δbpb ≤ +0.01. **KILL** if pruned < 10 % or Δbpb > +0.02 ([§12 H1](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section12_technoshaman.md#h1-two-clocks-the-memory-learns-while-awake-the-net-absorbs-it-while-asleep) kill).
- **Cheap pre-gate (run first):** with the trained K4-big net, measure the share of memory rows with KL < 0.05 bit. If it is < 10 %, write KILL without building the sleep loop.
  - Check S4 found that only 0.3 % of frequent order-3 rows are redundant against order-2.
  - The K4 net (2.93 bpb) is weaker than the order-5 memory (1.89), so expect a KILL.
- **CPU:** about 3 h for the full test (minutes for the pre-gate). **File:** `k28_sleep_consolidation.py`.
- **Pitfall:** hashed rows don't store their context. Keep a "last seen at position" per row (like the match table) so a real context window can be rebuilt for the net.

#### K29 — H6: breather pairs for long memory
- **Covers:** [§12 H6](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section12_technoshaman.md#h6-breathers-two-close-frequencies-give-long-memory-for-free), §12 R4 (part).
- **Hypothesis:** tying half the channels into pairs with ω₂ = ω₁ + Δ (Δ learned, initialised log-spaced in [1e-3, 1e-1]) improves a 512-back copy probe or bpb at equal parameters.
- **Arms:** `seq_backbone` "plain" mode with an added learned per-channel base frequency ω, vs the same with half the channels paired.
- **Probes:**
  - bpb at 1 MiB / 64 KiB;
  - a synthetic copy task: random bytes, a marker, then "recall the byte 512 positions back". Train and test at seq_len 576 on generated data, and report accuracy over 2,000 probes.
- **Verdict:** **PASS** if copy accuracy improves by ≥ 5 points (plan choice) or bpb gain ≥ 0.01. **KILL** if there is no probe gain and no bpb gain > 0.01 ([§12 H6](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section12_technoshaman.md#h6-breathers-two-close-frequencies-give-long-memory-for-free) kill).
- **CPU:** about 1.5 h. **File:** `k29_breather_pairs.py`.
- **Reference (S6):** beat period 314.2 = 2π/Δ, measured and predicted.

#### K25 — J5: entropy patches (the net runs once per patch)
- **Covers:** [§13 J5](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section13_deep_jungle.md#j5-entropy-patches-the-net-thinks-once-per-patch-not-once-per-byte) = §13-K5.
- **Hypothesis:** running the net once per memory-defined patch costs ≤ 0.02 bpb against per-byte net calls, with ≥ 3× fewer net FLOPs.
- **Arms:**
  - per-byte hybrid (K19);
  - BLT-lite: a local encoder (mean of byte embeddings + position-in-patch) → the global net over patch vectors → a local decoder (a small causal conv over bytes since the boundary + the previous patch latent) → the K19 mixer with the memory.
  
  Boundaries are where the memory's **predicted entropy** H_t > τ. Pick τ so that 25–33 % of positions are boundaries.
- **Verdict:** **PASS** if Δbpb ≤ 0.02 at ≥ 3× fewer net FLOPs. **KILL** if Δbpb > 0.05 at 3× savings ([§13 J5](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section13_deep_jungle.md#j5-entropy-patches-the-net-thinks-once-per-patch-not-once-per-byte) kill). INCONCLUSIVE otherwise.
- **CPU:** about 2.5 h. **File:** `k25_entropy_patches.py`.
- **Pitfall (leak):** C5 used *realised* cost (which needs the true next byte). The test must use predicted entropy from bytes ≤ t only. Assert this with a shuffled-target check: boundaries must not change when the targets do.

#### K26 — J7: XNOR/binary MLP at 8× width
- **Covers:** [§13 J7](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section13_deep_jungle.md#j7-a-bit-sliced-core-xnor-and-popcount-instead-of-floats) = §13-K6.
- **Hypothesis:** a binary MLP (sign weights with a per-row scale α = mean|W|, sign activations, straight-through gradients) at 8× width is within 0.05 bpb of the float MLP, with ≥ 5× CPU throughput.
- **Arms:** the K4 `Model` with its d_ff = 256 MLP vs a binary MLP at d_ff = 2,048. Same bytes as an int8 MLP: 8 bits × W = 1 bit × 8W.
- **Throughput:** PyTorch only simulates binary layers. Measure it with a C micro-benchmark adapted from [`archive/scratch-grokbot-research/code/s13_popcount.c`](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/code/s13_popcount.c) at the real shapes (256 → 2,048 → 256).
- **Verdict:** **PASS** if Δbpb ≤ 0.05 and throughput ≥ 5×. **KILL** if Δbpb > 0.1 ([§13 J7](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section13_deep_jungle.md#j7-a-bit-sliced-core-xnor-and-popcount-instead-of-floats) kill). INCONCLUSIVE otherwise.
- **CPU:** about 1.5 h. **File:** `k26_binary_mlp.py`.
- **Reference (C7):** 6.5 ns vs 162.6 ns per 1,024-dim dot.

#### K32 — Function-preserving growth and loop count
- **Covers:** [§11.8 step 5](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_llm_mechanisms.md#118-minimal-v0-recipe-for-a-local-model-to-follow), [§11 bet 5](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_llm_mechanisms.md#119-the-five-bets-most-likely-to-explain-the-reported-results-ranked), the net side of [§12 H2](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section12_technoshaman.md#h2-zero-shock-memory-growth-the-table-grows-like-linear-hashing) (§12 R7), and the "bpb at K = 1…4" logging rule of [§12.3](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section12_technoshaman.md#123-the-blaze-path-each-rung-decides-the-next).
- **Hypothesis:** growing 2 → 3 → 4 layers with zero-init blocks (at 30 % and 60 % of training) reaches the bpb of a 4-layer model trained from scratch with ≥ 30 % fewer training FLOPs.
- **Arms:**
  - 4 layers from scratch, trained longer, recording the bpb curve against FLOPs;
  - grown 2 → 4.
  - Optional third arm: one weight-tied block looped K times with a loop-index embedding, with bpb logged at K = 1…4.
- **Verdict:** FLOPs ratio = FLOPs_grow / FLOPs at which the scratch run first reaches bpb_grow_final. **PASS** if ratio ≤ 0.70 (R7 go rule). **KILL** if ratio ≥ 1.0. INCONCLUSIVE in between.
- **Anti-bug:** zero-shock. bpb on a fixed batch just before and just after each growth must differ by < 1e-4.
- **CPU:** about 2.5 h. **File:** `k32_zero_shock_growth.py`.

#### K16 — V1: multipole bins for long memory
- **Covers:** [§14 V1](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section14_survival.md#v1-multipole-bins-an-olog-t-long-memory-for-the-slow-core), §14 rung K16 (the same ID). Reduced from 64K to a CPU-sized context.
- **Hypothesis:** rank-4 quadrupole bins recover ≥ 50 % of the bpb gap between a window-only model and exact attention, using < 2 % of exact attention's KV memory.
- **Arms:** a 2-layer byte model (local SWA window 128) plus one global layer at T = 2,048. The global layer is one of:
  - none;
  - monopole bins;
  - quadrupole bins (rank 4);
  - exact causal attention.
  
  Bins follow binary-counter sizes over the out-of-window past (about 11 bins at T = 2,048; each bin stores μ_k, μ_v, a rank-4 F and a count, about 6d numbers, so about 1.6 % of exact KV memory).
- **Probes:** bpb at T = 2,048; passkey retrieval (a 5-digit key 300–1,900 bytes back, 500 probes).
- **Verdict:** **PASS** if (bpb_window − bpb_quad) / (bpb_window − bpb_exact) ≥ 0.5 at < 2 % memory. **KILL** if bpb_quad ≥ bpb_mono − 0.005 ([§14 V1](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section14_survival.md#v1-multipole-bins-an-olog-t-long-memory-for-the-slow-core) kill).
- **CPU:** about 3 h. **File:** `k16_multipole_bins.py`.
- **Pitfalls:**
  - Bins must contain only fully-past positions.
  - The log-mass is `log N_b + β q·μ_b + ½β²‖F_bᵀq‖²`.
  - Use `MultipoleBins` only as a reference; it is inference-only.

#### K27 — J12: Tsetlin clauses as a mixer input
- **Covers:** [§13 J12](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section13_deep_jungle.md#j12-a-logic-core-tsetlin-clauses-instead-of-matrix-math) = §13-K9.
- **Hypothesis:** 2,000 Tsetlin clauses over 256 binary features (which orders hit, match state, partial-byte bits, last-byte bits), voting on each bit as one mixer input, add ≥ 0.01 bpb at ≤ 2× CPU time.
- **Arms:** cm harness vs cm harness + `TSETLIN=1` (C implementation, integer automata, online).
- **Verdict:** **PASS** if gain ≥ 0.01 and time ≤ 2×. **KILL** if gain < 0.003 or time > 3× ([§13 J12](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section13_deep_jungle.md#j12-a-logic-core-tsetlin-clauses-instead-of-matrix-math)). INCONCLUSIVE otherwise.
- **CPU:** about 1.5 h (plus implementation). **File:** `k27_tsetlin_mixer_input.py`.
- **Reference:** the Tsetlin machine, [1804.01508](https://arxiv.org/abs/1804.01508).

---
## 7. Priority order, dependencies and CPU budget

### 7.1 Order

1. **Phase 0a:** `harness.py`, `run_all.py` three-state exits, `cm/` harness, code corpus, checkpoints.
2. **Phase 0b:** fix K1, K2, K3, K5, K6, K8 and K10. Rerun K0–K10 at 3 seeds (256 KiB), then K3, K4/K4-big, K6, K7, K8 and K10 at 1 MiB.
3. **Phase 1:** K19 → K20 → K13 → K21 → K22 → K12 → K11 → K34.
4. **Phase 2:** K18 → K14 → K24 → K23 → K30 → K17 → K31 → K33.
5. **Phase 3:** K15 → K28 (pre-gate first) → K29 → K25 → K26 → K32 → K16 → K27.

Stop rules: these follow the §12, §13 and §14 ladder "Else" columns.
- If **K4-big** shows hybrid ≤ best single − 0.05 failing with a strong memory, the net is not worth CPU time (the §13-K4 "Else"). Skip K25, K28, K30 and K34, and write up the memory-only result.
- If **K19** is KILL, K25, K30 and K34 use the scalar gate.

### 7.2 Dependency graph

~~~mermaid
graph TD
  H[P0a harness.py + run_all 3-state] --> F[P0b fix K1 K2 K3 K5 K6 K8 K10 + 3 seeds]
  H --> CM[P0a cm harness + code corpus]
  H --> CK[P0a checkpoints]
  F --> K4B[K4-big: strong memory + 1 MiB net]
  K4B --> K19[K19 PAQ mixer]
  K19 --> K34[K34 online / dyn-eval]
  K19 --> K30[K30 attention-free hybrid]
  K19 --> K25[K25 entropy patches]
  K4B --> K28[K28 sleep consolidation]
  K4B --> K5F[K5 fixed routing]
  K4B --> K33[K33 spectroscopy]
  K4B --> K14[K14 int8 + EF]
  H --> K20[K20 spinor vs phase]
  F --> K18[K18 FW split + shear gate]
  CM --> K13[K13 replay vs patch]
  CM --> K21[K21 tagged growth]
  CM --> K22[K22 doorkeeper]
  CM --> K12[K12 decay sweep]
  CM --> K11[K11 Zn organs]
  CM --> K31[K31 J3/J11 rescues]
  CM --> K24[K24 reservoir input]
  CM --> K27[K27 Tsetlin input]
  K21 --> K23[K23 sideways growth]
  K22 --> K23
  CM --> K15[K15 quiet directions]
  K4B --> K15
  CK --> K17[K17 DC centre + spiral]
  K16[K16 multipole bins] --> K17
  H --> K29[K29 breathers]
  H --> K26[K26 binary MLP]
  H --> K32[K32 growth + loops]
  H --> K16
~~~

### 7.3 Budget (12-core reference machine; about 1.5× on 8 cores)

| Phase | Tests | CPU-h (est.) |
|---|---|---|
| 0 | harness + fixes; K0–K10 × 3 seeds at 256 KiB (about 1.1 h per seed); K3, K4-big, K6, K7, K8, K10 × 3 seeds at 1 MiB (about 3.1 h per seed) | **about 12** |
| 1 | K19 1.5 · K20 2.0 · K13 0.2 · K21 0.3 · K22 0.5 · K12 0.3 · K11 0.3 · K34 0.75 | **about 6** |
| 2 | K18 2.0 · K14 1.5 · K24 0.75 · K23 1.5 · K30 2.5 · K17 0.75 · K31 0.3 · K33 0.5 | **about 10** |
| 3 | K15 1.5 · K28 3.0 · K29 1.5 · K25 2.5 · K26 1.5 · K32 2.5 · K16 3.0 · K27 1.5 | **about 17** |
| **Total** | 24 new tests + 11 reruns | **about 45 CPU-h** (Phases 0 + 1 ≈ 18 h) |

Memory tests are single-threaded C. Run three of them at a time; they don't compete with the torch runs much.

---

## 8. Definition of done

- [ ] `falsification/harness.py` and `falsification/cm/` exist. `cm_harness.c` compiles with `cc -O2` and reproduces §13 C1's fixed-table number to within 0.002 bpb. This proves the copy is faithful.
  - Use the line-1 command of [`s13_runs1.txt`](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/code/s13_runs1.txt): `./s13_cm pg2600.txt 4000000 50331648 0 0 0 0 0 0 0.1`.
  - It ran on the raw, unstripped Gutenberg `2600-0.txt`.
  - Expected output: `tables=32.00MiB … last10%=1.7659` (see `s13_runs1_out.txt`).
- [ ] K0–K10 rerun with the Phase 0 rules. Each JSON has the §4.6 fields, 3 seeds, mean ± std and `verdict` ∈ {PASS, KILL, INCONCLUSIVE}.
- [ ] Each of K11–K34 has its own `kNN_slug.py` with `main()`, module constants `SEEDS`, `TRAIN_BYTES` and `TEST_BYTES`, a printed `VERDICT:` line, `results/kNN_slug.json`, and `sys.exit(0|1|3)` that matches the verdict.
- [ ] `uv run python falsification/run_all.py` runs all 35 tests with **0 errors**. `summary.json` lists pass / kill / inconclusive counts, and every verdict in it matches the test's own JSON (check with a 10-line script).
- [ ] The orphan files have moved to `falsification/legacy/` and the docstring citations are fixed.
- [ ] A research log, `wiki/research-logs/<date>-falsification-round2-results.md`, has the same front matter as the 2026-12-27 logs (`title`, `created`, `updated`, `type: research-log`, `tags`, `sources`). It contains:
  - a results table (test, covers, verdict, mean gain ± std, seeds);
  - flags, like the step-4 log's F1–F6;
  - an updated coverage map (§3 of this plan).
- [ ] The wiki index/log entries are updated, as `10fcdb9` did.
- [ ] Every PASS that will be ported has a 4 MiB confirmation run.

---

## 9. Global anti-bug checklist (from our audit and the 2026-12-27 verification)

Run this list on every test before trusting its verdict. Each item links to a bug that actually happened in this suite.

1. **Train/test overlap:** compute and log `overlap_fraction(train, test)`, and assert it is < 0.01. (Audit root cause 1: it was 1.000 everywhere.)
2. **Train is not test:** assert `train is not test`, disjoint slice bounds, and `len(test) ≥ 64 KiB`. For prequential memory tests, assert every byte is scored before it is learned.
3. **Real data:** distinct byte values > 60 and no repeated synthetic blocks (the old data had 35 distinct bytes).
4. **Sequence mixing is present:** `assert_mixing` (changing byte t−5 changes the logits at t) and `assert_causal` (changing byte t+1 does not change the logits at ≤ t). (Root cause 2.)
5. **Loss over all positions:** cross-entropy over `[B·T, 256]` against all targets, never only the last byte (the K4 bug). Assert `n_scored == len(test) − 1` (or the chunked equivalent) and log it.
6. **Context alignment:** every memory or mixer input at position t uses bytes ≤ t and predicts t+1 (K4/K5 off-by-one). Unit-test it on a 10-byte string.
7. **Signed comparisons:** never `abs()` in a verdict. Define "gain" once, with a positive sign meaning the treatment is better (the K3/K6/K8/K10 bugs).
8. **No default PASS:** a verdict needs positive evidence. `None`/empty configs mean INCONCLUSIVE (the K5 bug).
9. **Exit codes match verdicts:** `finish()` is the only exit; run_all treats a return without exit as ERROR (the K2 bug).
10. **run_all must not swallow errors:** an exception is ERROR, exit 3 is INCONCLUSIVE, and only an explicit exit 0 is PASS.
11. **NaN/divergence is KILL:** `json.dumps(..., allow_nan=False)` (the K6 NaN-PASS bug).
12. **Matched budgets:** log `n_params` for every arm and `param_ratio`; keep it within ±2 % unless the hypothesis is about fewer params. Tables are counted in bytes, and doorkeepers, readouts and mixers count against the memory budget.
13. **Fixed, logged seeds:** `set_seed(s)` before data, model and every arm. The seed list is in the JSON. Rerunning one seed must reproduce bpb to 1e-6 (the step-5 log saw exact reproduction).
14. **Correct normalisation:** bpb = total −log₂ p / bytes actually scored, never a constant window size (the K1 bug).
15. **Real masks:** a pruned or quantised component must be zeroed on its input **and** output paths (the K10 bug). Assert that the output is unchanged when the masked component's weights are perturbed.
16. **State hygiene:** fast-weight or recurrent state is reset per sequence and never stored in a trained `Parameter`. Updates are out-of-place when gradients should flow (the K8 bugs).
17. **No hidden truncation:** no `train[:20000]`-style slicing (the K4 bug). Assert `tokens_trained == epochs · len(train)` (to within chunking).
18. **Threads logged:** `torch.get_num_threads()` and `os.cpu_count()` in the JSON. Don't hard-code 12.
19. **Corpus pinned:** `corpus_sha256` in every JSON. The code corpus also logs the Python version.

---

## 10. Sources

- Repo files: [`falsification/run_all.py`](https://github.com/claysauruswrecks/tinylab/blob/master/falsification/run_all.py), [`falsification/data.py`](https://github.com/claysauruswrecks/tinylab/blob/master/falsification/data.py), [`falsification/seq_backbone.py`](https://github.com/claysauruswrecks/tinylab/blob/master/falsification/seq_backbone.py), [`falsification/memory_model.py`](https://github.com/claysauruswrecks/tinylab/blob/master/falsification/memory_model.py), [`falsification/su2_phases.py`](https://github.com/claysauruswrecks/tinylab/blob/master/falsification/su2_phases.py), [`falsification/spinor_mechanisms.py`](https://github.com/claysauruswrecks/tinylab/blob/master/falsification/spinor_mechanisms.py), [`falsification/complex_oscillators.py`](https://github.com/claysauruswrecks/tinylab/blob/master/falsification/complex_oscillators.py), [`falsification/advanced_mechanisms.py`](https://github.com/claysauruswrecks/tinylab/blob/master/falsification/advanced_mechanisms.py), [`falsification/quantization.py`](https://github.com/claysauruswrecks/tinylab/blob/master/falsification/quantization.py), [`falsification/fast_weights.py`](https://github.com/claysauruswrecks/tinylab/blob/master/falsification/fast_weights.py), and the K0–K10 files linked in §1.
- Result JSONs: `falsification/results/*.json`. Run logs: [audit verification](https://github.com/claysauruswrecks/tinylab/blob/master/wiki/research-logs/2026-12-27-falsification-audit-verification.md), [step-4 results](https://github.com/claysauruswrecks/tinylab/blob/master/wiki/research-logs/2026-12-27-falsification-step4-results.md), [final results (void)](https://github.com/claysauruswrecks/tinylab/blob/master/wiki/research-logs/2026-12-27-falsification-suite-final-results.md); first plan: [`.hermes/plans/cpu-falsification-plan.md`](https://github.com/claysauruswrecks/tinylab/blob/master/.hermes/plans/cpu-falsification-plan.md).
- Report sections:
  - §11: [§11.0](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_llm_mechanisms.md#110-the-reconstruction-in-one-paragraph), [§11.8](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_llm_mechanisms.md#118-minimal-v0-recipe-for-a-local-model-to-follow), [§11.9](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_llm_mechanisms.md#119-the-five-bets-most-likely-to-explain-the-reported-results-ranked).
  - §12: [§12.3](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section12_technoshaman.md#123-the-blaze-path-each-rung-decides-the-next), [§12.4](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section12_technoshaman.md#124-minimal-code-shapes-not-drop-in), hypotheses [§12 H1](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section12_technoshaman.md#h1-two-clocks-the-memory-learns-while-awake-the-net-absorbs-it-while-asleep) … [§12 H11](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section12_technoshaman.md#h11-folding-by-synchrony-tokens-that-phase-lock-merge).
  - §13: [§13.2](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section13_deep_jungle.md#132-summary), [§13.3](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section13_deep_jungle.md#133-cpu-only-experiment-ladder-each-rung-decides-the-next), hypotheses [§13 J1](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section13_deep_jungle.md#j1-growth-that-forgets-its-parents-the-rescue-of-12-h2) … [§13 J13](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section13_deep_jungle.md#j13-grow-sideways-not-longer-add-sparse-contexts-as-the-model-learns).
  - §14: [§14.2 hypotheses](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section14_survival.md#142-new-hypotheses-cpu-only), [§14.3 summary](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section14_survival.md#143-summary), [§14.5 rungs](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section14_survival.md#145-new-rungs-for-the-cpu-ladder-continuing-133), hypotheses [§14 V1](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section14_survival.md#v1-multipole-bins-an-olog-t-long-memory-for-the-slow-core) … [§14 V9](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/reports/tinylab_section14_survival.md#v9-for-a-counting-memory-the-text-is-the-patch).
- C reference code: [`archive/scratch-grokbot-research/code/cm_tiny.c`](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/code/cm_tiny.c), [`archive/scratch-grokbot-research/code/s13_cm.c`](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/code/s13_cm.c), [`archive/scratch-grokbot-research/code/s13_popcount.c`](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/code/s13_popcount.c), [`archive/scratch-grokbot-research/code/s13_checks_output.txt`](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/code/s13_checks_output.txt), [`archive/scratch-grokbot-research/code/s14_checks_output.txt`](https://github.com/claysauruswrecks/tinylab/blob/master/archive/scratch-grokbot-research/code/s14_checks_output.txt).
