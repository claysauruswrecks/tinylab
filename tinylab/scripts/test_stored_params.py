import os

os.environ["TORCH_COMPILE_DISABLE"] = "1"
from tinylab.config import ModelConfig
from tinylab.model.core import Model, V2Model, HybridModel
from tinylab.model.spec_router_model import SpecRouterModel
from tinylab.model.ultra_model import UltraModel
from tinylab.model.chain_pool_model import ChainPoolModel
from tinylab.model.best_block_model import BestBlockModel

configs = {
    "Model": (Model, ModelConfig()),
    "V2Model": (V2Model, ModelConfig()),
    "HybridModel": (HybridModel, ModelConfig()),
    "SpecRouterModel": (SpecRouterModel, ModelConfig()),
    "UltraModel": (UltraModel, ModelConfig()),
    "ChainPoolModel": (ChainPoolModel, ModelConfig()),
    "BestBlockModel": (BestBlockModel, ModelConfig()),
}

all_ok = True
for name, (cls, cfg) in configs.items():
    model = cls(cfg)
    actual = sum(p.numel() for p in model.parameters())
    reported = model.stored_params()
    ok = actual == reported
    status = "OK" if ok else f"MISMATCH (actual={actual}, reported={reported}, diff={reported - actual})"
    print(f"{name}: {status}")
    if not ok:
        all_ok = False

print(f"\nAll passed: {all_ok}")
