"""Retrain — fine-tune a model on filtered reasoning traces.

Loads filtered traces, tokenises them, and runs a focused training
loop with cross-entropy loss, saving checkpoints after each epoch.
"""
from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any, List, Optional

import torch
import torch.nn as nn

from .tracer import Trace
from .filter import load_filtered_traces, save_filtered_traces


def _tokenize_text(
    text: str,
    tokenizer: Any,
    vocab_size: int,
    max_len: int = 256,
) -> torch.Tensor:
    """Tokenize a text string and return a 1-D tensor of IDs.

    Works with UnicodeTokenizer which takes a batch list[str] and returns
    {"input_ids": list[list[int]]}.

    Args:
        text: Text to tokenize.
        tokenizer: A tokenizer (e.g. UnicodeTokenizer).
        vocab_size: Model vocabulary size (for clamping).
        max_len: Maximum sequence length (clamp result to this).

    Returns:
        Tensor of token IDs, shape ``[T]``.
    """
    if not text:
        return torch.tensor([], dtype=torch.long)

    # UnicodeTokenizer expects a batch list[str], not a single str
    raw = tokenizer([text])
    input_ids = raw.get("input_ids", [])
    if isinstance(input_ids, list) and input_ids and isinstance(input_ids[0], list):
        input_ids = input_ids[0]

    # Clamp to vocab size
    input_ids = [min(x, vocab_size - 1) for x in input_ids]

    # Truncate to max_len
    if len(input_ids) > max_len:
        input_ids = input_ids[:max_len]

    return torch.tensor(input_ids, dtype=torch.long)


def retrain_model(
    model: Any,
    filtered_traces: List[Trace] | str | Path,
    output_dir: str | Path,
    lr: float = 1e-5,
    epochs: int = 3,
    batch_size: int = 4,
    max_len: int = 256,
    device: str = "cpu",
    seed: int = 42,
) -> Any:
    """Fine-tune a model on filtered reasoning traces.

    Loads the filtered traces (from a list or JSONL file), tokenises
    them, and runs a focused training loop. Checkpoints are saved
    after each epoch.

    Args:
        model: A model instance (RTModel or core.Model).
        filtered_traces: Either a list of Trace objects, or a path to a
            JSONL file saved by ``filter_traces``.
        output_dir: Directory to save checkpoints.
        lr: Learning rate for AdamW.
        epochs: Number of training epochs over the filtered set.
        batch_size: Training batch size.
        max_len: Maximum sequence length for tokenisation.
        device: PyTorch device string.
        seed: Random seed.

    Returns:
        The (in-place) trained model.
    """
    torch.manual_seed(seed)

    # Load traces if needed
    if isinstance(filtered_traces, (str, Path)):
        traces = load_filtered_traces(filtered_traces)
    else:
        traces = filtered_traces

    if not traces:
        print("retrain_model: no traces to train on — returning model unchanged")
        return model

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    # Get tokenizer and vocab size from model
    tokenizer = None
    for attr_name in ("tokenizer", "_tokenizer", "tokenizer_obj"):
        tokenizer = getattr(model, attr_name, None)
        if tokenizer is not None:
            break

    if tokenizer is None:
        raise RuntimeError(
            "retrain_model requires a tokenizer on the model. "
            "Set model.tokenizer before calling retrain_model()."
        )

    vocab_size = model.c.vocab_size if hasattr(model, "c") else model.emb.shape[0]

    # Build training data
    texts = [t.output_text for t in traces]
    input_tensors = []
    for text in texts:
        tok_tensor = _tokenize_text(text, tokenizer, vocab_size, max_len)
        if len(tok_tensor) > 0:
            input_tensors.append(tok_tensor)

    if not input_tensors:
        print("retrain_model: no valid tokenised sequences — returning model unchanged")
        return model

    # Pad to same length
    max_seq = min(max(len(t) for t in input_tensors), max_len)
    padded = []
    for t in input_tensors:
        if len(t) < max_seq:
            t = torch.cat([t, torch.zeros(max_seq - len(t), dtype=torch.long)])
        padded.append(t)
    batch_data = torch.stack(padded)  # [B, T]

    # Prepare loss mask: ignore padding token (0)
    loss_mask = (batch_data != 0).float()

    model = model.to(device)
    model.train()

    optimizer = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=0.01)

    print(f"retrain_model: training on {len(traces)} traces, {epochs} epochs, batch_size={batch_size}")

    for epoch in range(epochs):
        epoch_loss = 0.0
        n_batches = 0

        # Shuffle data
        indices = torch.randperm(len(batch_data), device=device)
        batch_data = batch_data[indices]
        loss_mask = loss_mask[indices]

        # Mini-batches
        for start in range(0, len(batch_data), batch_size):
            end = min(start + batch_size, len(batch_data))
            batch = batch_data[start:end]
            mask = loss_mask[start:end]

            optimizer.zero_grad()

            # Forward pass
            # body() returns [B, T, d_model]; pool to last token for tied_logits.
            B, T = batch.shape
            attn_mask = torch.ones(B, T, dtype=torch.float32, device=device)

            hidden = model.body(batch, attn_mask)
            # Pool to last position: [B, T, d] -> [B, d]
            if hidden.dim() == 3:
                hidden = hidden[:, -1, :]  # [B, d_model]
            logits = model.tied_logits(hidden)  # [B, vocab]

            # Target: last non-padding token of each sequence
            # (for single-token prediction from body() output)
            targets = batch[:, -1]  # [B]
            # Mask out sequences that are all padding
            seq_mask = (batch.sum(dim=1) != 0).float()  # [B], 1 if valid seq

            loss = torch.nn.functional.cross_entropy(
                logits,
                targets,
                reduction="none",
            )
            # Apply mask and average
            loss = (loss * seq_mask).sum() / seq_mask.sum().clamp(min=1.0)

            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
            optimizer.step()

            epoch_loss += loss.item()
            n_batches += 1

        avg_loss = epoch_loss / max(n_batches, 1)
        print(f"  Epoch {epoch + 1}/{epochs}, loss={avg_loss:.4f}")

        # Save checkpoint after each epoch
        ckpt_path = output_dir / f"checkpoint_epoch_{epoch + 1}.pt"
        torch.save(model.state_dict(), ckpt_path)
        print(f"  Saved checkpoint to {ckpt_path}")

    model.eval()
    return model


def retrain_from_jsonl(
    model: Any,
    jsonl_path: str | Path,
    output_dir: str | Path,
    lr: float = 1e-5,
    epochs: int = 3,
    batch_size: int = 4,
    max_len: int = 256,
    device: str = "cpu",
    seed: int = 42,
) -> Any:
    """Convenience wrapper: load traces from JSONL and retrain.

    Args:
        model: Model instance.
        jsonl_path: Path to filtered-traces JSONL file.
        output_dir: Output directory for checkpoints.
        lr: Learning rate.
        epochs: Number of epochs.
        batch_size: Batch size.
        max_len: Max tokenisation length.
        device: Device string.
        seed: Random seed.

    Returns:
        The trained model.
    """
    traces = load_filtered_traces(jsonl_path)
    return retrain_model(
        model, traces, output_dir, lr, epochs, batch_size, max_len, device, seed,
    )
