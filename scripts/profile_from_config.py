#!/usr/bin/env python3
"""Run profiling against the YAML config directly.

Usage:
    uv run python scripts/profile_from_config.py composition-d256-l3-r3-w128-optimized-smoketest-light.yaml --seq-len 4096
    uv run python scripts/profile_from_config.py composition-d256-l3-r3-w128-optimized-smoketest-light.yaml --seq-len 16384 --steps 5
    uv run python scripts/profile_from_config.py composition-d256-l3-r3-w128-optimized-smoketest-light.yaml --seq-len 4096 --chrome
"""
import os
import sys
import time
import json
import argparse
import torch
import torch.nn.functional as F
from torch.profiler import profile, record_function, ProfilerActivity
from pathlib import Path
import yaml

os.environ["OMP_NUM_THREADS"] = "12"
os.environ["MKL_NUM_THREADS"] = "12"
os.environ["OPENBLAS_NUM_THREADS"] = "12"
os.environ["TORCHINDUCTOR_VECTORIZE"] = "1"

from tinylab.config import Config
from tinylab.train.models import build_model


def make_model_from_config(config_path, seq_len, batch_size):
    """Build model from YAML config, matching config exactly."""
    config = Config.from_yaml(config_path)
    # Override sequence length for profiling (pydantic frozen, use model_copy)
    config = config.model_copy(update={
        "data": config.data.model_copy(update={"sequence_length": seq_len, "batch_size": batch_size}),
    })

    # Load raw YAML to extract compile env vars (Config.from_yaml filters these out)
    raw = yaml.safe_load(Path(config_path).read_text())
    compile_env = raw.get("compile", {}).get("env", {})
    if isinstance(compile_env, dict):
        for k, v in compile_env.items():
            os.environ[k] = str(v)

    print(f"Config loaded from: {config_path}")
    print(f"  d_model={config.model.d_model}, n_layers={config.model.n_layers}, n_rounds={config.model.n_rounds}")
    print(f"  d_head={config.model.d_head}, q_heads={config.model.q_heads}, kv_heads={config.model.kv_heads}")
    print(f"  d_ff={config.model.d_ff}, act={config.model.act}")
    print(f"  window={config.model.window}, logo={config.model.logo}")
    print(f"  vocab_size={config.model.vocab_size}, rms_eps={config.model.rms_eps}")
    print(f"  rope_base={config.model.rope_base}")
    print(f"  logo_local_mode={config.model.logo_local_mode}")
    if hasattr(config.model, 'mamba3_mimo_rank') and config.model.mamba3_mimo_rank:
        print(f"  mamba3_mimo_rank={config.model.mamba3_mimo_rank}")
        print(f"  mamba3_trapezoidal={config.model.mamba3_trapezoidal}")
        print(f"  mamba3_bc_norm={config.model.mamba3_bc_norm}")
    if hasattr(config.model, 'n_experts') and config.model.n_experts:
        print(f"  n_experts={config.model.n_experts}")

    device = torch.device("cpu")
    model = build_model(config, "composition", n_rounds=config.model.n_rounds, logo=config.model.logo, logo_local_mode=config.model.logo_local_mode)
    model = model.to(device).eval()

    # Enable compile from config
    compile_mode = getattr(config, 'compile', None)
    if compile_mode and hasattr(compile_mode, 'mode'):
        mode = compile_mode.mode
    else:
        mode = "max-autotune"  # default to our config's setting
    print(f"  Compile mode: {mode}")
    model.enable_compile(mode=mode)

    total_params = sum(p.numel() for p in model.parameters())
    print(f"  Params: {total_params:,}")

    # Warmup compile
    x = torch.randint(0, config.model.vocab_size, (batch_size, seq_len), device=device)
    t = torch.randint(0, config.model.vocab_size, (batch_size, seq_len), device=device)
    loss = model.compiled_loss(x, t, None)
    loss.backward()
    del loss, x, t
    print(f"  Compile warmup done.")

    return model, config, device


