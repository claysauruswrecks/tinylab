# CPU Falsification Plan — Offline, No GPU, Cached Datasets

**Goal:** Write a series of falsification scripts in `falsification/` that test the highest-confidence hypotheses from §11, §12, §13, §14 using only CPU, no internet, and already-cached Nemotron datasets.

**Data:** Datasets from `composition-d256-l3-r3-w128-optimized.yaml` are already downloaded and cached. The Makefile defines env vars for paths. Data loading code exists in `tinylab/data/`.

**Reference:** All hypotheses and kill criteria from the wiki:
- `wiki/raw/articles/frontier_physics_tinylab_llm_mechanisms.md` (§11)
- `wiki/raw/articles/tinylab_section12_technoshaman.md` (§12)
- `wiki/raw/articles/tinylab_section13_deep_jungle.md` (§13)
- `wiki/raw/articles/tinylab_section14_survival.md` (§14)

**Directory:** All scripts go in `falsification/`. Each script is self-contained, takes no network, and writes results to `falsification/results/`.

---

## Phase 1: Cheap Kills (CPU-only, <30 min each, no training)

### K0: Memory-only baseline (§11 E1, §12 R0)

**What:** Reproduce R1 from §11: a cm_tiny-style context-mixing memory on the cached Nemotron data.

**Why:** §11 Bet #1 says the hashed context-mixing memory does most of the work. If a 1–32 MiB counting memory can't beat the neural net on held-out data, the entire two-speed hybrid hypothesis is dead. This is the single most important baseline.

**How:**
1. Write `falsification/k0_memory_baseline.py` in Python (no C needed — use numba or pure numpy).
2. Implement orders 0–6 + match model with adaptive-count probabilities.
3. Run online over the first 100 MB of cached Nemotron text.
4. Report bpb on held-out last 5 MB at each memory size (0.26, 1.0, 3.5, 28 MiB).

**Expected:** ~1.7–1.9 bpb at 28 MiB (from R1, which used War and Peace at 1.77 bpb).

**Kill criterion:** If memory-only reaches >2.0 bpb at 28 MiB on this dataset, the "memory does most of the work" bet fails for this domain.

**Cost:** ~1 CPU minute, 40 MiB RAM.

**Wiring:** This script runs standalone. No model changes needed.

---

### K1: Count cap / decay at topic switch (§13 V7)

**What:** Test whether bounded count tables cause a measurable bpb spike at topic switches.

**Why:** §13 H8 (J13) says counting memory "forgives" topic switches because old counts decay. If no spike is visible at a topic boundary, the decay mechanism is irrelevant.

**How:**
1. Write `falsification/k1_count_cap_decay.py`.
2. Take a text stream with a sharp topic switch (e.g., fiction → code from the Nemotron dataset).
3. Run the memory from K0 with count caps (60, 120, ∞).
4. Measure bpb in 1 MB windows across the switch.

**Expected:** Cap=60 shows a 0.02+ bpb spike right after the switch; cap=∞ does not.

**Kill criterion:** If no cap shows a >0.02 bpb spike at the switch, the decay hypothesis is dead.

**Cost:** ~1 CPU minute.

**Wiring:** Reuses the K0 memory module.

---

### K2: Replay vs patch size (§13 V9)

**What:** Test whether replay encoding is ≥10× smaller than patch encoding for the same prediction quality.

**Why:** §13 H12 (V9) says "replay is cheaper than patch" because it only stores the missing context. If patch is actually smaller, the hypothesis is inverted.

**How:**
1. Write `falsification/k2_replay_vs_patch.py`.
2. For a set of 1000 byte contexts, measure:
   - Replay size = n-gram count table entries needed to predict the next byte
   - Patch size = raw bytes of the full context window needed
3. Compare compression ratios.

**Expected:** Replay uses 10× fewer bytes than raw patch for the same prediction.

**Kill criterion:** If patch is smaller or equal to replay, the hypothesis is wrong.

**Cost:** ~5 CPU minutes.

**Wiring:** Reuses the K0 memory module.

---

### K3: Exact ℤₙ integer phase arithmetic (§12 H4, §14 K11)

**What:** Test whether 8-bit integer phases (Z₂₅₆) produce structured representations at no bpb cost.

**Why:** §12 H4 says "exact rotation removes the need for re-normalisation" and "lossless INT8 becomes literally true for the phase part." If Z₂₅₆ produces no structured representations, the integer algebra claim is dead.

**How:**
1. Write `falsification/k3_integer_phase.py`.
2. Run 1M rotations by 37/256 of a turn in both float32 and Z₂₅₆.
3. Measure: magnitude drift, angle error, and whether the phase distribution is uniform or clustered.
4. If structured, test on a small looped byte model (d256 l3 r3 w128) with Z₂₅₆ phases.

