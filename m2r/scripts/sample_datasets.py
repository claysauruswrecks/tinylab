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

# Add the m2r package root's parent to sys.path so `import m2r` works
_m2r_root = Path(__file__).resolve().parent.parent  # m2r/
_m2r_parent = _m2r_root.parent  # littlemachines/
sys.path.insert(0, str(_m2r_parent))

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
            formatted = name_to_str("turn:user") + "\n" + problem + "\n" + name_to_str("turn:assistant") + "\n" + name_to_str("reasoning:start") + "\n" + row["solution"] + "\n" + name_to_str("reasoning:end") + "\n" + name_to_str("final:start") + "\n" + row["answer"] + "\n" + name_to_str("final:end") + "\n" + name_to_str("eot")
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
            formatted = name_to_str("turn:user") + "\n" + problem + "\n" + name_to_str("turn:assistant") + "\n" + name_to_str("reasoning:start") + "\n" + row["solution"] + "\n" + name_to_str("reasoning:end") + "\n" + name_to_str("final:start") + "\n" + row["answer"] + "\n" + name_to_str("final:end") + "\n" + name_to_str("eot")
            ids = tokenizer.encode(formatted)
            print(f"\n  -> Full training format (problem + solution + answer + PUA delimiters):")
            print(f"     Total chars: {len(formatted)}")
            print(f"     Token count: {len(ids)}")

            # Full human-readable using codebase function
            readable = ids_to_text_unicode(torch.tensor(ids, dtype=torch.long))
            print(f"\n     Human-readable (special tokens visible):")
            print(f"       {readable}")
            print()


def find_turn_assistant_pos(ids):
    """Find the position of the first turn:assistant PUA sequence in token IDs.

    The turn:assistant PUA is encoded as 4 bytes: [243, 176, 128, 129]
    (0xF3, 0xB0, 0x80, 0x81).

    Returns the index of the 4th byte (the position after the full PUA marker).
    """
    for i in range(len(ids) - 3):
        if (ids[i] == 243 and ids[i+1] == 176 and
            ids[i+2] == 128 and ids[i+3] == 129):
            return i + 4  # position after the PUA marker
    return None


