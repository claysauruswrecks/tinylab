---
---
title: Concurrent Training + Inference in L3
created: 2026-09-25
updated: 2026-09-25
type: concept
tags: [training, inference, cpu-native, l3-cache, training-inference-mismatch]
confidence: low
sources: [raw/articles/concurrent-training-inference-l3.md]
state: draft
---

## Status
TODO — not yet started.

## Goal
Enable concurrent training and inference on the same weights resident in L3 cache, where inference reads the latest model state without waiting for training to complete.

## Problem

During training, weights are updated in L3 cache (or main memory). Inference normally loads weights once at startup, creating a disconnect: the inference server serves stale snapshots while training continues. We want inference to see the latest training state in real time.

### Why this matters
- L3-cache-resident models (~15 MB bf16 for entire small models) are small enough that concurrent reads are feasible without copying
- Training updates weights in-place during `optimizer.step()` — inference should read whatever is currently in memory, not a frozen copy
- Real-time capability monitoring: serve predictions on the current model state to evaluate emergent behavior as it develops

## Requirements

### 1. Concurrent weight access
- Training process writes updated weights during `optimizer.step()`
- Inference process reads weights during forward pass
- No stale snapshots: inference always sees the latest committed state
- No locking that serializes training and inference — they run truly in parallel

### 2. Inference server architecture (two options to evaluate)
- **Option A: Subscriber pattern** — Inference server subscribes to weight updates. When training commits a step, inference receives a notification and loads the new weights. Low latency per-request but needs a change-detection mechanism.
- **Option B: Per-request snapshot** — Each incoming request grabs the latest weight tensor, runs inference, then returns and dies (or recycles). Simpler but may read a partially-updated tensor if a write is in flight.

### 3. Thread-safety / atomicity
- PyTorch tensors are not inherently thread-safe for concurrent read-write
- Need a strategy to ensure inference never reads a partially-updated weight tensor
- Options: double-buffering (alternate between two weight buffers, swap after each optimizer step), or fine-grained locking (lock per-layer during step), or read the whole tensor atomically

### 4. MVP prototype
- Implement a minimal proof-of-concept with a lightweight Python model (not full PyTorch) to validate the concurrency model before attempting it in torch
- A reduced-features MLP or transformer that can be shared between two threads/processes
- Validate that concurrent read (inference) and write (training) produces consistent results

## Implementation approach

### Phase 0: Prototype (lightweight model)
- Build a toy neural net in plain Python (numpy or minimal tensor class)
- Two threads: one runs SGD updates, one runs forward passes
- Test double-buffering vs. per-request read for consistency
- Measure: does inference ever see inconsistent intermediate states?

### Phase 1: PyTorch prototype
- Adapt to PyTorch: two processes sharing a `torch.Tensor` or `torch.nn.Module`
- Option: `multiprocessing.SharedMemory` or `torch.multiprocessing` for shared memory
- Option: store weights in a shared dict, inference reads `model.state_dict()` each request (expensive) or reads individual tensors directly
- Option: double-buffering at the optimizer level — swap buffers after each `step()`

### Phase 2: Production-ready
- Integrate with actual [[tiny-models-emergence]] training loop
- Add weight versioning (monotonically increasing counter) so inference can verify it got a consistent snapshot
- Add metrics: version lag (latest training step vs. inference reads step), consistency violations
- Consider using `torch.compile` implications — compiled graphs may capture weight references at graph-building time

## Technical challenges

1. **Read-write consistency**: If inference reads weight[0] while training updates weight[1], is that a valid state? For inference, yes — the model is in an intermediate but consistent configuration. For some analyses, no. Define what "consistent" means.
2. **Memory bandwidth**: Two processes reading/writing L3 simultaneously could contend for bandwidth. At small model sizes (~15 MB), this is likely negligible.
3. **torch.compile interaction**: Compiled graphs capture tensor references. If weights change after compilation, the compiled forward pass may use stale references. May need to recompile per-step or avoid `torch.compile` during concurrent inference.
4. **Optimizer state**: AdamW maintains momentum buffers. Inference only needs weights, not optimizer state. This is a natural separation — inference reads weights, training reads+writes weights+optimizer state.
5. **Process vs. thread model**: Threads share memory naturally but have GIL limitations. Processes need shared memory or IPC. For L3-resident small models, thread model may suffice if inference is the only reader.

## Design options

| Aspect | Option A: Double-buffering | Option B: Per-request read | Option C: Publisher-subscriber |
|--------|---------------------------|---------------------------|-------------------------------|
| Consistency | Full snapshot (swap is atomic) | May see intermediate state | Same as A, plus async notification |
| Complexity | Moderate (manage two buffers) | Simple (read current tensor) | Moderate (change detection) |
| Inference latency | Zero extra (reads latest) | Zero extra | Zero extra (prefetch) |
| Training overhead | One tensor copy per step | None | One tensor copy per step |

## Relation to other work
- [[training-inference-mismatch]] — This approach addresses TIM by keeping inference on the live training trajectory rather than a frozen checkpoint
- [[l2-resident|L2-Cache-Resident Inference]] — Extends the cache-resident model concept to concurrent training scenarios
- [[littlecurriculum|LittleCurriculum]] — The 6M reasoning model fits entirely in L3, making this approach feasible at the intended model sizes

## Open questions
- How many concurrent inference requests does the system need to handle? (1 vs. 1000 changes the architecture)
- Should inference be a long-lived server process or a per-request ephemeral one?
- What about gradient checkpointing — does it conflict with concurrent inference reads?
- Does `torch.compile` with `fullgraph=True` capture weight references at compile time, breaking this approach?
- How to handle the case where inference is mid-forward-pass when training updates a weight? (Should it complete with the old state, or see the new state mid-pass?)
