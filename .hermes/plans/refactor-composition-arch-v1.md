# Refactor CompositionModel Architecture — Final Plan

> **For Hermes:** Use subagent-driven-development skill to implement this plan task-by-task.

**Goal:** Match the user's specified flow and eliminate redundant compute to restore throughput to ~10-15K tok/s on CPU, while preserving gradient flow through the looped blocks.

**Current throughput:** ~4,500 tok/s (compiled, 16K, batch=1). Target: 10-15K tok/s.

**Root causes identified:**
1. LoGoAttention runs 3 SDPA passes per block (global SSD + local SSD + SWA-aug) = 15 passes total for 5 blocks.
2. Re-inject adds 4 new Linear layers (262K params + 1 gate) that add overhead even when gate=0.
3. Global SSD weights are per-block (5 copies), not shared — wastes compute and params.
4. Re-inject fires at `round_i > 0` (after round 2 only), but should fire after round 1 (before round 2). Q from previous round, not from layer0_out.
5. `loop_block.py` is unused — `CompositionModel` has its own inline loop, not `LoopBlock`.

---

## Target Architecture (User Spec, Verified)

```
Input x (embeddings) [B, T, d]
│
├── Layer 0 (anchor, processed once):
│   ├── A: Global SSD (chunkwise Mamba-3, trainable params, O(T))
│   │   - Runs once on x
│   │   - Returns: global_ssd_out [B, T, d], global_ssd_state [B, n_heads, n_state, d_head]
│   │   - State cached for reuse by layers 1-4 (no recompute)
│   │
│   ├── B: SWA (window=128)
│   │   - Runs on x, window=128
│   │   - Returns: swa_out [B, T, d]
│   │
│   └── Blend: layer0_out = 0.5 * global_ssd_out + 0.5 * swa_out [B, T, d]
│       (global_ssd_state cached for layers 1-4)
│
├── Round 1 (layers 1-4, same 4 blocks, processed sequentially):
│   │
│   ├── Layer 1: local_ssd(layer0_out, global_ssd_state) → out1
│   │   - Input from: layer0_out (anchor blend)
│   │   - Local SSD with state resumption from global_ssd_state
│   │   - 1 SDPA pass per block
│   │
│   ├── Layer 2: local_ssd(out1, global_ssd_state) → out2
│   │   - Input from: out1 (previous block output)
│   │   - DeepLoop residual: x = alpha*x + block_out, RMSNorm(x)
│   │
│   ├── Layer 3: local_ssd(out2, global_ssd_state) → out3
│   │   - Same pattern, DeepLoop residual
│   │
│   ├── Layer 4: local_ssd(out3, global_ssd_state) → out4
│   │   - Same pattern, DeepLoop residual
│   │
│   └── → round1_out [B, T, d]
│
├── Re-inject (once, after round 1, before round 2):
│   ├── Q from: layer0_out (anchor, fixed reference)
│   ├── K/V from: round1_out (current state)
│   ├── Cross-attention: attn(Q=layer0, K=round1, V=round1)
│   │   - Uses existing mixer attention (no new Linear layers)
│   │   - Multi-token queries: layer0_out full sequence as Q
│   │   - Softmax-normalized — no gradient death
│   └── → reinjected [B, T, d]
│
├── Round 2 (layers 1-4, same weights):
│   │
│   ├── Layer 1: local_ssd(reinjected, global_ssd_state) → out1
│   │   - Input from: reinjected (re-injected state)
│   │   - Same local SSD, same global state
│   │
│   ├── Layer 2-4: same pattern with DeepLoop residuals
│   │
│   └── → round2_out [B, T, d]
│
└── RMSNorm → Tied readout → logits [B, vocab]
```

---

## Decisions (from Literature Review)

### 1. DeepLoop p-value: p=0.15 (keep current)

**Why:** The wiki has empirical data at our scale (2.5M params):
- DeepLoop p=0.5: blocks 1-4 get effectively zero gradients (skip/branch ratio=32x)
- Shallow p=0.15: best observed gradient flow at 2.5M params
- The gradient problem is parameter count (2.5M vs 125M for GPT-2), not scaling
- p=0.375 (half-compromise) is theoretical for larger models

