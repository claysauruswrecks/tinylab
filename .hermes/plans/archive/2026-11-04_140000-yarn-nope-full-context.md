---
title: YaRN temp + NoPE wiring + full NTK-by-parts
created: 2026-11-04
updated: 2026-11-04
type: plan
tags: [yarn, nope, ntk-by-parts, swan, context-extension]
state: draft
---

# YaRN temp + NoPE wiring + full NTK-by-parts

> **For Hermes:** Implement phase-by-phase. Verify each task before proceeding.

**Goal:** Wire YaRN temperature scaling into swa.py attention, add NoPE layer support to codi/composition/simcot model builders, and provide a full NTK-by-parts YaRN implementation alongside the existing simple base-scaling version.

**Architecture:**
- rope.py: keep `rope()` (baseline) and `rope_with_ntk()` (simple base scaling) as-is; add `rope_with_ntk_by_parts()` (true YaRN ramp function over dimensions)
- swa.py: apply `yarn_temp` scaling to attention logits before softmax; YaRN factor routes to whichever rope function is selected
- core.py: already supports `kind="nope"` — no changes needed
- codi/composition/simcot model builders: thread `nope_layers` so they build mixed NoPE/SWA blocks

**Config fields (already exist in ModelConfig):**
- `yarn_factor`: float|None — context extension factor (>1.0 enables YaRN)
- `yarn_temp`: float|None — attention temperature scaling
- `yarn_mode`: str — "ntk" (simple, default) or "ntk_by_parts" (advanced)
- `nope_layers`: int — number of NoPE layers (0 = disabled)
- `nope_pattern`: str — "1:3" SWAN pattern
- `nope_log_a`: float — log scaling factor for NoPE

**Files to modify:**
- `tinylab/model/rope.py` — add `rope_with_ntk_by_parts()`
- `tinylab/model/swa.py` — thread `yarn_temp`, route YaRN mode
- `m2r/config.py` — add `yarn_mode` field
- `tinylab/train/cli.py` — add `--yarn-mode` arg
- `tinylab/model/codi_model.py` — support NoPE layers
- `tinylab/model/composition_model.py` — support NoPE layers
- `tinylab/model/simcot_model.py` — support NoPE layers

---

## Execution tracking

| Phase | Status | Commit |
|-------|--------|--------|
| 1.1 Add NTK-by-parts rope + yarn_mode config + CLI | pending | |
| 1.2 YaRN temperature scaling in swa.py | pending | |
| 1.3 NoPE support in codi_model.py | pending | |
| 1.4 NoPE support in composition_model.py | pending | |
| 1.5 NoPE support in simcot_model.py | pending | |
| 1.6 Integration verification | pending | |
| Handoff | pending | |

---

## Task 1.1: Add NTK-by-parts rope + yarn_mode config + CLI

**Objective:** Add full YaRN NTK-by-parts ramp function to rope.py, add `yarn_mode` config field, and CLI arg.

**Files:**
- Modify: `tinylab/model/rope.py`
- Modify: `m2r/config.py`
- Modify: `tinylab/train/cli.py`

**Code changes:**

1. **`rope.py`** — add `rope_with_ntk_by_parts()` after `rope_with_ntk()`:

