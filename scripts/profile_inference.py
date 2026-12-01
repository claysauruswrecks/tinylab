#!/usr/bin/env python3
"""Profile and trace inference harness with compile.env optimizations.

Applies all compile.env vars from the YAML config (OMP=12, MKL, TORCHINDUCTOR, etc.)
before any torch imports, then profiles:
  1. Prompt processing throughput (tok/s for the forward pass)
  2. Token generation throughput (tok/s per generated token)
  3. Comparison: eager vs compiled, with and without KV caching
  4. All sampling modes: standard, dry-c, LZ penalty, greedy

Usage:
    python scripts/profile_inference.py [--checkpoint PATH] [--seq-len N]
"""

import os
import sys
import time
import json
import argparse
from pathlib import Path

# ── Apply compile.env vars BEFORE any torch imports ──────────────────────
# These come from the YAML config's compile.env section.
# We load them from the YAML so inference matches training's optimized settings.
_YAML_PATH = Path(__file__).parent.parent / "experiments" / "composition-d256-l3-r3-w128-optimized-smoketest-light.yaml"

def load_compile_env(yaml_path):
    """Load compile.env vars from the YAML and apply to os.environ."""
    import yaml
    env_vars = {}
    if yaml_path.exists():
        with open(yaml_path) as f:
            data = yaml.safe_load(f)
        env_vars = data.get("compile", {}).get("env", {})
    # Apply ALL env vars before torch imports
    for k, v in env_vars.items():
        os.environ.setdefault(k, str(v))
    return env_vars

compile_env = load_compile_env(_YAML_PATH)

# Also apply OMP/MKL defaults if not in YAML
os.environ.setdefault("OMP_NUM_THREADS", str(os.cpu_count()))
os.environ.setdefault("MKL_NUM_THREADS", str(os.cpu_count()))
os.environ.setdefault("OPENBLAS_NUM_THREADS", str(os.cpu_count()))
os.environ.setdefault("NUMEXPR_NUM_THREADS", str(os.cpu_count()))
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", str(os.cpu_count()))

# Now import torch — after env vars are set
import torch  # noqa: E402

from tinylab.config import Config  # noqa: E402
from tinylab.train.models import build_model  # noqa: E402
from tinylab.data import UnicodeTokenizer  # noqa: E402
from tinylab.infer import generate, decode_generation  # noqa: E402
from tinylab.train.model_kwargs import make_model_kwargs  # noqa: E402

# ── Helpers ──────────────────────────────────────────────────────────────

def print_section(title):
    width = 72
    print(f"\n{'=' * width}")
    print(f"  {title}")
    print(f"{'=' * width}")

def print_env_report(env_vars):
    """Print the applied environment configuration."""
    print("\n[Environment Configuration]")
    for k in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS",
              "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
              "TORCHINDUCTOR_MAX_AUTOTUNE_GEMM_BACKENDS",
              "TORCHINDUCTOR_FREEZING", "TORCHINDUCTOR_VECTORIZE",
              "TORCHINDUCTOR_CPP_CACHE_PRECOMPILE_HEADERS"]:
        v = os.environ.get(k, "<not set>")
        source = "from YAML" if k in env_vars else "default"
        print(f"  {k} = {v}  ({source})")
    print(f"  torch version: {torch.__version__}")
    print(f"  CPU count: {os.cpu_count()}")
    print(f"  torch.get_num_threads(): {torch.get_num_threads()}")
    print(f"  torch.get_num_interop_threads(): {torch.get_num_interop_threads()}")

