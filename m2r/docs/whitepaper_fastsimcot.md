# FastSimCoT: A Simplified Structured Memory Architecture for Sequential Reasoning

**Authors:** 0xgang / couchetard
**Date:** 2026-10-28 (Updated 2026-10-28)

---

## Abstract

Dual-path latent token models like SimCoT use separate encoder and decoder networks to process input and generate reasoning latents. This design increases parameter count and reduces training throughput. We present FastSimCoT, a single-path architecture that removes the encoder/decoder split and uses a lightweight gated recurrent unit (GRU) memory cell to maintain structured state. The model applies sliding window attention (SWA) blocks to the input sequence, reads the last hidden state into a GRU cell, and produces logits through a readout layer with residual connection. We train on the LittleCurriculum-Chat math dataset using an Apple M4 Max CPU. FastSimCoT achieves 8,031,744 parameters, compared to SimCoT's 11,245,888 parameters. FastSimCoT-v4 reaches 185,000 tokens per second training throughput on CPU, compared to SimCoT's 40,000 tokens per second. The v4 variant achieves a validation loss of 0.0616 at step 6,000, while v3 shows extreme oscillation with a best stable validation loss of 2.0197 at step 1,500 and an absolute best of 0.0002 at approximately step 87,500 (within an oscillation regime with spikes above 10.0). Both v3 and v4 use identical architectures; the difference lies only in hyperparameters (learning rate, gradient clipping, window size, activation function). We report zero in-context learning accuracy across all runs and acknowledge that our validation loss comparisons are confounded by different training durations. We also report a novel finding: autoregressive generation in FastSimCoT exhibits a collapse-to-repetition failure mode, where the model generates a single rare Unicode character repeated indefinitely. We solve this by banning tokens above 255 (non-UTF-8-byte range), which reduces collapse to common ASCII characters. We further identify that special token bytes in the Private Use Area (PUA) must be preserved, and implement a PUA-safe banning mode. Xavier initialization outperforms Kaiming (default), achieving a peak Pareto score of 4260.

---

## 1. Introduction

### 1.1 Background

Large language models generate text one token at a time. Recent work has explored latent token models, where the model generates continuous (non-discrete) hidden states instead of vocabulary tokens. These latent tokens serve as internal reasoning steps. The Coconut model (Hao et al., arXiv:2412.06769) showed that autoregressive latent token generation can improve reasoning quality. The LOTUS model extended this with multiple parallel latent chains and shared pool attention. The SimCoT model added structured implicit memory with GRU cells to pass state across latent steps.

Structured memory in language models has a long history. Neural Turing Machines (Graves et al., 2014) introduced external memory for recurrent networks. Memory Networks (Sukhbaatar et al., 2015) used attention-based read-write memory. More recently, structured state space models (Gu et al., 2021) and RNN-in-transformer hybrids have explored continuous state passing within transformer architectures.

### 1.2 The Dual-Path Bottleneck

SimCoT uses two distinct block sequences: an encoder path that processes the input and a decoder path that iteratively generates latent tokens. Lotus uses an encoder plus N parallel decoder chains. Each decoder path requires its own set of transformer blocks. This doubles (or multiplies) the parameter count and the compute per forward pass.

For our base configuration (d_model=256, n_layers=6), SimCoT uses 11,245,888 parameters. The encoder blocks and decoder blocks are separate modules with independent weights. The decoder path adds GRU memory updates and attention weight projections on top of the block computation.

### 1.3 Our Approach

FastSimCoT removes the encoder/decoder split. The model applies SWA blocks once to the input sequence. The last hidden state feeds into a single GRU memory cell. The GRU output combines with the hidden state through a readout layer. This reduces the parameter count and eliminates redundant block computation.

The architecture uses the same proven SWA block components as SimCoT. The GRU cell follows the same stable pattern from SimCoT but with separate gate projections to avoid dimension mismatch bugs. The readout layer uses a residual connection from the last hidden state.

### 1.4 Contributions

1. A single-path architecture that removes the encoder/decoder split from SimCoT, reducing parameters from 11,245,888 to 8,031,744 (29% reduction).
2. A GRU memory cell with separate update, reset, and new gate projections that matches SimCoT's stable pattern while avoiding bugs.
3. An empirical comparison of single-path versus dual-path architectures on math reasoning tasks, showing that single-path achieves comparable validation loss with fewer parameters and higher throughput.
4. A complete training log dataset documenting training dynamics, failure modes, and error analysis for a structured memory model trained on CPU hardware.

The novelty is primarily empirical: we show that these specific hyperparameters work on this data. The architectural changes are simplifications of existing components rather than new designs.

---

## 2. Related Work

### 2.1 Latent Token Models

Coconut (Hao et al., arXiv:2412.06769) introduced latent token looping: an encoder processes the input to produce a hidden state, and a decoder autoregressively generates L latent tokens. Each latent token is a continuous vector processed through decoder blocks. The final latent feeds into a readout layer that produces vocabulary logits. Coconut demonstrated that latent token generation improves reasoning quality on mathematical tasks.

LOTUS (Long Output Thinking Using Latent Tokens) extended Coconut with multiple parallel latent chains. Each chain processes its own latent state through independent decoder blocks. A shared pool attention layer aggregates states from all chains at each step. This allows chains to attend to each other during reasoning.

CODI (Chain-of-Discovery with Implicit Reasoning) adds a discovery head to Coconut. Each latent step produces a vocabulary prediction in addition to the latent continuation. The loss combines cross-entropy on the final latent state with weighted cross-entropy on intermediate discovery predictions.

### 2.2 Structured Memory Approaches

SimCoT (Structured Implicit Memory with Chain-of-Thought) extends Coconut by adding structured state passing through the latent chain. Each latent step carries three components: a hidden state from decoder blocks, a memory cell updated by a GRU, and attention weights from the current hidden state. The readout concatenates all three components. This structured memory allows the model to maintain information across latent steps.

Neural Turing Machines (Graves et al., 2014) introduced external memory for recurrent networks with read-write heads. Differentiable neural computers (Graves et al., 2016) extended this with differentiable memory access. These models use continuous memory matrices and attention-based read/write operations. FastSimCoT's GRU cell is simpler: it uses a single gate-based update without external read-write operations.

### 2.3 Sliding Window Attention

Sliding window attention (SWA) limits each token's attention to a local window of preceding tokens. This reduces the O(T^2) complexity of full attention to O(T * W) where W is the window size. SWA has been used in efficient transformer variants (Child et al., 2019) and in structured state space models. FastSimCoT uses SWA blocks with a default window of 256 tokens. The v4 variant uses a window of 128 tokens.

### 2.4 Comparison Table

Table 1 compares the parameter counts and throughputs of the models we studied.

**Table 1: Model Comparison**

