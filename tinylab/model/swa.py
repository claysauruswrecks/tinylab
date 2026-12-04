"""Sliding window attention.

Chunks of `window`, each attending to itself and its predecessor. The
attention is computed in a chunked layout: each chunk attends to itself
and the previous chunk, with causal masking and optional document
isolation. Uses GQA (Grouped Query Attention) via
`enable_gqa=True` in `scaled_dot_product_attention`.
"""

from __future__ import annotations

import os
import torch
import torch.nn as nn
import torch.nn.functional as F

from ..config import ModelConfig
from .rope import rope, rope_with_ntk, rope_with_ntk_by_parts


# Default YaRN factor when extension_mode enables it but yarn_factor is None.
_YARN_DEFAULT_FACTOR = 2.0


def _attn_mask_value(dtype: torch.dtype, device: torch.device) -> torch.Tensor:
    """Return the attention mask fill value for the given dtype.

    Uses -inf for fp32 and a dtype-safe minimum for half-precision types.
    fp16 max is ~65504, so -1e9 overflows to inf.  bf16 max is ~32768.
    """
    if dtype == torch.float16:
        return torch.full((), -65504.0, dtype=dtype, device=device)
    elif dtype == torch.bfloat16:
        return torch.full((), -32768.0, dtype=dtype, device=device)
    else:
        return torch.full((), -1e9, dtype=dtype, device=device)


def _should_apply_yarn(c: ModelConfig, in_grad_context: bool = True) -> bool:
    """Decide whether YaRN RoPE scaling should apply.

    Args:
        c: ModelConfig with extension_mode, yarn_factor, yarn_temp fields.
        in_grad_context: True when inside a training forward pass (no torch.no_grad).

    Returns:
        True when YaRN should be applied in this context.
    """
    mode = getattr(c, "extension_mode", "auto")
    factor = getattr(c, "yarn_factor", None)
    has_factor = factor is not None and factor > 1.0

    if mode == "both":
        return True
    if mode == "training" and in_grad_context:
        return True
    if mode == "inference" and not in_grad_context:
        return True
    # "auto" falls back to config-driven behavior
    return has_factor


# Confine attention to the document a token belongs to.
#
# BOS starts a document (id 1 for this tokenizer), so a cumulative sum of
# (token == BOS) numbers them.
# ON BY DEFAULT since it was measured: +0.19 nats against a matched control.
# Set M2R_DOC_ISOLATION=0 to turn it off.
DOC_ISOLATION = os.environ.get("M2R_DOC_ISOLATION", "1") != "0"
BOS_ID = int(os.environ.get("M2R_BOS_ID", "1"))


def doc_ids(idx: torch.Tensor) -> torch.Tensor:
    """A document index per position, from BOS.

    Args:
        idx: Token indices of shape [B, T].

    Returns:
        Document IDs of shape [B, T], where each position gets a monotonically
        increasing ID starting from 0. A new document begins at each BOS token.
    """
    return (idx == BOS_ID).cumsum(-1)


def swa_mask(
    c: ModelConfig,
    dtype: torch.dtype = torch.float32,
    device: torch.device | str = "cpu",
) -> torch.Tensor:
    """Additive mask for the chunked layout.

    Query t may see key j when j is in the previous chunk or at/before t in
    this one, and within `window`. Returns a [W, 2*W] mask where W is the
    window size.

    The mask encodes the constraint that within a chunk, position i can attend
    to positions j in the range [i, 2W) (self + next chunk), subject to the
    causal constraint i >= j (within the same chunk).
    """
    W = c.window
    i = torch.arange(W, device=device)
    j = torch.arange(2 * W, device=device)
    ok = (i[:, None] + W >= j[None, :]) & (i[:, None] + W - j[None, :] < W)
    return torch.where(
        ok,
        torch.zeros((), dtype=dtype, device=device),
        _attn_mask_value(dtype, torch.device(device) if isinstance(device, str) else device),
    )