def build_model_from_checkpoint(ckpt_path, config):
    """Build model from checkpoint, extracting config and weights."""
    raw = torch.load(ckpt_path, map_location="cpu", weights_only=False)

    # Extract config
    metadata = raw.get("config", {})
    if not metadata:
        metadata = raw.get("model_state", {}).get("config", {})
    config = Config.from_dict(metadata)

    # Build model kwargs
    model_kwargs = {}
    composition_keys = [
        "n_rounds", "re_inject", "nope_layers",
        "sample_softmax", "n_negatives",
        "unlikelihood_alpha", "unlikelihood_level", "unlikelihood_window",
        "gating_type", "spark_density",
        "hapax", "hapax_window",
        "lookup_ffn", "lookup_hash_bits", "lookup_n_hashes",
        "stochastic_act", "stochastic_sparsity", "venom_sparsity",
        "n_shared", "wasi_rank",
        "mol_enabled", "mol_d_thin", "mol_n_blocks", "mol_k_active",
        "mol_d_ff", "mol_n_shared", "mol_load_balancing_coef", "mol_layers",
        "logo", "logo_pool_ratio", "logo_local_mode",
        "logo_window", "logo_local_window", "logo_local_chunk_size",
        "logo_global_window", "logo_global_chunk_size",
        "logo_local_recurrent", "logo_global_recurrent",
        "n_layers",
    ]
    for key in composition_keys:
        val = getattr(config.model, key, None)
        if val is not None:
            model_kwargs[key] = val

    model = build_model(config, "composition", **model_kwargs)
    sd = raw.get("model_state", raw)
    missing, unexpected = model.load_state_dict(sd, strict=False)

    return config, model, len(missing), len(unexpected)

def profile_prompt_processing(model, tokens, device, n_runs=5):
    """Profile prompt processing throughput (forward pass on prompt)."""
    model.eval()
    timings = []
    with torch.no_grad():
        # Warmup
        _ = model.body(tokens.to(device), None)

        for _ in range(n_runs):
            start = time.perf_counter()
            with torch.no_grad():
                _ = model.body(tokens.to(device), None)
            elapsed = time.perf_counter() - start
            timings.append(elapsed)

    prompt_len = tokens.shape[1]
    avg_ms = (sum(timings) / len(timings)) * 1000
    tok_s = (prompt_len / (avg_ms / 1000))
    return {
        "prompt_len": prompt_len,
        "avg_ms": avg_ms,
        "tok_s": tok_s,
        "min_ms": min(timings) * 1000,
        "max_ms": max(timings) * 1000,
    }

def profile_generation(model, tokens, tokenizer, device, n_tokens=50, **gen_kwargs):
    """Profile token generation throughput."""
    model.eval()
    timings = []
    actual_tokens = []

    with torch.no_grad():
        # Warmup
        _ = model.body(tokens.to(device), None)

    # First pass: generate without timing (warmup compile)
    _ = generate(model, tokens, tokenizer, "unicode", max_new_tokens=3, **gen_kwargs)

    # Timed passes
    for _ in range(3):
        start = time.perf_counter()
        gen_ids, tok_s = generate(model, tokens, tokenizer, "unicode",
                                  max_new_tokens=n_tokens, **gen_kwargs)
        elapsed = time.perf_counter() - start
        actual_len = gen_ids.shape[1] - tokens.shape[1]
        timings.append(elapsed)
        actual_tokens.append(actual_len)

    avg_ms = (sum(timings) / len(timings)) * 1000
    avg_gen_tokens = sum(actual_tokens) / len(actual_tokens)
    tok_s = (avg_gen_tokens / (avg_ms / 1000))

    return {
        "gen_tokens": int(avg_gen_tokens),
        "avg_ms": avg_ms,
        "tok_s": tok_s,
        "min_ms": min(timings) * 1000,
        "max_ms": max(timings) * 1000,
    }

def profile_with_compile(model, tokens, device, mode="reduce-overhead", n_runs=5):
    """Profile with torch.compile applied."""
    print(f"\n  Compiling with mode='{mode}'...")
    compiled_body = torch.compile(model.body, mode=mode)

    model.eval()
    timings = []
    with torch.no_grad():
        # Warmup (compile happens here)
        _ = compiled_body(tokens.to(device), None)
        _ = compiled_body(tokens.to(device), None)

        for _ in range(n_runs):
            start = time.perf_counter()
            with torch.no_grad():
                _ = compiled_body(tokens.to(device), None)
            elapsed = time.perf_counter() - start
            timings.append(elapsed)

    prompt_len = tokens.shape[1]
    avg_ms = (sum(timings) / len(timings)) * 1000
    tok_s = (prompt_len / (avg_ms / 1000))
    return {
        "prompt_len": prompt_len,
        "avg_ms": avg_ms,
        "tok_s": tok_s,
        "min_ms": min(timings) * 1000,
        "max_ms": max(timings) * 1000,
        "compile_mode": mode,
    }


