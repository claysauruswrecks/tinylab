"""Compute exact unicode token counts for all datasets on disk.

Runs against the HuggingFace cache and counts UTF-8 bytes (1 byte = 1
unicode token) for every dataset the tinylab pipeline can load.
"""

import json
import os
import pyarrow.parquet as pq
import sys

cache_base = os.path.expanduser("~/.cache/huggingface/hub")


# ── helpers ──────────────────────────────────────────────────────────

def find_parquet_files(base_dir):
    """Return .parquet file paths under base_dir (recursive)."""
    result = []
    if not os.path.isdir(base_dir):
        return result
    for root, _dirs, files in os.walk(base_dir):
        for f in files:
            if f.endswith(".parquet"):
                result.append(os.path.join(root, f))
    return result


def count_bytes_parquet(parquet_path, columns):
    """Count total UTF-8 bytes for specified columns in a parquet file."""
    total = 0
    try:
        table = pq.read_table(parquet_path, columns=columns)
        for col in columns:
            if col not in table.column_names:
                continue
            for i in range(table.num_rows):
                val = table[col][i].as_py()
                if val is not None:
                    total += len(str(val).encode("utf-8"))
    except Exception as e:
        print(f"  ERROR reading {parquet_path}: {e}", file=sys.stderr)
    return total


def count_bytes_parquet_all_columns(parquet_path):
    """Count UTF-8 bytes for ALL columns in a parquet file."""
    total = 0
    try:
        table = pq.read_table(parquet_path)
        for col_name in table.column_names:
            for i in range(table.num_rows):
                val = table[col_name][i].as_py()
                if val is not None:
                    total += len(str(val).encode("utf-8"))
    except Exception as e:
        print(f"  ERROR reading {parquet_path}: {e}", file=sys.stderr)
    return total


