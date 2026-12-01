#!/usr/bin/env python3
"""Simplified comprehensive profiler — single steady-state step, no schedule.

Captures:
1. End-to-end step phase timing
2. record_function labels (compiled model)
3. Chrome trace export
4. ATen kernel breakdown with shape grouping

Usage:
    python scripts/profile_comprehensive.py
"""

import os
os.environ["OMP_NUM_THREADS"] = "12"
os.environ["MKL_NUM_THREADS"] = "12"
os.environ["OPENBLAS_NUM_THREADS"] = "12"
os.environ["TORCHINDUCTOR_VECTORIZE"] = "1"

import time
import torch
import torch.nn.functional as F
from torch.profiler import profile, record_function, ProfilerActivity

from tinylab.config import Config
from tinylab.train.models import build_model
from tinylab.train.optimizers import MuonWithAuxAdam


def make_model_and_optimizer(seq_len=16384, batch_size=4):
    config = Config()
    object.__setattr__(config.model, "type", "composition")
    object.__setattr__(config.model, "d_model", 256)
    object.__setattr__(config.model, "n_layers", 5)
    object.__setattr__(config.model, "window", 128)
    object.__setattr__(config.model, "d_head", 64)
    object.__setattr__(config.model, "q_heads", 2)
    object.__setattr__(config.model, "kv_heads", 1)
    object.__setattr__(config.model, "d_ff", 256)
    object.__setattr__(config.model, "act", "relu2")
    object.__setattr__(config.model, "vocab_size", 256)
    object.__setattr__(config.model, "rms_eps", 1e-6)
    object.__setattr__(config.model, "logo", True)
    object.__setattr__(config.model, "logo_local_mode", "ssd")
    object.__setattr__(config.model, "logo_window", 32)
    object.__setattr__(config.model, "chunk_size", 512)
    object.__setattr__(config.model, "n_rounds", 2)
    object.__setattr__(config.model, "n_experts", 2)
    object.__setattr__(config.model, "rope_base", 262144.0)
    object.__setattr__(config.model, "logit_bias", "none")

    device = torch.device("cpu")
    model = build_model(config, "composition", n_rounds=2, n_experts=2, logo=True, logo_local_mode="ssd")
    model = model.to(device)
    for p in model.parameters():
        p.requires_grad = True

    model.enable_compile(mode="max-autotune")
    total_params = sum(p.numel() for p in model.parameters())
    print(f"Model: {type(model).__name__}, params: {total_params:,}, layers: {model.c.n_layers}, rounds: {model.c.n_rounds}")

    # Warmup compile
    warmup_input = torch.randint(0, 256, (batch_size, seq_len), device=device)
    warmup_target = torch.randint(0, 256, (batch_size, seq_len), device=device)
    loss = model.compiled_loss(warmup_input, warmup_target, None)
    loss.backward()
    del loss, warmup_input, warmup_target
    print(f"Compile warmup done (seq={seq_len})")

    muon_params = [p for p in model.parameters() if p.ndim >= 2]
    other_params = [p for p in model.parameters() if p.ndim < 2]
    optimizer = MuonWithAuxAdam([
        dict(params=muon_params, lr=0.01, weight_decay=0.1, momentum=0.95,
             ns_steps=5, ns_coefficients=(3.4445, -4.775, 2.0315),
             adjust_lr_fn="match_rms_adamw"),
        dict(params=other_params, lr=0.001, weight_decay=0.1, betas=(0.9, 0.95)),
    ])

    return model, optimizer, device


def create_batch(model, device, batch_size, seq_len):
    input_ids = torch.randint(0, 256, (batch_size, seq_len), device=device)
    labels = torch.randint(0, 256, (batch_size, seq_len), device=device)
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


def profile_step_phases(model, optimizer, device, batch_size, seq_len):
    timings = {}
    input_ids, labels = create_batch(model, device, batch_size, seq_len)

    t0 = time.time()
    optimizer.zero_grad()
    loss = model.compiled_loss(input_ids, labels, None)
    timings["forward"] = time.time() - t0

    t0 = time.time()
    loss.backward()
    timings["backward"] = time.time() - t0

    t0 = time.time()
    torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
    timings["grad_clip"] = time.time() - t0

    t0 = time.time()
    optimizer.step()
    timings["optimizer_step"] = time.time() - t0

    total = sum(timings.values())
    return timings, total


def profile_with_labels(model, batch_size, seq_len, output_dir=".hermes/cache/scratch"):
    from tinylab.model.logo_attention import LoGoAttention
    from tinylab.model.ssd import SSD

    device = next(model.parameters()).device
    T = seq_len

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
                out = self.g(h2)  # FusedGLUMLP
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

    x = torch.randint(0, 256, (batch_size, T), device=device)
    t = torch.randint(0, 256, (batch_size, T), device=device)

    print(f"\n=== Record Function Profiling (compiled, 1 step) ===")
    print(f"Shape: batch={batch_size}, seq={seq_len:,}")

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
    print(f"  Chrome trace: {trace_path}")

    label_times = {}
    aten_times = {}
    for event in prof.key_averages(group_by_input_shape=True):
        key = event.key
        if ":" not in key and not key.startswith("aten::"):
            label_times[key] = label_times.get(key, 0) + event.self_cpu_time_total
        else:
            aten_times[key] = aten_times.get(key, 0) + event.self_cpu_time_total

    print(f"  Events collected: {len(list(prof.key_averages()))}")

    del x, t, loss

    # Restore
    LoGoAttention.forward = original_attn
    model.__class__.body = original_body
    model.__class__.tied_logits = original_logits
    for b in model.blocks:
        b.__class__.forward = original_block

    return label_times, aten_times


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
    print("=" * 70)
    print("Comprehensive Training Profiler (simplified)")
    print(f"  OMP_NUM_THREADS={os.environ.get('OMP_NUM_THREADS')}")
    print(f"  torch.get_num_threads()={torch.get_num_threads()}")
    print("=" * 70)

    for batch_size, seq_len in [(4, 16384), (1, 131072)]:
        print(f"\n{'=' * 70}")
        print(f"Running: batch={batch_size}, seq_len={seq_len:,}")
        print(f"{'=' * 70}")

        model, optimizer, device = make_model_and_optimizer(seq_len, batch_size)

        # Phase 1: End-to-end step timing (5 steps, skip first)
        print("\n--- Phase 1: Step Phase Timing ---")
        timings_list = []
        for step in range(5):
            tms, total = profile_step_phases(model, optimizer, device, batch_size, seq_len)
            timings_list.append(tms)
            tok_s = batch_size * seq_len / total
            print(f"  Step {step}: {total*1000:.0f} ms | {tok_s:.0f} tok/s")

        post_warmup = timings_list[1:]
        avg_timings = {}
        for k in post_warmup[0].keys():
            avg_timings[k] = sum(t[k] for t in post_warmup) / len(post_warmup)

        # Phase 2: Record function + Chrome trace
        print("\n--- Phase 2: Record Function Labels + Chrome Trace ---")
        label_times, aten_times = profile_with_labels(model, batch_size, seq_len)

        print_results(label_times, aten_times, avg_timings, batch_size, seq_len)

        del model, optimizer

    print("\n" + "=" * 70)
    print("PROFILING COMPLETE")
    print("=" * 70)


if __name__ == "__main__":
    main()
