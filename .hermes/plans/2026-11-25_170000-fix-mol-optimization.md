# Fix MoL Thin Layer Activation + Production Training Pipeline

> **For Hermes:** Use subagent-driven-development skill to implement this plan task-by-task.

**Goal:** Fix MoL thin layer activation bug, verify optimized smoketest passes end-to-end, load final checkpoint into API server, and verify inference with repetition-suppression methods.

**Architecture:** The CompositionModel's MoL activation condition has an operator precedence bug — `mol_layers` contains layer indices but the check compares against layer type strings. Fix the comparison, re-run smoketest, verify thin layer weights exist in checkpoint, load into API server.

**Tech Stack:** Python, PyTorch, tinylab codebase.

---

## Problem Statement

The optimized composition model training (`make train-composition-optimized`) configures `mol_enabled=True, mol_d_thin=128, mol_n_blocks=4, mol_k_active=3, mol_layers=(0,1,2)` but the checkpoint contains **zero MoL thin layer weights**. The model trains as a standard 3-layer CompositionModel with only the router component.

**Root cause:** In `composition_model.py` lines 153-157:
```python
is_mol_layer = (
    self.mol_enabled
    and len(self.mol_layers) == 0  # empty = all layers
    or (len(self.mol_layers) > 0 and k in self.mol_layers)
)
```
This parses as `(mol_enabled and len(mol_layers)==0) or (len(mol_layers)>0 and k in mol_layers)`. Since `mol_layers=(0,1,2)` is non-empty, the first branch is False. The second branch checks `"swa" in (0,1,2)` or `"nope" in (0,1,2)` — both False. MoL never activates.

---

## Task 1: Fix MoL layer activation condition in composition_model.py

**Objective:** Fix the `is_mol_layer` condition so it correctly checks layer indices against `mol_layers`.

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/model/composition_model.py:153-157`

**Step 1: Read current code to confirm the bug**

The current code at lines 153-157:
```python
is_mol_layer = (
    self.mol_enabled
    and len(self.mol_layers) == 0  # empty = all layers
    or (len(self.mol_layers) > 0 and k in self.mol_layers)
)
```

**Step 2: Fix the condition**

Replace with:
```python
is_mol_layer = (
    self.mol_enabled
    and (len(self.mol_layers) == 0 or k in self.mol_layers)
)
```

This parses as: `mol_enabled and (empty_all_layers OR k_is_in_mol_layers)`, which is the intended behavior.

**Step 3: Verify the fix**

Run:
```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
python3 -c "
from tinylab.config import Config
from tinylab.train.models import build_model
cfg = Config()
model = build_model(cfg, 'composition',
    n_rounds=3, n_experts=3, re_inject=True,
    mol_enabled=True, mol_d_thin=128, mol_n_blocks=4, mol_k_active=3,
    mol_d_ff=512, mol_n_shared=1, mol_load_balancing_coef=0.01,
    mol_layers=(0,1,2), logo=True, logo_pool_ratio=4)
thin_keys = [k for k in model.state_dict().keys() if 'thin' in k.lower() or 'split' in k.lower()]
print(f'Thin layer weights: {len(thin_keys)}')
for k in thin_keys[:5]:
    print(f'  {k}: {model.state_dict()[k].shape}')
"
```

Expected: `Thin layer weights: 32` (SplitStageHybrid creates multiple thin weight tensors per block).

**Step 4: Commit**

```bash
git add tinylab/model/composition_model.py
git commit -m "fix: correct MoL layer activation condition — compare layer indices not type strings"
```

---

## Task 2: Write optimized production config (no smoketest, full training)

**Objective:** Create the production training config at `experiments/composition-d256-l3-r3-w128-optimized.yaml` with correct MoL config.

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/tinylab/experiments/composition-d256-l3-r3-w128-optimized.yaml`

**Step 1: Verify the config file already exists and has correct top-level settings**

Check:
```bash
grep -E "mol_enabled|mol_d_thin|mol_n_blocks|mol_k_active|logo|max-autotune" /Users/couchetard/openagent-workspace/private/tinylab/experiments/composition-d256-l3-r3-w128-optimized.yaml
```

**Step 2: Ensure mol_layers is set to empty tuple (all layers) for maximum MoL coverage**

The config should have:
```yaml
model:
  mol_enabled: true
  mol_d_thin: 128
  mol_n_blocks: 4
  mol_k_active: 3
  mol_d_ff: 512
  mol_n_shared: 1
  mol_load_balancing_coef: 0.01
  mol_layers: []
```

An empty `mol_layers: []` means all layers use MoL. This is the intended behavior and works correctly with the fixed condition.

**Step 3: Verify compile config**

```yaml
compile:
  mode: max-autotune
```

**Step 4: Commit**

```bash
git add experiments/composition-d256-l3-r3-w128-optimized.yaml
git commit -m "fix: set mol_layers to empty for all-layer MoL in production config"
```

---

## Task 3: Run optimized smoketest to verify end-to-end

**Objective:** Run the optimized smoketest with the MoL fix and verify thin layer weights appear in the checkpoint.

**Files:**
- `/Users/couchetard/openagent-workspace/private/tinylab/experiments/composition-d256-l3-r3-w128-optimized-smoketest.yaml`