**Important:** DeepLoop p and Attention Injection are **orthogonal**:
- DeepLoop p controls skip vs branch balance *within* each loop step
- Attention Injection controls information flow *between* rounds
- Both must be correct. Re-inject does NOT fix DeepLoop scaling, and vice versa.

### 2. Re-inject: Attention Injection (FLT approach), Q from layer0_out

**Why:** Direct addition (`x + alpha*e`) causes gradient death (1e-09 gate bias gradient). Attention Injection uses softmax normalization, proven stable through 12 loops.

**Q from layer0_out (anchor):** The user's spec. The anchor provides a stable, fixed reference for cross-attention.

**Multi-token queries:** Use the full `layer0_out` sequence as Q (T tokens), not just last nh positions. This avoids 1x1 attention gradient death and provides richer context.

### 3. Global SSD: single shared instance with tied projections across blocks

**Why:** Currently 6 copies of in_proj+out_proj (one per block). Tying across blocks reduces 6 copies to 1, saving ~396K params.

**Weight tying mechanism:** Create one shared SSD at `CompositionModel` level. Layer 0's `ssd_global` and all blocks' `_local_ssd` point to that SSD's modules. Each block keeps its own `states` buffer (separate tensor, not a trainable parameter).

**Implementation:** In `CompositionModel.__init__`, after creating all blocks, wire the shared projections:
```python
# After building blocks[0-5]:
self.global_ssd = SSD(...)  # Single shared SSD instance

# Tie layer 0's ssd_global to the shared SSD
self.blocks[0].mixer.ssd_global.in_proj = self.global_ssd.in_proj
self.blocks[0].mixer.ssd_global.out_proj = self.global_ssd.out_proj
self.blocks[0].mixer.ssd_global.readout_proj = self.global_ssd.readout_proj

# Tie all blocks' _local_ssd to the shared SSD
for block in self.blocks:
    block.mixer._local_ssd.in_proj = self.global_ssd.in_proj
    block.mixer._local_ssd.out_proj = self.global_ssd.out_proj
    block.mixer._local_ssd.readout_proj = self.global_ssd.readout_proj
```

**Why tie both:** Layer 0 runs `ssd_global` and layers 1-4 run `_local_ssd`. Both must share the same weights so the SSD transformation is consistent across all blocks — just with different chunk sizes and state buffers.

### 5. Layer 0: Keep LoGoAttention as-is

**Why:** No new class needed. Layer 0 IS the hybrid — it runs global SSD + local SSD + SWA-aug + blend. The distinction between layer 0 and layers 1-4 is in the forward method (what gets computed), not a separate class.

### 5.5 How Global SSD State Reaches Layers 1-4

**Two mechanisms in LoGoAttention:**

1. **State Resumption** (lines 583-596): Copies global SSD's final chunk state into local SSD's state buffer. MARCH-style — local SSD starts from global state. Local SSD uses **tied weights** with global SSD (same `in_proj`, `out_proj`, `readout_proj`), so the local SSD transforms global state through its own dynamics.

2. **SWA KV Augmentation** (lines 695-708): Projects global SSD output into K/V tokens, prepends to every chunk's KV cache. Independent second path for global information.

**For layers 1-4:** Only mechanism #1 is needed. The global SSD runs once at layer 0, its final state is cached, and layers 1-4 re-seed their local SSD from that same global state. SWA-aug is redundant — the local SSD already has global information through state resumption.

**State flow:**
```
Layer 0: global_ssd(x) → global_state [B, nc, n_heads, n_state, d_head]
         local_ssd(x, global_state) → local_ssd_out (resumed from global)

Layers 1-4: local_ssd(x, global_state) → local_ssd_out (same global state, different local input)
```

Each layer 1-4 block starts fresh from the global context, not from the previous block's local state.

### 6. Layers 1-4: Strip LoGoAttention to local SSD only

