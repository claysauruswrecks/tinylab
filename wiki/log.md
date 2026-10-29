## [2026-10-28] train | V36 — Single-Path All-SWA SimCoT Training Results

### Objective
Test whether a single-path all-SWA architecture (simcot-allswa) can fix autoregressive collapse that persists across V33-V35.

### V36 Configuration
- **Model**: simcot-allswa (single-path, all SWA blocks, GRU memory)
- **Architecture**: d=256, 6 layers, d_mem=16, window=64, dff=512
- **Tokenizer**: Unicode byte encoding (vocab=16,384)
- **Loss**: GRU sequence loss with scheduled sampling
- **Training**: 10,000 steps total, 500K token checkpoints
- **Data**: local parquet file (`/Users/couchetard/openagent-workspace/public/littlelearner-chat/math.parquet`)

### Results
- **Training Steps**: 3,500 (early stopped due to 5-axis score stagnation)
- **Total Tokens**: 3,584,000
- **Throughput**: ~14,975-14,997 tok/s (very fast)
- **Loss Trajectory**: 5.70 → 0.00 (normalized)
- **Best Validation Loss**: 0.0000 (best: 0.0000)
- **5-Axis Score**: 0.69 (train=1.00x0.25 + infer=0.85x0.25 + loss=1.00x0.20 + l3=0.14x0.15 + params=0.08x0.15)
- **ICL Probes**: reverse_acc=0.000, sum_acc=0.000 (still collapsing)
- **Inference**: 49.1 tok/s (64 gen tokens)
- **Early Stopping**: Triggered at step 3500 due to 5-axis score stagnation (best=1, current=1)

### Key Findings
1. **Single-path all-SWA did NOT fix autoregressive collapse** — The model still collapses to raw token IDs during inference despite training on full sequence with GRU memory and scheduled sampling.
2. **Training throughput is excellent** — ~15k tok/s, much faster than previous V33-V35 runs.
3. **Loss drops quickly** — From 5.70 to 0.00 (normalized) in 3,500 steps.
4. **Inference still collapses** — ICL probes show 0.000 accuracy, confirming the model cannot autoregressively generate coherent sequences.

### Conclusion
The single-path all-SWA architecture hypothesis (H9) is FALSE. Architectural change alone does not solve exposure bias. The root cause is deeper — likely related to the training objective (MLE cross-entropy) not aligning with the autoregressive generation process.

### Next Steps
1. **Imitation Loss (DYSI, Li & Joty 2023)** — Use student-forcing with teacher feedback to bridge the gap between training and inference.
2. **Professor Forcing** — Adversarial training approach to make the model robust to its own errors.
3. **RL Adaptation (SWARR-style)** — Train with GRPO/DPO on self-generated reasoning trajectories.
4. **Self-Play Curriculum (Cowsik et al.)** — Generator creates data at the edge of learner's capabilities.

### Files Modified
- `wiki/concepts/fastsimcot-collapse-experiment-suite.md` — Updated with V36 row and hypothesis H9 status
- `wiki/log.md` — Added V36 training results entry
- `RELEASE_CHECKLIST.md` — Updated with V36 completion status and key research findings
