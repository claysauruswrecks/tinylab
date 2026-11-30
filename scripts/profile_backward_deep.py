"""Deep function-level backward profiling with granular record_function labels.

Maps every Python function and internal SSD/LoGoAttention step to backward time.
Uses the uncompiled model so labels are visible in the profiler output.

Usage:
    python scripts/profile_backward_deep.py
"""

import os
os.environ["OMP_NUM_THREADS"] = "12"
os.environ["MKL_NUM_THREADS"] = "12"
os.environ["OPENBLAS_NUM_THREADS"] = "12"

import torch
import torch.profiler as profiler
from torch.profiler import record_function
from tinylab.config import Config
from tinylab.train.models import build_model


def make_model():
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
    return model


def profile_backward_deep(model, batch_size, seq_len, steps=1):
    """Profile backward with granular record_function labels."""
    T = seq_len
    device = next(model.parameters()).device

    # ---- Monkey-patch Block.forward ----
    original_block = model.blocks[0].__class__.forward
    def recorded_block(self, x, mask, doc=None, aux=None, nope_log_a=362.0):
        with record_function("Block.n1"):
            h = self.n1(x)
        with record_function("Block.mixer"):
            if self._logo:
                mx = self.mixer(h, mask, doc)
            else:
                mx = self.mixer(h, mask, doc)
            x = x + mx
        with record_function("Block.n2"):
            h2 = self.n2(x)
        with record_function("Block.mlp"):
            if self.mlp is not None:
                out = self.mlp(h2)
            else:
                out = self.d(F.silu(self.g(h2)) * self.u(h2))
        return out
    import torch.nn.functional as F
    for b in model.blocks:
        b.__class__.forward = recorded_block

    # ---- Monkey-patch LoGoAttention ----
    from tinylab.model.logo_attention import LoGoAttention
    original_attn = LoGoAttention.forward
    def recorded_attn(self, x, mask, doc=None):
        with record_function("LoGoAttention.local"):
            if self.logo_local_mode == "ssd":
                local_out = self._ssd_local_forward(x)
            else:
                local_out = self._swa_forward(x, mask, x)
        with record_function("LoGoAttention.global"):
            global_out = self._ssd_forward(x)
        with record_function("LoGoAttention.context_norm"):
            B, T, _ = local_out.shape
            if self.d_model == self.q_heads * self.d_head:
                local_normed = local_out.view(B, T, self.q_heads, self.d_head)
                global_normed = global_out.view(B, T, self.q_heads, self.d_head)
                local_rms = local_normed.pow(2).mean(-1, keepdim=True).add(self.ctx_norm_eps).rsqrt()
                local_normed = local_normed * local_rms * self.ctx_norm_local[None, None, :, None]
                global_rms = global_normed.pow(2).mean(-1, keepdim=True).add(self.ctx_norm_eps).rsqrt()
                global_normed = global_normed * global_rms * self.ctx_norm_global[None, None, :, None]
                local_out = local_normed.view(B, T, self.q_heads * self.d_head)
                global_out = global_normed.view(B, T, self.q_heads * self.d_head)
        with record_function("LoGoAttention.gate"):
            gate_val = torch.sigmoid(self.gate(x))
        with record_function("LoGoAttention.blend"):
            out = gate_val * local_out + (1.0 - gate_val) * global_out
        with record_function("LoGoAttention.residual"):
            return x + out

    # The caller (Block.forward) already passes pre-normalized input,
    # so LoGoAttention.forward receives x directly without normalization.
    LoGoAttention.forward = recorded_attn

    # ---- Monkey-patch LoGoAttention._ssd_forward ----
    original_ssd_fwd = LoGoAttention._ssd_forward
    def recorded_ssd_fwd(self, h):
        with record_function("LoGoAttention._ssd_forward"):
            return self.ssd_global(h)
    LoGoAttention._ssd_forward = recorded_ssd_fwd

    # ---- Monkey-patch SSD._chunkwise_forward with granular labels ----
    from tinylab.model.ssd import SSD
    original_ssd_chunkwise = SSD._chunkwise_forward

    def recorded_ssd_chunkwise(self, x):
        B, T, _ = x.shape
        with record_function("SSD.in_proj"):
            proj = self.in_proj(x)

        # Parse projections
        n_heads = self.n_heads
        d_head = self.d_head
        n_state = self.n_state
        n_state_total = n_heads * n_state
        q_dim = n_heads * d_head
        kv_dim = n_heads * d_head

        q = proj[..., :q_dim]
        k = proj[..., q_dim:q_dim + kv_dim]
        v = proj[..., q_dim + kv_dim:q_dim + kv_dim + kv_dim]
        dt = proj[..., q_dim + kv_dim + kv_dim:q_dim + kv_dim + kv_dim + n_heads]
        B_mat = proj[..., q_dim + kv_dim + kv_dim + n_heads:q_dim + kv_dim + kv_dim + n_heads + n_state_total]
        C_mat = proj[..., q_dim + kv_dim + kv_dim + n_heads + n_state_total:]

        C = self.chunk_size
        nc = (T + C - 1) // C
        pad = nc * C - T
        if pad > 0:
            x = torch.nn.functional.pad(x, (0, 0, 0, pad))
            T = nc * C

        sh = (B, nc, C, n_heads, d_head)
        q_c = q.view(sh).permute(0, 1, 3, 2, 4)
        k_c = k.view(sh).permute(0, 1, 3, 2, 4)
        v_c = v.view(sh).permute(0, 1, 3, 2, 4)
        dt_c = dt.view(B, nc, C, n_heads).permute(0, 1, 3, 2)
        B_c = B_mat.view(B, nc, C, n_heads, n_state).permute(0, 1, 3, 2, 4)
        C_c = C_mat.view(B, nc, C, n_heads, n_state).permute(0, 1, 3, 2, 4)

        with record_function("SSD.dt_clamp"):
            dt = dt_c.clamp(min=self.dt_min, max=self.dt_max)
            A = torch.exp(-dt)
            log_A = torch.log(A + 1e-8)
            log_A_cum = log_A.cumsum(dim=-1)

        dev = x.device
        rope_base = 10000.0
        from tinylab.model.rope import rope
        q_c_rope = rope(q_c, torch.arange(C, device=dev), rope_base)
        k_c_rope = rope(k_c, torch.arange(C, device=dev), rope_base)

        with record_function("SSD.intra_attn_logits"):
            attn_logits = torch.matmul(q_c_rope, k_c_rope.transpose(-1, -2)) / (d_head ** 0.5)
            causal_mask = torch.tril(torch.ones(C, C, device=dev, dtype=torch.bool))
            attn_logits = attn_logits.masked_fill(~causal_mask[None, None, None, :, :], float('-inf'))

        with record_function("SSD.intra_softmax"):
            attn_w = torch.softmax(attn_logits, dim=-1)

        with record_function("SSD.intra_output"):
            intra_out = torch.matmul(attn_w, v_c)

        with record_function("SSD.right_factors"):
            decay_per_pos = torch.exp(log_A_cum[..., -1:] - log_A_cum)
            weighted_B = B_c * decay_per_pos.unsqueeze(-1)
            states = torch.einsum('bnhcs,bnhcd->bnhsd', weighted_B, v_c)

        with record_function("SSD.center_factors"):
            log_A_last = log_A_cum[..., -1]
            G = log_A_last.cumsum(dim=1)
            G_prev = torch.cat([torch.zeros(B, 1, n_heads, device=dev), G[:, :-1]], dim=1)
            W_cross = torch.exp(G - G_prev)
            S_state = torch.zeros(B, n_heads, n_state, d_head, device=dev)
            for c_idx in range(nc):
                if c_idx > 0:
                    w = W_cross[:, c_idx - 1:c_idx, :].squeeze(1)
                    S_state = w[:, :, None, None] * S_state
                S_state = S_state + states[:, c_idx]

        with record_function("SSD.left_factors"):
            state_decay_out = torch.exp(log_A_cum)
            S_expanded = S_state.unsqueeze(1).expand(B, nc, n_heads, n_state, d_head)
            weighted_C = C_c * state_decay_out.unsqueeze(-1)
            inter_out = torch.einsum('bnhcs,bnhsd->bnhcd', weighted_C, S_expanded)

        with record_function("SSD.combine"):
            out = intra_out + inter_out
            out = out.permute(0, 1, 3, 2, 4).reshape(B, nc * C, n_heads * d_head)

        with record_function("SSD.out_proj"):
            head_dim_total = n_heads * d_head
            if head_dim_total != self.d_model:
                out = self._out_mixer(out[:, :T - pad])
            else:
                out = self.out_proj(out[:, :T - pad])

        return out

    SSD._chunkwise_forward = recorded_ssd_chunkwise

    # ---- Monkey-patch GLUMLP ----
    from tinylab.model.glu_mlp import GLUMLP
    original_glu = GLUMLP.forward
    def recorded_glu(self, x):
        with record_function("GLUMLP.up_proj"):
            up = self.up_proj(x)
        with record_function("GLUMLP.gate_proj"):
            gate = self.gate_proj(x)
        with record_function("GLUMLP.act"):
            activated = self.act(gate) * up
        with record_function("GLUMLP.down_proj"):
            return self.down_proj(activated)
    GLUMLP.forward = recorded_glu

    # ---- Monkey-patch CompositionModel.body ----
    original_body = model.__class__.body
    def recorded_body(self, x, kv_caches):
        with record_function("CompositionModel.body"):
            return original_body(self, x, kv_caches)
    model.__class__.body = recorded_body

    # ---- Monkey-patch CompositionModel.tied_logits ----
    original_logits = model.__class__.tied_logits
    def recorded_logits(self, h):
        with record_function("CompositionModel.tied_logits"):
            return original_logits(self, h)
    model.__class__.tied_logits = recorded_logits

    print(f"\n=== Deep record_function Profiling (uncompiled, {steps} step(s)) ===")
    print(f"Shape: batch={batch_size}, seq={seq_len:,}")

    for step in range(steps):
        x = torch.randint(0, 256, (batch_size, T), device=device)
        t = torch.randint(0, 256, (batch_size, T), device=device)

        with profiler.profile(
            activities=[profiler.ProfilerActivity.CPU],
            record_shapes=False,
            with_stack=False,
            profile_memory=False,
        ) as prof:
            h = model.body(x, None)
            logits = model.tied_logits(h[:, -1, :])
            loss = torch.nn.functional.cross_entropy(logits, t[:, -1])
            loss.backward()

        # Get our custom labels
        label_times = {}
        for event in prof.key_averages():
            key = event.key
            if ":" not in key:  # Our labels don't have colons
                label_times[key] = label_times.get(key, 0) + event.self_cpu_time_total

        del x, t, loss
        torch.cuda.empty_cache() if torch.cuda.is_available() else None

    # Average
    for k in label_times:
        label_times[k] /= steps

    total = sum(label_times.values())
    sorted_labels = sorted(label_times.items(), key=lambda x: x[1], reverse=True)

    print(f"\n--- Deep Labels (total={total:.1f}ms) ---")
    print(f"{'Label':50s} {'Time (ms)':>10s}  {'%':>6s}")
    print("-" * 68)
    for label, ms in sorted_labels:
        pct = ms / total * 100 if total > 0 else 0
        print(f"  {label:50s} {ms:10.1f}  {pct:5.1f}%")

    # Restore originals
    LoGoAttention.forward = original_attn
    LoGoAttention._ssd_forward = original_ssd_fwd
    SSD._chunkwise_forward = original_ssd_chunkwise
    GLUMLP.forward = original_glu
    model.__class__.body = original_body
    model.__class__.tied_logits = original_logits
    for b in model.blocks:
        b.__class__.forward = original_block

    return label_times


def main():
    print("=" * 70)
    print("Deep record_function Backward Profiler (uncompiled)")
    print("=" * 70)

    for batch_size, seq_len in [(4, 16384), (1, 131072)]:
        print(f"\n{'=' * 70}")
        print(f"Shape: batch={batch_size}, seq_len={seq_len:,}")
        print(f"{'=' * 70}")

        model = make_model()
        profile_backward_deep(model, batch_size, seq_len, steps=1)
        del model

    print("\n" + "=" * 70)
    print("DEEP BACKWARD PROFILING COMPLETE")
    print("=" * 70)


if __name__ == "__main__":
    main()
