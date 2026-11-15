"""composition_ablation_bench — Compare CompositionV1 vs V2 and ablation variants.

Tests the following models with identical config:
  - composition_v1: Old simple design (commit 51981a9)
      No anchor, no re-inject, no scale expert, n_rounds=1, n_blocks=1
  - composition_v2: Current full design (commit bbbcedb)
      Anchor + re-inject + scale expert, n_rounds=3, n_looped=n_layers-1
  - composition_v2_noround: V2 with n_rounds=1 (fewer forward passes)
  - composition_v2_noreinject: V2 without boundary operator re-injection
  - composition_v2_noscale: V2 without learned scale expert (scale=1.0)
  - composition_v2_noanchor: V2 without layer 0 anchor (all blocks looped)

Usage:
    python -m tinylab.bench.suites.composition_ablation_bench

Output:
    tinylab/bench/suites/composition_ablation_results.csv
"""

from __future__ import annotations

import csv
import os
import time
from pathlib import Path
from typing import Any

import torch
import torch.nn as nn
import torch.nn.functional as F

from ...config import ModelConfig
from ...model.core import Block
from ...model.mlp import RMSNorm
from ...model.mor_router import MoRRouter
from ...model.swa import doc_ids, DOC_ISOLATION

# Pin random seed for reproducibility
torch.manual_seed(42)

# Output location
OUTPUT_DIR = Path(__file__).resolve().parent
CSV_PATH = OUTPUT_DIR / "composition_ablation_results.csv"


# ====================================================================== #
#  CompositionV1 — old simple design (commit 51981a9)                    #
# ====================================================================== #

