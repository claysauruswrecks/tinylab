# SpinorMind

**Status:** research artifact (unverified)
**Author:** whyarethis / SachekDenis
**GitHub:** [SachekDenis/SpinorMind](https://github.com/SachekDenis/SpinorMind) (MIT)
**Related:** Fold-KV, coherence-lattice, coherence-llm

## Summary

SpinorMind is a physics-inspired LLM architecture that claims to prove 1M+ token context in flat O(1) time on a single laptop CPU. It is built on five "levels":

1. LLG precession + Gilbert damping on a spinor state
2. Lyapunov free-energy descent loop
3. UV/IR spectral split with spinor-LSH episodic memory
4. Barnes-Hut attention in the NoPE subspace
5. Three-tier RAM/VRAM/NVMe memory

## Key Mechanisms

### SU(2) Spinor State
- Non-commutative quaternion state instead of complex phases
- Keeps word order natively (phase addition commutes, quaternions do not)
- Keeps norm 1 exactly, quantises well
- The "SU(2)+Glial" model scores 2.108 bpb on WikiText-2 (425K params)

### Multipole Memory
- Barnes-Hut-style binning of attention keys
- Each bin stores mean key/value, count, and covariance factor
- Same object as Fold-KV's bins and SpinorMind's "multipoles"
- Monopole: log N + β·q·μ; Quadrupole: monopole + ½β²·qᵀΣq

### Fold-KV Long Context
- Lossy mode: active KV flat W + O(log T) forever
- Reversible mode: exact buried-passkey recovery at 16K/64K/128K
- 422 t/s prefill, 40.07 t/s decode, 14.50 GiB RSS with 12 bins on Gemma 4 26B-A4B

## Evidence Assessment

- **Repo exists**, paper exists, results JSON exists
- **Author assertion only** for every number — not independently run
- **Deployment hold** from coherence-lattice README: three runtime defects (position scaling, rollback, model support)
- **Negative results published**: "0/6 clean dec" on knife-edge tests; Fold added to linear RoPE saved cache space but failed to improve prediction loss over RoPE alone

## tinylab Relevance

- **V1 (multipole bins)**: The cumulant summary of the past — accurate when bins are coherent (R̄ ≥ 0.7), stops helping at R̄ ≈ 0.5
- **J6 (integer SU(2) spinor core)**: A new cell beside the SSD block, looped by loop_block.py
- **Fold-KV at 1M**: Relevant for context extension testing in CompositionModel
- Independent support for the two-speed hybrid (§11 reconstruction)

## References

- Paper: [SPINORMIND_PAPER.md](https://raw.githubusercontent.com/SachekDenis/SpinorMind/main/paper/SPINORMIND_PAPER.md)
- See also: [[fold-kv]], [[coherence-lattice]], [[cirnosad]], [[whyarethis]], [[tinylab-section13-deep-jungle]]
