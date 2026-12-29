---
source_url: https://huggingface.co/buckmazzta/cerebro-models
ingested: 2026-12-28
kind: web-capture
title: "buckmazzta/cerebro-models"
sha256: 6b1eb8e618cbf105fa7166b1372850b73fa9beca978737cd70c5a35b247816be
---
# 
		
	
	
		CerebroCortex-RS — Omni-Modal Platonic, Language Center & Spinor-TRM Model Suite (`cerebro-models`)

Unified **100% MIT-licensed** neural encoder, isometric cross-modal Stiefel bridge, onboard `Wernicke-1.5M` + `Striatum-TRM` + `Broca-32M` Language Center, and streaming `mts-spinor-v1` somatic organ package for **[`CerebroCortex-RS`](https://github.com/buckster123/CerebroCortex-RS)** ([Live Showcase](https://buckster123.github.io/CerebroCortex-RS/)) — the pure-Rust cognitive, topological, and omni-modal predictive memory substrate for autonomous AI agents.

Every weight file in this repository is packed in **64-byte-aligned `Separated Q8_0` `.safetensors`** (`__metadata__`-preserving, zero C++ ONNX Runtime, zero Python/PyTorch required at inference) and runs directly via `mmap` across:

- **4-Tier CPU SIMD (`crates/cerebro-infer`):** `AVX512_VNNI` (`VPDPBUSD`, including zero-reduction constant-scale $s_a = 1/127$ $(S^2)^C$ `W8A8` kernels), saturation-safe `AVX2+FMA`, ARM64 `NEON` (`vcvtnq_s32_f32` + inline-`asm!` `sdot`), and scalar fallback
- **Unified-Memory Vulkan GPUs (`--features vulkan`):** `CubeCL` shaders verified bit-exact (`cos = 1.000000`) on AMD Radeon 840M UMA (`llvmpipe`-guarded)
- **Discrete & Unified NVIDIA CUDA GPUs (`--features cuda`):** `CubeCL` PTX shaders verified live on **NVIDIA GeForce RTX 5090 (`sm_120` Blackwell)** at `cos = 0.999917..1.000000`

## 
		
	
	
		Milestone & Release Timeline

| Tag / Revision | Date (UTC) | Charter Arc | Shipped Organs & Headline Verified Metrics | 
|---|---|---|---|
| **`v1.2.0-d21-spinor-trm`** | `2026-12-28` | **`D21`** (`SP1–SP5d`) | **`striatum-trm-v1`** (`2.52 MiB` `(S^2)^{128}` Glial-TRM: `+11.09%` over `RMSNorm` on fixed-`1/127` `W8A8`, **`2.09 ms` p50 `97.82%`-precision** 67-tool `DirectPlan` offload, **`1.99 ms` p50** prose fast-bailout, **`100.0%` `<ABSTAIN>` precision**) + **`mts-spinor-v1`** (`518.9 KiB` streaming somatic organ: **`0.9891`** real MuJoCo `bdx-blue-01` teacher cosine, **`75.8 µs/tick`** `13.2 kHz` Zen 5 `AVX512_VNNI`, Two-Key L5 BTSP) + `foundry_spinor_d21_metrics.json` | 
| **`v1.1.0-d20-language-center`** | `2026-12-26` | **`D20`** (`B0–B5`) | **`wernicke-v1`** (`3.67 MiB`, **`253.7 µs`**, **`99.50%`** UTF-8 span exact, **`98.48%`** escalation) + **`broca-32m-v1`** (`48.14 MiB` 8L GQA FiD decoder: **`100.0%` `PlanFsm` valid**, **`88.13%`** 67-tool op1, **`84.80%`** compound chain, **`84.69%`** `<ABSTAIN_NO_MATCH>` recall) + `foundry_broca_metrics.json` | 
| **`v1.0.0-d19-platonic`** | `2026-12-25` | **`D19`** (`P0–P4`) | **`cerebro-platonic-text-33m`/`109m`** (**`99.07%`** Matryoshka-384 variance, **`97.0%`** zero-bridge `33M ↔ 109M` `R@1`), **`audio-jepa-v1`** (`3.9 MiB`), **`mts-jepa-v1`** (`3.7 MiB`), **`17` `CJEP` `v4` Stiefel Procrustes bridges** (**`50.1%`** `COCO` `R@1`) + `foundry_metrics.json` | 

## 
		
	
	
		Package Contents (`~267 MiB` Total)

The folder hierarchy mirrors `CEREBRO_MODEL_DIR` (`~/.cache/cerebro-models/`) 1-for-1:

```text
buckmazzta/cerebro-models/
├── foundry_metrics.json                       # D19: Platonic & Stiefel held-out retrieval & orthogonality ledger
├── foundry_broca_metrics.json                 # D20: Wernicke-1.5M & Broca-32M held-out 67-tool & FiD QA ledger
├── foundry_spinor_d21_metrics.json            # D21: Striatum-TRM A/B + cascade risk-coverage + MTS-Spinor SIMD ledger
├── striatum-trm-v1/                           # D21 Stage-1.5 Spinor-TRM Reflex Planner & FiD Gate (2.52 MiB Q8_0)
│   ├── ab_scorecard.json                      # 231,562-row s2_glial (70.77%) vs rmsnorm (59.68%) W8A8 A/B proof
│   ├── config.json                            # Calibrated 97.82% DirectPlan & 1.99 ms prose fast-bailout gates
│   ├── foundry_meta.json
│   └── model.q8.safetensors                   # 2-layer weight-shared [16, 384] (S^2)^128 Spinor-TRM-MLP
├── mts-spinor-v1/                             # D21 Streaming Spinor Somatic Organ (518.9 KiB Q8_0, 75.8 µs/tick)
│   ├── config.json                            # F_MAX=64 Galilean EMA + K=4 BAOAB + 6-head Householder + 5-tap DMI
│   ├── foundry_meta.json
│   └── model.q8.safetensors                   # Projects straight into 256d soma_bridge_v1 (0.9891 MuJoCo cos)
├── wernicke-v1/                               # D20 Stage-1 Language Center Reflex Router (3.7 MiB Q8_0, 254 µs CPU)
│   ├── config.json
│   ├── foundry_meta.json
│   └── model.q8.safetensors                   # 72-opcode + 8-family + escalation + 4-slot UTF-8 span pointers
├── broca-32m-v1/                              # D20 Stage-2 Language Center FiD Decoder (48.1 MiB Q8_0, 8L x 512d GQA)
│   ├── config.json
│   ├── foundry_meta.json
│   └── model.q8.safetensors                   # Self-contained tied Q8_0 lm_head [30656, 512], <BOS_PLAN> + <BOS_CHAT>
├── cerebro-platonic-text-33m/                 # D19 Column 1 (Edge / Pi 5): 12L x 384d Good-View Text-JEPA (45.9 MiB Q8_0)
│   ├── foundry_meta.json
│   ├── model.q8.safetensors                   # Folded cone-centering + Stiefel out_proj.{weight,bias}
│   ├── tokenizer.json
│   └── tokenizer_config.json
├── cerebro-platonic-text-109m/                # D19 Column 1 (Workstation): 12L x 768d Matryoshka Text-JEPA (137.7 MiB Q8_0)
│   ├── foundry_meta.json                      # Top-384 spectral PCA coordinates capture 99.07% variance!
│   ├── model.q8.safetensors
│   ├── tokenizer.json
│   └── tokenizer_config.json
├── audio-jepa-v1/                             # D19 Column 3 (Acoustic): 16 kHz .wav 128-bin log-mel 16x16 ViT (3.9 MiB Q8_0)
│   ├── foundry_meta.json
│   └── model.q8.safetensors
├── mts-jepa-v1/                               # D19 Column 4 (Somatic Batch ViT): RevIN multivariate ViT (3.7 MiB Q8_0)
│   ├── foundry_meta.json
│   └── model.q8.safetensors
└── stiefel-bridges/                           # 17 Closed-Form CJEP arch_version=4 Orthogonal Procrustes Docks
    ├── Q_tier_384_to_768.cjep                 # 33M (384d) <-> 109M (768d): 99.6% R@1, 100.0% R@5, cos=0.99995
    ├── Q_vis_clip_1536_to_platonic_109m_768.cjep  # CLIP [CLS ; mean_patch] 1536d -> 109M: 50.1% COCO R@1, 81.1% R@5
    ├── Q_vis_clip_1536_to_platonic_33m_384.cjep   # CLIP [CLS ; mean_patch] 1536d -> 33M:  49.3% COCO R@1, 79.4% R@5
    ├── Q_vis_clip_1536_to_matryoshka_109m_384.cjep
    ├── Q_vis_clip_1536_to_bge_small_384.cjep      # CLIP 1536d -> BAAI/bge-small-en-v1.5 (384d hub)
    ├── Q_vis_clip_512_to_bge_small_384.cjep
    ├── Q_aud_jepa_512_to_{bge_small_384,platonic_33m_384,matryoshka_109m_384,platonic_109m_768}.cjep
    ├── Q_soma_jepa_256_to_{bge_small_384,platonic_33m_384,matryoshka_109m_384,platonic_109m_768}.cjep
    └── Q_bge_small_384_to_{platonic_33m_384,matryoshka_109m_384,platonic_109m_768}.cjep
```
## 
		
	
	
		1. Spinor-Cybernetics Sub-Cortex & Streaming Somatic Organ (`striatum-trm-v1` + `mts-spinor-v1`, `CHARTER.md` `D21`)

Product-sphere $(S^2)^C$ spinor manifolds bound every 3-channel coordinate triplet inside $[-1, 1]^3$ with exact unit norm, unlocking **zero-reduction constant-scale ($s_a = 1/127$) `W8A8` SIMD** (`gemv_s2_q8` / `gemm_s2_q8_l16`, zero runtime `absmax` passes, zero outlier tail-clipping) while preserving radial field amplitude as an intrinsic **Glial Tension** uncertainty signal:

- **`striatum-trm-v1` (`2.52 MiB` `Separated Q8_0`, 2-layer weight-shared `[16, 384]` `Spinor-TRM-MLP`, `0` heap allocs):** Sits at Stage 1.5 between `wernicke-v1` and `broca-32m-v1` (`CEREBRO_STRIATUM_TRM=true`). Runs `n = 4` `think` + `1` `x_proj`-omitted `commit` ticks per supervision segment (`M_max = 3`) over a 16-slot `(S^2)^{128}` canvas, compiling up to 4-step `67`-tool `43`-source `$STEP_OUT_0..2` DAG plans (Mode A) or filtering `Broca-32M` FiD `Cross-KV` citations & hard-negative `<ABSTAIN>` turns (Mode B).
  - **`(S^2)^{128}` Glial vs. `RMSNorm` Controlled `231,562`-Row A/B Proof (`ab_scorecard.json`):** Under identical architecture, optimizer, and step budget, `(S^2)^{128}` Glial Carry beat `RMSNorm` **`70.77%` vs. `59.68%` (`+11.09%` overall, `+18.65%` Mode-B FiD/abstain)** under compiled Rust fixed-`1/127` `W8A8` SIMD, with **`-0.12%` `ΔQ8` drop** (`Q8` slightly outperforming `FP32`) vs. `RMSNorm`'s `+2.67%` fixed-127 tail-clipping degradation.
  - **Two-Stage Reflex Halting & Selective Cascade Gates (`4,310` Held-Out Eval Trajectories):** Temperature-scaled $(S^2)^{128}$ margin confidence $C_{0.25}(\mathbf{y}, \mathbf{z}) = \sigma(q_{\text{halt}})\cdot\sigma(0.25\cdot\Delta\text{logit}_{\min}) \ge 0.84$ offloads **`42.6%`** of `DirectPlan`-eligible queries (`29.7%` of all Mode-A turns) in **`2.09 ms` p50** at **`97.82%` (`672 / 687`) exact 4-step DAG precision** (`2.19×` faster full turn than `Broca-32M`, `0` end-to-end accuracy regression); decisive `NeedsBrocaProse (42)` turns fast-escalate after Segment 1 in **`1.99 ms` p50** (`1.22` mean segments); Mode-B `<ABSTAIN>` fires at **`100.00%` (`12 / 12`) precision** and `SupportFilter` preserves **`99.44%` (`1,591 / 1,600`) 100%-citation recall**.
- **`mts-spinor-v1` (`518.9 KiB` `Separated Q8_0`, $O(1)$ `54 KiB` streaming state, `CEREBRO_MTS_SPINOR=true`):** Schema-agnostic `F_MAX = 64` somatic telemetry organ with strictly-causal Galilean EMA baseline (preserving uniform cross-channel shock amplitude that `RevIN` std-division erases), post-lift presence masking (`0` $\cos(0)=1$ absent-sensor leakage), `K = 4` `R_Cayley` `BAOAB` ticks, 6-head $48 \times 48$ Householder-Ewald associative memory, and 5-tap chiral DMI ring. Distilled directly against `mts-jepa-v1` (`256d`) so existing `soma_bridge_v1` docks require **zero re-embedding**.

| `D21` Spinor Organ | Benchmark / SIMD Backend | Empirical Result | Bare-Metal Latency / Footprint | 
|---|---|---|---|
| `striatum-trm-v1` (Mode A `DirectPlan`) | Selective offload @ $\tau_{C,0.25} = 0.84$ ( `2,310` eval) | **`97.82%` precision (`672/687`) · `42.6%` elig. cov.** | **`2.09 ms` p50** (`2.93 ms` mean) · `2.52 MiB` | 
| `striatum-trm-v1` (Mode A `NeedsBrocaProse`) | `seg == 0` fast-escalate (`695` prose rows, `m >= 4.4`) | **`1.22` mean segs · `0` `DirectPlan` loss** | **`1.99 ms` p50** (`2.43 ms` mean) | 
| `striatum-trm-v1` (Mode B FiD Gate) | `<ABSTAIN>` precision / `SupportFilter` 100%-cite-recall | **`100.00%` (`12/12`) / `99.44%` (`1,591/1,600`)** | Zero false abstentions | 
| `mts-spinor-v1` (`soma_bridge_v1` parity) | Real MuJoCo `bdx-blue-01` (`n=22`) / `5×` uniform shock | **`cos = 0.9891` / `max z_glial = 52.21`** | `518.9 KiB` `Q8_0` · `54 KiB` state | 
| `mts-spinor-v1` (`16`-ch `K=4` tick) | Zen 5 `Avx512Vnni` / `Avx2Fma` / `Scalar` | **`13,197` / `9,408` / `1,691` ticks/sec** | **`75.8 µs` / `106.3 µs` / `591.4 µs`** (`~150 µs` Pi 5 `SDOT` est.) | 

## 
		
	
	
		2. Onboard Language Center (`wernicke-v1` + `broca-32m-v1`, `CHARTER.md` `D20`)

Powers `cerebro-mcp --profile=slm` (`cerebro_ask`, `cerebro_save`, `cerebro_act`), `POST /api/relay`, `POST /api/chat` SSE streaming, and Lucida's `"Ask Cortex"` console completely offline with **zero external LLM calls**:

- **`wernicke-v1` (`3.7 MiB` `Separated Q8_0`, `SwiGLU` `1216 -> 512 -> 1024 -> 512` + bilinear span pointers):** Taps `BAAI/bge-small-en-v1.5`'s pre-pool `[L, 384]` token states with zero duplicate encoder pass, classifying 8 intent families, 72 opcodes (`67` MCP tools + `5` meta-opcodes), Broca escalation, enum/register slots, and 4 exact UTF-8 byte spans in **`254 µs`** on Zen 5 `AVX512_VNNI`.
- **`broca-32m-v1` (`48.1 MiB` `Separated Q8_0`, `8L × 512d`, `8Q/2KV` GQA `head_dim=64`, NeoX `1D RoPE`, `SwiGLU` `1536`, `vocab_size = 30,656`):** Dual-mode Fusion-in-Decoder causal transformer with self-contained weight-tied `Q8_0` `lm_head.weight` (`sqrt(512)` input scaling + block-32 `Q8_0` STE QAT tail):
  1. **`<BOS_PLAN>` Constrained Bytecode Mode:** Masked token-by-token by Rust's compile-time `PlanFsm` over all 67 tools + symbolic coreference registers (`$LAST_SAVED`, `$RECALL_0..7`, `$ACTIVE_EPISODE`, `$INTENT_0..3`) — **`100.0%` valid parse rate** (`0` malformed tool calls).
  2. **`<BOS_CHAT>` Grounded FiD Synthesis Mode:** Pre-projects Cross-KV once over `[H_query ; H_cite_0..7]` + learned `seg_embeddings` (`[12, 384]`), streaming cited answers (`<CITE_0..7>`) or emitting `<ABSTAIN_NO_MATCH>` on unanswerable queries.

| Onboard Language Center Model | Held-Out Benchmark (Quantized Rust `Avx512Vnni`) | Result | Mean CPU Latency | 
|---|---|---|---|
| `wernicke-v1` (`3.7 MiB` `Q8_0`) | UTF-8 bilinear span exact match ( `2,310` held-out) | **`99.50%` exact** | **`253.66 µs`** | 
| `wernicke-v1` (`3.7 MiB` `Q8_0`) | Fast-reflex vs. Broca escalation accuracy | **`98.48%` acc** | (single pass) | 
| `wernicke-v1` (`3.7 MiB` `Q8_0`) | 8-family / 72-opcode reflex classification | **`91.17%` family / `81.56%` op** | (single pass) | 
| `broca-32m-v1` `<BOS_PLAN>` (`48.1 MiB`) | `PlanFsm` valid parse / 67-tool op1 / compound chain (`809` held-out) | **`100.0%` valid / `88.13%` op1 / `84.80%` chain** | **`37.44 ms`** | 
| `broca-32m-v1` `<BOS_CHAT>` (`48.1 MiB`) | Hard-negative `<ABSTAIN_NO_MATCH>` recall / grounded answer rate (`500` val) | **`84.69%` abstain / `75.37%` grounded** | **`57.09 ms`** | 

## 
		
	
	
		3. Omni-Modal Platonic Hub & Stiefel Bridges (`CHARTER.md` `D19`)

Trained on `2× NVIDIA GeForce RTX 5090` (`sm_120`) following the Platonic / Good-View latent-alignment principles of Balestriero & LeCun (`LeJEPA` / `SIGReg`, 17-point Epps–Pulley characteristic-function isotropic Gaussian regularization + closed-form Stiefel Orthogonal Procrustes $Q^\top Q = I_d$ over cone-centered embeddings):

| Model / Stiefel Bridge ( `CJEP` `v4`) | Evaluation Benchmark | Result | Orthogonality / Parity | 
|---|---|---|---|
| `cerebro-platonic-text-109m` (`0..384` slice) | Spectral variance retention ( `144.8k` tuples) | **`99.07%` variance** | `0.999997` RTX 5090 CUDA vs. CPU SIMD | 
| `Q_tier_384_to_768.cjep` (`33M -> 109M`) | `1,000`-way held-out cross-tier retrieval | **`99.6%` `R@1` / `100.0%` `R@5`** | `cos = 0.99995` · $\sigma = 0.0095$ · $\|Q^\top Q - I\|_F = 6.8 \times 10^{-7}$ | 
| Zero-Bridge `33M ↔ 109M[0..384]` | `200`-way direct cosine (`Q8_0` folded `out_proj`) | **`97.0%` `R@1` / `100.0%` `R@5`** | `0.999862` `Q8_0` vs. `F32` parity | 
| `Q_vis_clip_1536_to_platonic_109m_768.cjep` | `COCO val2017` (`5,000` photos, `1,000`-way) | **`50.1%` `R@1` / `81.1%` `R@5`** | **`+7.6%` `R@1`** over `bge-small` (`42.5%`) | 
| `Q_vis_clip_1536_to_platonic_33m_384.cjep` | `COCO val2017` (`5,000` photos, `1,000`-way) | **`49.3%` `R@1` / `79.4%` `R@5`** | `heldout_cos = 0.87497` · $\sigma = 0.55337$ | 
| `audio-jepa-v1` + `Q_aud_jepa_512_*` | `ESC-50` `16 kHz` `.wav` acoustic retrieval | **`15.0%` `R@5`** (`7.5×` random) | `1.000000` RTX 5090 CUDA vs. CPU SIMD | 
| `mts-jepa-v1` + `Q_soma_jepa_256_*` | `RevIN` somatic telemetry anomaly separation | **`cos(hazard, nominal) = 0.0288`** | Near-orthogonal hazard plateau triggers acute `L3` BTSP | 

## 
		
	
	
		Quick Start with `CerebroCortex-RS`

### 
		
	
	
		Option A — Automatic On-Demand Fetch (Built into `CerebroCortex-RS`)

`CerebroCortex-RS` fetches requested Platonic encoders, Language Center weights, and opt-in `D21` Spinor organs (`CEREBRO_AUTO_FETCH_MODELS=true` for `wernicke-v1`, `striatum-trm-v1`, `broca-32m-v1`, `mts-spinor-v1`, `audio-jepa-v1` & `mts-jepa-v1`) directly from `buckmazzta/cerebro-models` over pure-Rust `rustls-tls` into `CEREBRO_MODEL_DIR` (`~/.cache/cerebro-models/`).

### 
		
	
	
		Option B — Full Offline Mirror (`hf download`)

```bash
hf download buckmazzta/cerebro-models --local-dir ~/.cache/cerebro-models
```
Then configure `cerebro-mcp` (`--profile=full` for frontier 67-tool agents, or `--profile=slm` for 3-verb local/small models) or `cerebro-api`:

```json
{
  "mcpServers": {
    "cerebro-cortex": {
      "command": "/path/to/cerebro-mcp",
      "args": ["--profile=slm"],
      "env": {
        "CEREBRO_DATA_DIR": "/path/to/brain-data",
        "CEREBRO_MODEL_DIR": "/home/you/.cache/cerebro-models",
        "CEREBRO_VISION_MODE": "platonic",
        "CEREBRO_STRIATUM_TRM": "true",
        "CEREBRO_MTS_SPINOR": "true"
      }
    }
  }
}
```
## 
		
	
	
		Binary Formats (`Separated Q8_0` `.safetensors` & `CJEP` `v4`)

- **`model.q8.safetensors` (`crates/cerebro-infer/src/pack.rs`):** Standard Hugging Face `.safetensors` container with 64-byte-aligned tensor payloads. Quantized 2D linear layers store `<name>.q8` (`I8` `[N, K]`), `<name>.scale` (`F16` `[N, K/32]`), and precomputed 32-element block sums `<name>.sum` (`I16` `[N, K/32]`) for single-instruction `VPDPBUSD` / `SDOT` inner loops (including zero-reduction constant-scale $s_a = 1/127$ $(S^2)^C$ `W8A8` layers in `striatum-trm-v1` and `mts-spinor-v1`); norms and biases remain `F32`.
- **`*.cjep` (`arch_version = 4`, `crates/cerebro/src/jepa/procrustes.rs`):** 32-byte little-endian header (`b"CJEP"`, `arch_version: u32 = 4`, `out_dim: u32`, `in_dim: u32`, `flags: u32`, `heldout_cosine_bits: u32`, `reserved: u32`, `n_floats: u32`) followed by `f32` payloads `Q` (`[out_dim, in_dim]`), `mean_in` (`[in_dim]`), and `mean_out` (`[out_dim]`).

## 
		
	
	
		License

**MIT** (`BAAI/bge-small-en-v1.5` & `BAAI/bge-base-en-v1.5` MIT base initializations; scratch-trained MIT models for `striatum-trm-v1`, `mts-spinor-v1`, `wernicke-v1`, `broca-32m-v1`, `audio-jepa-v1`, and `mts-jepa-v1`; MIT closed-form Stiefel Procrustes `.cjep` bridges).