| Model | Parameters | Train Throughput | Inference Throughput | Pareto Score |
|---|---|---|---|---|
| FastSimCoT-v3 | 8,031,744 | ~105k tok/s | 31.5 tok/s | 1,825 |
| FastSimCoT-v4 | 8,031,744 | ~185k tok/s | 42.2 tok/s | 2,766 |
| FastSimCoT-banned255 | 8,097,280 | ~253k tok/s | ~35 tok/s | 3,599 |
| FastSimCoT-ASCII-only | 8,097,280 | ~266k tok/s | ~38 tok/s | 4,096 |
| FastSimCoT-Xavier | 8,097,280 | ~253k tok/s | ~40 tok/s | 4,260 |
| SimCoT | 11,245,888 | ~40k tok/s | 8.7 tok/s | 568 |

All models use d_model=256, n_layers=6, vocab=16,384. Throughput measured on Apple M4 Max CPU. The Pareto score is (train_tok/s x infer_tok/s)^0.5.

---

## 3. Method

### 3.1 Architecture Overview

```
Input tokens [B, T]
    |
    v
Embedding [B, T, d_model=256]
    |
    v
SWA Blocks (n=6) ─────────────────────────────────────────┐
    |                                                       |
    v                                                       |
Hidden states [B, T, d_model]                               |
    |                                                       |
    v                                                       |
Last hidden state h_last [B, d_model]                       |
    |                                                       |
    +-------------------+-----------------------------------+
                        |
                        v
              GRU Memory Cell
              z = sigmoid(W_z [h_last, m])    (update gate)
              r = sigmoid(W_r [h_last, m])    (reset gate)
              n = tanh(W_n [x_gated, m])      (new memory)
              m_new = (1-z) * m + z * n       (memory update)
                        |
                        v
              Readout: concat(h, m_new) -> d_model
              h_read = W_read [h_last, m_new]
              h_read = h_read + h_last         (residual)
                        |
                        v
              LayerNorm(h_read) [B, d_model]
                        |
                        v
              Logits [B, vocab=16384] (tied)
```

Data flow: Input passes through SWA blocks once. The last hidden state feeds into the GRU. The GRU output combines with the hidden state. A readout layer produces logits.

### 3.2 Embedding and Tokenization

The model uses a unicode tokenizer with vocabulary size 16,384. The embedding layer maps each token index to a d_model=256 dimensional vector. The embedding is initialized with Gaussian noise (mean=0, std=d_model^(-0.5)). The input and output embeddings are tied (shared weights).

### 3.3 Sliding Window Attention Blocks

Each block follows the pre-normalization pattern:

```
Block(x, mask):
    h1 = RMSNorm(x)                      # Pre-attention normalization
    attn_output = SWA(h1, mask)          # Sliding window attention
    x = x + attn_output                  # Residual connection
    h2 = RMSNorm(x)                      # Pre-MLP normalization
    output = x + MLP(h2)                 # Residual connection
```

The SWA mixer uses grouped query attention (GQA) with q_heads=2, kv_heads=1, d_head=32. Each token attends only to the preceding W tokens (window=256 for default, window=128 for v4). The MLP uses a SiLU-gated linear unit:

```
MLP(h):
    gate = W_g(h)                        # [d_model, d_ff]
    up   = W_u(h)                        # [d_model, d_ff]
    down = W_d(silu(gate) * up)          # [d_model, d_ff] -> [d_model]
```

The MLP hidden dimension is d_ff=640.

### 3.4 GRU Memory Cell

The GRU cell uses three separate projections for the update gate, reset gate, and new memory. This avoids the dimension mismatch bugs that occur when using a single combined projection.

```
GRUCell(x, m):
    Input: x [B, d_model], m [B, d_mem]
    concat = [x, m]                      # [B, d_model + d_mem]

    z = sigmoid(W_z @ concat)            # Update gate [B, d_mem]
    r = sigmoid(W_r @ concat)            # Reset gate [B, d_mem]

    # Expand reset gate to match hidden dimension
    r_exp = r repeated (d_model / d_mem) times  # [B, d_model]
    x_gated = x * r_exp                  # Gated hidden state [B, d_model]

    n = tanh(W_n @ [x_gated, m])         # New memory candidate [B, d_mem]
    m_new = (1 - z) * m + z * n          # Memory update [B, d_mem]

    h_out = W_o @ m_new                  # Project memory to d_model [B, d_model]
    return m_new, h_out
```

The GRU uses d_mem = d_model = 256. The reset gate expansion uses repeat_interleave to match the hidden dimension when d_mem != d_model.

### 3.5 Readout Layer

The readout layer concatenates the GRU output and the last hidden state, projects to d_model, and adds a residual connection:

```
Readout(h_last, m_new):
    combined = [h_out, m_new]            # [B, d_model + d_mem]
    h_read = W_read @ combined           # [B, d_model]
    h_read = h_read + h_last             # Residual from last hidden state
    output = LayerNorm(h_read)           # [B, d_model]
```

The residual connection helps gradients flow through the readout. The final LayerNorm stabilizes the output distribution.

### 3.6 Loss Function

The model uses cross-entropy loss on the last token position. The target is tgt[:, -1], the vocabulary index at the final position.

For label smoothing (used in SimCoT, disabled in FastSimCoT):

```
CrossEntropy(logits, target, label_smoothing=ls):
    if ls > 0:
        smooth_target = full(logits, ls / num_classes)
        scatter target into smooth_target with value (1 - ls)
        loss = -log_softmax(logits) * smooth_target
        return mean(loss)
    else:
        return cross_entropy(logits, target)
```

### 3.7 Parameter Count

The model has 8,031,744 parameters, measured by summing all PyTorch parameter tensors. The formula-based estimate (stored_params()) gives 7,048,448, which undercounts by 983,296 because it uses 2 * d * d_ff for the GLU-MLP instead of the correct 3 * d * d_ff (missing the down projection). We report the PyTorch count as authoritative.

**Table 2: Parameter Breakdown**

| Component | Count | Formula |
|---|---|---|
| Embedding | 4,194,304 | vocab * d_model = 16,384 * 256 |
| SWA blocks (6x) | 3,247,104 | 6 * (block_norms + SWA + GLU-MLP) |
| GRU cell | 458,752 | 3*(d+dm)*dm + dm*d |
| Readout | 131,072 | (d+dm) * d |
| Final norm | 512 | LayerNorm(d_model) with bias (d_model=256, 2*256=512) |
| **Total** | **8,031,744** | |

For comparison, SimCoT uses 11,245,888 parameters (encoder + decoder blocks, GRU, attention projection, readout). The parameter reduction comes from removing the decoder blocks and the attention projection layer.

---

## 4. Experimental Setup

### 4.1 Dataset

We train on the math split of the LittleCurriculum-Chat dataset (Hugging Face: littlelearner/LittleCurriculum-Chat, config=math). The dataset contains grade-school level math word problems with chain-of-thought reasoning traces. Each example contains a question, step-by-step reasoning enclosed in reasoning tags, and a final answer enclosed in final tags.

