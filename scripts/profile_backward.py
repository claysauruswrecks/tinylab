"""Profile the backward pass in detail.

Breaks down backward into per-layer and per-component timing:
  - Per Block: forward+backward for each of the 3 looped blocks
  - Per mixer: SWA local, SSD global, GLU MLP
  - Gate computation, ContextNorm, residual connections

Usage:
    python scripts/profile_backward.py
"""

import os
os.environ["OMP_NUM_THREADS"] = "12"
os.environ["MKL_NUM_THREADS"] = "12"
os.environ["OPENBLAS_NUM_THREADS"] = "12"

import time
import torch
from tinylab.config import Config
from tinylab.train.models import build_model


def make_model():
    """Build and compile the model."""
    config = Config()
    object.__setattr__(config.model, "type", "composition")
    object.__setattr__(config.model, "d_model", 256)
    object.__setattr__(config.model, "n_layers", 3)
    object.__setattr__(config.model, "window", 128)
    object.__setattr__(config.model, "d_head", 64)
    object.__setattr__(config.model, "q_heads", 2)
    object.__setattr__(config.model, "kv_heads", 1)
    object.__setattr__(config.model, "d_ff", 256)
    object.__setattr__(config.model, "act", "relu2")
    object.__setattr__(config.model, "vocab_size", 256)
    object.__setattr__(config.model, "rms_eps", 1e-6)
    object.__setattr__(config.model, "logo", True)
    object.__setattr__(config.model, "logo_local_mode", "ssd")
    object.__setattr__(config.model, "logo_window", 32)
    object.__setattr__(config.model, "chunk_size", 512)
    object.__setattr__(config.model, "n_rounds", 3)
    object.__setattr__(config.model, "n_experts", 3)
    object.__setattr__(config.model, "rope_base", 262144.0)
    object.__setattr__(config.model, "logit_bias", "none")

    model = build_model(config, "composition", n_rounds=3, n_experts=3, logo=True, logo_local_mode="ssd")
    model = model.eval()
    model.enable_compile(mode="reduce-overhead")

    # Warmup
    x = torch.randint(0, 256, (4, 16384))
    t = torch.randint(0, 256, (4, 16384))
    loss = model.compiled_loss(x, t, None)
    loss.backward()
    del loss, x, t
    return model


def pad_seq(seq_len, window):
    """Pad seq_len to multiple of window."""
    return seq_len + (window - (seq_len % window)) % window