**Expected:** Z₂₅₆ has 0 magnitude drift; float32 has −2.4% drift after 1M steps.

**Kill criterion:** If Z₂₅₆ produces >0.05 bpb worse results on the looped model, drop it.

**Cost:** <1 CPU minute for the math test; ~1 CPU hour if training.

**Wiring:** Standalone math test. Training test would extend the looped block in `tinylab/model/`.

---

## Phase 2: Neural Training Kills (1–2 CPU hours each)

### K4: Memory + net hybrid (§11 E1, §12 R2)

**What:** Train the composition model (d256 l3 r3 w128, ~1.5M params) on cached Nemotron data, then add the K0 memory as a mixer input.

**Why:** §11 Bet #1 predicts the hybrid is better than either half alone. If the hybrid is not ≥0.05 bpb better than both halves, the two-speed hypothesis is dead.

**How:**
1. Train the existing composition model (d256 l3 r3 w128) for a short run (100M tokens) using the existing training loop.
2. Measure held-out bpb.
3. Add the K0 memory logits as an input to the logistic mixer.
4. Retrain the mixer weights (fast, <10 min).
5. Compare: memory-only, net-only, hybrid.

**Expected:** Hybrid ≤ min(memory_bpb, net_bpb) − 0.05 bpb.

**Kill criterion:** If the hybrid is not better than both halves by ≥0.05 bpb, stop. The "1.55 MB" result needs a different explanation.

**Cost:** ~1–2 CPU hours for the net training.

**Wiring:** Extend `tinylab/model/composition_model.py` with a mixer head that takes memory logits. The mixer is a simple linear layer on [net_logits, mem_logits] → next_byte_logits.

---

### K5: Surprise routing (§12 H3)

**What:** On top of the K4 hybrid, add a surprise router that skips the net for easy bytes.

**Why:** §12 H3 says the net only needs to think about hard bytes. If the memory alone handles <35% of bytes at ≤0.01 bpb loss, the "100× faster" claim cannot come from routing.

**How:**
1. Run the K4 hybrid at inference.
2. For each byte, if the memory's top prediction has p > 0.8, use memory alone.
3. Otherwise, blend memory + net.
4. Measure: % of bytes skipped, bpb change.

**Expected:** ≥35% skip at ≤0.01 bpb loss.

**Kill criterion:** If loss >0.03 bpb at a 25% skip rate, keep the net on every byte.

**Cost:** Minutes (inference only).

**Wiring:** Simple conditional in the inference loop. No training needed.

---

### K6: Kerr channels (§12 H5)

**What:** Replace the MLP of a small looped byte model with Kerr channel mixing (amplitude-dependent frequency).

**Why:** §12 H5 says amplitude-dependent frequency gives a nonlinearity that "never blows up." If Kerr is >0.1 bpb worse than an MLP at equal parameter count, the soliton token idea is dead.

**How:**
1. Write a Kerr layer: `h = γ · exp(i(ω + κ·amp(h)²)) · h + Bx`.
2. Replace one MLP of a d256 l3 r3 model with Kerr mixing.
3. Compare bpb to the same model with its MLP at equal parameter count.

**Expected:** Within 0.05 bpb at 30% fewer parameters.

**Kill criterion:** Gap >0.1 bpb, or training unstable for every κ initialisation.

**Cost:** ~1–2 CPU hours.

**Wiring:** New file `falsification/kerr_layer.py`. Plug into the existing block structure.

---

### K7: Z₂₅₆ phases with straight-through estimator (§12 H4)

**What:** Train a looped byte model with phases quantised to 8 bits (straight-through estimator), magnitudes 4-bit.

**Why:** §12 H4 says "lossless INT8" becomes literally true for the phase part. If 8-bit phases are >0.05 bpb worse than float phases, the integer algebra claim fails.

**How:**
1. Modify the looped block's state update to use Z₂₅₆ phase arithmetic.
2. Use straight-through estimator for gradients.
3. Train for the same number of steps as K4.

**Expected:** Within 0.03 bpb of float phases.

**Kill criterion:** Gap >0.05 bpb.

**Cost:** ~1–2 CPU hours.

**Wiring:** Modify the looped block state update in `falsification/loop_block.py`.

---

### K8: Rotational fast weights (§12 H7)

**What:** Replace the delta-rule memory with a rotation that rotates toward each new (key, value) pair.

**Why:** §12 H7 says "because it stays a rotation exactly, it can update forever without exploding or fading." If rotational fast weights are >0.02 bpb worse than delta rule, keep the delta rule.

