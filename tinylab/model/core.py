"""Block and Model — the M2R tiny causal LM.

Architecture: d_model=256, 6 layers, layer_types=[swa, lin, swa, lin, swa, lin].
Built for single-core AMX training via PyTorch + oneDNN.

The model uses a tied embedding readout (W_OV = I), so the output logits are
hidden @ embedding.T with an optional frozen bias. The loss is sampled softmax
with importance correction over a pool of negative examples.
"""

from __future__ import annotations

import math
import os
from typing import List, Optional

import torch
import torch.nn as nn
import torch.nn.functional as F

from ..config import ModelConfig
from .moe import MoEMLP
from .mlp import RMSNorm, ScalarRMSNorm
from .spark_mlp import SparkGLUMLP
from .lookup_ffn import LookupFFN
from .fused_glu_mlp import FusedGLUMLP
from .stochastic_act import StochasticActivation
from .venom_sparsity import VenomSparsity
from .lin_attn import LinearAttention, DOC_RESET
from .swa import SlidingWindowAttention, doc_ids, DOC_ISOLATION
from .logo_attention import LoGoAttention
from .nope_attention import NoPEAttention
from .linear_attention import (
    linear_attention as _linear_attention,
    log_sigmoid as _log_sigmoid,
    _acc,
)
from .adaptive_softmax import AdaptiveSoftmaxHead

# Row-count granularity for the graded gather, or 0 to score every position.
#
# OFF BY DEFAULT, because it does not pay off in a real run. The idea is
# sound and the saving is real in isolation -- only 36.6% of positions are
# graded on this curriculum, and a readout over 11,968 rows measures 0.463s
# against 1.158s over 32,768 -- but measured END TO END on the training job:
#
#     granule 0      44.3k    44.5k     mean 44.4k
#     granule 2048   43.3k    43.1k     mean 43.2k     0.97x
#
# Half a percent of spread within each arm, so the 2.7% loss is real.
#
# A single-process benchmark said the opposite: 2.11s/step against 2.64s,
# +4%. It cycled pre-warmed batches, and the cost the gather actually pays is
# shape churn -- every real batch has a different graded count, each count is
# a distinct compiled graph, and a harness that reuses batches never pays it.
# Bucketing to 2,048 narrows that and does not close it.
#
# Kept, with its tests, because the arithmetic is exact and a future
# implementation -- padding to ONE fixed capacity, or a readout that takes a
# row count rather than a shape -- would make it pay.
#
# Settable from the environment so an A/B needs no code edit between runs:
# every comparison in this file's history that required one turned out to
# be confounded by something else that changed at the same time.
GRADED_GRANULE = int(os.environ.get("M2R_GRADED_GRANULE", "0"))

# Two ways out of expert collapse to 1, both off by default.
#
#   SCALARNORM  the gain in front of a MoE branch is one number.
#   NOSKIP      the MoE MLP has no residual bypass, so the network CANNOT
#               route around the layer.
MOE_SCALAR_NORM = os.environ.get("M2R_MOE_SCALARNORM", "") == "1"
MOE_NOSKIP = os.environ.get("M2R_MOE_NOSKIP", "") == "1"