def profile_per_block(model, batch_size, seq_len):
    """Profile backward pass per Block layer."""
    T = pad_seq(seq_len, model.c.window)
    device = next(model.parameters()).device

    # Forward through body with hooks on each block
    timings = {}
    x = torch.randint(0, 256, (batch_size, T), device=device)
    t = torch.randint(0, 256, (batch_size, T), device=device)

    # Hook to capture per-block timing
    block_times = {}

    def make_hook(name):
        def hook(module, inp, out):
            pass  # just needs to fire
        return hook

    # Use forward hooks to time the forward pass of each block
    # For backward, we time the backward call on the compiled loss

    # Profile forward
    t0 = time.time()
    h = model.body(x, None)
    t_fwd = time.time() - t0

    # Profile backward
    t0 = time.time()
    h.requires_grad_(True)
    logits = model.tied_logits(h[:, -1, :])
    loss = torch.nn.functional.cross_entropy(logits, t[:, -1])
    loss.backward()
    t_bwd = time.time() - t0

    # Now profile per-component by timing each block individually
    # Use the uncompiled body for fine-grained timing
    print(f"\n=== Per-Block Forward+Backward (uncompiled) ===")
    print(f"Shape: batch={batch_size}, seq={T}")

    # Profile each block in sequence
    block_h = model._emb[x]  # embedding
    block_h.requires_grad_(True)

    # Layer 0 (anchor)
    t0 = time.time()
    layer0_out = model.layer0(block_h, None, None)
    if isinstance(layer0_out, tuple):
        layer0_out = layer0_out[0]
    t_layer0_fwd = time.time() - t0

    # Get token depths
    token_depth, scale = model.router.assign_with_stat(block_h)

    # Looped rounds
    round_times = {}
    for round_i in range(model.n_rounds):
        active = (token_depth > round_i).unsqueeze(-1)
        if not active.any():
            break

        round_fwd = 0
        round_bwd = 0
        block_outputs = []

        for block_idx, block in enumerate(model.looped_blocks):
            t0 = time.time()
            block_out = block(block_h, None, None)
            if isinstance(block_out, tuple):
                block_out = block_out[0]
            block_h_deep = block_h * model.alpha + scale.unsqueeze(-1) * block_out
            block_h_deep = block_h_deep / (block_h_deep.pow(2).mean(-1, keepdim=True) + 1e-6).sqrt()
            if model.re_inject:
                # Attention Injection (replaces alpha_reinject direct addition)
                q = model.reinject_proj(layer0_out)
                attn = (q @ block_h.transpose(-2, -1)) / (model.d_model ** 0.5)
                attn = torch.softmax(attn, dim=-1)
                injected = (attn @ block_h)
                gate = torch.sigmoid(model.reinject_gate)
                block_h_deep = block_h_deep + gate * injected
            t_block_fwd = time.time() - t0
            round_fwd += t_block_fwd

            block_outputs.append((block_idx, block_out.clone().detach()))

        round_times[f"round_{round_i}"] = round_fwd
        print(f"  Round {round_i} (active): {round_fwd*1000:.1f} ms")
        for block_idx, block_out in block_outputs:
            print(f"    Block {block_idx}: {t_block_fwd*1000:.1f} ms")

        block_h = block_h_deep

    # Final norm
    t0 = time.time()
    final = model.nf(block_h)
    t_final = time.time() - t0

    print(f"\n  Layer 0 (anchor) forward:  {t_layer0_fwd*1000:.1f} ms")
    print(f"  Final norm:                {t_final*1000:.1f} ms")

    # Now profile backward per component
    print(f"\n=== Backward Timing ===")
    print(f"  Full backward: {t_bwd*1000:.1f} ms")

    # Profile backward through each block individually
    # Reset and do backward through each block
    test_input = torch.randn(batch_size, T, 256, requires_grad=True)
    for name, block in [("layer0", model.layer0)] + [(f"block{i}", b) for i, b in enumerate(model.looped_blocks)]:
        test_input.grad = None
        t0 = time.time()
        out = block(test_input, None, None)
        if isinstance(out, tuple):
            out = out[0]
        out.sum().backward()
        t_block_bwd = time.time() - t0
        print(f"  {name:12s} backward: {t_block_bwd*1000:.1f} ms")

    # Profile mixer components within a block
    print(f"\n=== Mixer Component Breakdown (Block 0, uncompiled) ===")
    mixer = model.looped_blocks[0].mixer
    test_input2 = torch.randn(batch_size, T, 256, requires_grad=True)

    # Pre-norm
    t0 = time.time()
    h_norm = model.looped_blocks[0].n1(test_input2)
    t_prenorm = time.time() - t0
    print(f"  Pre-norm:           {t_prenorm*1000:.1f} ms")

    # SWA local branch
    t0 = time.time()
    local_out = mixer._swa_forward(test_input2, None, h_norm)
    t_swa = time.time() - t0
    print(f"  SWA local:          {t_swa*1000:.1f} ms")

    # SSD global branch
    t0 = time.time()
    global_out = mixer._ssd_forward(h_norm)
    t_ssd = time.time() - t0
    print(f"  SSD global:         {t_ssd*1000:.1f} ms")

    # ContextNorm
    t0 = time.time()
    B, T_len, _ = local_out.shape
    n_heads = mixer.q_heads
    d_head = mixer.d_head
    head_dim = n_heads * d_head
    if mixer.d_model == head_dim:
        ln = local_out.view(B, T_len, n_heads, d_head)
        lr = ln.pow(2).mean(-1, keepdim=True).add(mixer.ctx_norm_eps).rsqrt()
        ln = ln * lr * mixer.ctx_norm_local[None, None, :, None]
        gn = global_out.view(B, T_len, n_heads, d_head)
        gr = gn.pow(2).mean(-1, keepdim=True).add(mixer.ctx_norm_eps).rsqrt()
        gn = gn * gr * mixer.ctx_norm_global[None, None, :, None]
        local_out = ln.view(B, T_len, head_dim)
        global_out = gn.view(B, T_len, head_dim)
    t_ctx = time.time() - t0
    print(f"  ContextNorm:        {t_ctx*1000:.1f} ms")

    # Gate
    t0 = time.time()
    gate_val = torch.sigmoid(mixer.gate(h_norm))
    t_gate = time.time() - t0
    print(f"  Gate MLP:           {t_gate*1000:.1f} ms")

    # Blend
    t0 = time.time()
    blended = gate_val * local_out + (1.0 - gate_val) * global_out
    t_blend = time.time() - t0
    print(f"  Blend:              {t_blend*1000:.1f} ms")

    # Residual
    t0 = time.time()
    mixer_out = test_input2 + blended
    t_res = time.time() - t0
    print(f"  Residual:           {t_res*1000:.1f} ms")

    # MLP (GLU)
    t0 = time.time()
    h2 = model.looped_blocks[0].n2(mixer_out)
    t_mlp_prenorm = time.time() - t0
    print(f"  MLP pre-norm:       {t_mlp_prenorm*1000:.1f} ms")

    t0 = time.time()
    glu_out = model.looped_blocks[0].d(
        torch.nn.functional.silu(model.looped_blocks[0].g(h2)) * model.looped_blocks[0].u(h2)
    )
    t_mlp = time.time() - t0
    print(f"  GLU MLP:            {t_mlp*1000:.1f} ms")

    # Block total
    t_block_total = t_prenorm + t_swa + t_ssd + t_ctx + t_gate + t_blend + t_res + t_mlp_prenorm + t_mlp
    print(f"\n  Total Block 0 forward:  {t_block_total*1000:.1f} ms")

    # Backward through mixer
    test_input3 = torch.randn(batch_size, T, 256, requires_grad=True)
    t0 = time.time()
    mixer_out3 = mixer(test_input3, None, None)
    mixer_out3.sum().backward()
    t_mixer_bwd = time.time() - t0
    print(f"\n  Mixer backward:       {t_mixer_bwd*1000:.1f} ms")

    # Backward through MLP
    test_input4 = torch.randn(batch_size, T, 256, requires_grad=True)
    t0 = time.time()
    h2_4 = model.looped_blocks[0].n2(test_input4)
    mlp_out = model.looped_blocks[0].d(
        torch.nn.functional.silu(model.looped_blocks[0].g(h2_4)) * model.looped_blocks[0].u(h2_4)
    )
    mlp_out.sum().backward()
    t_mlp_bwd = time.time() - t0
    print(f"  MLP backward:         {t_mlp_bwd*1000:.1f} ms")

    # Backward through SWA
    test_input5 = torch.randn(batch_size, T, 256, requires_grad=True)
    h_norm5 = model.looped_blocks[0].n1(test_input5)
    t0 = time.time()
    swa_out = mixer._swa_forward(test_input5, None, h_norm5)
    swa_out.sum().backward()
    t_swa_bwd = time.time() - t0
    print(f"  SWA backward:         {t_swa_bwd*1000:.1f} ms")

    # Backward through SSD
    test_input6 = torch.randn(batch_size, T, 256, requires_grad=True)
    h_norm6 = model.looped_blocks[0].n1(test_input6)
    t0 = time.time()
    ssd_out = mixer._ssd_forward(h_norm6)
    ssd_out.sum().backward()
    t_ssd_bwd = time.time() - t0
    print(f"  SSD backward:         {t_ssd_bwd*1000:.1f} ms")

    return {
        "layer0_fwd": t_layer0_fwd,
        "block_fwd": round_times,
        "final_norm": t_final,
        "full_fwd": t_fwd,
        "full_bwd": t_bwd,
    }


