"""Benchmark different model variants serially on single-core CPU.

Runs V0 (baseline swa/lin) and V1 (banded_swa/vectorized_lin with
bottleneck FFN, QK norm, casted linear, spectral norm) sequentially,
each pinned to a dedicated CPU core. All runs log to W&B for easy
comparison.

Usage::

    # Run all variants (100 steps each)
    python -m tinylab.bench.model_variants --steps 100

    # Run specific variants
    python -m tinylab.bench.model_variants --variants v0 v1-bottleneck v1

    # Custom data source
    python -m tinylab.bench.model_variants --data-source mathcamps --steps 200
"""

from __future__ import annotations

import os
import time
from dataclasses import dataclass, field
from typing import Optional

import torch
import torch.nn as nn


@dataclass
class ModelVariant:
    """Configuration for a single model variant."""

    name: str  # W&B run name
    model_type: str  # "v0" or "v1"
    layer_types: tuple[str, ...] = field(default=("swa", "lin", "swa", "lin", "swa", "lin"))
    d_model: int = 256
    n_layers: int = 6
    q_heads: int = 2
    d_head: int = 32
    kv_heads: int = 1
    window: int = 256
    d_state: int = 32
    d_ff: int = 640
    act: str = "silu"
    vocab_size: int = 16384
    rms_eps: float = 1e-6
    rope_base: float = 10000.0
    readout: str = "tied"
    logit_bias: str = "none"
    # V1-specific
    bottleneck_ffn: bool = False
    latent_dim: int = 128
    qk_norm: bool = False
    casted_linear: bool = False
    spectral_norm: bool = False

    def __post_init__(self) -> None:
        """Convert layer_types to tuple if needed."""
        if isinstance(self.layer_types, list):
            self.layer_types = tuple(self.layer_types)

    def to_v0_config(self) -> None:  # type: ignore[empty-body]
        """Returns a ModelConfig for V0."""
        from ...config import ModelConfig

        return ModelConfig(
            d_model=self.d_model,
            n_layers=self.n_layers,
            layer_types=list(self.layer_types),
            q_heads=self.q_heads,
            d_head=self.d_head,
            kv_heads=self.kv_heads,
            window=self.window,
            d_state=self.d_state,
            d_ff=self.d_ff,
            act=self.act,
            vocab_size=self.vocab_size,
            rms_eps=self.rms_eps,
            rope_base=self.rope_base,
            readout=self.readout,
            logit_bias=self.logit_bias,
        )

    def to_v1_config(self) -> None:  # type: ignore[empty-body]
        """Returns a V1Config for V1."""
        from ...model.v1.config import V1Config

        return V1Config(
            d_model=self.d_model,
            n_layers=self.n_layers,
            layer_types=self.layer_types,
            q_heads=self.q_heads,
            d_head=self.d_head,
            kv_heads=self.kv_heads,
            window=self.window,
            d_state=self.d_state,
            d_ff=self.d_ff,
            act=self.act,
            vocab_size=self.vocab_size,
            rms_eps=self.rms_eps,
            rope_base=self.rope_base,
            readout=self.readout,
            logit_bias=self.logit_bias,
            bottleneck_ffn=self.bottleneck_ffn,
            latent_dim=self.latent_dim,
            qk_norm=self.qk_norm,
            casted_linear=self.casted_linear,
            spectral_norm=self.spectral_norm,
        )


# ---------------------------------------------------------------------------
# Predefined variants
# ---------------------------------------------------------------------------

VARIANTS: list[ModelVariant] = [
    ModelVariant(
        name="v0-swa-lin",
        model_type="v0",
        layer_types=("swa", "lin", "swa", "lin", "swa", "lin"),
    ),
    ModelVariant(
        name="v1-bottleneck",
        model_type="v1",
        layer_types=(
            "banded_swa",
            "vectorized_lin",
            "banded_swa",
            "vectorized_lin",
            "banded_swa",
            "vectorized_lin",
        ),
        bottleneck_ffn=True,
        qk_norm=True,
        casted_linear=True,
        spectral_norm=True,
        latent_dim=128,
    ),
    ModelVariant(
        name="v1-no-bottleneck",
        model_type="v1",
        layer_types=(
            "banded_swa",
            "vectorized_lin",
            "banded_swa",
            "vectorized_lin",
            "banded_swa",
            "vectorized_lin",
        ),
        bottleneck_ffn=False,
        qk_norm=True,
        casted_linear=True,
        spectral_norm=True,
    ),
    ModelVariant(
        name="v1-no-spectral",
        model_type="v1",
        layer_types=(
            "banded_swa",
            "vectorized_lin",
            "banded_swa",
            "vectorized_lin",
            "banded_swa",
            "vectorized_lin",
        ),
        bottleneck_ffn=True,
        qk_norm=True,
        casted_linear=True,
        spectral_norm=False,
        latent_dim=128,
    ),
]


