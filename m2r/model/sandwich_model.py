"""SandwichModel — prelude/core/coda architecture.

Architecture: [prelude layers] -> [core: R repeated LoopBlocks] -> [coda layers]

- Prelude: unique SWA blocks (embed tokens to latent space)
- Core: N shared SWA blocks wrapped in a single LoopBlock with R iterations
- Coda: unique SWA blocks (read final state, produce logits)

Constructor:
    SandwichModel(c, prelude_layers=2, core_blocks=4, R=4, coda_layers=2)

The prelude embeds x -> e; coda reads s_R -> logits.
Re-injection is handled by LoopBlock.

Phase 4 — Randomized training depth:
    depth_sampler: samples R at training time for variable loop depth.
    early_exit: adaptive termination based on hidden-state convergence.
"""
from __future__ import annotations

import math
from typing import List, Optional, Tuple

import torch
import torch.nn as nn
import torch.nn.functional as F

from ..config import ModelConfig
from .core import Block
from .loop_block import LoopBlock
from .mor_router import MoRRouter
from .mlp import RMSNorm
from .swa import swa_mask, doc_ids, DOC_ISOLATION


class _CoreBlockWrapper(nn.Module):
    """Applies a list of Block instances sequentially.

    Serves as the inner_block for LoopBlock: each loop step feeds
    through all core_blocks before returning to the next iteration.
    Exposes the first block's n1 for LoopBlock's DeepLoop scaling.
    """

    def __init__(self, blocks: nn.ModuleList) -> None:
        super().__init__()
        self.blocks = blocks

    @property
    def n1(self) -> nn.Module:
        """Delegate to the first block's pre-normalization.

        Required by LoopBlock which accesses inner.n1.weight.numel()
        to compute DeepLoop alpha/beta scalars.
        """
        return self.blocks[0].n1

    def forward(
        self,
        x: torch.Tensor,
        mask: torch.Tensor,
        doc: torch.Tensor | None = None,
    ) -> torch.Tensor:
        for block in self.blocks:
            x = block(x, mask, doc)
        return x


