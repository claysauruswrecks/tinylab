
import time
import sys
sys.path.insert(0, "/Users/couchetard/openagent-workspace/private/tinylab")

from tinylab.data.dataset import TokenizedDataset

# Create dataset (same as simcot runs)
ds = TokenizedDataset(
    tokenizer_type="unicode",
    vocab_size=16384,
    seq_length=4096,
    data_source="local",
    data_file="/Users/couchetard/openagent-workspace/private/tinylab/data/nemotron-logic.jsonl",
)

# Benchmark data loading
t0 = time.time()
count = 0
for seq in ds:
    count += 1
    if count >= 10:
        break
t1 = time.time()
print(f"Loaded 10 sequences in {t1 - t0:.2f}s ({(10 * 4096) / (t1 - t0):.0f} tok/s)")

# Benchmark tokenization
t0 = time.time()
for _ in range(100):
    _ = ds._format_lc_row("test", "answer", "solution")
t1 = time.time()
print(f"100 format_lc_row calls: {(t1 - t0) / 100 * 1000:.1f}ms each")