```python
def rope_with_ntk_by_parts(
    x: torch.Tensor,
    pos: torch.Tensor,
    base: float = 10000.0,
    rope_window: int | None = None,
    ntk_factor: float = 1.0,
) -> torch.Tensor:
    """RoPE with true NTK-by-parts interpolation (YaRN ICLR 2024).

    Applies a dimension-wise ramp function gamma(r) to blend between
    the original frequency and the rescaled frequency.

    NTK-by-parts formula:
        gamma(r) = 0        if r > beta   (preserve high-freq)
        gamma(r) = 1        if r < alpha  (full PI for low-freq)
        gamma(r) = (beta - r) / (beta - alpha)  for middle band

    Then: theta'_d = (1 - gamma) * theta_d / s + gamma * theta_d

    Args:
        x: Input tensor [..., d] where d is even.
        pos: Position tensor [B].
        base: Base frequency. Default 10000.0.
        rope_window: If set, positions cycle via pos % rope_window.
        ntk_factor: Context extension scale s (>1.0 for extension).

    Returns:
        Rotary-embedded tensor of same shape as x.
    """
    if rope_window is not None:
        pos = pos % rope_window

    half = x.shape[-1] // 2
    ad = torch.float64 if x.dtype == torch.float64 else torch.float32

    # Original inv_freq
    inv = base ** (-torch.arange(half, dtype=ad, device=x.device) / half)

    if ntk_factor > 1.0:
        s = ntk_factor
        # Standard YaRN defaults
        alpha = 0.1
        beta = 1.0

        # For each dimension d_idx in [0, half):
        #   r_d = d_idx / half  (normalized to [0, 1))
        #   gamma = clamp((beta - r) / (beta - alpha), 0, 1)
        #   theta'_d = (1 - gamma) * theta_d / s + gamma * theta_d
        #   => inv'_d = inv_d * ((1 - gamma) / s + gamma)

        d_idx = torch.arange(half, dtype=ad, device=x.device)
        r = d_idx / half  # [0, 0.5, ..., (half-1)/half]

        # Clamp alpha/beta to valid range for the ramp
        a = alpha
        b = beta
        gamma = torch.clamp((b - r) / (b - a), 0.0, 1.0)

        # Blend: inv' = inv * ((1-gamma)/s + gamma)
        blend = (1.0 - gamma) / s + gamma
        inv = inv * blend

    ang = pos.to(ad)[:, None] * inv[None, :]
    cos, sin = ang.cos().to(x.dtype), ang.sin().to(x.dtype)
    while cos.dim() < x.dim():
        cos, sin = cos.unsqueeze(0), sin.unsqueeze(0)
    x1, x2 = x[..., :half], x[..., half:]
    return torch.cat([x1 * cos - x2 * sin, x1 * sin + x2 * cos], dim=-1)
```

2. **`config.py`** — add `yarn_mode` field to `ModelConfig` (after line 69):

Replace:
```python
    yarn_factor: float | None = None  # Context extension factor (>1.0 for extension)
    yarn_temp: float | None = None  # Attention temperature scaling
```

With:
```python
    yarn_factor: float | None = None  # Context extension factor (>1.0 for extension)
    yarn_temp: float | None = None  # Attention temperature scaling
    yarn_mode: str = "ntk"  # "ntk" = simple base scaling; "ntk_by_parts" = true YaRN ramp
```

Also add `yarn_mode` to the `__init__` signature (line ~236) and `__post_init__` (line ~346) and `model_dict` (line ~350) and `field_names` (line ~410) — add `"yarn_mode"` in each of those four places.

3. **`train/cli.py`** — add `--yarn-mode` arg (after `--yarn-temp`):

```python
    p.add_argument(
        "--yarn-mode",
        type=str,
        default=None,
        choices=["ntk", "ntk_by_parts"],
        help="YaRN mode: 'ntk' (simple base scaling) or 'ntk_by_parts' (true NTK-by-parts ramp).",
    )
```

4. **`train/config.py`** — add `yarn_mode` override in `apply_cli_overrides()` (after `yarn_temp` block, line ~101):

```python
    if args.yarn_mode is not None:
        object.__setattr__(config.model, "yarn_mode", args.yarn_mode)
        warnings.warn(f"YaRN mode: {args.yarn_mode}")
```

**Verification:**
```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
.venv/bin/python -c "
from tinylab.config import ModelConfig
c = ModelConfig(yarn_factor=2.0, yarn_temp=0.815, yarn_mode='ntk_by_parts')
print(f'yarn_factor: {c.yarn_factor}')
print(f'yarn_temp: {c.yarn_temp}')
print(f'yarn_mode: {c.yarn_mode}')
print('Config OK')
"
.venv/bin/python -c "
from tinylab.model.rope import rope_with_ntk_by_parts
import torch
x = torch.randn(1, 4, 256)
pos = torch.arange(4)
out = rope_with_ntk_by_parts(x, pos, ntk_factor=2.0)
assert out.shape == x.shape
print(f'rope_with_ntk_by_parts OK, shape={out.shape}')
"
```

**Constraints:**
- `yarn_mode="ntk"` is the default (matches existing behavior)
- `yarn_factor=None` or `1.0` means no rescaling (backward compatible)
- `rope_with_ntk_by_parts` must produce same output as `rope_with_ntk` when `ntk_factor=1.0`

---

## Task 1.2: YaRN temperature scaling in swa.py

**Objective:** Apply `yarn_temp` to attention logits before softmax in swa.py.

**Files:**
- Modify: `tinylab/model/swa.py`

**Code changes:**

