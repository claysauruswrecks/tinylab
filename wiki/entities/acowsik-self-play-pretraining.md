---
title: Self-Play Pretraining Reproduction (acowsik)
created: 2026-09-25
updated: 2026-12-28
type: entity
tags: [open-source, tiny-models, reproduction, evaluation]
sources: [raw/articles/self-play-pretraining-zero-data.md]
confidence: high
state: draft
---

# Self-Play Pretraining Reproduction (acowsik)

**Repo:** https://github.com/acowsik/self_play_pretraining (cloned at 2026-09-25)

Figure/table reproduction code for the [[self-play-pretraining]] paper. Designed to run offline without GPU, enabling verification of the paper's scaling claims.

## Repository Structure

| Directory | Purpose |
|---|---|
| `figures/figure1/` | Main scaling results — power-law fits, Pareto frontiers |
| `figures/figure2/` | Multi-modality comparison (self-play vs uniform prior vs PCFG) |
| `figures/figure4/` | ICL comparison — self-play vs baselines on ICL tasks |
| `figures/figure5/` | SUM task behavior analysis (5-category classification, entropy) |
| `figures/figure8/` | DCLM text microscope |
| `figures/figure9/` | CIFAR-10 HWC microscope |
| `figures/figure10/` | Beethoven fifth microscope |
| `tables/table1/` | Prior analysis — Poisson CI for sequence discovery |
| `tables/table2/` | Table generation and scaling analysis |
| `tables/table5/` | Additional table data |
| `datasets/` | Evaluation corpus baking infrastructure |

## Key Implementation Details

- **Scaling analysis**: `scaling_analysis.py` — shared module for power-law fits (2-parameter `loss = A × C^(-alpha)` and 3-parameter `loss = floor + A × C^(-alpha)`), Pareto envelope construction, Huber + Nelder-Mead robust fitting
- **Sequence detection**: `detect.py` — mod-256 classifier for arithmetic, quadratic, cubic, Fibonacci, geometric sequences (KMP period detection, min period ≥30)
- **ICL harness**: `figures/figure5/README.md` — 12 task families, 7 runner scripts, results in `icl_all_data.json`
- **SUM behavior**: `make_sum_behavior.py` — 1024 trials × 12 context lengths, seed 23, 4-seed probability ensemble at round 2816
- **Evaluation corpus baking**: 20+ prepare scripts, context-stamped output, atomic writes with validation

## Model Specs (from codebase)

- 6 architecture rungs: 99k → 24M parameters
- 4096-token context, 1536 program pool per round
- 1024 programs/round (self-play), uniform prior comparison
- Checkpoints every 256 rounds at self-play round 2816

## Offline Code Excerpt — Minimal Self-Play Model Core (verbatim)

