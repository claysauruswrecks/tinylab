# Staged Pretraining Plan — Nemotron on 6-Layer Models

## 1. Goal

Train our fastest 6-layer models over the full NVIDIA Nemotron Pretraining-Specialized-v1.1 dataset (~8.4B tokens) to discover models that outperform the AMX v0 baseline (d256, 6 layers, 3.3M active params).

## 2. Baseline Numbers (AMX v0)

- Architecture: d256, 6 layers (lin/swa/lin/swa/lin/swa), 3.3M active params
- Pretrain: 4.91B Nemotron tokens → top-1 43.4%, unusable open-loop
- SFT: 250M instruct + 250M QA → DROP 25% EM, 18.2% overall EM
- Train speed: 6,616 tok/s on one AMX core (Emerald Rapids)
- Decode speed: 14,572 tok/s (L2-resident)

## 3. Our Fastest 6-Layer Models

From the latest grid results (222 experiments):

| Rank | Model | Train tok/s | Infer tok/s | Composite | Val Loss |
|------|-------|------------:|------------:|----------:|---------:|
| 1 | composition | 90,095 | 38 | 0.00 | 12.09 |
| 2 | codi | 48,693 | 28 | 0.00 | 9.26 |
| 3 | v0-coconut | 48,393 | 26 | 0.00 | 10.69 |
| 4 | simcot | 43,872 | 24 | 0.00 | 8.62 |
| 5 | lotus | 35,746 | 23 | 0.00 | 9.69 |

No 6-layer model currently meets the 100k train / 100 infer threshold. The fastest 6-layer model trains at 90k tok/s (composition).

**Decision:** Use the top 3 fastest 6-layer models by training speed for pretraining:
1. `composition` (90k train, 38 infer)
2. `codi` (48k train, 28 infer)
3. `v0-coconut` (48k train, 26 infer)

These are the models with the highest throughput. We will run them sequentially (one at a time) to avoid L3 cache thrashing.

## 4. Dataset Inspection Results

### 4.1 Pretrain — Nemotron-Pretraining-Specialized-v1.1

All 4 configs have the same column structure:
- `text`: plain string (2–7k chars per record)
- `license`: "cc-by-4.0"
- `metadata`: dict with category, models_used, etc.
- `uuid`: unique identifier

**Config sizes:**
| Config | Rows | Est. Tokens |
|--------|-----:|------------:|
| Formal-Logic | 490,648 | ~0.9B |
| Economics | 345,455 | ~0.9B |
| Multiple-Choice | 3,529,348 | ~5.9B |
| Unconditional-Algorithmic | 181,236 | ~0.7B |
| **Total** | **~4.5M** | **~8.4B** |

**Sample record (Formal-Logic):**
```
text: "The following are multiple choice questions (with answers) about formal logic.
Which of the given formulas of PL is the best symbolization of the following sentence?
Sandra will not host an impromptu..."
```

**Sample record (Unconditional-Algorithmic):**
```
text: "Problem:
**Maximum Weight Sub-set of Intervals with Capacity Constraint**

You are given `N` closed intervals on the integer line..."
```

**Data field mapping:** All pretrain configs use the `text` column. Our `TokenizedDataset` already reads `text` correctly. No changes needed.

### 4.2 SFT — Nemotron-SFT-Math-v4

Columns: `uuid`, `problem`, `expected_answer`, `messages`, `tools`, `source`, `license`, `url`, `metadata`

The `messages` column contains the full conversation (user/assistant turns with reasoning). This is what we need for SFT.

**Sample record:**
```
messages: [
  {role: "user", content: "Let A', B', C' be the feet of altitudes..."},
  {role: "assistant", content: "Step 1: ... Step 2: ... \boxed{answer}"}
]
```

### 4.3 SFT — OpenCodeReasoning

Columns: `id`, `input`, `output`, `source`, `license`, `dataset`, `split`, `difficulty`, `solution`

The `input` column contains the problem description. The `output` column contains the full CoT reasoning + solution.

**Sample record:**
```
input: "Problem description. Vipul is a hardworking super-hero..."
output: "Okay, I need to solve this problem where I have to check if the brackets..."
```

## 5. Training Order

Based on the AMX v0 recipe (pretrain → instruct SFT → QA SFT), we follow:

### Phase 1: Pretrain (8.4B tokens, 1 epoch)

Run each of the 4 pretrain configs sequentially on the top 3 models:

1. **Formal-Logic** (0.9B tokens) — builds symbolic reasoning foundation
2. **Economics** (0.9B tokens) — builds analytical reasoning
3. **Multiple-Choice** (5.9B tokens) — builds broad knowledge base (largest config)
4. **Unconditional-Algorithmic** (0.7B tokens) — builds algorithmic thinking

For each model, run all 4 configs in order. This gives:
- Model 1 (composition): 4 runs × 2.1B tokens = 8.4B total
- Model 2 (codi): 4 runs × 2.1B tokens = 8.4B total
- Model 3 (v0-coconut): 4 runs × 2.1B tokens = 8.4B total

**Total: 12 training runs** (3 models × 4 configs)

### Phase 2: SFT (pending dataset availability)

Once the SFT datasets are downloaded:
1. Run SFT on the best pretrain model from Phase 1
2. Use `Nemotron-SFT-Math-v4` (messages column) and `OpenCodeReasoning` (input+output)
3. Target: 500M tokens (mix of math and code)

### Phase 3: Inference Verification

1. Load the best SFT model into the OpenAI-compatible inference API
2. Query for:
   - Multi-step reasoning (math problems)
   - Code generation
   - No mode collapse (check for repetition)

## 6. Execution Plan

### Step 1: Start pretraining immediately

Run the first model (`composition`) on the first config (`Formal-Logic`):

```bash
cd /Users/couchetard/openagent-workspace/private/littlemachines
make nemo-pretrain MODEL=composition TOTAL_TOKENS=2100000000 DATASET_CONFIG=Nemotron-Pretraining-Formal-Logic
```

This will take approximately:
- 2.1B tokens / 90k tok/s ≈ 23,333 seconds ≈ 6.5 hours (on composition)
- 2.1B tokens / 48k tok/s ≈ 43,750 seconds ≈ 12 hours (on codi/v0-coconut)

### Step 2: Monitor and evaluate

After each run:
1. Check the validation loss trend
2. Verify no mode collapse (check top-1 accuracy and repetition)
3. Record the 5-axis composite score

### Step 3: Continue sequentially

Once a model completes all 4 configs, start the next model.

## 7. Key Decisions

1. **Use top 3 fastest 6-layer models** — composition, codi, v0-coconut
2. **Run sequentially, one model at a time** — avoids L3 cache thrashing
3. **Full 8.4B tokens per model** — we have the data, no reason to subsample
4. **Same dataset order as AMX v0** — Formal-Logic → Economics → Multiple-Choice → Unconditional-Algorithmic
5. **Early stopping** — if train < 25k tok/s or infer < 25 tok/s, skip to next model
6. **Keep all models** — do not delete checkpoints

## 8. Risks & Mitigations

| Risk | Mitigation |
|------|-----------|
| Mode collapse during pretrain | Monitor top-1 accuracy; stop if >90% for 100 steps |
| Training too slow | We already have 3 models > 25k tok/s; skip anything slower |
| Disk space | Monitor wandb-data/ and checkpoints/ |
| Dataset loading errors | Verified all 4 configs load correctly with `text` column |

## 9. Next Steps

1. Start `composition` on `Formal-Logic` config
2. Monitor the first 100 steps for loss trend
3. Report results after first run
