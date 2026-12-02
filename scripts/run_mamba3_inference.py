#!/usr/bin/env python
"""Run inference on the Mamba-3 trained checkpoint."""
import sys, os, time

os.environ.setdefault("OMP_NUM_THREADS", "12")
os.environ.setdefault("MKL_NUM_THREADS", "12")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "12")

sys.path.insert(0, "..")

import torch
from tinylab.config import Config
from tinylab.inference.common import sample_top_p_with_penalties
from tinylab.train import build_model
from tinylab.data.dataset import TokenizedDataset


def main():
    ckpt_path = "checkpoints/final_composition__d256__5l256__lr0p01__uni__131072__20261201_2252.pt"
    
    print(f"Loading checkpoint: {ckpt_path}")
    ckpt = torch.load(ckpt_path, map_location="cpu", weights_only=False)
    
    # Reconstruct config
    config = ckpt["config"]
    print(f"Config model type: {config.model.type}")
    print(f"Config model n_layers: {config.model.n_layers}")
    print(f"Config model d_model: {config.model.d_model}")
    print(f"Config model vocab_size: {config.model.vocab_size}")
    print(f"Config model logo: {config.model.logo}")
    print(f"Config model logo_local_mode: {config.model.logo_local_mode}")
    
    # Check Mamba-3 fields
    for field in ["mamba3_mimo_rank", "mamba3_trapezoidal", "mamba3_bc_norm"]:
        val = getattr(config.model, field, "MISSING")
        print(f"Config model {field}: {val}")
    
    # Build model
    print("\nBuilding model...")
    model = build_model(config)
    model.eval()
    
    # Load state dict
    model.load_state_dict(ckpt["model_state"], strict=True)
    print(f"Model loaded. Params: {sum(p.numel() for p in model.parameters()):,}")
    
    # Build tokenizer and dataset
    print("\nBuilding tokenizer and dataset...")
    dataset = TokenizedDataset.from_config(config)
    
    # Get a sample batch
    sample = dataset[0]
    print(f"Sample shape: {sample.shape}")
    print(f"Sample length: {len(sample)}")
    
    # Forward pass (parallel)
    print("\n=== PARALLEL FORWARD PASS ===")
    x = sample.unsqueeze(0)  # [1, seq_len]
    with torch.no_grad():
        start = time.time()
        out = model(x)
        fwd_time = time.time() - start
    print(f"Forward pass time: {fwd_time:.3f}s")
    print(f"Output shape: {out.shape}")
    tok_per_sec = len(sample) / fwd_time
    print(f"Throughput: {tok_per_sec:.1f} tok/s")
    
    # Inference: generate tokens using recurrent step
    print("\n=== RECURRENT GENERATION (256 tokens) ===")
    prompt_len = 64
    prompt = x[:, :prompt_len]
    generated = []
    
    with torch.no_grad():
        # Prefill with prompt
        out = model(prompt)
        next_token = out[0, -1].argmax(dim=-1).item()
        generated.append(next_token)
        
        # Step through remaining tokens using recurrent mode
        # Need to use the model's step method for each token
        for i in range(255):
            # Get the last token
            token_input = torch.tensor([[next_token]], dtype=torch.long)
            # For recurrent generation, we use the model's forward on single token
            out = model(token_input)
            next_token = out[0, -1].argmax(dim=-1).item()
            generated.append(next_token)
    
    gen_time = time.time() - start
    print(f"Generated {len(generated)} tokens in {gen_time:.3f}s")
    print(f"Decode throughput: {len(generated)/gen_time:.1f} tok/s")
    
    # Decode and print tokens
    print("\n=== GENERATED TOKENS (first 100) ===")
    tokens_str = dataset.tokenizer.decode(generated[:100])
    print(f"Tokens: {tokens_str}")
    
    # Loss evaluation
    print("\n=== LOSS EVALUATION ===")
    with torch.no_grad():
        start = time.time()
        out = model(x)
        # Cross entropy loss
        from torch.nn.functional import cross_entropy
        loss = cross_entropy(
            out.view(-1, config.model.vocab_size),
            x.view(-1)
        )
        fwd_time = time.time() - start
    print(f"Loss: {loss.item():.4f}")
    print(f"Forward time: {fwd_time:.3f}s")
    print(f"Throughput: {len(sample)/fwd_time:.1f} tok/s")
    
    # Test with different sequence lengths
    print("\n=== SEQ LEN SWEEP ===")
    for seq_len in [64, 256, 1024, 4096]:
        x_test = torch.randint(0, config.model.vocab_size, (1, seq_len))
        with torch.no_grad():
            start = time.time()
            out = model(x_test)
            fwd_time = time.time() - start
        tok_per_sec = seq_len / fwd_time
        print(f"  seq_len={seq_len:>6d}: {fwd_time:.3f}s, {tok_per_sec:.1f} tok/s")


if __name__ == "__main__":
    main()
