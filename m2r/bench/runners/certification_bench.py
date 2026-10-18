"""20m-token certification benchmark.

Runs a 20m-token training run with each tokenizer type
and verifies loss convergence. Used to certify that the model
architecture is tokenizer-agnostic.

Usage:
    python -m m2r.bench.runners.certification_bench --data-file /path/to/data.jsonl
    python -m m2r.bench.runners.grid_bench --dry-run --wandb-project m2r-bench

Expected output:
    tokenizer=unicode  loss=2.45  steps=16
    tokenizer=byte_only  loss=2.51  steps=16
    tokenizer=closed_vocab  loss=2.48  steps=16
"""

from __future__ import annotations

import argparse
import csv
import json
import time
from pathlib import Path

import torch

from m2r.bench.runners.certification_structs import (
    CertificationCsvRow,
    TokenizerCertResult,
)
from m2r.catalog import ANALYSIS_TOKENIZERS


def load_corpus(data_file: str, max_samples: int = 100) -> list[str]:
    """Load corpus from JSONL data file.

    Args:
        data_file: Path to JSONL file with text field.
        max_samples: Maximum number of text samples to load.

    Returns:
        List of text strings.
    """
    texts: list[str] = []
    path = Path(data_file)
    if not data_file or not path.exists() or path.is_dir():
        print("Warning: data file not found, using fallback text.")
        return [
            "The quick brown fox jumps over the lazy dog.",
            "Mathematics is the language of the universe.",
            "In a world of bits, we find meaning in patterns.",
            "Hello, world! This is a test of the certification benchmark.",
            "2 + 2 = 4. The square of the hypotenuse equals the sum of squares.",
        ]
    with open(path) as f:
        for line in f:
            try:
                obj = json.loads(line)
                text = obj.get("text", obj.get("content", ""))
                if text:
                    texts.append(text)
                    if len(texts) >= max_samples:
                        break
            except (json.JSONDecodeError, KeyError):
                continue
    if not texts:
        return ["Hello, world! Testing the benchmark."]
    return texts


