import os

os.environ["TORCH_COMPILE_DISABLE"] = "1"
from tinylab.config import ModelConfig
from tinylab.model.core import Model, V2Model, HybridModel
from tinylab.model.spec_router_model import SpecRouterModel
from tinylab.model.chain_pool_model import ChainPoolModel
from tinylab.model.best_block_model import BestBlockModel
from tinylab.model.ultra_model import UltraModel

cfg = ModelConfig(n_layers=3, vocab_size=1024)

models = {
    "Model": Model(cfg),
    "V2Model": V2Model(cfg),
    "HybridModel": HybridModel(cfg),
}

for name, m in models.items():
    try:
        sp = m.stored_params()
        actual = sum(p.numel() for p in m.parameters())
        match = "OK" if sp == actual else "MISMATCH"
        print(f"{name}: stored_params()={sp}, actual={actual}, {match}")
    except Exception as e:
        print(f"{name}: ERROR {e}")

print()
print("=== Composition models ===")
for cls_name, cls in [
    ("SpecRouter", SpecRouterModel),
    ("ChainPool", ChainPoolModel),
    ("BestBlock", BestBlockModel),
    ("Ultra", UltraModel),
]:
    try:
        c = cfg.model(cls_name)
        m = cls(c)
        sp = m.stored_params()
        actual = sum(p.numel() for p in m.parameters())
        match = "OK" if sp == actual else "MISMATCH"
        print(f"{cls_name}: stored_params()={sp}, actual={actual}, {match}")
    except Exception as e:
        print(f"{cls_name}: ERROR {e}")