**Step 1: Verify smoketest config**

The smoketest already exists. Check the top-level model section:
```bash
grep -A 30 "^model:" /Users/couchetard/openagent-workspace/private/tinylab/experiments/composition-d256-l3-r3-w128-optimized-smoketest.yaml | head -35
```

**Step 2: Run the smoketest**

```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
make train-composition-optimized-smoketest 2>&1 | tee /tmp/optimized-smoke-v13.log
```

**Step 3: Verify checkpoint has thin layer weights**

```bash
python3 -c "
import torch
ckpt = torch.load('checkpoints/final_composition__*.pt'.replace('*', '*'), map_location='cpu', weights_only=False)
# Find the latest final_composition checkpoint
import glob, os
files = sorted(glob.glob('checkpoints/final_composition__*.pt'), key=os.path.getmtime)
ckpt = torch.load(files[-1], map_location='cpu', weights_only=False)
ms = ckpt.get('model_state', {})
config = ckpt.get('config', {})
mol_cfg = config.get('model', {}).get('mol_enabled', False)
thin_keys = [k for k in ms.keys() if 'thin' in k.lower() or 'split' in k.lower() or 'dispatch' in k.lower()]
print(f'MoL enabled in config: {mol_cfg}')
print(f'Thin layer weights: {len(thin_keys)}')
for k in sorted(thin_keys)[:10]:
    print(f'  {k}: {ms[k].shape}')
total = sum(ms[k].numel() for k in ms.keys())
print(f'Total param elements: {total:,}')
"
```

Expected: `MoL enabled in config: True`, `Thin layer weights: 32+`, total params should be ~12M+ (up from 7.4M).

**Step 4: Commit any smoketest config fixes**

```bash
git add experiments/composition-d256-l3-r3-w128-optimized-smoketest.yaml
git commit -m "fix: verify optimized smoketest with MoL fix"
```

---

## Task 4: Update API server to handle MoL checkpoint

**Objective:** Ensure the API server loads MoL-enabled checkpoints correctly.

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/api_server.py`

**Step 1: Check current API server handles MoL config**

Read the current state of `api_server.py` lines 202-240. It already reads MoL config from checkpoint — verify it's complete.

**Step 2: Update supported model types**

Ensure `"composition"` is in `supported_model_types` (already done from prior session).

**Step 3: Commit**

```bash
git add tinylab/api_server.py
git commit -m "chore: verify API server MoL checkpoint loading"
```

---

## Task 5: Load final checkpoint into API server and verify inference

**Objective:** Start the API server with the optimized MoL checkpoint and test inference with repetition suppression.

**Step 1: Start the API server**

```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
python3 -m tinylab.api_server \
  --checkpoint checkpoints/final_composition__d256__3l256__lr0p0001__uni__32768__*.pt \
  --model-type composition \
  --tokenizer-type unicode \
  --port 8001 \
  --temperature 0.7 \
  --max-new-tokens 128 &
```

**Step 2: Verify health**

```bash
curl -s http://localhost:8001/health
```

Expected: `{"status": "ok"}`

**Step 3: Test inference with repetition suppression**

```bash
curl -s http://localhost:8001/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "m2r-composition",
    "messages": [{"role": "user", "content": "Explain quantum entanglement in simple terms"}],
    "temperature": 0.7,
    "top_p": 0.95,
    "max_tokens": 128
  }' | python3 -m json.tool
```

**Step 4: Test with DRY-C and LZ penalties (if supported)**

The API server uses `generate()` from `infer.py` which supports DRY-C and LZ penalty. Test with a prompt that might trigger repetition:

```bash
curl -s http://localhost:8001/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "m2r-composition",
    "messages": [{"role": "user", "content": "Repeat the word apple five times and then explain"}],
    "temperature": 0.8,
    "top_p": 0.9,
    "max_tokens": 256
  }' | python3 -m json.tool
```

**Step 5: Document results**

Record the output quality, any repetition issues, and whether inference time methods help.

---

## Risks and Tradeoffs

1. **MoL adds parameters:** With `mol_d_thin=128, mol_n_blocks=4, mol_k_active=3`, the model goes from ~7.4M to ~12-15M params. This may cause OOM on CPU during training. The smoketest batch_size=4 should be fine.

2. **torch.compile + MoL:** `max-autotune` mode may struggle with the dynamic MoL sparsity pattern. If compile warmup fails, fall back to `reduce-overhead` mode.

3. **Optimizer state mismatch:** The MoL layer weights are new parameters, so optimizer state from the pre-MoL checkpoint will be incomplete. The code already handles this with `strict=False` and optimizer restart.

4. **Training time:** MoL thin layers add compute per forward pass. Throughput will be lower than the non-MoL version. This is expected — MoL trades per-step throughput for better expressivity.

---

## Verification Checklist

- [ ] `is_mol_layer` condition fixed — `k` is compared against integer indices, not string types
- [ ] Model build with `mol_enabled=True` produces `SplitStageHybrid` blocks
- [ ] Smoketest completes all stages
- [ ] Final checkpoint contains thin layer weights
- [ ] API server loads MoL checkpoint without errors
- [ ] Inference produces readable output (not pure token IDs)
- [ ] Repetition suppression methods work (DRY-C, LZ penalty)
