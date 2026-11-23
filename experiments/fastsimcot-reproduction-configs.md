# FastSimCoT Reproduction Config
#
# This file documents all reproducible FastSimCoT experiments.
# Each experiment has its own YAML file in experiments/fastsimcot-*.yaml.
#
# To reproduce any experiment:
#   uv run -m tinylab.train --config experiments/fastsimcot-<variant>.yaml [--banned-tokens <mode>]
#
# Reproduction checklist:
#   1. Install dependencies: uv sync
#   2. Download data: python scripts/dl-datasets.sh  (or use local parquet)
#   3. Run experiment: uv run -m tinylab.train --config experiments/fastsimcot-<variant>.yaml
#
# Data source: LittleCurriculum-Chat/math.parquet (HuggingFace cache)
#   Path: /Users/couchetard/openagent-workspace/public/littlelearner-chat/math.parquet
#   HF: huggingface download --repo-type dataset littlelearner/LittleCurriculum-Chat
#
# Key findings summary (from consolidated_experiments.py):
#   - Banning tokens > 255 prevents collapse to rare Unicode codepoints
#   - BCE loss alone doesn't fix collapse (hung)
#   - BCE + banned together is too restrictive (model outputs nothing)
#   - BPE tokenizer prevents rare Unicode collapse but still collapses
#   - PUA-safe banning preserves special token bytes

# Available variants (individual YAML files):
#   v20  — banned-tokens=256-16383 (collapse token 210)
#   v21  — banned-tokens=pua-safe (collapse token 210)
#   v23  — banned-tokens=pua-safe + unicode (collapse to valid bytes)
#   v24  — BPE tokenizer (collapse to punctuation)
#   v27  — unicode, no bans (collapse to token 14222)
#   v27b — unicode + pua-safe (collapse to 'n')
#   v32  — unicode + pua-safe + d_model=512 (first ICL accuracy 0.020)
#
# Historical variants (won't re-run, use train_base.py for reference):
#   v3-v19 — historical experiments with HF cache path