class SandwichModel(nn.Module):
    """Prelude/Core/Coda model with shared core loop.

    Architecture:
        x -> prelude[0..prelude_layers] -> e
        e -> LoopBlock(inner=core_blocks SWA, R iterations, re-inject e) -> s_R
        s_R -> coda[0..coda_layers] -> logits (via tied readout)

    Args:
        c: ModelConfig.
        prelude_layers: Number of unique SWA blocks in the prelude (default 2).
        core_blocks: Number of unique SWA blocks that are *shared* via a single
            LoopBlock (default 4).
        R: Number of loop rounds for the core (default 4).
        coda_layers: Number of unique SWA blocks in the coda (default 2).
        depth_sampler: Optional DepthSampler for randomized training depth.
        early_exit: If True, exit loop early on convergence.
        exit_threshold: Threshold for step-size convergence (default 1e-4).
        exit_patience: Number of consecutive steps below threshold to exit
            (default 2).
        max_r: Maximum allowed R when using depth_sampler (default 64).
    """

    def __init__(
        self,
        c: ModelConfig,
        prelude_layers: int = 2,
        core_blocks: int = 4,
        R: int = 4,
        coda_layers: int = 2,
        iterative_supervision: str = "final-only",
        supervision_gamma: float = 0.9,
        depth_sampler=None,
        early_exit: bool = False,
        exit_threshold: float = 1e-4,
        exit_patience: int = 2,
        max_r: int = 64,
        moe_routing: bool = False,
        moe_routes: int = 4,
    ) -> None:
        super().__init__()
        self.c = c
        self.prelude_layers = prelude_layers
        self.core_blocks = core_blocks
        self.R = R
        self.coda_layers = coda_layers
        self.iterative_supervision = iterative_supervision
        self.supervision_gamma = supervision_gamma

        # Phase 4: depth sampling and early exit
        self.depth_sampler = depth_sampler
        self.early_exit = early_exit
        self.exit_threshold = exit_threshold
        self.exit_patience = exit_patience
        self.max_r = max_r
        self.moe_routing = moe_routing
        self.moe_routes = moe_routes

        # Collected actual R used in the last forward (for logging).
        self._actual_r: int = R

        # Collected during forward and consumed by the loss.
        self._aux: List[torch.Tensor] = []

        # --- Embedding ---
        self.emb = nn.Parameter(
            torch.randn(c.vocab_size, c.d_model) * (c.d_model ** -0.5)
        )

        # --- Prelude: unique SWA blocks ---
        self.prelude = nn.ModuleList(
            Block(c, "swa") for _ in range(prelude_layers)
        )

        # --- Core: one LoopBlock wrapping `core_blocks` unique SWA blocks ---
        # The inner block applies all core_blocks SWA layers sequentially
        # within each loop iteration, with weights shared across R rounds.
        self._core_inner = nn.ModuleList(
            Block(c, "swa") for _ in range(core_blocks)
        )
        router = None
        if moe_routing:
            router = MoRRouter(c.d_model, n_levels=int(moe_routes))
        self.core = LoopBlock(
            _CoreBlockWrapper(self._core_inner),
            R=R,
            depth_sampler=depth_sampler,
            early_exit=early_exit,
            exit_threshold=exit_threshold,
            exit_patience=exit_patience,
            router=router,
        )

        # --- Coda: unique SWA blocks ---
        self.coda = nn.ModuleList(
            Block(c, "swa") for _ in range(coda_layers)
        )

        # --- Final norm + tied readout ---
        self.nf = RMSNorm(c.d_model, c.rms_eps)
        if c.logit_bias != "none":
            self.register_buffer("logit_bias", torch.zeros(c.vocab_size))
        else:
            self.logit_bias = None

    # ------------------------------------------------------------------ #
    #  Tied readout helpers                                                #
    # ------------------------------------------------------------------ #

    def flat_bias(self) -> Optional[torch.Tensor]:
        if self.c.logit_bias == "none":
            return None
        return self.logit_bias.detach()

    def tied_logits(self, hidden: torch.Tensor, chunk: int = 512) -> torch.Tensor:
        b = self.flat_bias()
        out = []
        for i in range(0, hidden.shape[0], chunk):
            z = hidden[i : i + chunk] @ self.emb.t()
            out.append(z if b is None else z + b)
        return torch.cat(out) if len(out) > 1 else out[0]

    # ------------------------------------------------------------------ #
    #  Body helpers                                                        #
    # ------------------------------------------------------------------ #

    def _take_aux(self) -> Optional[torch.Tensor]:
        a = sum(self._aux) if self._aux else None
        self._aux = []
        return a

    # ------------------------------------------------------------------ #
    #  Public API                                                          #
    # ------------------------------------------------------------------ #

    def body(self, idx: torch.Tensor, mask: torch.Tensor) -> torch.Tensor:
        """Forward through emb -> prelude -> core -> coda -> final norm.

        Args:
            idx: Token indices [B, T].
            mask: Attention mask from swa_mask().

        Returns:
            Normalized hidden states [B, T, d_model].

        Phase 4:
            _actual_r is set to the R used in this forward (sampled R or
            early-exit R) for logging.
        """
        self._aux = []
        self._actual_r = self.R  # default: fixed R
        doc = doc_ids(idx) if DOC_ISOLATION else None

        # Embed
        x = self.emb[idx]

        # Prelude: pass through unique SWA blocks
        for block in self.prelude:
            x = block(x, mask, doc, self._aux)

        # Core: LoopBlock handles re-injection internally
        core_aux: list[torch.Tensor] = []
        x = self.core(x, mask, doc, core_aux, max_r=self.max_r)

        # Track the actual R used (sampled or early-exit).
        # core_aux[0] contains the per-loop states collected.
        if core_aux and core_aux[0]:
            self._actual_r = len(core_aux[0])
            self._aux.append(sum(core_aux[0]))

        # Coda: pass through unique SWA blocks
        for block in self.coda:
            x = block(x, mask, doc, self._aux)

        return self.nf(x)

    @property
    def actual_r(self) -> int:
        """The R used in the most recent forward pass.

        For variable-depth training, this reflects the sampled or early-exit R.
        """
        return self._actual_r

    def sampled_loss(
        self,
        idx: torch.Tensor,
        tgt: torch.Tensor,
        mask: torch.Tensor,
        pool: torch.Tensor,
        log_q: Optional[torch.Tensor] = None,
        loss_mask: Optional[torch.Tensor] = None,
    ) -> torch.Tensor:
        """Sampled softmax loss (mirrors core.py Model.sampled_loss)."""
        c = self.c
        h = self.body(idx, mask).reshape(-1, c.d_model)
        t = tgt.reshape(-1)

        P = self.emb[pool]
        fb = self.flat_bias()
        bt = 0.0 if fb is None else fb[t]
        bp = 0.0 if fb is None else fb[pool]
        tl = (h * self.emb[t]).sum(-1) + bt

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

        lse = torch.logsumexp(nl.float(), -1)

        # Target removal from LSE
        tally = torch.zeros(c.vocab_size, dtype=lse.dtype, device=h.device)
        tally.scatter_add_(0, pool, torch.ones_like(pool, dtype=lse.dtype))
        cnt = tally[t]
        match = (
            tl.float() - (lk + log_q[t].float())
            if log_q is not None
            else tl.float()
        )
        frac = (cnt * torch.exp(match - lse)).clamp(max=1.0 - 1e-4)
        lse = lse + torch.log1p(-frac)

        lp = tl - torch.logaddexp(tl, lse.to(tl.dtype))
        if loss_mask is None:
            loss = -lp.mean()
        else:
            w = loss_mask.reshape(-1).to(lp.dtype)
            loss = -(lp * w).sum() / w.sum().clamp(min=1.0)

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
        """Standard cross-entropy loss over the full vocabulary.

        Args:
            idx: Token indices [B, T].
            tgt: Target indices [B, T].
            mask: Attention mask.
            loss_mask: Optional mask for selective loss computation.
            use_checkpointing: Not supported by SandwichModel; ignored.

        Returns:
            Scalar cross-entropy loss.
        """
        del use_checkpointing  # SandwichModel does not use checkpointing
        h = self.body(idx, mask).reshape(-1, self.c.d_model)
        t = tgt.reshape(-1)
        logits = self.tied_logits(h)
        if loss_mask is not None:
            m = loss_mask.reshape(-1).bool()
            return F.cross_entropy(logits[m], t[m])
        return F.cross_entropy(logits, t)

    # Alias for train.py compatibility (train.py calls model.loss(...))
    loss = full_loss

    def forward(
        self,
        idx: torch.Tensor,
        mask: torch.Tensor,
    ) -> torch.Tensor:
        """Standard nn.Module forward: (idx, mask) -> [B, T, d_model]."""
        return self.body(idx, mask)

    @property
    def n_leaf_groups(self) -> int:
        return 1  # tied readout

    def stored_params(self) -> int:
        """Parameter count for this model."""
        d = self.c.d_model
        vocab = self.c.vocab_size
        prelude = self.prelude_layers
        core = self.core_blocks
        coda = self.coda_layers

        emb = vocab * d
        norms = 2 * (prelude + core + coda) * d + d

        swa_cost = (
            d * self.c.q_heads * self.c.d_head  # wq
            + 2 * (d * self.c.kv_heads * self.c.d_head)  # wk, wv
            + self.c.q_heads * self.c.d_head * d  # wo
        )
        mlp = 3 * d * self.c.d_ff

        body = (prelude + core + coda) * (swa_cost + mlp)
        total = emb + norms + body

        # LoopBlock overhead: alpha + beta (2 scalar params)
        total += 2

        if self.c.logit_bias != "none":
            total += vocab

        return total

    def to_dict(self) -> dict:
        return {
            "d_model": self.c.d_model,
            "n_layers": self.prelude_layers + self.core_blocks + self.coda_layers,
            "layer_types": (
                ["swa"] * self.prelude_layers
                + ["core"] * self.core_blocks
                + ["swa"] * self.coda_layers
            ),
            "core_R": self.R,
            "prelude_layers": self.prelude_layers,
            "core_blocks": self.core_blocks,
            "coda_layers": self.coda_layers,
        }
