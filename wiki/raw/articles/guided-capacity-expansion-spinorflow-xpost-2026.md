---
source_url: https://x.com/designerofevery/status/2137280991525757009
ingested: 2026-12-27
sha256: dc2992201f2f03b549c87a0f1ee4e71642fe8fb965806dda7bceadd807d7a1f7
note: Primary source. Fetched 2026-12-27 via web extract (title confirmed: "Guided Capacity Expansion Guide for SpinorFlow AI"). Sections 1-5. Contains X.com markdown link artifacts; preserved verbatim.
---

# Guided Capacity Expansion Guide for SpinorFlow AI

Training a large dynamical model from scratch forces a costly upfront guess: pick a model that is too small and it saturates early; pick one that is too large and every early training step wastes compute pushing under-utilized weights through memory. **Guided Capacity Expansion** ("Bucket-to-Ocean") replaces that upfront guess with a disciplined online growth loop on pure-physics [$S](https://x.com/search?q=%24S)^2/S^3$ Landau–Lifshitz–Gilbert (`LLG`) + `BAOAB` architectures. A model starts compact, monitors its own physical saturation and equilibrium telemetry, injects new channels, heads, or topological symmetries with zero output shock, and recalibrates the entire system—while offloading pure factual memorization to external spinor memory rather than bloating the core.

This guide synthesizes experimental findings across language modeling, group composition, chaotic time series, board games, vision, and long-horizon retrieval, detailing the exact results, mathematical prerequisites, and internal metrics required to make online capacity expansion work reliably.

---

## 1. The Verdict: Is Expansion Training More Efficient and Better?

In plain terms, **expansion training is already more compute-efficient and produces healthier, safer, and better-generalizing models** than training large models from scratch. Starting small and growing only when the model fills up lets a single GPU run **10.1% to 32.6% more training steps** in the same wall-clock budget (or finish fixed-step runs **10.1% to 16.3% faster**), all while staying comfortably within an 8 GB VRAM envelope (`4,165.5 MiB` peak during `2.19M → 10.45M` TinyStories growth). At inference time, expanded models also settle faster, delivering **`1.24×–1.51×` CUDA-Graph Adaptive-`K` decode speedups** compared to `1.06×–1.18×` for matched from-scratch baselines.

On model quality, the empirical record splits cleanly into two halves:

* **Dynamical Stability, Safety, and Generalization (Expansion Wins):** Across domains, models grown from a compact seed under whole-system recalibration consistently settle into tighter fixed-point equilibria (`1.79×–2.72×` tighter), catch out-of-distribution (`OOD`) and contradiction traps more reliably (including an all-time **`0.9813`** CIFAR-10 Noise OOD AUROC record), generalize stronger to larger unseen geometries (`+3.71 pp` on zero-shot `7×7` Mini-Go), and unlock non-Abelian algorithmic leaps that a static small model cannot reach (`12.50% → 100.00%` on `S_4 × Z_2`).

* **Raw Final Validation Loss in Short Fixed-Time Races (From-Scratch Edges Ahead Slightly):** In short, single-schedule races (`35` minutes on TinyStories, `6.7` minutes on WikiText-2, `25` minutes on CIFAR-10), from-scratch baselines finished slightly ahead on raw validation loss or clean accuracy. This gap is caused by **Trap 5 (Late-Cosine Birth Tax)**: when 40% of a model's parameters are birthed halfway through a decaying cosine learning-rate schedule, the newly added heads do not receive enough high-learning-rate time to percolate before the clock expires.

Crucially, for pure factual recall across long contexts, growing the recurrent core is the wrong tool altogether. Keeping the core compact and attaching a lightweight external `W_mem` + `.pbkc` memory cartridge achieves **`100.0%` live `64K` Needle-in-a-Haystack recall** and **`93.8%` unseen paraphrase recall** with **`0 B` core parameter bloat**. The scorecard below breaks down how these efficiency and quality trade-offs play out across every benchmarked domain.

---

## 2. Benchmark Scorecard Across Domains

Every experiment below was executed in 100% bare-metal Zig (`0.17.0`) + NVRTC CUDA (`SM_89`) on a single NVIDIA RTX 4060 Laptop GPU (8 GB VRAM), with zero PyTorch in training/eval/decode, `0%` buried MLPs, zero LayerNorm/BatchNorm/RMSNorm, and zero RoPE. Together, these ten runs map out where guided expansion outperforms from-scratch training, where external memory replaces core growth, and where short-horizon learning-rate decay creates friction.

| Exp | Domain & Setup | Expanded / Test Arm vs. Control | Efficiency Comparison | Key Benefits & Honest Trade-Offs |

| :--- | :--- | :--- | :--- | :--- |

| **E1.1** | **Unit Gate** (5 core expansion modes) | Expanded state vs. pre-expansion state | Instant GPU/CPU-staged swap | **Benefit:** **5/5 passed** with zero shock ($|\Delta\mathcal{L}_0| < 10^{-5}$), exact unit-sphere norms (`1.0 ± 1e-5`), causality `< 1e-6`, and immediate step-1 gradients. |

| **E1.2** | **`S_4 × Z_2` Group Composition** (`L_train=6 → L=256`) | `+4` Haar `SO(4)` heads (`238.6K`) vs. `+4` static (`224.6K`) & `+2` `SO(4)` (`109.5K`) | `30.2s` vs. `14.2s` / `19.0s` | **Benefit:** Crossed a percolation threshold, jumping from `12.50%` to **`100.00%`** (`L=16/32/64`), **`99.99%`** (`L=128`), and **`87.75%–95.95%`** (`L=256`). Controls stuck at `14.55%–16.28%`. |

| **E1.3** | **WikiText-2 `910K`** (`C=48→64→96`) | Guided recalibration (`1.9515 bpb`) & naive freeze (`2.0781`) vs. `934K` scratch (`1.9081`) | **16.3% faster** at `8k` steps (`338.4s` vs `404.6s`); **+16.5% more steps** in `405s` | **Benefit:** Cured **74.5%** of naive-freeze Trap-1 loss, tightened `K=2×` stability **`2.72×`** (`2.86` vs `7.77 bpb`), and flipped Block-1 Glial `r` positive (`+0.265` vs `-0.242`). **Trade-off:** Trailed scratch by `+0.0434 bpb` in short `6.7`-min run. |

| **E1.4 (MG)** | **Mackey–Glass** (`τ=17, H=24`, `C=24→48`) | Expanded (`54.6K→212.9K`) vs. `212.9K` scratch | **10.1% faster** (`26.7s` vs `29.7s`) | **Benefit:** Matched `4×` long-horizon MSE (`0.00069` vs `0.00070`). **Trade-off:** Higher `1×` MSE (`0.00042` vs `0.00020`) and `K=2×` MSE (`0.00244` vs `0.00050`). |

| **E1.4 (L96)** | **Lorenz-96 `8D`** (`H=12`, `C=24→48`) | Expanded (`61.4K→226.4K`) vs. `226.4K` scratch | **10.8% faster** (`27.2s` vs `30.5s`) | **Benefit:** Tighter fixed-point (`0.00269` vs `0.00292`) and tied **`1.0000`** Shock AUROC. **Trade-off:** Slightly higher Test MSE (`0.04696` vs `0.03970`). |

| **E2.1** | **Mini-Go `5×5 → 7×7`** (`S²→S³` Hopf lift) | Expanded (`1.6K→5.1K`) vs. compact `S²` (`1.6K`) & scratch `S³` (`5.1K`) | `107.3s` vs. `98.2s` (scratch `S³`) | **Benefit:** Beat scratch `S³` on **zero-shot `7×7` Top-1 (`24.00%` vs `20.29%`)**, `7×7` tactical (`95.0%` vs `85.0%`), **`5×5` PUCT vs MCTS-100 (`100.0%` vs `75.0%`)**, OOD AUROC (`0.7915` vs `0.6392`), and **`2×` tighter `fp/eq`**. |

| **E2.2** | **CIFAR-10 Vision** (`425K→811K→1.59M`) | Expanded (`25m` / `59` ep) vs. `811K` (`33m`) & `1.59M` (`34.9m`) `80`-ep scratch | **~24%–28% less wall time** (`25.0m` vs `33–35m`) | **Benefit:** Set all-time **Noise OOD AUROC record (`0.9813`)** (`+0.310` over `811K` scratch, `+0.066` over `1.59M` scratch). **Trade-off:** Clean accuracy `-1.56 pp` (`83.69%` vs `85.25%`) under shorter `25m` cap. |

| **E2.3 (ETT)** | **ETTh1 `H=24`** (`C=32→64`) | Expanded (`111.6K→407.3K`) vs. `407.3K` scratch | **12.5% faster** (`30.8s` vs `35.2s`) | **Benefit:** Tighter `K=2×` MSE (`0.4123` vs `0.4149`), tighter `fp` (`0.00654` vs `0.00720`), preserved negative `4×` drift (`-0.0069`). **Trade-off:** `+0.0049` higher `1×` MSE (`0.3947` vs `0.3898`). |

| **E3.1** | **TinyStories `3.25M` Fact Ocean (`W_mem`)** | `1,442p` Salience `W_mem` + LSH/`.pbkc` vs. core-only, raw `d_s`, `61K` unconstrained, `W_0` | Fit in `25.5s`, `6.6 MB` LSH RAM, **`0 B` core bloat** | **Benefit:** **`100.0%` live `8K–64K` Needle recall** (vs `0–6.3%` core-only) and **`93.8%` unseen paraphrase recall** (`+25.0 pp` over `W_0`, `+75.0 pp` over raw `d_s`). |

| **E3.2** | **TinyStories `4K BPE` 35-Min Grand Race** | Challenger (`2.19M→10.45M`) vs. Control A (`3.25M`) & Control B (`10.45M` scratch) | **+32.6% more steps** (`15,910` vs `12,000`); **`1.24×–1.51×`** Adaptive-`K` decode speedup | **Benefit:** Beat `10.45M` scratch on `fp` (**`1.79×` tighter**), `K=2×/3×` stability, Block-1 health (`PPL 52.7` vs `32,423`), both Glial sensors positive, and Contradiction AUROC (`0.9948`, `100%` abstain). **Trade-off:** Trailed Control B on `Val` bpb (`0.7379` vs `0.7239`) & Event Order (`41.7%` vs `58.3%`) due to **Trap 5**. |

To achieve these results reliably—and avoid the failure modes where naive expansion degrades performance—the underlying architecture relies on five specific mathematical and systems mechanisms.

---

## 3. What Enables Successful Guided Capacity Expansion

Adding parameters to a running dynamical network fails if it shocks the output distribution, breaks physical invariants, traps new weights in flat gradients, or freezes old weights out of co-adapting. Five interlocking mechanisms make online growth reliable.

### 3.1 Zero-Shock Isometric Manifold Embeddings

To expand channel count, head count, or block depth—$(C_{\text{old}}, H_{\text{old}}, B_{\text{old}}) \to (C_{\text{new}}, H_{\text{new}}, B_{\text{new}})$—while keeping per-head width [$D_h](https://x.com/search?q=%24D_h)$ invariant, the embedding must preserve the exact function of the pre-expansion model at [$t](https://x.com/search?q=%24t)_{\text{exp}}$ ($|\Delta\mathcal{L}_0| < 10^{-5}$).

**Outgoing Isolation** copies existing weight blocks into `[0..D_old, 0..D_old]` (or shifted cleanly under head permutation), while initializing all **outgoing** couplings from newly added channels or heads into old channels (`W_o[0..D_old, new] = 0`, `W_loc[0..D_old, new] = 0`) and readout logits (`readout_scale[C_old..C_new] = 0` or `readout_w[:, D_old..D_new] = 0`) to zero. Because nothing new can push an old spin or logit on step zero, pre-existing predictions remain untouched.

**Exact Seebeck–Faraday Compensation** prevents silent new channels from altering the pulsed-NMR write gate, which computes per-head pulses from channel-averaged Seebeck tension $\Delta_{\text{Seeb}}$ and spin velocity $\|\dot{\mathbf{s}}\|$:

$$\beta_h = 2\sigma\!\left(b_{\text{temp}}\left(a_h \Delta_{\text{Seeb}} + b_h \|\dot{\mathbf{s}}\| - \theta_h\right)\right)$$

Adding silent polar channels dilutes the mean tension by [$C](https://x.com/search?q=%24C)_{\text{old}}/C_{\text{new}}$, dilutes the velocity RMS by $\sqrt{C_{\text{old}}/C_{\text{new}}}$, and shifts the numerical floor $\sqrt{0 + 10^{-8}} = 10^{-4}$. Scaling existing $(a_h, b_h)$ by $(C_{\text{new}}/C_{\text{old}}, \sqrt{C_{\text{new}}/C_{\text{old}}})$ and shifting $\theta_h$ cancels this dilution to `< 1e-5`.

**The Polar-Column Extension Theorem** solves factored embedding expansion ([$E](https://x.com/search?q=%24E) = U V$, where [$U](https://x.com/search?q=%24U) \in \mathbb{R}^{V \times r}$ and [$V](https://x.com/search?q=%24V) \in \mathbb{R}^{r \times 3C}$). Naive ridge approximations toward $\mathbf{e}_z$ cause sign flips on outlier tokens. Appending a constant column [$u](https://x.com/search?q=%24u)_{:, r} = \mathbf{1}$ with [$v](https://x.com/search?q=%24v)_{r, 0..D_{\text{old}}} = 0$ and [$v](https://x.com/search?q=%24v)_{r, 3c+2} = 1$ for [$c](https://x.com/search?q=%24c) \ge C_{\text{old}}$ places **every** token in the vocabulary strictly at $(\epsilon_x, \epsilon_y, +1)$ on [$S](https://x.com/search?q=%24S)^2$ with exact $|\Delta\mathcal{L}_0| < 10^{-5}$.

**Isometric Head-Prepend** exploits the permutation equivariance of [$W_Q](https://x.com/search?q=%24W_Q), W_K, W_V, W_O, W_\omega$: placing newly born heads at indices `[0 .. H_new - H_old)` and shifting old heads to `[H_new - H_old .. H_new)` is an exact zero-shock isometry (`|ΔL_0| = 4.77e-7`) that allows newly born non-Abelian [$SO](https://x.com/search?q=%24SO)(4)$ heads to inherit top-block conservative `C3` slots ($\gamma_h = 1.0, b_{\text{temp}} = 4.0$).

### 3.2 Breaking the Wake-Up Saddle with One-Way Active Channels

Zero-shock isolation alone is not enough. If newly added channels are initialized in a purely passive state (`s_new = e_z`, `ext_scale_new = 0`, `W_o[new, :] = 0`), their backpropagated gradient $\partial\mathcal{L}/\partial s_{\text{new}}$ scales as [$O](https://x.com/search?q=%24O)(\epsilon)$, trapping them in a **second-order wake-up saddle** where they barely move for thousands of steps.

The cure is **One-Way Active Channels** (`active_new_channels = true`):

1. Initialize all **incoming** pathways into the new channels (`emb_v[:, new]`, `ext_scale[new]`, `W_o[new, :]`, `W_loc[new, :]`, `W_qkv[new, :]`) at **full [$O](https://x.com/search?q=%24O)(1)$ amplitude** so they immediately receive rich dynamical fields from the existing model.

2. Keep all **outgoing** pathways (`W_o[old, new] = 0`, `readout[new] = 0`) at **zero** at [$t](https://x.com/search?q=%24t)_{\text{exp}}$.

This asymmetry eliminates the wake-up saddle on step 1 while preserving near-zero loss shock ($|\Delta\mathcal{L}_0| \approx 0$ when `wk_kappa = 0`, and a minor `2e-2..8e-2` Wigner–Kramers normalization shift when `wk_kappa > 0`).

### 3.3 Whole-System Recalibration: Bessel $\rho$-Melt and D'Alembert Co-Adaptation

Naive freeze-growth—locking old weights and training only new channels—causes severe degradation (**Trap 1**, costing `+0.1700 bpb` on WikiText-2 in `E1.3`) because old channels cannot reorganize to integrate the new workspace. Conversely, unregularized full fine-tuning risks overwriting settled representations. Whole-system recalibration solves both through Bessel plasticity annealing and temporary D'Alembert re-equilibration.

Under **Bessel $\rho$-Melt**, each parameter group [$g](https://x.com/search?q=%24g)$ carries an elastic stiffness [$K_g](https://x.com/search?q=%24K_g) = K_{\max} \cdot I_1(E_g)/I_0(E_g)$ derived from its gradient energy [$E_g](https://x.com/search?q=%24E_g)$. At every expansion step [$t](https://x.com/search?q=%24t)_{\text{exp}}$, pre-existing stiffnesses are partially melted while brand-new heads start fully plastic ([$K](https://x.com/search?q=%24K) = 0$):

$$K_{\text{new}}[g] = \rho \, K_{\text{old}}[g], \qquad \rho = 0.35$$

Alongside this melt, **Temporary D'Alembert Re-Equilibration** boosts the equilibrium penalty weight $\lambda_{\text{eq}}$ to `1.2` for a recalibration window (`recal_len = 350–500` steps) with `--inter-block-fp` active in the critically damped `BAOAB` ($\mu = 6.0$) objective:

$$\mathcal{L}_{\text{eq}} = \lambda_{\text{eq}}\left(\|\mathbf{s}_K \times \mathbf{h}_{\text{eff}}\|^2 + \mu^{-1}\|\mathbf{v}_K\|^2\right)$$

On WikiText-2 (`E1.3`), combining One-Way Active Channels, $\rho = 0.35$ Bessel melting, and D'Alembert recalibration eliminated **`74.5%`** of Trap-1 loss (`2.0781 → 1.9515 bpb`), cut `K=2×` drift **`2.72×`** (`7.77 → 2.86 bpb`), and flipped Block-1 Glial [$r](https://x.com/search?q=%24r)$ positive (`-0.242 → +0.265`).

### 3.4 Crossing Symmetry and Percolation Thresholds

Capacity expansion is not only about adding width; it can also inject **qualitatively new physical symmetries** onto a converged spin network:

* **Topological Hopf Lift ([$S](https://x.com/search?q=%24S)^2 \to S^3$):** In Mini-Go (`E2.1`), expanding `1,599p S² → 5,067p S³` with exact [$D](https://x.com/search?q=%24D)_4$ equivariance (`shock_v5 = 0.60 pp`) beat from-scratch `S³` on zero-shot `7×7` Top-1 (`+3.71 pp`), `5×5` PUCT vs. MCTS-100 (`100.0%` vs. `75.0%`), and OOD AUROC (`0.7915` vs. `0.6392`).

* **Non-Abelian Percolation Threshold:** In `S_4 × Z_2` (`E1.2`), grafting `+2` Haar [$SO](https://x.com/search?q=%24SO)(4)$ heads onto a converged `H=2` static bucket (`28,449p`) stayed sub-critical (`14.55%`), unable to break out of the static attractor. Grafting **`+4` Haar [$SO](https://x.com/search?q=%24SO)(4)$ heads** (`2 C3 + 2 open`, `238,561p`) crossed a sharp percolation threshold and grokked to **`100.00%` (`L=16/32/64`), `99.99%` (`L=128`), and `87.75%`–`95.95%` (`L=256`)**, whereas `+4` static heads stuck at `16.28%`. Minimum symmetry-head injection mass matters.

### 3.5 Memory-Safe Execution and Knowing When Not to Expand

To avoid doubling GPU memory during reallocation, `expandMetalEngineInPlace` performs **CPU-Staged Zero-Peak-VRAM Expansion**: it downloads the old state to host RAM, frees the GPU engine, allocates the wider GPU engine, and uploads the expanded state. This kept peak VRAM at `4,165.5 MiB` across three live expansions (`2.19M → 10.45M`) on an 8 GB GPU with zero OOMs.

Equally important is **Intelligence-vs.-Memory Separation** (`W_mem` + `.pbkc`). Growing a recurrent core to memorize verbatim facts wastes capacity and causes associative drift. In `E3.1`, a frozen `3.25M` core processed `65,536` continuous tokens without resetting its `M_state`, using only a local causal clause buffer (`L ≤ 24`, reset on `. ! ? \n`) and a **`1,442`-parameter** Salience + Channel-Gated `W_mem` adapter (`3D + 2` params, `0 B` core bloat, fit in `25.5s`). At each token, the adapter extracts centered bare Zeeman embeddings $\mathbf{u}_i = \mathbf{s}^{(0)}_i - \boldsymbol{\mu}_0$ and Galilean-detrended equilibrium spinors $\mathbf{v}_i = \mathbf{s}^{(K)}_i - \mathbf{s}^{\text{slow}}_i$, pools the clause via learned entity salience $\alpha_i = \text{softmax}(\mathbf{q}_{\text{sal}} \cdot \mathbf{u}_i + b_i)$ into $\mathbf{x} = [\hat{\mathbf{p}}_0 ; \hat{\mathbf{p}}_K]$, and projects through a fixed orthonormal basis [$W](https://x.com/search?q=%24W)_0$:

$$\mathbf{k} = \frac{W_0 (\mathbf{g} \odot \mathbf{x})}{\|W_0 (\mathbf{g} \odot \mathbf{x})\|} \in S^{255}, \qquad g_d = \exp(\beta_{\text{group}(d)} + \theta_d)$$

Trained with InfoNCE ($\tau = 0.06$) + Wang–Isola cosine alignment ($\lambda_{\text{align}} = 2.5$), it spontaneously separated drift-free bare Zeeman spinors from `C3`-drifting equilibrium spinors by **`37.2×`** (`g_s0 = 6.098` vs. `g_sK = 0.164`), achieving **`100.0%` live `8K–64K` Needle recall** (`6.6 MB` LSH RAM) and **`93.8%` unseen paraphrase recall**. Deciding *when* to expand the core versus relying on external memory depends on the live telemetry described next.

---

## 4. Internal Metrics: When to Trigger Growth and How to Validate Health

Guided expansion relies on two sets of internal physics telemetry: **live triggers** that detect when a compact model has genuinely saturated its workspace, and **validation metrics** that verify the expanded model converged into a healthy dynamical attractor.

### 4.1 Live Expansion Triggers (When to Grow)

Rather than expanding on a blind step count, `computeExpansionDiagnostics` and domain-specific monitors track whether the current manifold is capacity-bound:

* **Channel Saturation Ratio ($\nu_b$):** Measures per-block workspace saturation. In WikiText-2 (`E1.3`), live $\nu_b$ readings (`0.26 / 0.18` at step `1,500`; `0.36 / 0.21` at step `3,000`) automatically fired both expansions. In TinyStories (`E3.2`), $\nu_b$ climbed steadily across all three growth stages: `(0.193, 0.145)` at step `2,500`, `(0.244, 0.267)` at step `6,000`, and `(0.356, 0.421)` at step `9,500`. In ETTh1 (`E2.3`), $\nu = (0.542, 0.460)$ paired with `eq = 0.01084` signaled genuine capacity need.

* **Depth-Extrapolation Gap (`K_gap`):** Tracks performance divergence when running extra physics ticks beyond training depth (`K=2×` or `K=3×` vs. `K=1×`). In `E3.2`, `K_gap` jumped from `0.05` at step `2,500` to `3.36` at step `6,000` and `3.62` at step `9,500`, indicating that wider workspace was needed to stabilize deeper settling.

* **Non-Local Capability Drop (`cap5_long`):** In Mini-Go (`E2.1`), a live `-5.5 pp` drop on non-local capture scaling (`cap5_long K1× = 62.5% → K2× = 57.0%`) at epoch `12` triggered the [$S](https://x.com/search?q=%24S)^2 \to S^3$ Hopf lift.

* **Ferromagnetic Magnetization / Tension (`tens`):** In Kadanoff RG vision (`E2.2`), rising clean-image magnetization (`tens = 18.56` at epoch `20`, `20.97` at epoch `40`) fired both width expansions (`[2,3] → [3,4] → [4,6]`).

* **D'Alembert Equilibrium Residual ($\mathcal{L}_{\text{eq}}$ & `fp`):** Confirms whether the current core has settled into a clean fixed point (`eq` and `fp` low) or is still struggling with local dynamical convergence before adding capacity.

### 4.2 Post-Expansion Health & Dynamical Validation

After every expansion and at final evaluation, the following internal metrics confirm that growth improved—rather than fractured—the physical core:

* **Zero-Shock Continuity ($|\Delta\mathcal{L}_0|$ / `shock_v5`):** Must remain `< 1e-5` under pure isometric expansion (`4.77e-7` in `E1.2`), or bounded to `2e-2..8e-2` when `WK` stiffening is active (`6.82e-2`, `6.29e-2`, `4.44e-2` in `E3.2`), with unit-sphere norms strictly `||s||_2 = 1.0 ± 1e-5`.

* **Fixed-Point Tightness (`fp` & `eq`) and `K=2×/3×` Stability:** Healthy recalibration tightens fixed-point residuals (`0.00150` `K=3× fp` in `E3.2`, `1.79×` tighter than `3.25M` Control A; `2.8588` vs. `7.7661` `K=2× bpb` in `E1.3`) and drives negative `1× → 4×` context drift (`-0.0263` in `E3.2`).

* **Kick Recovery % & Lyapunov Exponent ($\lambda_L$):** Measures attractor resilience under perturbation. Healthy recalibration restores or improves contraction (`18.82% → 36.84%` in `E1.3`; `36.40%`, $\lambda_L = -0.2263$ in `E3.2`).

* **Hierarchical Block Health & Glial Sensors (`b1_r / b2_r`, Block-1 `PPL`):** Confirms both blocks remain active and calibrated. In `E3.2`, Challenger achieved positive Glial uncertainty correlation on **both** blocks (`+0.0169 / +0.1787`) and a clean Block-1 standalone `PPL` of `52.7` (`1.4592 bpb`) vs. `32,423.4` (`3.8226 bpb`) for from-scratch Control B, alongside `0.9948` Contradiction AUROC (`100%` abstain) and `0.9813` CIFAR-10 Noise OOD AUROC.

* **Quantization & Inference Efficiency (`W8A8` $\Delta$ & Adaptive-`K` `tok/s`):** Confirms lossless `W8A8 INT8` parity (`+0.0009 bpb` in `E3.2`, `-0.06 pp` in `E2.2`) and real wall-clock speedups from early-exit settling (`1.24×–1.51×` CUDA-Graph Adaptive-`K` speedup in `E3.2`).

Monitoring these triggers and health checks prevents silent regressions, leaving only four structural failure modes to guard against in practice.

---

## 5. Common Failure Modes and Practical Guardrails

Four empirical failure modes surfaced across the Phase E1–E3 campaign. Avoiding them is the difference between an expanded model that beats from-scratch baselines and one that stalls:

1. **Never Freeze Old Blocks During Expansion (Trap 1):** Freezing pre-existing weights (`e13_arm1_naive_freeze`) leaves them misaligned with new channels, degrading WikiText-2 by `+0.1700 bpb` and cutting Kick Recovery in half (`18.82%`). Always apply whole-system recalibration (`active_new_channels`, Bessel $\rho = 0.35$, and temporary $\lambda_{\text{eq}} = 1.2$).

2. **Avoid Birthing New Heads on a Decaying Cosine Tail (Trap 5 — Late-Cosine Birth Tax):** In fixed wall-clock races (`E3.2`), birthing the final `4.19M` parameters (including the 4th [$SO](https://x.com/search?q=%24SO)(4)$ head) at `t = 15.4 min` onto the tail of a single global cosine LR schedule starved the new head of high-LR percolation time (`0.7379` vs. `0.7239` `Val` bpb; `41.7%` vs. `58.3%` Event Order). **Practical Fix:** Use a **Differential-LR Birth Schedule**—give newly born parameters a fresh full-peak cosine LR (`lr_new = lr_peak`) while keeping pre-existing parameters on a lower recalibration LR (`0.35 × lr_peak`, damped by $\rho$-melted Bessel [$K_g](https://x.com/search?q=%24K_g)$)—or expand from an already-converged seed model (`3.25M → 10.45M`) in a dedicated second stage.

3. **Respect the Non-Abelian Percolation Threshold (`E1.2`):** Adding too few symmetry heads (`+2` [$SO](https://x.com/search?q=%24SO)(4)$) to a converged static attractor leaves the system sub-critical (`14.55%`). Ensure the injected head count crosses the percolation mass (`+4` [$SO](https://x.com/search?q=%24SO)(4)$ heads jumped to `100.00%`).

4. **Scale `W_mem` Regularization with Core Width (`E3.1` vs. `E3.2`):** At [$D](https://x.com/search?q=%24D) = 480$ (`3.25M`), salience weight decay `wd_q = 0.04` yielded `93.8%` unseen paraphrase recall (`+25.0 pp` over `W_0`). At [$D](https://x.com/search?q=%24D) = 960$ (`10.45M`), keeping `wd_q = 0.04` unscaled allowed `q_sal[960]` to overfit `32` training pairs (`68.8% → 50.0%` on Control B; `75.0% → 62.5%` on Challenger), even though `8K–64K` Needle stayed `100.0%`. Always scale `wd_q ∝ D / 480` (or expand the paraphrase training set) when doubling core width.