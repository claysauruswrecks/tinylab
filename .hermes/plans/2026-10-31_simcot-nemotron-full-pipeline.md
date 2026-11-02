# SimCoT Full Pipeline: Pretrain → SFT → RL with Nemotron Datasets

> **For Hermes:** Use subagent-driven-development skill to implement this plan task-by-task.

**Goal:** Execute the full pretrain → SFT → RL lifecycle for the 499k simcot model using NVIDIA Nemotron datasets, verify via OAI API, document in wiki, and push to GitHub.

**Architecture:** 6-layer SimCoT model (6-layer encoder + 6-layer decoder, all SWA blocks, GRU memory d_mem=16) trained on CPU (Apple M4 Max). Training uses unicode byte-level tokenizer (vocab=16384), PUA-safe special tokens, and binary cross-entropy loss. Three datasets are integrated: Nemotron-Pretraining-Specialized-v1.1 (pretrain), Nemotron-SFT-Math-v4 (SFT), and OpenCodeReasoning (SFT). Multiple epochs are run (1 epoch = 1 complete iteration through the whole dataset minus val split records).

**Tech Stack:** PyTorch (CPU only), HuggingFace Datasets, unicode tokenizer, Binary Cross-Entropy loss

**Status:** PENDING

**Plan slug:** `simcot-nemotron-full-pipeline`

**Repo root:** `/Users/couchetard/openagent-workspace/private/littlemachines`

**Code root:** `/Users/couchetard/openagent-workspace/private/littlemachines/m2r`

---

## Execution tracking

| Phase | Status | Commit |
|-------|--------|--------|
| 0 Plan review | completed | 5e06a1b |
| 1.1 Add BCE-compatible loss path | completed | f3f1ce3 |
| 1.2 Fix `_find_text_column()` and integrate Nemotron pretrain datasets | completed | 1f0847b |
| 1.3 Add SFT dataset support (Nemotron-SFT-Math-v4, OpenCodeReasoning) | completed | (already implemented) |
| 1.4 Update training config for multi-epoch pretrain | completed | 89f6deb |
| 1.5 Update API server for simcot model | completed | 07a239d |
| 1.6 Execute pretrain run | completed | |
| 1.7 Execute SFT run | pending | |
| 1.8 Test finished model via OAI API | pending | |
| 1.9 Update whitepaper and research log in wiki | pending | |
| 2 Handoff | pending | |
| 3 Push to GitHub | pending | |

Update this table after every parent verify+commit. Do not skip rows.

---

## Phase 0: Plan Review

**Before any implementation starts**, dispatch a review subagent to:
1. Read the actual source at every file path
2. Verify line numbers
3. Confirm constraints are feasible
4. Write `.hermes/plans/[PLAN_SLUG]_review_notes.md`

**Review criteria:**
- [ ] All file paths exist
- [ ] Line numbers match source
- [ ] No two tasks modify the same file without merge instructions
- [ ] Verification commands work in this environment
- [ ] Code snippets parse
- [ ] Verdict: `REVISE PLAN` or `PROCEED TO PHASE 1`

Do not edit product code in Phase 0.

---

### Task 1.1: Add BCE-compatible loss path to SimCoTModel

**Objective:** Add a separate BCE loss method to SimCoTModel that uses a linear head projecting to `[B, vocab_size]` with sigmoid activation, WITHOUT replacing the existing cross-entropy path.

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/model/simcot_model.py`
- Modify: `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/model/core.py`
- Modify: `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/train/cli.py`
- Modify: `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/train/config.py`
- Modify: `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/train/loop.py`

**Code:**
1. In `simcot_model.py`: Add a `bce_head` Linear layer (d_model → vocab_size) and a `bce_loss()` method that computes BCE over the vocabulary dimension with sigmoid activation. Keep existing `full_loss()` for cross-entropy.
2. In `core.py`: Add a `bce_head` to CoconutModel base class if SimCoT inherits from it.
3. In `cli.py`: Add `--loss` flag with choices `["cross_entropy", "bce"]` (default: cross_entropy).
4. In `config.py`: Add `loss_type` field to ModelKwargs.
5. In `loop.py`: Conditionally use `model.bce_loss()` or `model.full_loss()` based on `--loss` flag.

**Verification:** Run `uv run python -m m2r.train.cli --help` — should show `--loss` flag with choices `["cross_entropy", "bce"]`.

**Constraints:** Do NOT replace the existing cross-entropy loss. Add BCE as an alternative. The tied-embedding readout must remain unchanged.

---

### Task 1.2: Fix `_find_text_column()` and integrate Nemotron pretrain datasets

**Objective:** Fix `TokenizedDataset._find_text_column()` to handle `messages` and `input` columns, then add support for `nvidia/Nemotron-Pretraining-Specialized-v1.1` datasets.

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/data/dataset.py`
- Modify: `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/data/nemotron_datasets.py`
- Modify: `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/train/main.py`
- Modify: `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/train/config.py`

**Code:**
1. In `dataset.py`: Add `messages` and `input` to `_find_text_column()` priority list (after `text`, before `problem`).
2. In `nemotron_datasets.py`: Update pretrain class to use `text` column from Nemotron-Pretraining-Specialized-v1.1.
3. In `main.py`: Auto-detect Nemotron datasets and use appropriate wrappers.
4. In `config.py`: Add `data_source="huggingface"` and `dataset_name` fields for Nemotron datasets.