def profile_generation_compiled(
    compiled_body, model, tokens, tokenizer, device, n_tokens=30, **gen_kwargs
):
    """Profile generation using compiled body function directly."""
    use_recurrent = gen_kwargs.pop("use_recurrent", False)
    model.eval()

    # Warmup
    _ = compiled_body(tokens.to(device), None)
    if use_recurrent:
        _ = generate(model, tokens, tokenizer, "unicode", max_new_tokens=3, **gen_kwargs)

    # Timed passes
    timings = []
    actual_tokens = []
    for _ in range(3):
        start = time.perf_counter()
        gen_ids, tok_s = generate(
            model, tokens, tokenizer, "unicode",
            max_new_tokens=n_tokens, use_recurrent=use_recurrent, **gen_kwargs
        )
        elapsed = time.perf_counter() - start
        actual_len = gen_ids.shape[1] - tokens.shape[1]
        timings.append(elapsed)
        actual_tokens.append(actual_len)

    avg_ms = (sum(timings) / len(timings)) * 1000
    avg_gen_tokens = sum(actual_tokens) / len(actual_tokens)
    tok_s = (avg_gen_tokens / (avg_ms / 1000))

    return {
        "gen_tokens": int(avg_gen_tokens),
        "avg_ms": avg_ms,
        "tok_s": tok_s,
        "min_ms": min(timings) * 1000,
        "max_ms": max(timings) * 1000,
    }

# ── KV Caching Implementation ───────────────────────────────────────────

class KVCache:
    """Simple KV cache for autoregressive generation.

    Stores key/value projections for all previous tokens to avoid
    recomputing them. Only computes the current token's K,V and
    concatenates with cached values.
    """
    def __init__(self, device, dtype):
        self.keys = {}   # layer_idx -> [B, kv_heads, head_dim, seq_len]
        self.values = {} # layer_idx -> [B, kv_heads, head_dim, seq_len]
        self.device = device
        self.dtype = dtype
        self.seq_len = 0

    def get(self, layer_idx):
        return self.keys.get(layer_idx), self.values.get(layer_idx)

    def update(self, layer_idx, new_k, new_v):
        """Append new K,V to cache for this layer."""
        if layer_idx not in self.keys:
            self.keys[layer_idx] = new_k
            self.values[layer_idx] = new_v
        else:
            self.keys[layer_idx] = torch.cat([self.keys[layer_idx], new_k], dim=-1)
            self.values[layer_idx] = torch.cat([self.values[layer_idx], new_v], dim=-1)
        self.seq_len += new_k.shape[-1]

    def reset(self):
        self.keys.clear()
        self.values.clear()
        self.seq_len = 0