**How:**
1. Write a rotational fast weight: `R ← Cay(ηA)·R` where A = ½(vyᵀ − yvᵀ), y = Rk.
2. Replace half the heads' delta-rule memory with rotational fast weights.
3. Compare bpb and norm drift at 4× training length.

**Expected:** Equal bpb and no drift at 4× length.

**Kill criterion:** bpb >0.02 worse at training length.

**Cost:** ~2 CPU hours.

**Wiring:** New file `falsification/rotational_fast_weight.py`. Replace the delta-rule path in the block.

---

## Phase 3: Architecture Kills (2+ CPU hours, only if Phase 2 succeeds)

### K9: Spectral genome (§12 H8)

**What:** Parameterise each matrix as 16 kernels + rank 16 instead of dense.

**Why:** §12 H8 says 1.55M stored numbers could describe a much larger effective net. If the genome model loses to an equal-storage dense model, drop it.

**How:**
1. For a 4-layer byte model at width 512, parameterise each matrix as circulant kernels + low-rank.
2. Compare to a dense model at the same stored parameter count.

**Expected:** Genome model wins by ≥0.03 bpb.

**Kill criterion:** It loses, or ties at more compute.

**Cost:** ~2 CPU hours.

---

### K10: Resonance pruning (§12 H9)

**What:** Prune (ω, γ) modes by energy rather than random.

**Why:** §12 H9 says "if the core is a bank of (ω, γ) modes, prune whole modes whose contribution is small." If energy-based pruning is no better than random, the spectroscopy claim fails.

**How:**
1. Train a 1.5M (ω, γ) core.
2. Prune 25/50/75% of channels by energy E_m.
3. Fine-tune 500 steps each. Compare to random pruning.

**Expected:** E_m pruning keeps bpb within 0.03 at 50% pruning.

**Kill criterion:** E_m is no better than random pruning.

**Cost:** ~2 CPU hours.

---

## Execution Order

| Rung | Script | Cost | Go if | Else |
|------|--------|------|-------|------|
| R0 | `k0_memory_baseline.py` | 1 CPU min | always | — |
| R1 | `k1_count_cap_decay.py` | 1 CPU min | R0 reaches <2.0 bpb at 28 MiB | — |
| R2 | `k2_replay_vs_patch.py` | 5 CPU min | R0 reaches <2.0 bpb at 28 MiB | — |
| R3 | `k3_integer_phase.py` | 1 CPU min | always | — |
| R4 | `k4_hybrid.py` | 1–2 CPU hrs | R0 + R3 look promising | stop |
| R5 | `k5_surprise_routing.py` | Minutes | R4 hybrid works | keep net on every byte |
| R6 | `k7_z256_phases.py` | 1–2 CPU hrs | R3 Z₂₅₆ math test passes | keep float phases |
| R7 | `k6_kerr_channels.py` | 1–2 CPU hrs | R4 hybrid works | keep MLP |
| R8 | `k8_rotational_fast_weight.py` | 2 CPU hrs | R4 hybrid works | keep delta rule |
| R9 | `k9_spectral_genome.py` | 2 CPU hrs | R4–R8 all pass | drop |
| R10 | `k10_resonance_pruning.py` | 2 CPU hrs | R9 genome works | drop |

**Total if every rung runs:** ~10–15 CPU hours. The first three rungs (under 10 minutes) decide whether the rest is worth doing.

---

## What to Log in Every Run

1. Held-out bpb
2. Total stored bytes (net + memory, counted)
3. FLOPs per byte
4. Share of bytes where the net ran (for routing tests)
5. For loops, bpb at K = 1…4
6. Seed (at least 2 seeds for any claimed gain under 0.03 bpb)

---

## Files Created

- `falsification/k0_memory_baseline.py` — Context-mixing memory baseline
- `falsification/k1_count_cap_decay.py` — Count cap at topic switch
- `falsification/k2_replay_vs_patch.py` — Replay vs patch size
- `falsification/k3_integer_phase.py` — Z₂₅₆ integer phase math test
- `falsification/k4_hybrid.py` — Memory + net hybrid
- `falsification/k5_surprise_routing.py` — Surprise compute routing
- `falsification/k6_kerr_channels.py` — Kerr channel nonlinearity
- `falsification/k7_z256_phases.py` — Z₂₅₆ phases with STE
- `falsification/k8_rotational_fast_weight.py` — Rotational fast weights
- `falsification/k9_spectral_genome.py` — Spectral genome weights
- `falsification/k10_resonance_pruning.py` — Resonance mode pruning
- `falsification/results/` — Output directory for all results
- `falsification/__init__.py` — Package init
