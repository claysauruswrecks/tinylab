# CompositionModel Router Fix — Two Plans

## Background

The MoR paper (Bae et al., NeurIPS 2025) assigns each token a recursion depth
via a router. Tokens with depth <= current round should **skip** the block in
later rounds. Our current implementation replaces frozen tokens' output with `x`
(the block input), which is wrong:

- **Wrong**: `block_out = torch.where(active, block_out, x)` — frozen tokens
  still go through attention+MLP, but their output is overwritten. This wastes
  FLOPs and corrupts gradients because the block computed a valid output that
  gets discarded.
- **MoR paper**: All tokens traverse round 1 (to get KV pairs). In rounds 2+,
  frozen tokens **skip the block entirely** — no computation. The paper caches
  KV pairs from round 1 and reuses them for attention in later rounds.

## Current Architecture

```
x -> embedding -> layer0 (anchor, noope/swa) -> [n_rounds of: router + scale + looped_blocks + re-inject] -> norm -> logits
```

- Layer 0 is the anchor (never looped), processed once.
- Layers 1..N-1 are looped blocks (swa/lin pattern), processed n_rounds times.
- MoR router: single `nn.Linear(d_model, n_heads)` head, fused `assign_and_scale()`
  computes both discrete depth and continuous scale in one forward pass.
- DeepLoop: alpha = sqrt(2N) skip scaling, beta = 1/sqrt(8N) re-injection from
  layer 0 anchor.

---

## Plan 1: Quick Fix — Correct Frozen Token Handling (No SWA Changes)

**Goal**: Stop replacing frozen tokens with `x`. Let them pass through blocks
naturally. Accept the compute cost for now.

**Why this works**: When a frozen token goes through the block, the attention
computes normally (all tokens are present). The output is valid. We just don't
overwrite it with `x`. The token's hidden state evolves through all rounds,
which matches the MoR paper's intent: all tokens get at least one block pass
(routing is per-token, not per-round).

**Trade-off**: Compute cost is unchanged (all tokens go through all blocks in all
rounds). But correctness is restored — no discarded gradients, no stale state.

### Changes

**File**: `tinylab/model/composition_model.py`

1. Remove the `torch.where(active, block_out, x)` gate on line 197.
2. Keep the early break (when all tokens are frozen) — this is still correct.
3. Keep the active mask for the `assign_and_scale` call — depth is still assigned
   once per forward pass.

**Before** (lines 188-206):
```python
for block in self.looped_blocks:
    block_out = block(x, mask, doc)
    # MoR gating: frozen tokens carry forward unchanged
    block_out = torch.where(active, block_out, x)
    # DeepLoop residual: x = RMSNorm(alpha * x + scale * block_out)
    x = x * self.alpha + scale.unsqueeze(-1) * block_out
    x = x / (x.pow(2).mean(-1, keepdim=True) + 1e-6).sqrt()  # RMSNorm
    if self.re_inject:
        h_norm = x / (x.pow(2).mean(-1, keepdim=True) + 1e-6).sqrt()
        x = h_norm + self.beta * e
```

**After**:
```python
for block in self.looped_blocks:
    block_out = block(x, mask, doc)
    # DeepLoop residual: x = RMSNorm(alpha * x + scale * block_out)
    x = x * self.alpha + scale.unsqueeze(-1) * block_out
    x = x / (x.pow(2).mean(-1, keepdim=True) + 1e-6).sqrt()  # RMSNorm
    if self.re_inject:
        h_norm = x / (x.pow(2).mean(-1, keepdim=True) + 1e-6).sqrt()
        x = h_norm + self.beta * e
```

**Note**: The `active` mask is still computed (line 182) and used for the early
break (line 185). It is no longer used to gate block output.

### Verification

- Run `composition_ablation_bench.py` at seq=16384, d=512.
- Compare loss values against current implementation (should be similar since
  frozen tokens still get computed, just not overwritten).
- Check that gradients flow normally (no NaN in training).

### Expected Impact

- **Correctness**: Restored. No more discarded gradients.
- **Throughput**: No change (same compute as before).
- **Loss**: Should be similar or slightly better (tokens evolve naturally through
  all rounds instead of being overwritten).

