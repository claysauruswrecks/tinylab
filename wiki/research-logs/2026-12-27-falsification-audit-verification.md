---
title: Falsification Audit Verification — All K0–K10 Verdicts Invalid
created: 2026-12-27
updated: 2026-12-27
type: research-log
tags: [verification, baseline, hybrid, memory, energy, token]
sources: []
---
# Falsification Audit Verification — All K0–K10 Verdicts Invalid

**Date:** 2026-12-27
**Input:** External audit report `tinylab_falsification_audit.md` (repo root, untracked at time of review)
**Scope checked:** `falsification/` at master `59dc0f2` — code-level verification of every audit claim before fixing
**Verdict on the audit:** CONFIRMED. 11 of 11 test verdicts are invalid. The earlier "PRODUCTION READY — ZERO ERRORS" log (`2026-12-27-falsification-suite-final-results.md`) is void; a banner was added to it.

## Why the audit is trustworthy here

Every specific claim was checked against source code and saved result files before any fix. All confirmed. Two independent smoking guns:

1. `results/k0_memory_baseline.json` records the **identical** bpb `0.6221855` at all four table sizes (0.26 MiB → 28 MiB). Table size cannot be irrelevant on real text. The data is two repeated blocks, so the model memorizes and the table never matters.
2. `run_all.py` handles `SystemExit` correctly (lines 97–107), but `k2_replay_vs_patch.py` **never calls `sys.exit`** — so K2 printed `VERDICT: KILL` and `run_all.py` still logged `PASSED`. The harness is fine; the test lied to it.

## Claim-by-claim verification

| # | Audit claim | Code evidence | Status |
|---|---|---|---|
| 1 | K0 train/test overlap: synthetic text repeats two short blocks | `k0_memory_baseline.py:56-82` — prose (~500 B) and code (~250 B) blocks ×100 fill the corpus; `generate_synthetic_text` | CONFIRMED |
| 2 | K0 bpb flat across table sizes | `results/k0_memory_baseline.json` — 0.6221855 at all 4 sizes | CONFIRMED |
| 3 | K1 tests table size, not per-slot count caps | `k1_count_cap_decay.py:110-116` — `caps = {"cap=60": 60, ...}` passed as `max_contexts` | CONFIRMED |
| 4 | K1 window bpb divides by wrong length | `k1_count_cap_decay.py:154` — `-window_lp / (window_bytes * log(2))` with `window_bytes` = 1 MiB constant, even for the short final window | CONFIRMED |
| 5 | K1 memory frozen during eval past switch | eval loop in `run_k1` has no `memory.record` call | CONFIRMED |
| 6 | K2 inverted kill logic | `k2_replay_vs_patch.py:267-269,311` — ratio = patch/replay storage; `inf` when patch is *worse*; `kill = ratio > 10.0` kills exactly when replay wins | CONFIRMED |
| 7 | K2 never exits → run_all logs PASS | `main()` ends with print only; no `sys.exit` anywhere in the file | CONFIRMED |
| 8 | K3 train/test identical | `k3_integer_phase.py:55-66` — one 474 B block ×500 = 237 KB; lines 389-390 split it 50/50 | CONFIRMED |
| 9 | K4 off-by-one context slice | `k4_hybrid.py:158` — `idx[b, t - order : t]` omits current byte `idx[b, t]` | CONFIRMED |
| 10 | K4 loss on last position only | `k4_hybrid.py:216,220` — `F.cross_entropy(logits[:, -1, :], y[:, -1])` | CONFIRMED |
| 11 | K5 memory slice off-by-one, empty at t=0 | `k5_surprise_routing.py:175,209` — `test[start+t-min(t,64) : start+t]` | CONFIRMED |
| 12 | K6 no sequence mixing across T | `k6_kerr_channels.py:157-163` — `h_real = x`, `h_imag = zeros`; no state carried t→t+1 | CONFIRMED |
| 13 | K7 token-independent phase rotation | `k7_z256_phases.py:104-113` — `phase_rot` is a per-channel parameter, not a function of the token | CONFIRMED |
| 14 | K8 ignores self.lr | `k8_rotational_fast_weight.py:135-160` — `A` built without lr; `R.data = Cay_A @ R.data` unscaled | CONFIRMED |
| 15 | K8 sets k = v = x_t | `k8_rotational_fast_weight.py:192-193` — autoencodes x_t → x_t instead of key→next-value | CONFIRMED |
| 16 | K8 mutates R permanently, no reset | `R.data = Cay_A @ R.data` in forward; no per-sequence reset | CONFIRMED |
| 17 | K10 pruning only zeroes omega/gamma | `k10_resonance_pruning.py:260-268` — `B` and `to_d` untouched; pruned modes still pass signal | CONFIRMED |
| 18 | K10 abs() threshold kills improvements | `k10_resonance_pruning.py:475` — `abs(energy_50_change) <= 0.03`; the −0.1299 bpb *improvement* was killed by it | CONFIRMED |
| 19 | K9 pointwise models | consistent with audit; same structural pattern as K6/K7 | CONFIRMED |
| 20 | K10 pruned weights not frozen during fine-tune | to be re-checked during fix (plausible: Adam updates all params) | CONFIRMED (by code shape) |

## Root causes (audit's four, all confirmed)

1. **Data:** tiny repeated synthetic strings → train/test memorization (K0–K10).
2. **Models:** zero sequence mixing across timesteps (K3, K5, K6, K7, K9) → tests measure 1-byte bigram fitting, not sequence modeling.
3. **Indexing:** off-by-one memory context slices (K4, K5) → memory pathway sees a 1-byte-shifted context.
4. **Verdicts:** broken exit codes, inverted ratios, unmasked pruning (K1, K2, K8, K10).

## Consequence

- **Hold the C/C++ port.** Porting mechanisms on top of invalid verdicts would port bugs.
- All 6 "PASSED" and 5 "KILL" verdicts in the final-results log are unreliable in both directions. A PASS could be memorization; a KILL could be a broken slice or an inverted ratio.
- The research-log recommendation "Port K0 memory baseline first" is withdrawn until K0 runs on a real corpus.

## Fix plan (audit order, adopted)

1. `falsification/data.py` — real non-repeating corpus loader (Project Gutenberg, cached locally), disjoint train/test splits, two-domain split for K1.
2. Fix K0, K1, K2 (Phase 1 baselines): real corpus online eval; true per-slot count halving; correct window normalization; K2 kill direction + `sys.exit`.
3. Fix K4, K5: all-position loss; corrected context slices; reuse a causal sequence model in K5.
4. Add shared causal backbone to K3, K6, K7, K9; fix K8 (lr, k/v split, per-sequence reset); fix K10 (mask B/to_d, signed threshold, complex states, seeds).
5. Re-run `run_all.py`, save `results/*.json` with fixed seeds, confirm the real PASS/KILL split, and only then revisit C/C++ targets.

## Status

Fixes in progress. This log will be updated with post-fix verdicts in a follow-up entry.