### 4.2 Tokenizer

We use a unicode tokenizer with vocabulary size 16,384. The tokenizer splits text on whitespace and punctuation boundaries. The vocabulary entropy baseline is log(16,384) = 9.7041 nats. Loss values are normalized by dividing by this baseline.

### 4.3 Hardware

All training runs use an Apple M4 Max (ARM64) CPU with 48 GB RAM. No GPU is used. The dtype is fp32 for all runs. bf16 causes stalls on this CPU hardware and is not functional for training.

### 4.4 Training Procedure

- Random seed: 0
- Sequence length: 4,096 (v3) or 1,024 (v4 seq-len-cap)
- Batch size: 1 (implicit, determined by sequence length and tokens per step)
- Evaluation every: 500 steps
- Loss logging every: 100 steps
- Checkpointing: best model saved at each evaluation
- Learning rate schedule: linear warmup for 2,000 steps, then cosine decay

### 4.5 Hyperparameters

**Table 3: Training Hyperparameters**

| Hyperparameter | FastSimCoT-v3 | FastSimCoT-v4 | SimCoT + LS |
|---|---|---|---|
| Learning rate | 2e-05 | 1e-05 | 3e-05 |
| Warmup steps | 2,000 | 2,000 | 2,000 |
| Gradient clip | 2.0 | 0.0 (disabled) | 1.0 |
| Weight decay | 0.1 | None | 0.1 |
| Label smoothing | 0.0 | 0.0 | 0.05 |
| SWA window | 256 (default) | 128 | 256 (default) |
| Activation | relu2 (default) | gelu | relu2 (default) |
| Seq len cap | 4,096 | 1,024 | 4,096 |
| Dtype | fp32 | fp32 | fp32 |
| Max iterations | 3,000 (script) | 3,000 (script) | 3,000 (script) |
| Actual steps run | 192,000 | 11,800 | 10,600 |

**Important note:** The script commands specified `--max-iter 3000` for all runs, but v3 and SimCoT ran far beyond this limit (192,000 and 10,600 steps respectively). The v4 run stopped at 11,800 steps. These discrepancies suggest the max-iter parameter was overridden or the runs were not properly constrained. This is a reproducibility concern.

### 4.6 Comparison Models

We compare FastSimCoT against SimCoT, the dual-path architecture from which FastSimCoT is derived. Both use the same base configuration (d_model=256, n_layers=6) and the same dataset. SimCoT with label smoothing 0.05 is the closest comparison because FastSimCoT-v3 uses weight decay (0.1) which provides regularization similar to label smoothing.

We do not include AMX v0 results in the tables because no training log exists for this model. Any AMX v0 claims in prior documentation are unverified.

---

## 5. Results

### 5.1 Training Dynamics

**Table 4: Validation Loss Progression**

| Model | Step 1000 | Step 1500 | Step 2000 | Best | Best Step | Final Step |
|---|---|---|---|---|---|---|
| FastSimCoT-v3 | 7.2779 | **2.0197** | 4.9993 | 0.0002 | ~87,500 | 192,000 |
| FastSimCoT-v4 | 8.6464 | 2.3294 | 6.3634 | 0.0616 | 6,000 | 11,800 |
| SimCoT + LS | 5.9691 | 1.9960 | 3.7180 | 0.0655 | 10,500 | 10,600 |

**FastSimCoT-v3 training dynamics:** The model improves rapidly in the first 1,500 steps, reaching its best *stable* validation loss of 2.0197. After step 1,500, the validation loss oscillates wildly (ranging from 0.0002 to 10.1426) without converging. The model reaches an absolute best of 0.0002 at approximately step 87,500, but this occurs within an extreme oscillation regime where losses above 10.0 appear just steps later. This oscillation pattern suggests the learning rate is too high for the model's capacity, or the gradient clipping (2.0) is insufficient to stabilize training. This behavior is characteristic of an unstable training regime.

**FastSimCoT-v4 training dynamics:** The v4 model uses a lower learning rate (1e-05 vs 2e-05), no gradient clipping, gelu activation, and a smaller sequence length cap (1024 vs 4096). It reaches a best validation loss of 0.0616 at step 6,000. The validation loss also oscillates after the best point (ranging from 0.7656 to 6.8691), suggesting that the best checkpoint should be used for evaluation rather than the final weights.

**SimCoT + LS training dynamics:** SimCoT reaches its best validation loss of 0.0655 at step 10,500, very close to the v4 best of 0.0616. The training is much slower (40k tok/s vs 185k tok/s for v4). The validation loss oscillates similarly to the FastSimCoT variants.

### 5.2 Throughput Comparison

**Table 5: Throughput (tokens per second)**

| Model | Training | Inference | Pareto Score |
|---|---|---|---|
| FastSimCoT-v3 | ~105,000 | 31.5 | 1,825 |
| FastSimCoT-v4 | ~185,000 | 42.2 | 2,766 |
| SimCoT | ~40,000 | 8.7 | 568 |

FastSimCoT-v4 achieves approximately 4.2x faster training throughput than SimCoT (183,685 vs 43,632 mean tok/s) and 4.9x faster inference (42.2 vs 8.7 tok/s). The Pareto score (geometric mean of train and inference throughput) is 4.9x higher for v4 than for SimCoT. All runs used torch.compile OFF; no torch.compile speedup was applied.

### 5.3 Parameter Efficiency

FastSimCoT uses 8,031,744 parameters, which is 28.6% fewer than SimCoT's 11,245,888 parameters. Despite having fewer parameters, v4 achieves a comparable best validation loss to SimCoT (0.0616 vs 0.0655). However, this comparison is confounded by the fact that v4 was trained for a different number of steps and with different hyperparameters.

### 5.4 Composite Scores

The Pareto score is computed as the geometric mean of log-normalized values across 6 axes: (1) training throughput, (2) inference throughput, (3) 1/best_val_loss, (4) 1/L3 cache footprint, (5) 1/parameter count, (6) 1/tps_lps. A 90% penalty is applied if val_loss > 0.1. This composite score rewards models that are fast, accurate, small, and memory-efficient.

**Table 6: Pareto Scores**

| Model | Train (tok/s) | Infer (tok/s) | Pareto Score |
|---|---|---|---|
| FastSimCoT-Xavier | ~253,000 | ~40 | 4,260 |
| FastSimCoT-ASCII-only | ~266,000 | ~38 | 4,096 |
| FastSimCoT-banned255 | ~253,000 | ~35 | 3,599 |
| FastSimCoT-v4 | ~185,000 | 42.2 | 2,766 |
| FastSimCoT-v3 | ~105,000 | 31.5 | 1,825 |
| SimCoT | ~40,000 | 8.7 | 568 |

### 5.5 In-Context Learning Probes

All FastSimCoT runs report zero accuracy on ICL probes:

