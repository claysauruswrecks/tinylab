#!/usr/bin/env python3
"""Sample raw datasets and show how our tokenizer processes them.

Usage:
    python scripts/sample_datasets.py

Prints:
1. Raw text from each dataset (first 3 samples)
2. How dataset.py extracts text for training
3. Token IDs after passing through our tokenizer + special tokens
4. Human-readable reconstruction with special token markers
5. Token count statistics to estimate needed seq_len
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

# Add m2r to path
sys.path.insert(0, str(Path(__file__).parent.parent / "m2r"))

from datasets import load_dataset
from data.special_tokens import SPECIAL_TOKENS, TOKEN_IDS
from data.tokenizer import UnicodeTokenizer


def build_tokenizer():
    """Build the tokenizer exactly as training does."""
    return UnicodeTokenizer(
        vocab_size=16384,
        special_tokens=SPECIAL_TOKENS,
    )


def format_for_training(problem: str, answer: str, solution: str) -> str:
    """Format a single sample as dataset.py would present it to the model.

    dataset.py _process_batch extracts the 'problem' column (via _find_text_column)
    and tokenizes it. For the LC dataset, only the problem text is used.

    This function shows a more complete format that includes the solution
    (what we'd want for training reasoning).
    """
    return (
        f"<|atom:m2rlab:v0:turn:user|>\n"
        f"{problem}\n"
        f"<|atom:m2rlab:v0:turn:assistant|>\n"
        f"<|atom:m2rlab:v0:reasoning:start|>\n"
        f"{solution}\n"
        f"<|atom:m2rlab:v0:reasoning:end|>\n"
        f"<|atom:m2rlab:v0:final:start|>\n"
        f"{answer}\n"
        f"<|atom:m2rlab:v0:final:end|>\n"
        f"<|atom:m2rlab:v0:eot|>"
    )


def tokenize_and_show(tokenizer, text, label=""):
    """Tokenize text and show raw IDs + human-readable with special token markers."""
    ids = tokenizer.encode(text)

    # Show a short preview (first 80 chars of text, first 30 token IDs)
    text_preview = (text[:80] + "...") if len(text) > 80 else text
    ids_preview = ids[:30] + (["..."] if len(ids) > 30 else [])

    print(f"  Text ({len(text)} chars): {repr(text_preview)}")
    print(f"  Token IDs ({len(ids)} tokens): {ids_preview}")
    print()


def analyze_text_lengths(ds, limit=500):
    """Analyze text lengths to estimate needed seq_len."""
    lengths = []
    for i in range(min(limit, len(ds))):
        row = ds[i]
        # What dataset.py uses: just the 'problem' column
        problem = row.get("problem", "")
        lengths.append(("problem", len(problem)))

        # Full formatted version (problem + solution + answer + special tokens)
        if "solution" in row and "answer" in row:
            formatted = format_for_training(row["problem"], row["answer"], row["solution"])
            lengths.append(("full", len(formatted)))

    return lengths


def sample_dataset(name, data_files, tokenizer, limit=3):
    """Sample a dataset and show raw text + tokenized form."""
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
            covered_p = sum(1 for l in problem_lengths if l <= 512)
            print(f"\n  Text length stats (from {len(ds['train'])} samples, sampled {len(lengths)//2}):")
            print(f"    Avg problem-only: ~{avg_p:.0f} chars (~{avg_p:.0f} tokens)")
            print(f"    Max problem-only: {max_p} chars (~{max_p} tokens)")
            print(f"    seq_len=512 covers: {covered_p}/{len(problem_lengths)} problem-only samples")
        if full_lengths:
            avg_f = sum(full_lengths) / len(full_lengths)
            max_f = max(full_lengths)
            covered_f = sum(1 for l in full_lengths if l <= 512)
            print(f"    Avg full format: ~{avg_f:.0f} chars (~{avg_f:.0f} tokens)")
            print(f"    Max full format: {max_f} chars (~{max_f} tokens)")
            print(f"    seq_len=512 covers: {covered_f}/{len(full_lengths)} full-format samples")
            print(f"    seq_len=1024 covers: {sum(1 for l in full_lengths if l <= 1024)}/{len(full_lengths)}")
            print(f"    seq_len=2048 covers: {sum(1 for l in full_lengths if l <= 2048)}/{len(full_lengths)}")
            print(f"    seq_len=4096 covers: {sum(1 for l in full_lengths if l <= 4096)}/{len(full_lengths)}")

    for i in range(min(limit, len(ds["train"]))):
        row = ds["train"][i]
        print(f"\n--- Sample {i+1} ---")
        print(f"  Keys: {list(row.keys())}")

        # Show raw columns
        for k in ("problem", "answer", "solution", "n_steps"):
            if k in row:
                v = row[k]
                if isinstance(v, str):
                    print(f"  {k} ({len(v)} chars): {repr(v[:250])}")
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
                    print(f"    [{role}] ({len(content)} chars): {content[:200]}")

        # Show how dataset.py processes it (just the problem column)
        problem = row.get("problem", "")
        if problem:
            print(f"\n  -> How dataset.py sees it (problem column only):")
            tokenize_and_show(tokenizer, problem, "problem")

        # Show full formatted version with special tokens
        if "solution" in row and "answer" in row:
            formatted = format_for_training(problem, row["answer"], row["solution"])
            ids = tokenizer.encode(formatted)
            print(f"\n  -> Full training format (problem + solution + answer + special tokens):")
            print(f"     Total chars: {len(formatted)}")
            print(f"     Token count: {len(ids)}")
            print(f"     Formatted text (full):")
            print(f"       {repr(formatted)}")
            print(f"\n     Token IDs (full, with special token labels):")
            byte_max = tokenizer.byte_max
            for i, tid in enumerate(ids):
                if tid > byte_max:
                    sm = tokenizer._build_special_map()
                    for tok, tok_id in sm.items():
                        if tok_id == tid:
                            print(f"       [{i:4d}] {tid:4d}  SPECIAL: {tok}")
                            break
                else:
                    try:
                        char = bytes([tid]).decode("utf-8", errors="replace")
                        display = repr(char)
                    except Exception:
                        display = f"<byte:{tid}>"
                    print(f"       [{i:4d}] {tid:4d}  '{display}'")
            print()


def main():
    print("Building tokenizer...")
    tokenizer = build_tokenizer()
    print(f"  vocab_size: {tokenizer.vocab_size}")
    print(f"  byte_max: {tokenizer.byte_max}")
    print(f"  reserved_offset: {tokenizer.vocab_size - len(tokenizer.special_tokens)}")
    print(f"  special_tokens ({len(SPECIAL_TOKENS)}):")
    for i, tok in enumerate(SPECIAL_TOKENS):
        print(f"    [{i}] {tok}")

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

    # Full pipeline test: show how dataset.py streams formatted data
    print(f"\n{'='*70}")
    print("FULL PIPELINE TEST (via TokenizedDataset)")
    print(f"{'='*70}")

    from data.dataset import TokenizedDataset

    if os.path.exists(lc_parquet):
        ds = TokenizedDataset(
            tokenizer_type="unicode",
            vocab_size=16384,
            seq_length=4096,
            data_source="local",
            data_file=lc_parquet,
        )

        # Get one raw row and show formatted version
        row = ds.dataset["train"][0]
        formatted = ds._format_lc_row(row["problem"], row["answer"], row["solution"])
        print(f"\nSample 1 formatted length: {len(formatted)} chars, {len(tokenizer.encode(formatted))} tokens")
        print(f"First 300 chars of formatted text:")
        print(f"  {repr(formatted[:300])}")

        byte_max = tokenizer.byte_max
        seq = next(iter(ds))
        print(f"\nStreamed sequence: {seq.shape[0]} tokens")
        print(f"First 40 token IDs (decoded):")
        for i, tid in enumerate(seq[:40]):
            if tid > byte_max:
                sm = tokenizer._build_special_map()
                for tok, tok_id in sm.items():
                    if tok_id == tid:
                        print(f"  [{i:2d}] {tid:>6d}  SPECIAL: {tok}")
                        break
            else:
                try:
                    char = bytes([tid]).decode('utf-8', errors='replace')
                    display = repr(char)
                except Exception:
                    display = f"<byte:{tid}>"
                print(f"  [{i:2d}] {tid:>6d}  '{display}'")
    else:
        print(f"  LC parquet not found at {lc_parquet}")

    print(f"\n{'='*70}")
    print("DONE")
    print(f"{'='*70}")


if __name__ == "__main__":
    main()