def get_variant(name: str) -> ModelVariant:
    """Look up a variant by name."""
    for v in VARIANTS:
        if v.name == name:
            return v
    raise ValueError(f"Unknown variant: {name}. Available: {[v.name for v in VARIANTS]}")


def pin_to_core(core_id: int) -> None:
    """Pin this process/thread to a specific CPU core.

    Uses os.sched_setaffinity() on Linux.
    """
    os.sched_setaffinity(0, {core_id})
    print(f"Pinned to core {core_id}")


def build_model(variant: ModelVariant, device: str = "cpu") -> nn.Module:  # type: ignore[no-untyped-def]
    """Build and return a model for the given variant."""
    if variant.model_type == "v0":
        from ...model.core import Model

        cfg = variant.to_v0_config()
        model = Model(cfg)
    elif variant.model_type == "v1":
        from ...model.v1.core import V1Model

        cfg = variant.to_v1_config()
        model = V1Model(cfg)
    else:
        raise ValueError(f"Unknown model type: {variant.model_type}")

    model = model.to(device)
    param_count = sum(p.numel() for p in model.parameters())
    print(f"  {variant.name}: {param_count:,} parameters")
    return model


def run_variant(
    variant: ModelVariant,
    steps: int,
    data_source: str,
    dataset_name: str,
    dataset_config: str,
    data_file: Optional[str],
    core_id: int,
    wandb_project: str,
    device: str = "cpu",
) -> dict[str, float]:
    """Run training for a single variant on a pinned core.

    Args:
        variant: Model configuration.
        steps: Number of training steps.
        data_source: Data source (mathcamps or littlecurriculum).
        dataset_name: Dataset name.
        dataset_config: Dataset configuration.
        data_file: Optional local data file.
        core_id: CPU core to pin to.
        wandb_project: W&B project name.
        device: PyTorch device.

    Returns:
        Dict with final metrics (loss, time, etc.).
    """
    print(f"\n{'=' * 60}")
    print(f"Running variant: {variant.name}")
    print(f"  Steps: {steps}")
    print(f"  Data source: {data_source}")
    print(f"  Pinned to core: {core_id}")
    print(f"{'=' * 60}\n")

    # Pin to core
    pin_to_core(core_id)

    # Start timer
    start_time = time.time()

    # Set up W&B run
    import wandb

    run = wandb.init(
        project=wandb_project,
        name=variant.name,
        config={
            "variant": variant.name,
            "model_type": variant.model_type,
            "steps": steps,
            "data_source": data_source,
            "dataset_name": dataset_name,
            "dataset_config": dataset_config,
            "core_id": core_id,
        },
        reinit=True,
    )

    # Import train dependencies
    import torch.nn as nn
    import torch.optim as optim
    from transformers import AutoTokenizer
    from ...data.dataset import TokenizedDataset, create_dataloader

    # Build tokenizer
    tokenizer = AutoTokenizer.from_pretrained("nvidia/NVIDIA-Nemotron-Nano-9B-v2")
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    # Build model
    model = build_model(variant, device)
    model_vocab_size = model.c.vocab_size

    # Build dataset using TokenizedDataset constructor directly
    dataset = TokenizedDataset(
        tokenizer_name="nvidia/NVIDIA-Nemotron-Nano-9B-v2",
        data_source=data_source,
        dataset_name=dataset_name,
        dataset_config=dataset_config,
        data_file=data_file or "",
    )

    # Create mask for attention
    if variant.model_type == "v0":
        from ...model.swa import swa_mask

        mask = swa_mask(variant.to_v0_config(), dtype=torch.float32, device=device)
    else:
        v1_cfg = variant.to_v1_config()
        mask = None  # V1 computes mask internally

    # Training loop
    optimizer = optim.AdamW(model.parameters(), lr=1e-4)
    model.train()

    losses: list[float] = []
    seq_len = dataset.seq_length

    # Use create_dataloader like train.py does
    dl = create_dataloader(dataset)
    step_count = 0

    for batch in dl:
        if step_count >= steps:
            break

        input_ids = batch["input_ids"]  # [1, seq_len]
        labels = batch["labels"]  # [1, seq_len]

        # Clamp token IDs to model vocab
        input_ids = torch.clamp(input_ids, 0, model_vocab_size - 1)
        labels = torch.clamp(labels, 0, model_vocab_size - 1)

        # Forward pass
        hidden = model.body(input_ids, mask)
        logits = model.tied_logits(hidden)

        # Loss
        loss = nn.functional.cross_entropy(
            logits.view(-1, logits.shape[-1]),
            labels.view(-1),
            ignore_index=tokenizer.pad_token_id or 0,
        )

        # Backward
        optimizer.zero_grad()
        loss.backward()

        # Gradient clipping
        nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)

        optimizer.step()

        # Log to W&B
        loss_val = loss.item()
        losses.append(loss_val)
        step_count += 1

        if step_count % 10 == 0 or step_count == steps:
            run.log(
                {
                    "loss": loss_val,
                    "step": step_count,
                }
            )
            print(f"  Step {step_count}/{steps}, loss={loss_val:.4f}")

    # Compute final metrics
    elapsed = time.time() - start_time
    avg_loss = sum(losses) / len(losses)
    final_loss = losses[-1] if losses else float("nan")

    # Log final metrics to W&B
    run.log(
        {
            "avg_loss": avg_loss,
            "final_loss": final_loss,
            "elapsed_seconds": elapsed,
            "steps_per_second": steps / elapsed,
            "param_count": sum(p.numel() for p in model.parameters()),
        }
    )
    run.finish()

    metrics = {
        "variant": variant.name,
        "avg_loss": avg_loss,
        "final_loss": final_loss,
        "elapsed_seconds": elapsed,
        "steps_per_second": steps / elapsed,
        "param_count": sum(p.numel() for p in model.parameters()),
    }

    print(f"\n{'=' * 60}")
    print(f"Variant {variant.name} complete:")
    print(f"  Avg loss: {avg_loss:.4f}")
    print(f"  Final loss: {final_loss:.4f}")
    print(f"  Elapsed: {elapsed:.1f}s")
    print(f"  Steps/sec: {steps / elapsed:.2f}")
    print(f"  Parameters: {metrics['param_count']:,}")
    print(f"{'=' * 60}")

    return metrics


