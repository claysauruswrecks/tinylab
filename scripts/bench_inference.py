#!/usr/bin/env python3
"""Comprehensive inference benchmark for tinylab composition models.

Profiles prompt processing and token generation across a wide range of
sequence lengths (16k – 128k) and multiple inference configurations.

Applies compile.env vars from the YAML config (OMP=12, MKL, TorchInductor)
before any torch imports, matching training's optimized settings.

Usage:
    python scripts/bench_inference.py [--checkpoint PATH] [--output FILE]
"""

import os
import sys
import time
import json
import argparse
from pathlib import Path

# ── Apply compile.env vars BEFORE any torch imports ──────────────────────
# These must be set before torch is imported to take effect.
# Sourced from experiments/composition-d256-l3-r3-w128-optimized-smoketest-light.yaml
compile_env = {
    "OMP_NUM_THREADS": "12",
    "MKL_NUM_THREADS": "12",
    "OPENBLAS_NUM_THREADS": "12",
    "TORCHINDUCTOR_MAX_AUTOTUNE_GEMM_BACKENDS": "CPP",
    "TORCHINDUCTOR_FREEZING": "1",
    "TORCHINDUCTOR_CPP_CACHE_PRECOMPILE_HEADERS": "0",
    "TORCHINDUCTOR_VECTORIZE": "1",
}
for k, v in compile_env.items():
    os.environ.setdefault(k, v)

# OMP/MKL defaults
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
from tinylab.infer import generate  # noqa: E402
from tinylab.train.model_kwargs import make_model_kwargs  # noqa: E402

# ── Helpers ──────────────────────────────────────────────────────────────

def print_section(title):
    width = 72
    print("")
    print("=" * width)
    print(f"  {title}")
    print("=" * width)

def print_env_report(env_vars):
    """Print the applied environment configuration."""
    print("")
    print("[Environment Configuration]")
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

    # Build model kwargs — extract composition-specific keys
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

def gen_random_tokens(tokenizer, seq_len, vocab_size):
    """Generate random token IDs of given length, ensuring valid IDs."""
    tokens = []
    for _ in range(seq_len):
        tokens.append(torch.randint(0, vocab_size, (1,)).item())
    return torch.tensor([tokens], dtype=torch.long)

def profile_prompt_eager(model, tokens, device, n_runs=5):
    """Profile prompt processing (eager, no compile)."""
    model.eval()
    timings = []
    with torch.no_grad():
        for _ in range(n_runs):
            start = time.perf_counter()
            _ = model.body(tokens.to(device), None)
            elapsed = time.perf_counter() - start
            timings.append(elapsed)

    prompt_len = tokens.shape[1]
    avg_ms = (sum(timings) / len(timings)) * 1000
    return {
        "mode": "eager",
        "prompt_len": prompt_len,
        "avg_ms": round(avg_ms, 1),
        "tok_s": round(prompt_len / (avg_ms / 1000)),
        "min_ms": round(min(timings) * 1000, 1),
        "max_ms": round(max(timings) * 1000, 1),
    }

def profile_prompt_compiled(model, tokens, device, compile_mode="reduce-overhead", n_runs=5):
    """Profile prompt processing (compiled)."""
    model.eval()
    compiled_body = torch.compile(model.body, mode=compile_mode)

    # Warmup compile
    with torch.no_grad():
        _ = compiled_body(tokens.to(device), None)
        _ = compiled_body(tokens.to(device), None)

    timings = []
    with torch.no_grad():
        for _ in range(n_runs):
            start = time.perf_counter()
            _ = compiled_body(tokens.to(device), None)
            elapsed = time.perf_counter() - start
            timings.append(elapsed)

    prompt_len = tokens.shape[1]
    avg_ms = (sum(timings) / len(timings)) * 1000
    return {
        "mode": f"compiled ({compile_mode})",
        "prompt_len": prompt_len,
        "avg_ms": round(avg_ms, 1),
        "tok_s": round(prompt_len / (avg_ms / 1000)),
        "min_ms": round(min(timings) * 1000, 1),
        "max_ms": round(max(timings) * 1000, 1),
    }