def _swa_attention(
    q: torch.Tensor,
    k: torch.Tensor,
    v: torch.Tensor,
    mask: torch.Tensor | None,
    window: int,
) -> torch.Tensor:
    """Sliding window attention with GQA support.

    Uses SDPA with enable_gqa=True so q heads != kv heads works.
    Applies a causal sliding-window mask by materialising a float mask.

    Args:
        q: [B, h, T, dh]
        k: [B, kvh, T, dh]
        v: [B, kvh, T, dh]
        mask: [B, T] float mask (0 = keep, -inf = mask). None = no extra masking.
        window: Sliding window size.

    Returns:
        [B, h, T, dh] attended values.
    """
    B, h, T, dh = q.shape
    kvh = k.shape[1]

    # Build a causal sliding-window mask [B, T, T] where 1=keep, 0=mask.
    # pos_i can attend to pos_j when j >= i - window AND j <= i.
    j = torch.arange(T, device=q.device)  # [T] keys
    i = torch.arange(T, device=q.device)  # [T] queries
    causal = (j[None, :] <= i[:, None]) & (j[None, :] >= i[:, None] - window)  # [T, T]
    causal_f = causal.float()  # [T, T]

    # Broadcast to [B, T, T] and combine with optional mask
    attn_mask = causal_f[None, :, :]  # [1, T, T]
    if mask is not None:
        # mask is [B, T] — we need [B, T, T] where mask[b, t] applies to column t
        attn_mask = torch.logical_and(attn_mask.bool(), mask[:, None, :].bool())  # [B, T, T]

    # SDPA handles GQA natively with enable_gqa=True
    out = F.scaled_dot_product_attention(
        q,
        k,
        v,
        attn_mask=attn_mask if attn_mask is not None else None,
        scale=dh**-0.5,
        enable_gqa=True,
    )
    return out  # [B, h, T, dh]


