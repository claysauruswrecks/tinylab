
import time
import torch
import sys
sys.path.insert(0, "/Users/couchetard/openagent-workspace/private/tinylab")

from tinylab.config import ModelConfig
from tinylab.model.simcot_model import SimCoTModel
from tinylab.train.loop import _pad_to_fit

# Config: d_model=128, n_layers=3, window=64
cfg = ModelConfig(
    d_model=128, n_layers=3, window=64,
    vocab_size=16384, d_ff=512,
    nope_layers=0, layer_types=("swa",),
    q_heads=4, kv_heads=2, d_head=32,
    sequence_length=4096,
)
model = SimCoTModel(cfg)

# Profile _pad_to_fit
t0 = time.time()
for _ in range(100):
    idx = torch.randint(0, 16384, (1, 4096))
    labels = torch.randint(0, 16384, (1, 4096))
    loss_mask = torch.ones(1, 4096)
    idx, T = _pad_to_fit(idx, model)
    labels, T = _pad_to_fit(labels, model)
    loss_mask, T = _pad_to_fit(loss_mask, model)
t1 = time.time()
print(f"100 _pad_to_fit calls: {(t1 - t0) / 100 * 1000:.1f}ms each")