def build_loss_mask(ids, vocab_size=16384):
    """Build a loss mask for a token sequence, matching dataset.py logic.

    For unicode tokenizer (byte-level, vocab > 256), mask out everything
    before the first turn:assistant PUA sequence. The PUA marker itself,
    the following newline, and the reasoning:start marker (if present)
    are all masked. Loss starts at the first assistant content token.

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

    # Check if this is a unicode tokenizer (byte-level, vocab > 256)
    if vocab_size > 256:
        for i in range(len(clamped_ids) - 3):
            if (clamped_ids[i] == 243 and clamped_ids[i+1] == 176 and
                    clamped_ids[i+2] == 128 and clamped_ids[i+3] == 129):
                # Found turn:assistant PUA at position i..i+3
                # Mask the marker and any following newline + reasoning:start marker
                # + the newline after reasoning:start (structural delimiters)
                mask_end = i + 4  # past turn:assistant
                j = mask_end
                while j < len(clamped_ids):
                    if clamped_ids[j] == ord('\n'):
                        j += 1  # skip the newline
                        # Check for reasoning:start PUA marker (243 176 128 130)
                        if (j + 3 < len(clamped_ids) and
                                clamped_ids[j] == 243 and clamped_ids[j+1] == 176 and
                                clamped_ids[j+2] == 128 and clamped_ids[j+3] == 130):
                            j += 4  # skip reasoning:start marker
                            # Also skip the newline after reasoning:start
                            if j < len(clamped_ids) and clamped_ids[j] == ord('\n'):
                                j += 1
                        break
                    else:
                        break
                for k in range(j):
                    mask[k] = 0
                break

    return mask


def show_training_batch(seq_ids, seq_length, vocab_size=16384):
    """Show the full training batch structure, matching dataset.py.create_training_batch.

    Displays:
    - Raw token sequence (clamped to vocab_size)
    - Loss mask (0 = ungraded, 1 = graded)
    - Per-token human-readable with mask overlay
    - How the batch wraps into {input_ids, labels, loss_mask}
    """
    # Clamp IDs to vocab size
    clamped_ids = [min(id, vocab_size - 1) for id in seq_ids]

    # Build loss mask
    mask = build_loss_mask(clamped_ids, vocab_size)

    # Find assistant position for annotation
    assistant_pos = find_turn_assistant_pos(clamped_ids)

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

    # Per-token display: decode each token individually and show mask overlay
    print(f"\n    Token-by-token with mask overlay:")
    print(f"    (mask=0 shown dim [ESC[90m], mask=1 shown normal)")
    print(f"    First 200 tokens (of {len(clamped_ids)}):")

    import sys
    line = "    "
    i = 0
    n = min(200, len(clamped_ids))
    while i < n:
        token_id = clamped_ids[i]
        m = mask[i]

        # Check for PUA 4-byte sequence before processing
        if (i + 3 < n and
            token_id == 0xF3 and clamped_ids[i+1] == 0xB0 and
            clamped_ids[i+2] == 0x80):
            # PUA sequence — decode it
            fourth_byte = clamped_ids[i+3] & 0x0F
            from m2r.data.special_tokens import SPECIAL_TOKEN_PUA
            pua_name = None
            for name, pua_code in SPECIAL_TOKEN_PUA.items():
                if (pua_code - 0xF0000) & 0x0F == fourth_byte:
                    pua_name = name
                    break

            if pua_name:
                marker = f"<|atom:m2rlab:v0:{pua_name}|>"
                # Check if the whole PUA sequence is masked
                pua_all_masked = all(mask[i+j] == 0 for j in range(4) if i+j < len(mask))
                if pua_all_masked:
                    line += f"[\u001b[90m{marker}\u001b[0m]"
                else:
                    line += marker
                i += 4
            else:
                # Unknown PUA — show as raw bytes
                if m == 0:
                    line += f"[\u001b[90m\\xf3\\xb0\\x80\\x{fourth_byte:02x}\u001b[0m]"
                else:
                    line += f"\\xf3\\xb0\\x80\\x{fourth_byte:02x}"
                i += 4
            continue

        # Decode this single token
        if token_id == 0:
            # Pad token — skip
            if m == 0:
                line += "[\u001b[90m  \u001b[0m]"
            else:
                line += "[  ]"
        elif token_id >= 256:
            # Special token ID (shouldn't happen with vocab_size=16384)
            if m == 0:
                line += f"[\u001b[90m[{token_id}]\u001b[0m]"
            else:
                line += f"[{token_id}]"
        else:
            # Byte token: decode as single character
            ch = chr(token_id) if 32 <= token_id <= 126 else f"\\x{token_id:02x}"
            if m == 0:
                line += f"[\u001b[90m{ch}\u001b[0m]"
            else:
                line += ch

        i += 1

        # Wrap lines every 80 display columns
        if len(line) > 120:
            print(line)
            line = "    "
    if line.strip():
        print(line)

    print(f"\n    ... ({len(clamped_ids) - 200} more tokens)")

    # Show mask as a compact visual
    print(f"\n    Mask (0=ungraded, 1=graded):")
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

    # ------------------------------------------------------------------
    # UBE (Unicode Byte Encoder) mechanics
    # ------------------------------------------------------------------
    print(f"\n{'='*70}")
    print("TOKENIZER MECHANICS: UBE (Unicode Byte Encoder)")
    print(f"{'='*70}")
    print(f"""
  The Unicode tokenizer uses byte-level encoding (UBE) to map text to
  token IDs in a vocabulary of 16384 entries:

  1. ASCII characters (U+0020 to U+007E, codes 32-126):
     Each character maps to its byte value as a single token ID.
     Example: 'A' → 65, ' ' → 32, '?' → 63

  2. Multi-byte UTF-8 characters (non-ASCII):
     Each byte of the UTF-8 encoding maps to a separate token ID.
     Example: 'ñ' (U+00F1) → UTF-8 [0xC3, 0xB1] → token IDs [195, 177]

  3. Special tokens (PUA codes U+F0000+):
     Each special token is encoded as a 4-byte UTF-8 sequence:
       F3 B0 80 (0x80+index)  where index = pua_code - 0xF0000
     Example: turn:assistant (index 1) → [243, 176, 128, 129]

  4. Padding:
     Token ID 0 is used as the pad token. It is silently skipped during
     text reconstruction (ids_to_text_unicode).

  5. Vocab size:
     vocab_size=16384 is the total vocabulary. The tokenizer uses token
     IDs in the range [0, 255] for byte values (all possible byte values)
     and reserves the PUA space (U+F0000+) for special tokens. The
     tokenizer's internal table maps byte values 0-255 directly to token
     IDs 0-255, and special tokens map to their PUA code point.

  During training, the loss mask uses the byte-level token IDs to find
  the first turn:assistant PUA sequence ([243, 176, 128, 129]) and masks
  all tokens before it (including the 4-byte PUA marker itself).