class SlidingWindowAttention(nn.Module):
    """Chunks of `window`, each attending to itself and its predecessor.

    Each chunk of size `window` attends to itself and the previous chunk.
    Uses grouped query attention (GQA) via `enable_gqa=True` to share keys
    and values across query heads, reducing memory and compute.

    Constructor:
        c: ModelConfig with window, q_heads, kv_heads, d_head, d_model.

    Forward:
        x: [B, T, d_model] — must be a multiple of window.
        mask: [1, W, 2*W] — additive causal mask for cross-chunk attention.
        doc: [B, T] — optional document IDs for document isolation.

    Returns:
        Output of shape [B, T, d_model].
    """

    def __init__(self, c: ModelConfig) -> None:
        super().__init__()
        self.c = c
        self.wq = nn.Linear(c.d_model, c.q_heads * c.d_head, bias=False)
        self.wk = nn.Linear(c.d_model, c.kv_heads * c.d_head, bias=False)
        self.wv = nn.Linear(c.d_model, c.kv_heads * c.d_head, bias=False)
        self.wo = nn.Linear(c.q_heads * c.d_head, c.d_model, bias=False)

    def forward(
        self,
        x: torch.Tensor,
        mask: torch.Tensor,
        doc: torch.Tensor | None = None,
    ) -> torch.Tensor:
        c = self.c
        B, T, _ = x.shape
        W = min(c.window, T)
        if T % W:
            raise ValueError(f"sequence length {T} must be a multiple of window {W}")
        nc = T // W
        dev = x.device

        # Query: [B, nc, W, q_heads, d_head] -> [B, nc, q_heads, W, d_head]
        q = self.wq(x).reshape(B, nc, W, c.q_heads, c.d_head).permute(0, 1, 3, 2, 4)
        pos_q = torch.arange(W, 2 * W, device=dev)
        if c.rope_window is not None:
            pos_q = pos_q % c.rope_window
        # YaRN context extension: route to selected rope function by yarn_mode
        if _should_apply_yarn(c, in_grad_context=True):
            yarn_factor = getattr(c, "yarn_factor", None) or _YARN_DEFAULT_FACTOR
            mode = getattr(c, "yarn_mode", "ntk")
            if mode == "ntk_by_parts":
                q = rope_with_ntk_by_parts(q, pos_q, c.rope_base, c.rope_window, yarn_factor)
            else:
                q = rope_with_ntk(q, pos_q, c.rope_base, c.rope_window, yarn_factor)
        else:
            q = rope(q, pos_q, c.rope_base)

        def split(t: torch.Tensor) -> torch.Tensor:
            """Reshape key/value to [B, nc, W, kv_heads, d_head] -> [B, nc, kv_heads, W, d_head].

            NOT expanded to q_heads. .expand() gives a non-contiguous view
            that the later cat and reshape must materialise, duplicating K
            and V to undo the very sharing GQA exists to provide. SDPA
            broadcasts internally with enable_gqa: measured 1.14x.
            """
            return t.reshape(B, nc, W, c.kv_heads, c.d_head).permute(0, 1, 3, 2, 4)

        kc, vc = split(self.wk(x)), split(self.wv(x))
        pos_cur = torch.arange(W, 2 * W, device=dev)
        pos_prev = torch.arange(0, W, device=dev)
        if c.rope_window is not None:
            pos_cur = pos_cur % c.rope_window
            pos_prev = pos_prev % c.rope_window
        # YaRN context extension: route to selected rope function by yarn_mode
        if _should_apply_yarn(c, in_grad_context=True):
            yarn_factor = getattr(c, "yarn_factor", None) or _YARN_DEFAULT_FACTOR
            mode = getattr(c, "yarn_mode", "ntk")
            if mode == "ntk_by_parts":
                k_cur = rope_with_ntk_by_parts(kc, pos_cur, c.rope_base, c.rope_window, yarn_factor)
                k_prev = rope_with_ntk_by_parts(kc, pos_prev, c.rope_base, c.rope_window, yarn_factor)
            else:
                k_cur = rope_with_ntk(kc, pos_cur, c.rope_base, c.rope_window, yarn_factor)
                k_prev = rope_with_ntk(kc, pos_prev, c.rope_base, c.rope_window, yarn_factor)
        else:
            k_cur = rope(kc, pos_cur, c.rope_base)
            k_prev = rope(kc, pos_prev, c.rope_base)

        # Chunk 0 has no predecessor and attends to itself under a plain causal
        # mask. Handing it a zeros_like predecessor left unmasked slots that
        # score q.0 = 0, entering the softmax with weight 1 and contributing a
        # zero value -- pure denominator, and measured at 48.7% of chunk 0's
        # attention mass. Harmless in training (chunk 0 is 0.8% of a 32k
        # sequence) but a short prompt at inference sits entirely inside it.
        i = torch.arange(W, device=dev)
        causal = torch.where(
            i[:, None] >= i[None, :],
            torch.zeros((), dtype=k_cur.dtype, device=dev),
            _attn_mask_value(k_cur.dtype, dev),
        )
        m0 = causal
        if doc is not None:
            d = doc.reshape(B, nc, W)
            same0 = (d[:, 0][:, :, None] == d[:, 0][:, None, :])[:, None]
            m0 = torch.where(
                same0,
                causal,
                _attn_mask_value(causal.dtype, dev),
            )
        # YaRN temperature scaling: adjust scale so softmax sees scaled logits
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

        if nc > 1:
            kk = torch.cat([k_prev[:, :-1], k_cur[:, 1:]], dim=3)
            vv = torch.cat([vc[:, :-1], vc[:, 1:]], dim=3)
            n = B * (nc - 1)
            # Always use the chunked causal mask; the passed `mask` is [B, T]
            # and cannot be reused as a [W, 2W] chunk mask.  Document isolation
            # is already handled below via `doc` and `same`.
            am = swa_mask(c, q.dtype, dev)
            if doc is not None:
                d = doc.reshape(B, nc, W)
                qd = d[:, 1:]  # [B, nc-1, W]
                kd = torch.cat([d[:, :-1], d[:, 1:]], dim=2)  # [B, nc-1, 2W]
                same = qd[:, :, :, None] == kd[:, :, None, :]
                am = torch.where(
                    same.reshape(n, 1, W, 2 * W),
                    am,
                    _attn_mask_value(am.dtype, dev),
                )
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
            orest = orest.reshape(B, nc - 1, c.q_heads, W, c.d_head)
            o = torch.cat([o0[:, None], orest], dim=1)
        else:
            o = o0[:, None]

        o = o.permute(0, 1, 3, 2, 4)
        return self.wo(o.reshape(B, T, c.q_heads * c.d_head))