def profile_generation(model, tokens, tokenizer, device, n_tokens=50,
                       mode="eager", compile_mode=None, use_recurrent=False,
                       temperature=0.0, top_p=1.0, n_runs=3):
    """Profile token generation with various configurations.

    Args:
        model: The model to profile.
        tokens: Input tokens [1, seq_len].
        tokenizer: Tokenizer for EOS detection.
        device: Device to run on.
        n_tokens: Number of tokens to generate.
        mode: "eager", "compiled", "recurrent", "compiled_recurrent".
        compile_mode: torch.compile mode (e.g. "reduce-overhead").
        use_recurrent: Whether to use recurrent Block.step.
        temperature: Sampling temperature.
        top_p: Nucleus sampling threshold.
        n_runs: Number of runs to average.
    """
    gen_kwargs = {
        "max_new_tokens": n_tokens,
        "temperature": temperature,
        "top_p": top_p,
    }

    # Determine the mode name for reporting
    if mode == "recurrent":
        gen_kwargs["use_recurrent"] = True
        mode_name = "recurrent"
    elif mode == "compiled":
        mode_name = "compiled"
    elif mode == "compiled_recurrent":
        gen_kwargs["use_recurrent"] = True
        mode_name = "compiled_recurrent"
    else:
        mode_name = "eager"

    timings = []
    actual_tokens_list = []

    for run in range(n_runs):
        start = time.perf_counter()
        gen_ids, _ = generate(
            model, tokens, tokenizer, "unicode",
            max_new_tokens=n_tokens,
            temperature=temperature,
            top_p=top_p,
            use_recurrent=(mode in ("recurrent", "compiled_recurrent")),
        )
        elapsed = time.perf_counter() - start
        actual_len = gen_ids.shape[1] - tokens.shape[1]
        timings.append(elapsed)
        actual_tokens_list.append(actual_len)

    avg_ms = (sum(timings) / len(timings)) * 1000
    avg_gen_tokens = sum(actual_tokens_list) / len(actual_tokens_list)
    return {
        "mode": mode_name,
        "gen_tokens": int(avg_gen_tokens),
        "avg_ms": round(avg_ms, 1),
        "tok_s": round(avg_gen_tokens / (avg_ms / 1000), 1),
        "min_ms": round(min(timings) * 1000, 1),
        "max_ms": round(max(timings) * 1000, 1),
    }

