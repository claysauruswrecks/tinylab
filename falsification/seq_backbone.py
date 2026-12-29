#!/usr/bin/env python3
"""Shared causal sequence backbone for K3 / K6 / K7.

The 2026-12-27 falsification audit found that the original K3/K6/K7
"looped byte models" had NO cross-time mixing: their recurrent state was
applied identically to every position in parallel (a fixed per-channel
rotation broadcast over T), so each position's prediction depended only
on the current byte. The "recurrence" carried no information about
preceding bytes, and the mechanism comparisons measured noise.

This module gives those three tests one shared, genuinely causal
backbone so the mechanism under test is the ONLY difference between arms:

    x_t     = Embed(idx_t)                                  [B, d]
    for each block b (state phi_b, h_b = h_re + i*h_im):
        delta_t = mechanism_b(x_t, h_b)          # the component under test
        phi_t   = accumulate(phi_{b,t-1} + delta_t)
        h_re_t  = decay * (cos(phi_t)*h_re - sin(phi_t)*h_im) + B_re x_t
        h_im_t  = decay * (sin(phi_t)*h_re + cos(phi_t)*h_im) + B_im x_t
    logits_t = Readout(concat_b [h_re_t ; h_im_t])

The loop over t is sequential, so position t only ever sees bytes <= t
(true causality, valid next-byte prediction). Rotation is done with real
arithmetic on (h_re, h_im) — no complex autograd needed.

Mechanism modes (the pluggable component; each test picks one):

    "plain"     delta = W_delta @ x_t; float accumulator (mod 2pi).
                The control arm for K3/K6/K7.
    "int256"    delta = STE-round(W_delta @ x_t) to an integer level;
                INTEGER accumulator mod 256 — exact, zero drift over any
                length. K3's Z256 arm (audit: h_t = decay*rotate(h_{t-1},
                delta_t) + B x_t with integer phase).
    "z256_ste"  delta = STE-quantize(W_delta @ x_t) to 256 levels; float
                accumulator. K7's arm (does 8-bit phase quantization with
                a straight-through estimator train?).
    "kerr"      delta = omega + kappa * a/(1+a), a=|h_{t-1}| — saturating
                amplitude-dependent (Kerr) phase; float accumulator. K6's arm.
                (Unbounded kappa*|h|^2 diverged; feedback is now bounded.)

Shared train/eval helpers keep the three tests' protocols identical
(all-position teacher forcing, fixed seeds, chunked bpb evaluation).

Usage: see falsification/k3_integer_phase.py, k6_kerr_channels.py,
       k7_z256_phases.py.
"""

from __future__ import annotations

import math
import os

# Set threading BEFORE importing torch.
os.environ.setdefault("OMP_NUM_THREADS", "12")
os.environ.setdefault("MKL_NUM_THREADS", "12")

import torch
import torch.nn as nn
import torch.nn.functional as F

TWO_PI = 2.0 * math.pi


def ste_quantize(x: torch.Tensor, levels: int = 256) -> torch.Tensor:
    """Quantize x to `levels` integer steps with a straight-through estimator.

    Forward: round to the nearest integer level (discrete). Backward:
    gradient flows through as if quantization were the identity, so the
    preceding projection still trains. This is the standard STE trick.
    """
    quantized = torch.round(x)
    return x + (quantized - x).detach()


