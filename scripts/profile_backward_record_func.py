"""Profile backward pass with record_function labels on specific Python functions.

Wraps each major Python function in our code with torch.profiler.record_function
to get per-function backward timing. Uses the uncompiled model so labels are visible.

Usage:
    python scripts/profile_backward_record_func.py
"""

import os
os.environ["OMP_NUM_THREADS"] = "12"
os.environ["MKL_NUM_THREADS"] = "12"
os.environ["OPENBLAS_NUM_THREADS"] = "12"

import torch
import torch.profiler as profiler
from torch.profiler import record_function
from tinylab.config import Config
from tinylab.train.models import build_model


def make_model():
    config = Config()
    object.__setattr__(config.model, "type", "composition")
    object.__setattr__(config.model, "d_model", 256)
    object.__setattr__(config.model, "n_layers", 3)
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
    object.__setattr__(config.model, "n_rounds", 3)
    object.__setattr__(config.model, "n_experts", 3)
    object.__setattr__(config.model, "rope_base", 262144.0)
    object.__setattr__(config.model, "logit_bias", "none")

    model = build_model(config, "composition", n_rounds=3, n_experts=3, logo=True, logo_local_mode="ssd")
    model = model.eval()
    return model


def profile_backward_record_func(model, batch_size, seq_len, steps=1):
    """Profile backward with record_function labels on our Python functions."""
    T = seq_len
    device = next(model.parameters()).device

    # Monkey-patch Block.forward with recording
    original_block_forward = model.blocks[0].__class__.forward
    def recorded_block_forward(self, x, kv_cache, t):
        with record_function("Block.forward"):
            return original_block_forward(self, x, kv_cache, t)
    for block in model.blocks:
        block.__class__.forward = recorded_block_forward

    # Monkey-patch LoGoAttention.forward
    from tinylab.model.logo_attention import LoGoAttention
    original_attn_forward = LoGoAttention.forward
    def recorded_attn_forward(self, x, mask, doc=None):
        with record_function("LoGoAttention.forward"):
            return original_attn_forward(self, x, mask, doc)
    LoGoAttention.forward = recorded_attn_forward

    # Monkey-patch LoGoAttention._ssd_forward
    original_ssd_fwd = LoGoAttention._ssd_forward
    def recorded_ssd_fwd(self, h):
        with record_function("LoGoAttention._ssd_forward"):
            return original_ssd_fwd(self, h)
    LoGoAttention._ssd_forward = recorded_ssd_fwd

    # Monkey-patch LoGoAttention._swa_forward
    original_swa_fwd = LoGoAttention._swa_forward
    def recorded_swa_fwd(self, x, mask, h):
        with record_function("LoGoAttention._swa_forward"):
            return original_swa_fwd(self, x, mask, h)
    LoGoAttention._swa_forward = recorded_swa_fwd

    # Monkey-patch GLUMLP.forward
    from tinylab.model.glu_mlp import GLUMLP
    original_glu_fwd = GLUMLP.forward
    def recorded_glu_fwd(self, x):
        with record_function("GLUMLP.forward"):
            return original_glu_fwd(self, x)
    GLUMLP.forward = recorded_glu_fwd

    # Monkey-patch CompositionModel.body
    original_body_fwd = model.__class__.body
    def recorded_body_fwd(self, x, kv_caches):
        with record_function("CompositionModel.body"):
            return original_body_fwd(self, x, kv_caches)
    model.__class__.body = recorded_body_fwd

    # Monkey-patch CompositionModel.tied_logits
    original_logits_fwd = model.__class__.tied_logits
    def recorded_logits_fwd(self, h):
        with record_function("CompositionModel.tied_logits"):
            return original_logits_fwd(self, h)
    model.__class__.tied_logits = recorded_logits_fwd

    # Monkey-patch SSD._chunkwise_forward
    from tinylab.model.ssd import SSD
    original_ssd_chunkwise = SSD._chunkwise_forward
    def recorded_ssd_chunkwise(self, x):
        with record_function("SSD._chunkwise_forward"):
            return original_ssd_chunkwise(self, x)
    SSD._chunkwise_forward = recorded_ssd_chunkwise

    print(f"\n=== record_function Profiling (uncompiled, {steps} step(s)) ===")
    print(f"Shape: batch={batch_size}, seq={seq_len:,}")

    for step in range(steps):
        x = torch.randint(0, 256, (batch_size, T), device=device)
        t = torch.randint(0, 256, (batch_size, T), device=device)

        with profiler.profile(
            activities=[profiler.ProfilerActivity.CPU],
            record_shapes=False,
            with_stack=False,
            profile_memory=False,
        ) as prof:
            h = model.body(x, None)
            logits = model.tied_logits(h[:, -1, :])
            loss = torch.nn.functional.cross_entropy(logits, t[:, -1])
            loss.backward()

        # Get our custom labels
        label_times = {}
        for event in prof.key_averages():
            key = event.key
            # Only keep our record_function labels
            if key in ("Block.forward", "LoGoAttention.forward", "LoGoAttention._ssd_forward",
                       "LoGoAttention._swa_forward", "GLUMLP.forward", "CompositionModel.body",
                       "CompositionModel.tied_logits", "SSD._chunkwise_forward"):
                label_times[key] = label_times.get(key, 0) + event.self_cpu_time_total

        del x, t, loss
        torch.cuda.empty_cache() if torch.cuda.is_available() else None

    # Average
    for k in label_times:
        label_times[k] /= steps

    total = sum(label_times.values())
    sorted_labels = sorted(label_times.items(), key=lambda x: x[1], reverse=True)

    print(f"\n--- record_function Labels (total={total:.1f}ms) ---")
    print(f"{'Label':40s} {'Time (ms)':>10s}  {'%':>6s}")
    print("-" * 58)
    for label, ms in sorted_labels:
        pct = ms / total * 100 if total > 0 else 0
        print(f"  {label:40s} {ms:10.1f}  {pct:5.1f}%")

    # Restore originals
    LoGoAttention.forward = original_attn_forward
    LoGoAttention._ssd_forward = original_ssd_fwd
    LoGoAttention._swa_forward = original_swa_fwd
    GLUMLP.forward = original_glu_fwd
    SSD._chunkwise_forward = original_ssd_chunkwise
    model.__class__.body = original_body_fwd
    model.__class__.tied_logits = original_logits_fwd
    for block in model.blocks:
        block.__class__.forward = original_block_forward

    return label_times


def main():
    print("=" * 70)
    print("record_function Backward Profiler (uncompiled)")
    print("=" * 70)

    for batch_size, seq_len in [(4, 16384), (1, 131072)]:
        print(f"\n{'=' * 70}")
        print(f"Shape: batch={batch_size}, seq_len={seq_len:,}")
        print(f"{'=' * 70}")

        model = make_model()
        profile_backward_record_func(model, batch_size, seq_len, steps=1)
        del model

    print("\n" + "=" * 70)
    print("record_function BACKWARD PROFILING COMPLETE")
    print("=" * 70)


if __name__ == "__main__":
    main()
