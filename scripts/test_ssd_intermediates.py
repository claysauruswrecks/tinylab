"""Debug SSD forward: compare inter-chunk computation."""
import os
os.environ["OMP_NUM_THREADS"] = "4"
os.environ["MKL_NUM_THREADS"] = "4"
os.environ["OPENBLAS_NUM_THREADS"] = "4"

import torch
import torch.nn.functional as F
from tinylab.config import ModelConfig
from tinylab.model.ssd import SSD, segsum
from tinylab.model.ssd_recompute import SSDRecompute

c = ModelConfig(
    d_model=256, n_layers=5, n_rounds=2, d_head=64, kv_heads=1, q_heads=2,
    d_ff=128, window=128, rms_eps=1e-6, rope_base=262144, vocab_size=256,
    logo=True, logo_local_mode="ssd", logo_local_window=None,
    logo_local_chunk_size=128, logo_global_window=None, logo_global_chunk_size=128,
    mamba3_mimo_rank=2, mamba3_trapezoidal=True, mamba3_bc_norm=True,
    act="relu2",
)

torch.manual_seed(42)
ssd_orig = SSD(d_model=256, n_heads=2, d_head=64, n_state=32, chunk_size=128, c=c).cpu()
ssd_orig.eval()

torch.manual_seed(42)
ssd_new = SSDRecompute(d_model=256, n_heads=2, d_head=64, n_state=32, chunk_size=128, c=c).cpu()
ssd_new.eval()
ssd_new.load_state_dict(ssd_orig.state_dict(), strict=False)

torch.manual_seed(123)
x = torch.randn(2, 256, 256)

# Setup (same for both)
B, T, _ = x.shape
C = 128
nc = (T + C - 1) // C
pad = nc * C - T
if pad > 0:
    x_pad = F.pad(x, (0, 0, 0, pad))
else:
    x_pad = x

n_heads = 2; d_head = 64; n_state = 32
q_dim = n_heads * d_head; kv_dim = n_heads * d_head
mimo_B_size = n_heads * n_state * 2

proj = ssd_orig.in_proj(x_pad)
q = proj[..., :q_dim]; k = proj[..., q_dim:q_dim+kv_dim]
v = proj[..., q_dim+kv_dim:q_dim+kv_dim+kv_dim]
dt = proj[..., q_dim+kv_dim+kv_dim:q_dim+kv_dim+kv_dim+n_heads]
B_mat = proj[..., q_dim+kv_dim+kv_dim+n_heads:q_dim+kv_dim+kv_dim+n_heads+mimo_B_size]
C_mat = proj[..., q_dim+kv_dim+kv_dim+n_heads+mimo_B_size:]

sh = (B, nc, C, n_heads, d_head)
q_c = q.view(sh).permute(0, 1, 3, 2, 4)
k_c = k.view(sh).permute(0, 1, 3, 2, 4)
v_c = v.view(sh).permute(0, 1, 3, 2, 4)
dt_c = dt.view(B, nc, C, n_heads).permute(0, 1, 3, 2)
B_c = B_mat.view(B, nc, C, n_heads, 64).permute(0, 1, 3, 2, 4)
C_c = C_mat.view(B, nc, C, n_heads, 32).permute(0, 1, 3, 2, 4)

dt_c = dt_c.clamp(min=0.001, max=0.1)
A = torch.exp(-dt_c)
log_A = torch.log(A + 1e-8)
log_A_cum = log_A.cumsum(dim=-1)

# RoPE
rope_base = 262144.0
half = d_head // 2
pos = torch.arange(C, dtype=torch.float32)
inv = rope_base ** (-torch.arange(half, dtype=torch.float32) / half)
ang = pos[:, None] * inv[None, :]
cos = ang.cos().to(q_c.dtype)[None, None, None, :, :]
sin = ang.sin().to(q_c.dtype)[None, None, None, :, :]
q_c = torch.cat([q_c[..., :half]*cos - q_c[..., half:]*sin, q_c[..., :half]*sin + q_c[..., half:]*cos], dim=-1)
k_c = torch.cat([k_c[..., :half]*cos - k_c[..., half:]*sin, k_c[..., :half]*sin + k_c[..., half:]*cos], dim=-1)

