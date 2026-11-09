
import time
import pandas as pd
import os

parquet_path = os.path.expanduser('~/.cache/huggingface/hub/datasets--littlelearner--LittleCurriculum-Chat/snapshots/16eaf620a5aa6da48ec766a37f3538df4e884293/math.parquet')

# Read parquet
t0 = time.time()
df = pd.read_parquet(parquet_path)
t1 = time.time()
print(f"Parquet read: {t1 - t0:.2f}s ({len(df)} rows)")

# Check column types
print(f"Columns: {list(df.columns)}")
print(f"First row: {df.iloc[0]}")