**Why:** The 3 SDPA passes per block are the dominant cost:
1. Global SSD forward (line 682) — 1 SDPA pass
2. Local SSD forward (line 687) — 1 SDPA pass (tied weights with global)
3. SWA with global KV (line 704) — 1 SDPA pass (SISA-style KV augmentation)

For layers 1-4, only #2 is needed. The global SSD already ran at layer 0. The SWA-aug is redundant — the local SSD already received the global SSD's state via MARCH-style resumption.

### 7. Mamba-3: Already enabled

Our config has Mamba-3 fully enabled: MIMO R=2, trapezoidal discretization, BC norm. No changes needed — the SSD class already implements Mamba-3 chunkwise.

---

## What's Wrong Today (vs. Target)

### Issue 1: LoGoAttention runs 3 SDPA passes per block

**Current:** Every block (0-4) runs 3 SDPA passes = 15 total.
- Global SSD forward (`_ssd_forward`) — intra-chunk diagonal SDPA
- Local SSD forward (`_ssd_local_forward`) — tied weights, another SDPA
- SWA with global KV (`_swa_forward_with_global_kv`) — full SWA pass with global KV prepended

**SISA-style KV augmentation** (`_swa_forward_with_global_kv`, lines 381-490):
1. Projects `global_out` into K/V via `global_to_local_k_proj` and `global_to_local_v_proj` (2 Linear layers, 131K params)
2. Re-runs SWA with global KV prepended to every chunk's KV cache
3. Blends: `0.5 * local_ssd_out + 0.5 * local_swa_aug`

This is redundant. The local SSD already has global information via state resumption (MARCH-style). The SWA-aug adds the same information through a different mechanism (KV tokens). For layers 1-4, strip to local SSD only.

### Issue 2: Re-inject adds 4 new Linear layers + fires at wrong time

**Current (composition_model.py lines 208-217, 346-367):**
```python
# 4 new Linear layers: 262K params + 1 gate
self.reinject_wq = nn.Linear(c.d_model, c.d_model, bias=False)
self.reinject_wk = nn.Linear(c.d_model, c.d_model, bias=False)
self.reinject_wv = nn.Linear(c.d_model, c.d_model, bias=False)
self.reinject_wo = nn.Linear(c.d_model, c.d_model, bias=False)
self.reinject_gate = nn.Parameter(torch.tensor(0.0))

# Fires at round_i > 0 (after round 2 only)
if self.re_inject and round_i > 0 and prev_round_x is not None:
    # Q from previous round's last nh tokens (only 2-4 tokens!)
    q_inj = self.reinject_wq(prev_round_x[:, -n_inject:, :])
    # K/V from current round's full sequence
    ...
```

**Problems:**
1. 4 new Linear layers add overhead even when gate=0
2. Q from only last 2-4 tokens (nh*2) — too few for meaningful cross-attention
3. Fires after round 2, not after round 1
4. Q from `prev_round_x` (round 1 output), not from `layer0_out` (anchor)

**Fix:** Q from `layer0_out` (full sequence), K/V from `round1_out`. Use existing mixer attention (no new Linear layers). Fire after round 1.

### Issue 3: SSD projections not tied across blocks

**Current:** Each block creates its own SSD instance in `_init_ssd()` (logo_attention.py:492-533). Within a block, `ssd_global.in_proj` and `_local_ssd.in_proj` are the same object (tied). But across blocks, each block has independent `in_proj`, `out_proj`, and `readout_proj` weights.

**Proof:** `blocks[0].mixer._local_ssd.in_proj is blocks[1].mixer._local_ssd.in_proj` → `False`. Each block has 2 unique SSD parameter objects (in_proj + out_proj; readout is tied to out_proj). Total: 12 parameter objects (2 per block × 6 blocks), but each appears twice in `named_parameters()` (once as `ssd_global.X`, once as `_local_ssd.X`) because they are the same object within the block.

**What "tied within block" means:** Block 0's global and local branches share in_proj/out_proj. Block 1's global and local branches share in_proj/out_proj. But Block 0's in_proj ≠ Block 1's in_proj.

**What "tied across blocks" means:** All blocks share ONE set of in_proj/out_proj/readout_proj weights. Each block still has its own `states` buffer (separate tensor, not a parameter).