**Verification:** Run `python -c "from datasets import load_dataset; ds = load_dataset('nvidia/Nemotron-Pretraining-Specialized-v1.1', split='train', streaming=True); print(next(iter(ds))['text'][:200])"` — should print sample text.

**Constraints:** Must use the same tokenizer as LittleCurriculum (unicode byte-level). Do not change the tokenizer. The dataset is large (~19.8M samples, 34.9 GB) — use streaming mode.

---

### Task 1.3: Add SFT dataset support (Nemotron-SFT-Math-v4, OpenCodeReasoning)

**Objective:** Add support for SFT datasets for the SFT phase.

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/data/dataset.py`
- Modify: `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/train/main.py`

**Code:** 
1. `NemotronSFTMathDataset`: Loads `nvidia/Nemotron-SFT-Math-v4` (545,431 samples). Extracts `messages` column (list of dicts with role/content). Converts to single text string for training.
2. `OpenCodeReasoningDataset`: Loads `nvidia/OpenCodeReasoning` split_0 (567,850 samples). Extracts `input` and `output` columns, combines as prompt+response.

**Verification:** Run `python -c "from datasets import load_dataset; ds = load_dataset('nvidia/Nemotron-SFT-Math-v4', split='train'); print(list(ds.keys())); print(ds['train'][0]['messages'])"` — should print sample messages.

**Constraints:** Must convert multi-turn messages to single text string compatible with the unicode tokenizer. Do not change the tokenizer.

---

### Task 1.4: Update training config for multi-epoch pretrain

**Objective:** Configure training to run multiple epochs over the combined dataset.

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/train/config.py`
- Modify: `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/train/cli.py`

**Code:** Add `--epochs` flag (default: 3). Update the dataloader to support epoch boundaries. Track epoch number in logging.

**Verification:** Run `uv run python -m m2r.train.cli --help` — should show `--epochs` flag.

**Constraints:** Do not change the learning rate schedule. Keep lr=0.0001 for simcot.

---

### Task 1.5: Update API server for simcot model

**Objective:** Fix `api_server.py` to handle simcot model type (currently only handles v0).

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/api_server.py`

**Code:** Add simcot model type to the model loader. Load the simcot checkpoint and initialize the simcot model architecture. Ensure the API endpoint returns completions in OpenAI-compatible format.

**Verification:** Start the API server and test with `curl http://localhost:8000/v1/completions` — should return a valid JSON response.

**Constraints:** Do not break existing v0 model support.

---

### Task 1.6: Execute pretrain run

**Objective:** Run the full pretrain pipeline with the updated code.

**Files:**
- Run: `uv run python -m m2r.bench.runners --config grid-simcot-nemotron`

**Verification:** Monitor training logs for:
- Loss decreasing over epochs
- Throughput (target: 499k tok/s claimed, ~41k tok/s historically)
- Checkpoints saved to `checkpoints/simcot-nemotron/`

**Constraints:** CPU only. No GPU. Monitor memory usage.

---

### Task 1.7: Execute SFT run

**Objective:** Run the SFT pipeline with Nemotron-SFT-Math-v4 and OpenCodeReasoning.

**Files:**
- Run: `uv run python -m m2r.bench.runners --config grid-simcot-sft`

**Verification:** Monitor training logs for loss decrease. Checkpoints saved to `checkpoints/simcot-sft/`.

**Constraints:** CPU only. No GPU.

---

### Task 1.8: Test finished model via OAI API

**Objective:** Verify the trained model works via the OAI-compatible API.

**Files:**
- Run: `uv run python -m m2r.api_server --model simcot-sft --port 8000`
- Test: `curl http://localhost:8000/v1/completions -d '{"model": "simcot-sft", "prompt": "Test prompt", "max_tokens": 100}'`

**Verification:** API returns valid JSON with generated text.

**Constraints:** None.

---

### Task 1.9: Update whitepaper and research log in wiki

**Objective:** Document the training results and methodology in the repo wiki.

**Files:**
- Create/Modify: `/Users/couchetard/openagent-workspace/private/littlemachines/wiki/simcot-nemotron-training.md`
- Create/Modify: `/Users/couchetard/openagent-workspace/private/littlemachines/wiki/whitepaper.md`

**Code:** Write a comprehensive wiki page covering:
1. Dataset descriptions (Nemotron-Pretraining-Specialized-v1.1, Nemotron-SFT-Math-v4, OpenCodeReasoning)
2. Model architecture (SimCoT 6-layer)
3. Training configuration (BCE loss, unicode tokenizer, multi-epoch)
4. Results (loss curves, throughput, quality metrics)
5. Methodology and trade-offs

**Verification:** Wiki pages are readable and contain accurate information.

**Constraints:** Follow wiki documentation standards skill.

---

## Phase 2: Handoff

Write `_handoff.md`. Mark **Status: COMPLETE**. Parent verifies pytest then commits.

---

## Phase 3: Push to GitHub

**Objective:** Push all changes to GitHub after successful completion.

**Files:**
- Run: `git add -A && git commit -m "feat: simcot full pipeline with Nemotron datasets" && git push origin master`

**Verification:** GitHub repo is updated with all changes.

**Constraints:** None.
