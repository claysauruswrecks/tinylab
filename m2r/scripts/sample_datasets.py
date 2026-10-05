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
from pathlib import Path

# Add the m2r package root to sys.path so relative imports work
_m2r_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_m2r_root))

from datasets import load_dataset
from m2r.data.special_tokens import SPECIAL_TOKEN_NAMES, SPECIAL_TOKEN_PUA, name_to_str


def _build_pua_map():
    """Return {fourth_byte: marker} for PUA special tokens."""
    pua_to_name = {}
    for name, pua_code in SPECIAL_TOKEN_PUA.items():
        fourth_byte = pua_code - 0xF0000
        pua_to_name[fourth_byte] = f"<|atom:m2rlab:v0:{name}|>"
    return pua_to_name


def ids_to_readable(ids):
    """Decode a list of token IDs to human-readable text with special tokens visible.

    PUA 4-byte sequences (F3 B0 80 XX) are replaced with <|atom:m2rlab:v0:name|>.
    ASCII bytes (0-127) are decoded as-is.
    Multi-byte UTF-8 sequences (128-255) are collected and decoded.
    Token IDs >= 256 are emitted as [N].
    """
    pua_map = _build_pua_map()
    parts = []
    i = 0
    n = len(ids)
    while i < n:
        # Check for PUA 4-byte sequence
        if (i + 3 < n and
            ids[i] == 0xF3 and ids[i+1] == 0xB0 and
            ids[i+2] == 0x80):
            fourth_byte_val = ids[i+3] & 0x0F
            if fourth_byte_val in pua_map:
                parts.append(pua_map[fourth_byte_val])
                i += 4
                continue
        # Skip pad token (ID 0)
        if ids[i] == 0:
            i += 1
            continue
        # Collect a run of bytes and decode as UTF-8
        byte_run = []
        while i < n:
            if ids[i] == 0:
                i += 1
                continue
            if ids[i] >= 256:
                parts.append(f"[{ids[i]}]")
                i += 1
                break
            if ids[i] < 128:
                byte_run.append(ids[i])
                i += 1
            else:
                # Check if this starts a PUA sequence
                if (i + 3 < n and
                    ids[i] == 0xF3 and ids[i+1] == 0xB0 and
                    ids[i+2] == 0x80):
                    break
                byte_run.append(ids[i])
                i += 1
        if byte_run:
            try:
                text = bytes(byte_run).decode("utf-8")
                parts.append(text)
            except (UnicodeDecodeError, ValueError):
                for b in byte_run:
                    parts.append(f"[{b}]")
    return "".join(parts)


def build_tokenizer():
    """Build the tokenizer exactly as training does."""
    from m2r.data.tokenizer import UnicodeTokenizer
    return UnicodeTokenizer(vocab_size=16384)


def format_for_training(problem: str, answer: str, solution: str) -> str:
    """Format a single sample as dataset.py would present it to the model.

    Uses PUA characters for delimiters — each encodes as 4 UTF-8 bytes.
    """
    return (
        name_to_str("turn:user") + "\n"
        + f"{problem}\n"
        + name_to_str("turn:assistant") + "\n"
        + name_to_str("reasoning:start") + "\n"
        + f"{solution}\n"
        + name_to_str("reasoning:end") + "\n"
        + name_to_str("final:start") + "\n"
        + f"{answer}\n"
        + name_to_str("final:end") + "\n"
        + name_to_str("eot")
    )


def show_tokens(tokenizer, text, label=""):
    """Tokenize text and show raw IDs + human-readable breakdown (full, no truncation)."""
    ids = tokenizer.encode(text)

    # Full text preview (no truncation)
    print(f"  Text ({len(text)} chars):")
    print(f"    {repr(text)}")

    # Full token IDs (no truncation)
    print(f"  Token IDs ({len(ids)} tokens): {ids}")

    # Full human-readable reconstruction with special tokens visible
    readable = ids_to_readable(ids)
    print(f"\n  Human-readable (special tokens visible):")
    print(f"    {readable}")
    print()