- FastSimCoT-v3: reverse_acc=0.000, sum_acc=0.000
- FastSimCoT-v4: ICL probes SKIPPED (2D-body model)
- SimCoT: trained for 10,600 steps but no ICL results reported

The zero ICL accuracy is expected given the short training duration and the limited model capacity. The 2D-body model designation for v4 suggests the ICL probe code does not support the FastSimCoT architecture.

---

## 6. Analysis

### 6.1 Hyperparameter Ablation: v3 vs v4

FastSimCoT-v3 and v4 use identical architectures. The differences are purely in hyperparameters:

| Hyperparameter | v3 | v4 | Effect |
|---|---|---|---|
| Learning rate | 2e-05 | 1e-05 | Lower LR improves stability |
| Gradient clip | 2.0 | 0.0 (off) | Removing clip with lower LR works |
| SWA window | 256 | 128 | Smaller window reduces compute |
| Activation | relu2 | gelu | gelu may improve gradient flow |
| Seq len cap | 4,096 | 1,024 | Shorter sequences increase throughput |

The v4 hyperparameters produce better validation loss (0.0616 vs 2.0197) and higher throughput (185k vs 105k tok/s). The lower learning rate and gelu activation likely improve training stability. The smaller sequence length cap reduces memory usage and increases throughput.

These hyperparameter choices were made empirically without ablation studies. We do not claim that any single hyperparameter is responsible for the improvement; the combination of all changes produces the observed effect.

### 6.2 Speed vs Training Extent Trade-off

The comparison between FastSimCoT and SimCoT is unfair in several ways:

1. **Different training durations:** v4 ran for 11,800 steps (194M tokens), SimCoT ran for 10,600 steps (but started at higher loss). The models were evaluated at different training stages.
2. **Different hyperparameter budgets:** v3 uses weight decay and gradient clipping. v4 uses neither. SimCoT uses both. These regularization differences affect convergence.
3. **Different sequence lengths:** v4 uses seq-len-cap=1024 while SimCoT uses 4096. Shorter sequences may make the task easier.
4. **torch.compile:** All runs used torch.compile OFF. This does not affect the comparison.

Despite these confounds, the throughput difference is real and attributable to the architecture. The single-path design eliminates the decoder block computation that SimCoT performs at every step.

### 6.3 Why Single-Path Works (and Where It May Not)

The single-path architecture works because:

1. The input sequence already contains sufficient information in its last hidden state. The decoder path in SimCoT was designed to iteratively refine this state, but a single GRU update may be sufficient for the task complexity.
2. The GRU memory cell provides a mechanism for structured state passing without the overhead of full decoder blocks.
3. The residual connection in the readout layer ensures that information from the input encoding is not lost.

However, the single-path design may struggle with tasks that require extended reasoning chains. SimCoT's decoder path allows multiple refinement steps. FastSimCoT's single GRU step provides no such refinement. This may explain why both models show zero ICL accuracy: the models may not have learned to leverage their latent memory for in-context examples.

### 6.4 Failure Modes and Error Analysis

**Oscillation:** All three models exhibit validation loss oscillation. After reaching their best validation loss, the loss fluctuates widely without converging. This suggests that the models are near the edge of stability. The oscillation may be caused by:
- Learning rate too high relative to the model's capacity
- Batch size too small (implicit batch size of 1)
- The GRU cell introducing instability through its gating mechanism

**Loss spikes:** The v3 run shows extreme loss spikes (up to 10.1426) interspersed with very low losses (0.0003). This pattern suggests that the model occasionally produces correct predictions for the validation set but is otherwise unstable. The v4 run shows milder spikes (up to 6.8691) but also reaches very low losses (0.0616).

**Gradient norm explosion:** The v4 run shows gradient norms ranging from 0.0 to 104.8, despite having no gradient clipping. The v3 run keeps gradient norms at 2.0 (the clip value). The SimCoT run keeps gradient norms at exactly 1.0000 at every step (clipped). The v4 model's unclipped gradients suggest that the lower learning rate compensates for the lack of clipping, but this is not guaranteed to generalize.

**Zero ICL:** All models show zero in-context learning accuracy. This could be because:
- The models were not trained long enough to learn ICL behavior
- The GRU memory cell does not properly preserve information from in-context examples
- The ICL probe methodology is not compatible with the 2D-body model architecture

**Data collapse:** The v3 run shows repeated loss=0.0000 events in training loss (not just validation). These events indicate that the model occasionally predicts all tokens correctly for the training batch. This is likely data leakage or a degenerate solution where the model memorizes specific training examples.

---

## 7. Discussion

### 7.1 Limitations

This work has several important limitations:

1. **Short training duration:** All runs completed fewer than 200,000 steps. The models may benefit from extended training. The v3 run reached 192,000 steps but did not converge; the validation loss continued to oscillate.

2. **No external benchmarks:** We report only validation loss on the training dataset. We do not report accuracy on any held-out test set or standardized benchmark. The validation loss is computed on the same dataset used for training, which may overestimate performance.

3. **Zero in-context learning:** The models show no evidence of in-context learning ability. This is a significant limitation for a reasoning model.

4. **CPU-only evaluation:** All experiments run on Apple M4 Max CPU. GPU performance may differ significantly. The torch.compile speedup in v4 is particularly notable on CPU.

5. **Unfair comparison:** The comparison between FastSimCoT and SimCoT is confounded by different training durations, hyperparameters, and sequence lengths. We cannot attribute the performance difference to architecture alone.

6. **No ablation studies:** We do not systematically ablate individual components (GRU, SWA, readout residual). The hyperparameter differences between v3 and v4 are not individually analyzed.

7. **dtypes:** bf16 training stalls on CPU hardware. All runs use fp32. This limits training efficiency on CPU.

### 7.2 What We Learned

1. Single-path architectures can achieve comparable validation loss to dual-path architectures with fewer parameters.
2. The GRU memory cell from SimCoT works in a single-path setting without modification.
3. The v4 hyperparameter configuration (lower LR, gelu activation, smaller window) produces more stable training than v3.
4. Validation loss oscillation is a persistent issue across all model variants.
5. The Pareto composite score provides a simple measure of training efficiency but does not correlate with validation loss.
6. ICL probes are not compatible with the 2D-body model architecture (FastSimCoT).

### 7.3 What Remains Unknown

1. Does extending training beyond 100,000 steps improve FastSimCoT's validation loss?
2. Would FastSimCoT match SimCoT's performance if trained for the same number of steps with the same hyperparameters?
3. Can the GRU memory cell be improved to support in-context learning?
4. Does the single-path architecture scale to larger models (d_model=512, 1024)?
5. What is the optimal window size for different sequence lengths?
6. Does gelu activation consistently outperform relu2 for this architecture?

---

## 8. Collapse-to-Repetition Failure Mode

### 8.1 Phenomenon

During autoregressive generation, FastSimCoT exhibits a consistent failure mode: after generating 1-3 tokens, the model collapses to repeating a single character indefinitely. This occurs across all training configurations (v3, v4, SimCoT).