---

## Plan 2: Full SWA + KV Caching Implementation

**Goal**: Implement proper MoR-style KV caching where frozen tokens skip the block
entirely in rounds 2+, with KV pairs from round 1 reused for attention.

**Why this is hard**: The current SWA implementation (`swa.py`) uses a chunked
layout where each chunk of size `window` attends to itself and its predecessor.
KV caching would require:
1. Storing KV pairs per recursion depth (not per layer).
2. Reusing round-1 KV pairs for all subsequent rounds.
3. Attending only with active tokens' queries against the full round-1 KV set.
4. Handling document isolation across the variable active token set.

### Architecture

```
Round 0 (anchor): layer0(x, mask, doc) -> layer0_out, cache KV0
Round 1:          block(x, mask, doc) -> block_out, cache KV1 (all tokens)
Round 2+:         block(x_active, mask_active, doc_active) -> block_out,
                  queries from active tokens, keys/values from KV1 (all tokens)
```

### Design Decisions

1. **KV cache storage**: Store KV pairs per round, not per block. Since all
   looped blocks share weights, we cache once per round and reuse across blocks.

2. **KV reuse**: The MoR paper caches KV pairs exclusively at the first recursion
   step and reuses them across all subsequent recursions. This means:
   - Round 1: All tokens compute KV pairs, cache them.
   - Round 2+: Only active tokens compute queries, but attend to the full KV set
     from round 1.

3. **Chunked SWA compatibility**: The SWA mask is built per-chunk. We need to
   handle the case where query length (active tokens) differs from KV length
   (all tokens). The chunking logic needs to account for this.

4. **Document isolation**: Document IDs are per-token. When we filter to active
   tokens, we need to maintain document boundaries correctly.

### Implementation Steps

#### Step 2a: KV Cache Structure

Create a new file `tinylab/model/kv_cache.py` (or add to `composition_model.py`).

```python
class RoundKVCache:
    """Stores KV pairs for one recursion round.
    
    Shape: [B, T, d_model] -> projected to [B, kvh, T, d_head]
    """
    def __init__(self, B: int, T: int, kvh: int, d_head: int, device: str):
        self.k = torch.zeros(B, kvh, T, d_head, device=device)
        self.v = torch.zeros(B, kvh, T, d_head, device=device)
        self.valid = torch.zeros(B, T, dtype=torch.bool, device=device)
    
    def store(self, k: torch.Tensor, v: torch.Tensor, mask: torch.Tensor):
        """Store KV pairs where mask is True.
        
        Args:
            k: [B, kvh, T, d_head]
            v: [B, kvh, T, d_head]
            mask: [B, T] boolean — which tokens to cache.
        """
        self.k.masked_scatter_(
            mask[:, None, None, None].expand_as(self.k), k
        )
        self.v.masked_scatter_(
            mask[:, None, None, None].expand_as(self.v), v
        )
        self.valid.logical_or_(mask)
    
    def get(self) -> tuple[torch.Tensor, torch.Tensor]:
        """Return cached KV pairs.
        
        Returns:
            k: [B, kvh, T, d_head]
            v: [B, kvh, T, d_head]
        """
        return self.k, self.v
```

#### Step 2b: SWA Modification

Modify `SlidingWindowAttention.forward()` to accept optional pre-computed KV.

The current SWA forward takes `x` and projects to Q, K, V internally. We need
to add an optional `kv_override` parameter:

```python
def forward(
    self,
    x: torch.Tensor,
    mask: torch.Tensor,
    doc: torch.Tensor | None = None,
    kv_override: tuple[torch.Tensor, torch.Tensor] | None = None,
) -> torch.Tensor:
```

When `kv_override` is provided:
- Use `x` only for Q projection (active tokens).
- Use `kv_override` for K and V (full sequence from round 1).
- Adjust the chunking logic to handle variable query length.

**Key challenge**: The SWA mask is `[W, 2*W]` per chunk. When queries come from
a subset of tokens (active only), we need to:
1. Rebuild the mask for the active token set.
2. Handle the case where active tokens are not contiguous within chunks.