def analyze_text_lengths(ds, limit=500):
    """Analyze text lengths to estimate needed seq_len."""
    lengths = []
    for i in range(min(limit, len(ds))):
        row = ds[i]
        problem = row.get("problem", "")
        lengths.append(("problem", len(problem)))

        if "solution" in row and "answer" in row:
            formatted = format_for_training(row["problem"], row["answer"], row["solution"])
            lengths.append(("full", len(formatted)))

    return lengths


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

    # Analyze text lengths
    lengths = analyze_text_lengths(ds["train"], limit=500)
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

        # Show how dataset.py processes it
        problem = row.get("problem", "")
        if problem:
            print(f"\n  -> Tokenized (problem column only):")
            show_tokens(tokenizer, problem, "problem")

        # Show full formatted version with PUA delimiters (no truncation)
        if "solution" in row and "answer" in row:
            formatted = format_for_training(problem, row["answer"], row["solution"])
            ids = tokenizer.encode(formatted)
            print(f"\n  -> Full training format (problem + solution + answer + PUA delimiters):")
            print(f"     Total chars: {len(formatted)}")
            print(f"     Token count: {len(ids)}")

            # Full human-readable reconstruction with special tokens visible
            readable = ids_to_readable(ids)
            print(f"\n     Human-readable (special tokens visible):")
            print(f"       {readable}")
            print()


def find_turn_assistant_pos(ids):
    """Find the position of the first turn:assistant PUA sequence in token IDs.

    The turn:assistant PUA is encoded as 4 bytes: [243, 176, 128, 1]
    (0xF3, 0xB0, 0x80, 0x01).

    Returns the index of the 4th byte (the position after the full PUA marker).
    """
    for i in range(len(ids) - 3):
        if (ids[i] == 243 and ids[i+1] == 176 and
            ids[i+2] == 128 and ids[i+3] == 1):
            return i + 4  # position after the PUA marker
    return None


def build_loss_mask(ids, vocab_size=16384):
    """Build a loss mask for a token sequence, matching dataset.py logic.

    For unicode tokenizer (byte-level, vocab <= 256), mask out everything
    before the first turn:assistant PUA sequence. The PUA marker itself and
    all preceding tokens are masked (loss=0). Loss starts at the first token
    after the turn:assistant marker (the first assistant token).

    For all other tokenizers, the full sequence is graded (loss_mask=1 everywhere).

    Args:
        ids: List of token IDs.
        vocab_size: Model vocabulary size.

    Returns:
        List of 0s and 1s, same length as ids.
    """
    # Clamp IDs to vocab size (matches dataset.py line 478)
    clamped_ids = [min(id, vocab_size - 1) for id in ids]
    mask = [1] * len(clamped_ids)

    # Check if this is a unicode tokenizer (byte-level, vocab <= 256)
    if vocab_size <= 256:
        assistant_pos = find_turn_assistant_pos(clamped_ids)
        if assistant_pos is not None:
            # Mask positions 0..assistant_pos-1 (the PUA marker + everything before it)
            for i in range(assistant_pos):
                mask[i] = 0

    return mask


def show_training_batch(seq_ids, seq_length, vocab_size=16384):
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
    mask = build_loss_mask(clamped_ids, vocab_size)

    # Find assistant position for annotation
    assistant_pos = find_turn_assistant_pos(clamped_ids)

    # Human-readable with mask overlay
    readable = ids_to_readable(clamped_ids)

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
        readable_marker = f"<|atom:m2rlab:v0:{name}|>"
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
            readable = ids_to_readable(ids)

            print(f"\n  Pipeline Sample {i+1}:")
            print(f"    Formatted length: {len(formatted)} chars, {len(ids)} tokens")
            print(f"    Human-readable:")
            print(f"      {readable}")

        # Step 2: Show streamed sequences with full training batch
        print(f"\n--- Step 2: Streamed sequences → Training batch ---")
        dl_iter = iter(ds)
        for i in range(3):
            seq = next(dl_iter)
            seq_ids = seq.tolist()

            print(f"\n  Streamed sequence {i+1}: {seq.shape[0]} tokens")
            show_training_batch(seq_ids, seq.shape[0])

    else:
        print(f"  LC parquet not found at {lc_parquet}")

    print(f"\n{'='*70}")
    print("DONE")
    print(f"{'='*70}")


if __name__ == "__main__":
    main()
