"""Benchmark Mamba-3 trained model inference throughput."""
import os
os.environ.setdefault("OMP_NUM_THREADS", "12")
os.environ.setdefault("MKL_NUM_THREADS", "12")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "12")

import sys, time, torch
from tinylab.config import Config
from tinylab.train import build_model


def main():
    ckpt_path = "checkpoints/final_composition__d256__5l256__lr0p01__uni__131072__20261201_2252.pt"

    print(f"Loading checkpoint: {ckpt_path}")
    ckpt = torch.load(ckpt_path, map_location="cpu", weights_only=False)

    config = ckpt["config"]
    config_model = config["model"]
    config_data = config["data"]

    build_kwargs = {
        "d_model": config_model["d_model"],
        "n_layers": config_model["n_layers"],
        "d_ff": config_model["d_ff"],
        "window": config_model["window"],
        "act": config_model["act"],
        "readout": config_model.get("readout", "tied"),
        "vocab_size": config_model["vocab_size"],
        "logo": config_model.get("logo", True),
        "logo_pool_ratio": config_model.get("logo_pool_ratio", 4),
        "logo_local_mode": config_model.get("logo_local_mode", "ssd"),
        "logo_local_window": config_model.get("logo_local_window", 32),
        "logo_local_chunk_size": config_model.get("logo_local_chunk_size", 128),
        "logo_global_window": config_model.get("logo_global_window", 512),
        "logo_global_chunk_size": config_model.get("logo_global_chunk_size", 512),
        "d_head": config_model["d_head"],
        "q_heads": config_model["q_heads"],
        "kv_heads": config_model["kv_heads"],
        "chunk_size": config_model.get("chunk_size", 64),
        "n_rounds": config_model.get("n_rounds", 2),
        "re_inject": config_model.get("re_inject", True),
        "n_experts": config_model.get("n_experts", 2),
        "logo_local_recurrent": config_model.get("logo_local_recurrent", False),
        "logo_global_recurrent": config_model.get("logo_global_recurrent", False),
        "logo_dt_min": config_model.get("logo_dt_min", 0.001),
        "logo_dt_max": config_model.get("logo_dt_max", 0.1),
        "mol_enabled": config_model.get("mol_enabled", False),
        "mol_d_thin": config_model.get("mol_d_thin", 256),
        "mol_n_blocks": config_model.get("mol_n_blocks", 4),
        "mol_k_active": config_model.get("mol_k_active", 1),
        "mol_d_ff": config_model.get("mol_d_ff", 512),
        "mol_n_shared": config_model.get("mol_n_shared", 1),
        "mol_load_balancing_coef": config_model.get("mol_load_balancing_coef", 0.01),
        "lookup_ffn": config_model.get("lookup_ffn", False),
        "hapax": config_model.get("hapax", False),
        "stochastic_act": config_model.get("stochastic_act", False),
        "gating_type": config_model.get("gating_type", "softmax"),
        "sample_softmax": config_model.get("sample_softmax", False),
        "n_negatives": config_model.get("n_negatives", 128),
        "spark_density": config_model.get("spark_density", 1.0),
        "n_shared": config_model.get("n_shared", 0),
        "wasi_rank": config_model.get("wasi_rank", 0),
        # Mamba-3 fields
        "mamba3_mimo_rank": config_model.get("mamba3_mimo_rank", 0),
        "mamba3_trapezoidal": config_model.get("mamba3_trapezoidal", False),
        "mamba3_bc_norm": config_model.get("mamba3_bc_norm", False),
    }

    # Create a proper Config object
    cfg = Config()
    for k, v in config_model.items():
        try:
            object.__setattr__(cfg.model, k, v)
        except AttributeError:
            pass
    for k, v in config_data.items():
        try:
            object.__setattr__(cfg.data, k, v)
        except AttributeError:
            pass

    print(f"\nBuilding model with Mamba-3:")
    print(f"  mamba3_mimo_rank={build_kwargs['mamba3_mimo_rank']}")
    print(f"  mamba3_trapezoidal={build_kwargs['mamba3_trapezoidal']}")
    print(f"  mamba3_bc_norm={build_kwargs['mamba3_bc_norm']}")

    model = build_model(cfg, "composition", **build_kwargs)
    model.load_state_dict(ckpt["model_state"], strict=True)
    model.eval()

    print(f"Model params: {sum(p.numel() for p in model.parameters()):,}")

    # Warmup
    print("\nWarmup...")
    x = torch.randint(0, config_model["vocab_size"], (1, 256))
    with torch.no_grad():
        model(x)

    # Seq len sweep
    print("\n=== PARALLEL FORWARD THROUGHPUT ===")
    print(f"{'Seq Len':>10} | {'Time (s)':>10} | {'Tok/s':>10} | {'Loss':>10}")
    print("-" * 50)

    for seq_len in [64, 256, 1024, 4096, 16384]:
        x = torch.randint(0, config_model["vocab_size"], (1, seq_len))
        with torch.no_grad():
            start = time.time()
            out = model(x)
            fwd_time = time.time() - start
            from torch.nn.functional import cross_entropy
            loss = cross_entropy(
                out.view(-1, config_model["vocab_size"]),
                x.view(-1)
            )
        tok_per_sec = seq_len / fwd_time
        print(f"{seq_len:>10} | {fwd_time:>10.3f} | {tok_per_sec:>10.1f} | {loss.item():>10.4f}")

    # Recurrent decode benchmark
    print("\n=== RECURRENT DECODE (single token, 128 tokens) ===")
    prompt = torch.randint(0, config_model["vocab_size"], (1, 64))

    with torch.no_grad():
        out = model(prompt)
        next_token = out[0, -1].argmax(dim=-1).item()

        start = time.time()
        for _ in range(128):
            token_input = torch.tensor([[next_token]], dtype=torch.long)
            out = model(token_input)
            next_token = out[0, -1].argmax(dim=-1).item()
        gen_time = time.time() - start

    print(f"Decode 128 tokens: {gen_time:.3f}s, {128/gen_time:.1f} tok/s")


if __name__ == "__main__":
    main()