""")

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

        # Step 2: Show streamed sequences with full training batch
        print(f"\n--- Step 2: Streamed sequences → Training batch ---")
        print(f"  (The sliding window produces overlapping sequences of {ds.seq_length} tokens.")
        print(f"   Tokens carry over between sequences. Each sequence may span multiple")
        print(f"   LC records or be split across records.)")
        dl_iter = iter(ds)
        for i in range(3):
            seq = next(dl_iter)
            seq_ids = seq.tolist()

            if i == 0:
                # First sequence: show full details
                print(f"\n  Streamed sequence {i+1}: {seq.shape[0]} tokens (FULL DETAILS)")
                show_training_batch(seq_ids, seq.shape[0])
            else:
                # Remaining sequences: summary only
                masked = build_loss_mask(seq_ids).count(0)
                graded = build_loss_mask(seq_ids).count(1)
                has_turn_assistant = find_turn_assistant_pos(seq_ids) is not None
                print(f"\n  Streamed sequence {i+1}: {seq.shape[0]} tokens")
                print(f"    Masked: {masked} | Graded: {graded}")
                print(f"    turn:assistant found: {has_turn_assistant}")
                if not has_turn_assistant:
                    print(f"    NOTE: No turn:assistant in this window — full sequence is graded.")
                    print(f"    This is normal: the sliding window may capture content between")
                    print(f"    LC records where no prompt/response split exists.")
                else:
                    # Show the first 80 tokens as a compact reference
                    readable = ids_to_text_unicode(torch.tensor(seq_ids[:80], dtype=torch.long))
                    has_turn = find_turn_assistant_pos(seq_ids) is not None
                    if not has_turn:
                        print(f"    First 80 tokens: (no turn:assistant — window spans LC record boundary)")
                        print(f"    Content: {readable[:200]}")
                    else:
                        print(f"    First 80 tokens: {readable[:200]}")
                        print(f"    (Note: this is a sliding window — content may start mid-sentence)")

    else:
        print(f"  LC parquet not found at {lc_parquet}")

    # ------------------------------------------------------------------
    # AMX BPE tokenizer pipeline test
    # ------------------------------------------------------------------
    print(f"\n{'='*70}")
    print("AMX BPE TOKENIZER PIPELINE TEST")
    print(f"{'='*70}")

    from tokenizers import Tokenizer as HfTokenizer
    from m2r.train import ids_to_text_amx

    amx_path = _m2r_root / "data" / "tokenizer" / "amx-v1-16k-bpe.json"
    if amx_path.exists():
        amx_tok = HfTokenizer.from_file(str(amx_path))
        print(f"  AMX BPE tokenizer loaded: {amx_path}")
        print(f"  Vocab size: {amx_tok.get_vocab_size()}")
        print(f"  Decoder: {amx_tok.decoder}")

        # Test encode/decode round trip on sample text
        test_texts = ["22 220 162", "Hello world", "1/3 × 3/4"]
        print(f"\n  Encode/decode round-trip:")
        for txt in test_texts:
            enc = amx_tok.encode(txt)
            dec = amx_tok.decode(enc.ids)
            match = "✓" if txt == dec else "✗"
            print(f"    {match} '{txt}' → {enc.ids} → '{dec}'")

        # Test with arithmetic dataset via TokenizedDataset
        print(f"\n  Arithmetic dataset (amx_bpe):")
        bpe_ds = TokenizedDataset(
            tokenizer_type="amx_bpe",
            vocab_size=131072,
            seq_length=64,
            data_source="arithmetic",
            seed=42,
            num_samples=16,
            window=512,
        )
        for i, seq in enumerate(bpe_ds):
            if i >= 3:
                break
            batch = bpe_ds.create_training_batch(seq)
            inp = batch["input_ids"][0][:64]
            decoded = ids_to_text_amx(inp, amx_tok)
            loss_mask = batch["loss_mask"][0][:64]
            masked_count = (loss_mask == 0).sum().item()
            graded_count = (loss_mask == 1).sum().item()
            print(f"\n    Sample {i+1}:")
            print(f"      Token IDs (first 20): {inp[:20].tolist()}")
            print(f"      Decoded text (first 200): {decoded[:200]}")
            print(f"      Loss mask: {masked_count} masked, {graded_count} graded")
            print(f"      NOTE: BPE tokenizers have no PUA markers, so the full")
            print(f"      sequence is graded (loss_mask=1 everywhere).")
    else:
        print(f"  AMX tokenizer not found at {amx_path}")

    print(f"\n{'='*70}")
    print("DONE")
    print(f"{'='*70}")


if __name__ == "__main__":
    main()
