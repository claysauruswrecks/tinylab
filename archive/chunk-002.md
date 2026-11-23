# Chunk 2: _benchmark_simcot.py + _benchmark_simcot2.py

## File 1: scripts/_benchmark_simcot.py

**What it does:** Benchmarks forward pass latency (ms/step) for two SimCoT model configurations on CPU:
1. Config A: d_model=128, n_layers=3, window=64 (the "ours" config)
2. Config B: d_model=256, n_layers=6, window=128 (historical config)
Compares the ratio of their latencies.

**What's already in the codebase:**
- `SimCoTModel` in `tinylab/model/simcot_model.py` — the exact same model class with `encode()`, `body()`, `forward()`, and `full_loss()` methods.
- `swa_mask()` in `tinylab/model/swa.py` line 72 — identical mask generation.
- `SlidingWindowAttention` in `tinylab/model/swa.py` line 148 — the full SWA layer implementation with chunked SDPA.
- `Block` in `tinylab/model/core.py` — wraps the SWA layer.
- The modern bench harness (`tinylab/bench/suites/bench_all_families.py`, `bench_seq_scaling.py`, `model_bench.py`, `composed_models.py`) all import and benchmark `SimCoTModel`.
- `tinylab/bench/suites/bench_seq_scaling.py` line 71-72: `_build_swcot_model()` builds SimCoT models.
- `tinylab/bench/suites/model_bench.py` line 144-145: SimCoT is included in the component bench suite.
- `tinylab/bench/suites/composed_models.py` line 57: SimCoT is included in the composed models bench.

**What's already in the wiki:**
- `wiki/concepts/swa-full-context-audit.md` — full architecture audit of SimCoT: encoder (SWA) → GRU memory (d_mem=16) → decoder (SWA) → readout. Documents the SWA window limitation (window=256 default), GRU as partial global context mechanism, and full-context capability as "moderate via depth+GRU".
- `wiki/concepts/banded-swa.md` — BandedSWA (V1) vs chunked SWA (V0). Documents the chunked SDPA approach used by SimCoT.
- `wiki/concepts/four-axis-benchmarking.md` — Four-axis benchmarking framework (tokens/sec, loss, params, L3 MB).
- `wiki/concepts/swaa-swa-adaptation.md` — SWA adaptation toolkit.

**What can be integrated for reproduction:**
- **MODEL CONFIGS**: The two configs (d=128/l=3/w=64 and d=256/l=6/w=128) are historical configs. The wiki (`swa-full-context-audit.md`) documents the architecture but not the exact ModelConfig parameters used in these benchmarks. **Action needed**: Add a YAML config file in `bench/yaml_configs/` that captures these exact SimCoT configs for reproducible re-runs.
- **BENCHMARK METHODOLOGY**: The forward pass timing pattern (3 warmup runs + measurement) is a useful template. **Action**: If the bench harness doesn't already cover this exact pattern, add a `bench_latency.py` suite that accepts arbitrary ModelConfig + sequence_length + window params.

**Verdict:** Partial integration needed. Document the exact model configs in `bench/yaml_configs/`. The bench harness already covers forward pass timing, but needs a config file for these specific historical configs.

---

## File 2: scripts/_benchmark_simcot2.py

**What it does:** Benchmarks three phases of SimCoT model execution on CPU (d_model=128, n_layers=3, window=64):
1. Forward pass only (with `torch.no_grad()`)
2. `full_loss()` forward only (with `torch.no_grad()`)
3. Forward + backward (training mode, calls `loss.backward()`)
Measures ms/step for each phase.

**What's already in the codebase:**
- `SimCoTModel.full_loss()` in `tinylab/model/simcot_model.py` line 210-226 — exact same method signature and implementation.
- `SimCoTModel.body()` in `tinylab/model/simcot_model.py` line 190-208 — encode → latent generation → readout.
- `SimCoTModel.generate_latents()` in `tinylab/model/simcot_model.py` line 120-175 — decoder blocks + GRU memory update + attention projection.
- `SimCoTModel.encode()` in `tinylab/model/simcot_model.py` line 104-118 — encoder block chain.
- The modern training loop (`tinylab/train/loop.py`) already runs full forward+backward through `full_loss()` on real data batches.
- The bench harness runs forward pass benchmarks across all model families.

**What's already in the wiki:**
- `wiki/concepts/swa-full-context-audit.md` documents the SimCoT architecture in detail: encoder (SWA) → decoder (SWA) → GRU memory → readout. The GRU cell is the key differentiator: 3 linear layers ([d+dm, dm]) for update/reset/new gates.
- `wiki/concepts/m2r-simcot-loss-spike-bug.md` documents a known SimCoT loss spike bug.

**What can be integrated for reproduction:**
- **PROFILING METHODOLOGY**: The three-phase profiling (forward only, full_loss only, forward+backward) is useful for understanding the computational profile of SimCoT. **Action**: Add a `tinylab/bench/suites/bench_latency_profile.py` that accepts a model class + config + B/T params and reports per-phase latency. This is a general-purpose profiling utility.
- **MODEL CONFIGS**: The config (d=128/l=3/w=64) needs a YAML config file for reproducible re-runs. **Action needed**: Add to `bench/yaml_configs/`.

**Verdict:** Partial integration needed. The profiling methodology should be moved to `tinylab/bench/` as a general-purpose latency profiler. Document the config in `bench/yaml_configs/`.

---

## Summary for Chunk 2

| File | New Code to Integrate | Reproduction Actions |
|------|----------------------|---------------------|
| `_benchmark_simcot.py` | Config file → `bench/yaml_configs/simcot-d128-l3-w64.yaml` | Document exact ModelConfig params for re-runs |
| `_benchmark_simcot2.py` | Latency profiler → `tinylab/bench/suites/bench_latency_profile.py` | General-purpose 3-phase profiling utility |

**Action:** Move both files to `archive/` with this note as `archive/chunk-002.md`.

**Research Notes:**
- SimCoT is a key architecture in the repo (100% SWA + GRU memory). It's used in 6+ bench suites and has dedicated wiki pages.
- The SWA implementation in `tinylab/model/swa.py` (305 lines) is the most complex attention layer in the repo — chunked SDPA with YaRN RoPE extension, document isolation, GQA support.
- SimCoT's GRU memory cell (d_mem=16) is the key innovation: it provides partial global context by accumulating a compressed summary across decoder steps.
- The wiki audit (`swa-full-context-audit.md`) confirms SimCoT has "moderate" long-range capability via GRU + encoder depth, but is NOT full-context.
