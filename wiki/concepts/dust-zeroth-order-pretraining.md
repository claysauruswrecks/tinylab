---
title: "Dust: Zeroth-Order Pretraining via Activation Perturbation"
created: 2026-12-27
updated: 2026-12-28
tags: [zeroth-order, evolution-strategies, dust, node-perturbation, backprop-free, virtual-population, qlabs]
confidence: high
type: concept
---

# Dust: Zeroth-Order Pretraining via Activation Perturbation

**Zeroth-order (ZO) pretraining method that perturbs activations (node perturbation) independently at every token, creating a "virtual population" where one forward pass evaluates thousands of population members in parallel.** First published ZO method competitive with backprop on transformer LM pretraining.

**Authors:** Samip Dahal, Bishwas Mandal, Serdar Gülbahar, Akshay Vegesna (Q Labs)  
**Date:** October 2026  
**Code:** https://github.com/qlabs-eng/dust  
**Paper:** https://qlabs.sh/research/dust (no arXiv; appendix at https://qlabs.sh/research/dust/appendix.html)

## Key Claims (Verified Against Primary Sources)

1. **Virtual population:** Each token's noise jitter acts as one population member; a sequence with thousands of tokens evaluates thousands of members per forward pass (vs one per pass in weight-space ES).

2. **Estimator math (Appendix 2.2, verified verbatim):**
   - Credit: $r_t = \sum_{s \ge t} \gamma^{s-t} c_s$ where $c_s = \tilde{\ell}_s - \ell_s$ is centered loss reduction at token $s$
   - Error estimate: $\hat{g}_t = -\frac{1}{K\sigma} \sum_{i=1}^K r_t^{(i)} a_t^{(i)}$
   - Weight gradient: $\widehat{G}_W = \sum_t \hat{g}_t x_t^\top$ (outer product with layer input)
   - Embedding layers: $x_t$ is one-hot, so outer product is scatter-add of $\hat{g}_t$ into token's row

