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
| 0 Plan review | pending | |
| 1.1 Update loss function to BCE | pending | |
| 1.2 Integrate Nemotron pretrain datasets | pending | |
| 1.3 Add SFT dataset support (Nemotron-SFT-Math-v4, OpenCodeReasoning) | pending | |
| 1.4 Update training config for multi-epoch pretrain | pending | |
| 1.5 Update API server for simcot model | pending | |
| 1.6 Execute pretrain run | pending | |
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

## Phase 1: Implementation

### Task 1.1: Update loss function to Binary Cross-Entropy

**Objective:** Replace Cross-Entropy loss with Binary Cross-Entropy (BCE) as requested by user.

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/train/loop.py`
- Modify: `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/train/main.py`

**Code:** In `loop.py`, find the loss computation (currently `nn.CrossEntropyLoss`). Replace with `nn.BCEWithLogitsLoss()` or equivalent. The model output needs to be adjusted to produce logits for BCE (sigmoid → target distribution).

**Verification:** Run `python -c "import torch; import torch.nn as nn; print(nn.BCEWithLogitsLoss())"` — should print without error.

**Constraints:** Do not break the existing gradient flow. BCE requires target as probability distribution, not class indices. Adjust the label encoding accordingly.

---

### Task 1.2: Integrate Nemotron pretrain datasets

**Objective:** Add support for `nvidia/Nemotron-Pretraining-Specialized-v1.1` datasets alongside existing LittleCurriculum.

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/data/dataset.py`
- Modify: `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/train/main.py`
- Modify: `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/train/config.py`

**Code:** The Nemotron-Pretraining-Specialized-v1.1 dataset has 5 subsets (Formal-Logic, Economics, Multiple-Choice, Code-Concepts, Unconditional-Algorithmic) with columns: `text`, `license`, `metadata`. Add a new dataset class `NemotronPretrainDataset` that:
1. Loads from HuggingFace using `load_dataset("nvidia/Nemotron-Pretraining-Specialized-v1.1", split="train", streaming=True)`
2. Extracts the `text` column for training
3. Applies the same unicode byte encoder and PUA-safe tokenization as LittleCurriculum
4. Supports val split (1% of data)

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
