"""P-sweep: test p values 0.10, 0.05, 0.00 for gradient flow.

Trains 200 steps at each p, then measures gradient magnitudes
in all blocks and reports loss convergence.
"""

import os, sys, json, math
os.environ.setdefault("OMP_NUM_THREADS", "12")
os.environ.setdefault("MKL_NUM_THREADS", "12")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "12")
sys.path.insert(0, "/Users/couchetard/openagent-workspace/private/tinylab")

import torch
import torch.nn as nn
from pathlib import Path

from tinylab.config import Config
from tinylab.train import build_model

def section(title):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")

def measure_gradients(model):
    """Measure mean absolute gradient per block."""
    results = {}
    for i, block in enumerate(model.blocks):
        grads = []
        for param in block.parameters():
            if param.grad is not None:
                grads.append(param.grad.abs().mean().item())
        if grads:
            results[f"block_{i}"] = {
                "mean": sum(grads) / len(grads),
                "min": min(grads),
                "max": max(grads),
                "count": len(grads),
            }
    return results

def train_and_measure(p_value, num_steps=200, batch_size=32, seq_len=256):
    """Train model with given p value and measure gradients."""
    section(f"Training p={p_value:.2f} ({num_steps} steps)")

    # Load config from existing checkpoint
    ckpt_path = Path("/Users/couchetard/openagent-workspace/private/tinylab/checkpoints/final_composition__d256__5l256__lr0p01__uni__131072__20261206_0448.pt")
    raw = torch.load(ckpt_path, map_location="cpu", weights_only=False)
    ckpt_config = raw.get("config", {})
    ckpt_model = ckpt_config.get("model", {})

    # Build a fresh config from checkpoint
    config = Config()

    # Build model from checkpoint config — only pass known kwargs
    _ALLOWED_KWARGS = {"adaptive_softmax", "additive_noise_std", "chunk_size", "chunks",
        "coda_layers", "core_blocks", "d_ff", "d_mem", "d_model", "decay_patience",
        "decoder_layers", "depth_sampler", "depth_scale", "discovery_lambda",
        "early_exit", "encoder_layers", "eps", "exit_patience", "exit_threshold",
        "expon_scale", "fixed_init", "fp_thresh", "gamma_alpha", "gamma_scale",
        "gating_type", "hapax", "hapax_window", "imitation_lambda",
        "imitation_use_hidden_mse", "init_std", "latent_tokens", "logo",
        "logo_dt_max", "logo_dt_min", "logo_global_chunk_size",
        "logo_global_recurrent", "logo_global_window", "logo_local_chunk_size",
        "logo_local_mode", "logo_local_recurrent", "logo_local_window",
        "logo_n_state", "logo_pool_ratio", "logo_window", "lookup_ffn",
        "lookup_hash_bits", "lookup_n_hashes", "loop_r", "mamba3_bc_norm",
        "mamba3_mimo_rank", "mamba3_trapezoidal", "max_iter", "max_iter_dist",
        "max_r", "moe_routes", "moe_routing", "mol_d_ff", "mol_d_thin",
        "mol_enabled", "mol_k_active", "mol_layers", "mol_load_balancing_coef",
        "mol_n_blocks", "mol_n_shared", "n_chains", "n_layers", "n_negatives",
        "n_rounds", "n_shared", "neg_floor", "neg_power", "nope_layers",
        "outlier_quantile", "prelude_layers", "re_inject", "readout",
        "sample_softmax", "sliding_window", "spark_density", "stepsize",
        "stepsize_decay", "stepsize_decay_eval", "stochastic_act",
        "stochastic_sparsity", "unlikelihood_alpha", "unlikelihood_level",
        "unlikelihood_window", "use_checkpointing", "venom_sparsity",
        "wasi_rank", "window"}

    build_kwargs = {}
    for key in ckpt_model:
        if key in _ALLOWED_KWARGS:
            build_kwargs[key] = ckpt_model[key]

    model = build_model(config, "composition", **build_kwargs)
    model.train()

    # Compute p-specific scaling
    n_looped = config.model.n_layers - 1
    n_rounds = config.model.n_rounds or 2
    N = n_looped * n_rounds
    alpha = (2 * N) ** p_value
    beta = (1.0 / (8 * N)) ** p_value
    init_alpha_reinject = beta  # same as beta

    # Manually set the scaling (override __init__ defaults)
    model.alpha = alpha
    if hasattr(model, "reinject_gate"):
        beta = 1.0 / (8 * N) ** p_value
        gate_init = math.log(beta / (1 - beta))
        model.reinject_gate.data.fill_(gate_init)

    print(f"  N={N}, alpha={alpha:.4f}, beta={beta:.4f}, reinject={init_alpha_reinject:.4f}")
    print(f"  β/α ratio = {beta/alpha:.4f}")

    # Create dummy data (uniform vocab)
    torch.manual_seed(42)
    data = torch.randint(0, 256, (batch_size, seq_len))
    target = torch.roll(data, -1, dims=1)
    target[:, -1] = 0  # mask last position

    # Optimizer
    optimizer = torch.optim.AdamW(model.parameters(), lr=3e-4, weight_decay=0.1)

    losses = []
    grad_history = []

    for step in range(num_steps):
        optimizer.zero_grad()
        loss = model.full_loss(data, target, torch.ones(batch_size, seq_len, dtype=torch.bool))
        loss.backward()

        # Clip gradients
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)

        optimizer.step()

        losses.append(loss.item())

        # Measure gradients every 50 steps
        if step % 50 == 0 or step == num_steps - 1:
            grads = measure_gradients(model)
            grad_history.append({"step": step, "grads": grads})

    # Final gradient measurement
    final_grads = measure_gradients(model)

    avg_loss = sum(losses[-50:]) / 50  # last 50 steps
    first_loss = losses[0]

    return {
        "p": p_value,
        "alpha": alpha,
        "beta": beta,
        "beta_over_alpha": beta / alpha,
        "first_loss": first_loss,
        "final_loss": avg_loss,
        "loss_change": avg_loss - first_loss,
        "final_grads": final_grads,
        "grad_history": grad_history,
    }

