
import time
import torch
import sys
sys.path.insert(0, "/Users/couchetard/openagent-workspace/private/tinylab")

from tinylab.data.dataset import TokenizedDataset

# Load dataset
parquet_path = '/Users/couchetard/.cache/huggingface/hub/datasets--littlelearner--LittleCurriculum-Chat/snapshots/16eaf620a5aa6da48ec766a37f3538df4e884293/math.parquet'

dataset = TokenizedDataset(
    tokenizer_type="unicode",
    vocab_size=16384,
    seq_length=4096,
    data_source="local",
    data_file=parquet_path,
)

# Get one sequence
batch = next(iter(dataset))

# Profile 100 create_training_batch calls
t0 = time.time()
for i in range(100):
    result = dataset.create_training_batch(batch)
t1 = time.time()
print(f"100 create_training_batch calls: {(t1 - t0) / 100 * 1000:.1f}ms each")