def count_bytes_jsonl_all_text(jsonl_path):
    """Count UTF-8 bytes of all text in a JSONL file (recursive)."""
    total = 0
    count = 0
    with open(jsonl_path, "r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
                total += _extract_all_strings_bytes(obj)
                count += 1
            except json.JSONDecodeError:
                pass
    return count, total


def _extract_all_strings_bytes(obj):
    """Recursively sum UTF-8 bytes of every string value in obj."""
    total = 0
    if isinstance(obj, str):
        total += len(obj.encode("utf-8"))
    elif isinstance(obj, dict):
        for v in obj.values():
            total += _extract_all_strings_bytes(v)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            total += _extract_all_strings_bytes(v)
    return total


# ── dataset processing ───────────────────────────────────────────────

results = []


def record(name, rows, total_bytes):
    """Store and print one dataset result."""
    results.append((name, rows, total_bytes))
    if total_bytes >= 1e9:
        print(f"  {name:45s}: {rows:>12,} rows, {total_bytes:>15,} bytes = {total_bytes/1e9:8.3f}B tokens")
    else:
        print(f"  {name:45s}: {rows:>12,} rows, {total_bytes:>15,} bytes = {total_bytes/1e6:8.3f}M tokens")


# 1. PRETRAIN: 5 configs from Nemotron-Pretraining-Specialized-v1.1
print("\n--- PRETRAIN DATASETS (active in optimized config) ---")
pretrain_base = os.path.join(
    cache_base, "datasets--nvidia--Nemotron-Pretraining-Specialized-v1.1", "snapshots"
)
if os.path.isdir(pretrain_base):
    snapshot = os.listdir(pretrain_base)[0]
    snapshot_dir = os.path.join(pretrain_base, snapshot)

    configs = [
        ("Nemotron-Pretraining-Formal-Logic", "nemotron-pretrain-formal-logic"),
        ("Nemotron-Pretraining-Economics", "nemotron-pretrain-economics"),
        ("Nemotron-Pretraining-Multiple-Choice", "nemotron-pretrain-multiple-choice"),
        ("Nemotron-Pretraining-Unconditional-Algorithmic", "nemotron-pretrain-unconditional-algorithmic"),
        ("Nemotron-Pretraining-Code-Concepts", "nemotron-pretrain-code-concepts"),
    ]

    for cfg_dir_name, cfg_name in configs:
        cfg_dir = os.path.join(snapshot_dir, cfg_dir_name)
        parquet_files = find_parquet_files(cfg_dir)
        total_rows = 0
        total_bytes = 0
        for pf_path in parquet_files:
            try:
                pf = pq.ParquetFile(pf_path)
                total_rows += pf.metadata.num_rows
            except Exception:
                pass
            total_bytes += count_bytes_parquet(pf_path, ["text"])
        record(cfg_name, total_rows, total_bytes)

# 2. SFT: Nemotron-SFT-Math-v4 (parquet)
print("\n--- SFT DATASETS (parquet, cached on disk) ---")
sft_base = os.path.join(
    cache_base, "datasets--nvidia--Nemotron-SFT-Math-v4", "snapshots"
)
if os.path.isdir(sft_base):
    snapshot = os.listdir(sft_base)[0]
    snapshot_dir = os.path.join(sft_base, snapshot, "data")
    parquet_files = find_parquet_files(snapshot_dir)
    total_rows = 0
    total_bytes = 0
    for pf_path in parquet_files:
        try:
            pf = pq.ParquetFile(pf_path)
            total_rows += pf.metadata.num_rows
        except Exception:
            pass
        total_bytes += count_bytes_parquet(pf_path, ["messages"])
    record("nemotron-sft-math-v4", total_rows, total_bytes)

# 3. SFT: OpenCodeReasoning (parquet, split_0)
oc_base = os.path.join(cache_base, "datasets--nvidia--OpenCodeReasoning", "snapshots")
if os.path.isdir(oc_base):
    snapshot = os.listdir(oc_base)[0]
    snapshot_dir = os.path.join(oc_base, snapshot, "split_0")
    parquet_files = find_parquet_files(snapshot_dir)
    total_rows = 0
    total_bytes = 0
    for pf_path in parquet_files:
        try:
            pf = pq.ParquetFile(pf_path)
            total_rows += pf.metadata.num_rows
        except Exception:
            pass
        total_bytes += count_bytes_parquet(pf_path, ["input"])
    record("nemotron-sft-math-v4-opencode (split_0)", total_rows, total_bytes)

# 4. SFT: Nemotron-RL-math-advanced_calculations (parquet)
adv_base = os.path.join(
    cache_base, "datasets--nvidia--Nemotron-RL-math-advanced_calculations", "snapshots"
)
if os.path.isdir(adv_base):
    snapshot = os.listdir(adv_base)[0]
    snapshot_dir = os.path.join(adv_base, snapshot, "data")
    parquet_files = find_parquet_files(snapshot_dir)
    total_rows = 0
    total_bytes = 0
    for pf_path in parquet_files:
        try:
            pf = pq.ParquetFile(pf_path)
            total_rows += pf.metadata.num_rows
        except Exception:
            pass
        total_bytes += count_bytes_parquet(pf_path, ["prompt", "ground_truth"])
    record("nemotron-rl-math-advanced-calculations", total_rows, total_bytes)

# 5. SFT: Nemotron-Math-Proofs-v2 (JSONL, 17 GB, column=messages)
proofs_base = os.path.join(cache_base, "datasets--nvidia--Nemotron-Math-Proofs-v2", "snapshots")
if os.path.isdir(proofs_base):
    snapshot = os.listdir(proofs_base)[0]
    proof_dir = os.path.join(proofs_base, snapshot, "data")
    jsonl_files = [f for f in os.listdir(proof_dir) if f.endswith(".jsonl")]
    total_rows = 0
    total_bytes = 0
    for jf in jsonl_files:
        jf_path = os.path.join(proof_dir, jf)
        rows, b = count_bytes_jsonl_all_text(jf_path)
        total_rows += rows
        total_bytes += b
    record("nemotron-math-proofs-v2 (jsonl)", total_rows, total_bytes)

# 6. SFT: Nemotron-RL-math-OpenMathReasoning (JSONL, column=question)
romr_base = os.path.join(
    cache_base, "datasets--nvidia--Nemotron-RL-math-OpenMathReasoning", "snapshots"
)
if os.path.isdir(romr_base):
    snapshot = os.listdir(romr_base)[0]
    romr_dir = os.path.join(romr_base, snapshot)
    jsonl_files = [f for f in os.listdir(romr_dir) if f.endswith(".jsonl")]
    total_rows = 0
    total_bytes = 0
    for jf in jsonl_files:
        jf_path = os.path.join(romr_dir, jf)
        rows, b = count_bytes_jsonl_all_text(jf_path)
        total_rows += rows
        total_bytes += b
    record("nemotron-rl-math-open-math-reasoning (jsonl)", total_rows, total_bytes)

# 7. SFT: Nemotron-RL-math-stack_overflow (JSONL, column=question)
so_base = os.path.join(
    cache_base, "datasets--nvidia--Nemotron-RL-math-stack_overflow", "snapshots"
)
if os.path.isdir(so_base):
    snapshot = os.listdir(so_base)[0]
    so_dir = os.path.join(so_base, snapshot)
    jsonl_files = [f for f in os.listdir(so_dir) if f.endswith(".jsonl")]
    total_rows = 0
    total_bytes = 0
    for jf in jsonl_files:
        jf_path = os.path.join(so_dir, jf)
        rows, b = count_bytes_jsonl_all_text(jf_path)
        total_rows += rows
        total_bytes += b
    record("nemotron-rl-math-stack-overflow (jsonl)", total_rows, total_bytes)

# 8. SFT: Nemotron-Math-HumanReasoning (JSONL, column=problem)
hr_base = os.path.join(
    cache_base, "datasets--nvidia--Nemotron-Math-HumanReasoning", "snapshots"
)
if os.path.isdir(hr_base):
    snapshot = os.listdir(hr_base)[0]
    hr_dir = os.path.join(hr_base, snapshot)
    jsonl_files = [f for f in os.listdir(hr_dir) if f.endswith(".jsonl")]
    total_rows = 0
    total_bytes = 0
    for jf in jsonl_files:
        jf_path = os.path.join(hr_dir, jf)
        rows, b = count_bytes_jsonl_all_text(jf_path)
        total_rows += rows
        total_bytes += b
    record("nemotron-math-human-reasoning (jsonl)", total_rows, total_bytes)

# 9. Local: LittleCurriculum-Chat (parquet, math.parquet)
lc_cache_base = os.path.join(
    cache_base, "datasets--littlelearner--LittleCurriculum-Chat", "snapshots"
)
if os.path.isdir(lc_cache_base):
    snapshot = os.listdir(lc_cache_base)[0]
    snapshot_dir = os.path.join(lc_cache_base, snapshot)
    # Count math.parquet only (the one the pipeline references)
    math_path = os.path.join(snapshot_dir, "math.parquet")
    if os.path.exists(math_path):
        pf = pq.ParquetFile(math_path)
        total_rows = pf.metadata.num_rows
        total_bytes = count_bytes_parquet(math_path, ["problem", "solution", "answer"])
        record("little_curriculum_math (math.parquet)", total_rows, total_bytes)

# 10. Local: LittleCurriculum-Chat (parquet, general_knowledge.parquet)
if os.path.isdir(lc_cache_base):
    snapshot = os.listdir(lc_cache_base)[0]
    snapshot_dir = os.path.join(lc_cache_base, snapshot)
    gk_path = os.path.join(snapshot_dir, "general_knowledge.parquet")
    if os.path.exists(gk_path):
        pf = pq.ParquetFile(gk_path)
        total_rows = pf.metadata.num_rows
        total_bytes = count_bytes_parquet_all_columns(gk_path)
        record("little_curriculum_chat (general_knowledge.parquet)", total_rows, total_bytes)

# ── summary ──────────────────────────────────────────────────────────

print("\n" + "=" * 80)
print("SUMMARY")
print("=" * 80)
grand_total = 0
for name, rows, total_bytes in results:
    grand_total += total_bytes
    if total_bytes >= 1e9:
        print(f"  {name:45s}: {total_bytes:>15,} tokens ({total_bytes/1e9:8.3f}B)")
    else:
        print(f"  {name:45s}: {total_bytes:>15,} tokens ({total_bytes/1e6:8.3f}M)")
print(f"\n  {'GRAND TOTAL':45s}: {grand_total:>15,} tokens = {grand_total/1e9:.3f}B tokens")
