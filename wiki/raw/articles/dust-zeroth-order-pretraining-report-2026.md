---
source_url: "user-provided attachment (Zeroth-Order Pretraining of Transformers via Activation Perturbation: Dust, Noise, and Related Methods)"
ingested: 2026-12-27
sha256: c10ad3b0d5a06b8eb85dad18f03dd42f5b4b92569127d7ef3cca0ca606e350dc
note: "Verification 2026-12-27: NOT a dupe of doc 12 (Noise speedrun) or doc 13 (Relay) - this is the Dust METHOD deep-dive (estimator math, Table 1, tuning/allocations, independent reproduction). Verified against qlabs.sh/research/dust + appendix (fetched 2026-12-27): estimator Eqs 1-3 verbatim (r_t = sum_{s>=t} gamma^{s-t} c_s; g_hat_t = -(1/(K sigma)) sum r_t a_t; G_hat_W = sum_t g_hat_t x_t^T); Table 1 verbatim (all 24 Dust cells, EGGROLL rows, backprop row 7.216/5.959/4.989/4.633; 20M/16k = 4.802; infinity-fit 4.431, 95% CI 3.89-4.58, below backprop 4.633); architecture vs Appendix A (8 pre-norm blocks width 512, 8 heads, RMSNorm, RoPE normalized Q/K, squared-ReLU MLP 2048, no biases, SWA-1024 in 3/4 blocks, untied head capped logits, bfloat16, 37.7M; size study 2/4/16 blocks widths 128/256/1024); cosine fit C(K) = c_max/sqrt(1+c/K) (Appendix G Table 8); 10^3-10^4x vs EGGROLL (Appendix D: 3,000-23,000x multiples); 243M beats 120x-smaller at most populations; Adam results (Dust limit 5.248 below backprop); 2L residual scalars via weight-space ES; attention credited through attention-output error. huskydoge/dust reproduction VERIFIED (github.com/huskydoge/dust reproduction/README.md): release reproduces paper within 0.05; backprop AdamW ~1 nat better at 10M; Dust-under-Adam 0.44 above at 16k/10M; 10M/16k = 42.69 GPU-h vs backprop AdamW 0.024 (~1,752x). arXiv API: 2310.00965 (Dalm/van Gerven/Ahmad, Node Perturbation Can Effectively Train Multi-Layer NNs, v8), 2406.17557 (FineWeb, Penedo/Kydlicek/Ben allal), 2606.03938 (q0 hyper-epoch, Mandal/Berman/Vegesna), 2609.10980 (EGGROLL Unrolled, Kaya/Hashemi - mean-field analysis confirmed; LOO-ROLL detail not in abstract). STALE (report predates doc-12 state): 'two tracks' (repo has 3), 'fastest time to val loss 4.2' (target now 3.5), '10M-token FineWeb one epoch max' (now 30M; 10M archived 2026-10-22), 'current record Dust-AdamW 4.167 in 1.76 h' (10M-era; track-1 record now 3.767 @ 5h17m on 30M; Rodola speedrun 2.71 s). UNVERIFIED: EGGROLL '~91% of pure batch inference' (from EGGROLL paper, not fetched); 'larger populations favor slower decay'; MeZO '~1% of Adam up to 66B'; Allaire/KronZO (no IDs); torchrun command syntax; industriaalist X post; 'forward-from-perturbed-layer cost comparable to checkpointed backprop' (huskydoge wall-clock table supports the cost point but not that specific comparison)."
---

**Zeroth-Order Pretraining of Transformers via Activation Perturbation: Dust, Noise, and Related Methods**

This report synthesizes prior and related work on zeroth-order (ZO) optimization, evolution strategies (ES), node/activation perturbation, and specifically the Dust method and Noise competition from Q Labs (October 2026). It is structured for LLM-wiki-style agent ingestion, with implementable technical details, caveats, extensive references, and links. Dust is the first published ZO method competitive with backpropagation (backprop) on transformer language model pretraining. Noise is a fixed-model/data competition framework to iterate on such methods. Claims require independent verification at scale; compute overhead remains high relative to optimized backprop.

### 1. Motivation and Context
Backprop (via the chain rule) is the dominant credit-assignment algorithm for modern neural nets. It requires differentiability, produces first-order gradients, and has co-evolved with architectures, optimizers (Adam/AdamW), and hardware. The “Bitter Lesson” (Sutton, 2019) and AlphaGo Zero-style results suggest that general, compute-scaling search methods can eventually outperform specialized analytic approaches. ZO methods use only function evaluations (forward passes) and can handle non-differentiable components, noisy objectives, or black-box settings. Pretraining transformers is among the hardest ZO testbeds due to high dimensionality and sequential structure.

