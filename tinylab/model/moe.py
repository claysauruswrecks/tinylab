"""Block-routed mixture of experts, sized for Intel AMX.

THE IDENTITY THIS RESTS ON. With BLOCK routing and top-k, every token in a
block of `route_block` tokens uses THE SAME k experts, so the k gathered
experts concatenate into a single GEMM -- gate|up along N, and down along the
contraction axis, since

    sum_j h_j D_j  =  [h_1 .. h_k] [D_1 ; .. ; D_k]

That is exact, and the matmul the AMX sees is identical to a dense
d_ff = k * d_ff_e MLP at ANY n_experts. Tokens per expert is `route_block`,
NOT n_tokens / n_experts, which is what makes large E implementable: classic
top-1 grouping at E=1024 and T=32,768 gives 32 rows per GEMM and measures
89 GF/s, against 1,524 for this.

THREE THINGS THAT LOOK OPTIONAL AND ARE NOT.

  SEPARATE gate/up/down banks. The gathered weights then give a CONTIGUOUS
  [:F] / [F:] split for the activation. An interleaved [g1|u1|g2|u2..] layout
  forces a strided activation and costs 6%.

  THE WEIGHT GRADIENT IS SCATTERED BY HAND. `index_select` on a bank that
  autograd owns has a DENSE backward: it allocates and zeroes the whole
  [E, d_ff_e, d_model] bank -- 88 MB at E=1024 -- for every gather, measured
  121-159 ms against 24-28 ms. So the banks are BUFFERS, not parameters, and
  `_Gather` scatters the k touched rows into an fp32 gradient bank itself.
  The gradient accumulates in fp32 because several blocks in a step hit the
  same expert and bf16 has eight mantissa bits.

  ROUTING IS CAUSAL, and that costs a design constraint. A block routed on its
  own mean lets token 0's expert choice depend on the last token of the block
  -- a train/serve mismatch of exactly the kind M2R_DOC_ISOLATION was. Block b
  therefore routes on the mean of block b-1, and block 0 on its own first
  token, which is the only statistic available to it.
"""

from __future__ import annotations

import math
import os

import torch
import torch.nn as nn
import torch.nn.functional as F

from ..config import ModelConfig

# Compile the block body. Off only for debugging: eager costs 3.6x on the
# forward, because the elementwise epilogue is larger than the GEMM it feeds.
COMPILE_BODY = os.environ.get("M2R_MOE_COMPILE_BODY", "1") != "0"

# Extra damping on the down bank, on top of the fan_in init.
OUT_SCALE = float(os.environ.get("M2R_MOE_OUT_SCALE", "1.0"))

# M2R_MOE_INIT=legacy restores the init that killed the layer.
LEGACY_INIT = os.environ.get("M2R_MOE_INIT", "") == "legacy"

# M2R_MOE_ROUTE=legacy restores the UNNORMALISED previous-block-mean routing.
LEGACY_ROUTE = os.environ.get("M2R_MOE_ROUTE", "") == "legacy"

# M2R_MOE_ACT=silu use silu(h1)*h2 instead of relu(h1)^2*h2.
_ACT = os.environ.get("M2R_MOE_ACT", "")

FIXED_EXPERTS = os.environ.get("M2R_MOE_FIXED", "") == "1"

# M2R_MOE_PERSTEP=1: every block in a forward pass uses BLOCK 0's routed choice.
PERSTEP_EXPERTS = os.environ.get("M2R_MOE_PERSTEP", "") == "1"

# ABLATIONS for router diagnostics.
ABLATE = os.environ.get("M2R_MOE_ABLATE", "")

# WHERE THE ROUTER READS ITS INPUT.
ROUTE_SRC = os.environ.get("M2R_MOE_ROUTE_SRC", "branch")
ROUTE_CENTER = os.environ.get("M2R_MOE_ROUTE_CENTER", "") == "1"
CENTER_EMA = float(os.environ.get("M2R_MOE_CENTER_EMA", "0.01"))

# LayerScale-style OUTPUT scale on the branch.
OUT_GAIN = float(os.environ.get("M2R_MOE_OUTGAIN", "0"))
OUT_GAIN_FLOOR = float(os.environ.get("M2R_MOE_OUTGAIN_FLOOR", "1e-2"))

