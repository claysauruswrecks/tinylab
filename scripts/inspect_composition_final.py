#!/usr/bin/env python3
"""Inspect the final trained CompositionModel checkpoint.

Usage:
    python scripts/inspect_composition_final.py
    python scripts/inspect_composition_final.py checkpoints/final_composition__d256__4l256__lr0p01__uni__131072__20261216_0105.pt
"""

import argparse
import os, sys, torch
from pathlib import Path

# Environment
for k in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ[k] = "12"
os.environ["TORCHINDUCTOR_FREEZING"] = "1"
os.environ["TORCHINDUCTOR_CPP_CACHE_PRECOMPILE_HEADERS"] = "0"

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tinylab.config import Config
from tinylab.train import build_model

DEFAULT_CKPT = Path(__file__).resolve().parents[1] / "checkpoints" / "final_composition__d256__4l256__lr0p01__uni__131072__20261216_0105.pt"


def main():
    parser = argparse.ArgumentParser(description="Inspect CompositionModel checkpoint")
    parser.add_argument("checkpoint", nargs="?", default=None, help="Path to checkpoint file")
    args = parser.parse_args()

    ckpt_path = Path(args.checkpoint) if args.checkpoint else DEFAULT_CKPT
    if not ckpt_path.exists():
        print(f"ERROR: checkpoint not found: {ckpt_path}")
        sys.exit(1)

    # ── Load checkpoint ──────────────────────────────────────────────
    ckpt = torch.load(ckpt_path, map_location="cpu", weights_only=False)
    raw_config = ckpt.get("config", {})
    sd = ckpt.get("model_state", ckpt)

    # ── Build config from checkpoint ─────────────────────────────────
    config = Config()
    ckpt_model = raw_config.get("model", {})
    ckpt_data = raw_config.get("data", {})

    apply_keys = [
        "d_model", "n_layers", "d_ff", "window", "act", "readout",
        "vocab_size", "layer_types", "logit_bias",
        "logo", "logo_pool_ratio", "logo_window",
        "logo_local_mode", "logo_local_window", "logo_local_chunk_size",
        "logo_local_recurrent",
        "logo_global_window", "logo_global_chunk_size",
        "logo_global_recurrent",
        "d_head", "q_heads", "kv_heads",
        "chunk_size", "n_rounds",
        "n_experts", "k_experts", "re_inject",
        "nope_layers", "nope_log_a",
        "mol_enabled", "mol_d_thin", "mol_n_blocks", "mol_k_active",
        "mol_d_ff", "mol_n_shared", "mol_load_balancing_coef", "mol_layers",
        "sample_softmax", "n_negatives", "gating_type", "spark_density",
        "adaptive_softmax", "chunks",
        "hapax", "hapax_window",
        "lookup_ffn", "lookup_hash_bits", "lookup_n_hashes",
        "stochastic_act", "stochastic_sparsity", "venom_sparsity",
        "wasi_rank", "n_shared",
        "rms_eps", "rope_base", "rope_window",
        "mamba3_mimo_rank", "mamba3_trapezoidal", "mamba3_bc_norm",
        # LoGo DeepLoop / Compositional fields
        "logo_anchor_local_mode", "logo_looped_local_mode",
        "logo_n_state", "logo_dt_min", "logo_dt_max",
        "logo_reinject_chunk_size",
        "logo_gate", "logo_ctx_norm", "logo_hymba",
        "logo_hymba",
    ]

    for key in apply_keys:
        if key in ckpt_model:
            val = ckpt_model[key]
            if key == "mol_layers" and isinstance(val, list):
                val = tuple(val)
            object.__setattr__(config.model, key, val)

    if "sequence_length" in ckpt_data:
        object.__setattr__(config.data, "sequence_length", ckpt_data["sequence_length"])

    # ── Build model ──────────────────────────────────────────────────
    build_kwargs = {}
    for _k in (
        "chunk_size", "adaptive_softmax", "chunks",
        "logo_local_mode", "logo_local_window", "logo_local_chunk_size",
        "logo_local_recurrent", "logo_global_window", "logo_global_chunk_size",
        "logo_global_recurrent", "n_rounds", "re_inject", "nope_layers",
        "sample_softmax", "n_negatives", "gating_type", "spark_density",
        "hapax", "hapax_window", "lookup_ffn", "lookup_hash_bits", "lookup_n_hashes",
        "stochastic_act", "stochastic_sparsity", "venom_sparsity", "wasi_rank", "n_shared",
        "mol_enabled", "mol_d_thin", "mol_n_blocks", "mol_k_active",
        "mol_d_ff", "mol_n_shared", "mol_load_balancing_coef",
        "logo", "logo_pool_ratio", "logo_window",
        "mamba3_mimo_rank", "mamba3_trapezoidal", "mamba3_bc_norm",
        # LoGo DeepLoop / Compositional fields
        "logo_anchor_local_mode", "logo_looped_local_mode",
        "logo_n_state", "logo_dt_min", "logo_dt_max",
        "logo_reinject_chunk_size",
        "logo_gate", "logo_ctx_norm", "logo_hymba",
    ):
        _v = getattr(config.model, _k, None)
        if _v is not None:
            build_kwargs[_k] = _v

    model = build_model(config, "composition", **build_kwargs)
    model.eval()

    # Load weights
    sd_load = ckpt.get("model_state", ckpt)
    result = model.load_state_dict(sd_load, strict=False)

    # ── Print results ────────────────────────────────────────────────
    print("=" * 70)
    print(f"CHECKPOINT INSPECTION: {ckpt_path.name}")
    print("=" * 70)

    # File info
    fsize = ckpt_path.stat().st_size
    print(f"\nFile size: {fsize / 1e6:.1f} MB")
    print(f"run_name: {ckpt.get('run_name', 'N/A')}")
    print(f"best_val_loss: {ckpt.get('best_val_loss', 'N/A')}")
    print(f"step: {ckpt.get('step', 'N/A')}")
    print(f"tokens_seen: {ckpt.get('tokens_seen', 'N/A')}")

    # Load result
    print(f"\nLoad result: {len(result.missing_keys)} missing, {len(result.unexpected_keys)} unexpected")

    # Model structure
    stored = sum(p.numel() for p in model.parameters())
    trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
    print(f"\nModel structure:")
    print(f"  Total params:   {stored:,}")
    print(f"  Trainable params: {trainable:,}")
    print(f"  n_rounds:       {model.n_rounds}")
    print(f"  n_blocks:       {model.n_blocks}")
    print(f"  n_looped:       {model.n_looped}")
    print(f"  N (unrolled):   {model.N}")
    print(f"  alpha:          {model.alpha}")
    print(f"  beta:           {model.beta}")
    print(f"  re_inject:      {model.re_inject}")
    print(f"  mol_enabled:    {model.mol_enabled}")
    print(f"  layer_types:    {model.layer_types}")
    print(f"  d_model:        {config.model.d_model}")
    print(f"  d_ff:           {config.model.d_ff}")
    print(f"  window:         {config.model.window}")
    print(f"  vocab_size:     {config.model.vocab_size}")
    print(f"  logo:           {config.model.logo}")
    print(f"  logo_local_mode: {config.model.logo_local_mode}")

    # Weight tying
    print(f"\nWeight tying:")
    shared_ssd = model._global_ssd
    for i, blk in enumerate(model.blocks):
        s = getattr(blk.mixer, '_logo_shared_ssd', None)
        if s is not None:
            print(f"  Block {i} _logo_shared_ssd == _global_ssd: {id(s) == id(shared_ssd)}")

    # Gradient flow
    print(f"\nGradient flow check:")
    torch.set_grad_enabled(True)
    model.train()
    B, T = 1, 64
    idx = torch.randint(0, config.model.vocab_size, (B, T))
    mask = torch.ones(B, T, dtype=torch.bool)
    logits = model(idx, mask)
    loss = torch.nn.functional.cross_entropy(logits, idx[:, -1])
    loss.backward()
    model.eval()

    no_grad = []
    zero_grad = []
    good_grad = []
    nan_grad = []

    for name, p in model.named_parameters():
        if p.grad is None:
            no_grad.append(name)
        elif torch.isnan(p.grad).any():
            nan_grad.append(name)
        elif p.grad.abs().mean() < 1e-9:
            zero_grad.append(name)
        else:
            good_grad.append(name)

    total = len(list(model.named_parameters()))
    print(f"  Total params: {total}")
    print(f"  Good gradients: {len(good_grad)} ({100*len(good_grad)/total:.1f}%)")
    print(f"  Zero gradients: {len(zero_grad)} ({100*len(zero_grad)/total:.1f}%)")
    print(f"  No gradients:   {len(no_grad)} ({100*len(no_grad)/total:.1f}%)")
    print(f"  NaN gradients:  {len(nan_grad)} ({100*len(nan_grad)/total:.1f}%)")

    if no_grad:
        print(f"\n  No gradient params ({len(no_grad)}):")
        for n in no_grad[:15]:
            print(f"    {n}")

    if zero_grad:
        print(f"\n  Zero gradient params ({len(zero_grad)}):")
        for n in zero_grad[:15]:
            print(f"    {n}")

    if nan_grad:
        print(f"\n  NaN gradient params ({len(nan_grad)}):")
        for n in nan_grad:
            print(f"    {n}")

    # Per-block gradient stats
    print(f"\nPer-block gradient stats:")
    for i, blk in enumerate(model.blocks):
        grads = [p.grad.abs().mean().item() for p in blk.parameters() if p.grad is not None and p.grad.abs().mean() > 0]
        if grads:
            print(f"  Block {i} ({model.layer_types[i]}): mean={sum(grads)/len(grads):.2e}, min={min(grads):.2e}, max={max(grads):.2e}, n={len(grads)}")
        else:
            print(f"  Block {i} ({model.layer_types[i]}): NO GRADIENTS")

    # Generation test
    print(f"\nGeneration test (B=1, T=64, generate 16 tokens):")
    model.eval()
    torch.set_grad_enabled(False)

    def pad_to_window(seq, window=64):
        if seq.shape[-1] % window == 0:
            return seq
        pad = window - (seq.shape[-1] % window)
        pad_tok = torch.full((1, pad), 0, dtype=seq.dtype, device=seq.device)
        return torch.cat([seq, pad_tok], dim=-1)

    window = getattr(config.model, "window", 64)
    prompt = torch.randint(0, config.model.vocab_size, (1, 64))
    prompt = pad_to_window(prompt, window)
    real_len = prompt.shape[-1]
    mask = torch.ones(1, prompt.shape[-1], dtype=torch.bool)

    with torch.no_grad():
        for i in range(16):
            prompt = pad_to_window(prompt, window)
            new_T = prompt.shape[-1]
            mask = torch.ones(1, new_T, dtype=torch.bool)
            logits = model(prompt, mask)
            if logits.dim() == 2:
                next_token = logits.argmax(dim=-1, keepdim=True)
            else:
                next_token = logits[:, -1:].argmax(dim=-1, keepdim=True)
            prompt = torch.cat([prompt, next_token], dim=-1)

    gen_ids = prompt[0, real_len:].tolist()
    print(f"  Generated tokens (first 20): {gen_ids[:20]}")
    print(f"  Final logit shape: {logits.shape}")
    print(f"\nDone.")


if __name__ == "__main__":
    main()