Q Labs (authors including Samip Dahal, Akshay Vegesna, Bishwas Mandal, Serdar Gülbahar) frames Dust as replacing analytic structure with brute-force computation via a “virtual population.” Related prior from the same group: “Decoupling Search and Learning in Neural Net Training” (Vegesna & Dahal, 2025; arXiv:2509.10973) explores evolutionary search in activation/representation space followed by parameter regression.

Primary sources:
- Dust paper/site: https://qlabs.sh/research/dust and https://qlabs.sh/research/dust/appendix.html
- Noise: https://qlabs.sh/noise
- Code: https://github.com/qlabs-eng/dust and https://github.com/qlabs-eng/noise
- Announcement posts (e.g., https://x.com/industriaalist/status/2107194534501433804 and the Noise post)

### 2. Background: Evolution Strategies and Zeroth-Order Optimization
**Classic ES (Salimans et al., 2017)**: “Evolution Strategies as a Scalable Alternative to Reinforcement Learning” (arXiv:1703.03864; OpenAI blog). Perturbs parameters with Gaussian noise, evaluates fitness (reward), and estimates gradients as the reward-weighted average of perturbations. Scales via parallel workers communicating only scalars (using common random numbers). Competitive on MuJoCo/Atari; invariant to action frequency, long horizons, and sparse rewards. No backprop needed.

**EGGROLL (Sarkar et al., 2025/2026)**: “Evolution Strategies at the Hyperscale” (arXiv:2511.16652; site https://eshyperscale.github.io/). Structures perturbations as low-rank (often rank-1) matrices \(E = \frac{1}{\sqrt{r}} A B^\top\) (LoRA-style) to raise arithmetic intensity. Enables large populations at near-inference throughput (~91% of pure batch inference) on billion-parameter models. Demonstrated for integer-datatype RNNs, competitive with GRPO on post-training reasoning, and tabula-rasa RL. Follow-up “EGGROLL, Unrolled” (arXiv:2609.10980) analyzes mean-field, variance, and introduces LOO-ROLL (leave-one-out estimator). Code: https://github.com/ESHyperscale/eggroll-vllm. Dust claims \(10^3\)–\(10^4\times\) higher efficiency than a transformer implementation of EGGROLL (extrapolated from fits on small populations).

**ZO for LLM fine-tuning**: MeZO (Malladi et al., 2023; arXiv:2305.17333; Princeton NLP; https://princeton-nlp.github.io/mezo/, https://github.com/princeton-nlp/mezo) adapts SPSA for memory-efficient ZO fine-tuning (inference-level memory, compatible with LoRA/prefix). Within ~1% of Adam on many tasks up to 66B. Variants: Sparse MeZO, AdaMeZO, GRZO, ZO Fine-tuner (learned per-block variances). Pretraining ZO is rarer; see Allaire et al. (2025) and KronZO (structured full-rank subspace exploration).

**Node/Activation Perturbation (classic)**: Werfel, Xie & Seung (2003/2005) analyzed node perturbation (noise on activations/outputs) vs. weight perturbation and direct gradient descent in linear networks. Node perturbation is faster than weight perturbation by a factor related to input dimension. Widrow & Lehr (1990) earlier work. Modern: Dalm, van Gerven & Ahmad (2023/2024; arXiv:2310.00965) reframe NP via directional derivatives + input decorrelation, approaching backprop on small nets. Other analyses cover stability/scalability (e.g., instability under model mismatch, mitigated by normalization). Dust is a transformer-scale, token-parallel, virtual-population realization of node perturbation.

Other backprop alternatives: Hinton’s Forward-Forward (2022; arXiv:2212.13345) uses two forward passes (positive/negative data) with local “goodness” objectives. Local/greedy variants and hybrids exist but generally lag backprop on large-scale language modeling. Predictive coding, target propagation, and Hebbian rules have been explored but not competitive for pretraining.

### 3. Dust Method: Technical Details
Dust performs node perturbation on activations independently per token, creating a *virtual population* (each token is a member). One forward pass evaluates many perturbations in parallel. Residual mixing scalars use conventional weight-space ES.

**Core estimator** (simplified; see paper for full details):
For a linear layer \(y_t = W x_t\), add noise: \(y_t \leftarrow y_t + \sigma a_t\), \(a_t \sim \mathcal{N}(0, I)\).

Credit for token \(t\) uses centered loss reductions \(c_s\) with temporal decay \(\gamma\):
\[
r_t = \sum_{s \geq t} \gamma^{s-t} c_s
\]
Estimated error at layer output:
\[
\hat{g}_t = -\frac{1}{K\sigma} \sum_{i=1}^K r_t^{(i)} a_t^{(i)}
\]
Weight gradient estimate (outer product, Hebbian-like):
\[
\widehat{G}_W = \sum_t \hat{g}_t x_t^\top
\]
Attention internals (Q/K/V/gate/value embeddings) use local rewards based on attention-output change rather than token loss. Perturbations are isolated by layer type/block (cached clean activations; rerun only affected parts). Head and residual scalars handled specially. Hyperparameters (noise scale \(\sigma\), \(\gamma\), per-layer draw allocation) tuned via loss or cosine similarity to backprop gradients; larger populations favor slower decay.

**Architecture** (modded-nanoGPT style, base ~37.7M params):
- 8 pre-norm blocks, width 512, 8 heads, RMSNorm, RoPE (normalized Q/K), squared-ReLU MLP (width 2048), no biases.
- Sliding-window attention (1024) in 3/4 blocks; full in others. Untied head, capped logits. bfloat16 forward.
- Model-size study: 2–243M params (widths 128–1024, 2–16 blocks). Sequence length 2048; BPE-4096 tokenizer; FineWeb data.

**Training**: SGD (momentum) or AdamW on the estimated gradients. Population sizes 64–16k+ (draws for Dust). Token budgets 100k–20M (one epoch in Noise setting). 8×H100-scale for larger populations.

**Implementation notes** (from GitHub and paper):
- Core files: `dust.py` (estimator + loop), `model.py`, `prepare_data.py`. Minimal implementation preserves estimator/tuned defaults.
- Populations map to GPU counts (e.g., 16k on 8 GPUs). Each GPU processes the same batch with different perturbations.
- Run examples: `torchrun --nproc_per_node=8 dust.py --tokens 10M --output runs/10m`; smaller: `python dust.py --tokens 1M --population 256`.
- Data: stream FineWeb; fixed tokenizer included.
- Optimizations in full experiments omitted from minimal code (caching, draw allocation).

Dust’s update resembles a population-averaged Hebbian rule using the global (or local for attention) loss signal. It approximates the true gradient in expectation under suitable conditions, with alignment improving in population size \(K\).

### 4. Experimental Results and Claims
**Main comparisons** (test loss at validation-selected checkpoint, 3 seeds; Table 1 appendix):

| Pop | Dust 100k | 1M | 10M | 20M | EGGROLL 20M | Backprop 20M |
|-----|-----------|----|-----|-----|-------------|--------------|
| 64  | 7.240    | 6.290 | 5.397 | 5.265 | 6.987 | 4.633 |
| 256 | 7.165    | 6.067 | 5.231 | 5.139 | 6.811 | |
| 1k  | 7.151    | 5.934 | 5.111 | 4.960 | 6.517 | |
| 4k  | 7.164    | 5.911 | 5.072 | 4.912 | 6.200 | |
| 16k | 7.170    | 5.916 | 5.049 | 4.802 | 5.865 | |
| ∞ fit | 7.161  | 5.892 | 5.013 | 4.431 | | |

- Dust matches or exceeds tuned backprop-SGD at large populations / certain budgets; trails AdamW more (Noise baseline: Dust-AdamW val loss 4.167).
- Power-law extrapolations project Dust limits competitive or better under high compute.
- Gradient cosine similarity with backprop rises with \(K\) (fit \(\cos(K) \approx c_{\max}/\sqrt{1 + c/K}\)); holds to 1B tokens and across layers. EGGROLL alignment poor.
- Larger models more population-efficient: 243M outperforms 120× smaller models at most populations ≥256. Overparameterization aids search.
- Efficiency claim vs. EGGROLL: \(10^3\)–\(10^4\times\) from 1M tokens onward (fits; EGGROLL needs orders-of-magnitude more population to match Dust at small \(K\)).

**Noise competition** (https://qlabs.sh/noise, GitHub qlabs-eng/noise):
- Fixed: 37.7M model, 10M-token FineWeb (one epoch max), val cross-entropy.
- Rules: no autograd / handwritten backward; final weights load into provided model; batch size/order free; init free.
- Tracks: (1) lowest val loss; (2) fastest time to val loss 4.2 on 8×H100. Current record: Dust-AdamW at 4.167 in 1.76 h.
- Baselines published for Dust-SGD (matches backprop-SGD), Dust-AdamW, EGGROLL, backprop.

Independent notes (e.g., huskydoge reproduction): numbers largely reproduce; Dust matches backprop under SGD but trails under AdamW; forward-from-perturbed-layer cost is comparable to checkpointed backprop (not free). Variance and compute remain central issues.

### 5. Implementation Guidance for Frontier Research
1. Start from official Dust repo or Noise baselines. Implement the estimator in a custom forward-only loop: clean forward (cache), per-layer/token perturbations, reward computation (centered + decay), outer-product accumulation, optimizer step.
2. Isolate perturbations (layer type / block) for efficiency and reduced interference. Allocate draws non-uniformly (more to early layers / certain types; see appendix tables).
3. Tune \(\sigma\), \(\gamma\), population allocation, and optimizer jointly. Monitor cosine alignment to a backprop reference on small runs.
4. For scaling: exploit token-level parallelism (virtual population \(\propto\) sequence length). Explore co-design: ZO-friendly optimizers, schedules, non-differentiable modules, hardware (high arithmetic intensity for perturbation batches).
5. Extend: hybrid with low-rank weight ES (EGGROLL-style) for residual parameters; learned perturbation variances; multi-epoch / hyper-epoch ideas from related Q Labs work (q0 primitives, arXiv:2606.03938).
6. Evaluation: report wall-clock, FLOPs, memory, gradient alignment, and downstream transfer. Compare under matched compute and matched wall-clock.

Pseudocode sketch (high-level):
```
for batch in data:
  clean_acts, clean_loss = forward(model, batch)  # cache
  grads = zero
  for layer in layers:  # or scheduled subsets
    for k in 1..draws_per_layer:
      noise = sample_gaussian(acts[layer])
      perturbed_loss = forward_from(layer, acts[layer] + sigma * noise)
      reward = compute_credit(perturbed_loss, clean_loss, gamma)
      grads[layer] += reward * noise * upstream_acts  # outer product form
  grads /= (K * sigma)
  optimizer.step(grads)
```
Adapt for attention internals and residual scalars. Full details in paper + code.

### 6. Limitations, Caveats, and Open Questions
- Compute: large populations needed for competitive losses; total cost often higher than optimized backprop (reproductions note ~thousands× GPU-hours in some comparisons). Forward-from-layer still incurs cost.
- Optimizer gap: stronger under SGD than AdamW; co-design of ZO-aware optimizers is open.
- Scaling: encouraging alignment and model-size trends, but production-scale (billions of params, trillions of tokens) unproven. Variance grows with dimension in classic ZO.
- Specificity: tuned for transformers; porting to RNNs or other architectures non-trivial (perturbations mix over time).
- Independent validation: limited; numbers appear real but extrapolations and efficiency claims require scrutiny.
- Open: better variance reduction, hybrid first-/zeroth-order, architecture co-design for search, non-differentiable or discrete components, biological plausibility vs. performance, multi-epoch generalization, hardware acceleration.

### 7. Extensive References
- Dust: https://qlabs.sh/research/dust ; appendix https://qlabs.sh/research/dust/appendix.html ; code https://github.com/qlabs-eng/dust
- Noise: https://qlabs.sh/noise ; code https://github.com/qlabs-eng/noise
- EGGROLL: arXiv:2511.16652 ; https://eshyperscale.github.io/ ; follow-up arXiv:2609.10980
- Salimans et al. ES: arXiv:1703.03864 ; https://openai.com/index/evolution-strategies/
- MeZO: arXiv:2305.17333 ; https://princeton-nlp.github.io/mezo/
- Node perturbation: Werfel et al. (NeurIPS/NECO 2003/2005); Dalm et al. arXiv:2310.00965
- Decoupling Search and Learning: arXiv:2509.10973
- Bitter Lesson: http://www.incompleteideas.net/IncIdeas/BitterLesson.html
- Forward-Forward: arXiv:2212.13345
- FineWeb: arXiv:2406.17557
- Related Q Labs: q0 hyper-epoch (arXiv:2606.03938); generalization discussion https://qlabs.sh/research/
- Additional ZO pretraining: Allaire et al. (ICPRAM 2025); KronZO (SN Computer Science)

Agents should clone the official repositories, reproduce the 37.7M / 10M-token baseline, measure alignment and wall-clock, then explore co-design of estimators, optimizers, and architectures. Claims of inevitable backprop replacement remain speculative; Dust provides a concrete, competitive foundation for search-based credit assignment.