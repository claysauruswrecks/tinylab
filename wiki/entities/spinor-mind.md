---
title: SpinorMind
created: 2026-12-26
updated: 2026-12-28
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

## Offline Code Excerpt — CFL Free-Energy Relaxation Core (verbatim)

Verbatim excerpt from [`SachekDenis/SpinorMind`](https://github.com/SachekDenis/SpinorMind) — `emulator/spinormind_v5.py` @ `main`, fetched 2026-12-28.
Level 2 of the paper: the bounded-parameter free energy `F(s) = -<s,h> - 0.5 sᵀJ_sym s - Σ log cosh(Ws+b)`, its exact gradient, and the CFL-safe adaptive-step relaxation loop (Theorem 2's monotonic descent). Frobenius-norm bounding gives the global Lipschitz constant ≤ 6 used by the step-size rule.
Not vendored as a submodule (wiki policy); the excerpt plus the page text is enough to re-derive a fresh implementation offline.
Live status of all referenced repos: [[code-repos]].

```python
    def _bounded_params(self) -> Tuple[torch.Tensor, torch.Tensor, float]:
        J = 0.5 * (self.J_raw + self.J_raw.T)
        # Bound Frobenius norm => strict upper bound on spectral norm ||J||_2 <= ||J||_F <= 2.0, ||W||_2 <= 2.0!
        J_b = J / (1.0 + J.norm() / 2.0)
        W_b = self.W_raw / (1.0 + self.W_raw.norm() / 2.0)
        # Global Lipschitz constant of h_eff(s) is <= ||J_b||_2 + ||W_b||_2^2 <= 2 + 4 = 6.0!
        return J_b, W_b, 6.0

    def free_energy(self, s: torch.Tensor, h_ext: torch.Tensor) -> torch.Tensor:
        # s: (..., C, 3), h_ext: (..., D) -> scalar energy (...)
        sf = s.float().reshape(*s.shape[:-2], self.D)
        hf = h_ext.float()
        J_b, W_b, _ = self._bounded_params()
        e_ext = -(sf * hf).sum(dim=-1)
        e_J = -0.5 * (sf * (sf @ J_b)).sum(dim=-1)
        u = F.linear(sf, W_b, self.b.float())
        au = u.abs()
        e_pot = -(au + F.softplus(-2.0 * au) - math.log(2.0)).sum(dim=-1)
        return e_ext + e_J + e_pot

    def grad_neg_energy(self, s: torch.Tensor, h_ext: torch.Tensor) -> torch.Tensor:
        sf = s.float().reshape(*s.shape[:-2], self.D)
        hf = h_ext.float()
        J_b, W_b, _ = self._bounded_params()
        u = F.linear(sf, W_b, self.b.float())
        h = hf + (sf @ J_b) + F.linear(torch.tanh(u), W_b.T)
        return h.view(*s.shape)

    def relax(
        self,
        s: torch.Tensor,
        h_ext: torch.Tensor,
        n_steps: int = 4,
        halt_eps: float = 0.0,
        track_energy: bool = False,
    ):
        """
        CFL-guaranteed monotonic Lyapunov relaxation on (S^2)^C.
        Adaptive local CFL step dt_eff = dt_base / (1 + alpha_max * ||h_eff||_max) ensures exact
        discrete-time descent F(s_{k+1}) <= F(s_k) on 100.0% of steps without backtracking!
        """
        s_cur = s.float()
        hf = h_ext.float()
        # Reshape gamma/alpha to broadcast cleanly against (..., C, 3)
        lead_ones = (1,) * (s_cur.ndim - 2)
        gam = self.gamma.float().view(*lead_ones, self.C, 1)
        alp = F.softplus(self.alpha.float()).clamp(0.2, 2.0).view(*lead_ones, self.C, 1)

        energies, deltas = [], []
        if track_energy:
            energies.append(self.free_energy(s_cur, hf).mean().item())

        k_used = 0
        s_prev = s_cur
        for ki in range(n_steps):
            s_prev = s_cur
            h_eff = self.grad_neg_energy(s_cur, hf)
            # CFL-safe per-spin step bound: keeps ||w|| small enough that Cayley-LLG strictly descends F!
            h_norm = h_eff.norm(dim=-1, keepdim=True).clamp_min(1.0)
            dt_cfl = self.dt_base / (1.0 + 0.5 * h_norm)
            s_next = llg_step(s_cur, h_eff, gamma=gam, alpha=alp, dt=dt_cfl)
            d2 = (s_next - s_cur).pow(2).mean().item()
            if track_energy:
                deltas.append(math.sqrt(max(d2, 0.0)))
                energies.append(self.free_energy(s_next, hf).mean().item())
            s_cur = s_next
            k_used = ki + 1
            if halt_eps > 0.0 and ki >= 1 and d2 < halt_eps:
                break

        if track_energy:
            return s_cur, s_prev, k_used, energies, deltas
        return s_cur, s_prev, k_used
```

## References

- Paper (fetched 2026-12-27, complete; sha256 in raw capture frontmatter): raw/articles/spinormind-paper-spinor-fields-2026.md
- User-provided digest report: raw/articles/physics-inspired-attention-spinormind-report-2026.md
- Paper online: [SPINORMIND_PAPER.md](https://raw.githubusercontent.com/SachekDenis/SpinorMind/main/paper/SPINORMIND_PAPER.md)
- See also: [[physics-inspired-attention-mechanisms]], [[fold-kv]], [[coherence-lattice]], [[cirnosad]], [[whyarethis]], [[tinylab_section13_deep_jungle]]