# Attention (identical for both)
attn_logits = torch.matmul(q_c, k_c.transpose(-1, -2)) / (d_head ** 0.5)
causal_mask = torch.tril(torch.ones(C, C, dtype=torch.bool))
attn_logits = attn_logits.masked_fill(~causal_mask[None, None, None, :, :], float('-inf'))
attn_logits = attn_logits.clone()
attn_w = torch.softmax(attn_logits, dim=-1)
intra_out = torch.matmul(attn_w, v_c)

# States (identical for both)
decay_per_pos = torch.exp(log_A_cum[..., -1:] - log_A_cum)
weighted_B = B_c * decay_per_pos.unsqueeze(-1)
Bh = weighted_B.reshape(B * nc * n_heads, C, 64)
B_exp_T = ssd_orig.mimo_B_expand.transpose(-1, -2).unsqueeze(0).expand(B*nc, -1, -1, -1).reshape(B*nc*n_heads, 64, 32)
B_proj = torch.bmm(Bh, B_exp_T)
weighted_B = B_proj.reshape(B, nc, n_heads, C, 32)

wb_flat = weighted_B.permute(0, 1, 2, 4, 3).reshape(B * nc * n_heads, n_state, C)
vc_flat = v_c.permute(0, 1, 2, 4, 3).reshape(B * nc * n_heads, d_head, C)
states = torch.bmm(wb_flat, vc_flat.transpose(-1, -2))
states = states.reshape(B, nc, n_heads, n_state, d_head)

# Trapezoidal
gamma = 0.5 * dt_c
gw_flat = (weighted_B * gamma.unsqueeze(-1)).permute(0, 1, 2, 4, 3).reshape(B * nc * n_heads, n_state, C)
gamma_states = torch.bmm(gw_flat, vc_flat.transpose(-1, -2))
gamma_states = gamma_states.reshape(B, nc, n_heads, n_state, d_head)
states = states + gamma_states

print(f"states shape: {states.shape}")
print(f"states range: [{states.min():.4f}, {states.max():.4f}]")

# Inter-chunk (original)
log_A_last = log_A_cum.transpose(1, 2)[..., -1]
log_A_last_padded = F.pad(log_A_last, (1, 0))
decay_chunk_log = segsum(log_A_last_padded)
decay_chunk = torch.exp(decay_chunk_log)

zero_state = torch.zeros(B, 1, n_heads, n_state, d_head, dtype=x.dtype)
states_padded = torch.cat([zero_state, states], dim=1)
states_flat = states_padded.permute(0, 2, 1, 3, 4).reshape(B * n_heads, nc + 1, n_state * d_head)
decay_flat = decay_chunk.reshape(B * n_heads, nc + 1, nc + 1)
new_states_flat = torch.bmm(decay_flat, states_flat)
new_states = new_states_flat.reshape(B, n_heads, nc + 1, n_state, d_head)
states_out = new_states[:, :, :-1].contiguous()
states_out_ordered = states_out.permute(0, 2, 1, 3, 4)

# Left factors
state_decay_out = torch.exp(log_A_cum)
weighted_C = C_c * state_decay_out.unsqueeze(-1)
weighted_C_flat = weighted_C.permute(0, 1, 3, 2, 4).reshape(B * nc * n_heads, C, n_state)
states_out_flat = states_out_ordered.reshape(B * nc * n_heads, n_state, d_head)
inter_out_flat = torch.bmm(weighted_C_flat, states_out_flat)
inter_out = inter_out_flat.reshape(B, nc, n_heads, C, d_head)