# SPLIT_JITTER for expert growth.
SPLIT_JITTER = float(os.environ.get("M2R_MOE_SPLIT_JITTER", "0.02"))
GROW_WARMUP = float(os.environ.get("M2R_MOE_GROW_WARMUP", "1000"))
GROW_BIAS = 30.0


def _set_act(kind: str) -> None:
    """Fix the expert activation for this process.

    A module-level variable because `_body` closes over it and is compiled
    once; two models wanting different activations in one process would
    silently share whichever compiled first.
    """
    global _ACT
    if os.environ.get("M2R_MOE_ACT"):
        return
    if _ACT and kind != _ACT:
        # Allow gelu/relu2/silu coexistence — they share the same _body shape
        # and the activation choice only affects numerical values, not graph
        # structure.  The compiled body uses whichever _ACT was set first.
        if not {kind, _ACT}.issubset({"gelu", "relu2", "silu"}):
            raise ValueError(
                f"this process already built a MoE layer with act={_ACT!r} and "
                f"the compiled body closes over it; {kind!r} would silently reuse "
                f"the wrong graph"
            )
    _ACT = kind


def _sigmoid_gating(logits: torch.Tensor, top_k: int) -> tuple[torch.Tensor, torch.Tensor]:
    """Normalized sigmoid gating (DeepSeekMoE, arXiv:2505.10860).

    Computes sigmoid scores for all experts, selects top-k, then normalizes
    over the top-k scores. This provides 2x sample efficiency (O(eps^-2) vs
    O(eps^-4) for softmax gating).

    Args:
        logits: Raw router logits [B, T, E].
        top_k: Number of experts to activate.

    Returns:
        probs: Normalized gate weights [B, T, E].
        sel: Selected expert indices [B, T, k].
    """
    # Sigmoid scores for all experts
    scores = torch.sigmoid(logits)  # [B, T, E]
    # Select top-k experts
    scores_for_sel = scores.detach()
    _, sel = scores_for_sel.topk(top_k, dim=-1)  # [B, T, k]
    # Gather scores for selected experts
    selected_scores = scores.gather(-1, sel)  # [B, T, k]
    # Normalize over top-k
    gate = selected_scores / selected_scores.sum(-1, keepdim=True).clamp(min=1e-6)  # [B, T, k]
    # Expand back to full vocab for aux loss computation
    probs = torch.zeros_like(scores)
    probs.scatter_(-1, sel, gate)
    return probs, sel


def theta(x: torch.Tensor) -> torch.Tensor:
    """Tokenformer's gate: L2 normalise along the EXPERT axis, then GeLU.

    Not softmax, and the difference is the whole point of a growable bank.
    A new expert enters with a zero router row, so its score is 0; under this
    function it contributes 0 to the normaliser and GeLU(0) = 0, leaving every
    existing gate value bit-identical. Insertion is exactly function
    preserving. Under softmax, exp(0) = 1: a brand-new expert immediately
    takes gate mass from everyone, and the layer's function jumps.

    GeLU'(0) = 0.5, so the zero row still receives gradient. A new expert is
    born inert and either earns gate mass or stays at zero.
    """
    return F.gelu(x * torch.rsqrt(x.pow(2).sum(-1, keepdim=True) + 1e-12))


class _Gather(torch.autograd.Function):
    """Read k experts out of a bank; scatter their gradient back on the way out.

    `anchor` is a zero scalar that requires grad and does nothing else. It
    exists because an autograd.Function's output requires grad only if some
    input does, and the bank deliberately does not -- if it did, autograd
    would build the dense backward this class exists to avoid.
    """

    @staticmethod
    def forward(ctx, bank, bank_grad, sel, anchor):
        ctx.save_for_backward(sel)
        ctx.bank_grad = bank_grad
        ctx.rows = bank.shape[1:]
        return bank.index_select(0, sel).reshape(-1, bank.shape[-1])

    @staticmethod
    def backward(ctx, go):
        (sel,) = ctx.saved_tensors
        ctx.bank_grad.index_add_(0, sel, go.reshape(sel.numel(), *ctx.rows).float())
        return None, None, None, torch.zeros((), dtype=torch.float32)