class CompositionV1(nn.Module):
    """Old composition model: no anchor, no re-inject, no scale expert.

    Architecture:
        x -> embedding -> [n_rounds of: router -> blocks -> depth_scale] -> norm

    At each round:
        1. MoRRouter assigns per-token depth {1, 2, 4, 8, ...}
        2. Process blocks; tokens with depth <= round_i are frozen
        3. Residual: h = h + depth_scale * block_out

    Args:
        c: ModelConfig.
        n_rounds: Number of depth-loop iterations (default 1).
        n_experts: Number of depth levels in the router (default 2).
        depth_scale: DeepLoop residual scaling factor (default 1.0).
        n_blocks: Number of blocks processed per round (default 1).
    """

    def __init__(
        self,
        c: ModelConfig,
        n_rounds: int = 1,
        n_experts: int = 2,
        depth_scale: float = 1.0,
        n_blocks: int = 1,
    ) -> None:
        super().__init__()
        self.c = c
        self.n_rounds = n_rounds
        self.n_experts = n_experts
        self.depth_scale = depth_scale
        self.n_blocks = n_blocks

        # Embedding
        self._emb = nn.Parameter(torch.randn(c.vocab_size, c.d_model) * (c.d_model**-0.5))

        # Build blocks: swa only (no nope in v1)
        effective_types = ["swa"] * n_blocks
        self.blocks = nn.ModuleList(
            Block(c, k) for k in effective_types
        )

        # MoR router (no scale expert in v1)
        self.router = MoRRouter(
            d_model=c.d_model,
            n_levels=n_experts,
            scale_range=None,  # No scale expert
        )

        # Final norm
        self.nf = RMSNorm(c.d_model, c.rms_eps)
        if c.logit_bias != "none":
            self.register_buffer("logit_bias", torch.zeros(c.vocab_size))
        else:
            self.logit_bias = None

    @property
    def emb(self) -> nn.Parameter:
        return self._emb

    def flat_bias(self) -> Any:
        if self.c.logit_bias == "none":
            return None
        return self.logit_bias.detach()

    def tied_logits(self, hidden: torch.Tensor) -> torch.Tensor:
        b = self.flat_bias()
        out = hidden @ self._emb.t()
        if b is not None:
            out = out + b
        return out

    def body(
        self,
        idx: torch.Tensor,
        mask: torch.Tensor,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        doc = doc_ids(idx) if DOC_ISOLATION else None
        x = self._emb[idx]  # [B, T, d_model]

        for round_i in range(self.n_rounds):
            # MoR router: assign per-token recursion depth
            token_depth = self.router.assign(x)  # [B, T]

            # Process through each block in this round
            for block in self.blocks:
                if use_checkpointing:
                    block_out = torch.utils.checkpoint.checkpoint(
                        block, x, mask, doc, use_reentrant=False
                    )
                else:
                    block_out = block(x, mask, doc)

                # MoR gating: tokens whose depth <= round_i are frozen
                active = (token_depth > round_i).unsqueeze(-1)
                block_out = torch.where(active, block_out, x)

                # DeepLoop scaling
                if self.depth_scale != 1.0:
                    x = x + self.depth_scale * block_out
                else:
                    x = x + block_out

        return self.nf(x)

    def full_loss(
        self,
        idx: torch.Tensor,
        tgt: torch.Tensor,
        mask: torch.Tensor,
        loss_mask: Any = None,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        h = self.body(idx, mask, use_checkpointing=use_checkpointing)
        t = tgt[:, -1].reshape(-1)
        logits = self.tied_logits(h[:, -1, :])

        if loss_mask is None:
            return F.cross_entropy(logits, t)
        w = loss_mask[:, -1].to(h.dtype)
        nll = F.cross_entropy(logits, t, reduction="none")
        return (nll * w).sum() / w.sum().clamp(min=1.0)

    loss = full_loss

    def enable_compile(self, mode: str = "reduce-overhead") -> None:
        self._compiled_loss_fn = torch.compile(
            self.compiled_loss, mode=mode, dynamic=False,
        )

    def compiled_loss(
        self,
        idx: torch.Tensor,
        tgt: torch.Tensor,
        mask: torch.Tensor,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        h = self.body(idx, mask, use_checkpointing=use_checkpointing)
        t = tgt[:, -1].reshape(-1)
        logits = self.tied_logits(h[:, -1, :]).float()
        return F.cross_entropy(logits, t)

    def stored_params(self) -> int:
        d = self.c.d_model
        vocab = self.c.vocab_size
        nb = self.n_blocks
        ff = self.c.d_ff

        emb = vocab * d
        norms = (2 * nb + 1) * d
        mlp = 3 * d * ff

        qh = self.c.q_heads
        kvh = self.c.kv_heads
        dh = self.c.d_head
        swa_cost = (
            d * qh * dh
            + 2 * d * kvh * dh
            + qh * dh * d
        )
        blocks_total = nb * (swa_cost + mlp)

        # MoR router: no scale expert in v1
        router_params = d * self.n_experts + self.n_experts

        bias = vocab if self.c.logit_bias != "none" else 0
        return emb + norms + blocks_total + router_params + bias


# ====================================================================== #
#  CompositionV2 variants                                                 #
# ====================================================================== #

class CompositionV2Base(nn.Module):
    """Base for all V2 variants. Shares constructor and parameter counting."""

    def __init__(
        self,
        c: ModelConfig,
        n_rounds: int = 3,
        n_experts: int = 3,
        re_inject: bool = True,
        nope_layers: int = 0,
    ) -> None:
        super().__init__()
        self.c = c
        self.n_rounds = n_rounds
        self.n_experts = n_experts
        self.re_inject = re_inject

        assert n_experts <= n_rounds, f"n_experts ({n_experts}) must be <= n_rounds ({n_rounds})"
        assert c.n_layers >= 3, f"CompositionModel requires n_layers >= 3, got {c.n_layers}"

        # Build physical layers: layer 0 (anchor) + layers 1..N-1 (looped)
        self.n_blocks = c.n_layers
        nope_count = min(nope_layers, 1)
        effective_types = ["nope"] * nope_count + ["swa"] * (c.n_layers - nope_count)

        self.blocks = nn.ModuleList(
            Block(c, k) for k in effective_types
        )

        # Layer 0 is the anchor (never looped)
        self.layer0 = self.blocks[0]
        self.looped_blocks = self.blocks[1:]

        # DeepLoop scalars
        self.n_looped = c.n_layers - 1
        self.N = self.n_looped * n_rounds
        self.alpha = math.sqrt(2 * self.N)
        # Q Labs boundary operator: learnable re-injection scale
        self.alpha_reinject = nn.Parameter(torch.tensor(1.0 / math.sqrt(8 * self.N)))

        # MoR router with learned scale expert
        self.router = MoRRouter(
            d_model=c.d_model,
            n_levels=n_experts,
            scale_range=(0.0, 1.0),
        )

        # Embedding
        self._emb = nn.Parameter(torch.randn(c.vocab_size, c.d_model) * (c.d_model**-0.5))

        # Final norm
        self.nf = RMSNorm(c.d_model, c.rms_eps)
        if c.logit_bias != "none":
            self.register_buffer("logit_bias", torch.zeros(c.vocab_size))
        else:
            self.logit_bias = None

    @property
    def emb(self) -> nn.Parameter:
        return self._emb

    def flat_bias(self) -> Any:
        if self.c.logit_bias == "none":
            return None
        return self.logit_bias.detach()

    def tied_logits(self, hidden: torch.Tensor) -> torch.Tensor:
        b = self.flat_bias()
        out = hidden @ self._emb.t()
        if b is not None:
            out = out + b
        return out

    def full_loss(
        self,
        idx: torch.Tensor,
        tgt: torch.Tensor,
        mask: torch.Tensor,
        loss_mask: Any = None,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        h = self.body(idx, mask, use_checkpointing=use_checkpointing)
        t = tgt[:, -1].reshape(-1)
        logits = self.tied_logits(h[:, -1, :])

        if loss_mask is None:
            return F.cross_entropy(logits, t)
        w = loss_mask[:, -1].to(h.dtype)
        nll = F.cross_entropy(logits, t, reduction="none")
        return (nll * w).sum() / w.sum().clamp(min=1.0)

    loss = full_loss

    def enable_compile(self, mode: str = "reduce-overhead") -> None:
        self._compiled_loss_fn = torch.compile(
            self.compiled_loss, mode=mode, dynamic=False,
        )

    def compiled_loss(
        self,
        idx: torch.Tensor,
        tgt: torch.Tensor,
        mask: torch.Tensor,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        h = self.body(idx, mask, use_checkpointing=use_checkpointing)
        t = tgt[:, -1].reshape(-1)
        logits = self.tied_logits(h[:, -1, :]).float()
        return F.cross_entropy(logits, t)

    def stored_params(self) -> int:
        d = self.c.d_model
        vocab = self.c.vocab_size
        nb = self.n_blocks
        ff = self.c.d_ff

        emb = vocab * d
        norms = (2 * nb + 1) * d
        mlp = 3 * d * ff

        qh = self.c.q_heads
        kvh = self.c.kv_heads
        dh = self.c.d_head
        swa_cost = (
            d * qh * dh
            + 2 * d * kvh * dh
            + qh * dh * d
        )
        blocks_total = nb * (swa_cost + mlp)

        n_router_heads = self.router.n_levels + (1 if self.router.has_scale else 0)
        router_params = d * n_router_heads + n_router_heads

        bias = vocab if self.c.logit_bias != "none" else 0
        # Q Labs boundary: 1 learnable re-injection scale parameter
        boundary = 1 if self.re_inject else 0
        return emb + norms + blocks_total + router_params + bias + boundary


class CompositionV2(CompositionV2Base):
    """Full V2 design: anchor + re-inject + scale expert + n_rounds=3."""

    def body(
        self,
        idx: torch.Tensor,
        mask: torch.Tensor,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        doc = doc_ids(idx) if DOC_ISOLATION else None
        x = self._emb[idx]

        # Layer 0 anchor
        if use_checkpointing:
            layer0_out = torch.utils.checkpoint.checkpoint(
                self.layer0, x, mask, doc, use_reentrant=False
            )
        else:
            layer0_out = self.layer0(x, mask, doc)

        e = layer0_out if self.re_inject else None
        scale = self.router.get_scale(x)

        for round_i in range(self.n_rounds):
            token_depth = self.router.assign(x)

            for block in self.looped_blocks:
                if use_checkpointing:
                    block_out = torch.utils.checkpoint.checkpoint(
                        block, x, mask, doc, use_reentrant=False
                    )
                else:
                    block_out = block(x, mask, doc)

                active = (token_depth > round_i).unsqueeze(-1)
                block_out = torch.where(active, block_out, x)

                # DeepLoop residual
                x = x * self.alpha + scale.unsqueeze(-1) * block_out
                x = x / (x.pow(2).mean(-1, keepdim=True) + 1e-6).sqrt()

                # Re-injection
                if self.re_inject:
                    h_norm = x / (x.pow(2).mean(-1, keepdim=True) + 1e-6).sqrt()
                    x = h_norm + self.alpha_reinject * e

        return self.nf(x)


class CompositionV2NoReinject(CompositionV2Base):
    """V2 without boundary operator re-injection."""

    def body(
        self,
        idx: torch.Tensor,
        mask: torch.Tensor,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        doc = doc_ids(idx) if DOC_ISOLATION else None
        x = self._emb[idx]

        # Layer 0 anchor (still present)
        if use_checkpointing:
            layer0_out = torch.utils.checkpoint.checkpoint(
                self.layer0, x, mask, doc, use_reentrant=False
            )
        else:
            layer0_out = self.layer0(x, mask, doc)

        # No re-injection
        scale = self.router.get_scale(x)

        for round_i in range(self.n_rounds):
            token_depth = self.router.assign(x)

            for block in self.looped_blocks:
                if use_checkpointing:
                    block_out = torch.utils.checkpoint.checkpoint(
                        block, x, mask, doc, use_reentrant=False
                    )
                else:
                    block_out = block(x, mask, doc)

                active = (token_depth > round_i).unsqueeze(-1)
                block_out = torch.where(active, block_out, x)

                # DeepLoop residual only (no re-injection)
                x = x * self.alpha + scale.unsqueeze(-1) * block_out
                x = x / (x.pow(2).mean(-1, keepdim=True) + 1e-6).sqrt()

        return self.nf(x)


class CompositionV2NoScale(CompositionV2Base):
    """V2 without learned scale expert (scale=1.0)."""

    def __init__(
        self,
        c: ModelConfig,
        n_rounds: int = 3,
        n_experts: int = 3,
        re_inject: bool = True,
        nope_layers: int = 0,
    ) -> None:
        super().__init__(c, n_rounds, n_experts, re_inject, nope_layers)
        # Replace router with one that has no scale expert
        self.router = MoRRouter(
            d_model=c.d_model,
            n_levels=n_experts,
            scale_range=None,  # No scale expert
        )

    def body(
        self,
        idx: torch.Tensor,
        mask: torch.Tensor,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        doc = doc_ids(idx) if DOC_ISOLATION else None
        x = self._emb[idx]

        if use_checkpointing:
            layer0_out = torch.utils.checkpoint.checkpoint(
                self.layer0, x, mask, doc, use_reentrant=False
            )
        else:
            layer0_out = self.layer0(x, mask, doc)

        e = layer0_out if self.re_inject else None
        # No learned scale — use constant 1.0
        scale = torch.ones(x.shape[:2], dtype=x.dtype, device=x.device)

        for round_i in range(self.n_rounds):
            token_depth = self.router.assign(x)

            for block in self.looped_blocks:
                if use_checkpointing:
                    block_out = torch.utils.checkpoint.checkpoint(
                        block, x, mask, doc, use_reentrant=False
                    )
                else:
                    block_out = block(x, mask, doc)

                active = (token_depth > round_i).unsqueeze(-1)
                block_out = torch.where(active, block_out, x)

                x = x * self.alpha + scale.unsqueeze(-1) * block_out
                x = x / (x.pow(2).mean(-1, keepdim=True) + 1e-6).sqrt()

                if self.re_inject:
                    h_norm = x / (x.pow(2).mean(-1, keepdim=True) + 1e-6).sqrt()
                    x = h_norm + self.alpha_reinject * e

        return self.nf(x)


class CompositionV2NoAnchor(CompositionV2Base):
    """V2 without layer 0 anchor — all blocks looped directly."""

    def __init__(
        self,
        c: ModelConfig,
        n_rounds: int = 3,
        n_experts: int = 3,
        re_inject: bool = True,
        nope_layers: int = 0,
    ) -> None:
        super().__init__(c, n_rounds, n_experts, re_inject, nope_layers)
        # No anchor: loop through ALL blocks instead of looped_blocks
        self.looped_blocks = self.blocks  # All blocks are looped

    def body(
        self,
        idx: torch.Tensor,
        mask: torch.Tensor,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        doc = doc_ids(idx) if DOC_ISOLATION else None
        x = self._emb[idx]

        # No layer 0 anchor
        scale = self.router.get_scale(x)

        for round_i in range(self.n_rounds):
            token_depth = self.router.assign(x)

            for block in self.looped_blocks:
                if use_checkpointing:
                    block_out = torch.utils.checkpoint.checkpoint(
                        block, x, mask, doc, use_reentrant=False
                    )
                else:
                    block_out = block(x, mask, doc)

                active = (token_depth > round_i).unsqueeze(-1)
                block_out = torch.where(active, block_out, x)

                x = x * self.alpha + scale.unsqueeze(-1) * block_out
                x = x / (x.pow(2).mean(-1, keepdim=True) + 1e-6).sqrt()

                # No re-injection without anchor
                # (skip re_inject since there's no layer0_out)

        return self.nf(x)


class CompositionV2NoRound(CompositionV2Base):
    """V2 with n_rounds=1 (fewer forward passes)."""

    def __init__(
        self,
        c: ModelConfig,
        n_rounds: int = 1,
        n_experts: int = 1,
        re_inject: bool = True,
        nope_layers: int = 0,
    ) -> None:
        super().__init__(c, n_rounds, n_experts, re_inject, nope_layers)

    def body(
        self,
        idx: torch.Tensor,
        mask: torch.Tensor,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        doc = doc_ids(idx) if DOC_ISOLATION else None
        x = self._emb[idx]

        if use_checkpointing:
            layer0_out = torch.utils.checkpoint.checkpoint(
                self.layer0, x, mask, doc, use_reentrant=False
            )
        else:
            layer0_out = self.layer0(x, mask, doc)

        e = layer0_out if self.re_inject else None
        scale = self.router.get_scale(x)

        for round_i in range(self.n_rounds):
            token_depth = self.router.assign(x)

            for block in self.looped_blocks:
                if use_checkpointing:
                    block_out = torch.utils.checkpoint.checkpoint(
                        block, x, mask, doc, use_reentrant=False
                    )
                else:
                    block_out = block(x, mask, doc)

                active = (token_depth > round_i).unsqueeze(-1)
                block_out = torch.where(active, block_out, x)

                x = x * self.alpha + scale.unsqueeze(-1) * block_out
                x = x / (x.pow(2).mean(-1, keepdim=True) + 1e-6).sqrt()

                if self.re_inject:
                    h_norm = x / (x.pow(2).mean(-1, keepdim=True) + 1e-6).sqrt()
                    x = h_norm + self.alpha_reinject * e

        return self.nf(x)


# ====================================================================== #
#  Benchmark runner                                                       #
# ====================================================================== #

def _safe_forward(model: nn.Module, seq_len: int = 32,
                  mode: str = "off") -> tuple[float, float]:
    """Run a single forward pass and measure time.

    Args:
        model: Model instance.
        seq_len: Sequence length for dummy input.
        mode: "off" = full_loss, "compiled" = compiled_loss method (chunked),
              "torch_compile" = torch.compile(full_loss).

    Returns:
        (forward_time_ms, loss) tuple.
    """
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = model.to(device)
    model.eval()

    B, T = 1, seq_len
    torch.manual_seed(42)
    idx = torch.randint(0, model.c.vocab_size, (B, T), device=device)
    tgt = torch.randint(0, model.c.vocab_size, (B, T), device=device)

    # Build SWA mask (the model's attention module uses chunked SWA, not full causal)
    mask = None

    if mode == "compiled":
        if hasattr(model, "compiled_loss"):
            loss_fn = model.compiled_loss
        else:
            loss_fn = model.full_loss
    elif mode == "torch_compile":
        if hasattr(model, "enable_compile"):
            model.enable_compile("reduce-overhead")
            loss_fn = model._compiled_loss_fn
        else:
            loss_fn = model.full_loss
    else:
        loss_fn = model.full_loss

    # Warmup (2 passes for torch_compile to stabilize)
    try:
        for _ in range(2):
            with torch.no_grad():
                _ = loss_fn(idx, tgt, mask)
    except TypeError:
        for _ in range(2):
            with torch.no_grad():
                _ = loss_fn(idx, tgt, mask, use_checkpointing=False)
    torch.cuda.synchronize() if torch.cuda.is_available() else None

    # Measure
    start = time.perf_counter()
    try:
        with torch.no_grad():
            loss = loss_fn(idx, tgt, mask)
    except TypeError:
        with torch.no_grad():
            loss = loss_fn(idx, tgt, mask, use_checkpointing=False)
    torch.cuda.synchronize() if torch.cuda.is_available() else None
    end = time.perf_counter()

    return (end - start) * 1000, loss.item()


def run_ablation_bench(seq_len: int = 16384) -> list[dict[str, Any]]:
    """Run composition ablation benchmark and return results."""
    # Sweep the same grid parameters as the production config
    # composition: window=64..512, d=64..512, layers=1..3
    configs: list[tuple[str, ModelConfig]] = [
        ("w64-d64-l3", ModelConfig(d_model=64, n_layers=3, d_ff=128, vocab_size=128, q_heads=4, kv_heads=1, d_head=16, window=64)),
        ("w128-d128-l3", ModelConfig(d_model=128, n_layers=3, d_ff=256, vocab_size=128, q_heads=4, kv_heads=1, d_head=32, window=128)),
        ("w256-d256-l3", ModelConfig(d_model=256, n_layers=3, d_ff=512, vocab_size=128, q_heads=4, kv_heads=1, d_head=64, window=256)),
        ("w512-d512-l3", ModelConfig(d_model=512, n_layers=3, d_ff=1024, vocab_size=128, q_heads=8, kv_heads=1, d_head=64, window=512)),
    ]

    model_classes: list[tuple[str, type]] = [
        ("v1", CompositionV1),
        ("v2", CompositionV2),
        ("v2_noround", CompositionV2NoRound),
        ("v2_noreinject", CompositionV2NoReinject),
        ("v2_noscale", CompositionV2NoScale),
        ("v2_noanchor", CompositionV2NoAnchor),
    ]

    results: list[dict[str, Any]] = []

    for cfg_name, cfg in configs:
        for model_name, ModelCls in model_classes:
            # Build instance with appropriate params
            if model_name == "v1":
                model = ModelCls(cfg, n_rounds=1, n_experts=2, depth_scale=1.0, n_blocks=min(cfg.n_layers, 2))
            elif model_name == "v2":
                model = ModelCls(cfg, n_rounds=3, n_experts=3)
            elif model_name == "v2_noround":
                model = ModelCls(cfg, n_rounds=1, n_experts=1)
            else:
                model = ModelCls(cfg, n_rounds=3, n_experts=3)

            # Run with all three compile modes
            for mode in ["off", "compiled", "torch_compile"]:
                fwd_ms, loss = _safe_forward(model, seq_len=seq_len, mode=mode)
                n_params = model.stored_params()

                # Count forward passes per step
                if model_name == "v1":
                    fwd_passes = model.n_rounds * model.n_blocks
                elif model_name == "v2_noanchor":
                    fwd_passes = cfg.n_layers * model.n_rounds
                else:
                    n_looped = max(cfg.n_layers - 1, 1)
                    fwd_passes = 1 + n_looped * model.n_rounds

                row = {
                    "config": cfg_name,
                    "model": model_name,
                    "compile": mode,
                    "d_model": cfg.d_model,
                    "n_layers": cfg.n_layers,
                    "window": cfg.window,
                    "n_params": n_params,
                    "forward_ms": round(fwd_ms, 3),
                    "loss": round(loss, 6),
                    "fwd_passes_per_step": fwd_passes,
                    "n_rounds": model.n_rounds,
                    "seq_len": seq_len,
                }
                results.append(row)
                print(f"{cfg_name:12s} {model_name:16s} compile={mode:14s}  "
                      f"d={cfg.d_model:>4d} l={cfg.n_layers}  "
                      f"params={n_params:>8d}  fwd={fwd_ms:>10.1f}ms  loss={loss:.6f}  passes={fwd_passes}")

    return results


def write_csv(results: list[dict[str, Any]]) -> None:
    """Write results to CSV."""
    fieldnames = ["config", "model", "compile", "d_model", "n_layers", "window", "n_params", "forward_ms", "loss", "fwd_passes_per_step", "n_rounds", "seq_len"]
    with open(CSV_PATH, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in results:
            writer.writerow(row)
    print(f"\nResults written to {CSV_PATH}")


if __name__ == "__main__":
    import math  # needed for V2 classes

    seq_len = int(os.environ.get("SEQ_LEN", "16384"))
    print("=== Composition Ablation Benchmark ===")
    print(f"Sequence length: {seq_len}")
    print(f"Devices: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU'}")
    torch.set_num_threads(os.cpu_count() or 1)
    print(f"Threads: {os.cpu_count()}")
    print()

    results = run_ablation_bench(seq_len)
    write_csv(results)

    print("\nDone.")
