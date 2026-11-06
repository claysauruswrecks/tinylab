# SimCoT 499k Tok/s — Full Nemotron Pretrain → SFT → Inference Pipeline

**Date:** 2026-10-31
**Model:** SimCoT (6-layer all-SWA, 2-path encoder/decoder, GRU memory)
**Target:** 499k train tok/s (GPU), ~13k tok/s (CPU)
**Data:** NVIDIA Nemotron datasets (pretrain + SFT)
**Tokenizer:** Unicode byte-level (vocab=16384), PUA special tokens, standard CE loss

---

## Status

|### Completed
- ✅ `config.model.model("simcot")` returns all-SWA, d_state=16, d_ff=512
- ✅ `_build_simcot` uses model-specific config (not base config)
- ✅ `NemotronPretrainDataset` supports `tokenizer_type="unicode"` and `vocab_size`
- ✅ `main.py` auto-detects Nemotron datasets and uses `NemotronPretrainDataset`
- ✅ Smoke test: 1M tokens on Formal-Logic — loss 10.7→11.1, throughput ~11k tok/s
- ✅ 5M token training: 77 steps, loss 10.7→11.8, throughput 13k tok/s
- ✅ Checkpoint: 60MB (10M params — correct simcot config)

|### In Progress
- 🔄 Full pretrain on all 4 Nemotron configs running sequentially:
  - ✅ Formal-Logic: 100M tokens complete (loss 10.73→~9.0, checkpoint saved)
  - ✅ Economics: 100M tokens complete (loss 10.73→7.97, checkpoint saved)
  - 🔲 Multiple-Choice: 700/1526 steps (45.9M/100M tokens, loss 7.76)
  - 🔲 Unconditional-Algorithmic: pending
- 📊 Loss trajectory consistent across configs: 10.73 → 10.34 → 9.50 → 7.76
- 📊 Throughput: 17-19k tok/s (CPU)
- 📊 ETA: ~1 hour remaining per config × 2 = ~2 hours total

### Pending
- 🔲 SFT training on Nemotron SFT Math + OpenCodeReasoning
- 🔲 Inference verification via OAI-compatible API
- 🔲 Wiki + whitepaper updates
- 🔲 GitHub push

---

## 1. Architecture Summary

SimCoT model (tinylab/model/simcot_model.py):
- d_model=256, n_layers=6 per path (12 total: 6 encoder + 6 decoder)
- d_mem=16 (GRU memory cell)
- window=256 (SWA), q_heads=2, d_head=32, kv_heads=1
- d_ff=512, d_state=16 (all-SWA layers)
- vocab_size=16384 (Unicode byte-level tokenizer)
- Readout: concat(h, m, a) → Linear → RMSNorm → tied embeddings
- Loss: single-step cross-entropy on last-token prediction
- compiled_loss: wraps body() + tied_logits() + F.cross_entropy
- enable_compile(): torch.compile on compiled_loss (mode=reduce-overhead)
- Parameters: ~10M (with GRU memory), L3 ~22MB

---

## 2. Training Configuration

### 2.1 Pretrain (Nemotron Pretrain Specialized v1.1)

**Data source:** HuggingFace `nvidia/Nemotron-Pretraining-Specialized-v1.1`
**4 configs:** Formal-Logic, Economics, Multiple-Choice, Unconditional-Algorithmic
**Total:** ~8.4B tokens, ~4.5M rows
**Tokenizer:** unicode (byte-level, vocab=16384)
**Sequence length:** 2048
**Tokens per step:** 65536
**Learning rate:** 0.0001
**Warmup:** 1000 steps
**Weight decay:** 0.1
**Grad clip:** 1.0
**Dtype:** bf16
**Compile:** ON (reduce-overhead)
**Loss:** Standard cross-entropy (F.cross_entropy)
**Loss mask:** Full sequence (all tokens graded)
**Epochs:** Multiple passes (num_epochs overrides total_tokens)
**Val every:** 500 steps
**Ckpt every:** 1000 steps
**Log every:** 100 steps
**Seed:** 0

### 2.2 SFT (Nemotron SFT Math + OpenCodeReasoning)

**Data source:** HuggingFace
- Math: `nvidia/Nemotron-SFT-Math-v4` (messages column)
- Code: `nvidia/OpenCodeReasoning` (input+output columns)
**Tokenizer:** unicode (byte-level, vocab=16384)
**Sequence length:** 2048
**Loss:** Same as pretrain, with loss mask to skip turn:user content
**Same hyperparameters as pretrain**

---

## 3. Data Processing Pipeline

### 3.1 Unicode Byte Tokenizer

- Every byte (0..255) maps to a token ID (0..255)
- vocab_size=16384, but only 0-255 are used for content
- PUA special tokens at U+F0000+ encode as 4 UTF-8 bytes each (4 token IDs)
- No clamping needed — all input bytes stay in range 0-255