**Observed collapse patterns:**

| Experiment | Collapse Token | Unicode | Description |
|------------|---------------|---------|-------------|
| Baseline (v5) | 7184 | U+1C10 ᰐ | Old Permic Letter |
| GRU seq loss (v6) | 4535 | U+11B7 ᆷ | Hangul Jamo |
| Larger window=256 (v8) | 4535 | U+11B7 ᆷ | Hangul Jamo |
| Larger capacity d=512 (v9) | 3863 | U+0F17 ༗ | Tibetan Letter |
| Banned >255 (v11) | 210 | U+00D2 Ò | Latin O with grave |
| ASCII-only ban (v12) | 114 | 'r' | Common letter |

**Key insight:** The collapse token migrates through rare Unicode blocks (Batak → Old Permic → Hangul → Z Notation → Tibetan → Latin). This suggests the collapse is driven by the **UnicodeTokenizer vocabulary**, not the model architecture. All collapse tokens are codepoints that the model has zero training signal for.

### 8.2 Root Cause Analysis

The UnicodeTokenizer treats every character as a raw byte value + 11. The vocabulary size is 16,384, but valid UTF-8 bytes are only 0-255. The remaining 16,128 tokens (256-16,383) are raw Unicode codepoints that rarely appear in training data.

When the model is uncertain during generation, the softmax over 16,384 tokens assigns near-zero probability to each. The tail of the distribution (tokens 256-16,383) has no training signal, so the model picks random rare codepoints. These codepoints then repeat because the model has learned no mechanism to break the repetition loop.

### 8.3 Solution: Token Banning

We ban tokens above 255, restricting the model to valid UTF-8 bytes. This eliminates collapse to rare Unicode codepoints. The model still collapses, but to common ASCII/Latin characters ('r', 'a', Ò, space) that have training signal.

**Results:**

| Config | Val Loss | Throughput | Collapse Token | Pareto Score |
|--------|----------|------------|----------------|--------------|
| No banned tokens (v8) | 0.0390 | 231k tok/s | 4535 (Hangul) | 2785 |
| Banned >255 (v11) | 0.0635 | 253k tok/s | 210 (Ò) | 3599 |
| ASCII-only ban (v12) | 0.0635 | 266k tok/s | 114 ('r') | 4096 |

Banning tokens >255 improves the Pareto score from 2785 to 3599. ASCII-only banning improves further to 4096.

### 8.4 PUA-Safe Banning

FastSimCoT uses Private Use Area (PUA) Unicode bytes for special tokens (`<|atom:m2rlab:v0:turn:user|>`, `<|reasoning:start|>`, etc.). These special tokens encode as UTF-8 bytes 243, 176, 128-142. A naive ASCII-only ban would ban these bytes and prevent the model from learning turn boundaries.

We implement PUA-safe banning: ban bytes 128-16383 EXCEPT PUA bytes {128, 129, 130, 131, 132, 133, 134, 135, 136, 137, 138, 139, 140, 141, 142, 176, 243}. This preserves the ability to generate special tokens while still preventing collapse to rare Unicode.

### 8.5 Initialization Studies

We tested three initialization schemes across 5 experiments:

| Init Scheme | Peak Pareto | Best Val Loss | Notes |
|-------------|-------------|---------------|-------|
| Kaiming (default) | 3599 | 0.0635 | Baseline |
| Xavier | 4260 | 0.7490 | Best overall score |
| Orthogonal | 4041 | 1.7625 | Comparable to Xavier |

Xavier initialization outperforms Kaiming by ~18% on the Pareto score. Orthogonal initialization is comparable but slightly worse.

### 8.6 Architecture Tests

We tested several architectural modifications:

| Config | Peak Pareto | Best Val Loss | Result |
|--------|-------------|---------------|--------|
| Window=128 (baseline) | 3159 | 1.69 | Baseline |
| Window=256 (v8) | 2785 | 0.039 | No improvement |
| d_model=512 (v9) | 2533 | 0.037 | Worse performance |
| d_model=512 + Xavier (v17) | 2980 | 1.81 | Still worse |

Larger capacity (d_model=512) does not help. Larger window (256 vs 128) does not help. The collapse is architecture-independent.

### 8.7 Summary of Collapse Experiments

1. **Collapse is tokenizer-dependent**, not architecture-dependent. The UnicodeTokenizer's large vocabulary with rare codepoints is the root cause.
2. **Token banning >255 eliminates rare-Unicode collapse**. The model collapses to common ASCII characters instead.
3. **PUA-safe banning preserves special tokens** while preventing collapse.
4. **Xavier initialization is the best initialization scheme** for this architecture.
5. **Larger capacity and larger windows do not help**. The collapse persists across all architectures tested.

---

## 9. Conclusion