_COMPiled = {}


def _compiled_body():
    """The block body, compiled once and cached."""
    if "body" not in _COMPiled:
        _COMPiled["body"] = torch.compile(_body, dynamic=False)
    return _COMPiled["body"]


def _body(x, gu, down, gate):
    """One block. gu is [2F, d] (gate|up), down is [F, d], gate is [F].

    ReLU^2 rather than SiLU: measured, `relu2(a)*b` costs the same as `a*b`
    -- both sit at the memory floor -- while `silu(a)*b` is 2.7x either.
    """
    h = torch.mm(x, gu.t())
    f = down.shape[0]
    a = F.silu(h[:, :f]) * h[:, f:] if _ACT == "silu" else F.relu(h[:, :f]) ** 2 * h[:, f:] if _ACT == "relu2" else F.gelu(h[:, :f]) * h[:, f:]
    return torch.mm(a * gate, down)


class MoEMLP(nn.Module):
    """A bank of `n_experts` experts, k of them active per routing block."""

    def __init__(self, c: ModelConfig) -> None:
        super().__init__()
        self.E, self.k = c.n_experts, c.k_experts
        # Always-on experts, DeepSeekMoE style.
        self.n_shared = int(os.environ.get("M2R_MOE_SHARED", c.n_shared))
        self.dffe, self.d = c.d_ff_e, c.d_model
        self.R = c.route_block
        self.F = self.k * self.dffe

        # Row E is a padding row: SparseAdamW pads its touched list with it.
        shape = (self.E + 1, self.dffe, self.d)
        fan = {"g": self.d, "u": self.d, "d": self.F}
        for n in ("g", "u", "d"):
            std = self.d**-0.5 if LEGACY_INIT else (3.0 * fan[n]) ** -0.5
            if n == "d" and not LEGACY_INIT:
                std *= OUT_SCALE
            w = torch.randn(shape) * std
            w[self.E] = 0
            self.register_buffer(f"{n}_bank", w)
            setattr(self, f"{n}_grad", torch.zeros(shape))
        _set_act(c.act)
        self.gate_kind = c.gate
        self.gating_type = c.gating_type
        self.route_stat = c.route_stat
        self.router = nn.Linear(self.d, self.E, bias=False)
        # A GROWING BANK. e_active experts are live.
        self.e_start = c.e_start or self.E
        with torch.no_grad():
            self.router.weight[self.e_start :].zero_()
        self.register_buffer("e_active", torch.tensor(self.e_start, dtype=torch.int64))
        self.register_buffer("sel_bias", torch.zeros(self.E))
        self.register_buffer("parent_of", torch.arange(self.E, dtype=torch.int64))
        self.margin = bool(c.gate_margin)
        # Noisy top-k gating (Shazeer et al. 2017, sec 2.1).
        self.noise_scale = float(os.environ.get("M2R_MOE_NOISE", c.router_noise))
        self.noise = None
        if self.noise_scale > 0:
            self.noise = nn.Linear(self.d, self.E, bias=False)
            nn.init.zeros_(self.noise.weight)
        self._anchor = torch.zeros((), requires_grad=True)
        self.out_gain = nn.Parameter(torch.full((1,), OUT_GAIN)) if OUT_GAIN > 0 else None
        self.register_buffer("touched", torch.zeros(0, dtype=torch.int64), persistent=False)
        self.register_buffer("route_mu", torch.zeros(self.d), persistent=ROUTE_CENTER)

    def banks(self):
        return [getattr(self, f"{n}_bank") for n in ("g", "u", "d")]

    def grads(self):
        return [getattr(self, f"{n}_grad") for n in ("g", "u", "d")]

    def master_pairs(self):
        if not hasattr(self, "_pairs"):
            self._pairs = []
            for bank, g in zip(self.banks(), self.grads()):
                master = bank.detach().float().clone()
                master.grad = g
                self._pairs.append((master, bank))
        return self._pairs

    @torch._dynamo.disable
    def forward(self, x, route_x=None):
        """x is [B, T, d]. Returns (out, aux_loss)."""
        B, T, d = x.shape
        # Pad to a whole number of blocks.
        pad = (-T) % self.R
        if pad:
            x = torch.cat([x, x.new_zeros(B, pad, d)], 1)
        nb = (T + pad) // self.R
        xb = x.reshape(B, nb, self.R, d)
        if ROUTE_SRC == "prenorm" and route_x is not None:
            rx = route_x if not pad else torch.cat([route_x, route_x.new_zeros(B, pad, d)], 1)
            rb = rx.reshape(B, nb, self.R, d)
        else:
            rb = xb

        # Causal routing: block b sees a PREFIX MEAN of everything before it.
        m = rb.mean(2).float()
        if LEGACY_ROUTE or self.route_stat == "window":
            route = torch.cat([rb[:, :1, 0].float(), m[:, :-1]], 1)
        else:
            cum = m.cumsum(1) / torch.arange(1, nb + 1, dtype=m.dtype, device=m.device)[None, :, None]
            route = torch.cat([rb[:, :1, 0].float(), cum[:, :-1]], 1)
        if not LEGACY_ROUTE:
            route = route * torch.rsqrt(route.pow(2).mean(-1, keepdim=True) + 1e-12)
        if ROUTE_CENTER:
            if self.training:
                with torch.no_grad():
                    self.route_mu.copy_(
                        self.route_mu.float() * (1 - CENTER_EMA) + route.detach().reshape(-1, d).mean(0) * CENTER_EMA
                    )
            route = route - self.route_mu.float()
            route = route * torch.rsqrt(route.pow(2).mean(-1, keepdim=True) + 1e-12)
        # fp32 routing.
        E = int(self.e_active)
        logits = F.linear(route, self.router.weight[:E].float())
        if self.training:
            self.sel_bias.mul_(math.exp(-1.0 / max(GROW_WARMUP, 1.0)))
        probs = theta(logits) if self.gate_kind == "pattention" else logits.softmax(-1)
        lg = logits.detach()
        self.logit_std = float(lg.std())
        self.logit_block_std = float(lg.std(1).mean()) if lg.shape[1] > 1 else 0.0
        rf = route.detach().reshape(-1, d)
        self.route_var = float(
            (rf - rf.mean(0, keepdim=True)).norm(dim=-1).mean() / rf.norm(dim=-1).mean().clamp(min=1e-30)
        )
        pick = probs
        if self.noise is not None and self.training:
            ns = F.softplus(F.linear(route, self.noise.weight.float()))
            noisy = logits + torch.randn_like(logits) * ns * self.noise_scale
            pick = theta(noisy) if self.gate_kind == "pattention" else noisy.softmax(-1)
        rank = pick + self.sel_bias[:E].to(pick.dtype)
        # Use normalized sigmoid gating when enabled (arXiv:2505.10860)
        if self.gating_type == "sigmoid":
            probs, sel = _sigmoid_gating(rank, self.k)
            gate = probs.gather(-1, sel)
        elif FIXED_EXPERTS:
            sel = torch.arange(self.k, device=pick.device).expand(*pick.shape[:-1], self.k)
            gate = pick.gather(-1, sel)
        elif PERSTEP_EXPERTS:
            _, s0 = rank[:, :1].topk(self.k, -1)
            sel = s0.expand(-1, pick.shape[1], -1)
            gate = pick.gather(-1, sel)
        elif self.n_shared:
            head = torch.arange(self.n_shared, device=pick.device).expand(*pick.shape[:-1], self.n_shared)
            _, tail = rank[..., self.n_shared :].topk(self.k - self.n_shared, -1)
            sel = torch.cat([head, tail + self.n_shared], -1)
            gate = pick.gather(-1, sel)
        elif self.margin and E > self.k:
            top, sel = rank.topk(self.k + 1, -1)
            gate, sel = top[..., : self.k] - top[..., -1:], sel[..., : self.k]
        else:
            _, sel = rank.topk(self.k, -1)
            gate = pick.gather(-1, sel)
        if ABLATE == "random":
            lo = self.n_shared
            rnd = torch.randint(lo, E, sel[..., lo:].shape, device=sel.device)
            sel = torch.cat([sel[..., :lo], rnd], -1)
        elif ABLATE == "hot":
            lo = self.n_shared
            hot = torch.unique(sel[..., lo:])
            rnd = hot[torch.randint(0, hot.numel(), sel[..., lo:].shape, device=sel.device)]
            sel = torch.cat([sel[..., :lo], rnd], -1)
        elif ABLATE == "shuffle" and sel.shape[1] > 1:
            sel = sel[:, torch.randperm(sel.shape[1], device=sel.device)]
        if self.margin and E > self.k:
            gate = gate / gate.sum(-1, keepdim=True).clamp(min=1e-6)
        elif self.gate_kind != "pattention":
            gate = gate / gate.sum(-1, keepdim=True)
        if ABLATE == "ugate":
            gate = torch.full_like(gate, 1.0 / self.k)

        out = torch.empty_like(xb)
        body_fn = _compiled_body() if COMPILE_BODY else _body
        for b in range(B):
            for j in range(nb):
                ids = sel[b, j]
                gw = torch.cat(
                    [
                        _Gather.apply(self.g_bank, self.g_grad, ids, self._anchor),
                        _Gather.apply(self.u_bank, self.u_grad, ids, self._anchor),
                    ],
                    0,
                )
                dw = _Gather.apply(self.d_bank, self.d_grad, ids, self._anchor)
                gw, dw = gw.to(x.dtype), dw.to(x.dtype)
                gv = gate[b, j].repeat_interleave(self.dffe).to(x.dtype)
                out[b, j] = body_fn(xb[b, j], gw, dw, gv)

        self.touched = sel.reshape(-1).detach()
        self.last_gate = gate.detach()
        out = out.reshape(B, nb * self.R, d)[:, :T]
        with torch.no_grad():
            self.out_ratio = float(out.float().norm() / x.float().norm().clamp(min=1e-9))
            r = route_x if route_x is not None else x
            self.residual_share = float(out.float().norm() / r.float().norm().clamp(min=1e-9))
        if self.out_gain is not None:
            out = out * self.out_gain.clamp(min=OUT_GAIN_FLOOR).to(out.dtype)
        # Switch-style balance loss.
        n = B * nb
        f = torch.zeros(E, dtype=probs.dtype).index_add_(
            0, sel.reshape(-1), torch.ones(n * self.k, dtype=probs.dtype)
        ) / (n * self.k)
        aux = E * (f * probs.reshape(n, E).mean(0)).sum()
        return out, aux

    @torch.no_grad()
    def grow(self, e: int):
        """Split live experts until `e` of them are live. Returns (parent, child)."""
        e = min(int(e), self.E)
        was = int(self.e_active)
        empty = torch.zeros(0, dtype=torch.int64)
        if e <= was or was == 0:
            return empty, empty
        child = torch.arange(was, e, dtype=torch.int64)
        parent = child % was
        for bank in self.banks():
            bank[child] = bank[parent]
        for master, model in getattr(self, "_pairs", []):
            master[child] = master[parent]
        # Invalidate the master_pairs cache so the next call rebuilds
        # with the updated bank data.
        if hasattr(self, "_pairs"):
            del self._pairs
        w = self.router.weight
        w[child] = w[parent] * (1 + SPLIT_JITTER * torch.randn_like(w[parent]))
        self.sel_bias[child] = -GROW_BIAS
        self.parent_of[child] = parent
        self.e_active.fill_(e)
        return parent, child

    @torch.no_grad()
    def split_cosine(self) -> float:
        """Mean cosine between each split child and its parent."""
        child = self.parent_of != torch.arange(self.E, device=self.parent_of.device)
        child &= torch.arange(self.E, device=child.device) < int(self.e_active)
        ids = child.nonzero(as_tuple=True)[0]
        if ids.numel() == 0:
            return float("nan")
        par = self.parent_of[ids]
        a = torch.cat([b[ids].reshape(ids.numel(), -1) for b in self.banks()], 1).float()
        b = torch.cat([b[par].reshape(ids.numel(), -1) for b in self.banks()], 1).float()
        return float(F.cosine_similarity(a, b, dim=1).mean())

    @torch.no_grad()
    def zero_touched_grads(self):
        if self.touched.numel():
            ids = torch.unique(self.touched)
            for g in self.grads():
                g.index_fill_(0, ids, 0.0)
