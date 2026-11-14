#!/usr/bin/env python3
"""Sample raw datasets and show how our tokenizer processes them.

Usage:
    python scripts/sample_datasets.py

Prints:
1. Raw text from each dataset (first 3 samples)
2. How dataset.py extracts text for training
3. Token IDs after passing through our tokenizer (UTF-8 byte encoding)
4. Human-readable reconstruction of token IDs (with special tokens visible)
5. Token count statistics to estimate needed seq_len
6. Full pipeline: formatted → tokenized → loss_mask → training batch
"""

from __future__ import annotations

import os
import sys
import torch
from pathlib import Path

# Add the m2r package root to sys.path so relative imports work
_m2r_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_m2r_root))

from datasets import load_dataset
from m2r.data.special_tokens import SPECIAL_TOKEN_NAMES, SPECIAL_TOKEN_PUA, name_to_str

# Import core logic from codebase — no duplication
# ids_to_text_unicode is the single source of truth for PUA→marker decoding
from m2r.train import ids_to_text_unicode  # noqa: E402


def build_tokenizer():
    """Build the tokenizer exactly as training does."""
    from m2r.data.tokenizer import UnicodeTokenizer
    return UnicodeTokenizer(vocab_size=16384)


def sample_dataset(name, data_files, tokenizer, limit=3):
    """Sample a dataset and show raw text + tokenized form (all samples, no truncation)."""
    print(f"\n{'='*70}")
    print(f"DATASET: {name}")
    print(f"{'='*70}")

    try:
        ds = load_dataset("parquet", data_files=data_files)
    except Exception as e:
        print(f"  ERROR loading dataset: {e}")
        return

    print(f"  Total samples: {len(ds['train'])}")
    print(f"  Columns: {ds['train'].column_names}")

    # Analyze text lengths (inline — uses codebase _format_lc_row)
    lengths = []
    for i in range(min(500, len(ds["train"]))):
        row = ds["train"][i]
        problem = row.get("problem", "")
        lengths.append(("problem", len(problem)))

        if "solution" in row and "answer" in row:
            formatted = name_to_str("<|atom:tinylab:v0:turn:user:start|>") + "\n" + problem + "\n" + name_to_str("<|atom:tinylab:v0:turn:user:end|>") + "\n" + name_to_str("<|atom:tinylab:v0:turn:assistant:start|>") + "\n" + name_to_str("<|atom:tinylab:v0:turn:assistant:reasoning:start|>") + "\n" + row["solution"] + "\n" + name_to_str("<|atom:tinylab:v0:turn:assistant:reasoning:end|>") + "\n" + name_to_str("<|atom:tinylab:v0:turn:assistant:answer:start|>") + "\n" + row["answer"] + "\n" + name_to_str("<|atom:tinylab:v0:turn:assistant:answer:end|>") + "\n" + name_to_str("<|atom:tinylab:v0:turn:assistant:end|>")
            lengths.append(("full", len(formatted)))

    if lengths:
        problem_lengths = [l for t, l in lengths if t == "problem"]
        full_lengths = [l for t, l in lengths if t == "full"]
        if problem_lengths:
            avg_p = sum(problem_lengths) / len(problem_lengths)
            max_p = max(problem_lengths)
            covered_p = sum(1 for l in problem_lengths if l <= 16384)
            print(f"\n  Text length stats (from {len(ds['train'])} samples, sampled {len(lengths)//2}):")
            print(f"    Avg problem-only: ~{avg_p:.0f} chars (~{avg_p:.0f} tokens)")
            print(f"    Max problem-only: {max_p} chars (~{max_p} tokens)")
            print(f"    seq_len=16384 covers: {covered_p}/{len(problem_lengths)} problem-only samples")
        if full_lengths:
            avg_f = sum(full_lengths) / len(full_lengths)
            max_f = max(full_lengths)
            covered_f = sum(1 for l in full_lengths if l <= 16384)
            print(f"    Avg full format: ~{avg_f:.0f} chars (~{avg_f:.0f} tokens)")
            print(f"    Max full format: {max_f} chars (~{max_f} tokens)")
            print(f"    seq_len=16384 covers: {covered_f}/{len(full_lengths)} full-format samples")

    for i in range(min(limit, len(ds["train"]))):
        row = ds["train"][i]
        print(f"\n--- Sample {i+1} ---")
        print(f"  Keys: {list(row.keys())}")

        # Show raw columns (full content, no truncation for short fields)
        for k in ("problem", "answer", "solution", "n_steps"):
            if k in row:
                v = row[k]
                if isinstance(v, str):
                    print(f"  {k} ({len(v)} chars):")
                    print(f"    {repr(v)}")
                else:
                    print(f"  {k}: {v}")

        # Show messages column
        if "messages" in row:
            messages = row["messages"]
            print(f"  messages: list of {len(messages)} items")
            for msg in messages[:3]:
                role = msg.get("role", "?")
                content = msg.get("content", "")
                if isinstance(content, str):
                    print(f"    [{role}] ({len(content)} chars):")
                    print(f"      {repr(content)}")

        # Show how dataset.py processes it (inline — no duplicate show_tokens)
        problem = row.get("problem", "")
        if problem:
            print(f"\n  -> Tokenized (problem column only):")
            ids = tokenizer.encode(problem)
            print(f"    Text ({len(problem)} chars):")
            print(f"      {repr(problem)}")
            print(f"    Token IDs ({len(ids)} tokens): {ids}")
            readable = ids_to_text_unicode(torch.tensor(ids, dtype=torch.long))
            print(f"\n    Human-readable (special tokens visible):")
            print(f"      {readable}")
            print()

        # Show full formatted version with PUA delimiters (no truncation)
        if "solution" in row and "answer" in row:
            # Inline format_for_training — matches dataset.py._format_lc_row
            formatted = name_to_str("<|atom:tinylab:v0:turn:user:start|>") + "\n" + problem + "\n" + name_to_str("<|atom:tinylab:v0:turn:user:end|>") + "\n" + name_to_str("<|atom:tinylab:v0:turn:assistant:start|>") + "\n" + name_to_str("<|atom:tinylab:v0:turn:assistant:reasoning:start|>") + "\n" + row["solution"] + "\n" + name_to_str("<|atom:tinylab:v0:turn:assistant:reasoning:end|>") + "\n" + name_to_str("<|atom:tinylab:v0:turn:assistant:answer:start|>") + "\n" + row["answer"] + "\n" + name_to_str("<|atom:tinylab:v0:turn:assistant:answer:end|>") + "\n" + name_to_str("<|atom:tinylab:v0:turn:assistant:end|>")
            ids = tokenizer.encode(formatted)
            print(f"\n  -> Full training format (problem + solution + answer + PUA delimiters):")
            print(f"     Total chars: {len(formatted)}")
            print(f"     Token count: {len(ids)}")

            # Full human-readable using codebase function
            readable = ids_to_text_unicode(torch.tensor(ids, dtype=torch.long))
            print(f"\n     Human-readable (special tokens visible):")
            print(f"       {readable}")
            print()