#### Step 2c: CompositionModel.body() Changes

```python
def body(self, idx, mask, use_checkpointing=False):
    doc = doc_ids(idx) if DOC_ISOLATION else None
    x = self._emb[idx]
    
    # Layer 0: anchor
    layer0_out = self.layer0(x, mask, doc)
    e = layer0_out if self.re_inject else None
    
    # Router: assign depth once
    token_depth, scale = self.router.assign_and_scale(x)
    
    # KV cache for round 1 (all tokens)
    # We need to know the KV projection dimensions from the first block
    first_block = self.looped_blocks[0]
    # Extract kvh and d_head from the block's mixer
    kvh = first_block.mixer.c.kv_heads
    d_head = first_block.mixer.c.d_head
    B, T, _ = x.shape
    cache = RoundKVCache(B, T, kvh, d_head, x.device)
    
    for round_i in range(self.n_rounds):
        active = token_depth > round_i
        
        # Early break
        if not active.any():
            break
        
        for block_i, block in enumerate(self.looped_blocks):
            # Round 1: all tokens compute normally, cache KV
            # Round 2+: only active tokens compute, use cached KV
            
            if round_i == 0:
                # First round: all tokens
                block_out = block(x, mask, doc)
                # Cache KV pairs from this block
                # (need to extract KV from block — see below)
                cache.store(...)
            else:
                # Subsequent rounds: only active tokens
                # Filter x to active tokens
                x_active = x[:, active.squeeze(-1)]  # [B, T_active, d]
                mask_active = mask[:, active.squeeze(-1)]
                doc_active = doc[:, active.squeeze(-1)] if doc is not None else None
                
                # Use cached KV from round 1
                block_out_active = block(
                    x_active, mask_active, doc_active,
                    kv_override=cache.get()
                )
                
                # Scatter back to full sequence
                block_out = torch.zeros(B, T, self.c.d_model, device=x.device)
                block_out[:, active.squeeze(-1)] = block_out_active
            
            # DeepLoop residual
            x = x * self.alpha + scale.unsqueeze(-1) * block_out
            x = x / (x.pow(2).mean(-1, keepdim=True) + 1e-6).sqrt()
            
            if self.re_inject:
                h_norm = x / (x.pow(2).mean(-1, keepdim=True) + 1e-6).sqrt()
                x = h_norm + self.beta * e
    
    return self.nf(x)
```

#### Step 2d: KV Extraction from Block

The block's forward returns the full output. To extract KV pairs, we need to
either:
1. Add a `return_kv=True` parameter to `Block.forward()` that returns
   `(output, k, v)` alongside the normal output.
2. Hook into the SWA layer's internal projection to capture KV.

Option 1 is cleaner. We add an optional return to Block:

```python
def forward(
    self,
    x: torch.Tensor,
    mask: torch.Tensor,
    doc: torch.Tensor | None = None,
    aux: list | None = None,
    return_kv: bool = False,
) -> torch.Tensor | tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
```

When `return_kv=True` and kind=="swa", the SWA layer returns both output and
KV pairs.

### Verification

1. Run ablation benchmark — verify loss matches Plan 1 output.
2. Measure throughput — expect 2-5x speedup for high-round experiments (r3, r6).
3. Run full grid — verify training convergence matches baseline.

### Risks

- **SWA refactoring complexity**: The chunked layout makes variable-length queries
  non-trivial. Each chunk's mask needs rebuilding.
- **Gradient correctness**: Need to ensure gradients flow through the KV cache
  correctly. The cache should not break autograd.
- **Memory overhead**: Storing KV per round adds memory. For r6, we store 6 sets
  of KV pairs.
- **Document isolation**: Filtering to active tokens changes document boundaries.
  Need to rebuild doc isolation masks for the active set.

### Timeline

- Plan 1: 1 hour (simple patch + verify).
- Plan 2: 4-8 hours (SWA refactoring + testing + verification).

### Recommendation

Start with Plan 1 immediately to restore correctness. Run it for a few experiments
to verify loss convergence. Then iterate on Plan 2 in parallel as a separate
branch.