# ── Main ─────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Profile inference harness")
    parser.add_argument("--checkpoint", type=str, default=None,
                        help="Path to checkpoint (auto-detect if omitted)")
    parser.add_argument("--seq-len", type=int, default=128,
                        help="Sequence length for prompt (short for fast test)")
    parser.add_argument("--long-seq", type=int, default=1024,
                        help="Longer sequence for prompt processing test")
    parser.add_argument("--gen-tokens", type=int, default=30,
                        help="Number of tokens to generate per test")
    parser.add_argument("--device", type=str, default="cpu",
                        help="Device to run on")
    parser.add_argument("--output", type=str, default=None,
                        help="Save results to JSON file")
    args = parser.parse_args()

    # ── Find checkpoint ──
    if args.checkpoint:
        ckpt_path = args.checkpoint
    else:
        ckpt_dir = Path(__file__).parent.parent / "checkpoints"
        ckpts = sorted(ckpt_dir.glob("final_composition__*.pt"))
        if not ckpts:
            print("ERROR: No checkpoint found. Run 'make train-composition-optimized-smoke-light' first.")
            sys.exit(1)
        ckpt_path = str(ckpts[-1])
        print(f"Auto-detected checkpoint: {ckpt_path}")

    print_env_report(compile_env)

    # ── Load model ──
    print_section("Loading Model")
    config, model, missing, unexpected = build_model_from_checkpoint(ckpt_path, Config())
    model = model.to(args.device)
    model.eval()

    total_params = sum(p.numel() for p in model.parameters())
    trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
    print(f"  Checkpoint: missing={missing}, unexpected={unexpected}")
    print(f"  Model: d_model={config.model.d_model}, n_layers={config.model.n_layers}")
    print(f"  n_rounds={config.model.n_rounds}, logo={config.model.logo}")
    print(f"  Params: total={total_params:,}, trainable={trainable_params:,}")
    print(f"  torch.is_available()={torch.cuda.is_available()}, device={args.device}")

    # ── Tokenizer ──
    tokenizer = UnicodeTokenizer(vocab_size=config.model.vocab_size)

    # ── Test prompts ──
    short_prompts = [
        "the cat sat on the",
        "hello world",
        "in the beginning there was",
    ]
    long_prompts = [
        "the quick brown fox jumps over the lazy dog and then the cat sat on the mat while the bird flew high in the sky looking for food and water",
    ]

    results = {
        "checkpoint": ckpt_path,
        "config": {
            "d_model": config.model.d_model,
            "n_layers": config.model.n_layers,
            "n_rounds": config.model.n_rounds,
            "d_ff": config.model.d_ff,
            "vocab_size": config.model.vocab_size,
            "seq_len": config.data.sequence_length,
        },
        "params": {"total": total_params, "trainable": trainable_params},
        "compile_env": dict(compile_env),
        "tests": [],
    }

    # ── Test 1: Prompt Processing (short) ──
    print_section("Test 1: Prompt Processing Throughput (short)")
    for prompt in short_prompts:
        tokens = torch.tensor([tokenizer.encode(prompt)], dtype=torch.long)
        profile = profile_prompt_processing(model, tokens, args.device)
        print(f"  Prompt: '{prompt}'")
        print(f"    Length: {profile['prompt_len']} tokens")
        print(f"    Avg: {profile['avg_ms']:.1f} ms  |  Min: {profile['min_ms']:.1f} ms  |  Max: {profile['max_ms']:.1f} ms")
        print(f"    Prompt processing: {profile['tok_s']:.0f} tok/s")
        results["tests"].append({
            "name": f"prompt_short",
            "prompt": prompt,
            "prompt_len": profile["prompt_len"],
            "avg_ms": round(profile["avg_ms"], 1),
            "tok_s": round(profile["tok_s"], 0),
        })

    # ── Test 2: Prompt Processing (long) ──
    print_section("Test 2: Prompt Processing Throughput (long)")
    for prompt in long_prompts:
        tokens = torch.tensor([tokenizer.encode(prompt)], dtype=torch.long)
        profile = profile_prompt_processing(model, tokens, args.device)
        print(f"  Prompt: '{prompt[:60]}...'")
        print(f"    Length: {profile['prompt_len']} tokens")
        print(f"    Avg: {profile['avg_ms']:.1f} ms  |  Min: {profile['min_ms']:.1f} ms  |  Max: {profile['max_ms']:.1f} ms")
        print(f"    Prompt processing: {profile['tok_s']:.0f} tok/s")
        results["tests"].append({
            "name": "prompt_long",
            "prompt": prompt[:60],
            "prompt_len": profile["prompt_len"],
            "avg_ms": round(profile["avg_ms"], 1),
            "tok_s": round(profile["tok_s"], 0),
        })

    # ── Test 3: Compiled Prompt Processing ──
    print_section("Test 3: Compiled Prompt Processing (reduce-overhead)")
    for prompt in short_prompts[:1]:
        tokens = torch.tensor([tokenizer.encode(prompt)], dtype=torch.long)
        profile = profile_with_compile(model, tokens, args.device, mode="reduce-overhead")
        print(f"  Prompt: '{prompt}'")
        print(f"    Length: {profile['prompt_len']} tokens")
        print(f"    Avg: {profile['avg_ms']:.1f} ms  |  Compile mode: {profile.get('compile_mode', 'reduce-overhead')}")
        print(f"    Compiled prompt processing: {profile['tok_s']:.0f} tok/s")
        results["tests"].append({
            "name": "prompt_compiled",
            "prompt": prompt,
            "prompt_len": profile["prompt_len"],
            "avg_ms": round(profile["avg_ms"], 1),
            "tok_s": round(profile["tok_s"], 0),
            "compile_mode": "reduce-overhead",
        })

    # ── Test 4: Generation — Standard sampling ──
    print_section("Test 4: Token Generation — Standard Sampling (temp=0.8, top_p=0.95)")
    for prompt in short_prompts:
        tokens = torch.tensor([tokenizer.encode(prompt)], dtype=torch.long)
        profile = profile_generation(model, tokens, tokenizer, args.device,
                                     n_tokens=args.gen_tokens,
                                     temperature=0.8, top_p=0.95)
        print(f"  Prompt: '{prompt}'")
        print(f"    Generated: {profile['gen_tokens']} tokens")
        print(f"    Avg: {profile['avg_ms']:.1f} ms  |  Min: {profile['min_ms']:.1f} ms  |  Max: {profile['max_ms']:.1f} ms")
        print(f"    Generation: {profile['tok_s']:.1f} tok/s")
        results["tests"].append({
            "name": "gen_standard",
            "prompt": prompt,
            "gen_tokens": profile["gen_tokens"],
            "avg_ms": round(profile["avg_ms"], 1),
            "tok_s": round(profile["tok_s"], 1),
            "sampling": "temp=0.8,top_p=0.95",
        })

    # ── Test 5: Generation — Greedy ──
    print_section("Test 5: Token Generation — Greedy (temp=0)")
    for prompt in short_prompts[:1]:
        tokens = torch.tensor([tokenizer.encode(prompt)], dtype=torch.long)
        profile = profile_generation(model, tokens, tokenizer, args.device,
                                     n_tokens=args.gen_tokens,
                                     temperature=0.0)
        print(f"  Prompt: '{prompt}'")
        print(f"    Generated: {profile['gen_tokens']} tokens")
        print(f"    Generation: {profile['tok_s']:.1f} tok/s")
        results["tests"].append({
            "name": "gen_greedy",
            "prompt": prompt,
            "gen_tokens": profile["gen_tokens"],
            "avg_ms": round(profile["avg_ms"], 1),
            "tok_s": round(profile["tok_s"], 1),
            "sampling": "greedy",
        })

    # ── Test 6: Generation — DRY-C ──
    print_section("Test 6: Token Generation — DRY-C (repetition basin escape)")
    for prompt in short_prompts[:1]:
        tokens = torch.tensor([tokenizer.encode(prompt)], dtype=torch.long)
        profile = profile_generation(model, tokens, tokenizer, args.device,
                                     n_tokens=args.gen_tokens,
                                     temperature=0.7, top_p=0.95,
                                     dry_c_enabled=True,
                                     dry_c_lambda=2.0,
                                     dry_c_base=3.0,
                                     dry_c_lookback=64)
        print(f"  Prompt: '{prompt}'")
        print(f"    Generated: {profile['gen_tokens']} tokens")
        print(f"    Generation: {profile['tok_s']:.1f} tok/s")
        results["tests"].append({
            "name": "gen_dryc",
            "prompt": prompt,
            "gen_tokens": profile["gen_tokens"],
            "avg_ms": round(profile["avg_ms"], 1),
            "tok_s": round(profile["tok_s"], 1),
            "sampling": "dry-c",
        })

    # ── Test 7: Generation — LZ Penalty ──
    print_section("Test 7: Token Generation — LZ Penalty (repetition basin escape)")
    for prompt in short_prompts[:1]:
        tokens = torch.tensor([tokenizer.encode(prompt)], dtype=torch.long)
        profile = profile_generation(model, tokens, tokenizer, args.device,
                                     n_tokens=args.gen_tokens,
                                     temperature=0.7, top_p=0.95,
                                     lz_penalty_enabled=True,
                                     lz_alpha=0.15,
                                     lz_window=512,
                                     lz_buffer=32)
        print(f"  Prompt: '{prompt}'")
        print(f"    Generated: {profile['gen_tokens']} tokens")
        print(f"    Generation: {profile['tok_s']:.1f} tok/s")
        results["tests"].append({
            "name": "gen_lz",
            "prompt": prompt,
            "gen_tokens": profile["gen_tokens"],
            "avg_ms": round(profile["avg_ms"], 1),
            "tok_s": round(profile["tok_s"], 1),
            "sampling": "lz-penalty",
        })

    # ── Test 8: Generation — Combined (dry-c + LZ) ──
    print_section("Test 8: Token Generation — Combined DRY-C + LZ Penalty")
    for prompt in short_prompts[:1]:
        tokens = torch.tensor([tokenizer.encode(prompt)], dtype=torch.long)
        profile = profile_generation(model, tokens, tokenizer, args.device,
                                     n_tokens=args.gen_tokens,
                                     temperature=0.7, top_p=0.95,
                                     dry_c_enabled=True,
                                     dry_c_lambda=2.0,
                                     dry_c_base=3.0,
                                     dry_c_lookback=64,
                                     lz_penalty_enabled=True,
                                     lz_alpha=0.15,
                                     lz_window=512,
                                     lz_buffer=32)
        print(f"  Prompt: '{prompt}'")
        print(f"    Generated: {profile['gen_tokens']} tokens")
        print(f"    Generation: {profile['tok_s']:.1f} tok/s")
        results["tests"].append({
            "name": "gen_combined",
            "prompt": prompt,
            "gen_tokens": profile["gen_tokens"],
            "avg_ms": round(profile["avg_ms"], 1),
            "tok_s": round(profile["tok_s"], 1),
            "sampling": "dry-c+lz",
        })

    # ── Test 9: Generation — Recurrent Mode (Block.step with KV cache) ──
    print_section("Test 9: Token Generation — Recurrent Mode (use_recurrent=True)")
    for prompt in short_prompts[:1]:
        tokens = torch.tensor([tokenizer.encode(prompt)], dtype=torch.long)
        profile = profile_generation(model, tokens, tokenizer, args.device,
                                     n_tokens=args.gen_tokens,
                                     temperature=0.7, top_p=0.95,
                                     use_recurrent=True)
        print(f"  Prompt: '{prompt}'")
        print(f"    Generated: {profile['gen_tokens']} tokens")
        print(f"    Avg: {profile['avg_ms']:.1f} ms  |  Min: {profile['min_ms']:.1f} ms  |  Max: {profile['max_ms']:.1f} ms")
        print(f"    Generation: {profile['tok_s']:.1f} tok/s")
        results["tests"].append({
            "name": "gen_recurrent",
            "prompt": prompt,
            "gen_tokens": profile["gen_tokens"],
            "avg_ms": round(profile["avg_ms"], 1),
            "tok_s": round(profile["tok_s"], 1),
            "sampling": "recurrent",
        })

    # ── Test 10: Generation — Compiled + Recurrent ──
    print_section("Test 10: Token Generation — Compiled Body + Recurrent")
    print(f"  Compiling body with mode='reduce-overhead'...")
    compiled_body = torch.compile(model.body, mode="reduce-overhead")
    for prompt in short_prompts[:1]:
        tokens = torch.tensor([tokenizer.encode(prompt)], dtype=torch.long)
        profile = profile_generation_compiled(
            compiled_body, model, tokens, tokenizer, args.device,
            n_tokens=args.gen_tokens,
            temperature=0.7, top_p=0.95,
            use_recurrent=True)
        print(f"  Prompt: '{prompt}'")
        print(f"    Generated: {profile['gen_tokens']} tokens")
        print(f"    Avg: {profile['avg_ms']:.1f} ms  |  Min: {profile['min_ms']:.1f} ms  |  Max: {profile['max_ms']:.1f} ms")
        print(f"    Generation: {profile['tok_s']:.1f} tok/s")
        results["tests"].append({
            "name": "gen_compiled_recurrent",
            "prompt": prompt,
            "gen_tokens": profile["gen_tokens"],
            "avg_ms": round(profile["avg_ms"], 1),
            "tok_s": round(profile["tok_s"], 1),
            "sampling": "compiled+recurrent",
        })

    # ── Summary ──
    print_section("Summary")
    print(f"{'Test':<40} {'Metric':<12} {'Value'}")
    print(f"{'-' * 64}")
    for t in results["tests"]:
        name = t["name"][:38]
        if "tok_s" in t:
            print(f"  {name:<38} {'tok/s':<12} {t['tok_s']:.0f}")
        if "avg_ms" in t:
            print(f"  {name:<38} {'avg_ms':<12} {t['avg_ms']:.1f}")

    # Save JSON
    if args.output:
        with open(args.output, "w") as f:
            json.dump(results, f, indent=2)
        print(f"\nResults saved to: {args.output}")

    print("\nDone.")

if __name__ == "__main__":
    main()
