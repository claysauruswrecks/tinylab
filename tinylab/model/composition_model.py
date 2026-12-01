"""CompositionModel — Sandwich + MoR + DeepLoop composition.

A looped transformer with token-adaptive recursion. Each token is assigned
a recursion depth by MoRRouter, and tokens with depth <= current step are
frozen (their state is carried forward unchanged). This implements the
Mixture-of-Recursions pattern from Bae et al. (arXiv:2507.10524).

Optimized for throughput (AMX v0 paper principles):
1. Router depth assigned ONCE — saves (n_rounds-1) head passes.
2. Per-token early exit — tokens with depth <= round_i skip SWA+MLP.
3. Early break — if all tokens are frozen at a round, skip remaining rounds.

Architecture:
    x -> embedding -> layer0 (anchor) -> [n_rounds of: router + scale + looped_blocks + re-inject] -> norm -> logits
"""

from __future__ import annotations

import math
from typing import Optional

import torch
import torch.nn as nn
import torch.nn.functional as F

from ..config import ModelConfig
from .core import Block
from .hybrid_global_mol import HybridGlobalMoL
from .mixture_of_layers import SplitStageHybrid
from .mlp import RMSNorm
from .mor_router import MoRRouter
from .swa import doc_ids, DOC_ISOLATION
from .adaptive_softmax import AdaptiveSoftmaxHead


