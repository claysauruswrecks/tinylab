---
title: SpinorMind
created: 2026-12-26
updated: 2026-12-27
type: entity
name: spinor-mind
tags: [physics-inspired, spinor-dynamics, llg-equation, model-growth, baoab, spinor-memory, ood-detection, adaptive-k-inference]
sources: [raw/articles/spinormind-paper-spinor-fields-2026.md, raw/articles/physics-inspired-attention-spinormind-report-2026.md, raw/articles/frontier_physics_tinylab_llm_mechanisms.md]
confidence: low
related_entities: [cirnosad, designerofevery]
related: [fold-kv, multipole-bins, physics-inspired-attention-mechanisms, hybrid-fast-slow-memory, coherence-lattice, coherence-llm]
---

# SpinorMind

**Status:** research artifact (unverified; all numbers self-reported)
**Author:** Dzianis Sachak (GitHub: SachekDenis; also referenced as whyarethis)
**GitHub:** [SachekDenis/SpinorMind](https://github.com/SachekDenis/SpinorMind) (MIT)
**Paper:** "Spinor Fields Are All Attention Needed: Transformers as Coarse Emulators of Physical Sequence Dynamics" (December 2026; EN/RU markdown + LaTeX in repo)
**Related:** Fold-KV, coherence-lattice, coherence-llm

## Summary

SpinorMind is a physics-inspired LLM architecture claiming to prove 1M+ token context in flat O(1) time on a single laptop CPU. The paper (fetched 2026-12-27) describes **six coupled physical levels** — the earlier wiki summary listed five; Level 6 was added in the current paper version:

1. Unitary SU(2) spinor transport with Gilbert-like selective dissipation (LLG-discretized: isometric precession + rank-1 erasure/write)
2. CFL-stabilized variational Lyapunov latent dynamics (exact gradient field on a Helmholtz free energy; curl-free by construction)
3. UV/IR spectral field decomposition + semantic product-key crystal (Wilsonian scale separation; episodic spinor-LSH on NVMe)
4. Self-adapting Barnes-Hut attention in position-invariant NoPE space (3-level stratified semantic-IVF + partial-RoPE YaRN + entropy-adaptive thermodynamic top-P + random-phase far-field multipoles)
5. Three-tier physical memory thermodynamics (pinned hot core + Lagrange-optimal Zipf MoE cache + zero-RAM direct-NVMe)
6. Weyl-SMEM E8 lattice compression (Fisher vierbein + Yang-Mills gauge delocalization + exact 16-bit Weyl Z2^8 bijection of the 5-shell E8 ball)

Claimed origin: sparked by @cirnosad's ("Korobochka") public posts on spinor-geometric state evolution (paper §8 acknowledgments).

## Six Theorems (paper §3; statements verified against paper text 2026-12-27)

1. **SU(2) norm conservation + noise bound + non-Abelian separation:** ‖T_t‖₂ ≤ 1; E[‖ΔΨ_L‖²_F] ≤ Lσ²; diagonal/commuting recurrences cannot represent non-Abelian groups (D4, S4).
2. **CFL-stabilized monotonic Lyapunov convergence:** F decreases monotonically; O(1/K) stationarity; no limit cycles.
3. **Information-theoretic O(1) capacity wall:** via Fano/DP, P_acc ≤ B_state/(N log₂ V) + 1/log₂ V — verbatim recall from a fixed-size state collapses; external storage is mathematically necessary.
4. **Jensen lower bound + random-phase multipole scaling:** cluster sums bounded below by mean-key exponential; incoherent RoPE phase cancellation (O(N_c^-1/2)) requires damped multiplicity (0.25 ln N_c) + leaf-cluster exclusion to prevent filler ghosting.
5. **Lagrange-optimal multi-layer Zipf MoE cache:** KKT conditions ⇒ uniform slot allocation across layers is globally optimal (independent of per-layer byte sizes).
6. **Exact 16-bit Weyl Z2^8 bijection of the 5-shell E8 ball:** |B10(E8)| = 56,881 < 2^16; factorizes into 1,371 unsigned patterns (10.71 KB on-chip SMEM) using 59,696 ≤ 2^16 codes (2.250 bpw). **Arithmetic independently recomputed 2026-12-27: shell counts 240·{1,9,28,73,126} sum with shell 0 to 56,881 ✓; 227+1+56+28+280+779 = 1,371 ✓; code total 59,696 ✓.**

## Key Reported Results (self-reported; verified_metrics.json in repo)

- **1,038,504-token pure-CPU laptop proof (0 GPU):** flat ~227 tok/s prefill across 1M tokens; 273.2 MB state RAM; 7/7 PASS incl. 960K-span synthesis in 7.6 GB RAM and 500K-ago retrieval in 5.6 GB RAM. **Runs on pre-trained Qwen4-35B-A3B weights** (paper §7 Limitation 1 admits this).
- **200K RTX 4080 proof:** 874.4 tok/s prefill; 6/6 PASS incl. zero-RAM NVMe mode.
- **Level 6 E8 (exp39):** all 10,496 MoE experts 18.21 GB → 9.29 GB VRAM (2.250 bpw); 117–192 tok/s decode; 5/5 on 100,650-token zero-hint benchmark.
- **Level 1 micro-benchmarks (exp8):** 100% exact D4 tracking to L=1024 with 1,496 params; flat length extrapolation 23.29 → 23.98 PPL at L=2048 vs Llama 17.66 → 77.33; 2.77× noise tolerance.
- **H4 (exp36):** GENERIC metriplectic Level 2 + D'Alembert regularization ⇒ 100% monotonic Hamiltonian descent at 8× OOD depth; halting by physical speed auto-allocates 6.44 → 10.05 thinking steps (+56%) with zero difficulty supervision.
- **SU(2)+Glial model:** 2.108 bpb on WikiText-2 (425K params).

## Honest Limitations (paper §7, self-stated)

1. The 1M-token demos wrap pre-trained Qwen4-35B-A3B; testing the native scaling hypothesis (H1) from scratch at >7B needs large-scale pretraining compute.
2. Exhaustive global aggregation (exact counting across 1M tokens) inherently requires Ω(L) read bandwidth — no sub-linear mechanism bypasses this without pre-indexed summaries.

## Critiques and Verification Status

- **Report critique (§2 of the user-provided digest, attribution unknown):** the physical unification does not hold as a fundamental derivation — attention is already exactly a Gibbs expectation and a restricted update already has a Hopfield Lyapunov function; the multipole damping rule violates partition consistency; two claims admit counterexamples; the 1M demo uses a pretrained hybrid + SSD storage + high-memory prefill. Full treatment: [[physics-inspired-attention-mechanisms]] §6.
- **Cross-check (2026-12-27):** the paper's own limitations section confirms the pretrained-hybrid point. The E8 arithmetic checks out. The Gibbs/Hopfield prior-art claims are textbook-correct (2008.02217 authors verified: Ramsauer et al.).
- **Evidence assessment:** repo exists, paper exists, results JSON exists — but **author assertion only** for every number; not independently run.
- **Deployment hold** from coherence-lattice README: three runtime defects (position scaling, rollback, model support).
- **Negative results published** in-repo: "0/6 clean dec" on knife-edge tests; Fold added to linear RoPE saved cache space but failed to improve prediction loss over RoPE alone.

## Earlier Mechanism Notes (from §14 ingest, still valid)

### SU(2) Spinor State
- Non-commutative quaternion state instead of complex phases
- Keeps word order natively (phase addition commutes, quaternions do not)
- Keeps norm 1 exactly, quantises well

### Multipole Memory
- Barnes-Hut-style binning of attention keys
- Each bin stores mean key/value, count, covariance factor
- Same object as Fold-KV's bins and SpinorMind's "multipoles"
- Monopole: log N + β·q·μ; Quadrupole: monopole + ½β²·qᵀΣq → [[multipole-bins]]

### Fold-KV Long Context
- Lossy mode: active KV flat W + O(log T) forever
- Reversible mode: exact buried-passkey recovery at 16K/64K/128K
- 422 t/s prefill, 40.07 t/s decode, 14.50 GiB RSS with 12 bins on Gemma 4 26B-A4B → [[fold-kv]]

## tinylab Relevance

- **V1 (multipole bins):** the cumulant summary of the past — accurate when bins are coherent (R̄ ≥ 0.7), stops helping at R̄ ≈ 0.5
- **J6 (integer SU(2) spinor core):** a new cell beside the SSD block, looped by loop_block.py
- **Fold-KV at 1M:** relevant for context extension testing in CompositionModel
- Independent support for the two-speed hybrid (§11 reconstruction) → [[hybrid-fast-slow-memory]]
- The Gibbs/Hopfield identity result (report §3.1–3.2) is a useful sanity anchor: any "new physics" stability claim should first be checked against the existing attention-as-statistical-mechanics literature.

## References

- Paper (fetched 2026-12-27, complete; sha256 in raw capture frontmatter): raw/articles/spinormind-paper-spinor-fields-2026.md
- User-provided digest report: raw/articles/physics-inspired-attention-spinormind-report-2026.md
- Paper online: [SPINORMIND_PAPER.md](https://raw.githubusercontent.com/SachekDenis/SpinorMind/main/paper/SPINORMIND_PAPER.md)
- See also: [[physics-inspired-attention-mechanisms]], [[fold-kv]], [[coherence-lattice]], [[cirnosad]], [[whyarethis]], [[tinylab-section13-deep-jungle]]