def create_batch(model, device, batch_size, seq_len, vocab_size):
    """Create batch padded to SWA window boundaries."""
    input_ids = torch.randint(0, vocab_size, (batch_size, seq_len), device=device)
    labels = torch.randint(0, vocab_size, (batch_size, seq_len), device=device)
    T = input_ids.shape[1]
    swa_window = getattr(model.c, "window", 128)
    while True:
        C = min(64, max(1, T // 2))
        if T % C != 0:
            pad = C - (T % C)
            input_ids = torch.cat([input_ids, torch.zeros((1, pad), dtype=input_ids.dtype, device=device)], dim=1)
            labels = torch.cat([labels, torch.zeros((1, pad), dtype=labels.dtype, device=device)], dim=1)
            T = input_ids.shape[1]
            continue
        if T % swa_window != 0:
            pad = swa_window - (T % swa_window)
            input_ids = torch.cat([input_ids, torch.zeros((1, pad), dtype=input_ids.dtype, device=device)], dim=1)
            labels = torch.cat([labels, torch.zeros((1, pad), dtype=labels.dtype, device=device)], dim=1)
            T = input_ids.shape[1]
            continue
        break
    return input_ids, labels


def profile_step_phases(model, device, batch_size, seq_len, vocab_size, n_steps=5):
    """Profile end-to-end training step phases (fwd, bwd, clip, opt)."""
    timings_list = []
    for step in range(n_steps):
        timings = {}
        input_ids, labels = create_batch(model, device, batch_size, seq_len, vocab_size)

        t0 = time.time()
        optimizer = torch.optim.AdamW(model.parameters(), lr=0.001)
        optimizer.zero_grad()
        loss = model.compiled_loss(input_ids, labels, None)
        timings["forward"] = time.time() - t0

        t0 = time.time()
        loss.backward()
        timings["backward"] = time.time() - t0

        t0 = time.time()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        timings["grad_clip"] = time.time() - t0

        timings["optimizer_step"] = 0.0  # skip for large seq

        timings_list.append(timings)
        del input_ids, labels, loss, optimizer

    post = timings_list[1:]
    avg = {}
    for k in post[0].keys():
        avg[k] = sum(t[k] for t in post) / len(post)
    total = sum(avg.values())
    tok_s = (batch_size * seq_len) / total
    return avg, total, tok_s


def profile_with_labels(model, batch_size, seq_len, vocab_size, output_dir):
    """Profile with record_function labels + Chrome trace."""
    from tinylab.model.logo_attention import LoGoAttention

    device = next(model.parameters()).device
    input_ids, labels = create_batch(model, device, batch_size, seq_len, vocab_size)
    x = input_ids
    t = labels

    # Monkey-patch for record_function labels
    original_block = model.blocks[0].__class__.forward
    def recorded_block(self, x, mask, doc=None, aux=None, nope_log_a=362.0):
        with record_function("Block.norm1"):
            h = self.n1(x)
        with record_function("Block.mixer"):
            mx = self.mixer(h, mask, doc)
            x = x + mx
        with record_function("Block.norm2"):
            h2 = self.n2(x)
        with record_function("Block.mlp"):
            if self.mlp is not None:
                out = self.mlp(h2)
            elif self.g is not None and hasattr(self.g, 'w_gu'):
                out = self.g(h2)
            else:
                out = self.d(F.silu(self.g(h2)) * self.u(h2))
        return out
    for b in model.blocks:
        b.__class__.forward = recorded_block

    original_attn = LoGoAttention.forward
    def recorded_attn(self, x, mask, doc=None):
        with record_function("LoGo.local"):
            if self.logo_local_mode == "ssd":
                local_out = self._ssd_local_forward(x)
            else:
                local_out = self._swa_forward(x, mask, x)
        with record_function("LoGo.global"):
            global_out = self._ssd_forward(x)
        with record_function("LoGo.context_norm"):
            B, T, _ = local_out.shape
            if self.d_model == self.q_heads * self.d_head:
                local_normed = local_out.view(B, T, self.q_heads, self.d_head)
                global_normed = global_out.view(B, T, self.q_heads, self.d_head)
                local_rms = local_normed.pow(2).mean(-1, keepdim=True).add(self.ctx_norm_eps).rsqrt()
                local_normed = local_normed * local_rms * self.ctx_norm_local[None, None, :, None]
                global_rms = global_normed.pow(2).mean(-1, keepdim=True).add(self.ctx_norm_eps).rsqrt()
                global_normed = global_normed * global_rms * self.ctx_norm_global[None, None, :, None]
                local_out = local_normed.view(B, T, self.q_heads * self.d_head)
                global_out = global_normed.view(B, T, self.q_heads * self.d_head)
        with record_function("LoGo.gate"):
            gate_val = torch.sigmoid(self.gate(x))
        with record_function("LoGo.blend"):
            out = (1.0 - gate_val) * local_out + gate_val * global_out
        with record_function("LoGo.residual"):
            return x + out
    LoGoAttention.forward = recorded_attn

    original_body = model.__class__.body
    def recorded_body(self, x, kv_caches):
        with record_function("CompositionModel.body"):
            return original_body(self, x, kv_caches)
    model.__class__.body = recorded_body

    original_logits = model.__class__.tied_logits
    def recorded_logits(self, h):
        with record_function("CompositionModel.tied_logits"):
            return original_logits(self, h)
    model.__class__.tied_logits = recorded_logits

    trace_path = f"{output_dir}/trace_batch{batch_size}_seq{seq_len}.json"

    with profile(
        activities=[ProfilerActivity.CPU],
        record_shapes=True,
        profile_memory=False,
        with_stack=True,
        with_flops=False,
    ) as prof:
        h = model.body(x, None)
        logits = model.tied_logits(h[:, -1, :])
        loss = F.cross_entropy(logits, t[:, -1])
        loss.backward()

    prof.export_chrome_trace(trace_path)

    label_times = {}
    aten_times = {}
    for event in prof.key_averages(group_by_input_shape=True):
        key = event.key
        if ":" not in key and not key.startswith("aten::"):
            label_times[key] = label_times.get(key, 0) + event.self_cpu_time_total
        else:
            aten_times[key] = aten_times.get(key, 0) + event.self_cpu_time_total

    # Restore
    LoGoAttention.forward = original_attn
    model.__class__.body = original_body
    model.__class__.tied_logits = original_logits
    for b in model.blocks:
        b.__class__.forward = original_block

    return label_times, aten_times, trace_path


def print_results(label_times, aten_times, step_timings, batch_size, seq_len):
    total_step = sum(step_timings.values())
    tok_s = batch_size * seq_len / total_step

    print(f"\n{'=' * 70}")
    print(f"RESULTS: batch={batch_size}, seq_len={seq_len:,}")
    print(f"{'=' * 70}")

    print(f"\n--- Step Phase Breakdown ---")
    for k, v in sorted(step_timings.items(), key=lambda x: -x[1]):
        pct = v / total_step * 100
        print(f"  {k:20s}: {v*1000:8.1f} ms ({pct:5.1f}%)  |  {tok_s:8.0f} tok/s")

    if label_times:
        total_labels = sum(label_times.values())
        print(f"\n--- Record Function Labels (total={total_labels:.1f}ms) ---")
        print(f"{'Label':40s} {'Time (ms)':>10s}  {'%':>6s}")
        print("-" * 58)
        for label, ms in sorted(label_times.items(), key=lambda x: -x[1]):
            pct = ms / total_labels * 100
            print(f"  {label:40s} {ms:10.1f}  {pct:5.1f}%")

    if aten_times:
        total_aten = sum(aten_times.values())
        print(f"\n--- ATen Kernels (total={total_aten:.1f}ms, top 20) ---")
        print(f"{'Kernel':50s} {'Time (ms)':>10s}  {'%':>6s}")
        print("-" * 68)
        for key, ms in sorted(aten_times.items(), key=lambda x: -x[1])[:20]:
            pct = ms / total_aten * 100
            print(f"  {key:50s} {ms:10.1f}  {pct:5.1f}%")


def main():
    parser = argparse.ArgumentParser(description="Profile from YAML config")
    parser.add_argument("config", type=str, help="Path to YAML config")
    parser.add_argument("--seq-len", type=str, default="4096,16384", help="Comma-separated sequence lengths")
    parser.add_argument("--batch-size", type=int, default=4)
    parser.add_argument("--steps", type=int, default=5, help="Number of profiling steps")
    parser.add_argument("--chrome", action="store_true", help="Run record_function profiling")
    parser.add_argument("--output-dir", default=".hermes/cache/scratch")
    args = parser.parse_args()

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    seq_lens = [int(s.strip()) for s in args.seq_len.split(",")]

    print("=" * 70)
    print(f"Profiling from config: {args.config}")
    print(f"Torch: {torch.__version__}, Threads: {torch.get_num_threads()}, Cores: {os.cpu_count()}")
    print("=" * 70)

    all_results = {}

    for seq_len in seq_lens:
        bs = args.batch_size if seq_len <= 32768 else 1
        print(f"\n{'=' * 70}")
        print(f"Running: batch={bs}, seq_len={seq_len:,}")
        print(f"{'=' * 70}")

        model, config, device = make_model_from_config(args.config, seq_len, bs)
        vocab_size = config.model.vocab_size

        # Phase 1: Step phases
        print("\n--- Phase 1: Step Phase Timing ---")
        avg, total, tok_s = profile_step_phases(model, device, bs, seq_len, vocab_size, n_steps=args.steps)
        print(f"\n  AVERAGED (steps 1-{args.steps-1}, no compile warmup):")
        print(f"  Total: {total*1000:.0f} ms | {tok_s:.0f} tok/s")
        for k, v in sorted(avg.items(), key=lambda x: -x[1]):
            pct = v / total * 100
            print(f"    {k:20s}: {v*1000:6.1f} ms ({pct:5.1f}%)")

        all_results[str(seq_len)] = {
            "batch_size": bs,
            "seq_len": seq_len,
            "total_ms": round(total * 1000),
            "tok_s": round(tok_s),
            "phases": {k: round(v * 1000, 1) for k, v in avg.items()},
        }

        # Phase 2: Record function + Chrome trace
        if args.chrome:
            print("\n--- Phase 2: Record Function Labels + Chrome Trace ---")
            label_times, aten_times, trace_path = profile_with_labels(model, bs, seq_len, vocab_size, output_dir)
            print(f"  Chrome trace: {trace_path}")
            print_results(label_times, aten_times, avg, bs, seq_len)

        del model

    # Summary
    print(f"\n{'=' * 70}")
    print("SUMMARY")
    print(f"{'=' * 70}")
    print(f"{'SeqLen':>10} {'Batch':>6} {'Train ms':>10} {'Train tok/s':>12}")
    print(f"{'─' * 40}")
    for sl, r in all_results.items():
        print(f"  {int(sl):>10,} {r['batch_size']:>6} {r['total_ms']:>10} {r['tok_s']:>12,}")

    # Save JSON
    out_file = output_dir / f"profile_from_config_{Path(args.config).stem}.json"
    with open(out_file, "w") as f:
        json.dump(all_results, f, indent=2)
    print(f"\nResults saved to: {out_file}")
    print("Done.")


if __name__ == "__main__":
    main()