**Fix:** Create a single shared SSD at `CompositionModel` level. Layer 0's `ssd_global` and all blocks' `_local_ssd` projections all point to that SSD's modules. This reduces 6 copies of in_proj+out_proj to 1 copy, saving ~396K params.

**Why tie both ssd_global and _local_ssd:** Layer 0 runs `ssd_global` and layers 1-4 run `_local_ssd`. If we only tie `_local_ssd` across blocks, layer 0's weights are still different from layers 1-4's weights. The whole point is that all blocks use the same SSD transformation — just with different chunk sizes and different state buffers.

### Issue 4: loop_block.py is unused

**Current:** `LoopBlock` class exists in `loop_block.py` but `CompositionModel` has its own inline loop in `body()`.
**Fix:** No action needed. `loop_block.py` is dead code but not harmful.

---

## Implementation Steps

### Step 1: Verify SSD class is ready for sharing

**File:** `tinylab/model/ssd.py`

No new file needed. The SSD class already supports sharing — it creates `in_proj`, `out_proj`, and `states` buffer internally. We just need to verify that sharing the SSD instance across blocks works correctly.

**Verify:** `uv run python -c "from tinylab.model.ssd import SSD; s = SSD(d_model=256, n_heads=2, d_head=128, n_state=64, chunk_size=64); print(s.in_proj.weight.shape, s.out_proj.weight.shape)"` — check shapes match.

---

### Step 2: Refactor LoGoAttention to accept mode parameter

**File:** `tinylab/model/logo_attention.py`

Add a `mode` parameter to control what gets computed:
- `mode="full"` (layer 0): global SSD + local SSD + SWA-aug + blend (current behavior)
- `mode="local"` (layers 1-4): local SSD only, with optional global_state for resumption

Key changes:
1. Add `mode` parameter to `__init__` (default "full")
2. In `forward()`: if `mode == "local"`, skip global SSD and SWA-aug, just run local SSD
3. Add `global_state` parameter to `forward()` for state resumption
4. Add `forward_with_q(q, k, v, mask)` method for re-inject — uses local attention projections with external Q/K/V

```python
# In __init__:
def __init__(self, ..., mode="full"):
    self.mode = mode  # "full" = layer 0, "local" = layers 1-4

# In forward():
def forward(self, x, mask, doc=None, global_state=None):
    if self.mode == "local":
        # Local SSD only with state resumption
        local_out = self._ssd_local_forward(x, global_state)
        return x + local_out  # residual
    else:
        # Full mode: global SSD + local SSD + SWA-aug + blend (current behavior)
        ...
```

For `forward_with_q`:
```python
def forward_with_q(self, q, k, v, mask):
    """Cross-attention for re-inject.
    q: [B, T, d] (from layer0_out)
    k: [B, T, d] (from round1_out)
    v: [B, T, d] (from round1_out)
    """
    B, T, _ = q.shape
    q_proj = self.local_wq(q).view(B, T, self.q_heads, self.d_head).transpose(1, 2)
    k_proj = self.local_wk(k).view(B, T, self.kv_heads, self.d_head).transpose(1, 2)
    v_proj = self.local_wv(v).view(B, T, self.kv_heads, self.d_head).transpose(1, 2)
    attn = F.scaled_dot_product_attention(q_proj, k_proj, v_proj, enable_gqa=True)
    attn = attn.transpose(1, 2).reshape(B, T, self.q_heads * self.d_head)
    return self.local_wo(attn)
```

**Result:** Layers 1-4 go from 3 SDPA passes → 1 SDPA pass.

---

### Step 2.5: Tie SSD projections across all blocks

**File:** `tinylab/model/composition_model.py`

After creating all blocks, create a single shared SSD and wire **both** layer 0's `ssd_global` and all blocks' `_local_ssd` projections to it:

