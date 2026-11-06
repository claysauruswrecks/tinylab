# Plan 001: Dataset Load Fix & Reasoning Elicitation

## Context
- **Working directory:** `/home/hermes/workspace/private/tinylab/m2r/`
- **Project:** M2R v0 — Tiny causal LM (5.1M params, CPU-only AMX training)
- **Stack:** Python 3.12, torch 2.14+cpu, pyyaml, tokenizers, wandb
- **Tokenizers:** BPE (NVIDIA Nemotron-Nano-9B-v2, vocab 128k, clamped to 16k) and Unicode (byte-level, 512 vocab, 11 special tokens)
- **Dataset loading:** Uses `datasets` library (installed via `uv add datasets`)
- **Serial SDD:** One subagent at a time, verify before advancing

## Problem
1. **LittleCurriculum loading is broken** — code points to `littlelearner/LittleCurriculum` which has 0-byte data files (only README.md). The actual dataset is at `littlelearner/LittleCurriculum-Chat` with two configs:
   - `math`: 79,543 samples with keys: `seed_id`, `source_id`, `problem`, `answer`, `solution`, `n_steps`, `messages` (2-item chat format)
   - `general_knowledge`: 484,787 samples with keys: `seed_id`, `pair_idx`, `instruction`, `response`, `task_type`, `messages`
2. **MathCAMPS is available** — 9,607 K-8 math problems with `statement` and `answer` fields, ideal for reasoning elicitation
3. **Wiki says `{id, text}` schema** — this is outdated. The actual LC-Chat data has richer schema

## Goals
1. Fix LC dataset loading to use the `-Chat` version
2. Add MathCAMPS as a supported data source
3. Build reasoning elicitation pipeline on MathCAMPS (STaR/TPT/GRPO variants)

---

## Phase 1: Fix LittleCurriculum Loading

### Task 1.1: Update DataConfig (`m2r/config.py`, lines 280-284)

**Current:**
```python
@dataclass
class DataConfig:
    """Data loading configuration."""
    sequence_length: int = 16384
    tokenizer: str = "nvidia/NVIDIA-Nemotron-Nano-9B-v2"
```

**Change to:**
```python
@dataclass
class DataConfig:
    """Data loading configuration."""
    sequence_length: int = 16384
    tokenizer: str = "nvidia/NVIDIA-Nemotron-Nano-9B-v2"
    dataset_name: str = "littlelearner/LittleCurriculum-Chat"
    dataset_config: str = "math"  # "math" or "general_knowledge"
```

### Task 1.2: Update TokenizedDataset (`tinylab/data/dataset.py`)

**Changes needed:**
1. Update `__init__()` to accept `dataset_name` and `dataset_config` parameters
2. Update `_find_text_column()` to handle LC-Chat schema — check `problem` field first (math config), then `instruction` (general_knowledge), then `text`, then `content`, then `messages` (fallback to extract from chat format)
3. Update `dataset` property to pass `name` and `config` to `load_dataset()`
4. Update docstrings

**For the math config specifically:**
- Primary text source: `problem` field (raw problem statement)
- Bonus fields available: `solution`, `answer`, `messages` (chat format)

**For general_knowledge config:**
- Primary text source: `instruction` field

**For messages list fallback:**
- Extract user message content if `problem`/`instruction` not available
- Format: `[{"role": "user", "content": "..."}, {"role": "assistant", "content": "..."}]`

### Task 1.3: Update train.py to pass dataset config

**File:** `m2r/train.py`, around line 386-390:
```python
# Current:
dataset = TokenizedDataset(
    seq_length=config.data.sequence_length,
    vocab_size=config.model.vocab_size,
    tokenizer_type=args.tokenizer_type,
)
```

**Change to:**
```python
dataset = TokenizedDataset(
    seq_length=config.data.sequence_length,
    vocab_size=config.model.vocab_size,
    tokenizer_type=args.tokenizer_type,
    dataset_name=config.data.dataset_name,
    dataset_config=config.data.dataset_config,
)
```

### Task 1.4: Update download_data.py

**File:** `tinylab/scripts/download_data.py`, `download_littlecurriculum()` function

**Change:** Update to use `LittleCurriculum-Chat` with `math` config, and handle the new schema properly

---

## Phase 2: Add MathCAMPS as a Data Source

### Task 2.1: Add MathCAMPS support to TokenizedDataset

**Add `data_source` parameter:**
- `data_source="huggingface"` (default) — uses HF streaming with `dataset_name`/`dataset_config`
- `data_source="mathcamps"` — loads `mathcamps/mathcamps` with `statement` field
- `data_source="local"` — loads from local parquet file, requires `data_file` parameter

**MathCAMPS schema:**
- `statement` → text field
- `answer` → answer field (for verification)
- `standard` → grade level (e.g., `4.NF.A.2`)
- `type` → `original-problem` or `counterfactual-followup`
- `id` → problem identifier

### Task 2.2: Add MathCAMPS caching

Update `download_data.py` to cache downloaded MathCAMPS data locally.

### Task 2.3: Update DataConfig

Add `data_source: str = "huggingface"` to DataConfig.

---

## Phase 3: Build Reasoning Elicitation Pipeline

### Task 3.1: Create elicitation utility (`tinylab/data/elicitation.py`)

**ReasoningTracer class:**
- Heuristic mode (no LLM required): Parse problem, generate template steps
- LLM mode (future): Prompt larger model, filter by answer correctness

### Task 3.2: STaR loop (`tinylab/train/star_data.py`)

Iterative: train → generate traces → filter → retrain

### Task 3.3: TPT loop (`tinylab/train/tpt.py`)

Think-Prune-Train: generate candidates, prune by answer match, SFT on survivors

### Task 3.4: GRPO (`tinylab/train/grpo.py`)

Group Relative Policy Optimization for reasoning reward

---

## Verification Plan

### Phase 1:
- [ ] `uv sync` succeeds
- [ ] `TokenizedDataset()` loads LC-Chat math config in <10s
- [ ] First item yields valid token tensor
- [ ] Single training step completes

### Phase 2:
- [ ] MathCAMPS data source works
- [ ] Both data sources yield correct tokens

### Phase 3:
- [ ] Heuristic trace generation produces valid chains
- [ ] Filter keeps correct-answer chains
- [ ] STaR iteration improves loss

## Constraints
- Do NOT modify core model architecture
- Do NOT modify tokenizer implementations
- Do NOT change training loop core
- All new code in `tinylab/data/` or `tinylab/train/`
- Serial subagents only

## Files Summary

### Modify:
1. `tinylab/config.py` — DataConfig additions
2. `tinylab/data/dataset.py` — dataset loading, MathCAMPS support
3. `tinylab/train.py` — pass dataset config
4. `tinylab/scripts/download_data.py` — update dataset paths

### Create:
1. `tinylab/data/elicitation.py` — reasoning tracer
2. `tinylab/train/star_data.py` — STaR data generation
3. `tinylab/train/tpt.py` — Think-Prune-Train
4. `tinylab/train/grpo.py` — GRPO reasoning rewards