class Block(nn.Module):
    """A single M2R block: normalization + mixer + MLP (dense or MoE).

    The mixer is either SlidingWindowAttention, LinearAttention, or
    NoPEAttention depending on `kind`. If `moe` is True, the MLP is
    replaced by MoEMLP; otherwise a simple SiLU-gated linear unit is
    used (gate, up, down).

    Args:
        c: ModelConfig.
        kind: "swa", "lin", or "nope".
        moe: Whether to use MoEMLP instead of dense GLU-MLP.
    """

    def __init__(
        self,
        c: ModelConfig,
        kind: str,
        moe: bool = False,
        nope_log_a: float = 362.0,
        spark_density: float = 1.0,
        lookup_ffn: bool = False,
        lookup_hash_bits: int = 8,
        lookup_n_hashes: int = 4,
        stochastic_act: bool = False,
        stochastic_sparsity: float = 0.9,
        venom_sparsity: float = 0.0,
        wasi_rank: int = 0,
        logo: bool = False,
        logo_pool_ratio: int = 4,  # now unused; kept for compat
        logo_chunk_size: int = 64,  # SSD chunk size for global branch
        logo_n_state: int | None = None,
        logo_dt_min: float = 0.001,
        logo_dt_max: float = 0.1,
        logo_local_mode: str = "ssd",  # "swa" or "ssd" for local branch (DEPRECATED: use logo_anchor_local_mode + logo_looped_local_mode)
        logo_anchor_local_mode: str = "swa",  # "swa" or "ssd" for layer0 (anchor) local branch
        logo_looped_local_mode: str = "ssd",  # "swa" or "ssd" for looped blocks local branch
        logo_gate: bool = False,  # Enable learned gate MLP
        logo_ctx_norm: bool = False,  # Enable ContextNorm head-wise RMSNorm
        logo_hymba: bool = False,  # Enable Hymba-style per-channel blending
        logo_window: int | None = None,  # Override window for LoGo local branch (None = use window)
        logo_local_window: int | None = None,  # Override window size for local branch
        logo_local_chunk_size: int | None = None,  # Chunk size for local SSD branch
        logo_global_window: int | None = None,  # Override window for global branch
        logo_global_chunk_size: int | None = None,  # Chunk size for global SSD branch
        logo_local_recurrent: bool = False,  # Sequential chunk loop for local SSD
        logo_global_recurrent: bool = False,  # Sequential chunk loop for global SSD
        logo_shared_ssd=None,  # Shared SSD instance for cross-block weight tying
        logo_mode: str = "full",  # "full" = layer 0, "local" = layers 1-4
    ) -> None:
        super().__init__()
        self.kind = kind
        self._logo = False  # set below by mixer selection
        self.n1 = RMSNorm(c.d_model, c.rms_eps)
        # ScalarRMSNorm for MoE branches to prevent expert collapse to rank one.
        self.n2 = ScalarRMSNorm(c.d_model, c.rms_eps) if moe and MOE_SCALAR_NORM else RMSNorm(c.d_model, c.rms_eps)
        if kind == "swa":
            if logo:
                self.mixer = LoGoAttention(
                    c.d_model, c.q_heads, c.d_head, c.kv_heads,
                    window=c.window,
                    chunk_size=logo_chunk_size,
                    n_state=logo_n_state,
                    dt_min=logo_dt_min,
                    dt_max=logo_dt_max,
                    c=c,
                    logo_local_mode=logo_local_mode,
                    logo_anchor_local_mode=logo_anchor_local_mode,
                    logo_looped_local_mode=logo_looped_local_mode,
                    logo_gate=logo_gate,
                    logo_ctx_norm=logo_ctx_norm,
                    logo_hymba=logo_hymba,
                    logo_window=logo_window,
                    logo_local_window=logo_local_window,
                    logo_local_chunk_size=logo_local_chunk_size,
                    logo_global_window=logo_global_window,
                    logo_global_chunk_size=logo_global_chunk_size,
                    logo_local_recurrent=logo_local_recurrent,
                    logo_global_recurrent=logo_global_recurrent,
                    logo_mode=logo_mode,
                    logo_shared_ssd=logo_shared_ssd,
                )
                self._wasi = False
                self._logo = True
                self.q_heads = c.q_heads
                self.d_head = c.d_head
            elif wasi_rank > 0:
                from .wasi_attention import WASIAttention
                self.mixer = WASIAttention(c.d_model, c.q_heads, c.d_head, wasi_rank=wasi_rank)
                self._wasi = True
                self.q_heads = c.q_heads
                self.d_head = c.d_head
            else:
                self.mixer = SlidingWindowAttention(c)
                self._wasi = False
                self._logo = False
                self.q_heads = c.q_heads
                self.d_head = c.d_head
        elif kind == "lin":
            self.mixer = LinearAttention(c)
            self._wasi = False
            self.q_heads = c.q_heads
            self.d_head = c.d_head
        elif kind == "nope":
            self.mixer = NoPEAttention(c, log_a=nope_log_a)
            self._wasi = False
            self.q_heads = c.q_heads
            self.d_head = c.d_head
        else:
            raise ValueError(f"unknown block kind {kind!r}")
        self.moe = MoEMLP(c) if moe else None
        if not moe:
            # LookupFFN: replace GLU-MLP with memory lookups (highest priority)
            if lookup_ffn:
                self.mlp = LookupFFN(
                    d_model=c.d_model,
                    hidden_dim=c.d_ff,
                    hash_bits=lookup_hash_bits,
                    n_hashes=lookup_n_hashes,
                    d_lookup=c.d_ff,
                )
            # SparkGLUMLP if spark_density < 1.0
            elif spark_density < 1.0:
                self.mlp = SparkGLUMLP(c.d_model, c.d_ff, spark_density=spark_density)
            else:
                self.mlp = None
                self.g = FusedGLUMLP(c.d_model, c.d_ff, act=c.act)
                self.u = None  # unused alias for compat
                self.d = None  # unused alias for compat

        # Stochastic activations (optional, training-time only)
        self.stochastic_act = StochasticActivation(
            activation=c.act,
            sparsity=stochastic_sparsity,
        ) if stochastic_act else None

        # Venom sparsity (optional, training and inference)
        self.venom_sparsity = VenomSparsity(
            sparsity=venom_sparsity,
        ) if venom_sparsity > 0 else None

    def forward(
        self,
        x: torch.Tensor,
        mask: torch.Tensor,
        doc: torch.Tensor | None = None,
        aux: list[torch.Tensor] | None = None,
        nope_log_a: float = 362.0,
    ) -> torch.Tensor | tuple[torch.Tensor, torch.Tensor | None]:
        return self._forward_impl(x, mask, doc, aux, nope_log_a)

    def step(
        self,
        h: torch.Tensor,
        mask: torch.Tensor,
        doc: torch.Tensor | None = None,
        aux: list[torch.Tensor] | None = None,
        nope_log_a: float = 362.0,
        **cache,
    ) -> tuple[torch.Tensor, dict]:
        """Single-token recurrent decode step for this block.

        Only LoGoAttention blocks support recurrent mode. For other
        mixers (SWA, LinearAttention, NoPE), falls back to forward.

        Args:
            h: Normalized input [B, 1, d_model].
            mask: Attention mask (unused in step).
            doc: Document IDs (unused in step).
            aux: Aux loss list (unused in step).
            nope_log_a: NoPE log_a (unused in step).
            **cache: Additional cache kwargs passed to mixer step.

        Returns:
            (output, new_cache) where output is [B, 1, d_model]
            and new_cache contains updated KV/SSM states.
        """
        if self._logo:
            # LoGo step returns (global_out, new_global_state, local_out, new_local_state)
            result = self.mixer.step(h, **cache)
            global_out = result[0]
            new_global_state = result[1]
            local_out = result[2] if len(result) > 2 else None
            new_local_state = result[3] if len(result) > 3 else None

            # ContextNorm
            B, T, _ = global_out.shape
            n_heads = self.q_heads
            d_head = self.d_head
            head_dim = n_heads * d_head
            # d_model is the dim of the RMSNorm (self.n1.weight)
            d_model = int(self.n1.weight.numel())
            if d_model == head_dim:
                global_normed = global_out.view(B, T, n_heads, d_head)
                local_normed = local_out.view(B, T, n_heads, d_head) if local_out is not None else global_out.view(B, T, n_heads, d_head)

                local_rms = local_normed.pow(2).mean(-1, keepdim=True).add(self.mixer.ctx_norm_eps).rsqrt()
                local_normed = local_normed * local_rms * self.mixer.ctx_norm_local[None, None, :, None]

                global_rms = global_normed.pow(2).mean(-1, keepdim=True).add(self.mixer.ctx_norm_eps).rsqrt()
                global_normed = global_normed * global_rms * self.mixer.ctx_norm_global[None, None, :, None]

                local_out = local_normed.view(B, T, head_dim)
                global_out = global_normed.view(B, T, head_dim)

            # Gate
            gate_val = torch.sigmoid(self.mixer.gate(h))
            out = (1.0 - gate_val) * local_out + gate_val * global_out

            # Add residual (h is already pre-normalized, so x=h here)
            x = h + out

            # MLP
            h2 = self.n2(x)
            if self.moe is None:
                if self.mlp is not None:
                    out = self.mlp(h2)
                else:
                    out = self.g(h2)
                if self.venom_sparsity is not None:
                    out = self.venom_sparsity(out)
                if self.stochastic_act is not None:
                    out = self.stochastic_act(out)
                return x + out, {"global_state": new_global_state, "local_state": new_local_state}
            y, a = self.moe(h, x)
            if aux is not None:
                aux.append(a)
            return (y if MOE_NOSKIP else x + y), {"global_state": new_global_state, "local_state": new_local_state}
        # Non-LoGo blocks: fall back to full forward (no O(1) step).
        out = self.forward(h, mask, doc, aux, nope_log_a)
        if isinstance(out, tuple):
            out = out[0]
        return out, cache

    # Pre-MLP normalization.
    def _forward_impl(
        self,
        x: torch.Tensor,
        mask: torch.Tensor,
        doc: torch.Tensor | None = None,
        aux: list[torch.Tensor] | None = None,
        nope_log_a: float = 362.0,
    ) -> torch.Tensor | tuple[torch.Tensor, torch.Tensor | None]:
        """Internal forward implementation (called by forward method)."""
        # Pre-normalization.
        h = self.n1(x)
        # Mixer: SWA returns (B, T, d) directly; LinearAttention returns
        # a tuple (output, state). NoPE returns (B, T, d) like SWA.
        # WASIAttention returns (B, T, d) directly but only takes (x, mask).
        # LoGoAttention returns (output, global_final_state) tuple.
        mixer_state = None
        if self._wasi:
            x = x + self.mixer(h, mask)
        elif self._logo:
            # LoGoAttention returns (output, global_final_state).
            # The output already includes the mixer residual (x + blended).
            mixer_out, mixer_state = self.mixer(h, mask, doc)
            # Block-level residual: x + mixer_output.
            # mixer_output is already (x + blended) from LoGo, so we add x again
            # to get (2*x + blended). This matches the existing pattern where
            # Block adds x + mixer_out. However, LoGo already does x + out,
            # so the effective result is x + (x + out) = 2*x + out.
            # To avoid double residual, use mixer_out directly.
            x = mixer_out
        elif self.kind == "swa":
            x = x + self.mixer(h, mask, doc)
        elif self.kind == "nope":
            x = x + self.mixer(h, None, doc)
        else:
            x = x + self.mixer(h, None, doc)[0]

        # Pre-MLP normalization.
        h2 = self.n2(x)
        if self.moe is None:
            if self.mlp is not None:
                # SparkGLUMLP path
                out = self.mlp(h2)
            else:
                # SiLU-gated linear unit (fused gate+up via FusedGLUMLP).
                # self.g is a FusedGLUMLP; self.u and self.d are None aliases.
                out = self.g(h2)

            # Apply venom sparsity if enabled
            if self.venom_sparsity is not None:
                out = self.venom_sparsity(out)

            # Apply stochastic activations if enabled
            if self.stochastic_act is not None:
                out = self.stochastic_act(out)

            if mixer_state is not None:
                return x + out, mixer_state
            return x + out
        # MoE branch: (output, aux_loss).
        y, a = self.moe(h, x)
        if aux is not None:
            aux.append(a)
        if mixer_state is not None:
            return (y if MOE_NOSKIP else x + y), mixer_state
        return y if MOE_NOSKIP else x + y