```python
# After building blocks[0-5] in __init__:
from .ssd import SSD

# Create single shared SSD instance
self.global_ssd = SSD(
    d_model=c.d_model,
    n_heads=c.q_heads,
    d_head=c.d_head,
    n_state=c.q_heads * c.d_head // 2,
    chunk_size=c.logo_global_chunk_size or c.logo_local_chunk_size or c.d_model // 4,
    dt_min=c.dt_min,
    dt_max=c.dt_max,
    c=c,
    mode="parallel",
)

# Tie layer 0's ssd_global projections to the shared SSD
# (layer 0 runs ssd_global, layers 1-4 run _local_ssd — both must share weights)
self.blocks[0].mixer.ssd_global.in_proj = self.global_ssd.in_proj
self.blocks[0].mixer.ssd_global.out_proj = self.global_ssd.out_proj
self.blocks[0].mixer.ssd_global.readout_proj = self.global_ssd.readout_proj

# Tie all blocks' _local_ssd projections to the shared SSD
for block in self.blocks:
    block.mixer._local_ssd.in_proj = self.global_ssd.in_proj
    block.mixer._local_ssd.out_proj = self.global_ssd.out_proj
    block.mixer._local_ssd.readout_proj = self.global_ssd.readout_proj
```

**Verify:**
- `blocks[0].mixer.ssd_global.in_proj is blocks[1].mixer._local_ssd.in_proj` → `True`
- `blocks[0].mixer._local_ssd.in_proj is blocks[1].mixer._local_ssd.in_proj` → `True`
- All 6 blocks share the same `in_proj`/`out_proj`/`readout_proj` weights

---

### Step 3: Refactor CompositionModel.body()

**File:** `tinylab/model/composition_model.py`

Changes needed:

**A. Set LoGoAttention mode on blocks:**
```python
# In block creation loop:
block = Block(c, k, ..., logo=logo, logo_local_mode=logo_local_mode,
              # NEW: pass mode to LoGoAttention
              logo_mode="full" if layer_idx == 0 else "local")
```

**B. Rewrite body() flow:**
```python
def body(self, idx, mask, use_checkpointing=False):
    doc = doc_ids(idx) if DOC_ISOLATION else None
    x = self._emb[idx]  # [B, T, d_model]
    
    # 1. Layer 0: global SSD (A) + SWA (B) → blend → cached
    #    The Block with logo_mode="full" handles this internally.
    layer0_out = self.layer0(x, mask, doc)
    if isinstance(layer0_out, tuple):
        layer0_out = layer0_out[0]
    
    # Extract global SSD state from the layer0 block
    # The LoGoAttention's ssd_global.states holds the state
    global_ssd_state = self.layer0.mixer.ssd_global.states[:, -1] if \
        hasattr(self.layer0.mixer, 'ssd_global') and \
        getattr(self.layer0.mixer.ssd_global, 'states', None) is not None else None
    
    # Pass layer0's output into the looped rounds
    x = layer0_out
    B, T = x.shape[:2]
    
    # 2. Looped rounds over layers 1..N-1
    prev_round_x = None
    for round_i in range(self.n_rounds):
        for block in self.looped_blocks:
            block_out = block(x, mask, doc)  # mode="local" → 1 SDPA pass
            if isinstance(block_out, tuple):
                block_out = block_out[0]
            x = x * self.alpha + block_out
            x = x / (x.pow(2).mean(-1, keepdim=True) + 1e-6).sqrt()
        
        # 3. Re-inject: after round 1 (round_i == 1), before round 2
        if self.re_inject and round_i == 1:
            x = self._reinject(x, anchor=layer0_out)
        
        prev_round_x = x.clone()
    
    return self.nf(x)
```

**C. Replace re-inject with Attention Injection (FLT approach):**
```python
# Remove: reinject_wq, reinject_wk, reinject_wv, reinject_wo, reinject_gate
# Add: _reinject method using existing mixer attention

def _reinject(self, current_x, anchor):
    """Attention Injection: Q from anchor, K/V from current round.
    
    anchor: layer0_out [B, T, d] — full sequence as queries
    current_x: round1_out [B, T, d] — provides K and V
    """
    # Use the first looped block's mixer (they share architecture)
    mixer = self.looped_blocks[0].mixer
    
    # Cross-attention: Q=anchor, K=current_x, V=current_x
    reinjected = mixer.forward_with_q(anchor, current_x, current_x, None)
    
    # Blend with gate (gate=0 means no injection, gate=1 means full)
    # Start with gate=0.5 (neutral)
    gate = torch.sigmoid(torch.tensor(0.5))  # or make learnable
    return current_x + gate * reinjected
```