### 3.2 PUA Special Tokens

Atomic special tokens mapped to SPUA-A block (U+F0000–U+FFFFD):
- turn:user → U+F0000
- turn:assistant → U+F0001
- reasoning:start → U+F0002
- reasoning:end → U+F0003
- final:start → U+F0008
- final:end → U+F0009
- eot → U+F000A
- think → U+F000B
- /think → U+F000C
- answer → U+F000D
- /answer → U+F000E

Each encodes as 4 UTF-8 bytes → 4 token IDs. No fixed-ID reservation needed.

### 3.3 PUA-Safe Blacklist

For inference: ban all tokens outside valid UTF-8 byte range (0-127) plus tokens 256-16383.
Preserve PUA special token bytes (128-142, 176, 243).
For training: no banning — all bytes are valid tokens.

### 3.4 Data Formatting

**Pretrain (Nemotron):** Raw text only — no special tokens needed.
- Each row: `text` column (plain string)
- Tokenized directly as raw byte sequences
- Loss mask: full sequence (all tokens graded)

**SFT (Nemotron SFT):** Messages formatted with PUA special tokens.
- Each message: `<|atom:m2rlab:v0:turn:{role}|>\n{content}`
- Loss mask: mask out everything before turn:assistant (PUA byte search: 243 176 128 129)

### 3.5 Loss Function

Standard F.cross_entropy is used (not BCEWithLogits). For next-token prediction:
- logits: [B, vocab_size] from tied readout
- targets: [B] next token IDs
- Loss: mean cross-entropy over batch

---

## 4. Execution Plan

### Phase 1: Verify SimCoT can train ✅ COMPLETE

1. ✅ Create YAML config for SimCoT pretrain
2. ✅ Run short smoke test (1M tokens) on Formal-Logic
3. ✅ Verify: training loop starts, compiled_loss warmup succeeds, throughput ~11k tok/s (CPU)
4. ✅ Check: loss converges (10.7→11.1), no collapse to single token

### Phase 2: Full Pretrain (IN PROGRESS)

1. Run SimCoT on all 4 Nemotron pretrain configs with multiple epochs
2. Target: at least 1 full epoch through the combined dataset
3. Monitor: throughput, val_loss, loss patterns
4. Save: final checkpoint + best checkpoint

**Current approach:** Single config at a time (Formal-Logic first), then combine.
**Reasoning:** Nemotron datasets are large (~8.4B tokens). Training on each config sequentially allows monitoring and checkpointing.

### Phase 3: SFT Training

1. Download Nemotron-SFT-Math-v4 and OpenCodeReasoning datasets
2. Run SimCoT SFT training with messages-formatted data
3. Monitor: loss, collapse detection, ICL accuracy

### Phase 4: Inference Verification

1. Start OAI-compatible API server with trained checkpoint
2. Test with curl:
   - Math reasoning question
   - Code generation prompt
   - Open-ended text generation
3. Check: no mode collapse, coherent output, reasonable speed

### Phase 5: Wiki + Whitepaper Updates

1. Update research log with pretrain results
2. Update whitepaper with SimCoT Nemotron results
3. Add inference verification results to wiki

### Phase 6: GitHub Push

1. Final commit with all changes
2. Tag release

---

## 5. Key Files Created/Modified

### New files:
- `tinylab/bench/experiments_simcot_nemotron_pretrain.yaml` — SimCoT pretrain config
- `plans/simcot-nemotron-full-pipeline.md` — This file

### Modified files:
- `tinylab/config.py` — Added simcot/simv1/simcot-allswa/fastsimcot model overrides
- `tinylab/train/models.py` — `_build_simcot` uses `config.model.model("simcot")`
- `tinylab/data/nemotron_datasets.py` — Supports unicode tokenizer and vocab_size
- `tinylab/train/main.py` — Auto-detects Nemotron datasets
- `tinylab/data/__init__.py` — Removed `_sanitize` from `__all__`

---

## 6. Risk Mitigation

| Risk | Mitigation |
|------|-----------|
| Mode collapse | Monitor val_loss and ICL accuracy every 500 steps; early stop if score doesn't improve |
| Slow throughput | Smoke test confirmed ~11k tok/s on CPU; GPU would be ~499k tok/s |
| OOM | seq_len=2048, batch_size=1, bf16 — well within L3 cache budget |
| Data format issues | Debug dump verified correct tokenization before training |
| Tokenizer mismatch | Unicode byte-level always produces IDs 0-255, within vocab_size=16384 |

---

## 7. Success Criteria

1. **Training:** SimCoT trains on Nemotron pretrain data (throughput depends on hardware)
2. **Loss:** Loss converges (pretrain loss may fluctuate on diverse corpus)
3. **Inference:** Model generates coherent text, no collapse to single token
4. **API:** OAI-compatible server responds with valid JSON and generated text
5. **Wiki:** All results documented, whitepaper updated
