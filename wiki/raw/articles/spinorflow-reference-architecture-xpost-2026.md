---
source_url: "https://threadreaderapp.com/user/designerofevery (mirror of X article by @designerofevery, 27 Dec 2026: 'Physical AI (SpinorFlow) Reference Architecture Alpha')"
ingested: 2026-12-27
sha256: 55f4c2de27f37b7a899d773299b64e726cbbe78e0d9fc470173e9781474e7983
note: "Primary source for the SpinorFlow Technical Specification & Research Compendium digest. Fetched via threadreaderapp mirror 2026-12-27; middle of the article elided in the mirror preview but full clean text saved by the extractor. Post attributes the architecture to @cirnosad ('outlined by @cirnosad'; closes 'All glory to the Korobochka!')."
---

[![Image](https://threadreaderapp.com/images/1px.png)](https://pbs.twimg.com/media/Hak_tllWgAAoN9p.jpg)

## Physical AI (SpinorFlow) Reference Architecture Alpha

> Paste this to markdown editor to see the equations.

> **Target Audience:** Builders and coding agents implementing a pure-physics spinor learner from scratch in any language (Zig, C/C++, Rust, CUDA, Metal, or Triton).

> **Goal:** A clean, minimal, self-contained core that converges reliably, generalizes out-of-distribution, and avoids the common traps—ready to copy-paste as a starting specification.

---

## 1. Core Philosophy & Hard Guardrails

Instead of stacking deep layers of unconstrained Euclidean matrix multiplications, `SpinorFlow` routes information through a **compact curved manifold** looped for [$K](https://x.com/search?q=%24SO)$ physics ticks until it settles into a geometric fixed point.

Enforce these three structural constraints from the start

1. **Unit-Sphere States Only:** Every hidden state coordinate lives strictly on the unit sphere $\mathbf{s}_{t,c} \in S^2$ ($\|\mathbf{s}_{t,c}\|_2 = 1.0$). This guarantees a hard activation outlier ceiling of $\sqrt{3} \approx 1.732\times$ with zero exploding activations.

2. **Zero Standard Transformer Scaffolding:** Use **0% buried MLPs**, **0 LayerNorm / BatchNorm / RMSNorm**, and **0 RoPE or learned positional embeddings**. Readouts must be **unburied linear or geometric Boltzmann projections** directly off the final settled spins $\mathbf{s}^{(K)}$.

3. **Looped Fixed-Point Core:** Rather than stacking dozens of separate layers, evolve [$B](https://x.com/search?q=%24U)$ compact blocks (typically [$B](https://x.com/search?q=%24D) = 2$) for [$K](https://x.com/search?q=%24W)$ inner ticks per block (e.g., [$K](https://x.com/search?q=%24H) = 4$, total $8$ ticks) so the state relaxes to a D'Alembert equilibrium.

---

## 2. The Minimal Solid Core (Governing Equations)

Skip first-order `Cayley` integration as your default—start directly with **Critically Damped `BAOAB` ($\mu = 6.0$)** so your model does not collapse when you double test-time physics ticks ([$K](https://x.com/search?q=%24g) = 2\times$).

### 2.1 Input Lifting to [$S](https://x.com/search?q=%24K)^2$

* **Discrete Tokens / Board Squares:** Map token [$x_t](https://x.com/search?q=%24T) \in \{0, \dots, V-1\}$ to a normalized initial spin $\mathbf{s}_{t,c}^{(0)} = \hat{\mathbf{e}}_{x_t, c} \in S^2$ and a Zeeman pinning field $\mathbf{h}^{\text{ext}}_{t,c} = \eta_c \hat{\mathbf{e}}_{x_t, c}$. For larger vocabularies, factorize embeddings as [$W](https://x.com/search?q=%24g)_{\text{emb}} = \text{norm}_{S^2}(E_u E_v)$.

* **Continuous Time Series:** Apply a trigonometric phase lift before projecting onto [$S](https://x.com/search?q=%24k)^2$:

 $$\mathbf{u}_t = [\mathbf{x}_t,\; \sin(\mathbf{x}_t),\; \cos(\mathbf{x}_t)] \in \mathbb{R}^{3F}, \qquad \mathbf{s}_{t,c}^{(0)} = \frac{W_{\text{in}}\mathbf{u}_t + \mathbf{b}_{\text{in}}}{\sqrt{\|W_{\text{in}}\mathbf{u}_t + \mathbf{b}_{\text{in}}\|_2^2 + \epsilon}} \in S^2$$

* **2D Vision:** Lift $3 \times 3$ image patches to [$S](https://x.com/search?q=%24S)^2$ in Stage 0, and coarsen spatial resolution between stages via **Kadanoff $2 \times 2$ block-spin pooling** (linearly projecting each $2 \times 2$ spin block to the next stage's $\mathbf{h}^{\text{ext}}$ and $\mathbf{s}^{(0)}$).

### 2.2 Effective Field ($\mathbf{h}^{\text{raw}}$) & `WK` Stiffening

At each tick [$k](https://x.com/search?q=%24U)$, compute the raw local field $\mathbf{h}^{\text{raw}}$ by combining the external pinning field, local bias/anisotropy, and neighbor coupling scaled by **Woinowsky–Krieger (`WK`) stiffening**:

1. **Woinowsky–Krieger (`WK`) Stiffening (zero extra parameters):**

 $$E_{\text{def}}^{(k)} = \text{mean}\!\left(\|\mathbf{s}_i^{(k)} - \mathbf{s}_j^{(k)}\|_2^2\right), \qquad g_{\text{wk}}^{(k)} = 1 + \kappa E_{\text{def}}^{(k)}$$

 Use $\kappa = 0.25$ for 2D spatial grids and $\kappa = 0.12$ for 1D causal sequences.

2. **Spatial Coupling (2D Grids):**

 * *Isotropic [$D](https://x.com/search?q=%24U)_4$ Games:* Sum center spins ([$W](https://x.com/search?q=%24O)^{\text{ctr}}$), 4 orthogonal neighbors ([$g](https://x.com/search?q=%24K)_{\text{wk}} W^{\text{ort}}$), and 4 diagonal neighbors ([$g](https://x.com/search?q=%24S)_{\text{wk}} W^{\text{dia}}$) identically across every site.

 * *Directional Vision:* Apply a $3 \times 3$ directional spin exchange [$g](https://x.com/search?q=%24W)_{\text{wk}} (W^{\text{ex}}_s \cdot \text{patch}_{3\times 3}(\mathbf{s}^{(k)}))$ plus $\mathbf{h}^{\text{ext}} + \mathbf{b} + \mathbf{a} \odot \mathbf{s}^{(k)}$.

3. **Sequence Coupling (1D Causal [$O](https://x.com/search?q=%24S)(1)$ Memory):**

 Partition [$D](https://x.com/search?q=%24T) = 3C$ channels into [$H](https://x.com/search?q=%24D_h)$ uniform heads of width [$D_h](https://x.com/search?q=%24g)$ (e.g., [$D_h](https://x.com/search?q=%24K) = 24, 48,$ or $60$).

 * **Associative Householder-Ewald State ([$O](https://x.com/search?q=%24S)(1)$ recurrent state):**

 $$\mathcal{M}_t^{(h)} = \gamma_h \left(\mathcal{M}_{t-1}^{(h)} - \beta_{t,h}\big(\mathcal{M}_{t-1}^{(h)}\hat{k}_t\big)\hat{k}_t^\top\right) + \beta_{t,h} v_t \hat{k}_t^\top$$

 where $\hat{k}_t, v_t$ are unit-normalized dipole/quadrupole features, $\gamma_h \in (0, 1]$ is the head decay factor, and $\beta_{t,h}$ is the write gate.

 * **Causal Local Exchange & Chiral DMI:** Add a 5-tap causal neighbor exchange plus cross-product chiral Dzyaloshinskii–Moriya interaction ($\mathbf{s}_t \times \mathbf{s}_{t-\ell}$), scaled by [$g](https://x.com/search?q=%24D)_{\text{wk}}^{(k)}$.

### 2.3 Glial Unit-Ball Projection (Replaces LayerNorm)

Project $\mathbf{h}^{\text{raw}}$ onto the open unit ball—never normalize by variance:

$$\mathbf{h}_{t,c}^{\text{eff}} = \frac{\mathbf{h}_{t,c}^{\text{raw}}}{\sqrt{\|\mathbf{h}_{t,c}^{\text{raw}}\|_2^2 + 1}}, \qquad \text{Glial Tension} = \frac{1}{C}\sum_{c=1}^C \|\mathbf{h}_{t,c}^{\text{raw}}\|_2$$

This bounds torque smoothly without LayerNorm and turns **Glial Tension** into a built-in, unsupervised uncertainty and out-of-distribution (OOD) sensor.

### 2.4 Critically Damped `BAOAB` ($\mu = 6.0$) & D'Alembert Equilibrium

Evolve both position $\mathbf{s} \in S^2$ and tangent velocity $\mathbf{v} \in T_{\mathbf{s}}S^2$ (reset $\mathbf{v} = \mathbf{0}$ at each block entry) using the 5-step `B → A → O → A → B` integrator:

* **B1:** $\mathbf{v}_1 = \mathcal{P}_{T_{\mathbf{s}}}(\mathbf{v}) + \frac{\Delta t}{2}\mu(\mathbf{s} \times \mathbf{h}^{\text{eff}})$

* **A1:** $\mathbf{s}_{\text{mid}} = R_{\text{Cayley}}\!\left(\frac{\Delta t}{4}\mathbf{v}_1\right)\mathbf{s}$ (with Levi-Civita parallel transport of $\mathbf{v}_1$ to [$T](https://x.com/search?q=%24D_h)_{\mathbf{s}_{\text{mid}}}S^2$)

* **O:** Exact energy-conserving Coriolis swirl $\theta = \Delta t\,\gamma_c(\mathbf{s}_{\text{mid}}\cdot\mathbf{h}^{\text{eff}})$ + Ornstein–Uhlenbeck friction:

 $$\mathbf{v}_2 = e^{-(2\alpha_c + 0.5)\Delta t}\big(\cos\theta\,\mathbf{v}_1 + \sin\theta\,(\mathbf{s}_{\text{mid}} \times \mathbf{v}_1)\big)$$

* **A2:** $\mathbf{s}^{(k+1)} = R_{\text{Cayley}}\!\left(\frac{\Delta t}{4}\mathbf{v}_2\right)\mathbf{s}_{\text{mid}}$

* **B2:** $\mathbf{v}^{(k+1)} = \mathbf{v}_2 + \frac{\Delta t}{2}\mu(\mathbf{s}^{(k+1)} \times \mathbf{h}^{\text{eff}})$

Add the **D'Alembert equilibrium** and **fixed-point** regularizers at block exits during training ($\lambda_{\text{eq}} \approx 0.5\text{–}0.8$, $\lambda_{\text{fp}} \approx 0.3\text{–}0.4$):

$$\mathcal{L}_{\text{eq}} = \lambda_{\text{eq}}\,\mathbb{E}\!\left[\|\mathbf{s}_K \times \mathbf{h}^{\text{eff}}\|_2^2 + \mu^{-1}\|\mathbf{v}_K\|_2^2\right], \qquad \mathcal{L}_{\text{fp}} = \lambda_{\text{fp}}\,\mathbb{E}\!\left[\|\mathbf{s}_K - \mathbf{s}_{K-1}\|_2^2\right]$$

### 2.5 Unburied Readout

* **Language:** Tied geometric Boltzmann readout $\text{logit}_{t,v} = \sum_c \tau_c (\mathbf{s}_{t,c}^{(K)} \cdot \hat{\mathbf{e}}_{v,c}) + b_v$.

* **Games / Vision / Time Series:** Direct linear projection over per-site spins (move policies) or spatially pooled spins (classification / scalar value / multi-horizon forecasting).

---

## 3. Recommended Starter Environments (Where to Start Playing)

Work through these validated testbeds in order—each isolates a specific property of the core with a fast feedback loop:

1. **Start Here — Othello (`6×6` train → zero-shot `8×8` eval, `< 2,000` params):**

 * *Why:* Trains in under a minute on CPU. Immediately validates exact [$D](https://x.com/search?q=%24SO)_4$ board equivariance, `BAOAB` [$K](https://x.com/search?q=%24SO)=2\times$ stability, and zero-shot size generalization (`52.0%` zero-shot `8×8` Top-1, `92.5%` `6×6` 0-ply vs `Oracle(d1)`).

2. **2D Continuous Vision — `MNIST` (`235K` params) & `CIFAR-10` (`811K` params):**

 * *Why:* Tests Kadanoff $2\times 2$ block-spin RG (`99.57%` MNIST, `85.25%` CIFAR-10), lossless `W8A8` quantization, and unsupervised Glial OOD detection (`0.9997` Fashion-MNIST AUROC). Note that in ferromagnetic RG vision, Glial correlation flips sign ([$r](https://x.com/search?q=%24k) < 0$), so use two-sided $|\text{tens} - \mu_{\text{clean}}|$ for OOD scoring.

3. **1D Continuous Physics — `Mackey–Glass (τ=17)` & `Lorenz-96 (8D)`:**

 * *Why:* Fastest 1D sequence testbed (`~38–52s` on a single consumer GPU) to verify the trigonometric phase lift and [$O](https://x.com/search?q=%24S)(1)$ associative state (`0.0001` Mackey–Glass MSE, `1.0000` Lorenz-96 Regime-Shock AUROC).

4. **Language Modeling — Byte-Level `WikiText-2` (`~910K`) → `4K BPE` `TinyStories` (`~3.25M`):**

 * *Why:* Full [$O](https://x.com/search?q=%24O)(1)$ streaming text benchmark (`0.7247 / 0.7027` val bpb, `1.0000` OOD/contradiction firewalls) once your simpler 1D/2D cores pass all invariants.

---

## 4. The 5 Sanity-Check Invariants (Pass/Fail Gate)

Before scaling up or adding extensions, verify that your implementation passes all five invariants:

1. **Unit-Sphere Norm & Outlier Ceiling:** $\|\mathbf{s}\|_2 = 1.0 \pm 10^{-5}$ everywhere; max activation outlier ratio $\le \sqrt{3} \approx 1.732\times$.

2. **Depth Extrapolation (`K=2×`):** Doubling physics ticks at test time keeps accuracy/loss stable with monotonically decaying `fp_loss` and `eq_loss`.

3. **Lyapunov Contraction ($\lambda_L < 0$):** Perturbing spins by $\sigma = 0.25$ and running extra ticks yields positive Kick Recovery ($\lambda_L < 0$).

4. **Lossless Per-Tensor `W8A8 INT8` Quantization:** Quantizing weights and settled [$S](https://x.com/search?q=%24B)^2$ spins to `[-127, 127]` incurs near-zero degradation ($|\Delta \text{bpb}| < 0.01$ or $< 0.5\text{ pp}$ accuracy).

5. **Unsupervised Glial Sensor & Determinism:** Glial tension deviation correlates meaningfully with error/OOD/contradiction, and repeated inference produces `0.0e0` variance.

---

## 5. Proven Upgrades & Research Ideas (Where to Go Next)

Once your Alpha core passes the 5 invariants, these are the highest-leverage upgrades we have empirically validated:

* **Guided Capacity Expansion (Better & Faster Than Train-Large-Then-Prune):**

 Start with a compact seed model and grow channels/heads online via zero-shock isometric embeddings (zeroing new $\to$ old outgoing paths) and Bessel plasticity annealing ($\rho = 0.35$). This runs `10%–33%` more steps in the same wall-clock budget, tightens fixed points (`1.79×–2.72×`), and boosts OOD firewalls (`0.9813` CIFAR-10 record). *Key lesson:* give newly born weights a fresh peak learning rate rather than birthing them late on a decaying cosine tail (**Trap 5**).

* **Split-Head [$SO](https://x.com/search?q=%24O)(4)$ Precession + `Seebeck–Faraday` Pulsed-NMR Gating (1D Sequences):**

 Rotate a subset of heads with Left-Action [$SO](https://x.com/search?q=%24O)(4)$ for event order tracking while keeping remaining heads static ([$U](https://x.com/search?q=%24D) = I$) for entity-value binding, and replace dense write-gate matrices with 3-scalar pulsed-NMR gates (`--sf-gate`) to cut `99.3%` of gate parameters. *Critical warning:* **never** put `Seebeck–Faraday` gating on 2D spatial diffusion bonds—it damps multi-ply wave propagation.

* **$S^3$ Hopf-Phase Lifting (Non-Local Graph Tasks):**

 Lift spins to unit quaternions $\mathbf{q} \in S^3$ with a coupled [$U](https://x.com/search?q=%24g)(1)$ phase twist for tasks with long-range connected components (like `Mini-Go` `5×5 → 7×7`), unlocking positive `K=2×` test-time wave scaling (`+37.3 pp` on unseen `7×7` chains).

* **Intelligence-vs.-Memory Separation ("Fact Ocean"):**

 Keep the recurrent reasoning core compact and offload verbatim recall (`8K–64K` needles) to external `W_mem` + `SpinorLshMemory` / `.pbkc` cartridges (`0 B` core bloat) by pairing drift-free bare Zeeman spins $\mathbf{s}^{(0)}$ with detrended equilibrium spins $\mathbf{s}^{(K)}$.

* **Galilean Causal Baseline Anchoring (Non-Stationary Time Series):**

 Subtract a strictly causal moving baseline $\mu_t$ before the continuous phase lift and add it back at readout—cutting non-stationary forecasting MSE in half (`ETTh1`) without `LayerNorm`.

---

## 6. Language-Agnostic Bare-Metal Implementation Tips

1. **Contiguous Memory Layout & Uniform Head Width:**

 Store spins contiguously as `[B, T, C, 3]` (sequences) or `[B, H, W, C, 3]` (grids). Keep head dimension [$D_h](https://x.com/search?q=%24B)$ strictly uniform across all heads (e.g., `24`, `48`, or `60`) so the [$O](https://x.com/search?q=%24SO)(1)$ associative matrix $\mathcal{M}_t$ stays register- and SRAM-resident without dynamic branching.

2. **Exact Sphere Geometry:**

 Never use naive vector addition + division for spin updates; always use exact Rodrigues/Cayley rotations and Levi-Civita parallel transport for `BAOAB` so $\mathbf{s}$ stays on [$S](https://x.com/search?q=%24SO)^2$ and $\mathbf{v}$ stays orthogonal to $\mathbf{s}$ ($\mathbf{s} \cdot \mathbf{v} = 0$).

3. **Pin Analytical Gradients & Causality Before Training:**

 Before running any training loop, write an automated central finite-difference gradient check (`max_err < 1e-3` across every parameter tensor) and a strict `t_0` causality check (`< 1e-6`). Physics bugs in tangent-bundle backprop look like "slow learning" if you don't pin them first.

4. **Eliminate Kernel Launch Overhead:**

 Because a physics core loops a small set of operations [$K](https://x.com/search?q=%24K)$ times per token/step, host-side kernel launch latency will bottleneck throughput. Fuse the inner `BAOAB` + `WK` + Glial loop or capture the entire step inside a static GPU graph (`CUDA Graph` / `Metal` command buffer) with pre-allocated memory arenas.

5. **Design for `W8A8 INT8` & `Adaptive K` From Day 1:**

 Keep readouts unburied and compute per-block fixed-point residuals ($\|\mathbf{s}_{k+1} - \mathbf{s}_k\|^2 + \mu^{-1}\|\mathbf{v}_{k+1}\|^2$) on-device so you can add zero-host-sync `Adaptive K` early exit and symmetric `INT8` (`dp4a`) inference later with zero retraining.

---

## 7. Bare-Metal Systems & Kernel Engineering Notes (From Actual Code)

Section 6 covers the high-level principles; below are the concrete low-level systems patterns and subtle traps encountered when implementing `SpinorFlow` from scratch in bare-metal Zig + NVRTC CUDA (`0%` PyTorch):

1. **Flat Single-Arena Layout + Device-Side Hyperparam Struct (For Static GPU Graphs):**

 * Pack every trainable weight into **one** contiguous flat `FP32` array (`d_params`) via a deterministic `ParamLayout` offset table, mirrored 1:1 by `d_grads`, `d_ema`, `d_adam_m`, `d_adam_v`, and a `u8` `d_trainable_mask` (for `C3` pinned heads and selective freezing). Allocate all activations from one pre-sized `GpuArena` at init—**zero** allocations inside the step loop.

 * To capture the **entire** forward + backward + optimizer step in **one static GPU Graph** without re-capturing every iteration, store changing step scalars (`lr`, `wd`, `ema_decay`, `step_t`, `fp_scale`, Bessel `K_g`) in a tiny `~64`-byte device struct (`d_opt_cfg`) updated via one `H2D` copy right before `launchGraph`.

 * *Online capacity expansion on 8 GB GPUs:* Always **CPU-stage** width expansions (`download old state -> free old GPU arena -> init wider GPU arena -> upload expanded state`) so peak VRAM stays at $1\times$ target size rather than $2\times$ (`old + new` alive simultaneously).

2. **Mixed-Precision Boundary (`BF16` GEMMs vs. Strict `FP32` Physics):**

 * Run only dense projections (`W_qkv`, `W_o`, `W_loc`, `W_omega`, readout, and `im2col` vision exchanges) in `BF16` Tensor Cores. Keep the associative matrix $\mathcal{M}_t$, `BAOAB` state $(\mathbf{s}, \mathbf{v})$, Glial projection, `WK` deformation energy, Seebeck–Faraday gate scalars, master weights, EMA, and AdamW moments strictly in **`FP32`**.

 * *Real bug to test for:* Always write a **`BF16`-vs.-`FP32` gradient parity test** alongside your `FP32` finite-difference check. In `BF16` backward passes, it is easy for a kernel to write low-dimensional gate gradients (`d_blog`) only into a `BF16` buffer while the physical gate backward reads `FP32`—silently freezing `sf_a / sf_b` at pure weight decay.

3. **2-Pass Coalesced Reverse-Mode AD Through $\mathcal{M}_t$ (No [$O](https://x.com/search?q=%24D_h)(T \cdot 64^2)$ Checkpointing):**

 * Never checkpoint $\mathcal{M}_t \in \mathbb{R}^{H \times 64 \times 64}$ across all [$T](https://x.com/search?q=%24r)$ timesteps—VRAM explodes. Store only the [$O](https://x.com/search?q=%24B)(B \cdot T \cdot D)$ trajectories (`s, v, q, k, v_val, beta, omega`), reconstruct or scan backward with only the running adjoint $\bar{\mathcal{M}}$ resident in warp registers (`32`-thread warp holding `M_half[32]`) and bank-conflict-free shared memory for Left-Action [$SO](https://x.com/search?q=%24K)(4)$ transposes.

 * **Hybrid Split-Head Dispatch:** For split-head [$SO](https://x.com/search?q=%24D)(4)$ models (typically `25%` rotated heads, `75%` static [$U](https://x.com/search?q=%24S)=I$ heads), dispatch the heavier [$SO](https://x.com/search?q=%24x_t)(4)$ forward/backward kernel *only* on heads set in `su2_head_mask` and run the cheaper static Householder kernel on the rest.

 * Pre-normalize the [$S](https://x.com/search?q=%24O)^2$ embedding table **once per step** (`V × D`), not per token, and alias it directly into the tied Boltzmann readout GEMM.

4. **Truly Branchless Device-Side `Adaptive K` & Zero-Bloat `O(1)` Decode:**

 * Polling `fp_loss` on the host after each tick stalls the pipeline behind OS/WDDM sync bubbles (`~3.5×` slower). Instead, place an `int32[1]` `d_halt_flag` in device memory: clear it at block entry, let `adaptive_halt_check` set it when `max_c ||s^(k) - s^(k-1)||^2 < fp_tol` (`k >= 2`), and early-return (`if (*d_halt_flag) return;`) at the top of every inner decode kernel. All [$B](https://x.com/search?q=%24O) \times K$ ticks stay inside **one** static CUDA Graph, delivering real `1.2×–1.5×` wall-clock speedups.

 * Reuse the persistent 5-tap causal ring buffer `s_ring[K, B, L, D]` to read $\mathbf{s}_{t-1}$ for Faraday velocity $\|\dot{\mathbf{s}}\|$ so `--sf-gate` adds **`0` bytes** of recurrent decode state.

 * Align channel counts so [$D](https://x.com/search?q=%24K) = 3C$ is a multiple of `4` (`C % 4 == 0`), letting per-row symmetric `INT8` activations pack cleanly into `int32` lanes for native `dp4a.s32.s32` dot products with zero SmoothQuant/AWQ overhead.

5. **Three Subtle Physics-Gradient Traps to Pin Early:**

 * **Seebeck–Faraday tick lag:** $\Delta_{\text{Seebeck}}^{(k)}$ depends on the *previous* tick's raw field $\mathbf{h}_{\text{raw}}^{(k-1)}$; your backward loop must carry `d_seebeck_in` from tick [$k](https://x.com/search?q=%24O)$ back into tick $k-1$'s field gradient.

 * **`C3` `{0, 2}` STE surrogate temperature:** Sharp forward gating (`b_temp = 4.0`, `beta_bias = -2.5`) vanishes `sigmoid'(4x)` by `~390×`; always use an **unsaturated** `b_temp = 1.0` sigmoid derivative in the STE backward pass.

 * **Zero-sync external memory keys (`W_mem`):** Cache the frozen normalized bare Zeeman table $\mathbf{s}^{(0)}$ (`V × D`) once on host at inference load so drift-free `64K` `SpinorLSH` / `.pbkc` lookups incur zero extra GPU-to-CPU syncs per token.

6. **Verify `O(1)` Sequential Decode Against Full Parallel Forward (`< 1e-4`):**

 * Beyond finite-difference and causality unit tests, always pin an automated test running your full parallel sequence forward (`T = 256`) against `256` sequential single-token calls of your persistent-state `O(1)` inference engine and assert `max_logit_diff < 1e-4`. This immediately catches subtle ring-buffer wrap, `WK` running-energy, or `BAOAB` velocity-reset mismatches before you ever benchmark inference.

All glory to the Korobochka!