# Combine
out_combined = intra_out + inter_out
out_combined = out_combined.permute(0, 1, 3, 2, 4).reshape(B, nc * C, n_heads * d_head)
out_combined = ssd_orig.out_proj(out_combined[:, :T])

# Compare with SSDRecompute
with torch.no_grad():
    out_new = ssd_new(x)

diff = (out_combined - out_new).abs().max().item()
print(f"\nCombined vs SSDRecompute diff: {diff:.8f}")
print(f"  Combined: [{out_combined.min():.4f}, {out_combined.max():.4f}]")
print(f"  SSDRecompute: [{out_new.min():.4f}, {out_new.max():.4f}]")

# Check if the issue is in states_out computation
# The original SSD uses states_out.permute(0, 1, 3, 4, 2) for states_out_flat
# My code uses states_out_ordered.reshape where states_out_ordered = states_out.permute(0, 2, 1, 3, 4)
# Let me check if these produce the same result

# Original approach (from _chunkwise_cross_forward line 170):
# states_out_flat = states_out.permute(0, 1, 3, 4, 2).reshape(B * nc * n_heads, n_state, d_head)
# states_out is [B, h, nc, n_state, d_head]
# permute(0, 1, 3, 4, 2) = [B, h, n_state, d_head, nc]
# reshape(B * nc * n_heads, n_state, d_head) = [B*nc*h, n_state, d_head]

# My approach:
# states_out_ordered = states_out.permute(0, 2, 1, 3, 4) = [B, nc, h, n_state, d_head]
# states_out_ordered.reshape(B * nc * h, n_state, d_head) = [B*nc*h, n_state, d_head]

# These should produce different data layouts!
states_flat_orig = states_out.permute(0, 1, 3, 4, 2).reshape(B * nc * n_heads, n_state, d_head)
states_flat_new = states_out_ordered.reshape(B * nc * n_heads, n_state, d_head)

flat_diff = (states_flat_orig - states_flat_new).abs().max().item()
print(f"\nstates_out_flat diff (orig permute vs new permute): {flat_diff:.8f}")

# Check if the original approach is correct
# The original permutes to [B, h, n_state, d_head, nc] then reshapes to [B*nc*h, n_state, d_head]
# This means the first B*nc*h elements come from the first B*nc*h elements of the flattened tensor
# The flattened tensor of [B, h, n_state, d_head, nc] in row-major order is:
# [B*h*n_state*d_head*nc] elements
# First B*nc*h elements = first B*nc*h elements

# My approach permutes to [B, nc, h, n_state, d_head] then reshapes to [B*nc*h, n_state, d_head]
# This means the first B*nc*h elements come from [B, nc, h, n_state, d_head] flattened
# Flattened: [B*nc*h*n_state*d_head] elements
# First B*nc*h = B*nc*h

# The key difference: in the original, the data is [B, h, n_state, d_head, nc]
# and we take the first B*nc*h elements. This is NOT a valid reshape because
# B*h*n_state*d_head*nc != B*nc*h*n_state*d_head... wait they ARE equal.
# B*h*n_state*d_head*nc = B*nc*h*n_state*d_head. Yes.

# But the element ordering is different. Let me verify:
# Original: tensor[i, j, k, l, m] where i=B, j=h, k=n_state, l=d_head, m=nc
# Flattened index = i*h*n_state*d_head*nc + j*n_state*d_head*nc + k*d_head*nc + l*nc + m
# First B*nc*h elements = indices 0 to B*nc*h-1
# For index p < B*nc*h: i = p // (h*n_state*d_head*nc), ... this gets complicated

# Let me just check if the original SSD's approach produces correct results
# by comparing the full forward pass

# Actually, the simplest check: does the original SSD's _chunkwise_forward
# produce the same result as my manual computation?
with torch.no_grad():
    out_orig_direct = ssd_orig(x)
diff_orig = (out_combined - out_orig_direct).abs().max().item()
print(f"\nManual combined vs original SSD diff: {diff_orig:.8f}")