class LinearAttentionBlock(nn.Module):
    """Linear attention block using chunked prefix-scan.

    Replaces both Swa and LinAttn with a single O(T) linear attention
    layer. All 6 layers are identical — the bottleneck O(T²) attention
    backward is eliminated.

    Follows V0's Block interface exactly:
        (x, mask, doc=None, aux=None) → tensor

    Args:
        c: ModelConfig with q_heads, d_state, d_model, d_ff parameters.
    """

    def __init__(self, c: ModelConfig, max_seq_len: int | None = None) -> None:
        super().__init__()
        n_heads, ds = c.q_heads, c.d_state
        self.n_heads = n_heads  # Store for forward
        self.ds = ds  # Store for forward
        self.act = c.act  # Activation function for MLP
        self.n1 = RMSNorm(c.d_model, c.rms_eps)  # pre-attention norm
        self.n2 = RMSNorm(c.d_model, c.rms_eps)  # pre-MLP norm

        # Linear attention: projections to d_state (same as V0 LinAttn)
        self.wq = nn.Linear(c.d_model, n_heads * ds, bias=False)
        self.wk = nn.Linear(c.d_model, n_heads * ds, bias=False)
        self.wv = nn.Linear(c.d_model, n_heads * ds, bias=False)
        self.wg = nn.Linear(c.d_model, n_heads, bias=False)  # per-head decay
        self.wo = nn.Linear(n_heads * ds, c.d_model, bias=False)

        # Per-head output norm (V0's LinAttn: raw output ran 8-15x larger without this)
        self.no_weight = nn.Parameter(torch.ones(ds))

        # Dense MLP (same as V0: GLU with gate, up, down)
        self.g = nn.Linear(c.d_model, c.d_ff, bias=False)
        self.u = nn.Linear(c.d_model, c.d_ff, bias=False)
        self.d = nn.Linear(c.d_ff, c.d_model, bias=False)

        # Gate layer scale: multiply gate output by small factor so
        # decay starts near 0 (identity, no forgetting) and gradients
        # can flow in early training. Prevents gate from saturating.
        self.gate_scale = nn.Parameter(torch.tensor(1e-2))

        # Learned positional embedding: linear attention needs a strong
        # position prior since it cannot attend pairwise. RoPE was
        # competing with decay for position encoding — removing it
        # lets decay be the sole position signal. Learned PE fills
        # that role without interfering with the linear attention math.
        if max_seq_len is not None:
            self.pos_emb = nn.Parameter(torch.randn(1, max_seq_len, c.d_model) * (c.d_model**-0.5))
        else:
            self.pos_emb = None

    def forward(
        self,
        x: torch.Tensor,
        mask: torch.Tensor | None = None,
        doc: torch.Tensor | None = None,
        aux: list[torch.Tensor] | None = None,
    ) -> torch.Tensor:
        """Forward pass — returns plain tensor (like V0 "swa").

        Args:
            x: Input tensor [B, T, d_model].
            mask: Unused (linear attention doesn't need masking).
            doc: Optional document IDs [B, T] for isolation.
            aux: Unused (no aux loss in linear attention block).

        Returns:
            Output tensor [B, T, d_model].
        """
        B, T, _ = x.shape
        dev = x.device
        hidden = self.n1(x)  # Pre-normalization

        # Add learned positional embedding before projections
        if self.pos_emb is not None:
            hidden = hidden + self.pos_emb[:, :T, :]

        # Project to Q, K, V, G: [B, T, d_model] → [B, T, n_heads*ds] or [B, T, n_heads]
        q = self.wq(hidden).view(B, T, self.n_heads, self.ds).transpose(1, 2)  # [B, h, T, ds]
        k = self.wk(hidden).view(B, T, self.n_heads, self.ds).transpose(1, 2)
        v = self.wv(hidden).view(B, T, self.n_heads, self.ds).transpose(1, 2)

        # Gate with layer scale: small factor keeps decay near 0 (identity)
        # in early training so the model learns to accumulate before forgetting.
        # Prevents gate from saturating and killing long-range signal.
        raw_gate = self.wg(hidden)
        a = (self.gate_scale * _log_sigmoid(raw_gate)).transpose(1, 2)  # [B, h, T]

        # Document isolation: reset decay at document boundaries
        if doc is not None:
            start = torch.zeros_like(doc, dtype=torch.bool)
            start[:, 1:] = doc[:, 1:] != doc[:, :-1]
            reset_val = DOC_RESET / max(self.gate_scale.item(), 1e-8)
            a = a.where(
                ~start[:, None, :],
                torch.full((), reset_val, dtype=a.dtype, device=dev),
            )

        # Core linear attention: [B, T, h, ds]
        attn_out = _linear_attention(q, k, v, a)

        # Output projection + normalization
        attn_out = attn_out.transpose(1, 2)  # [B, T, h, ds]
        attn_out = _acc(attn_out)
        attn_out = attn_out * torch.rsqrt(attn_out.pow(2).mean(-1, keepdim=True) + 1e-6)
        attn_out = (attn_out * _acc(self.no_weight)).reshape(B, T, self.n_heads * self.ds)
        x = x + self.wo(attn_out.to(x.dtype))

        # Pre-MLP normalization + GLU
        h2 = self.n2(x)
        gate = self.g(h2)
        up = self.u(h2)
        if self.act == "relu2":
            act_out = gate * gate
        elif self.act == "silu":
            act_out = F.silu(gate)
        else:
            act_out = F.gelu(gate)
        return x + self.d(act_out * up)