def profile_ssd_internal(model, batch_size, seq_len):
    """Profile SSD internal operations in detail."""
    mixer = model.looped_blocks[0].mixer
    ssd = mixer.ssd_global
    T = pad_seq(seq_len, model.c.window)
    device = next(model.parameters()).device

    print(f"\n=== SSD Internal Breakdown ===")
    print(f"Shape: batch={batch_size}, seq={T}, chunk_size={ssd.chunk_size}")
    print(f"SSD params: in_proj({ssd.in_proj.weight.shape}), out_proj({ssd.out_proj.weight.shape})")

    h = torch.randn(batch_size, T, 256, device=device, requires_grad=True)

    # in_proj: [B, T, d] -> [B, T, in_dim]
    t0 = time.time()
    proj = ssd.in_proj(h)
    t_in = time.time() - t0
    print(f"  in_proj:       {t_in*1000:.1f} ms")

    # Split projections
    n_heads = ssd.n_heads
    d_head = ssd.d_head
    n_state = ssd.n_state
    n_state_total = n_heads * n_state
    q_dim = n_heads * d_head
    kv_dim = n_heads * d_head
    in_dim = q_dim + kv_dim + kv_dim + n_heads + 2 * n_state_total

    q = proj[..., :q_dim]
    k = proj[..., q_dim:q_dim + kv_dim]
    v = proj[..., q_dim + kv_dim:q_dim + kv_dim + kv_dim]
    dt = proj[..., q_dim + kv_dim + kv_dim:q_dim + kv_dim + kv_dim + n_heads]
    B_mat = proj[..., q_dim + kv_dim + kv_dim + n_heads:q_dim + kv_dim + kv_dim + n_heads + n_state_total]
    C_mat = proj[..., q_dim + kv_dim + kv_dim + n_heads + n_state_total:]

    # Reshape to chunk layout
    nc = T // ssd.chunk_size
    sh = (batch_size, nc, ssd.chunk_size, n_heads, d_head)
    q_c = q.view(sh).permute(0, 1, 3, 2, 4)
    k_c = k.view(sh).permute(0, 1, 3, 2, 4)
    v_c = v.view(sh).permute(0, 1, 3, 2, 4)
    dt_c = dt.view(batch_size, nc, ssd.chunk_size, n_heads).permute(0, 1, 3, 2)
    B_c = B_mat.view(batch_size, nc, ssd.chunk_size, n_heads, n_state).permute(0, 1, 3, 2, 4)
    C_c = C_mat.view(batch_size, nc, ssd.chunk_size, n_heads, n_state).permute(0, 1, 3, 2, 4)

    # dt clamp + exp -> A
    t0 = time.time()
    dt_clamped = dt_c.clamp(min=ssd.dt_min, max=ssd.dt_max)
    A = torch.exp(-dt_clamped)
    t_dt = time.time() - t0
    print(f"  dt clamp+exp:  {t_dt*1000:.1f} ms")

    # log_A cumsum
    t0 = time.time()
    log_A = torch.log(A + 1e-8)
    log_A_cum = log_A.cumsum(dim=-1)
    t_logA = time.time() - t0
    print(f"  log_A cumsum:  {t_logA*1000:.1f} ms")

    # RoPE on q, k
    t0 = time.time()
    rope_base = 10000.0
    if ssd._c is not None:
        rope_base = getattr(ssd._c, "rope_base", 10000.0)
    from tinylab.model.rope import rope as rope_fn
    q_c_rope = rope_fn(q_c, torch.arange(ssd.chunk_size, device=device), rope_base)
    k_c_rope = rope_fn(k_c, torch.arange(ssd.chunk_size, device=device), rope_base)
    t_rope = time.time() - t0
    print(f"  RoPE:          {t_rope*1000:.1f} ms")

    # Intra-chunk attention: QK^T + softmax @ V
    t0 = time.time()
    attn_logits = torch.matmul(q_c_rope, k_c_rope.transpose(-1, -2)) / (d_head ** 0.5)
    causal_mask = torch.tril(torch.ones(ssd.chunk_size, ssd.chunk_size, device=device, dtype=torch.bool))
    attn_logits = attn_logits.masked_fill(~causal_mask[None, None, None, :, :], float('-inf'))
    attn_w = torch.softmax(attn_logits, dim=-1)
    intra_out = torch.matmul(attn_w, v_c)
    t_intra = time.time() - t0
    print(f"  Intra-chunk:   {t_intra*1000:.1f} ms")

    # Right factors: states = einsum(B_c * decay, v_c)
    t0 = time.time()
    decay_per_pos = torch.exp(log_A_cum[..., -1:] - log_A_cum)
    weighted_B = B_c * decay_per_pos.unsqueeze(-1)
    states = torch.einsum('bnhcs,bnhcd->bnhsd', weighted_B, v_c)
    t_right = time.time() - t0
    print(f"  Right factors: {t_right*1000:.1f} ms")

    # Center factors: scalar SSM scan across chunks
    t0 = time.time()
    log_A_last = log_A_cum[..., -1]
    G = log_A_last.cumsum(dim=1)
    G_prev = torch.cat([torch.zeros(batch_size, 1, n_heads, device=device), G[:, :-1]], dim=1)
    W_cross = torch.exp(G - G_prev)
    S_state = torch.zeros(batch_size, n_heads, n_state, d_head, device=device)
    for c_idx in range(nc):
        if c_idx > 0:
            w = W_cross[:, c_idx - 1:c_idx, :].squeeze(1)
            S_state = w[:, :, None, None] * S_state
        S_state = S_state + states[:, c_idx]
    t_center = time.time() - t0
    print(f"  Center scan:   {t_center*1000:.1f} ms ({nc} chunks)")

    # Left factors: state -> output
    t0 = time.time()
    state_decay_out = torch.exp(log_A_cum)
    S_expanded = S_state.unsqueeze(1).expand(batch_size, nc, n_heads, n_state, d_head)
    weighted_C = C_c * state_decay_out.unsqueeze(-1)
    inter_out = torch.einsum('bnhcs,bnhsd->bnhcd', weighted_C, S_expanded)
    t_left = time.time() - t0
    print(f"  Left factors:  {t_left*1000:.1f} ms")

    # Combine + out_proj
    t0 = time.time()
    out = intra_out + inter_out
    out = out.permute(0, 1, 3, 2, 4).reshape(batch_size, nc * ssd.chunk_size, n_heads * d_head)
    head_dim_total = n_heads * d_head
    if head_dim_total != ssd.d_model:
        out = ssd._out_mixer(out[:, :T])
    else:
        out = ssd.out_proj(out[:, :T])
    t_combine = time.time() - t0
    print(f"  Combine+proj:  {t_combine*1000:.1f} ms")

    total_fwd = t_in + t_dt + t_logA + t_rope + t_intra + t_right + t_center + t_left + t_combine
    print(f"\n  Total SSD forward: {total_fwd*1000:.1f} ms")


def main():
    print("=" * 70)
    print("Backward Pass Profiler")
    print("=" * 70)

    for batch_size, seq_len in [(4, 16384), (1, 131072)]:
        print(f"\n{'=' * 70}")
        print(f"Shape: batch={batch_size}, seq_len={seq_len:,}")
        print(f"{'=' * 70}")

        model = make_model()

        profile_per_block(model, batch_size, seq_len)
        profile_ssd_internal(model, batch_size, seq_len)

        del model

    print("\n" + "=" * 70)
    print("BACKWARD PROFILING COMPLETE")
    print("=" * 70)


if __name__ == "__main__":
    main()