In `SlidingWindowAttention.forward()`, apply temperature scaling after the SDPA call but before the final projection. The temperature is applied to the attention scores (QK^T / sqrt(d)) before softmax. Since SDPA handles softmax internally, we apply temperature scaling by adjusting the scale factor:

Replace the two SDPA calls (chunk 0 and rest) to use `yarn_temp`-adjusted scale:

In the chunk 0 SDPA (line ~217-224), replace:
```python
        o0 = F.scaled_dot_product_attention(
            q[:, 0].contiguous(),
            k_cur[:, 0].contiguous(),
            vc[:, 0].contiguous(),
            attn_mask=m0,
            scale=c.d_head**-0.5,
            enable_gqa=True,
        )
```

With:
```python
        # YaRN temperature scaling: adjust scale factor so softmax sees scaled logits
        scale = c.d_head**-0.5
        if getattr(c, "yarn_temp", None) is not None and c.yarn_temp != 1.0:
            scale /= c.yarn_temp
        o0 = F.scaled_dot_product_attention(
            q[:, 0].contiguous(),
            k_cur[:, 0].contiguous(),
            vc[:, 0].contiguous(),
            attn_mask=m0,
            scale=scale,
            enable_gqa=True,
        )
```

In the chunk 1+ SDPA (line ~244-251), replace:
```python
            orest = F.scaled_dot_product_attention(
                q[:, 1:].reshape(n, c.q_heads, W, c.d_head),
                kk.reshape(n, c.kv_heads, 2 * W, c.d_head),
                vv.reshape(n, c.kv_heads, 2 * W, c.d_head),
                attn_mask=am,
                scale=c.d_head**-0.5,
                enable_gqa=True,
            )
```

With:
```python
            # YaRN temperature scaling
            scale = c.d_head**-0.5
            if getattr(c, "yarn_temp", None) is not None and c.yarn_temp != 1.0:
                scale /= c.yarn_temp
            orest = F.scaled_dot_product_attention(
                q[:, 1:].reshape(n, c.q_heads, W, c.d_head),
                kk.reshape(n, c.kv_heads, 2 * W, c.d_head),
                vv.reshape(n, c.kv_heads, 2 * W, c.d_head),
                attn_mask=am,
                scale=scale,
                enable_gqa=True,
            )
```

**Verification:**
```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
.venv/bin/python -c "
from tinylab.config import ModelConfig
from tinylab.model.swa import SlidingWindowAttention
import torch

c = ModelConfig(yarn_temp=0.815)
attn = SlidingWindowAttention(c)
x = torch.randn(2, 64, c.d_model)
mask = torch.ones(1, 64, 128)
out = attn(x, mask)
assert out.shape == x.shape
print(f'Yarn temp scaling OK, shape={out.shape}')

# Verify backward works
loss = out.sum()
loss.backward()
print('Backward OK')
"
```

**Constraints:**
- `yarn_temp=None` or `1.0` = no scaling (backward compatible)
- Temperature scaling must not break gradient flow

---

## Task 1.3: NoPE support in codi_model.py

**Objective:** Thread `nope_layers` through CodiModel's encoder and decoder block creation.

**Files:**
- Modify: `tinylab/model/codi_model.py`

**Code changes:**

In `CodiModel.__init__()` (line ~44-73), replace the hardcoded SWA block creation:

Replace:
```python
        # Encoder: shared SWA blocks
        self.encoder_blocks = nn.ModuleList(Block(c, "swa") for _ in range(n_layers))

        # Decoder: shared SWA blocks
        self.decoder_blocks = nn.ModuleList(Block(c, "swa") for _ in range(n_layers))
```

With:
```python
        # Build layer types: NoPE layers first (if enabled), then swa.
        # SWAN pattern: 1 NoPE + 3 SWA (1:3 ratio).
        nope_count = 0
        if c.nope_layers > 0:
            nope_count = c.nope_layers
        effective_types: list[str] = []
        if nope_count > 0:
            effective_types.extend(["nope"] * nope_count)
        base_count = n_layers - nope_count
        effective_types.extend(["swa"] * base_count)
        assert len(effective_types) == n_layers

        # Encoder: NoPE + SWA blocks
        self.encoder_blocks = nn.ModuleList(
            Block(c, k, nope_log_a=c.nope_log_a) for k in effective_types
        )

        # Decoder: NoPE + SWA blocks
        self.decoder_blocks = nn.ModuleList(
            Block(c, k, nope_log_a=c.nope_log_a) for k in effective_types
        )
```

