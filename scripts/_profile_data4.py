
import pandas as pd
import os

parquet_path = os.path.expanduser('~/.cache/huggingface/hub/datasets--littlelearner--LittleCurriculum-Chat/snapshots/16eaf620a5aa6da48ec766a37f3538df4e884293/math.parquet')
df = pd.read_parquet(parquet_path)

# Check how many rows have problem/solution/answer columns
has_ps = df['problem'].notna().sum()
print(f"Rows with problem: {has_ps}/{len(df)}")

# Check how many have messages column
has_msg = df['messages'].notna().sum()
print(f"Rows with messages: {has_msg}/{len(df)}")

# Check the first few rows
print(f"\nFirst 3 rows:")
for i in range(3):
    print(f"Row {i}: keys={list(df.iloc[i].keys())}")
    if 'problem' in df.columns:
        print(f"  problem: {str(df.iloc[i]['problem'])[:100]}...")
    if 'messages' in df.columns:
        print(f"  messages: {str(df.iloc[i]['messages'])[:100]}...")