**D. Remove old re-inject code (lines 208-217, 346-367):**
Delete the 4 Linear layers and the inline cross-attention.

---

### Step 4: Update parameter count

**File:** `tinylab/model/composition_model.py`

**stored_params()** — remove the re-inject boundary term:
```python
# OLD (line 754):
boundary = 4 * self.c.d_model ** 2 + 1 if self.re_inject else 0

# NEW: zero new params for re-inject (uses existing mixer)
boundary = 0
```

---

### Step 5: Benchmark and verify

Run `bench_composition_cpu.py` with 16K seq to verify:
- Expected: 1 SDPA pass/block × 4 looped blocks = 4 SDPA passes total (down from 15)
- Expected throughput: 10-15K tok/s (3-4x improvement from removing 2/3 of SDPA passes)
- Verify gradient flow: all parameters alive (check with gradient tracer)

---

## Files to Modify

| File | Change |
|------|--------|
| `tinylab/model/logo_attention.py` | Add `mode` param, simplify to local SSD for `mode="local"`, add `forward_with_q` |
| `tinylab/model/composition_model.py` | Create shared SSD, tie all blocks' projections to it, set block modes, rewrite body(), remove re-inject Linear layers, add `_reinject`, fix `stored_params()` |
| `scripts/bench_composition_cpu.py` | Update to handle new architecture |

## Files to Keep Unchanged
| `tinylab/model/ssd.py` — Mamba-3 chunkwise algorithm (MIMO R=2, trapezoidal, BC norm enabled)
- `tinylab/model/swa.py` — unchanged
- `tinylab/model/fused_glu_mlp.py` — unchanged
- `tinylab/model/loop_block.py` — unused, leave as-is (dead code)
- `tinylab/model/core.py` — Block creation passes new `logo_mode` param

## Risks & Mitigations

1. **Gradient flow through shared GlobalSSD:** Removing global SSD from per-block could break gradient paths. Mitigation: keep global SSD output in the computation graph (don't detach).
2. **State shape mismatch:** Global SSD final state shape must match local SSD expected initial state. Mitigation: verify shapes match (both [B, nc, n_heads, n_state, d_head]).
3. **Re-inject gradient death:** Using full sequence as Q (T tokens) vs nh*2 tokens. Mitigation: ensure softmax has multiple terms (T >> 1 at 16K seq).
4. **LoGoAttention mode="local" simplification:** Must still pass global_state for state resumption. Mitigation: verify `_ssd_local_forward` correctly seeds state.
5. **DeepLoop scaling**: Keep p=0.15. If gradient flow degrades after refactor, try p=0.375 as fallback.
6. **Mamba-3 already enabled**: MIMO R=2, trapezoidal, BC norm are all on. No changes to `ssd.py` needed.
7. **State resumption is the only mechanism needed for layers 1-4**: SWA-aug is redundant when local SSD already has global state via MARCH-style resumption.
8. **Tied projections across blocks**: All blocks share the same `in_proj`/`out_proj`/`readout_proj`. This is a design choice — it reduces params and compute but forces all layers to learn the same transformation. Mitigation: the SSD chunk_size differs between layer 0 (global) and layers 1-4 (local), so the same weights process data at different granularities.

## Order of Operations

1. Step 1: Verify SSD class is ready for sharing
2. Step 2: Refactor LoGoAttention to accept mode + add forward_with_q
3. Step 2.5: Tie SSD projections across all blocks (composition_model.py)
4. Step 3: Rewrite CompositionModel.body() + replace re-inject
5. Step 4: Update parameter count
6. Step 5: Benchmark and verify

Each step should be tested with `uv run python -c "from tinylab.model.composition_model import CompositionModel; ..."` before proceeding.