**Verification:**
```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
.venv/bin/python -c "
from tinylab.config import ModelConfig
from tinylab.model.codi_model import CodiModel
import torch

# Test with NoPE
c = ModelConfig(n_layers=4, nope_layers=1)
m = CodiModel(c, n_layers=4)
assert len(m.encoder_blocks) == 4
assert len(m.decoder_blocks) == 4
assert m.encoder_blocks[0].kind == 'nope'
assert m.encoder_blocks[1].kind == 'swa'
print(f'CodiModel NoPE OK: {m.encoder_blocks[0].kind}, {m.encoder_blocks[1].kind}')

# Test without NoPE (backward compatible)
c2 = ModelConfig(n_layers=4, nope_layers=0)
m2 = CodiModel(c2, n_layers=4)
assert all(b.kind == 'swa' for b in m2.encoder_blocks)
print('CodiModel backward compatible OK')

# Test forward
x = torch.randint(0, 1000, (2, 32))
m = CodiModel(ModelConfig(n_layers=2), n_layers=2)
mask = torch.ones(1, 32, 32)
out = m.body(x, mask)
print(f'Forward OK, shape={out.shape}')
"
```

**Constraints:**
- `nope_layers=0` must produce identical architecture to current code (all SWA)
- NoPE layers must come first, then SWA (following SWAN pattern)

---

## Task 1.4: NoPE support in composition_model.py

**Objective:** Thread `nope_layers` through CompositionModel's block creation.

**Files:**
- Modify: `tinylab/model/composition_model.py`

**Code changes:**

In `CompositionModel.__init__()` (line ~58-87), replace:
```python
        # Blocks: each round processes through n_blocks SWA blocks
        self.blocks = nn.ModuleList(Block(c, "swa") for _ in range(n_blocks))
```

With:
```python
        # Build layer types: NoPE layers first (if enabled), then swa.
        nope_count = 0
        if c.nope_layers > 0:
            nope_count = c.nope_layers
        effective_types: list[str] = []
        if nope_count > 0:
            effective_types.extend(["nope"] * nope_count)
        base_count = n_blocks - nope_count
        effective_types.extend(["swa"] * base_count)
        assert len(effective_types) == n_blocks

        # Blocks: each round processes through blocks of mixed NoPE/SWA
        self.blocks = nn.ModuleList(
            Block(c, k, nope_log_a=c.nope_log_a) for k in effective_types
        )
```

**Verification:**
```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
.venv/bin/python -c "
from tinylab.config import ModelConfig
from tinylab.model.composition_model import CompositionModel
import torch

# Test with NoPE
c = ModelConfig(n_layers=4, nope_layers=1)
m = CompositionModel(c, n_blocks=2)
assert len(m.blocks) == 2
print(f'CompositionModel NoPE OK: {[b.kind for b in m.blocks]}')

# Test backward compatible (nope_layers=0)
c2 = ModelConfig(n_layers=4, nope_layers=0)
m2 = CompositionModel(c2, n_blocks=2)
assert all(b.kind == 'swa' for b in m2.blocks)
print('CompositionModel backward compatible OK')

# Test forward + loss
x = torch.randint(0, 1000, (1, 32))
mask = torch.ones(1, 32, 32)
loss = m.full_loss(x, x, mask)
print(f'Forward+loss OK, loss={loss.item():.4f}')
"
```

---

## Task 1.5: NoPE support in simcot_model.py

**Objective:** Thread `nope_layers` through SimCoTModel's encoder and decoder block creation.

**Files:**
- Modify: `tinylab/model/simcot_model.py`

**Code changes:**

In `SimCoTModel.__init__()` (line ~45-87), replace:
```python
        # Encoder: shared SWA blocks
        self.encoder_blocks = nn.ModuleList(Block(c, "swa") for _ in range(n_layers))

        # Decoder: shared SWA blocks
        self.decoder_blocks = nn.ModuleList(Block(c, "swa") for _ in range(n_layers))
```

With:
```python
        # Build layer types: NoPE layers first (if enabled), then swa.
        nope_count = 0
        if c.nope_layers > 0:
            nope_count = c.nope_layers
        effective_types: list[str] = []
        if nope_count > 0:
            effective_types.extend(["nope"] * nope_count)
        base_count = n_layers - nope_count
        effective_types.extend(["swa"] * base_count)
        assert len(effective_types) == n_layers

        # Encoder: NoPE + SWA blocks
        self.encoder_blocks = nn.ModuleList(
            Block(c, k, nope_log_a=c.nope_log_a) for k in effective_types
        )

        # Decoder: NoPE + SWA blocks
        self.decoder_blocks = nn.ModuleList(
            Block(c, k, nope_log_a=c.nope_log_a) for k in effective_types
        )
```

