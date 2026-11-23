
# ============================================================================
# ARCHIVAL REVIEW — chunk-027.md
# Date: 2026-11-23
# Files: composition_infer.py, profile_131k.py,
#        dl-datasets.sh, test_simcot_inference.sh,
#        train_simcot_nemotron_pretrain.sh, train_simcot_nemotron_sft.sh,
#        train_v1_comparison.sh
# ============================================================================

## Files Reviewed

### composition_infer.py
- **Purpose**: OpenAI-compatible HTTP inference server for the composition model
- **Model**: Composition model (d256, l3, w128)
- **Endpoint**: `/v1/chat/completions` (HTTP POST), `/v1/models` (GET), `/health` (GET)
- **Key feature**: Loads checkpoint, serves via HTTP server with threading
- **Note**: This is a useful inference server — not dead weight!

### profile_131k.py
- **Purpose**: Profile 131k context training with per-phase timing
- **Model**: Uses `tinylab.train` CLI with timing instrumentation
- **Note**: Near-duplicate of `train_131k.py` — same purpose, different approach

### Shell scripts (4 files)
- **dl-datasets.sh**: Download Nemotron datasets from HuggingFace
- **test_simcot_inference.sh**: Test SimCoT inference
- **train_simcot_nemotron_pretrain.sh**: Train SimCoT on Nemotron pretrain data
- **train_simcot_nemotron_sft.sh**: Train SimCoT on Nemotron SFT data
- **train_v1_comparison.sh**: Compare V1 training variants
- **Note**: All are legacy shell scripts — superseded by YAML configs + `python -m tinylab.train`

## Grounding Against Codebase (Source of Truth)

**CompositionModel**: Lives in `tinylab/model/composition_model.py`. Already integrated.
**tinylab.infer.generate**: Lives in `tinylab/infer/`. Already integrated.
**tinylab.train.build_model**: Lives in `tinylab/train/`. Already integrated.

## Grounding Against Wiki (Source of Inspiration)

- `wiki/concepts/composition-throughput-history.md` — Documents composition model
- **MISSING**: No wiki page for HTTP inference server

## What can be integrated for reproduction:
- **composition_infer.py (IMPORTANT)**: This is a useful inference server. **Action**: Move to `tinylab/infer/server.py` or `scripts/infer_server.py` — NOT archive.
- **profile_131k.py**: Near-duplicate of `train_131k.py`. **Action**: Archive.
- **Shell scripts (5 files)**: Legacy scripts. **Action**: Archive — no code to integrate.

**Verdict:** composition_infer.py is a useful inference server — move to `tinylab/infer/`, NOT archive. All shell scripts → archive.

## Summary for Chunk 27

| File | New Code to Integrate | Reproduction Actions |
|------|----------------------|---------------------|
| `composition_infer.py` | **MOVE** → `tinylab/infer/server.py` (NOT archive) | Document in wiki |
| `profile_131k.py` | None (duplicate of train_131k.py) | Archive |
| Shell scripts (5 files) | None (legacy) | Archive |

**Action:** Move composition_infer.py to `tinylab/infer/server.py`. Move all other files to `archive/`. Write review note as `archive/chunk-027.md`.