3. **Attention variant:** Attention internals credited through estimated error at attention output over current and future tokens (not the tokens' loss directly).

4. **Main results (Table 1, 37.7M params, FineWeb 4096-token BPE, one epoch):**
   - Population sweep 64→16k+∞-fit × 100k→20M tokens
   - 100k tokens: Dust ends below backprop from a few hundred draws
   - 1M tokens: Dust from a thousand draws
   - 10M: gap shrinks with population; ladder flattened, fitted limit just above backprop
   - 20M: ladder still falling at 16k; power law fit puts limit at 4.431 (95% CI 3.89–4.58), below backprop's 4.633
   - EGGROLL at 16k still 0.4–0.6 above Dust at 1M/10M/20M; would need several thousand times that population to match Dust's smallest

5. **Efficiency vs weight-space ES:** From 1M tokens up, Dust is on the order of $10^3$–$10^4$ times more efficient than EGGROLL (Appendix D: 3,000–23,000x multiples).

6. **Scaling behavior:** Larger models are more population-efficient, not less. A 243M-parameter model outperforms a $120\times$ smaller model at most population sizes.

7. **Gradient alignment:** Cosine fit $C(K) = c_{\max}/\sqrt{1+c/K}$ (Appendix G Table 8); estimates align better with backprop as population grows, stay well aligned up to 1B tokens.

8. **Optimizer compatibility:** Dust under Adam closes on backprop with large population (limit 5.248 below backprop); EGGROLL gains almost nothing from Adam.

## Architecture (Appendix A, verified against utils/model.py)

- GPT-style: 8 pre-norm blocks, width 512, 8 heads
- RMSNorm, RoPE normalized Q/K, squared-ReLU MLP (hidden 2048)
- No biases, SWA-1024 in 3/4 blocks, untied head capped logits
- bfloat16, 37.7M parameters
- Size study: 2/4/16 blocks, widths 128/256/1024

## Training Protocol

- Batch: 16k tokens (8 sequences × 2048 tokens)
- One epoch, SGD with momentum, constant learning rate
- Three seeds per cell; tuned separately at every token budget and population
- Dust and backprop share one momentum and learning-rate grid
- EGGROLL tuned over its own grid (step size, momentum, noise scale, fitness shaping)
- Validation/test: 544 sequences each; report test loss at best validation checkpoint

## Residual Scalars

- 2L residual scalars via weight-space ES (one per block)
- Separate population, tuned at every budget

## Independent Reproduction (huskydoge/dust, verified)

**Source:** https://github.com/huskydoge/dust/blob/main/reproduction/README.md

**Findings:**
1. **Release reproduces paper:** Every Dust cell with published number (SGD from release, Adam as rebuilt) lands within 0.05 of published test loss. Backprop with SGD matches to three decimals.

2. **AdamW gap:** With AdamW, backprop is about 1 nat better at 10M tokens. No Dust run with SGD comes near it.

3. **Dust under Adam at 10M:** Tracks backprop for about a hundred steps then falls steadily behind, ending 0.4 nat above its eight-seed mean (4.436 vs 3.998). Learning rate or β1 changes recover at most 0.02.

4. **Continuation from checkpoint:** Dust still improves a backprop-trained checkpoint but less than backprop does. Reaches 73–85% of backprop's improvement over 200 steps at population 16,384.

5. **Wall-clock cost (10M tokens):**
   - Backprop AdamW: 1 GPU, 0.024 GPU-h (mostly evaluation)
   - Dust SGD 16k: 8 GPUs, 42.69 GPU-h (~1,752× backprop)
   - Dust Adam 16k: 8 GPUs, 56.43 GPU-h (~2,316× backprop)

**Note:** The reproduction report was drafted with Claude Opus 5.5 from the run records.

## Related Work (Net-New arXiv IDs, API-Verified 2026-12-27)

### Node Perturbation Theory
- **2310.00965** — Dalm, van Gerven, Ahmadi (2023): "Node Perturbation Can Effectively Train Multi-Layer Neural Networks" (v8). Theoretical foundation for node/activation perturbation in deep nets.

### FineWeb Dataset
- **2406.17557** — Penedo, Kydlicek, Ben allal et al. (2024): "The FineWeb Datasets: Decanting the Web for the Finest Text Data at Scale." 15T-token filtered CommonCrawl corpus; standard pretraining benchmark.

### Hyper-Epoch Pretraining
- **2606.03938** — Mandal, Berman, Vegesna (2026): "q0: Primitives for Hyper-Epoch Pretraining." Turns multi-epoch budget into population of diverse models; combined predictions reach lower validation loss than single refined model.

### EGGROLL Mean-Field Analysis
- **2609.10980** — Kaya, Hashemi (2026): "EGGROLL, Unrolled." Characterizes EGGROLL update mean field at finite rank as resolvent applied to gradient of perturbation-smoothed objective; can make mean field nonconservative. (LOO-ROLL estimator detail not in abstract.)

### Prior ZO/ES Methods (Already in Wiki)
- **1703.03864** — Salimans et al. (2017): Evolution Strategies (weight-space ES foundation)
- **2511.16652** — EGGROLL (low-rank Gaussian products for LLMs)
- **2305.17333** — MeZO (memory-efficient ZO for fine-tuning)
- **2509.10973** — Vegesna, Dahal (2025): "Decoupling Search and Learning"

## Discrepancies vs Doc-12 (Noise Speedrun)

This report is **stale** relative to doc-12's verified state (2026-12-27):
- "Two tracks" → repo has **three** tracks (val loss, speedrun, open architecture)
- "Fastest time to val loss 4.2" → target now **3.5**
- "10M-token FineWeb one epoch max" → now **30M tokens**; 10M archived 2026-10-22
- "Current record Dust-AdamW 4.167 in 1.76 h" → 10M-era; track-1 record now **3.767 @ 5h17m on 30M** (Dust w/ Adam, 24k population, lr cooldown); Rodolà speedrun **2.71 s** (doc-12)

Doc-12's `forward-only-pretraining-noise-speedrun.md` covers the current Noise framework state.

## Unverified Claims

- ~~EGGROLL "~91% of pure batch inference"~~ — **VERIFIED 2026-12-27** from primary abstract (2511.16652): "achieving up to 91% of the throughput of pure batch inference" at large population sizes (via doc-17 ZO landscape report)
- "Larger populations favor slower decay" (no primary source)
- MeZO "~1% of Adam up to 66B" (no primary source)
- Allaire/KronZO (no IDs)
- torchrun command syntax (implementation detail)
- industriaalist X post (https://x.com/industriaalist/status/2107194534501433804)
- "Forward-from-perturbed-layer cost comparable to checkpointed backprop" (huskydoge wall-clock table supports cost point but not this specific comparison)

## Offline Code Excerpt — The DUST Estimator (verbatim)

Verbatim excerpt from [`qlabs-eng/dust`](https://github.com/qlabs-eng/dust) — `dust.py` @ `main`, fetched 2026-12-28.
`direct_errors` implements the paper's Appendix 2.2 estimator: per-token Gaussian jitter on layer outputs, reward-weighted noise averaged over draws = estimated error at the site; the einsum contracts reward against noise draws.
Not vendored as a submodule (wiki policy); the excerpt plus the page text is enough to re-derive a fresh implementation offline.
Live status of all referenced repos: [[code-repos]].

```python
    def noise(self, *shape, dtype=None):
        return torch.randn(*shape, device=self.device, dtype=dtype or self.dtype, generator=self.generator)

    def losses(self, x, y):
        with self.autocast():
            return self.model(x, y, loss_reduction='none').view_as(y).float()

    def capture(self, x, y):
        self.x, self.y = x, y
        self.batch, self.length = x.shape
        self.capturing = True
        try:
            self.clean_loss = self.losses(x, y)
        finally:
            self.capturing = False

    def direct_errors(self, sites, draws, sigma):
        """One-sided loss drops, centered across each chunk of draws. """
        n = self.settings.nrep
        x, y = self.x.repeat(n, 1), self.y.repeat(n, 1)
        width = lambda s: self.model.config.n_embd if s.startswith('o@') else self.outputs[s].shape[-1]
        errors = {s: torch.zeros(self.batch, self.length, width(s), device=self.device) for s in sites}

        for _ in range(draws // n):
            noise = {s: self.noise(n * self.batch, self.length, width(s)) for s in sites}
            self.jitter = {s: sigma * a for s, a in noise.items()}
            try:
                perturbed_loss = self.losses(x, y).view(n, self.batch, self.length)
            finally:
                self.jitter = {}

            reward = self.clean_loss.unsqueeze(0) - perturbed_loss
            if n > 1:
                reward = reward - reward.mean(0, keepdim=True)
            for site, a in noise.items():
                errors[site] -= torch.einsum(
                    'nbt,nbtd->btd', reward.to(self.dtype),
                    a.view(n, self.batch, self.length, -1),
                ).float() / sigma

        return {s: error / draws for s, error in errors.items()}
```

## See Also

- `concepts/forward-only-pretraining-noise-speedrun.md` — Noise competition framework (current state, doc 12)
- `concepts/relay-forward-only-pretraining.md` — Relay backprop-free pretraining (doc 13)
- `concepts/forward-forward.md` — Forward-Forward algorithm (alternative to backprop)
- `concepts/zeroth-order-optimization-landscape.md` — ZO prior art & 2026 frontier: orthogonal probing, control variates, the two Dust improvements (doc 17)
- `references/arxiv-index.md` — Section 18: Zeroth-Order Optimization / Evolution Strategies

---

**Confidence: HIGH** — All core claims verified against primary sources (Dust page, appendix, huskydoge reproduction). Four new arXiv IDs API-verified. Stale-claim corrections cross-referenced to doc-12.