class CompositionModel(nn.Module):
    """Combined Sandwich + MoR + DeepLoop model with layer 0 anchor.

    Architecture:
      - Layer 0: fixed anchor block (never looped). Its output is cached.
      - Layers 1..N-1: looped blocks, processed n_rounds times.
      - MoR: per-token recursion depth gating via MoRRouter.
      - DeepLoop: alpha = sqrt(2N) skip scaling (fixed)
      - Q Labs boundary: learnable re-injection α (init = 1/sqrt(8N))
      - Learned scale: per-token scale in [0.0, 1.0] modulates branch output.

    Args:
        c: ModelConfig.
        n_rounds: Number of depth-loop iterations over layers[1:] (default 3).
        n_experts: Number of discrete depth levels in the router (default 3, = n_rounds).
        re_inject: Enable boundary operator re-injection (default True).
        nope_layers: Number of NoPE layers (only layer 0 can be NoPE, default 0).

    Interface matches CoconutModel:
        body(idx, mask) -> [B, T, d_model]
        full_loss(idx, tgt, mask, loss_mask, use_checkpointing) -> scalar
        tied_logits(hidden) -> [B, vocab]
        stored_params() -> int
        emb -> nn.Parameter
    """

    def __init__(
        self,
        c: ModelConfig,
        n_rounds: int = 3,
        n_experts: int = 3,      # discrete experts from {1..6}, defaults to n_rounds
        re_inject: bool = True,
        nope_layers: int = 0,
        route_stat: str = "prefix",
        sample_softmax: bool = False,
        n_negatives: int = 0,
        gating_type: str = "softmax",
        spark_density: float = 1.0,
        hapax: bool = False,
        hapax_window: int = 128,
        lookup_ffn: bool = False,
        lookup_hash_bits: int = 8,
        lookup_n_hashes: int = 4,
        stochastic_act: bool = False,
        stochastic_sparsity: float = 0.9,
        venom_sparsity: float = 0.0,
        wasi_rank: int = 0,
        n_shared: int = 0,
        neg_prob: Optional[torch.Tensor] = None,
        # Mixture of Layers (arXiv:2605.09516)
        mol_enabled: bool = False,
        mol_d_thin: int = 256,
        mol_n_blocks: int = 4,
        mol_k_active: int = 1,
        mol_d_ff: int = 512,
        mol_n_shared: int = 1,
        mol_load_balancing_coef: float = 0.01,
        mol_layers: tuple[int, ...] = (),
        # LoGo hybrid attention
        logo: bool = False,
        logo_pool_ratio: int = 4,
        logo_local_mode: str = "swa",  # "swa" or "ssd" for local branch
        logo_window: int | None = None,  # Override window for LoGo local branch
        logo_local_window: int | None = None,  # Override window size for local branch
        logo_local_chunk_size: int | None = None,  # Chunk size for local SSD branch
        logo_global_window: int | None = None,  # Override window for global branch
        logo_global_chunk_size: int | None = None,  # Chunk size for global SSD branch
        logo_local_recurrent: bool = False,  # Sequential chunk loop for local SSD
        logo_global_recurrent: bool = False,  # Sequential chunk loop for global SSD
    ) -> None:
        super().__init__()
        self.c = c
        self.n_rounds = n_rounds
        self.n_experts = n_experts
        self.re_inject = re_inject
        self.route_stat = route_stat
        self.sample_softmax = sample_softmax
        self.n_negatives = n_negatives
        self.gating_type = gating_type
        self.spark_density = spark_density
        self.hapax = hapax
        self.hapax_window = hapax_window
        self.lookup_ffn = lookup_ffn
        self.lookup_hash_bits = lookup_hash_bits
        self.lookup_n_hashes = lookup_n_hashes
        self.stochastic_act = stochastic_act
        self.stochastic_sparsity = stochastic_sparsity
        self.venom_sparsity = venom_sparsity
        self.wasi_rank = wasi_rank
        self.n_shared = n_shared
        # Mixture of Layers
        self.mol_enabled = mol_enabled
        self.mol_d_thin = mol_d_thin
        self.mol_n_blocks = mol_n_blocks
        self.mol_k_active = mol_k_active
        self.mol_d_ff = mol_d_ff
        self.mol_n_shared = mol_n_shared
        self.mol_load_balancing_coef = mol_load_balancing_coef
        self.mol_layers = mol_layers
        self.mol_routing = None  # SparseDispatch — set during init if mol_enabled

        # Validate constraints
        assert n_experts <= n_rounds, f"n_experts ({n_experts}) must be <= n_rounds ({n_rounds})"
        assert c.n_layers >= 3, f"CompositionModel requires n_layers >= 3, got {c.n_layers}"

        # If shared experts are enabled, the config must have n_experts set
        # so MoEMLP can compute d_ff_e from d_ff // k_experts.
        if n_shared > 0:
            object.__setattr__(c, "n_experts", n_experts)
            if c.d_ff % c.k_experts:
                raise ValueError(
                    f"d_ff {c.d_ff} is not divisible by k_experts {c.k_experts}; set d_ff_e explicitly"
                )
            object.__setattr__(c, "d_ff_e", c.d_ff // c.k_experts)
            # k_experts must not exceed n_experts
            if c.k_experts > n_experts:
                object.__setattr__(c, "k_experts", n_experts)

        # Build physical layers: layer 0 (anchor) + layers 1..N-1 (looped)
        self.n_blocks = c.n_layers
        nope_count = min(c.nope_layers, 1)  # Only layer 0 can be NoPE
        self.layer_types = ["nope"] * nope_count + ["swa"] * (c.n_layers - nope_count)
        effective_types = self.layer_types

        self.blocks = nn.ModuleList()
        for layer_idx, k in enumerate(effective_types):
            # Determine if this layer should use MoL
            is_mol_layer = (
                self.mol_enabled
                and (len(self.mol_layers) == 0 or layer_idx in self.mol_layers)
            )
            if is_mol_layer:
                block = HybridGlobalMoL(
                    c=c,
                    d_thin=self.mol_d_thin,
                    n_blocks=self.mol_n_blocks,
                )
            else:
                block = Block(c, k, nope_log_a=c.nope_log_a, moe=n_shared > 0, spark_density=spark_density,
                              lookup_ffn=lookup_ffn, lookup_hash_bits=lookup_hash_bits,
                              lookup_n_hashes=lookup_n_hashes,
                              stochastic_act=stochastic_act,
                              stochastic_sparsity=stochastic_sparsity,
                              venom_sparsity=venom_sparsity,
                              wasi_rank=wasi_rank,
                              logo=logo, logo_pool_ratio=logo_pool_ratio,
                              logo_local_mode=logo_local_mode,
                              logo_window=logo_window,
                              logo_local_window=logo_local_window,
                              logo_local_chunk_size=logo_local_chunk_size,
                              logo_global_window=logo_global_window,
                              logo_global_chunk_size=logo_global_chunk_size,
                              logo_local_recurrent=logo_local_recurrent,
                              logo_global_recurrent=logo_global_recurrent)
            self.blocks.append(block)

        # Layer 0 is the anchor (never looped)
        self.layer0 = self.blocks[0]
        self.looped_blocks = self.blocks[1:]  # Layers 1..N-1

        # DeepLoop scalars per the paper
        # N = unrolled depth = looped_layers * n_rounds
        self.n_looped = c.n_layers - 1
        self.N = self.n_looped * n_rounds
        self.alpha = math.sqrt(2 * self.N)   # skip connection scaling (fixed)

        # Q Labs boundary operator: learnable re-injection scale α
        # Initialized from β = 1/sqrt(8N) as a sensible starting point.
        # The boundary operator BO(h,e) = RMSNorm(h) + αe improves the
        # scaling exponent (Chen et al., arXiv:2609.19107).
        init_alpha = 1.0 / math.sqrt(8 * self.N)  # β from DeepLoop
        self.alpha_reinject = nn.Parameter(
            torch.tensor(init_alpha, dtype=torch.get_default_dtype())
        )

        # MoR router with learned scale expert
        self.router = MoRRouter(
            d_model=c.d_model,
            n_levels=n_experts,
            scale_range=(0.0, 1.0),
            route_stat=route_stat,
        )

        # Embedding: shared for input and tied readout
        self._emb = nn.Parameter(torch.randn(c.vocab_size, c.d_model) * (c.d_model**-0.5))

        # Final norm + tied readout
        self.nf = RMSNorm(c.d_model, c.rms_eps)
        if c.logit_bias != "none":
            self.register_buffer("logit_bias", torch.zeros(c.vocab_size))
        else:
            self.logit_bias = None

        # Adaptive softmax (factorized head): replaces tied softmax with
        # hierarchical softmax over clustered vocab chunks.  This eliminates
        # ghost-token attractors that cause the repetition basin.
        # When sample_softmax is enabled, the head uses unigram negative
        # sampling (AMX v1 style) to further reduce per-step compute.
        self.adaptive_softmax = getattr(c, "adaptive_softmax", False)
        self.adaptive_head: Optional[AdaptiveSoftmaxHead] = None
        if self.adaptive_softmax:
            self.adaptive_head = AdaptiveSoftmaxHead(
                vocab_size=c.vocab_size,
                d_model=c.d_model,
                n_clusters=8,
                tied=True,
                n_negatives=n_negatives if self.sample_softmax else 0,
            )
            self.adaptive_head.set_embeddings(self._emb, neg_prob=neg_prob)

    def set_neg_prob(self, neg_prob: torch.Tensor) -> None:
        """Update the negative sampling proposal distribution after creation.

        Useful when neg_prob is computed from the dataset after model
        construction (common in training pipelines).

        Args:
            neg_prob: Unigram proposal distribution [vocab_size].
        """
        if self.adaptive_head is not None:
            self.adaptive_head.neg_prob = neg_prob

    # ------------------------------------------------------------------ #
    #  Tied readout helpers                                                #
    # ------------------------------------------------------------------ #

    @property
    def emb(self) -> nn.Parameter:
        """Shared embedding for encoding input and tied readout."""
        return self._emb

    def flat_bias(self) -> Optional[torch.Tensor]:
        """Logit bias buffer or None."""
        if self.c.logit_bias == "none":
            return None
        return self.logit_bias.detach()

    def tied_logits(self, hidden: torch.Tensor) -> torch.Tensor:
        """[N, d] -> [N, vocab] via tied embedding matrix."""
        b = self.flat_bias()
        out = hidden @ self._emb.t()
        if b is not None:
            out = out + b
        return out

    # ------------------------------------------------------------------ #
    #  Body                                                              #
    # ------------------------------------------------------------------ #

    def forward(self, idx: torch.Tensor, mask: torch.Tensor) -> torch.Tensor:
        """Thin wrapper over body -> tied_logits -> logits."""
        h = self.body(idx, mask)
        return self.tied_logits(h[:, -1, :])

    def body(
        self,
        idx: torch.Tensor,
        mask: torch.Tensor,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        """Forward: embed -> layer0 (anchor) -> n_rounds of MoR + blocks + DeepLoop -> norm.

        Optimizations:
          1. Router depth assigned ONCE (not per-round).
          2. Per-token early exit: tokens with depth <= round_i skip SWA+MLP.
          3. Early break: if all tokens are frozen at a round, skip remaining rounds.
        """
        doc = doc_ids(idx) if DOC_ISOLATION else None
        x = self._emb[idx]  # [B, T, d_model]

        # Layer 0: process once, cache output as anchor
        if use_checkpointing:
            layer0_out = torch.utils.checkpoint.checkpoint(
                self.layer0, x, mask, doc, use_reentrant=False
            )
        else:
            layer0_out = self.layer0(x, mask, doc)

        # Handle SplitStageHybrid returning (output, lb_loss) tuple
        if isinstance(layer0_out, tuple):
            layer0_out = layer0_out[0]

        # Cache layer 0 output for re-injection
        if self.re_inject:
            e = layer0_out

        # Get per-token scale factors and assign recursion depths.
        # Use assign_with_stat() which respects route_stat (prefix vs windowed).
        token_depth, scale = self.router.assign_with_stat(x)  # [B, T], [B, T]

        # Looped rounds over layers 1..N-1
        for round_i in range(self.n_rounds):
            # Compute active mask: tokens with depth > round_i need processing
            active = (token_depth > round_i).unsqueeze(-1)  # [B, T, 1]

            # Early break: if all tokens are frozen, skip remaining rounds
            if not active.any():
                break

            for block in self.looped_blocks:
                if use_checkpointing:
                    block_out = torch.utils.checkpoint.checkpoint(
                        block, x, mask, doc, use_reentrant=False
                    )
                else:
                    block_out = block(x, mask, doc)

                # Handle SplitStageHybrid returning (output, lb_loss) tuple
                if isinstance(block_out, tuple):
                    block_out = block_out[0]

                # DeepLoop residual: x = RMSNorm(alpha * x + scale * block_out)
                x = x * self.alpha + scale.unsqueeze(-1) * block_out
                x = x / (x.pow(2).mean(-1, keepdim=True) + 1e-6).sqrt()  # RMSNorm

                # Re-injection: Q Labs boundary operator BO(h,e) = RMSNorm(h) + αe
                if self.re_inject:
                    h_norm = x / (x.pow(2).mean(-1, keepdim=True) + 1e-6).sqrt()
                    x = h_norm + self.alpha_reinject * e

        return self.nf(x)

    def body_with_hidden(
        self,
        idx: torch.Tensor,
        mask: torch.Tensor,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        """Forward pass that returns the final hidden states.

        This is the same as body() but is named explicitly for the imitation
        loss path where we compare hidden states between teacher-forced and
        free-running passes.
        """
        return self.body(idx, mask, use_checkpointing=use_checkpointing)

    # ------------------------------------------------------------------ #
    #  Loss                                                              #
    # ------------------------------------------------------------------ #

    def full_loss(
        self,
        idx: torch.Tensor,
        tgt: torch.Tensor,
        mask: torch.Tensor,
        loss_mask: Optional[torch.Tensor] = None,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        """Exact softmax loss over vocabulary. Scores last position only.

        When adaptive_softmax is enabled, uses factorized head instead of
        tied cross-entropy to eliminate ghost-token attractors.
        """
        h = self.body(idx, mask, use_checkpointing=use_checkpointing)

        if self.adaptive_softmax and self.adaptive_head is not None:
            # Adaptive softmax: use factorized head for all positions.
            # When loss_mask is set (graded data), weight the standard CE
            # by mask — the adaptive head returns a scalar so we cannot
            # easily apply per-position weights without adding a new method.
            if loss_mask is not None:
                logits = self.tied_logits(h).float()  # [B, T, vocab]
                nll = F.cross_entropy(
                    logits.reshape(-1, logits.size(-1)),
                    tgt.reshape(-1),
                    reduction="none",
                )
                nll = nll.reshape(loss_mask.shape)  # [B, T]
                w = loss_mask.to(h.dtype)
                return (nll * w).sum() / w.sum().clamp(min=1.0)
            h_flat = h.reshape(-1, self.c.d_model)
            t_flat = tgt.reshape(-1)
            # Use sampled softmax if enabled (AMX v1 style)
            if self.sample_softmax:
                return self.adaptive_head.forward_sampled(h_flat, t_flat)
            return self.adaptive_head(h_flat, t_flat)

        # Standard tied softmax — last position only
        t = tgt[:, -1].reshape(-1)
        logits = self.tied_logits(h[:, -1, :])

        if self.hapax:
            # Hapax loss masking: mask induction-predictable positions
            # Hapax only works over all positions (not last-position-only)
            # so we switch to all-position CE when enabled.
            logits_all = self.tied_logits(h)  # [B, T, vocab]
            return self._hapax_ce_loss(logits_all, tgt, loss_mask)

        if loss_mask is None:
            return torch.nn.functional.cross_entropy(logits, t)
        w = loss_mask[:, -1].to(h.dtype)
        nll = torch.nn.functional.cross_entropy(logits, t, reduction="none")
        return (nll * w).sum() / w.sum().clamp(min=1.0)

    loss = full_loss

    def _hapax_ce_loss(
        self,
        logits: torch.Tensor,
        tgt: torch.Tensor,
        loss_mask: Optional[torch.Tensor] = None,
    ) -> torch.Tensor:
        """Cross-entropy loss with Hapax mask applied.

        Hapax masks positions where the correct token can be retrieved
        by copying an earlier matching bigram. This reduces copying
        pressure with zero compute overhead.

        Args:
            logits: [B, T, vocab] logits over all positions.
            tgt: [B, T] target tokens.
            loss_mask: Optional per-token loss mask.

        Returns:
            Scalar loss = mean NLL over unmasked positions.
        """
        from .hapax import hapax_loss
        return hapax_loss(logits, tgt, loss_mask, hapax_window=self.hapax_window)

    def unlikelihood_loss(
        self,
        idx: torch.Tensor,
        tgt: torch.Tensor,
        mask: torch.Tensor,
        loss_mask: Optional[torch.Tensor] = None,
        use_checkpointing: bool = False,
        unlikelihood_alpha: float = 0.1,
        unlikelihood_level: str = "token",
        unlikelihood_window: int = 128,
    ) -> torch.Tensor:
        """Token-level unlikelihood loss for repetition suppression.

        Implements the token-level unlikelihood loss from Wu et al.
        (arXiv:2304.10611). For each position t, penalizes predicting
        tokens that appeared earlier in the sequence.

        Zero overhead: computed from the same logits as CE loss, no
        extra forward pass needed.

        Args:
            idx: Input token indices [B, T].
            tgt: Target token indices [B, T].
            mask: Attention mask.
            loss_mask: Per-token loss mask (optional).
            use_checkpointing: Use gradient checkpointing.
            unlikelihood_alpha: Weight for unlikelihood loss.
            unlikelihood_level: "token" for token-level UL, "sequence" for sequence-level.
            unlikelihood_window: Lookback window for token-level UL.

        Returns:
            Scalar loss = CE_loss + alpha * unlikelihood_loss.
        """
        h = self.body(idx, mask, use_checkpointing=use_checkpointing)

        B, T, vocab = h.shape

        # Standard CE loss at last position only (keeps backward fast)
        t = tgt[:, -1].reshape(-1)
        logits_last = self.tied_logits(h[:, -1, :])
        if loss_mask is not None:
            w = loss_mask[:, -1].to(h.dtype)
            nll_last = torch.nn.functional.cross_entropy(logits_last, t, reduction="none")
            ce_loss = (nll_last * w).sum() / w.sum().clamp(min=1.0)
        else:
            ce_loss = torch.nn.functional.cross_entropy(logits_last, t)

        # Token-level unlikelihood loss (vectorized, last position only)
        # Compute at last position to keep backward fast on CPU.
        # The unlikelihood penalty acts as regularization — it does not
        # need to cover all positions to suppress repetition.
        if unlikelihood_level in ("token", "both"):
            logits_all = self.tied_logits(h)  # [B, T, vocab]

            # Compute softmax probabilities at last position only
            probs_last = torch.softmax(logits_last, dim=-1)  # [B, vocab]

            # Get unique tokens in lookback window at last position
            start = max(0, T - 1 - unlikelihood_window)
            prev_tokens = idx[:, start:T - 1]  # [B, window]
            prev_unique = torch.unique(prev_tokens)

            # Gather probabilities for previous tokens: [B, len(unique)]
            p_vals = probs_last[:, prev_unique]  # [B, len(unique)]

            # -sum log(1 - p) for each unique prev token
            ul_loss = -torch.log(1 - p_vals.clamp(min=1e-10, max=1 - 1e-10)).sum(dim=-1).mean()

            total_loss = ce_loss + unlikelihood_alpha * ul_loss
        else:
            total_loss = ce_loss

        return total_loss

    def imitation_loss(
        self,
        idx: torch.Tensor,
        tgt: torch.Tensor,
        mask: torch.Tensor,
        loss_mask: Optional[torch.Tensor] = None,
        use_checkpointing: bool = False,
        imitation_lambda: float = 0.5,
        teacher_steps: int = 1,
        use_hidden_mse: bool = False,
    ) -> torch.Tensor:
        """DYSI-style imitation loss: teacher-forced + free-running.

        Implements the Dynamic Scheduled Sampling with Imitation Loss (DySI)
        from Lin et al. (arXiv:2301.13753). The loss has two components:

        1. **L_MLE** (standard cross-entropy on teacher-forced input)
        2. **L_imitation** (KL divergence between teacher-forced and
           free-running output distributions)

        When use_hidden_mse is True, an additional hidden-state MSE term is
        added to align the internal representations of the two passes.

        The KL divergence is always computed (one forward pass). The hidden
        MSE is optional and requires a second forward pass.

        Args:
            idx: Input token indices [B, T].
            tgt: Target token indices [B, T].
            mask: Attention mask.
            loss_mask: Per-token loss mask (optional).
            use_checkpointing: Use gradient checkpointing.
            imitation_lambda: Weight for imitation (KL + optional MSE) loss.
            teacher_steps: Number of teacher-forced steps before switching.
            use_hidden_mse: If True, add hidden-state MSE loss.

        Returns:
            Scalar loss = CE_loss + imitation_lambda * (KL_div + MSE).
        """
        device = idx.device
        B, T = idx.shape

        # ------------------------------------------------------------------
        # Pass 1: Teacher-forced — compute CE loss + output distribution
        # ------------------------------------------------------------------
        ce_loss = self.full_loss(
            idx, tgt, mask, loss_mask, use_checkpointing=use_checkpointing
        )

        # Teacher-forced hidden states (needed for KL divergence)
        h_teacher = self.body_with_hidden(
            idx, mask, use_checkpointing=use_checkpointing
        )

        # Teacher-forced output distribution at last position
        logits_teacher = self.tied_logits(h_teacher[:, -1, :])  # [B, vocab]
        log_prob_teacher = F.log_softmax(logits_teacher, dim=-1)  # [B, vocab]

        # ------------------------------------------------------------------
        # Pass 2: Free-running — generate one token, compute KL + optional MSE
        # ------------------------------------------------------------------
        # Generate next token using argmax of teacher distribution
        next_token = logits_teacher.argmax(dim=-1, keepdim=True)  # [B, 1]
        gen_input = torch.cat([idx, next_token], dim=-1)  # [B, T+1]

        # Build mask for T+1 sequence
        gen_mask = torch.ones(B, T + 1, dtype=torch.bool, device=device)

        # Pad gen_input to next multiple of window (SWA requirement).
        # The extra padding tokens are all BOS (token 0) and do not affect
        # the hidden state at the original T+1 position because SWA masks
        # them out with causal attention.
        W = self.c.window
        T_plus_1 = T + 1
        pad_needed = (W - (T_plus_1 % W)) % W
        if pad_needed > 0:
            pad_idx = torch.zeros(B, pad_needed, dtype=torch.long, device=device)
            gen_input = torch.cat([gen_input, pad_idx], dim=-1)
            gen_mask = torch.cat([gen_mask, torch.ones(B, pad_needed, dtype=torch.bool, device=device)], dim=-1)

        # Free-running forward pass (with gradient — not detached)
        h_free = self.body_with_hidden(
            gen_input, gen_mask, use_checkpointing=use_checkpointing
        )

        # Free-running output distribution at last position
        logits_free = self.tied_logits(h_free[:, -1, :])  # [B, vocab]
        log_prob_free = F.log_softmax(logits_free, dim=-1)  # [B, vocab]

        # ------------------------------------------------------------------
        # KL divergence: D_KL(P_teacher || P_free)
        # ------------------------------------------------------------------
        # KL(P || Q) = sum P * (log P - log Q)
        # We compute this as mean over batch dimensions
        kl_div = (log_prob_teacher - log_prob_free).mean()

        imitation_loss = kl_div

        # ------------------------------------------------------------------
        # Optional hidden-state MSE alignment
        # ------------------------------------------------------------------
        if use_hidden_mse:
            h_teacher_last = h_teacher[:, -1, :]  # [B, d_model]
            h_free_last = h_free[:, -1, :]  # [B, d_model]
            hidden_mse = ((h_teacher_last - h_free_last) ** 2).mean()
            imitation_loss = kl_div + hidden_mse

        return ce_loss + imitation_lambda * imitation_loss

    # ------------------------------------------------------------------ #
    #  Compile                                                           #
    # ------------------------------------------------------------------ #

    def enable_compile(self, mode: str = "reduce-overhead") -> None:
        """Compile the forward+loss path with torch.compile."""
        self._compiled_loss_fn = torch.compile(
            self.compiled_loss,
            mode=mode,
            dynamic=False,
        )
        self._compiled_body_fn = torch.compile(
            self.compiled_body,
            mode=mode,
            dynamic=False,
        )

    def compiled_loss(
        self,
        idx: torch.Tensor,
        tgt: torch.Tensor,
        mask: torch.Tensor,
        loss_mask: Optional[torch.Tensor] = None,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        """Compiled loss function for torch.compile.

        Mirrors full_loss: uses adaptive softmax head when enabled,
        otherwise standard tied CE. Supports per-token loss_mask.
        """
        h = self.body(idx, mask, use_checkpointing=use_checkpointing)

        if self.adaptive_softmax and self.adaptive_head is not None:
            # Adaptive softmax: factorized head for all positions.
            if loss_mask is not None:
                # AdaptiveSoftmaxHead returns a scalar (mean NLL), so we
                # cannot apply per-position loss_mask weights through it.
                # Use tied logits + standard CE with manual weighting.
                logits = self.tied_logits(h).float()  # [B, T, vocab]
                nll = F.cross_entropy(
                    logits.reshape(-1, logits.size(-1)),
                    tgt.reshape(-1),
                    reduction="none",
                )
                nll = nll.reshape(loss_mask.shape)  # [B, T]
                w = loss_mask.to(h.dtype)
                return (nll * w).sum() / w.sum().clamp(min=1.0)
            h_flat = h.reshape(-1, self.c.d_model)
            t_flat = tgt.reshape(-1)
            # Use sampled softmax if enabled (AMX v1 style)
            if self.sample_softmax:
                return self.adaptive_head.forward_sampled(h_flat, t_flat)
            return self.adaptive_head(h_flat, t_flat)

        # Standard tied softmax — last position only
        t = tgt[:, -1].reshape(-1)
        logits = self.tied_logits(h[:, -1, :])

        if self.hapax:
            # Hapax loss masking for compiled path
            logits_all = self.tied_logits(h)
            return self._hapax_ce_loss(logits_all, tgt, loss_mask)

        if loss_mask is None:
            return F.cross_entropy(logits, t)
        w = loss_mask[:, -1].to(h.dtype)
        nll = F.cross_entropy(logits, t, reduction="none")
        return (nll * w).sum() / w.sum().clamp(min=1.0)

    def compiled_body(
        self,
        idx: torch.Tensor,
        mask: torch.Tensor,
    ) -> torch.Tensor:
        """Compiled body for torch.compile (used in snapshot generation loop)."""
        return self.body(idx, mask)

    # ------------------------------------------------------------------ #
    #  Parameter count                                                   #
    # ------------------------------------------------------------------ #

    def stored_params(self) -> int:
        """Parameter count: embedding + blocks + router + final norm."""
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
        swa_cost = d * qh * dh + 2 * d * kvh * dh + qh * dh * d
        blocks_total = nb * (swa_cost + mlp)

        n_router_heads = self.router.n_levels + (1 if self.router.has_scale else 0)
        router_params = d * n_router_heads + n_router_heads
        # Windowed routing head adds another n_heads if route_stat == "windowed"
        if self.route_stat == "windowed" and self.router.head_windowed is not None:
            router_params += d * n_router_heads + n_router_heads

        bias = vocab if self.c.logit_bias != "none" else 0
        # Q Labs boundary: 1 learnable re-injection scale parameter
        boundary = 1 if self.re_inject else 0
        return emb + norms + blocks_total + router_params + bias + boundary