# ── Main ─────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Comprehensive inference benchmark")
    parser.add_argument("--checkpoint", type=str, default=None)
    parser.add_argument("--output", type=str, default="inference_benchmark.json")
    parser.add_argument("--gen-tokens", type=int, default=50, help="Tokens to generate per test")
    parser.add_argument("--device", type=str, default="cpu")
    parser.add_argument("--seq-ranges", type=str, default="16384,32768,65536,131072",
                        help="Comma-separated sequence lengths to sweep")
    args = parser.parse_args()

    # Parse seq ranges
    seq_lengths = [int(s.strip()) for s in args.seq_ranges.split(",")]

    # ── Find checkpoint ──
    if args.checkpoint:
        ckpt_path = args.checkpoint
    else:
        ckpt_dir = Path(__file__).parent.parent / "checkpoints"
        ckpts = sorted(ckpt_dir.glob("final_composition__*.pt"))
        if not ckpts:
            print("ERROR: No checkpoint found. Run training first.")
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
    vocab_size = config.model.vocab_size

    # ── Benchmark results ──
    results = {
        "checkpoint": ckpt_path,
        "config": {
            "d_model": config.model.d_model,
            "n_layers": config.model.n_layers,
            "n_rounds": config.model.n_rounds,
            "d_ff": config.model.d_ff,
            "vocab_size": vocab_size,
            "seq_len": config.data.sequence_length,
            "logo": config.model.logo,
            "chunk_size": getattr(config.model, "chunk_size", 512),
        },
        "params": {"total": total_params, "trainable": trainable_params},
        "compile_env": dict(compile_env),
        "tests": [],
        "seq_len_sweep": {},
    }

    # ── Phase 1: Short-sequence detailed profiling (128 tokens) ──
    print_section("Phase 1: Short-Sequence Detailed Profiling (128 tokens)")
    short_tokens = gen_random_tokens(tokenizer, 128, vocab_size)

    # 1a. Prompt processing — eager
    p1 = profile_prompt_eager(model, short_tokens, args.device)
    print(f"  Prompt (128 tok, eager):      {p1['tok_s']} tok/s  ({p1['avg_ms']:.1f} ms)")
    results["tests"].append({"phase": 1, "test": "prompt_eager", **p1})

    # 1b. Prompt processing — compiled
    p2 = profile_prompt_compiled(model, short_tokens, args.device, compile_mode="reduce-overhead")
    print(f"  Prompt (128 tok, compiled):   {p2['tok_s']} tok/s  ({p2['avg_ms']:.1f} ms)")
    results["tests"].append({"phase": 1, "test": "prompt_compiled", **p2})

    # 1c. Generation — eager, greedy
    g1 = profile_generation(model, short_tokens, tokenizer, args.device,
                            n_tokens=args.gen_tokens, mode="eager", temperature=0.0)
    print(f"  Generation (eager, greedy):   {g1['tok_s']} tok/s")
    results["tests"].append({"phase": 1, "test": "gen_eager_greedy", **g1})

    # 1d. Generation — eager, temp=0.8
    g2 = profile_generation(model, short_tokens, tokenizer, args.device,
                            n_tokens=args.gen_tokens, mode="eager", temperature=0.8, top_p=0.95)
    print(f"  Generation (eager, temp=0.8): {g2['tok_s']} tok/s")
    results["tests"].append({"phase": 1, "test": "gen_eager_sampled", **g2})

    # 1e. Generation — compiled body, greedy
    g3 = profile_generation(model, short_tokens, tokenizer, args.device,
                            n_tokens=args.gen_tokens, mode="compiled", temperature=0.0)
    print(f"  Generation (compiled, greedy): {g3['tok_s']} tok/s")
    results["tests"].append({"phase": 1, "test": "gen_compiled_greedy", **g3})

    # 1f. Generation — compiled body, sampled
    g4 = profile_generation(model, short_tokens, tokenizer, args.device,
                            n_tokens=args.gen_tokens, mode="compiled", temperature=0.8, top_p=0.95)
    print(f"  Generation (compiled, sampled): {g4['tok_s']} tok/s")
    results["tests"].append({"phase": 1, "test": "gen_compiled_sampled", **g4})

    # 1g. Generation — recurrent, greedy
    g5 = profile_generation(model, short_tokens, tokenizer, args.device,
                            n_tokens=args.gen_tokens, mode="recurrent", temperature=0.0)
    print(f"  Generation (recurrent, greedy): {g5['tok_s']} tok/s")
    results["tests"].append({"phase": 1, "test": "gen_recurrent_greedy", **g5})

    # 1h. Generation — recurrent, sampled
    g6 = profile_generation(model, short_tokens, tokenizer, args.device,
                            n_tokens=args.gen_tokens, mode="recurrent", temperature=0.8, top_p=0.95)
    print(f"  Generation (recurrent, sampled): {g6['tok_s']} tok/s")
    results["tests"].append({"phase": 1, "test": "gen_recurrent_sampled", **g6})

    # 1i. Generation — compiled + recurrent, greedy
    g7 = profile_generation(model, short_tokens, tokenizer, args.device,
                            n_tokens=args.gen_tokens, mode="compiled_recurrent", temperature=0.0)
    print(f"  Generation (compiled+recurrent, greedy): {g7['tok_s']} tok/s")
    results["tests"].append({"phase": 1, "test": "gen_compiled_recurrent_greedy", **g7})

    # 1j. Generation — compiled + recurrent, sampled
    g8 = profile_generation(model, short_tokens, tokenizer, args.device,
                            n_tokens=args.gen_tokens, mode="compiled_recurrent", temperature=0.8, top_p=0.95)
    print(f"  Generation (compiled+recurrent, sampled): {g8['tok_s']} tok/s")
    results["tests"].append({"phase": 1, "test": "gen_compiled_recurrent_sampled", **g8})

    # ── Phase 2: Sequence Length Sweep ──
    print_section("Phase 2: Sequence Length Sweep")
    print(f"  Testing sequence lengths: {seq_lengths}")

    for seq_len in seq_lengths:
        print(f"\n  --- Sequence Length: {seq_len:,} tokens ---")
        seq_tokens = gen_random_tokens(tokenizer, seq_len, vocab_size)
        seq_results = {}

        # Prompt processing — eager
        t0 = time.perf_counter()
        # Warmup
        with torch.no_grad():
            _ = model.body(seq_tokens.to(args.device), None)
        t1 = time.perf_counter()
        warmup_time = t1 - t0

        pe = profile_prompt_eager(model, seq_tokens, args.device)
        print(f"    Prompt (eager):        {pe['avg_ms']/1000:.2f}s  |  {pe['tok_s']:,} tok/s")
        seq_results["prompt_eager"] = pe

        # Prompt processing — compiled
        pc = profile_prompt_compiled(model, seq_tokens, args.device, compile_mode="reduce-overhead")
        print(f"    Prompt (compiled):     {pc['avg_ms']/1000:.2f}s  |  {pc['tok_s']:,} tok/s")
        seq_results["prompt_compiled"] = pc

        # Generation — eager, greedy (fewer tokens for long seq to save time)
        gen_n = min(20, max(5, seq_len // 1024))
        ge = profile_generation(model, seq_tokens, tokenizer, args.device,
                                n_tokens=gen_n, mode="eager", temperature=0.0)
        print(f"    Gen (eager, greedy):   {ge['tok_s']} tok/s  ({gen_n} tokens)")
        seq_results["gen_eager_greedy"] = ge

        # Generation — recurrent, greedy
        gr = profile_generation(model, seq_tokens, tokenizer, args.device,
                                n_tokens=gen_n, mode="recurrent", temperature=0.0)
        print(f"    Gen (recurrent):       {gr['tok_s']} tok/s  ({gen_n} tokens)")
        seq_results["gen_recurrent_greedy"] = gr

        # Generation — compiled + recurrent, greedy
        gc = profile_generation(model, seq_tokens, tokenizer, args.device,
                                n_tokens=gen_n, mode="compiled_recurrent", temperature=0.0)
        print(f"    Gen (compiled+rec):    {gc['tok_s']} tok/s  ({gen_n} tokens)")
        seq_results["gen_compiled_recurrent_greedy"] = gc

        # Compute speedup ratios
        if ge["tok_s"] > 0:
            seq_results["recurrent_speedup"] = round(gr["tok_s"] / ge["tok_s"], 2)
        if ge["tok_s"] > 0 and gc["tok_s"] > 0:
            seq_results["compiled_recurrent_speedup"] = round(gc["tok_s"] / ge["tok_s"], 2)
        if pe["tok_s"] > 0:
            seq_results["prompt_compile_speedup"] = round(pc["tok_s"] / pe["tok_s"], 2)

        results["seq_len_sweep"][str(seq_len)] = seq_results

    # ── Summary ──
    print_section("Summary")
    print(f"\n{'Config':<50} {'tok/s':>10} {'ms':>10}")
    print(f"{'-' * 70}")
    for t in results["tests"]:
        name = f"{t.get('phase', '?')}.{t.get('test', '?')}"
        tok_s = t.get("tok_s", 0)
        avg_ms = t.get("avg_ms", 0)
        print(f"  {name:<48} {tok_s:>10} {avg_ms:>10}")

    print(f"\n{'=' * 70}")
    print(f"  SEQUENCE LENGTH SWEEP SUMMARY")
    print(f"{'=' * 70}")
    header = f"{'SeqLen':>10} {'Prompt(E)':>12} {'Prompt(C)':>12} {'Gen(E)':>10} {'Gen(R)':>10} {'Gen(C+R)':>10} {'RecSpeedup':>12}"
    print(header)
    print("-" * 78)
    for seq_len, sr in results["seq_len_sweep"].items():
        pe = sr.get("prompt_eager", {})
        pc = sr.get("prompt_compiled", {})
        ge = sr.get("gen_eager_greedy", {})
        gr = sr.get("gen_recurrent_greedy", {})
        gc = sr.get("gen_compiled_recurrent_greedy", {})
        rs = sr.get("recurrent_speedup", 0)
        print(f"  {seq_len:>10} {pe.get('tok_s', 0):>12,} {pc.get('tok_s', 0):>12,} "
              f"{ge.get('tok_s', 0):>10} {gr.get('tok_s', 0):>10} {gc.get('tok_s', 0):>10} {rs:>12}")

    # Save JSON
    with open(args.output, "w") as f:
        json.dump(results, f, indent=2)
    print(f"\nResults saved to: {args.output}")
    print("\nDone.")

if __name__ == "__main__":
    main()
