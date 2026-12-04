"""SimCoT-AllSWA — Single-path all-SWA with SimCoT structured memory.

This is the all-SWA version of SimCoTModel. It merges the encoder/decoder
split into a single path of SWA blocks, keeping the GRU memory and
attention-projection readout from SimCoT.

Architecture:
    x → SWA blocks (n_layers) → h_T
    h_T → GRU update → (h', m')
    (h', m') → attention projection → (h, m, a)
    (h, m, a) → readout → logits

Each latent step carries:
    - h: hidden state [B, d_model] via SWA blocks
    - m: memory cell [B, d_mem] via GRU update
    - a: attention over previous attention weights [B, T_ctx, d_head]

Reference: \"Structured Implicit Memory with Chain-of-Thought\" (SIM-CoT).
"""

from __future__ import annotations

from typing import Optional, Tuple

import torch
import torch.nn as nn
import torch.nn.functional as F

from ..config import ModelConfig
from .core import Block
from .mixin import TiedReadoutMixin
from .mlp import RMSNorm
from .swa import doc_ids, DOC_ISOLATION


class SimCoTAllSWAModel(TiedReadoutMixin, nn.Module):
    """Single-path all-SWA SimCoT with structured memory.

    Args:
        c: ModelConfig.
        n_layers: Number of SWA blocks (default 6).
        d_mem: Memory cell dimension (default = d_model).
    """

    def __init__(
        self,
        c: ModelConfig,
        n_layers: int = 1,
        d_mem: int | None = 16,
        gru_sequence_loss: bool = False,
        scheduled_sampling: bool = False,
        imitation_loss: bool = False,
        imitation_lambda: float = 0.5,
        professor_forcing: bool = False,
        noise_scale: float = 0.3,
    ) -> None:
        super().__init__()
        self.c = c
        self.d_mem = d_mem if d_mem is not None else c.d_model
        self.gru_sequence_loss = gru_sequence_loss
        self.scheduled_sampling = scheduled_sampling
        self.imitation_loss = imitation_loss
        self.imitation_lambda = imitation_lambda
        self.professor_forcing = professor_forcing
        self.noise_scale = noise_scale

        # Shared embedding
        self._emb = nn.Parameter(torch.randn(c.vocab_size, c.d_model) * (c.d_model**-0.5))

        # Single path: shared SWA blocks (all-SWA, no encoder/decoder split)
        self.blocks = nn.ModuleList(Block(c, "swa") for _ in range(n_layers))

        # GRU cell for memory update: [2*d_model, d_mem] (concat h + prev_m)
        self.gru_wz = nn.Linear(c.d_model + self.d_mem, self.d_mem, bias=False)  # update
        self.gru_wr = nn.Linear(c.d_model + self.d_mem, self.d_mem, bias=False)  # reset
        self.gru_wn = nn.Linear(c.d_model + self.d_mem, self.d_mem, bias=False)  # new

        # Attention state projection: h → attention weights
        self.attn_proj = nn.Linear(c.d_model, c.d_head * c.q_heads, bias=False)
        self.attn_norm = RMSNorm(c.q_heads * c.d_head, c.rms_eps)

        # Readout from (h, m, a) concatenation: [d_model + d_mem + n_heads*d_head, d_model]
        attn_out_dim = c.q_heads * c.d_head
        readout_in = c.d_model + self.d_mem + attn_out_dim
        self.readout = nn.Linear(readout_in, c.d_model, bias=False)
        self._readout_in_features = readout_in  # for dynamic widening check

        # Final norm + tied readout
        self.nf = RMSNorm(c.d_model, c.rms_eps)
        if c.logit_bias != "none":
            self.register_buffer("logit_bias", torch.zeros(c.vocab_size))
        else:
            self.logit_bias = None

    def forward(self, idx: torch.Tensor, mask: torch.Tensor) -> torch.Tensor:
        """Thin wrapper over body -> tied_logits -> logits.

        Args:
            idx: Token indices [B, T].
            mask: Attention mask.

        Returns:
            Logits [B, vocab].
        """
        h = self.body(idx, mask)
        return self.tied_logits(h)

    def body(self, idx: torch.Tensor, mask: torch.Tensor, use_checkpointing: bool = False) -> torch.Tensor:
        """Forward: SWA path -> latent generation -> final norm."""
        doc = doc_ids(idx) if DOC_ISOLATION else None
        x = self._emb[idx]
        for block in self.blocks:
            if use_checkpointing:
                x = torch.utils.checkpoint.checkpoint(block, x, mask, doc, use_reentrant=False)
            else:
                x = block(x, mask, doc)
        h = x[:, -1, :]  # [B, d]

        # GRU memory update
        m = torch.zeros(h.shape[0], self.d_mem, device=h.device, dtype=h.dtype)
        concat = torch.cat([h, m], dim=-1)  # [B, d + d_mem]
        z = torch.sigmoid(self.gru_wz(concat))  # update gate
        r = torch.sigmoid(self.gru_wr(concat))  # reset gate
        r_exp = r.repeat_interleave(self.c.d_model // self.d_mem, dim=-1)  # [B, d_model]
        n_cell = torch.tanh(self.gru_wn(torch.cat([r_exp * h, m], dim=-1)))  # new
        m_new = (1 - z) * m + z * n_cell  # [B, d_mem]

        # Attention weights
        a = self.attn_proj(h)  # [B, n_heads * d_head]
        a = self.attn_norm(a)

        # Concatenate h, m, and a for readout
        a_reduced = a.view(a.shape[0], -1)  # [B, n_heads*d_head]
        combined = torch.cat([h, m_new, a_reduced], dim=-1)  # [B, d + d_mem + n_heads*d_head]
        h_read = self.readout(combined)  # [B, d_model]
        return self.nf(h_read)

    def full_loss(
        self,
        idx: torch.Tensor,
        tgt: torch.Tensor,
        mask: torch.Tensor,
        loss_mask: Optional[torch.Tensor] = None,
        use_checkpointing: bool = False,
        label_smoothing: float = 0.0,
        step: int = 0,
        total_steps: int = 50000,
    ) -> torch.Tensor:
        """Exact softmax loss over vocabulary."""
        ls = label_smoothing if label_smoothing is not None else 0.0
        h = self.body(idx, mask, use_checkpointing=use_checkpointing)
        t = tgt[:, -1].reshape(-1)
        logits = self.tied_logits(h)
        if ls > 0.0:
            num_classes = logits.size(-1)
            smooth_target = torch.full_like(logits, ls / num_classes)
            smooth_target.scatter_(1, t.unsqueeze(1), 1.0 - ls)
            loss = -F.log_softmax(logits, dim=-1).mul(smooth_target).sum(dim=-1)
            if loss_mask is None:
                return loss.mean()
            w = loss_mask[:, -1].to(h.dtype)
            return (loss * w).sum() / w.sum().clamp(min=1.0)
        if loss_mask is None:
            return F.cross_entropy(logits, t)
        w = loss_mask[:, -1].to(h.dtype)  # [B]
        nll = F.cross_entropy(logits, t, reduction="none")  # [B]
        return (nll * w).sum() / w.sum().clamp(min=1.0)

    def loss(
        self,
        idx: torch.Tensor,
        tgt: torch.Tensor,
        mask: torch.Tensor,
        loss_mask: Optional[torch.Tensor] = None,
        use_checkpointing: bool = False,
        label_smoothing: float = 0.0,
        step: int = 0,
        total_steps: int = 50000,
    ) -> torch.Tensor:
        """Dispatch to appropriate loss function.
        
        If gru_sequence_loss=True, uses _gru_sequence_loss (GRU readout on full sequence, teacher-forced).
        Otherwise falls back to full_loss (last token only).
        """
        if self.gru_sequence_loss:
            return self._gru_sequence_loss(
                idx, tgt, mask, loss_mask, use_checkpointing, label_smoothing,
                step=step, total_steps=total_steps,
            )
        return self.full_loss(idx, tgt, mask, loss_mask, use_checkpointing, label_smoothing)

    def _apply_ban(self, logits: torch.Tensor) -> torch.Tensor:
        """Apply banned token mask to logits."""
        if getattr(self, 'banned_tokens', None) is not None:
            mask_val = -65504.0 if logits.dtype == torch.float16 else (-32768.0 if logits.dtype == torch.bfloat16 else -1e9)
            logits[:, self.banned_tokens] = mask_val
        if self.logit_bias is not None:
            logits = logits + self.logit_bias
        return logits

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
        
        Key difference from full_loss:
        - full_loss uses body() which only outputs last-token readout
        - _gru_sequence_loss feeds encoder hidden states to the GRU sequentially,
          then uses the GRU readout (concat(h, m)) to predict each token
        
        This trains the GRU to handle multi-step input, matching autoregressive
        generation where the GRU processes one token at a time.
        
        If scheduled_sampling=True, randomly replaces ground-truth tokens with
        model predictions during the GRU loop (10% at start, linearly increasing
        to 50% by end of training). This forces the GRU to learn recovery from
        its own mistakes, reducing training-inference distribution mismatch.
        
        If imitation_loss=True, adds an imitation loss term that penalizes
        divergence between GRU hidden states from teacher-forced mode vs.
        self-generated mode. This is from DYSI (Lin & Joty, 2023) and directly
        targets exposure bias by making the GRU behave indistinguishably
        regardless of input source.
        
        Process:
        1. Encode input through SWA blocks -> [B, T, d_model]
        2. For each position t: feed h_t to GRU -> get (m_t, h_out_t)
        3. Readout: concat(h_out_t, m_t) -> logits_t
        4. Predict tgt[t+1] from logits_t
        5. Backprop through entire GRU sequence
        6. If imitation_loss: also run self-generated mode and compute MSE loss
        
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

        # Check if imitation loss is enabled
        use_imitation = self.imitation_loss
        imitation_lambda = self.imitation_lambda

        # Check if professor forcing is enabled
        use_professor = self.professor_forcing
        noise_scale = self.noise_scale

        # Run encoder to get per-position hidden states
        doc = doc_ids(idx) if DOC_ISOLATION else None
        x = self._emb[idx]  # [B, T, d]

        # Professor Forcing: add noise to input embeddings
        if use_professor:
            # Noise scale decreases over training (like scheduled sampling)
            if total_steps > 0:
                current_noise = noise_scale * (1.0 - 0.5 * min(step / total_steps, 1.0))
            else:
                current_noise = noise_scale
            x = x + torch.randn_like(x) * current_noise

        for block in self.blocks:
            if use_checkpointing:
                x = torch.utils.checkpoint.checkpoint(
                    block, x, mask, doc, use_reentrant=False,
                    preserve_rng_state=False,
                )
            else:
                x = block(x, mask, doc)  # [B, T, d]

        # ---- TEACHER-FORCED MODE ----
        # Initialize GRU memory
        m_tf = torch.zeros(B, self.d_mem, device=x.device, dtype=x.dtype)
        hidden_states_tf = []  # Store GRU hidden states for imitation loss

        for t in range(T):
            h_t = x[:, t, :]  # [B, d]

            # One GRU step
            concat = torch.cat([h_t, m_tf], dim=-1)  # [B, d + d_mem]
            z = torch.sigmoid(self.gru_wz(concat))  # update gate [B, d_mem]
            r = torch.sigmoid(self.gru_wr(concat))  # reset gate [B, d_mem]
            n_cell = torch.tanh(self.gru_wn(torch.cat([r.repeat_interleave(self.c.d_model // self.d_mem, dim=-1) * h_t, m_tf], dim=-1)))  # new
            m_tf = (1 - z) * m_tf + z * n_cell  # [B, d_mem]

            # Store hidden state for imitation loss
            if use_imitation:
                hidden_states_tf.append(m_tf.clone())

        # ---- SELF-GENERATED MODE (for imitation loss) ----
        m_sg = torch.zeros(B, self.d_mem, device=x.device, dtype=x.dtype)
        hidden_states_sg = []

        if use_imitation:
            current_input = idx.clone()
            for t in range(T):
                h_t = x[:, t, :]  # [B, d]

                # Professor Forcing: add noise to hidden state
                if use_professor:
                    if total_steps > 0:
                        current_noise = noise_scale * (1.0 - 0.5 * min(step / total_steps, 1.0))
                    else:
                        current_noise = noise_scale
                    h_t = h_t + torch.randn_like(h_t) * current_noise

                # One GRU step
                concat = torch.cat([h_t, m_sg], dim=-1)
                z = torch.sigmoid(self.gru_wz(concat))
                r = torch.sigmoid(self.gru_wr(concat))
                n_cell = torch.tanh(self.gru_wn(torch.cat([r.repeat_interleave(self.c.d_model // self.d_mem, dim=-1) * h_t, m_sg], dim=-1)))
                m_sg = (1 - z) * m_sg + z * n_cell

                hidden_states_sg.append(m_sg.clone())

                # Sample next token from the GRU's own prediction
                if t < T - 1:
                    # Build readout for this timestep
                    a = self.attn_proj(h_t)
                    a = self.attn_norm(a)
                    a_reduced = a.view(a.shape[0], -1)
                    combined = torch.cat([h_t, m_sg, a_reduced], dim=-1)
                    h_read = self.readout(combined)
                    h_norm = self.nf(h_read)
                    logits_t = self._apply_ban(h_read @ self._emb.t())
                    probs = F.softmax(logits_t, dim=-1)
                    next_token = torch.multinomial(probs, 1).squeeze(-1)
                    current_input[:, t + 1] = next_token

        # ---- COMPUTE IMITATION LOSS ----
        imitation_loss = torch.tensor(0.0, device=x.device, dtype=x.dtype)
        if use_imitation:
            # Compute MSE between hidden states at each timestep
            mse_losses = []
            for t in range(T):
                mse = F.mse_loss(hidden_states_tf[t], hidden_states_sg[t].detach())
                mse_losses.append(mse)
            imitation_loss = torch.stack(mse_losses).mean()

        # ---- COMPUTE CE LOSS (teacher-forced mode) ----
        # Re-run teacher-forced mode with logits collection
        m = torch.zeros(B, self.d_mem, device=x.device, dtype=x.dtype)
        all_logits = []
        current_input = idx.clone()

        for t in range(T):
            h_t = x[:, t, :]  # [B, d]

            # Professor Forcing: add noise to hidden state
            if use_professor:
                if total_steps > 0:
                    current_noise = noise_scale * (1.0 - 0.5 * min(step / total_steps, 1.0))
                else:
                    current_noise = noise_scale
                h_t = h_t + torch.randn_like(h_t) * current_noise

            # One GRU step
            concat = torch.cat([h_t, m], dim=-1)  # [B, d + d_mem]
            z = torch.sigmoid(self.gru_wz(concat))  # update gate [B, d_mem]
            r = torch.sigmoid(self.gru_wr(concat))  # reset gate [B, d_mem]
            n_cell = torch.tanh(self.gru_wn(torch.cat([r.repeat_interleave(self.c.d_model // self.d_mem, dim=-1) * h_t, m], dim=-1)))  # new
            m = (1 - z) * m + z * n_cell  # [B, d_mem]

            # Attention weights
            a = self.attn_proj(h_t)  # [B, n_heads * d_head]
            a = self.attn_norm(a)
            a_reduced = a.view(a.shape[0], -1)  # [B, n_heads*d_head]

            # Readout: concat(h_t, m, a) -> d_model
            combined = torch.cat([h_t, m, a_reduced], dim=-1)  # [B, d + d_mem + n_heads*d_head]
            h_read = self.readout(combined)  # [B, d_model]

            # Norm + tied logits
            h_norm = self.nf(h_read)
            logits_t = self._apply_ban(h_read @ self._emb.t())  # [B, vocab]
            all_logits.append(logits_t)

            # Scheduled sampling: replace ground-truth with model prediction
            if sched_rate > 0.0 and t < T - 1:
                # Sample from softmax distribution (temperature=1.0)
                probs = F.softmax(logits_t, dim=-1)
                next_token = torch.multinomial(probs, 1).squeeze(-1)  # [B]
                current_input[:, t + 1] = next_token

        # Stack all logits: [B, T, vocab] -> [B*(T-1), vocab]
        # Drop the last logit (position T-1 has no target)
        all_logits = torch.stack(all_logits, dim=1)[:, :-1, :]  # [B, T-1, vocab]
        logits_flat = all_logits.reshape(-1, vocab)  # [B*(T-1), vocab]

        # Target: predict next token at each position (positions 1..T-1)
        tgt_flat = tgt[:, 1:].reshape(-1)  # [B*(T-1)]

        if ls > 0.0:
            num_classes = logits_flat.size(-1)
            smooth_target = torch.full_like(logits_flat, ls / num_classes)
            smooth_target.scatter_(1, tgt_flat.unsqueeze(1), 1.0 - ls)
            ce_loss = -F.log_softmax(logits_flat, dim=-1).mul(smooth_target).sum(dim=-1)
            if loss_mask is None:
                ce_loss = ce_loss.mean()
            else:
                mask_flat = loss_mask[:, 1:].reshape(-1).to(h_norm.dtype)
                ce_loss = (ce_loss * mask_flat).sum() / mask_flat.sum().clamp(min=1.0)
        else:
            if loss_mask is None:
                ce_loss = F.cross_entropy(logits_flat, tgt_flat)
            else:
                mask_flat = loss_mask[:, 1:].reshape(-1).to(h_norm.dtype)
                nll = F.cross_entropy(logits_flat, tgt_flat, reduction="none")
                ce_loss = (nll * mask_flat).sum() / mask_flat.sum().clamp(min=1.0)

        # Total loss = CE loss + lambda * imitation loss
        if use_imitation:
            return ce_loss + imitation_lambda * imitation_loss
        return ce_loss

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
        h = self.body(idx, mask, use_checkpointing=use_checkpointing)
        t = tgt[:, -1].reshape(-1)
        logits = self.tied_logits(h)
        return F.cross_entropy(logits, t)

    def stored_params(self) -> int:
        """Parameter count: embedding + blocks + GRU + attn + readout + norm."""
        d = self.c.d_model
        vocab = self.c.vocab_size
        n = self.blocks.__len__()
        dm = self.d_mem
        h = self.c.q_heads
        hd = self.c.d_head

        # Embedding
        emb = vocab * d

        # Norms: final_norm only
        norms = d

        # MLP per block: W1, W2, W3 each [d, d_ff]
        mlp = 3 * d * self.c.d_ff

        # SWA body per block (mixer only, no norms)
        swa_cost = (
            d * h * hd  # wq
            + 2 * d * self.c.kv_heads * hd  # wk, wv
            + h * hd * d  # wo
        )
        # body includes block norms (2*d) + mixer + mlp for each block
        body = n * (2 * d + swa_cost + mlp)

        # GRU: wz, wr, wn each [d+dm, dm]
        gru = 3 * (d + dm) * dm

        # Attention projection + norm
        attn = d * h * hd + h * hd

        # Readout: [d + dm + h*hd, d]
        readout = (d + dm + h * hd) * d

        return emb + norms + body + gru + attn + readout
