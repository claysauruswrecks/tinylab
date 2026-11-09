
import time
import sys
sys.path.insert(0, "/Users/couchetard/openagent-workspace/private/tinylab")

from tinylab.data.tokenizer import make_tokenizer

tokenizer = make_tokenizer("unicode", vocab_size=16384)

# Profile 100 tokenizer calls with 8 texts of 4096 tokens each
texts = ["This is a test sentence. " * 100] * 8

t0 = time.time()
for i in range(100):
    encoded = tokenizer(
        texts,
        truncation=False,
        padding=False,
        return_tensors=None,
    )
t1 = time.time()
print(f"100 tokenizer calls: {(t1 - t0) / 100 * 1000:.1f}ms each")