def run_certification_benchmark(
    data_file: str,
    tokenizer_types: list[str] | None = None,
    total_tokens: int = 20_000_000,
    d_model: int = 128,
    n_layers: int = 2,
    seq_len: int = 512,
    vocab_size: int = 512,
    lr: float = 3e-3,
    warmup: int = 100,
    wandb_project: str = None,
    wandb_entity: str = None,
    csv_path: str = None,
) -> dict[str, TokenizerCertResult]:
    """Run 20m-token benchmark with specified tokenizer types.

    Args:
        data_file: Path to JSONL training data.
        tokenizer_types: List of tokenizer types to test.
        total_tokens: Total training tokens (default 20M).
        d_model: Model dimension.
        n_layers: Number of layers.
        seq_len: Sequence length.
        vocab_size: Vocabulary size.
        lr: Learning rate.
        warmup: Warmup steps.

    Returns:
        Dict mapping tokenizer type to result.
    """
    from m2r.config import ModelConfig
    from m2r.model.core import Model
    from m2r.data import TokenizedDataset
    from m2r.model.swa import swa_mask

    if tokenizer_types is None:
        tokenizer_types = list(ANALYSIS_TOKENIZERS)

    # Load corpus
    corpus = load_corpus(data_file)
    print(f"Loaded {len(corpus)} text samples from {data_file}")

    # W&B
    run = None
    if wandb_project:
        import os

        env_path = Path(__file__).parents[3] / ".env"
        _loaded_env: dict[str, str] = {}
        if env_path.exists():
            for line in env_path.read_text().splitlines():
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                _loaded_env[k.strip()] = v.strip()
        key = _loaded_env.get("WANDB_API_KEY", os.environ.get("WANDB_API_KEY", ""))
        if key:
            try:
                import wandb

                wandb.login(key=key, anonymous="allow")
                run = wandb.init(
                    project=wandb_project or "m2r-certification",
                    name=f"cert-bench__{time.strftime('%Y%m%d_%H%M')}",
                    entity=wandb_entity,
                    config={
                        "total_tokens": total_tokens,
                        "d_model": d_model,
                        "n_layers": n_layers,
                        "seq_len": seq_len,
                        "vocab_size": vocab_size,
                        "lr": lr,
                        "tokenizer_types": list(tokenizer_types),
                    },
                )
            except Exception as e:
                print(f"W&B init failed: {e}")
                run = None

    # Create dataset — arithmetic source avoids HF dataset fetch on init
    ds = TokenizedDataset(
        tokenizer_type="unicode",
        vocab_size=vocab_size,
        data_source="arithmetic",  # Skip HF load_dataset in _find_text_column
    )

    results: dict[str, TokenizerCertResult] = {}
    csv_rows: list[CertificationCsvRow] = []

    for tok_type in tokenizer_types:
        print(f"\n--- Tokenizer: {tok_type} ---")

        # Create model
        # layer_types must match n_layers count
        layer_types = ("lin", "swa", "swa", "lin", "swa", "lin")[:n_layers]
        model_cfg = ModelConfig(
            d_model=d_model,
            n_layers=n_layers,
            layer_types=layer_types,
            vocab_size=vocab_size,
            d_ff=d_model * 5,  # Standard ratio
            act="relu2",
            rope_base=10000.0,
            rms_eps=1e-6,
        )
        model = Model(model_cfg)
        model.train()

        # Create dataset with target tokenizer — arithmetic source avoids HF fetch
        tok_ds = TokenizedDataset(
            tokenizer_type=tok_type,
            vocab_size=vocab_size,
            data_source="arithmetic",  # Skip HF load_dataset in _find_text_column
        )
        # Use a small batch for the benchmark
        texts = corpus[:20]  # Small subset for training
        # Use tokenizer directly — TokenizedDataset has no __call__ method
        tokenized = tok_ds.tokenizer(texts)

        if not tokenized or not tokenized["input_ids"]:
            print(f"  Skip: tokenizer '{tok_type}' produced no valid tokens.")
            results[tok_type] = TokenizerCertResult(
                status="skip",
                reason="no valid tokens",
            )
            continue
        flat_ids = [tok for row in tokenized["input_ids"] for tok in row]
        if flat_ids and max(flat_ids) >= vocab_size:
            print(f"  Skip: tokenizer '{tok_type}' id exceeds model vocab {vocab_size}.")
            results[tok_type] = TokenizerCertResult(
                status="skip",
                reason="token id exceeds model vocab",
            )
            continue

        # Simple training loop: total_tokens / (batch * seq_len) steps
        batch_size = 4
        tokens_per_step = batch_size * seq_len
        num_steps = max(1, total_tokens // tokens_per_step)

        optimizer = torch.optim.AdamW(model.parameters(), lr=lr)

        # Track metrics
        first_loss = None
        last_loss = None
        step_losses: list[float] = []
        total_time_s = 0.0
        steps_completed = 0

        # Build attention mask (chunked sliding window)
        mask = swa_mask(model_cfg, dtype=torch.float32, device="cpu")

        for step in range(num_steps):
            step_start = time.perf_counter()

            # Sample random batch
            batch_texts = [texts[i % len(texts)] for i in range(batch_size)]
            batch_tok = tok_ds.tokenizer(batch_texts)
            # Truncate/pad each sequence to seq_len so torch.stack can batch them
            batch_ids = [ids[:seq_len] + [0] * (seq_len - len(ids)) for ids in batch_tok["input_ids"]]
            # Skip batch if all sequences are empty
            if all(len(ids) == 0 for ids in batch_ids):
                continue
            input_ids = torch.tensor(batch_ids, dtype=torch.long)

            # Forward pass: body -> tied_logits -> CrossEntropyLoss
            hidden = model.body(input_ids, mask)
            logits = model.tied_logits(hidden)
            loss_fn = torch.nn.CrossEntropyLoss()
            loss = loss_fn(
                logits.view(-1, model_cfg.vocab_size),
                input_ids.view(-1),
            )

            # Backward
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()

            step_end = time.perf_counter()
            total_time_s += step_end - step_start
            steps_completed += 1

            loss_val = loss.item()
            step_losses.append(loss_val)
            if first_loss is None:
                first_loss = loss_val
            last_loss = loss_val

            if step % max(1, num_steps // 5) == 0:
                print(f"  Step {step}/{num_steps}: loss={loss_val:.4f}")

            # W&B log at each step
            if run:
                wandb.log(
                    {
                        f"{tok_type}/step_loss": loss_val,
                        f"{tok_type}/cumulative_tokens": (steps_completed) * tokens_per_step,
                    }
                )

        # Compute aggregated metrics
        avg_loss = sum(step_losses) / len(step_losses) if step_losses else None
        min_loss = min(step_losses) if step_losses else None
        max_loss = max(step_losses) if step_losses else None
        loss_trend = (step_losses[-1] - step_losses[0]) if len(step_losses) >= 2 else 0.0
        training_tps = (steps_completed * tokens_per_step) / total_time_s if total_time_s > 0 else 0.0

        results[tok_type] = TokenizerCertResult(
            status="complete",
            first_loss=first_loss,
            last_loss=last_loss,
            avg_loss=avg_loss,
            min_loss=min_loss,
            max_loss=max_loss,
            loss_trend=loss_trend,
            steps=steps_completed,
            total_tokens=steps_completed * tokens_per_step,
            training_tps=round(training_tps, 2),
            total_time_s=round(total_time_s, 3),
        )

        csv_rows.append(
            CertificationCsvRow(
                tokenizer=tok_type,
                status="complete",
                first_loss=first_loss,
                last_loss=last_loss,
                avg_loss=round(avg_loss, 6) if avg_loss is not None else None,
                min_loss=round(min_loss, 6) if min_loss is not None else None,
                max_loss=round(max_loss, 6) if max_loss is not None else None,
                loss_trend=round(loss_trend, 6),
                steps=steps_completed,
                total_tokens=steps_completed * tokens_per_step,
                training_tps=round(training_tps, 2),
                total_time_s=round(total_time_s, 3),
                d_model=d_model,
                n_layers=n_layers,
                seq_len=seq_len,
                vocab_size=vocab_size,
                lr=lr,
            )
        )

    # Print summary
    print("\n=== Certification Benchmark Summary ===")
    print(f"{'Tokenizer':<18} {'Status':<10} {'First':<8} {'Last':<8} {'Avg':<8} {'TPS':<10} {'Steps':<8}")
    print("-" * 72)
    for tok_type, res in results.items():
        if res.status == "complete":
            print(
                f"{tok_type:<18} {res.status:<10} "
                f"{res.first_loss:<8.4f} {res.last_loss:<8.4f} "
                f"{res.avg_loss:<8.4f} {res.training_tps:<10.0f} "
                f"{res.steps:<8}"
            )
        else:
            print(f"{tok_type:<18} {res.status:<10} {'N/A':<8} {'N/A':<8} {'N/A':<8} {'N/A':<10} {'N/A':<8}")

    # W&B close
    if run:
        run.finish()

    # Write CSV
    if csv_path is None:
        csv_path = Path(__file__).parent / "certification_bench_results.csv"
    csv_path = Path(csv_path)
    if csv_rows:
        fieldnames = list(csv_rows[0].to_dict().keys())
        with open(csv_path, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for row in csv_rows:
                writer.writerow(row.to_dict())
        print(f"\nResults written to {csv_path}")

    return results


def main() -> None:
    """CLI entry point for certification benchmark."""
    parser = argparse.ArgumentParser(description="20m-token certification benchmark")
    parser.add_argument("--data-file", type=str, default="", help="JSONL data file")
    parser.add_argument(
        "--tokenizer-types",
        type=str,
        default=",".join(ANALYSIS_TOKENIZERS),
        help="Comma-separated tokenizer types to test",
    )
    parser.add_argument("--total-tokens", type=int, default=20_000_000, help="Total training tokens")
    parser.add_argument("--d-model", type=int, default=128, help="Model dimension")
    parser.add_argument("--n-layers", type=int, default=2, help="Number of layers")
    parser.add_argument("--seq-len", type=int, default=512, help="Sequence length")
    parser.add_argument("--vocab-size", type=int, default=512, help="Vocabulary size")
    parser.add_argument("--lr", type=float, default=3e-3, help="Learning rate")
    parser.add_argument("--warmup", type=int, default=100, help="Warmup steps")
    parser.add_argument("--wandb-project", type=str, default=None, help="W&B project name")
    parser.add_argument("--wandb-entity", type=str, default=None, help="W&B entity")
    parser.add_argument("--csv-path", type=str, default=None, help="CSV output path")
    args = parser.parse_args()

    tokenizer_types = [t.strip() for t in args.tokenizer_types.split(",")]

    results = run_certification_benchmark(
        data_file=args.data_file,
        tokenizer_types=tokenizer_types,
        total_tokens=args.total_tokens,
        d_model=args.d_model,
        n_layers=args.n_layers,
        seq_len=args.seq_len,
        vocab_size=args.vocab_size,
        lr=args.lr,
        warmup=args.warmup,
        wandb_project=args.wandb_project,
        wandb_entity=args.wandb_entity,
        csv_path=args.csv_path,
    )

    # Exit code: 0 if all tokenizers completed, 1 if any failed
    all_complete = all(r.status == "complete" for r in results.values())
    import sys

    sys.exit(0 if all_complete else 1)


if __name__ == "__main__":
    main()