def find_turn_assistant_pos(ids, tokenizer_type="unicode"):
    """Find the position of the first turn:assistant marker in token IDs.

    For unicode tokenizer: searches for the 4-byte PUA sequence [243, 176, 128, 129]
    (0xF3, 0xB0, 0x80, 0x81) that encodes <|atom:tinylab:v0:assistant|>.

    For amx_bpe tokenizer: decodes a window of token IDs using the AMX BPE
    tokenizer and searches for the text marker <|atom:tinylab:v0:assistant|>.
    Returns an approximate token position.

    Returns the index after the PUA marker (unicode) or approximate position (amx_bpe).
    """
    if tokenizer_type == "amx_bpe":
        try:
            from transformers import AutoTokenizer
            amx_tok = AutoTokenizer.from_pretrained("tinylab/amx-v1-16k-bpe")
            window = 512
            mid = len(ids) // 2
            start = max(0, mid - window // 2)
            end = min(len(ids), mid + window // 2)
            window_ids = ids[start:end]
            window_text = amx_tok.decode(window_ids)
            marker = "<|atom:tinylab:v0:assistant|>"
            marker_pos = window_text.find(marker)
            if marker_pos >= 0:
                marker_text_before = window_text[:marker_pos]
                approx_pos = start + len(marker_text_before)
                return approx_pos
        except Exception:
            pass
        return None

    # unicode tokenizer: byte-pattern search
    for i in range(len(ids) - 3):
        if (ids[i] == 243 and ids[i+1] == 176 and
            ids[i+2] == 128 and ids[i+3] == 129):
            return i + 4  # position after the PUA marker
    return None


def build_loss_mask(ids, vocab_size=16384, tokenizer_type="unicode"):
    """Build a loss mask for a token sequence, matching dataset.py logic.

    For unicode tokenizer (byte-level, vocab > 26), mask out everything
    before the first turn:assistant PUA sequence. The PUA marker itself and
    all preceding tokens are masked (loss=0). Loss starts at the first token
    after the turn:assistant marker (the first assistant token).

    For amx_bpe tokenizer, uses text-based detection to find the assistant
    marker. For all other tokenizers, the full sequence is graded
    (loss_mask=1 everywhere).

    Args:
        ids: List of token IDs.
        vocab_size: Model vocabulary size.
        tokenizer_type: One of "unicode" or "amx_bpe".

    Returns:
        List of 0s and 1s, same length as ids.
    """
    # Clamp IDs to vocab size (matches dataset.py line 478)
    clamped_ids = [min(id, vocab_size - 1) for id in ids]
    mask = [1] * len(clamped_ids)

    # Check if this is a unicode tokenizer (byte-level, vocab > 256)
    if vocab_size > 256:
        assistant_pos = find_turn_assistant_pos(clamped_ids, tokenizer_type)
        if assistant_pos is not None:
            # Mask positions 0..assistant_pos-1 (the PUA marker + everything before it)
            for i in range(assistant_pos):
                mask[i] = 0

    return mask


def show_training_batch(seq_ids, seq_length, vocab_size=16384, tokenizer_type="unicode"):
    """Show the full training batch structure, matching dataset.py.create_training_batch.

    Displays:
    - Raw token sequence (clamped to vocab_size)
    - Loss mask (0 = ungraded, 1 = graded)
    - Human-readable with mask overlay
    - How the batch wraps into {input_ids, labels, loss_mask}
    """
    # Clamp IDs to vocab size
    clamped_ids = [min(id, vocab_size - 1) for id in seq_ids]

    # Build loss mask
    mask = build_loss_mask(clamped_ids, vocab_size, tokenizer_type)

    # Find assistant position for annotation
    assistant_pos = find_turn_assistant_pos(clamped_ids, tokenizer_type)

    # Human-readable with mask overlay (using codebase function)
    readable = ids_to_text_unicode(torch.tensor(clamped_ids, dtype=torch.long))

    # Count masked vs graded tokens
    masked_count = mask.count(0)
    graded_count = mask.count(1)

    print(f"\n  Training Batch:")
    print(f"    seq_length: {seq_length}")
    print(f"    vocab_size: {vocab_size}")
    print(f"    Raw token count: {len(seq_ids)}")
    print(f"    Clamped token count: {len(clamped_ids)}")
    print(f"    Masked tokens (before turn:assistant): {masked_count}")
    print(f"    Graded tokens (loss computed): {graded_count}")

    if assistant_pos is not None:
        print(f"    turn:assistant found at position: {assistant_pos}")
        print(f"    Loss starts at position: {assistant_pos} (first assistant token)")
    else:
        print(f"    turn:assistant NOT found — full sequence graded")

    # Show human-readable with mask annotations
    print(f"\n    Human-readable with mask overlay:")
    for i, (char, m) in enumerate(zip(readable, mask)):
        if m == 0:
            sys.stdout.write(f"[\u001b[90m{char}\u001b[0m]")  # dim = masked
        else:
            sys.stdout.write(char)
    print()  # newline after the readable text

    # Show mask as a compact visual
    print(f"\n    Mask (0=ungraded, 1=graded):")
    # Show first 100 tokens of mask, then summary
    mask_preview = mask[:100]
    mask_str = "".join("0" if m == 0 else "1" for m in mask_preview)
    if len(mask) > 100:
        mask_str += f" ... ({len(mask) - 100} more)"
    print(f"      {mask_str}")

    # Show the batch structure
    print(f"\n    Batch structure (matches dataset.py.create_training_batch):")
    print(f"      {{")
    print(f"        'input_ids':  [{clamped_ids[:30]}{'...' if len(clamped_ids) > 30 else ''}]  # [{len(clamped_ids)} tokens]")
    print(f"        'labels':     [{clamped_ids[:30]}{'...' if len(clamped_ids) > 30 else ''}]  # same as input_ids")
    print(f"        'loss_mask':  [{mask[:30]}{'...' if len(mask) > 30 else ''}]  # [{masked_count} masked, {graded_count} graded]")
    print(f"      }}")
    print(f"\n    Note: Position i scores token i+1 (shifted target).")
    print(f"    Loss is computed only on graded positions (loss_mask=1).")


def main():
    print("Building tokenizer...")
    tokenizer = build_tokenizer()
    print(f"  vocab_size: {tokenizer.vocab_size}")
    print(f"  byte_max: {tokenizer.byte_max}")
    print(f"  PUA special tokens ({len(SPECIAL_TOKEN_NAMES)}):")
    for name, pua in SPECIAL_TOKEN_PUA.items():
        utf8_bytes = chr(pua).encode("utf-8")
        hex_str = " ".join(f"{b:02X}" for b in utf8_bytes)
        readable_marker = f"<|atom:tinylab:v0:{name}|>"
        print(f"    {name:20s} → U+{pua:05X} ({hex_str}) → {readable_marker}")

    # Load LC math from local parquet (no HF streaming)
    hf_cache = os.path.expanduser("~/.cache/huggingface/hub")
    lc_snapshot = os.path.join(
        hf_cache,
        "datasets--littlelearner--LittleCurriculum-Chat",
        "snapshots",
        "16eaf620a5aa6da48ec766a37f3538df4e884293",
    )
    lc_parquet = os.path.join(lc_snapshot, "math.parquet")

    if not os.path.exists(lc_parquet):
        print(f"ERROR: LC parquet not found at {lc_parquet}")
        print("Run: hf download --repo-type dataset --include 'math.parquet' --local-dir <dir> littlelearner/LittleCurriculum-Chat")
        return

    datasets = [
        ("LittleCurriculum-Chat (math)", {"train": lc_parquet}),
    ]

    for name, data_files in datasets:
        sample_dataset(name, data_files, tokenizer)

    # Full pipeline test: show how dataset.py streams formatted data (all 3 samples)
    print(f"\n{'='*70}")
    print("FULL PIPELINE TEST (via TokenizedDataset)")
    print(f"{'='*70}")

    from m2r.data.dataset import TokenizedDataset

    if os.path.exists(lc_parquet):
        # Use the same seq_length as training default (16384)
        ds = TokenizedDataset(
            tokenizer_type="unicode",
            vocab_size=16384,
            seq_length=16384,
            data_source="local",
            data_file=lc_parquet,
        )

        # Step 1: Show formatted text for first 3 samples
        print(f"\n--- Step 1: Formatted text (problem + solution + answer + PUA delimiters) ---")
        for i in range(3):
            row = ds.dataset["train"][i]
            formatted = ds._format_lc_row(row["problem"], row["answer"], row["solution"])
            ids = tokenizer.encode(formatted)
            readable = ids_to_text_unicode(torch.tensor(ids, dtype=torch.long))

            print(f"\n  Pipeline Sample {i+1}:")
            print(f"    Formatted length: {len(formatted)} chars, {len(ids)} tokens")
            print(f"    Human-readable:")
            print(f"      {readable}")

        # Step 1b: Show messages-based formatting (multi-turn with reasoning)
        print(f"\n--- Step 1b: Messages-based formatting (multi-turn, reasoning_content) ---")
        for i in range(3):
            row = ds.dataset["train"][i]
            if "messages" in row:
                messages = row["messages"]
                formatted = ds._format_messages(messages)
                ids = tokenizer.encode(formatted)
                readable = ids_to_text_unicode(torch.tensor(ids, dtype=torch.long))

                print(f"\n  Messages Sample {i+1}:")
                print(f"    Messages count: {len(messages)}")
                print(f"    Formatted length: {len(formatted)} chars, {len(ids)} tokens")
                print(f"    Human-readable:")
                print(f"      {readable}")
            else:
                print(f"\n  Messages Sample {i+1}: no 'messages' column")

        # Step 2: Show streamed sequences with full training batch
        print(f"\n--- Step 2: Streamed sequences → Training batch ---")
        dl_iter = iter(ds)
        for i in range(3):
            seq = next(dl_iter)
            seq_ids = seq.tolist()

            print(f"\n  Streamed sequence {i+1}: {seq.shape[0]} tokens")
            show_training_batch(seq_ids, seq.shape[0], tokenizer_type="unicode")

    else:
        print(f"  LC parquet not found at {lc_parquet}")

    print(f"\n{'='*70}")
    print("DONE")
    print(f"{'='*70}")


if __name__ == "__main__":
    main()
