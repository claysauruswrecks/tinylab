"""FastSimCoTModel — Optimized Structured Memory with Chain-of-Thought.

This model improves on SimCoT by:
1. Single-path SWA blocks (no dual encoder/decoder split)
2. Lean GRU with separate gate projections (matches SimCoT pattern)
3. Efficient readout with residual connections

Architecture:
    x → encoder[Block(swa)] → h_T
    h_T → GRU → m'
    (h_T, m') → readout → logits
"""

from __future__ import annotations

import math
from typing import Any, Optional, Tuple

import torch
import torch.nn as nn
import torch.nn.functional as F

from ..config import ModelConfig
from .core import Block, doc_ids, DOC_ISOLATION
from .mixin import TiedReadoutMixin
from .swa import SlidingWindowAttention


class GRUCell(nn.Module):
    """GRU memory cell matching SimCoT's stable pattern.

    Uses three separate projections (update, reset, new) instead of
    one combined projection, to avoid dimension mismatch bugs.
    """

    def __init__(self, d_model: int, d_mem: int) -> None:
        super().__init__()
        self.d_model = d_model
        self.d_mem = d_mem
        # Input projection: [d + dm, 3*dm] split into 3 separate weights
        self.gru_wz = nn.Linear(d_model + d_mem, d_mem, bias=False)  # update gate
        self.gru_wr = nn.Linear(d_model + d_mem, d_mem, bias=False)  # reset gate
        self.gru_wn = nn.Linear(d_model + d_mem, d_mem, bias=False)  # new memory
        # Output projection: [dm, d] — projects memory back to d_model
        self.gru_wo = nn.Linear(d_mem, d_model, bias=False)

    def forward(
        self,
        x: torch.Tensor,  # [B, d_model] — current hidden state
        m: torch.Tensor,  # [B, d_mem] — current memory
    ) -> Tuple[torch.Tensor, torch.Tensor]:
        """One GRU step.

        Returns:
            (m_new, h_out) where m_new is [B, d_mem] and h_out is [B, d_model].
        """
        concat = torch.cat([x, m], dim=-1)  # [B, d + d_mem]
        z = torch.sigmoid(self.gru_wz(concat))  # update gate [B, d_mem]
        r = torch.sigmoid(self.gru_wr(concat))  # reset gate [B, d_mem]
        n = torch.tanh(self.gru_wn(concat))     # new memory [B, d_mem]

        # Expand reset gate to match concat dimension for gated memory
        r_exp = r.repeat_interleave(self.d_model // self.d_mem, dim=-1)
        x_gated = x * r_exp  # [B, d_model]

        # New memory candidate using gated hidden state
        n_gated = torch.tanh(self.gru_wn(torch.cat([x_gated, m], dim=-1)))
        m_new = (1 - z) * m + z * n_gated  # [B, d_mem]

        # Project memory back to d_model for output
        h_out = self.gru_wo(m_new)  # [B, d_model]
        return m_new, h_out


class FastSimCoTModel(TiedReadoutMixin, nn.Module):
    """FastSimCoT: single-path SWA + GRU memory.

    Simpler than SimCoT (no encoder/decoder split) but uses the same
    proven Block(swa) components for correctness.
    """

    def _init_embedding(self, vocab_size: int, d_model: int) -> nn.Parameter:
        """Initialize embedding with selected scheme.

        Args:
            vocab_size: Size of vocabulary.
            d_model: Dimension of model.

        Returns:
            Initialized embedding parameter.
        """
        if self.init_scheme == "xavier":
            # Xavier uniform: std = sqrt(6 / (fan_in + fan_out))
            fan_in, fan_out = vocab_size, d_model
            std = math.sqrt(6.0 / (fan_in + fan_out))
            return nn.Parameter(torch.randn(vocab_size, d_model) * std)
        elif self.init_scheme == "orthogonal":
            # Orthogonal init: square matrix, then pad if needed
            size = min(vocab_size, d_model)
            mat = torch.empty(vocab_size, d_model)
            mat[:size, :size].uniform_(-1, 1)
            u, s, vh = torch.linalg.svd(mat[:size, :size], full_matrices=False)
            mat[:size, :size] = u @ vh
            if vocab_size > d_model:
                mat[d_model:, :] = mat[:vocab_size - d_model, :].clone()
            elif d_model > vocab_size:
                mat[:, vocab_size:] = mat[:, :vocab_size].t().clone()
            return nn.Parameter(mat)
        else:
            # Kaiming uniform-like (default, current behavior)
            # std = d_model^-0.5
            return nn.Parameter(torch.randn(vocab_size, d_model) * (d_model**-0.5))

    def __init__(
        self,
        c: ModelConfig,
        n_layers: int = 1,
        d_mem: int | None = None,
        sequence_loss: bool = False,
        gru_sequence_loss: bool = False,
        autoregressive_loss: bool = False,
        bce_loss: bool = False,
        scheduled_sampling: bool = False,
        init_scheme: str = "kaiming",
        banned_tokens: tuple[int, ...] | None = None,
    ) -> None:
        super().__init__()
        self.c = c
        self.d_mem = d_mem if d_mem is not None else c.d_model
        self.sequence_loss = sequence_loss
        self.gru_sequence_loss = gru_sequence_loss
        self.autoregressive_loss = autoregressive_loss
        self.bce_loss = bce_loss
        self.scheduled_sampling = scheduled_sampling
        self.init_scheme = init_scheme
        self.banned_tokens = banned_tokens or ()

        # Shared embedding (tied input/output)
        self._emb = self._init_embedding(c.vocab_size, c.d_model)

        # Per-position readout for sequence loss mode
        self.seq_readout = nn.Linear(c.d_model, c.d_model, bias=False)

        # GRU memory cell
        self.gru = GRUCell(c.d_model, self.d_mem)

        # Readout: concat(h, m) -> d_model
        self.readout = nn.Linear(c.d_model + self.d_mem, c.d_model, bias=False)

        # Final norm + tied readout
        self.nf = nn.LayerNorm(c.d_model)
        if c.logit_bias != "none":
            self.register_buffer("logit_bias", torch.zeros(c.vocab_size))
        else:
            self.logit_bias = None

        # Single-path SWA blocks (same as SimCoT's encoder)
        self.blocks = nn.ModuleList(Block(c, "swa") for _ in range(n_layers))

        # Initialize SWA blocks
        for block in self.blocks:
            self._init_swa_block(block)

        # Set up banned token bias (fast vector-add based)
        self._setup_logit_bias()

    def _setup_logit_bias(self) -> None:
        """Set up logit_bias for banned tokens.

        Instead of indexing with a large banned tensor (slow), we use
        logit_bias addition which is just a vector add (fast).
        """
        if not self.banned_tokens:
            if self.logit_bias is not None:
                self.logit_bias.zero_()
            return
        # Create bias: -inf for banned tokens, 0 for allowed tokens
        bias = torch.zeros(self.c.vocab_size)
        if self.banned_tokens:
            bias[torch.tensor(self.banned_tokens, dtype=torch.long)] = float("-inf")
        self.register_buffer('_logit_bias', bias)
        # Also set the model's logit_bias if using tied logit_bias mechanism
        if self.logit_bias is not None:
            self.logit_bias = None  # Disable the model's built-in logit_bias
        self.register_buffer('_active_logit_bias', bias)

    def _apply_ban(self, logits: torch.Tensor) -> torch.Tensor:
        """Apply banned token -inf bias to logits tensor.

        Uses logit_bias addition (vector add) which is O(vocab) and
        much faster than indexed assignment which is O(banned_count).
        """
        if not self.banned_tokens:
            return logits
        # Ensure the cached bias is on the right device
        if not hasattr(self, '_active_logit_bias'):
            self._setup_logit_bias()
        return logits + self._active_logit_bias

    def tied_logits(self, hidden: torch.Tensor) -> torch.Tensor:
        """[N, d] -> [N, vocab] via tied embedding matrix, with banned tokens applied.

        Banned tokens get -inf logit bias so they are never selected by argmax.
        Uses logit_bias addition (vector add) for performance.
        """
        out = super().tied_logits(hidden)
        if self.banned_tokens:
            if not hasattr(self, '_active_logit_bias'):
                self._setup_logit_bias()
            return out + self._active_logit_bias
        return out

    def reset_parameters(self) -> None:
        """Re-initialize all parameters with the selected scheme.

        Xavier initialization sets std = sqrt(2 / (fan_in + fan_out)) for
        linear layers, which gives better gradient flow when fan_in != fan_out.
        The default Kaiming init uses std = d_model^-0.5 (same for square mats).
        """
        d = self.c.d_model
        vocab = self.c.vocab_size

        # Re-init embedding
        self._emb.data = self._init_embedding(vocab, d)

        # Re-init SWA blocks
        for block in self.blocks:
            self._init_swa_block(block)

        # Re-init GRU
        self._init_gru()

        # Re-init readout
        self._init_readout(d)

        # Re-init seq_readout
        self.seq_readout.weight.data = self._init_linear_weight(self.seq_readout)

        # Re-init norm weights (LayerNorm has learnable weight/bias)
        if hasattr(self.nf, 'weight'):
            self.nf.weight.data.fill_(1.0)
        if hasattr(self.nf, 'bias'):
            self.nf.bias.data.zero_()

    def _init_swa_block(self, block) -> None:
        """Initialize a single SWA block's parameters."""
        # Mixer weights
        self._init_swa_mixer(block.mixer)
        # MLP weights
        if block.moe is None:
            # FusedGLUMLP: w_gu and w3 are Linear layers; u and d may be None
            if hasattr(block.g, "w_gu"):
                block.g.w_gu.weight.data = self._init_linear_weight(block.g.w_gu)
                block.g.w3.weight.data = self._init_linear_weight(block.g.w3)
            else:
                block.g.weight.data = self._init_linear_weight(block.g)
            if block.u is not None:
                block.u.weight.data = self._init_linear_weight(block.u)
            if block.d is not None:
                block.d.weight.data = self._init_linear_weight(block.d)
        else:
            for expert in block.moe.experts:
                expert.w1.weight.data = self._init_linear_weight(expert.w1)
                expert.w2.weight.data = self._init_linear_weight(expert.w2)
                expert.w3.weight.data = self._init_linear_weight(expert.w3)

    def _init_swa_mixer(self, mixer: SlidingWindowAttention) -> None:
        """Initialize SWA mixer (attention) weights."""
        mixer.wq.weight.data = self._init_linear_weight(mixer.wq)
        mixer.wk.weight.data = self._init_linear_weight(mixer.wk)
        mixer.wv.weight.data = self._init_linear_weight(mixer.wv)
        mixer.wo.weight.data = self._init_linear_weight(mixer.wo)

    def _init_gru(self) -> None:
        """Initialize GRU cell weights."""
        self.gru.gru_wz.weight.data = self._init_linear_weight(self.gru.gru_wz)
        self.gru.gru_wr.weight.data = self._init_linear_weight(self.gru.gru_wr)
        self.gru.gru_wn.weight.data = self._init_linear_weight(self.gru.gru_wn)
        self.gru.gru_wo.weight.data = self._init_linear_weight(self.gru.gru_wo)

    def _init_readout(self, d: int) -> None:
        """Initialize readout weights."""
        self.readout.weight.data = self._init_linear_weight(self.readout)

    def _init_linear_weight(self, linear_layer: nn.Linear) -> torch.Tensor:
        """Initialize a Linear layer's weight with selected scheme.

        Args:
            linear_layer: The linear layer to initialize.

        Returns:
            Initialized weight tensor (assigned in-place).
        """
        fan_in = linear_layer.in_features
        fan_out = linear_layer.out_features
        if self.init_scheme == "xavier":
            # Xavier uniform: std = sqrt(6 / (fan_in + fan_out))
            std = math.sqrt(6.0 / (fan_in + fan_out))
        elif self.init_scheme == "orthogonal":
            # Orthogonal init: use torch.nn.init.orthogonal_ with gain=1.0
            # orthogonal_ expects (min_dim, max_dim) and returns (min_dim, max_dim)
            # Linear weight is (fan_out, fan_in), so we need to handle the shape
            weight = nn.init.orthogonal_(
                torch.empty(fan_out, fan_in),
                gain=1.0,
            )
            # Copy back to the layer's weight
            linear_layer.weight.data = weight
            return linear_layer.weight.data
        else:
            # Kaiming uniform: std = sqrt(2 / fan_in)
            std = math.sqrt(2.0 / fan_in)
        return linear_layer.weight.data


    def encode(
        self,
        idx: torch.Tensor,
        mask: torch.Tensor,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        """Encode input through SWA blocks.

        Returns:
            Hidden states [B, T, d_model].
        """
        doc = doc_ids(idx) if DOC_ISOLATION else None
        x = self._emb[idx]

        for block in self.blocks:
            if use_checkpointing:
                x = torch.utils.checkpoint.checkpoint(
                    block, x, mask, doc, use_reentrant=False,
                    preserve_rng_state=False,
                )
            else:
                x = block(x, mask, doc)

        return x

    def reset_memory(self) -> None:
        """Reset GRU memory buffer to zeros.

        Call at the start of each training batch to ensure clean state.
        """
        if hasattr(self, '_mem_buf'):
            self._mem_buf.zero_()

    def generate_latents(
        self,
        h: torch.Tensor,
        mask: torch.Tensor,
        use_checkpointing: bool = False,
    ) -> Tuple[torch.Tensor, torch.Tensor]:
        """Update GRU memory from last hidden state.

        Args:
            h: Last-position hidden state [B, d_model].
            mask: Attention mask (unused here, kept for API compat).
            use_checkpointing: Unused (kept for API compat).

        Returns:
            (h_out, m_new) where h_out is [B, d_model] and m_new is [B, d_mem].
        """
        # Initialize memory on first call
        if not hasattr(self, '_mem_buf'):
            self.register_buffer('_mem_buf', torch.zeros(1, self.d_mem))

        # Resize buffer to match current batch size if needed
        if self._mem_buf.shape[0] != h.shape[0]:
            self._mem_buf = torch.zeros(h.shape[0], self.d_mem, device=h.device, dtype=h.dtype)

        m = self._mem_buf.to(h.device).expand(h.shape[0], -1).to(h.dtype)
        m_new, h_out = self.gru(h, m)

        # Detach memory from computation graph to prevent double-backward.
        # In teacher-forced mode the GRU state should reset each batch,
        # so we only persist it for inference (autoregressive) runs.
        m_detached = m_new.detach()
        self._mem_buf = m_detached

        return h_out, m_new

    def body(
        self,
        idx: torch.Tensor,
        mask: torch.Tensor,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        """Forward: encode → GRU → readout → norm.

        Returns:
            Normalized hidden state [B, d_model].
        """
        h_encoded = self.encode(idx, mask, use_checkpointing=use_checkpointing)
        h_last = h_encoded[:, -1, :]  # [B, d_model]

        h_out, m_new = self.generate_latents(h_last, mask, use_checkpointing)

        # Readout: concat(h, m) → d_model
        combined = torch.cat([h_out, m_new], dim=-1)  # [B, d + d_mem]
        h_read = self.readout(combined)  # [B, d_model]

        # Residual from last hidden state
        h_read = h_read + h_last

        return self.nf(h_read)

    def seq_body(
        self,
        idx: torch.Tensor,
        mask: torch.Tensor,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        """Forward: encode → seq_readout → norm.

        Uses the per-position readout trained with sequence loss.
        Returns normalized hidden state at last position [B, d_model].
        """
        doc = doc_ids(idx) if DOC_ISOLATION else None
        x = self._emb[idx]

        for block in self.blocks:
            if use_checkpointing:
                x = torch.utils.checkpoint.checkpoint(
                    block, x, mask, doc, use_reentrant=False,
                    preserve_rng_state=False,
                )
            else:
                x = block(x, mask, doc)  # [B, T, d]

        # Use per-position readout instead of GRU
        h_last = x[:, -1, :]  # [B, d]
        h_read = self.seq_readout(h_last)  # [B, d]

        # Residual
        h_read = h_read + h_last

        return self.nf(h_read)

    def forward(
        self,
        idx: torch.Tensor,
        mask: torch.Tensor,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        """Thin wrapper: body → tied_logits.

        Returns:
            Logits [B, vocab].
        """
        h = self.body(idx, mask, use_checkpointing=use_checkpointing)
        return self.tied_logits(h)

    def _autoregressive_loss_fn(
        self,
        idx: torch.Tensor,
        tgt: torch.Tensor,
        mask: Optional[torch.Tensor] = None,
        loss_mask: Optional[torch.Tensor] = None,
        use_checkpointing: bool = False,
        label_smoothing: float = 0.0,
    ) -> torch.Tensor:
        """Autoregressive loss — trains the model step by step.

        For each position t:
        1. Encode the prefix [0..t] through SWA blocks
        2. Get last hidden state h_t
        3. GRU step: (h_t, m_{t-1}) -> (m_t, h_out_t)
        4. Readout: concat(h_out_t, m_t) -> logits_t
        5. Predict tgt[t+1] from logits_t

        This matches the inference procedure exactly (except teacher-forcing
        uses ground truth instead of model predictions).

        Key difference from _gru_sequence_loss:
        - _gru_sequence_loss encodes the FULL sequence once, then feeds
          per-position hidden states to GRU (one big forward pass)
        - This method encodes each PREFIX separately, matching how the model
          generates tokens one at a time during inference

        This directly addresses H4: training-task mismatch.

        Note: The SWA blocks require sequence length to be a multiple of
        window size. We truncate each prefix to the nearest multiple of
        window. The last partial chunk is dropped.
        """
        ls = label_smoothing if label_smoothing is not None else 0.0
        B, T = idx.shape[0], idx.shape[1]
        W = self.c.window
        vocab = self.c.vocab_size

        # Initialize GRU memory
        m = torch.zeros(B, self.d_mem, device=idx.device, dtype=idx.dtype)

        all_losses = []

        for t in range(T - 1):  # Each position predicts the next token
            # Truncate prefix to multiple of window (SWA constraint)
            prefix_len = t + 1
            truncated_len = (prefix_len // W) * W
            if truncated_len < W:
                # Prefix is shorter than one window — skip this step
                # (early positions don't have enough context)
                continue

            # Encode truncated prefix [0..truncated_len-1] through SWA blocks
            prefix = idx[:, :truncated_len]  # [B, truncated_len]
            doc = doc_ids(prefix) if DOC_ISOLATION else None
            x = self._emb[prefix]  # [B, truncated_len, d]

            # Build causal mask for this prefix if provided
            cur_mask = mask[:, :truncated_len, :truncated_len] if mask is not None else None

            for block in self.blocks:
                if use_checkpointing:
                    x = torch.utils.checkpoint.checkpoint(
                        block, x, cur_mask, doc,
                        use_reentrant=False, preserve_rng_state=False,
                    )
                else:
                    x = block(x, cur_mask, doc)  # [B, truncated_len, d]

            # Get last hidden state (from the truncated prefix)
            h_t = x[:, -1, :]  # [B, d]

            # One GRU step
            concat = torch.cat([h_t, m], dim=-1)  # [B, d + d_mem]
            z = torch.sigmoid(self.gru.gru_wz(concat))
            r = torch.sigmoid(self.gru.gru_wr(concat))
            n = torch.tanh(self.gru.gru_wn(concat))

            # Expand reset gate
            r_exp = r.repeat_interleave(self.c.d_model // self.d_mem, dim=-1)
            x_gated = h_t * r_exp

            # New memory candidate
            n_gated = torch.tanh(self.gru.gru_wn(torch.cat([x_gated, m], dim=-1)))
            m = (1 - z) * m + z * n_gated

            # Project memory to output
            h_out = self.gru.gru_wo(m)

            # Readout: concat(h_out, m) -> d_model
            combined = torch.cat([h_out, m], dim=-1)
            h_read = self.readout(combined)

            # Residual
            h_read = h_read + h_t

            # Tied logits
            logits_t = self._apply_ban(h_read @ self._emb.t())  # [B, vocab]

            # Target is the token after the truncated prefix
            target = tgt[:, truncated_len].reshape(-1)

            if ls > 0.0:
                smooth_target = torch.full_like(logits_t, ls / vocab)
                smooth_target.scatter_(1, target.unsqueeze(1), 1.0 - ls)
                loss = -F.log_softmax(logits_t, dim=-1).mul(smooth_target).sum(dim=-1)
                all_losses.append(loss)
            else:
                all_losses.append(F.cross_entropy(logits_t, target, reduction="none"))

        # Stack losses: [B, num_valid_steps]
        losses = torch.stack(all_losses, dim=1)

        # Apply loss mask — only for positions that are multiples of window
        if loss_mask is not None:
            # Collect the target positions we actually computed losses for
            valid_positions = []
            for t in range(T - 1):
                prefix_len = t + 1
                truncated_len = (prefix_len // W) * W
                if truncated_len >= W:
                    valid_positions.append(truncated_len)
            if valid_positions:
                w = loss_mask[:, valid_positions].to(losses.dtype)
                w_flat = w.reshape(-1)
                return (losses.reshape(-1) * w_flat).sum() / w_flat.sum().clamp(min=1.0)

        return losses.mean()

    def full_loss(
        self,
        idx: torch.Tensor,
        tgt: torch.Tensor,
        mask: torch.Tensor,
        loss_mask: Optional[torch.Tensor] = None,
        use_checkpointing: bool = False,
        label_smoothing: float = 0.0,
        **kwargs,
    ) -> torch.Tensor:
        """Cross-entropy loss.

        Uses last-position-only loss by default (same as SimCoT).
        Set sequence_loss=True in __init__ for full-sequence loss mode.
        Set gru_sequence_loss=True to also train the GRU readout with sequence loss.
        Set autoregressive_loss=True for autoregressive step-by-step loss.

        Args:
            label_smoothing: Smoothing factor (0.0 = standard CE, 0.1 = smooth).
        """
        if self.autoregressive_loss:
            return self._autoregressive_loss_fn(
                idx, tgt, mask, loss_mask, use_checkpointing, label_smoothing,
            )
        if self.bce_loss:
            return self._bce_loss(
                idx, tgt, mask, loss_mask, use_checkpointing, label_smoothing,
            )
        if self.gru_sequence_loss:
            return self._gru_sequence_loss(
                idx, tgt, mask, loss_mask, use_checkpointing, label_smoothing,
                step=kwargs.get("step", 0),
                total_steps=kwargs.get("total_steps", 50000),
            )
        if self.sequence_loss:
            return self._full_sequence_loss(
                idx, tgt, mask, loss_mask, use_checkpointing, label_smoothing,
            )
        return self._last_position_loss(
            idx, tgt, mask, loss_mask, use_checkpointing, label_smoothing,
        )

    def _last_position_loss(
        self,
        idx: torch.Tensor,
        tgt: torch.Tensor,
        mask: torch.Tensor,
        loss_mask: Optional[torch.Tensor],
        use_checkpointing: bool,
        label_smoothing: float,
    ) -> torch.Tensor:
        """Last-position-only loss (original FastSimCoT behavior)."""
        ls = label_smoothing if label_smoothing is not None else 0.0
        h = self.body(idx, mask, use_checkpointing=use_checkpointing)
        t = tgt[:, -1].reshape(-1)
        logits = self.tied_logits(h)

        if ls > 0.0:
            num_classes = logits.size(-1)
            smooth_target = torch.full_like(logits, label_smoothing / num_classes)
            smooth_target.scatter_(1, t.unsqueeze(1), 1.0 - label_smoothing)
            loss = -F.log_softmax(logits, dim=-1).mul(smooth_target).sum(dim=-1)
            if loss_mask is None:
                return loss.mean()
            w = loss_mask[:, -1].to(h.dtype)
            return (loss * w).sum() / w.sum().clamp(min=1.0)
        else:
            if loss_mask is None:
                return F.cross_entropy(logits, t)
            w = loss_mask[:, -1].to(h.dtype)
            nll = F.cross_entropy(logits, t, reduction="none")
            return (nll * w).sum() / w.sum().clamp(min=1.0)

    def _bce_loss(
        self,
        idx: torch.Tensor,
        tgt: torch.Tensor,
        mask: torch.Tensor,
        loss_mask: Optional[torch.Tensor],
        use_checkpointing: bool,
        label_smoothing: float,
    ) -> torch.Tensor:
        """Binary cross-entropy loss — treats each token as independent.

        Instead of softmax over all vocab (cross-entropy), uses sigmoid
        on logits and binary cross-entropy per token. This prevents
        the "competition" problem where rare tokens lose to common ones.

        BCE is better for the UnicodeTokenizer case because:
        - Each token position has its own independent probability
        - No softmax competition across 16k tokens
        - Rare tokens can have their own probability without
          being suppressed by the softmax denominator
        """
        h = self.body(idx, mask, use_checkpointing=use_checkpointing)
        t = tgt[:, -1].reshape(-1)
        logits = self.tied_logits(h)  # [B, vocab]

        # Sigmoid + BCE per token
        probs = torch.sigmoid(logits)  # [B, vocab]
        target_one_hot = F.one_hot(t, num_classes=logits.size(-1)).to(logits.dtype)
        bce = -(target_one_hot * torch.log(probs + 1e-8) +
                (1 - target_one_hot) * torch.log(1 - probs + 1e-8))
        loss = bce.mean(dim=-1)  # [B]

        if loss_mask is None:
            return loss.mean()
        w = loss_mask[:, -1].to(h.dtype)
        return (loss * w).sum() / w.sum().clamp(min=1.0)

    def _gru_sequence_loss(
        self,
        idx: torch.Tensor,
        tgt: torch.Tensor,
        mask: torch.Tensor,
        loss_mask: Optional[torch.Tensor],
        use_checkpointing: bool,
        label_smoothing: float,
        step: int = 0,
        total_steps: int = 50000,
    ) -> torch.Tensor:
        """GRU sequence loss — trains the GRU readout with sequence data.

        Key difference from _full_sequence_loss:
        - _full_sequence_loss uses seq_readout (linear projection) on encoder outputs
        - _gru_sequence_loss feeds encoder hidden states to the GRU sequentially,
          then uses the GRU readout (concat(h, m) -> readout) to predict each token

        This trains the GRU to handle multi-step input, matching autoregressive
        generation where the GRU processes one token at a time.

        If scheduled_sampling=True, randomly replaces ground-truth tokens with
        model predictions during the GRU loop (10% at start, linearly increasing
        to 50% by end of training). This forces the GRU to learn recovery from
        its own mistakes, reducing training-inference distribution mismatch.

        Process:
        1. Encode input through SWA blocks -> [B, T, d_model]
        2. For each position t: feed h_t to GRU -> get (m_t, h_out_t)
        3. Readout: concat(h_out_t, m_t) -> logits_t
        4. Predict tgt[t+1] from logits_t
        5. Backprop through entire GRU sequence

        This is essentially teacher-forced autoregressive training of the GRU.
        With scheduled sampling, some ground-truth tokens are replaced with
        model predictions, making training closer to inference.
        """
        ls = label_smoothing if label_smoothing is not None else 0.0
        B, T, d = idx.shape[0], idx.shape[1], self.c.d_model
        vocab = self.c.vocab_size

        # Compute scheduled sampling rate
        if self.scheduled_sampling and total_steps > 0:
            sched_rate = 0.10 + 0.40 * min(step / total_steps, 1.0)
        else:
            sched_rate = 0.0

        # Run encoder to get per-position hidden states
        doc = doc_ids(idx) if DOC_ISOLATION else None
        x = self._emb[idx]  # [B, T, d]

        for block in self.blocks:
            if use_checkpointing:
                x = torch.utils.checkpoint.checkpoint(
                    block, x, mask, doc, use_reentrant=False,
                    preserve_rng_state=False,
                )
            else:
                x = block(x, mask, doc)  # [B, T, d]

        # Initialize GRU memory
        m = torch.zeros(B, self.d_mem, device=x.device, dtype=x.dtype)

        # Process encoder states through GRU sequentially
        # At each position t: h_t -> GRU -> (m_t, h_out_t) -> readout -> logits_t
        all_logits = []
        current_input = idx.clone()  # Start with ground truth, replace as we go

        for t in range(T):
            h_t = x[:, t, :]  # [B, d]

            # One GRU step
            concat = torch.cat([h_t, m], dim=-1)  # [B, d + d_mem]
            z = torch.sigmoid(self.gru.gru_wz(concat))  # update gate [B, d_mem]
            r = torch.sigmoid(self.gru.gru_wr(concat))  # reset gate [B, d_mem]
            n = torch.tanh(self.gru.gru_wn(concat))     # new memory [B, d_mem]

            # Expand reset gate
            r_exp = r.repeat_interleave(self.c.d_model // self.d_mem, dim=-1)
            x_gated = h_t * r_exp

            # New memory candidate
            n_gated = torch.tanh(self.gru.gru_wn(torch.cat([x_gated, m], dim=-1)))
            m = (1 - z) * m + z * n_gated

            # Project memory to output
            h_out = self.gru.gru_wo(m)  # [B, d]

            # Readout: concat(h_out, m) -> d_model
            combined = torch.cat([h_out, m], dim=-1)  # [B, d + d_mem]
            h_read = self.readout(combined)  # [B, d]

            # Residual
            h_read = h_read + h_t

            # Norm + tied logits
            h_norm = self.nf(h_read)
            logits_t = self._apply_ban(h_read @ self._emb.t())  # [B, vocab]
            all_logits.append(logits_t)

            # Scheduled sampling: replace ground-truth with model prediction
            if sched_rate > 0.0 and t < T - 1:
                # Sample from softmax distribution (temperature=1.0)
                probs = F.softmax(logits_t, dim=-1)
                next_pred = torch.multinomial(probs, 1).squeeze(-1)  # [B]
                # Replace with probability sched_rate
                mask_replace = torch.rand(B, device=idx.device) < sched_rate
                current_input[mask_replace, t + 1] = next_pred[mask_replace]

        # Stack all logits: [B, T, vocab]
        all_logits = torch.stack(all_logits, dim=1)  # [B, T, vocab]

        # Shift targets: position t predicts tgt[t+1]
        targets = tgt[:, 1:]  # [B, T-1]
        logit_seq = all_logits[:, :-1]  # [B, T-1, vocab]

        # Shift loss_mask
        w = loss_mask[:, 1:].to(x.dtype) if loss_mask is not None else None

        if ls > 0.0:
            num_classes = vocab
            log_softmax = F.log_softmax(logit_seq.reshape(-1, num_classes), dim=-1)
            targets_flat = targets.reshape(-1)
            smooth_target = torch.full_like(log_softmax, ls / num_classes)
            smooth_target.scatter_(1, targets_flat.unsqueeze(1), 1.0 - ls)
            loss = -log_softmax.mul(smooth_target).sum(dim=-1)

            if w is not None:
                w_flat = w.reshape(-1)
                return (loss * w_flat).sum() / w_flat.sum().clamp(min=1.0)
            else:
                return loss.mean()
        else:
            if w is None:
                return F.cross_entropy(
                    logit_seq.reshape(-1, vocab), targets.reshape(-1),
                )
            else:
                nll = F.cross_entropy(
                    logit_seq.reshape(-1, vocab), targets.reshape(-1),
                    reduction="none",
                )
                w_flat = w.reshape(-1)
                return (nll * w_flat).sum() / w_flat.sum().clamp(min=1.0)

    def _full_sequence_loss(
        self,
        idx: torch.Tensor,
        tgt: torch.Tensor,
        mask: torch.Tensor,
        loss_mask: Optional[torch.Tensor],
        use_checkpointing: bool,
        label_smoothing: float,
    ) -> torch.Tensor:
        """Full-sequence loss over all positions.

        Uses encoder hidden states directly (bypassing GRU readout).
        Each position predicts the next token via per-position readout.
        This prevents last-position-only collapse.
        """
        ls = label_smoothing if label_smoothing is not None else 0.0
        doc = doc_ids(idx) if DOC_ISOLATION else None
        x = self._emb[idx]  # [B, T, d]

        # Run through SWA blocks to get per-position hidden states
        for block in self.blocks:
            if use_checkpointing:
                x = torch.utils.checkpoint.checkpoint(
                    block, x, mask, doc, use_reentrant=False,
                    preserve_rng_state=False,
                )
            else:
                x = block(x, mask, doc)  # [B, T, d]

        # Project each position to d_model, then to logits via tied embedding
        x_proj = self.seq_readout(x)  # [B, T, d]
        logits = self._apply_ban(x_proj @ self._emb.t())  # [B, T, vocab]

        # Shift targets: position i predicts token i+1
        targets = tgt[:, 1:]  # [B, T-1]
        logit_seq = logits[:, :-1]  # [B, T-1, vocab]

        # Shift loss_mask to match targets
        w = loss_mask[:, 1:].to(x.dtype) if loss_mask is not None else None

        if ls > 0.0:
            num_classes = logits.size(-1)
            # Reshape for sequence loss
            log_softmax = F.log_softmax(logit_seq.reshape(-1, num_classes), dim=-1)
            targets_flat = targets.reshape(-1)
            smooth_target = torch.full_like(log_softmax, ls / num_classes)
            smooth_target.scatter_(1, targets_flat.unsqueeze(1), 1.0 - ls)
            loss = -log_softmax.mul(smooth_target).sum(dim=-1)  # [B*(T-1)]

            if w is not None:
                w_flat = w.reshape(-1)
                return (loss * w_flat).sum() / w_flat.sum().clamp(min=1.0)
            else:
                return loss.mean()
        else:
            if w is None:
                return F.cross_entropy(
                    logit_seq.reshape(-1, logits.size(-1)), targets.reshape(-1),
                )
            else:
                nll = F.cross_entropy(
                    logit_seq.reshape(-1, logits.size(-1)), targets.reshape(-1),
                    reduction="none",
                )
                w_flat = w.reshape(-1)
                return (nll * w_flat).sum() / w_flat.sum().clamp(min=1.0)

    # Alias for train.py compatibility
    loss = full_loss

    def enable_compile(self, mode: str = "reduce-overhead") -> None:
        """Enable torch.compile for the loss path."""
        self._compiled_loss_fn = torch.compile(
            self.compiled_loss,
            mode=mode,
            dynamic=False,
        )

    def compiled_loss(
        self,
        idx: torch.Tensor,
        tgt: torch.Tensor,
        mask: torch.Tensor,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        """Compilable loss matching full_loss."""
        h = self.forward(idx, mask, use_checkpointing=use_checkpointing)
        t = tgt[:, -1].reshape(-1)
        logits = self.tied_logits(h)
        return F.cross_entropy(logits, t)

    def stored_params(self) -> int:
        """Parameter count: embedding + blocks + seq_readout + GRU + readout + norm."""
        d = self.c.d_model
        vocab = self.c.vocab_size
        n = len(self.blocks)
        dm = self.d_mem
        h = self.c.q_heads
        hd = self.c.d_head
        kv = self.c.kv_heads
        d_ff = self.c.d_ff

        # Embedding
        emb = vocab * d

        # Norms: final norm only
        norms = d

        # SWA blocks (Block class: mixer + MLP + 2 norms)
        swa_cost = (
            d * h * hd  # wq
            + 2 * d * kv * hd  # wk, wv
            + h * hd * d  # wo
        )
        mlp_cost = 2 * d * d_ff  # gate + up + down (GLU)
        block_cost = 2 * d + swa_cost + mlp_cost  # 2 norms + mixer + mlp
        blocks = n * block_cost

        # Per-position readout for sequence loss: [d, d]
        seq_readout = d * d

        # GRU: 4 projections [d+dm, dm] + [dm, d]
        gru = 3 * (d + dm) * dm + dm * d

        # Readout: [d + dm, d]
        readout = (d + dm) * d

        return emb + norms + blocks + seq_readout + gru + readout