def main():
    p_values = [0.10, 0.05, 0.00]
    results = []

    for p in p_values:
        try:
            result = train_and_measure(p, num_steps=200, batch_size=32, seq_len=256)
            results.append(result)
        except Exception as e:
            import traceback
            print(f"\n  ERROR at p={p}: {e}")
            traceback.print_exc()
            results.append({"p": p, "error": str(e)})

    # Summary
    section("SWEEP SUMMARY")
    print(f"\n{'p':>6} {'α':>8} {'β':>8} {'β/α':>8} {'First Loss':>12} {'Final Loss':>12} {'Δ Loss':>10}")
    print("-" * 75)
    for r in results:
        if "error" in r:
            print(f"{r['p']:6.2f} {'ERROR':>67}")
            continue
        print(f"{r['p']:6.2f} {r['alpha']:8.4f} {r['beta']:8.4f} {r['beta_over_alpha']:8.4f} "
              f"{r['first_loss']:12.4f} {r['final_loss']:12.4f} {r['loss_change']:10.4f}")

    print(f"\n{'Block':>8} {'p=0.10':>14} {'p=0.05':>14} {'p=0.00':>14}")
    print("-" * 55)
    for block_idx in range(5):
        key = f"block_{block_idx}"
        vals = []
        for r in results:
            if "error" in r:
                vals.append("ERROR")
            elif key in r.get("final_grads", {}):
                vals.append(f"{r['final_grads'][key]['mean']:.2e}")
            else:
                vals.append("N/A")
        print(f"{key:>8} {vals[0]:>14} {vals[1]:>14} {vals[2]:>14}")

    # Save results
    Path("/Users/couchetard/openagent-workspace/private/tinylab/results").mkdir(exist_ok=True)
    output = []
    for r in results:
        entry = {k: v for k, v in r.items() if k != "grad_history"}
        output.append(entry)
    Path("/Users/couchetard/openagent-workspace/private/tinylab/results/p_sweep.json").write_text(
        json.dumps(output, indent=2)
    )
    print(f"\nFull results saved to results/p_sweep.json")

if __name__ == "__main__":
    main()