def main() -> None:
    """Run all model variants serially on different cores."""
    import argparse

    parser = argparse.ArgumentParser(description="Benchmark model variants serially on single-core CPU")
    parser.add_argument(
        "--variants",
        nargs="+",
        default=[v.name for v in VARIANTS],
        help="Variants to run (default: all)",
    )
    parser.add_argument("--steps", type=int, default=100, help="Steps per variant")
    parser.add_argument(
        "--data-source",
        default="mathcamps",
        choices=["mathcamps", "littlecurriculum"],
        help="Data source (default: mathcamps)",
    )
    parser.add_argument(
        "--dataset-name",
        default="mathcamps/mathcamps",
        help="HF dataset name (used with littlecurriculum source)",
    )
    parser.add_argument(
        "--dataset-config",
        default="math",
        help="Dataset config/variant (used with littlecurriculum source)",
    )
    parser.add_argument("--data-file", default=None, help="Local data file")
    parser.add_argument("--wandb-project", default="m2r-variants", help="W&B project")
    parser.add_argument("--device", default="cpu", help="PyTorch device")
    args = parser.parse_args()

    # Lookup variants
    variants = [get_variant(n) for n in args.variants]

    print(f"\n{'#' * 60}")
    print(f"# Benchmarking {len(variants)} variants x {args.steps} steps")
    print(f"{'#' * 60}\n")

    # Run variants serially on different cores
    all_metrics: list[dict[str, float]] = []
    n_cores = len(variants)

    for i, variant in enumerate(variants):
        core_id = i % n_cores  # Round-robin core assignment
        try:
            metrics = run_variant(
                variant=variant,
                steps=args.steps,
                data_source=args.data_source,
                dataset_name=args.dataset_name,
                dataset_config=args.dataset_config,
                data_file=args.data_file,
                core_id=core_id,
                wandb_project=args.wandb_project,
                device=args.device,
            )
            all_metrics.append(metrics)
        except Exception as e:
            print(f"ERROR running variant {variant.name}: {e}")
            import traceback

            traceback.print_exc()
            all_metrics.append(
                {
                    "variant": variant.name,
                    "error": str(e),
                }
            )

    # Print final summary table
    print(f"\n{'=' * 80}")
    print(f"{'Variant':<25} {'Avg Loss':<12} {'Final Loss':<12} {'Steps/sec':<12} {'Params':<10}")
    print(f"{'=' * 80}")
    for m in all_metrics:
        if "error" in m:
            print(f"{m['variant']:<25} {'ERROR':<60}")
        else:
            print(
                f"{m['variant']:<25} {m['avg_loss']:<12.4f} "
                f"{m['final_loss']:<12.4f} {m['steps_per_second']:<12.2f} "
                f"{m['param_count']:<10,}"
            )
    print(f"{'=' * 80}\n")

    print("Benchmark complete. Check W&B for detailed plots.")


if __name__ == "__main__":
    main()
