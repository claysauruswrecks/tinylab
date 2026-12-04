"""Compute exact unicode token counts for all datasets in the pipeline."""

import os
import pyarrow.parquet as pq
import sys

cache_base = os.path.expanduser("~/.cache/huggingface/hub")

# Text columns to sum per dataset
COL_MAP = {
    "Pretraining-Specialized": ["text"],
    "SFT-Math-v4": ["messages"],
    "OpenCodeReasoning": ["input"],
    "RL-math-advanced_calculations": ["prompt", "ground_truth"],
    "LittleCurriculum-Chat": ["instruction", "response", "task_type", "messages"],
}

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

def find_parquet_files(base_dir):
    """Find all .parquet files under base_dir, excluding README.md etc."""
    result = []
    if not os.path.isdir(base_dir):
        return result
    for root, dirs, files in os.walk(base_dir):
        for f in files:
            if f.endswith(".parquet"):
                result.append(os.path.join(root, f))
    return result

def process_dataset(ds_key, snapshot_dir, columns):
    """Process one dataset, return (total_rows, total_bytes)."""
    total_rows = 0
    total_bytes = 0
    
    parquet_files = find_parquet_files(snapshot_dir)
    
    for pf_path in parquet_files:
        try:
            pf = pq.ParquetFile(pf_path)
            rows = pf.metadata.num_rows
            total_rows += rows
        except Exception as e:
            print(f"  ERROR getting metadata: {e}", file=sys.stderr)
    
    # Now count exact bytes
    for pf_path in parquet_files:
        b = count_bytes_parquet(pf_path, columns)
        total_bytes += b
    
    return total_rows, total_bytes

print("=" * 80)
print("EXACT UNICODE TOKEN COUNTS (1 byte = 1 token)")
print("=" * 80)

results = []

# 1. PRETRAIN: nvidia/Nemotron-Pretraining-Specialized-v1.1
#    5 configs: Formal-Logic, Economics, Multiple-Choice, Unconditional-Algorithmic, Code-Concepts
print("\n--- PRETRAIN DATASETS ---")
pretrain_base = os.path.join(cache_base, "datasets--nvidia--Nemotron-Pretraining-Specialized-v1.1", "snapshots")
if os.path.isdir(pretrain_base):
    snapshot = os.listdir(pretrain_base)[0]
    snapshot_dir = os.path.join(pretrain_base, snapshot)
    
    configs = [
        "Nemotron-Pretraining-Formal-Logic",
        "Nemotron-Pretraining-Economics",
        "Nemotron-Pretraining-Multiple-Choice",
        "Nemotron-Pretraining-Unconditional-Algorithmic",
        "Nemotron-Pretraining-Code-Concepts",
    ]
    
    for cfg in configs:
        cfg_dir = os.path.join(snapshot_dir, cfg)
        rows, total_bytes = process_dataset(cfg, cfg_dir, ["text"])
        tokens = total_bytes  # 1 byte = 1 token
        results.append((cfg, rows, total_bytes))
        print(f"  {cfg:45s}: {rows:>12,} rows, {total_bytes:>15,} bytes = {tokens/1e9:8.3f}B tokens")

# 2. SFT: Nemotron-SFT-Math-v4
print("\n--- SFT DATASETS ---")
sft_base = os.path.join(cache_base, "datasets--nvidia--Nemotron-SFT-Math-v4", "snapshots")
if os.path.isdir(sft_base):
    snapshot = os.listdir(sft_base)[0]
    snapshot_dir = os.path.join(sft_base, snapshot, "data")
    rows, total_bytes = process_dataset("SFT-Math-v4", snapshot_dir, ["messages"])
    tokens = total_bytes
    results.append(("Nemotron-SFT-Math-v4", rows, total_bytes))
    print(f"  {'Nemotron-SFT-Math-v4':45s}: {rows:>12,} rows, {total_bytes:>15,} bytes = {tokens/1e9:8.3f}B tokens")

# 3. SFT: OpenCodeReasoning
oc_base = os.path.join(cache_base, "datasets--nvidia--OpenCodeReasoning", "snapshots")
if os.path.isdir(oc_base):
    snapshot = os.listdir(oc_base)[0]
    snapshot_dir = os.path.join(oc_base, snapshot, "split_0")
    rows, total_bytes = process_dataset("OpenCodeReasoning", snapshot_dir, ["input"])
    tokens = total_bytes
    results.append(("OpenCodeReasoning", rows, total_bytes))
    print(f"  {'OpenCodeReasoning (split_0)':45s}: {rows:>12,} rows, {total_bytes:>15,} bytes = {tokens/1e9:8.3f}B tokens")

# 4. SFT: Nemotron-RL-math-advanced_calculations
adv_base = os.path.join(cache_base, "datasets--nvidia--Nemotron-RL-math-advanced_calculations", "snapshots")
if os.path.isdir(adv_base):
    snapshot = os.listdir(adv_base)[0]
    snapshot_dir = os.path.join(adv_base, snapshot, "data")
    rows, total_bytes = process_dataset("advanced_calculations", snapshot_dir, ["prompt", "ground_truth"])
    tokens = total_bytes
    results.append(("Nemotron-RL-math-advanced_calculations", rows, total_bytes))
    print(f"  {'Nemotron-RL-math-advanced_calculations':45s}: {rows:>12,} rows, {total_bytes:>15,} bytes = {tokens/1e6:8.3f}M tokens")

# 5. Local: LittleCurriculum-Chat (cached)
lc_cache_base = os.path.join(cache_base, "datasets--littlelearner--LittleCurriculum-Chat", "snapshots")
if os.path.isdir(lc_cache_base):
    snapshot = os.listdir(lc_cache_base)[0]
    snapshot_dir = os.path.join(lc_cache_base, snapshot)
    rows, total_bytes = process_dataset("LittleCurriculum-Chat", snapshot_dir, ["instruction", "response", "task_type", "messages"])
    tokens = total_bytes
    results.append(("LittleCurriculum-Chat", rows, total_bytes))
    print(f"  {'LittleCurriculum-Chat':45s}: {rows:>12,} rows, {total_bytes:>15,} bytes = {tokens/1e9:8.3f}B tokens")

# 6. Local: little_curriculum_math (training uses this one)
lc_local = "/Users/couchetard/openagent-workspace/private/tinylab/data/little_curriculum_math.parquet"
if os.path.exists(lc_local):
    total_rows = 0
    total_bytes = 0
    pf = pq.ParquetFile(lc_local)
    total_rows = pf.metadata.num_rows
    
    table = pq.read_table(lc_local)
    for col in table.column_names:
        for i in range(table.num_rows):
            val = table[col][i].as_py()
            if val is not None:
                total_bytes += len(str(val).encode("utf-8"))
    
    tokens = total_bytes
    results.append(("little_curriculum_math (local)", total_rows, total_bytes))
    print(f"  {'little_curriculum_math (local)':45s}: {total_rows:>12,} rows, {total_bytes:>15,} bytes = {tokens/1e9:8.3f}B tokens")

# Summary
print("\n" + "=" * 80)
print("SUMMARY")
print("=" * 80)
grand_total = 0
for name, rows, total_bytes in results:
    grand_total += total_bytes
    print(f"  {name:45s}: {total_bytes:>15,} tokens")
print(f"  {'GRAND TOTAL':45s}: {grand_total:>15,} tokens = {grand_total/1e9:.3f}B tokens")