Verbatim excerpt from [`acowsik/self_play_pretraining`](https://github.com/acowsik/self_play_pretraining) — `scoring/src/framework/model.py` @ `main`, fetched 2026-12-28.
RMSNorm + RoPE + GQA causal attention with KV cache — the learner/generator model used by the self-play scoring framework.
Not vendored as a submodule (wiki policy); the excerpt plus the page text is enough to re-derive a fresh implementation offline.
Live status of all referenced repos: [[code-repos]].

```python
class _RMSNorm(nn.Module):
    def __init__(self, d_model: int, eps: float = _RMS_NORM_EPS):
        super().__init__()
        self.weight = nn.Parameter(torch.ones(d_model))
        self.eps = eps

    def forward(self, x):
        dtype = x.dtype
        x = x.float()
        x = x * torch.rsqrt(x.pow(2).mean(-1, keepdim=True) + self.eps)
        return self.weight * x.to(dtype)


class _RotaryEmbedding(nn.Module):
    def __init__(self, head_dim: int, theta: float = _ROPE_THETA):
        super().__init__()
        inv_freq = 1.0 / (theta ** (torch.arange(0, head_dim, 2).float() / head_dim))
        self.register_buffer("inv_freq", inv_freq, persistent=False)

    def forward(self, x, positions):
        # positions [T] -> cos/sin [1, 1, T, head_dim], broadcast over batch
        # and heads.
        freqs = torch.outer(positions.float(), self.inv_freq)
        emb = torch.cat((freqs, freqs), dim=-1)[None, None]
        return emb.cos().to(x.dtype), emb.sin().to(x.dtype)


def _rotate_half(x):
    half = x.shape[-1] // 2
    return torch.cat((-x[..., half:], x[..., :half]), dim=-1)


def _apply_rotary(q, k, cos, sin):
    return ((q * cos + _rotate_half(q) * sin).to(q.dtype),
            (k * cos + _rotate_half(k) * sin).to(k.dtype))


def _repeat_kv(x, groups: int):
    if groups == 1:
        return x
    B, H, T, D = x.shape
    return x[:, :, None].expand(B, H, groups, T, D).reshape(B, H * groups, T, D)


def _row_masks(input_ids):
    """``(active [B, T], output_mask [B])`` boolean masks.

    A position is active until its row's first ``F`` byte; rows that start
    with the output prefix are always fully active.
    """
    output_mask = input_ids[:, 0] == OUTPUT_PREFIX[0]
    f_cumsum = (input_ids == ord("F")).cumsum(dim=1)
    active = (f_cumsum < 1) | output_mask[:, None]
    return active, output_mask


class _CausalSelfAttention(nn.Module):
    def __init__(self, d_model: int, n_heads: int, n_kv_heads: int):
        super().__init__()
        assert d_model % n_heads == 0
        assert n_heads % n_kv_heads == 0
        self.n_heads = n_heads
        self.n_kv_heads = n_kv_heads
        self.n_kv_groups = n_heads // n_kv_heads
        self.head_dim = d_model // n_heads
        assert self.head_dim % 2 == 0, "RoPE needs an even head_dim"
        self.scale = self.head_dim ** -0.5
        self.q_proj = nn.Linear(d_model, n_heads * self.head_dim, bias=False)
        self.k_proj = nn.Linear(d_model, n_kv_heads * self.head_dim, bias=False)
        self.v_proj = nn.Linear(d_model, n_kv_heads * self.head_dim, bias=False)
        self.o_proj = nn.Linear(n_heads * self.head_dim, d_model, bias=False)

    def forward(self, x, position_embeddings, kv_buf=None, cache_pos=0):
        B, T, C = x.shape
        q = self.q_proj(x).view(B, T, self.n_heads, self.head_dim).transpose(1, 2)
        k = self.k_proj(x).view(B, T, self.n_kv_heads, self.head_dim).transpose(1, 2)
        v = self.v_proj(x).view(B, T, self.n_kv_heads, self.head_dim).transpose(1, 2)
        # Rotate before caching, so cached keys need no re-rotation later.
        q, k = _apply_rotary(q, k, *position_embeddings)

        if kv_buf is not None:
            k_buf, v_buf = kv_buf
            k_buf[:, :, cache_pos:cache_pos + T] = k
            v_buf[:, :, cache_pos:cache_pos + T] = v
            k = _repeat_kv(k_buf[:, :, :cache_pos + T], self.n_kv_groups)
            v = _repeat_kv(v_buf[:, :, :cache_pos + T], self.n_kv_groups)
            y = F.scaled_dot_product_attention(q, k, v, is_causal=T > 1,
                                               scale=self.scale)
        else:
            y = F.scaled_dot_product_attention(q, _repeat_kv(k, self.n_kv_groups),
                                               _repeat_kv(v, self.n_kv_groups),
                                               is_causal=True, scale=self.scale)
        y = y.transpose(1, 2).contiguous().view(B, T, C)
        return self.o_proj(y)
```

## See Also

-  — the paper this reproduces
- nourya-cohen-solomonoff-paper — released checkpoints
- [[kaplan-hoffmann-scaling]] — scaling law comparison
- [[in-context-learning]] — ICL emergence

<!-- merged from concepts/acowsik-self-play-pretraining.md (archived 2026-12-27) -->

## What It Is

Two randomly initialized transformers (generator + learner) co-evolve through an iterative loop:

1. **Generator** proposes short programs in a Brainfuck-like language
2. **Learner** trains by standard next-token prediction on the resulting byte strings
3. **Generator** is updated with RL using a "gradient-overlap" reward that prefers programs pushing the learner along its current learning trajectory
4. Training proceeds in interleaved rounds: sample → execute → update learner → compute rewards → update generator

## Key Innovation

The generator is **adaptive and learner-aware**, unlike prior work that used fixed random programs. The reward function is the absolute value of the AdamW-preconditioned inner product between the gradient of the learner's loss and the learner's recent parameter movement. A KL penalty toward a uniform (Solomonoff-like) prior keeps the generator from collapsing.

## Resources

- Paper: https://arxiv.org/abs/2609.30063
- Code: https://github.com/acowsik/self_play_pretraining
- Checkpoints: https://huggingface.co/nourya-cohen/solomonoff-paper

## Related Concepts

- [Self-Play Pretraining](self-play-pretraining.md) — the broader concept
- [Nourya Cohen Solomonoff Paper](nourya-cohen-solomonoff-paper.md) — the paper entity
- [In-Context Learning](in-context-learning.md) — emergent capability