**Verification:**
```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
.venv/bin/python -c "
from tinylab.config import ModelConfig
from tinylab.model.simcot_model import SimCoTModel
import torch

# Test with NoPE
c = ModelConfig(n_layers=4, nope_layers=1)
m = SimCoTModel(c, n_layers=4)
assert len(m.encoder_blocks) == 4
assert m.encoder_blocks[0].kind == 'nope'
assert m.encoder_blocks[1].kind == 'swa'
print(f'SimCoTModel NoPE OK: {[b.kind for b in m.encoder_blocks]}')

# Test backward compatible
c2 = ModelConfig(n_layers=4, nope_layers=0)
m2 = SimCoTModel(c2, n_layers=4)
assert all(b.kind == 'swa' for b in m2.encoder_blocks)
print('SimCoTModel backward compatible OK')

# Test forward + loss
x = torch.randint(0, 1000, (2, 32))
mask = torch.ones(1, 32, 32)
m = SimCoTModel(ModelConfig(n_layers=2), n_layers=2)
loss = m.full_loss(x, x, mask)
print(f'Forward+loss OK, loss={loss.item():.4f}')
"
```

---

## Task 1.6: Integration verification

**Objective:** End-to-end test that all combinations work together.

**Verification:**
```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
.venv/bin/python -c "
from tinylab.config import ModelConfig
from tinylab.model.codi_model import CodiModel
from tinylab.model.composition_model import CompositionModel
from tinylab.model.simcot_model import SimCoTModel
from tinylab.model.rope import rope, rope_with_ntk, rope_with_ntk_by_parts
import torch

x = torch.randn(1, 8, 256)
pos = torch.arange(8)

# Test all rope modes
out1 = rope(x, pos)
out2 = rope_with_ntk(x, pos, ntk_factor=2.0)
out3 = rope_with_ntk_by_parts(x, pos, ntk_factor=2.0)
assert out1.shape == out2.shape == out3.shape == x.shape
print('All rope functions OK')

# Test rope_with_ntk_by_parts matches rope when ntk_factor=1.0
out_same = rope_with_ntk_by_parts(x, pos, ntk_factor=1.0)
diff = (out_same - out1).abs().max().item()
print(f'ntk_factor=1.0 diff from rope: {diff:.2e}')

# Test each model with all config combos
configs = [
    ('no context ext', ModelConfig(n_layers=2, nope_layers=0, yarn_factor=None)),
    ('yarn simple', ModelConfig(n_layers=2, nope_layers=0, yarn_factor=2.0, yarn_temp=0.815, yarn_mode='ntk')),
    ('yarn by-parts', ModelConfig(n_layers=2, nope_layers=0, yarn_factor=2.0, yarn_temp=0.815, yarn_mode='ntk_by_parts')),
    ('nope only', ModelConfig(n_layers=4, nope_layers=1, yarn_factor=None)),
    ('yarn + nope', ModelConfig(n_layers=4, nope_layers=1, yarn_factor=2.0, yarn_temp=0.815, yarn_mode='ntk_by_parts')),
]

for name, c in configs:
    for ModelCls, n in [(CodiModel, 2), (CompositionModel, 2), (SimCoTModel, 2)]:
        m = ModelCls(c, n_layers=n)
        mx = torch.randint(0, 1000, (1, 16))
        mm = torch.ones(1, 16, 16)
        loss = m.full_loss(mx, mx, mm)
        loss.backward()
    print(f'{name}: all models OK')

print('Integration OK')
"
```

**Constraints:**
- All configs must produce valid gradients (backward must not fail)
- No regressions on existing configs (nope_layers=0, yarn_factor=None)

---

## Handoff

- [ ] Task 1.1: NTK-by-parts rope + yarn_mode config + CLI — verified
- [ ] Task 1.2: YaRN temperature scaling in swa.py — verified
- [ ] Task 1.3: NoPE support in codi_model.py — verified
- [ ] Task 1.4: NoPE support in composition_model.py — verified
- [ ] Task 1.5: NoPE support in simcot_model.py — verified
- [ ] Task 1.6: Integration verification — verified
- All changes committed
- Plan status: COMPLETE