class PhaseBlock(nn.Module):
    """One causal recurrent block with a pluggable phase mechanism.

    State (per block, carried across t): phase accumulator `phi` and
    complex hidden `h = h_re + i*h_im`. Both start at zero each sequence
    (PhaseRNN owns the state and passes it in/out of `step`).
    """

    def __init__(self, d_model: int, mode: str, delta_bits: int | None = None):
        super().__init__()
        self.mode = mode
        self.d = d_model
        self.integer_phase = mode == "int256"
        # Optional coarse phase grid (plan §5 K3 "int256 magnitude 4-bit"
        # reporting arm). None = current behaviour (round to integer, i.e.
        # an 8-bit grid over the mod-256 phase). delta_bits=4 snaps the
        # increment to 16 evenly spaced levels spanning [0, 256).
        self.delta_bits = delta_bits

        if self.mode == "kerr":
            # Amplitude-dependent phase: no input projection for delta.
            # Feedback is SATURATING: delta = omega + kappa * a/(1+a), a=|h|.
            # The unbounded quadratic kappa*|h|^2 diverged in training
            # (gradient through amp_sq grows with |h|; BPTT exploded -> nan).
            # a/(1+a) is bounded in [0,1), monotone, derivative <= 1 —
            # same mechanism (amplitude-dependent phase), stable feedback.
            self.omega = nn.Parameter(torch.full((d_model,), 0.1))
            self.kappa = nn.Parameter(torch.full((d_model,), 0.05))
        else:
            # plain / int256 / z256_ste: learned input-dependent increment.
            self.w_delta = nn.Linear(d_model, d_model, bias=False)

        # Complex input projection: one Linear producing [B, 2d] -> (B_re, B_im).
        self.b_in = nn.Linear(d_model, 2 * d_model, bias=False)
        # Per-channel decay gate in (0, 1); init ~0.9.
        self.decay_logit = nn.Parameter(torch.full((d_model,), 2.2))  # sigmoid(2.2)~0.9

    def step(self, x: torch.Tensor, phi, h_re: torch.Tensor, h_im: torch.Tensor):
        """Advance one timestep. x: [B, d]. Returns (phi, h_re, h_im).

        Causal: the new state depends only on (x_t, previous state).
        """
        b_re, b_im = self.b_in(x).chunk(2, dim=-1)  # each [B, d]

        # --- mechanism: phase increment delta_t ---
        if self.mode == "kerr":
            # Saturating amplitude feedback (see __init__): bounded, stable.
            amp = (h_re * h_re + h_im * h_im).clamp_min(0).sqrt()  # |h|
            delta = self.omega + self.kappa * (amp / (1.0 + amp))
        else:
            raw = self.w_delta(x)
            if self.mode in ("int256", "z256_ste"):
                if self.delta_bits is not None:
                    # Coarse phase grid (plan §5 K3 4-bit reporting arm):
                    # snap the increment to 2**delta_bits evenly spaced
                    # levels spanning [0, 256). delta_bits=8 reproduces
                    # ste_quantize(raw, 256) exactly.
                    step = 256.0 / (2 ** self.delta_bits)
                    q = torch.round(raw / step) * step
                    delta = raw + (q - raw).detach()
                else:
                    delta = ste_quantize(raw, 256)
            else:
                delta = raw

        # --- accumulate phase ---
        if self.integer_phase:
            # Integer accumulator mod 256: exact, zero drift (K3 hypothesis).
            if phi is None:
                phi = torch.zeros_like(delta, dtype=torch.int32)
            phi = (phi + delta.to(torch.int32)) % 256
            angle = phi.to(x.dtype) * (TWO_PI / 256.0)
        else:
            if phi is None:
                phi = torch.zeros_like(delta)
            phi = (phi + delta) % TWO_PI
            angle = phi

        # --- rotate + decay + input (causal recurrence) ---
        decay = torch.sigmoid(self.decay_logit)
        cos_a = torch.cos(angle)
        sin_a = torch.sin(angle)
        new_h_re = decay * (cos_a * h_re - sin_a * h_im) + b_re
        new_h_im = decay * (sin_a * h_re + cos_a * h_im) + b_im
        return phi, new_h_re, new_h_im