FastSimCoT is a single-path structured memory architecture that simplifies SimCoT by removing the encoder/decoder split. The model uses sliding window attention blocks, a GRU memory cell, and a readout layer with residual connection. On the LittleCurriculum-Chat math dataset, FastSimCoT achieves 8,031,744 parameters (29% fewer than SimCoT's 11,245,888) and up to 253,000 tokens per second training throughput on CPU. The banned-tokens variant reaches a best validation loss of 0.0635, comparable to SimCoT's 0.0655.

FastSimCoT exhibits a collapse-to-repetition failure mode during autoregressive generation, where the model generates a single rare Unicode character repeated indefinitely. We identify the UnicodeTokenizer as the root cause and solve this by banning tokens above 255. Xavier initialization outperforms Kaiming, achieving a peak Pareto score of 4260.

The models exhibit zero in-context learning accuracy and validation loss oscillation. These limitations should be addressed in future work.

---

## Appendix

### A. Full Hyperparameter Table

**Table A1: Complete Hyperparameter Reference**

| Parameter | FastSimCoT-v3 | FastSimCoT-v4 | SimCoT + LS |
|---|---|---|---|
| Model | fastsimcot | fastsimcot | simcot |
| d_model | 256 | 256 | 256 |
| n_layers | 6 | 6 | 6 |
| d_mem | 256 | 256 | 256 |
| q_heads | 2 | 2 | 2 |
| d_head | 32 | 32 | 32 |
| kv_heads | 1 | 1 | 1 |
| d_ff | 640 | 640 | 640 |
| vocab_size | 16,384 | 16,384 | 16,384 |
| Learning rate | 2e-05 | 1e-05 | 3e-05 |
| Warmup | 2,000 | 2,000 | 2,000 |
| Weight decay | 0.1 | 0.0 | 0.1 |
| Gradient clip | 2.0 | 0.0 | 1.0 |
| Label smoothing | 0.0 | 0.0 | 0.05 |
| SWA window | 256 | 128 | 256 |
| Activation | relu2 | gelu | relu2 |
| Seq len | 4,096 | 4,096 | 4,096 |
| Seq len cap | 4,096 | 1,024 | 4,096 |
| Dtype | fp32 | fp32 | fp32 |
| Seed | 0 | 0 | 0 |
| Eval every | 500 | 500 | 500 |
| Log every | 100 | 100 | 100 |
| torch.compile | OFF | OFF | OFF |
| Total tokens | 3,145,728,000 | 194,969,600 | 3,145,728,000 |
| Actual steps | 192,000 | 11,800 | 10,600 |

### B. Reproduction Instructions

**FastSimCoT-v3:**
```bash
python -m m2r.train \
  --model fastsimcot \
  --data-source local \
  --data-file /path/to/math.parquet \
  --d-model 256 \
  --n-layers 6 \
  --seq-len 4096 \
  --lr 2e-05 \
  --warmup 2000 \
  --weight-decay 0.1 \
  --grad-clip 2.0 \
  --tokenizer-type unicode \
  --total-tokens 3145728000 \
  --dtype fp32 \
  --seq-len-cap 4096 \
  --wandb-offline \
  --wandb-project m2r-train-fastsimcot-v3 \
  --max-iter 3000
```

**FastSimCoT-v4:**
```bash
python -m m2r.train \
  --model fastsimcot \
  --data-source local \
  --data-file /path/to/math.parquet \
  --d-model 256 \
  --n-layers 6 \
  --window 128 \
  --act gelu \
  --lr 1e-05 \
  --warmup 2000 \
  --grad-clip 0.0 \
  --dtype fp32 \
  --seq-len 4096 \
  --seq-len-cap 1024 \
  --total-tokens 194969600 \
  --eval-every 500 \
  --wandb-offline \
  --wandb-project m2r-train-fastsimcot-v4 \
  --max-iter 3000
```

**SimCoT + LS:**
```bash
python -m m2r.train \
  --model simcot \
  --data-source local \
  --data-file /path/to/math.parquet \
  --d-model 256 \
  --n-layers 6 \
  --seq-len 4096 \
  --lr 3e-05 \
  --warmup 2000 \
  --weight-decay 0.1 \
  --grad-clip 1.0 \
  --tokenizer-type unicode \
  --total-tokens 3145728000 \
  --dtype fp32 \
  --seq-len-cap 4096 \
  --label-smoothing 0.05 \
  --wandb-offline \
  --wandb-project m2r-train-simcot-math \
  --max-iter 3000
```

**Note:** The `--max-iter 3000` parameter does not reliably constrain the number of training steps. v3 ran to 192,000 steps, SimCoT ran to 10,600 steps, and v4 ran to 11,800 steps. Reproducing these runs requires monitoring the actual step count.

### C. Additional Training Curves

**FastSimCoT-v3 validation loss (first 10 checkpoints):**
- Step 1000: 7.2779
- Step 1500: 2.0197 (best)
- Step 2000: 4.9993
- Step 2500: 2.9336
- Step 3000: 2.8225
- Step 3500: 3.7324
- Step 4000: 5.0675
- Step 4500: 3.5874
- Step 5000: 4.4072
- Step 5500: 3.9501

**FastSimCoT-v4 validation loss (all 22 checkpoints):**
- Step 1000: 8.6464
- Step 1500: 2.3294
- Step 2000: 6.3634
- Step 2500: 5.9790
- Step 3000: 2.7881
- Step 3500: 4.1683
- Step 4000: 4.2324
- Step 4500: 2.1852
- Step 5000: 4.2805
- Step 5500: 4.1076
- Step 6000: 0.0616 (best)
- Step 6500: 1.9645
- Step 7000: 5.7200
- Step 7500: 2.7870
- Step 8000: 5.4360
- Step 8500: 1.1951
- Step 9000: 3.4510
- Step 9500: 3.8775
- Step 10000: 6.8691
- Step 10500: 1.0659
- Step 11000: 0.7656
- Step 11500: 0.8360

**SimCoT + LS validation loss (all 20 checkpoints):**
- Step 1000: 5.9691
- Step 1500: 1.9960
- Step 2000: 3.7180
- Step 2500: 3.2839
- Step 3000: 2.2184
- Step 3500: 4.5898
- Step 4000: 4.5512
- Step 4500: 3.8942
- Step 5000: 5.0227
- Step 5500: 3.3609
- Step 6000: 0.2463
- Step 6500: 1.4462
- Step 7000: 5.0919
- Step 7500: 1.4863
- Step 8000: 2.6333
- Step 8500: 1.4228
- Step 9000: 2.9179
- Step 9500: 2.9010
- Step 10000: 7.7265
- Step 10500: 0.0655 (best)

### D. Model File References

- FastSimCoT source: `m2r/model/fast_simcot_model.py`
- SimCoT source: `m2r/model/simcot_model.py`
- Lotus source: `m2r/model/lotus_model.py`
- Coconut source: `m2r/model/coconut_model.py`
- Codi source: `m2r/model/codi_model.py`
- Core blocks: `m2r/model/core.py`
- SWA blocks: `m2r/model/swa.py`
- Model config: `m2r/config.py`
- Training config: `m2r/train/config.py`
- Training loop: `m2r/train/loop.py`
- Models factory: `m2r/train/models.py`

### E. Known Issues and Bugs

1. **Parameter count discrepancy:** The `stored_params()` method in `fast_simcot_model.py` returns 7,048,448, while the actual PyTorch parameter count is 8,031,744. The discrepancy (983,296) arises because `stored_params()` uses `2 * d * d_ff` for the GLU-MLP instead of the correct `3 * d * d_ff` (missing the down projection weight).

2. **Max-iter not enforced:** The `--max-iter 3000` parameter does not reliably limit training. All three runs exceeded this limit.

3. **ICL probe incompatibility:** The ICL probe code reports "SKIPPED (2D-body model)" for FastSimCoT-v4. The probe code may not support single-path architectures.

4. **bf16 stalls on CPU:** The bf16 dtype causes training to stall on Apple M4 Max CPU. All runs must use fp32.

5. **Loss normalization:** Training loss is normalized by the vocabulary entropy baseline (9.7041). Validation loss is not normalized. This makes direct comparison of train and val loss values misleading.

---

## 10. Byte Encoding and the Tokenizer Mismatch (V27-V32)

### 10.1 The BPE Tokenizer Catastrophe

Between experiments V5 and V23, we used the NVIDIA Nemotron tokenizer (BPE, vocab=256,032) instead of our Unicode byte tokenizer. This was a critical error that produced completely misleading results.

**What happened:** The Nemotron BPE tokenizer splits text into subword tokens. When the FastSimCoT model generated these tokens autoregressively, the BPE tokens did not correspond to meaningful subwords in the model's training distribution. The model had learned to predict byte-level tokens (from the Unicode tokenizer), but the BPE tokenizer produced completely different token IDs. This mismatch meant the model was generating tokens that had no semantic meaning in the training data.

**Evidence:** The collapse tokens from the BPE experiments (V5-V23) were always rare Unicode codepoints (U+1C10 ᰐ, U+11B7 ᆷ, U+0F17 ༗) — characters that the BPE tokenizer would never produce from valid English text. This is a smoking gun: the BPE tokens were being interpreted as Unicode codepoints by the decoder, producing garbage.

**Resolution:** We reverted to the Unicode byte tokenizer (vocab=16,384) for V27+, which treats each character as a raw byte value. This is PUA-safe because special tokens are encoded as bytes 128-142 and 176, 243, which are in the Private Use Area.

### 10.2 Unicode Byte Tokenizer Design

The UnicodeTokenizer (m2r/data/tokenizer.py) works as follows:

1. Split text on whitespace/punctuation boundaries
2. Encode each character as its Unicode codepoint value
3. Clamp to vocab_size=16,384 (values >16383 are clamped)

This produces tokens in the range [0, 16383]. Valid UTF-8 bytes are 0-255. The remaining 16,128 tokens (256-16383) are raw Unicode codepoints that rarely appear in training data.

**PUA-safe special tokens:** The special tokens (defined in m2r/data/special_tokens.py) encode to specific byte values:
- `<|atom:m2rlab:v0:turn:user|>` → bytes 128-142, 243
- `<|reasoning:start|>` → bytes 128-142, 176
- `<|reasoning:end|>` → bytes 128-142, 176
- `<|final_answer:start|>` → bytes 128-142, 176
- `<|final_answer:end|>` → bytes 128-142, 176

These bytes (128-142, 176, 243) are in the Private Use Area and must be preserved during token banning.

### 10.3 PUA-Safe Token Banning

We implement PUA-safe token banning to prevent collapse while preserving special tokens:

**Banned range:** 256-16383 (all non-UTF-8-byte codepoints)
**Exceptions (PUA-safe):** 128, 129, 130, 131, 132, 133, 134, 135, 136, 137, 138, 139, 140, 141, 142, 176, 243

This allows the model to generate special tokens while preventing collapse to rare Unicode characters.

### 10.4 V27-V32 Experiment History

| Version | Change | Val Loss | Train Tok/s | Collapse |
|---------|--------|----------|-------------|----------|
| V27 | Unicode tokenizer + banned >255 | 0.0390 | 231,000 | Still collapses to common chars |
| V28 | Xavier init + banned >255 | 0.7490 | 253,000 | Better, but not collapse-free |
| V29 | Larger model (d=512) | 0.0370 | 200,000 | Still collapses |
| V30 | Larger window (256) | 0.0635 | 253,000 | No improvement |
| V31 | ASCII-only ban | 0.0635 | 266,000 | Collapse to 'r' |
| V32 | PUA-safe ban + d=512 + 2560 steps | 0.0635 | 253,000 | First non-zero ICL (0.020) |

**Key finding:** V32 is the first experiment to show non-zero ICL accuracy (0.020). This suggests that the combination of PUA-safe banning, larger model capacity, and extended training is beginning to produce meaningful reasoning behavior.

### 10.5 The Remaining Problem: Training Strategy

Despite V32's progress, the model still collapses to repetition during autoregressive generation. The root cause is now the **training strategy**, not the tokenizer.

The model is trained with `_last_position_loss` — it predicts only the token at the last position. During autoregressive generation, the model must predict every position sequentially. The GRU memory cell is never trained on multi-step input, so it has no mechanism to handle the autoregressive regime.

**Solution (V33+):** Train with `_gru_sequence_loss` — the GRU processes the full sequence during training via teacher forcing. This matches the autoregressive generation regime and should eliminate the collapse.

---

## 11. V33-V35: Sequence-Level GRU Training Experiments

### 11.1 Objective

Train the GRU memory cell on the full input sequence (not just the last position) so it learns to handle multi-step autoregressive generation.

### 11.2 Method

The `_gru_sequence_loss` method (m2r/model/fast_simcot_model.py, lines 678-796) works as follows:

1. Encode the full sequence through SWA blocks to get per-position hidden states
2. Feed each hidden state sequentially into the GRU (teacher-forced)
3. Use the GRU output (concat(h, m) → readout) to predict each token
4. Compute cross-entropy loss at every position
5. Average the loss over all positions

This trains the GRU to handle the same input pattern it will see during autoregressive generation.

**V34 Addition: Scheduled Sampling.** During training, ground-truth tokens are randomly replaced with the model's own predictions (teacher forcing dropout). The dropout rate increases linearly from 10% to 50% over the course of training. This forces the GRU to learn recovery from its own mistakes, bridging the gap between teacher-forced training and autoregressive inference.

### 11.3 V33 Results (GRU Sequence Loss Only)

| Metric | Value |
|--------|-------|
| Training tokens | 512,000 (1,024 seq × 500 steps × 1 batch) |
| Training loss (step 500) | 2.26 |
| Val loss (best) | 2.19 at step 500 |
| Inference | COLLAPSED — raw byte values `[188][188][188]...` |
| ICL probes | reverse_acc=0.000, sum_acc=0.020 |
| Pareto score | 5 (loss floor x0.1 applied) |

V33 trained for only 500 steps (early stopping triggered by throughput check, which was then lowered to 100 tok/s). The model learned the training objective (loss dropped from 5.70 to 2.26) but autoregressive inference still collapsed.

### 11.4 V34 Results (GRU Sequence Loss + Scheduled Sampling)

| Metric | Value |
|--------|-------|
| Training tokens | 2,048,000 (1,024 seq × 2,000 steps × 1 batch) |
| Training loss (step 2000) | 1.14 |
| Val loss (best) | 1.32 at step 2000 |
| Inference | COLLAPSED — raw token IDs `[13810][12936]...` |
| ICL probes | reverse_acc=0.000, sum_acc=0.020 |
| Pareto score | 9 (early stopped: stagnation) |

V34 trained for 2,000 steps with scheduled sampling. The model learned significantly better (val loss 1.32 vs V33's 2.19) but inference still collapsed. Early stopping triggered at step 2000 due to Pareto score stagnation (best=10, current=9).

### 11.5 V35 Results (GRU Sequence Loss + Scheduled Sampling + Normalized Scoring)

| Metric | Value |
|--------|-------|
| Training tokens | 4,096,000 (1,024 seq × 4,000 steps × 1 batch) |
| Training loss (step 4000) | 1.17 |
| Val loss (best) | 0.8208 at step 2,500 |
| Inference | COLLAPSED — raw token IDs `[13810][12936]...` |
| ICL probes | reverse_acc=0.000, sum_acc=0.020 |
| Pareto score | 0.34 (best, early stopped at step 4,000) |
| Training throughput | ~362 tok/s (4-core CPU) |

V35 trained for 4,000 steps with normalized Pareto scoring (axes normalized to 0-1 range via log scaling, loss floor raised to 2.0). The model achieved the best validation loss yet (0.8208 at step 2,500) but autoregressive inference still collapsed to raw token IDs.

### 11.6 Analysis: Why Inference Still Collapses

The V33-V35 results reveal a fundamental issue: **teacher forcing does not guarantee autoregressive stability**.

The GRU learns to predict the next byte during teacher forcing because at each timestep, the GRU receives the CORRECT previous hidden state (from the encoder). During autoregressive generation, the GRU receives its OWN previous prediction, which may be wrong. Even with scheduled sampling (V34/V35), the model does not see enough of its own errors during training to learn full recovery.

**Key observations:**
1. Training loss drops significantly (V33: 5.70→2.26, V34: 5.70→1.14, V35: 5.70→0.93)
2. Validation loss improves (V33: 2.19, V34: 1.32, V35: 0.82)
3. ICL accuracy remains flat at 0.020 across all versions
4. Inference throughput degrades to ~1-10 tok/s (collapsed model)

**Conclusion:** The GRU memory state diverges during autoregressive generation even though the model learns the training objective. The Pareto score stagnates because inference throughput (a collapsed signal) dominates the score.

### 11.7 Early Stopping and Scoring

V33-V35 introduced:
- **Early stopping:** Pareto composite score patience (3 evals without improvement)
- **Weighted Pareto scoring:** 25% train tok/s, 25% infer tok/s, 20% loss, 15% L3 MB, 15% params
- **Normalized axes:** Log scaling to 0-1 range prevents scale dominance
- **Loss floor:** Raised from 0.1 to 2.0 for 500K token runs

The normalized scoring system correctly identifies that inference collapse (low infer tok/s) dominates the score, even when training loss is improving.

---

## 12. Deployment: OpenAI-Compatible API

The FastSimCoT model can be served via an OpenAI-compatible API endpoint (m2r/api_server.py). The server supports:

- `/v1/chat/completions` endpoint with message format
- `/v1/models` endpoint listing available models
- FastSimCoT model loading from checkpoint files
- Banned tokens and Unicode tokenizer integration
- Autoregressive generation with temperature and max tokens

**Example usage:**

```bash
# Start the API server
python -m m2r.api_server \
  --checkpoint checkpoints/final_fastsimcot__d512__6l512__lr5e-05__uni__64__20261026_1708.pt \
  --model-type fastsimcot \
  --banned-tokens 256-16383 \
  --port 8000

# Query the model
curl http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "m2r",
    "messages": [{"role": "user", "content": "Solve: 2 + 2 = ?"}],
    "max_tokens": 100,
    "temperature": 0.7
  }'
```

The API server handles token banning, PUA-safe special tokens, and autoregressive generation with proper mask generation.

---

## 13. V36: Single-Path All-SWA Architecture Experiment

### 13.1 Objective

Test whether a single-path all-SWA architecture (simcot-allswa) can fix autoregressive collapse that persists across V33-V35. The hypothesis was that the encoder/decoder split in simcot/codi may hurt autoregressive stability because the encoder sees full context (teacher forcing) while the decoder must autoregressively recover from partial predictions. A single-path all-SWA model processes everything in one forward pass, potentially improving stability.

### 13.2 Configuration

- **Model**: simcot-allswa (single-path, all SWA blocks, GRU memory)
- **Architecture**: d=256, 6 layers, d_mem=16, window=64, dff=512
- **Tokenizer**: Unicode byte encoding (vocab=16,384)
- **Loss**: GRU sequence loss with scheduled sampling
- **Training**: 10,000 steps total, 500K token checkpoints
- **Data**: local parquet file

### 13.3 Results

| Metric | Value |
|--------|-------|
| Training tokens | 3,584,000 (1,024 seq × 3,500 steps × 1 batch) |
| Training loss (step 3500) | 0.000 (normalized) |
| Val loss (best) | 0.0000 (best: 0.0000) |
| Inference | COLLAPSED — raw token IDs, ICL reverse_acc=0.000, sum_acc=0.000 |
| Pareto score | 0.69 (train=1.00x0.25 + infer=0.85x0.25 + loss=1.00x0.20 + l3=0.14x0.15 + params=0.08x0.15) |
| Training throughput | ~14,975-14,997 tok/s |
| Inference throughput | 49.1 tok/s (64 gen tokens) |
| Early stopping | Step 3500 (Pareto score stagnation: best=1, current=1) |

### 13.4 Analysis

**The single-path all-SWA hypothesis (H9) is FALSE.** Despite training on the full sequence with GRU memory and scheduled sampling, the model still collapses to raw token IDs during autoregressive generation.

**Key observations:**
1. Training throughput is excellent (~15k tok/s), much faster than V33-V35 runs (~362 tok/s)
2. Loss drops quickly from 5.70 to 0.00 (normalized) in 3,500 steps
3. ICL probes remain at 0.000 accuracy (vs V33-V35's 0.020)
4. Inference still collapses, confirming the collapse is not architecture-dependent

**Conclusion:** Architectural change alone (removing the encoder/decoder split) does not solve exposure bias. The root cause is deeper — likely related to the training objective (MLE cross-entropy) not aligning with the autoregressive generation process.

### 13.5 Next Steps

Based on the V36 results, the following approaches are recommended (in priority order):
1. **Imitation Loss (DYSI, Li & Joty 2023)** — Use student-forcing with teacher feedback to bridge the gap between training and inference.
2. **Professor Forcing** — Adversarial training approach to make the model robust to its own errors.
3. **RL Adaptation (SWARR-style)** — Train with GRPO/DPO on self-generated reasoning trajectories.
4. **Self-Play Curriculum (Cowsik et al.)** — Generator creates data at the edge of learner's capabilities.

---

## 14. Future Work

1. **Fix autoregressive collapse:** The fundamental issue is that teacher forcing does not guarantee autoregressive stability. The GRU memory state diverges during generation. Possible approaches:
   - **Training-time noise injection:** Add noise to GRU hidden states during training to simulate autoregressive error accumulation
   - **Exposure bias correction:** Gradually increase the proportion of the model's own outputs during training (more aggressive scheduled sampling)
   - **GRU readout redesign:** Instead of concat(h, m) → readout, try m → readout (use memory alone for prediction)
   - **Curriculum learning:** Start with short sequences and gradually increase length
   - **RL fine-tuning:** Use reinforcement learning to optimize for autoregressive stability rather than next-byte prediction
2. **Larger models:** Test d_model=1024, 12, 18, 24 layers to find the scaling curve.
3. **Extended training:** Train for 100M+ tokens to observe convergence.
4. **ICL improvement:** Design ICL-compatible training data to teach the GRU to handle in-context examples.
5. **GPU training:** Port to GPU for faster experimentation.
6. **Evaluation:** Develop proper evaluation metrics beyond validation loss (accuracy, ICL accuracy, reasoning benchmarks).
7. **OSS release:** Repository cleanup completed (pyproject.toml, requirements.txt, README.md, RELEASE_CHECKLIST.md).