class ModelMixin:
    """Shared methods for Model, V2Model, and HybridModel.

    Contains all methods that are identical (or nearly identical) across
    the three model classes: flat_bias, _take_aux, tied_logits, sampled_loss,
    full_loss, loss, adaptive_loss, and stored_params.
    """

    def flat_bias(self) -> Optional[torch.Tensor]:
        """Returns the frozen logit bias, or None."""
        if self.c.logit_bias == "none":
            return None
        return self.logit_bias.detach()

    def _take_aux(self) -> Optional[torch.Tensor]:
        """Take and reset the aux loss terms collected during forward."""
        a = sum(self._aux) if self._aux else None
        self._aux = []
        return a

    def tied_logits(self, hidden: torch.Tensor, chunk: int = 512) -> torch.Tensor:
        """[N, d] -> [N, vocab]. Chunked matmul with embedding transpose.

        The full result is 17 GB in fp32 at 32,768 positions against a
        131,072 vocabulary.
        """
        b = self.flat_bias()
        out = []
        for i in range(0, hidden.shape[0], chunk):
            z = hidden[i : i + chunk] @ self.emb.t()
            out.append(z if b is None else z + b)
        return torch.cat(out) if len(out) > 1 else out[0]

    def sampled_loss(
        self,
        idx: torch.Tensor,
        tgt: torch.Tensor,
        mask: torch.Tensor,
        pool: torch.Tensor,
        log_q: Optional[torch.Tensor] = None,
        loss_mask: Optional[torch.Tensor] = None,
    ) -> torch.Tensor:
        """Sampled softmax over a shared pool of negatives.

        The whole pool is scored in one matmul, giving [N, K] rather than the
        [N, k, d] a per-position top-k would materialise (2.2 GB at k=128).

        Loss formula:
            lp = tl - logaddexp(tl, lse)
            loss = -mean(lp)  (optionally weighted by loss_mask)

        where:
            tl = h @ emb[t] + bias[t]  -- target logit [N]
            nl = h @ P.T + bias[pool]  -- negative logits [N, K]
            lse = logsumexp(nl)         -- log-sum-exp of negatives [N]
            p(t) = exp(tl) / (exp(tl) + sum_k exp(nl_k))

        Importance correction: the negatives are drawn from distribution q,
        but we need the uniform distribution p. The log correction is
        -log(K * q(t_k)) for each negative, added inside the matmul.

        Target removal: if the target token id appears in the pool, its logit
        must be analytically removed from the LSE (otherwise the model cannot
        learn at those positions).

        Graded granule optimization: only positions with loss_mask > 0 are
        scored, reducing the output matrix size significantly.
        """
        c = self.c
        h = self.body(idx, mask).reshape(-1, c.d_model)
        t = tgt.reshape(-1)

        # Grade-level gather: only score positions the mask grades.
        w = None
        if loss_mask is not None:
            w = loss_mask.reshape(-1)
        if GRADED_GRANULE and loss_mask is not None:
            keep = torch.nonzero(w, as_tuple=True)[0]
            n = int(keep.numel())
            # Bucketed, not exact. The graded count differs on every batch
            # and a distinct row count is a distinct compiled graph, so
            # rounding up to GRADED_GRANULE and padding with zero-weight
            # rows caps the shape count at seqlen/GRANULE.
            if 0 < n < w.numel():
                cap = min(-(-n // GRADED_GRANULE) * GRADED_GRANULE, w.numel())
                if cap > n:
                    pad = torch.zeros(cap - n, dtype=keep.dtype, device=keep.device)
                    sel = torch.cat([keep, pad])
                    wt = torch.cat([w[keep], torch.zeros(cap - n, dtype=w.dtype, device=w.device)])
                else:
                    sel, wt = keep, w[keep]
                h, t, w = h[sel], t[sel], wt

        # Score target and negatives.
        P = self.emb[pool]
        fb = self.flat_bias()
        bt = 0.0 if fb is None else fb[t]
        bp = 0.0 if fb is None else fb[pool]
        # tl = (h * emb[t]).sum(-1) + bias[t]
        tl = (h * self.emb[t]).sum(-1) + bt  # [N]

        # THE IMPORTANCE CORRECTION, on the NEGATIVES ONLY. Correcting the
        # target too divides an already-exact term by K q(t): measured cosine
        # to the full-softmax gradient 0.947 corrected-both against 0.985
        # uncorrected, worse than doing nothing. The target term is exact
        # because the target is removed from the negatives below.
        #
        # It rides INSIDE the matmul rather than as a broadcast subtract over
        # [N, K]. Augmenting h with a constant 1 and P with -corr gives
        # h_aug @ P_aug^T == h @ P^T - corr exactly, at 1/d_model more FLOPs
        # instead of a 268M-element elementwise pass.
        lk = math.log(float(pool.numel()))
        col = None
        if log_q is not None:
            col = -(lk + log_q[pool]).to(h.dtype)
        if fb is not None:
            col = bp.to(h.dtype) if col is None else col + bp.to(h.dtype)
        if col is None:
            nl = h @ P.t()
        else:
            ones = torch.ones(h.shape[0], 1, dtype=h.dtype, device=h.device)
            nl = torch.cat([h, ones], 1) @ torch.cat([P, col[:, None]], 1).t()

        # LSE of negatives.
        lse = torch.logsumexp(nl.float(), -1)  # [N]

        # The target may itself be in the pool; scoring it as its own negative
        # makes the loss unlearnable at exactly those positions. Removing it
        # analytically instead of with a [N, K] compare-and-select: every pool
        # entry equal to the target carries the SAME logit, because the same
        # token id indexes the same embedding row. So the mass to remove is
        # count(t) * exp(match), and both terms are known in O(N) --
        # match is recoverable from tl, and count from a bincount over the
        # pool.
        tally = torch.zeros(c.vocab_size, dtype=lse.dtype, device=h.device)
        tally.scatter_add_(0, pool, torch.ones_like(pool, dtype=lse.dtype))
        cnt = tally[t]
        match = tl.float() - (lk + log_q[t].float()) if log_q is not None else tl.float()
        # clamp: if the target were to carry the pool's entire mass the
        # remainder is zero and the log diverges.
        frac = (cnt * torch.exp(match - lse)).clamp(max=1.0 - 1e-4)
        lse = lse + torch.log1p(-frac)

        # log_softmax(cat([tl, nl]))[:, 0] without building [N, K+1].
        lp = tl - torch.logaddexp(tl, lse.to(tl.dtype))
        if w is None:
            loss = -lp.mean()
        else:
            w = w.to(lp.dtype)
            loss = -(lp * w).sum() / w.sum().clamp(min=1.0)

        # The MoE balance loss, if any. Added here rather than in the trainer
        # so it is inside the compiled region and inside the same backward.
        aux = self._take_aux()
        return loss if aux is None else loss + c.balance_coef * aux

    def full_loss(
        self,
        idx: torch.Tensor,
        tgt: torch.Tensor,
        mask: torch.Tensor,
        loss_mask: Optional[torch.Tensor] = None,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        """Exact softmax over the whole vocabulary. Reference for the sampled
        path and what validation reports; too slow to train on."""
        h = self.body(idx, mask, use_checkpointing=use_checkpointing).reshape(-1, self.c.d_model)
        t = tgt.reshape(-1)
        lp = []
        for i in range(0, h.shape[0], 512):
            z = self.tied_logits(h[i : i + 512]).float()
            lp.append(F.log_softmax(z, -1).gather(1, t[i : i + 512, None])[:, 0])
        lp = torch.cat(lp)
        if loss_mask is None:
            return -lp.mean()
        w = loss_mask.reshape(-1).to(lp.dtype)
        return -(lp * w).sum() / w.sum().clamp(min=1.0)

    def loss(
        self,
        idx: torch.Tensor,
        tgt: torch.Tensor,
        mask: torch.Tensor,
        loss_mask: Optional[torch.Tensor] = None,
        n_clusters: int = 8,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        """Dispatch to full or adaptive softmax loss based on config."""
        if self.c.adaptive_softmax:
            return self.adaptive_loss(idx, tgt, mask, n_clusters, use_checkpointing)
        if loss_mask is not None:
            return self.full_loss(idx, tgt, mask, loss_mask, use_checkpointing)
        return self.full_loss(idx, tgt, mask, use_checkpointing=use_checkpointing)

    def stored_params(self) -> int:
        """Parameter count: sum of all registered parameter sizes.

        Returns actual count from model parameters, matching what
        sum(p.numel() for p in self.parameters()) produces.
        """
        return sum(p.numel() for p in self.parameters())


class Model(ModelMixin, nn.Module):
    """Body plus a tied flat readout. Only `readout: tied` is supported.

    The sampled loss with the log q correction is defined on the flat softmax
    over the embedding; there is no factorized equivalent in this implementation.
    """

    def __init__(self, c: ModelConfig) -> None:
        super().__init__()
        if c.readout != "tied":
            raise ValueError(
                f"torch_model supports readout: tied, not {c.readout!r}. The "
                "sampled loss with the log q correction is defined on the flat "
                "softmax over the embedding; there is no factorized equivalent."
            )
        self.c = c
        # Xavier-ish init: std = d_model^{-0.5}
        self.emb = nn.Parameter(torch.randn(c.vocab_size, c.d_model) * (c.d_model**-0.5))
        # Build layer types: NoPE layers first (if enabled), then lin/swa.
        # SWAN pattern: 1 NoPE + 3 SWA-RoPE (1:3 ratio).
        # For n_layers=6: 2 NoPE + 4 lin/swa. For n_layers=12: 3 NoPE + 9 lin/swa.
        nope_count = 0
        if c.nope_layers > 0:
            nope_count = c.nope_layers
        # Build effective layer types: nope layers first, then base layer_types
        effective_types: list[str] = []
        if nope_count > 0:
            effective_types.extend(["nope"] * nope_count)
        # Append the base layer_types, truncating to match n_layers
        base_count = c.n_layers - nope_count
        effective_types.extend(list(c.layer_types)[:base_count])
        # Validate
        assert len(effective_types) == c.n_layers, (
            f"layer count mismatch: {len(effective_types)} != {c.n_layers}"
        )
        self._effective_types = tuple(effective_types)
        self.blocks = nn.ModuleList(
            Block(
                c,
                k,
                moe=i in c.moe_layers,
                nope_log_a=c.nope_log_a,
                spark_density=c.spark_density,
                lookup_ffn=c.lookup_ffn,
                lookup_hash_bits=c.lookup_hash_bits,
                lookup_n_hashes=c.lookup_n_hashes,
                stochastic_act=c.stochastic_act,
                stochastic_sparsity=c.stochastic_sparsity,
                venom_sparsity=c.venom_sparsity,
                logo=c.logo,
                logo_pool_ratio=c.logo_pool_ratio,
                logo_window=c.logo_window,
            )
            for i, k in enumerate(self._effective_types)
        )
        # Collected during forward and consumed by the loss. A list rather
        # than a module attribute because it must carry gradient, and Dynamo
        # inlines it into the traced graph.
        self._aux: List[torch.Tensor] = []
        self.nf = RMSNorm(c.d_model, c.rms_eps)
        if c.logit_bias != "none":
            # Frozen: registered as a buffer so it is saved and loaded with the
            # weights but never appears in parameters(), so no optimizer can
            # touch it.
            self.register_buffer("logit_bias", torch.zeros(c.vocab_size))
        else:
            self.logit_bias = None

    def moe_layers(self) -> List[MoEMLP]:
        """Returns the MoEMLP instances, in order."""
        return [b.moe for b in self.blocks if b.moe is not None]

    def touched(self) -> list[torch.Tensor]:
        """Expert ids the last forward routed to, per MoE layer."""
        return [m.touched for m in self.moe_layers()]

    def body(
        self,
        idx: torch.Tensor,
        mask: torch.Tensor,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        """Forward pass through embedding + blocks + final norm.

        Resets the aux list at each call (it was only cleared by _take_aux(),
        which sampled_loss calls and full_loss does not -- so a full_loss
        forward left its balance terms behind and the NEXT sampled_loss added
        them on top of its own).

        Args:
            idx: Token indices [B, T].
            mask: Attention mask from swa_mask().
            use_checkpointing: If True, wraps each Block in
                ``torch.utils.checkpoint.checkpoint`` to save activation memory
                at the cost of ~2x forward compute (recompute during backward).
                Saves ~1693MB at seq=16384. Defaults to False for safety.

        Returns:
            Normalized hidden states [B, T, d_model].
        """
        self._aux = []
        doc = doc_ids(idx) if DOC_ISOLATION else None
        x = self.emb[idx]
        for b in self.blocks:
            if use_checkpointing:
                # checkpoint() runs forward, keeps only x for backward.
                # use_reentrant=False avoids autograd re-entry issues when
                # Block.forward() mutates self._aux (MoE balance loss).
                x = torch.utils.checkpoint.checkpoint(
                    b,
                    x,
                    mask,
                    doc,
                    self._aux,
                    use_reentrant=False,
                )
            else:
                x = b(x, mask, doc, self._aux)
        return self.nf(x)

    def adaptive_loss(
        self,
        idx: torch.Tensor,
        tgt: torch.Tensor,
        mask: torch.Tensor,
        n_clusters: int = 8,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        """Adaptive softmax loss via AdaptiveSoftmaxHead.

        Replaces sampled softmax with deterministic factorized head.
        The vocabulary is split into K clusters; loss = log p(cluster) + log p(token|cluster).

        Args:
            idx: Token indices [B, T].
            tgt: Target indices [B, T].
            mask: Attention mask.
            n_clusters: Number of clusters (default: 8).
            use_checkpointing: If True, enables gradient checkpointing.

        Returns:
            Scalar adaptive softmax loss (with MoE aux if present).
        """
        # Build adaptive softmax head if not yet initialized
        if not hasattr(self, "_adaptive_head") or self._adaptive_head is None:
            self._adaptive_head = AdaptiveSoftmaxHead(
                vocab_size=self.c.vocab_size,
                d_model=self.c.d_model,
                n_clusters=n_clusters,
                tied=True,
            )
            self._adaptive_head.set_embeddings(self.emb)
        else:
            # Update n_clusters if changed (rare, but handle it)
            if self._adaptive_head.n_clusters != n_clusters:
                del self._adaptive_head
                self._adaptive_head = AdaptiveSoftmaxHead(
                    vocab_size=self.c.vocab_size,
                    d_model=self.c.d_model,
                    n_clusters=n_clusters,
                    tied=True,
                )
                self._adaptive_head.set_embeddings(self.emb)

        # Get hidden states (chunked via body)
        h = self.body(idx, mask, use_checkpointing=use_checkpointing).reshape(-1, self.c.d_model)
        t = tgt.reshape(-1)

        # Compute adaptive softmax loss
        loss = self._adaptive_head(h, t)

        # MoE aux loss (same as sampled_loss)
        aux = self._take_aux()
        return loss if aux is None else loss + self.c.balance_coef * aux

    def compiled_loss(
        self,
        idx: torch.Tensor,
        tgt: torch.Tensor,
        mask: torch.Tensor,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        """Compiled loss function for torch.compile.

        Wraps full_loss logic in a method that Dynamo can trace. The body,
        tied logit readout, and loss computation all run inside a single
        compiled graph, so both forward and backward benefit.

        Args:
            idx: Token indices [1, T].
            tgt: Target indices [1, T] (used to gather per-token loss).
            mask: Attention mask (passed to body).
            use_checkpointing: If True, enables gradient checkpointing.

        Returns:
            Scalar loss tensor with gradient computed through the compiled graph.
        """
        h = self.body(idx, mask, use_checkpointing=use_checkpointing).reshape(-1, self.c.d_model)
        t = tgt.reshape(-1)
        lp = []
        for i in range(0, h.shape[0], 512):
            z = self.tied_logits(h[i : i + 512]).float()
            lp.append(F.log_softmax(z, -1).gather(1, t[i : i + 512, None])[:, 0])
        lp = torch.cat(lp)
        return -lp.mean()

    def enable_compile(self, mode: str = "reduce-overhead") -> None:
        """Compile the forward+loss path with torch.compile.

        Wraps compiled_loss in a torch.compile'd version for the training loop.
        Must be called after model is on device and has been initialized.

        Args:
            mode: torch.compile mode. "reduce-overhead" is recommended for
                  large batch-like workloads (fewer kernel launches, cached
                  autograd engine).
        """
        self._compiled_loss_fn = torch.compile(
            self.compiled_loss,
            mode=mode,
            dynamic=False,
        )

    def is_compiled(self) -> bool:
        """Return True if compiled_loss_fn is available."""
        return hasattr(self, "_compiled_loss_fn")


class V2Model(ModelMixin, nn.Module):
    """V2 model: all LinearAttentionBlock layers, no SWA.

    Reuses V0's architecture (embedding + blocks + final norm + tied readout)
    but replaces every layer with LinearAttentionBlock so all attention is O(T)
    instead of O(T²). No MoE support.

    Args:
        c: ModelConfig with vocab_size, d_model, n_layers parameters.
    """

    def __init__(self, c: ModelConfig, max_seq_len: int | None = None) -> None:
        super().__init__()
        if c.readout != "tied":
            raise ValueError(f"V2Model supports readout: tied, not {c.readout!r}.")
        self.c = c
        self._max_seq_len = max_seq_len
        # Xavier-ish init: std = d_model^{-0.5}
        self.emb = nn.Parameter(torch.randn(c.vocab_size, c.d_model) * (c.d_model**-0.5))
        self.blocks = nn.ModuleList(LinearAttentionBlock(c, max_seq_len=max_seq_len) for _ in range(c.n_layers))
        self._aux: List[torch.Tensor] = []
        self.nf = RMSNorm(c.d_model, c.rms_eps)
        if c.logit_bias != "none":
            self.register_buffer("logit_bias", torch.zeros(c.vocab_size))
        else:
            self.logit_bias = None

    def moe_layers(self) -> List[MoEMLP]:
        """Returns the MoEMLP instances, in order."""
        return []

    def touched(self) -> list[torch.Tensor]:
        """Expert ids the last forward routed to, per MoE layer."""
        return []

    def body(
        self,
        idx: torch.Tensor,
        mask: torch.Tensor,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        """Forward pass through embedding + blocks + final norm.

        LinearAttentionBlock ignores mask (no masking needed for O(T) attention).

        Args:
            idx: Token indices [B, T].
            mask: Attention mask (unused — LinearAttentionBlock doesn't need it).
            use_checkpointing: If True, wraps each block in checkpoint.

        Returns:
            Normalized hidden states [B, T, d_model].
        """
        self._aux = []
        doc = doc_ids(idx) if DOC_ISOLATION else None
        x = self.emb[idx]
        for b in self.blocks:
            if use_checkpointing:
                x = torch.utils.checkpoint.checkpoint(
                    b,
                    x,
                    None,
                    doc,
                    use_reentrant=False,
                )
            else:
                x = b(x, None, doc)
        return self.nf(x)

    def adaptive_loss(
        self,
        idx: torch.Tensor,
        tgt: torch.Tensor,
        mask: torch.Tensor,
        n_clusters: int = 8,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        """Adaptive softmax loss via AdaptiveSoftmaxHead."""
        if not hasattr(self, "_adaptive_head") or self._adaptive_head is None:
            self._adaptive_head = AdaptiveSoftmaxHead(
                vocab_size=self.c.vocab_size,
                d_model=self.c.d_model,
                n_clusters=n_clusters,
                tied=True,
            )
            self._adaptive_head.set_embeddings(self.emb)
        else:
            if self._adaptive_head.n_clusters != n_clusters:
                del self._adaptive_head
                self._adaptive_head = AdaptiveSoftmaxHead(
                    vocab_size=self.c.vocab_size,
                    d_model=self.c.d_model,
                    n_clusters=n_clusters,
                    tied=True,
                )
                self._adaptive_head.set_embeddings(self.emb)

        h = self.body(idx, mask, use_checkpointing=use_checkpointing).reshape(-1, self.c.d_model)
        t = tgt.reshape(-1)
        loss = self._adaptive_head(h, t)
        aux = self._take_aux()
        return loss if aux is None else loss + self.c.balance_coef * aux

    def compiled_loss(
        self,
        idx: torch.Tensor,
        tgt: torch.Tensor,
        mask: torch.Tensor,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        """Compiled loss function for torch.compile."""
        h = self.body(idx, mask, use_checkpointing=use_checkpointing).reshape(-1, self.c.d_model)
        t = tgt.reshape(-1)
        lp = []
        for i in range(0, h.shape[0], 512):
            z = self.tied_logits(h[i : i + 512]).float()
            lp.append(F.log_softmax(z, -1).gather(1, t[i : i + 512, None])[:, 0])
        lp = torch.cat(lp)
        return -lp.mean()

    def enable_compile(self, mode: str = "reduce-overhead") -> None:
        """Compile the forward+loss path with torch.compile."""
        self._compiled_loss_fn = torch.compile(
            self.compiled_loss,
            mode=mode,
            dynamic=False,
        )

    def is_compiled(self) -> bool:
        """Return True if compiled_loss_fn is available."""
        return hasattr(self, "_compiled_loss_fn")


class HybridModel(ModelMixin, nn.Module):
    """Hybrid model: 3 SWA blocks (learning) + 3 LinearAttentionBlock (speed).

    SWA layers provide softmax attention's learning capacity — selective
    reinforcement and forgetting. Linear attention layers provide O(T)
    throughput for long-range accumulation. The hybrid aims to combine
    V0's convergence rate with V2's speed.

    Follows V0's Block interface: (x, mask, doc=None, aux=None) → tensor.
    """

    def __init__(self, c: ModelConfig) -> None:
        super().__init__()
        if c.readout != "tied":
            raise ValueError(f"HybridModel supports readout: tied, not {c.readout!r}.")
        self.c = c
        # Xavier-ish init: std = d_model^{-0.5}
        self.emb = nn.Parameter(torch.randn(c.vocab_size, c.d_model) * (c.d_model**-0.5))
        # Layer ordering: 3 SWA + 3 LinearAttention
        self._swa_count = 3
        self._lin_count = 3
        self.blocks = nn.ModuleList()
        for i in range(c.n_layers):
            if i < self._swa_count:
                # SWA layer: proven learning capacity
                block = Block(
                    c,
                    "swa",
                    moe=i in c.moe_layers,
                    spark_density=c.spark_density,
                    lookup_ffn=c.lookup_ffn,
                    lookup_hash_bits=c.lookup_hash_bits,
                    lookup_n_hashes=c.lookup_n_hashes,
                    stochastic_act=c.stochastic_act,
                    stochastic_sparsity=c.stochastic_sparsity,
                    venom_sparsity=c.venom_sparsity,
                    logo=c.logo,
                    logo_pool_ratio=c.logo_pool_ratio,
                    logo_window=c.logo_window,
                )
            else:
                # Linear attention layer: O(T) throughput
                # max_seq_len=None removes the fixed-size positional embedding
                # so the block works at any sequence length (decay handles position)
                block = LinearAttentionBlock(c, max_seq_len=None)
            self.blocks.append(block)
        # Collected during forward and consumed by the loss
        self._aux: List[torch.Tensor] = []
        self.nf = RMSNorm(c.d_model, c.rms_eps)
        if c.logit_bias != "none":
            self.register_buffer("logit_bias", torch.zeros(c.vocab_size))
        else:
            self.logit_bias = None

    def moe_layers(self) -> List[MoEMLP]:
        return [b.moe for b in self.blocks if b.moe is not None]

    def touched(self) -> list[torch.Tensor]:
        return [m.touched for m in self.moe_layers()]

    def body(
        self,
        idx: torch.Tensor,
        mask: torch.Tensor,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        """Forward pass through embedding + blocks + final norm.

        Args:
            idx: Token indices [B, T].
            mask: Attention mask for SWA layers (ignored by LinearAttentionBlock).
            use_checkpointing: If True, wraps each block in checkpoint.

        Returns:
            Normalized hidden states [B, T, d_model].
        """
        self._aux = []
        doc = doc_ids(idx) if DOC_ISOLATION else None
        x = self.emb[idx]
        for b in self.blocks:
            if use_checkpointing:
                x = torch.utils.checkpoint.checkpoint(
                    b,
                    x,
                    mask,
                    doc,
                    self._aux,
                    use_reentrant=False,
                )
            else:
                x = b(x, mask, doc, self._aux)
        return self.nf(x)

    def adaptive_loss(
        self,
        idx: torch.Tensor,
        tgt: torch.Tensor,
        mask: torch.Tensor,
        n_clusters: int = 8,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        """Adaptive softmax loss via AdaptiveSoftmaxHead."""
        if not hasattr(self, "_adaptive_head") or self._adaptive_head is None:
            self._adaptive_head = AdaptiveSoftmaxHead(
                vocab_size=self.c.vocab_size,
                d_model=self.c.d_model,
                n_clusters=n_clusters,
                tied=True,
            )
            self._adaptive_head.set_embeddings(self.emb)
        else:
            if self._adaptive_head.n_clusters != n_clusters:
                del self._adaptive_head
                self._adaptive_head = AdaptiveSoftmaxHead(
                    vocab_size=self.c.vocab_size,
                    d_model=self.c.d_model,
                    n_clusters=n_clusters,
                    tied=True,
                )
                self._adaptive_head.set_embeddings(self.emb)

        h = self.body(idx, mask, use_checkpointing=use_checkpointing).reshape(-1, self.c.d_model)
        t = tgt.reshape(-1)
        loss = self._adaptive_head(h, t)
        aux = self._take_aux()
        return loss if aux is None else loss + self.c.balance_coef * aux