class PhaseRNN(nn.Module):
    """Causal phase-RNN sequence model shared by K3/K6/K7.

    Args:
        vocab_size: byte vocabulary (256).
        d_model: hidden width per block.
        n_blocks: number of recurrent blocks (states summed at readout).
        mode: phase mechanism — "plain" | "int256" | "z256_ste" | "kerr".
    """

    def __init__(self, vocab_size: int = 256, d_model: int = 128,
                 n_blocks: int = 3, mode: str = "plain",
                 delta_bits: int | None = None):
        super().__init__()
        if mode not in ("plain", "int256", "z256_ste", "kerr"):
            raise ValueError(f"unknown phase mode: {mode}")
        self.mode = mode
        self.d = d_model
        self.n_blocks = n_blocks
        self.embed = nn.Embedding(vocab_size, d_model)
        self.blocks = nn.ModuleList(
            PhaseBlock(d_model, mode, delta_bits=delta_bits)
            for _ in range(n_blocks))
        self.readout = nn.Linear(n_blocks * 2 * d_model, vocab_size)

    def forward(self, idx: torch.Tensor) -> torch.Tensor:
        """idx: [B, T] byte indices -> logits [B, T, vocab]. Causal."""
        B, T = idx.shape
        x = self.embed(idx)  # [B, T, d]

        # Per-block state: phase + (h_re, h_im), all zero at sequence start.
        phi = [None] * self.n_blocks
        h_re = [torch.zeros(B, self.d, device=idx.device, dtype=x.dtype)
                for _ in range(self.n_blocks)]
        h_im = [torch.zeros(B, self.d, device=idx.device, dtype=x.dtype)
                for _ in range(self.n_blocks)]

        logits = []
        for t in range(T):
            xt = x[:, t]  # [B, d]
            zs = []
            for b, block in enumerate(self.blocks):
                phi[b], h_re[b], h_im[b] = block.step(xt, phi[b], h_re[b], h_im[b])
                zs.append(h_re[b])
                zs.append(h_im[b])
            z = torch.cat(zs, dim=-1)  # [B, n_blocks*2d]
            logits.append(self.readout(z))
        return torch.stack(logits, dim=1)  # [B, T, vocab]


def train_phase_rnn(model: nn.Module, train_tokens: torch.Tensor,
                    seq_len: int = 64, epochs: int = 2, lr: float = 1e-3,
                    device: torch.device | None = None) -> dict:
    """Train on ALL positions of every chunk (teacher forcing). Shared by K3/K6/K7."""
    device = device or torch.device("cpu")
    model = model.to(device)
    opt = torch.optim.Adam(model.parameters(), lr=lr)
    n = train_tokens.shape[0]
    total, nb = 0.0, 0
    for _ in range(epochs):
        for start in range(0, n - seq_len, seq_len):
            x = train_tokens[start:start + seq_len].unsqueeze(0).to(device)
            y = train_tokens[start + 1:start + seq_len + 1].unsqueeze(0).to(device)
            opt.zero_grad()
            logits = model(x)  # [1, T, vocab]
            loss = F.cross_entropy(logits.reshape(-1, logits.shape[-1]), y.reshape(-1))
            loss.backward()
            opt.step()
            total += loss.item()
            nb += 1
    return {"avg_loss": total / max(nb, 1), "batches": nb}


@torch.no_grad()
def eval_bpb(model: nn.Module, test_tokens: torch.Tensor, seq_len: int = 64,
             device: torch.device | None = None) -> float:
    """Mean bits-per-byte on held-out tokens (chunked, causal). Shared by K3/K6/K7."""
    device = device or torch.device("cpu")
    model = model.to(device).eval()
    total_lp, total_tok = 0.0, 0
    n = test_tokens.shape[0]
    for start in range(0, n - seq_len, seq_len):
        x = test_tokens[start:start + seq_len].unsqueeze(0).to(device)
        y = test_tokens[start + 1:start + seq_len + 1].unsqueeze(0).to(device)
        logits = model(x)
        log_probs = F.log_softmax(logits, dim=-1)
        lp = log_probs.gather(2, y.unsqueeze(-1)).squeeze(-1)  # [1, T]
        total_lp += lp.sum().item()
        total_tok += y.numel()
    return -total_lp / (total_tok * math.log(2))


def count_params(model: nn.Module) -> int:
    return sum(p.numel() for p in model.parameters())