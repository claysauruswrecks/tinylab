#!/bin/bash
# ============================================================================
# ARCHIVED — mark for archival
# ============================================================================
# This file is marked for archival in the tinylab cleanup (2026-11-23).
# It is dead weight: superseded by the modern training pipeline
# (``python -m tinylab.train``) and the golden on-ramps
# (``make train-composition-ramp`` / ``make bench-composition-*``).
#
# Reason: Legacy shell script / backup file that predates the unified
# training pipeline. Not used by the golden on-ramp.
#
# Future integration plan: None expected. These are artifacts from
# historical training runs.
# ============================================================================
##!/bin/bash

hf download --repo-type dataset littlelearner/LittleCurriculum-Chat
hf download --repo-type dataset yahma/alpaca-cleaned

hf download --repo-type dataset nvidia/Nemotron-Pretraining-Specialized-v1.1
hf download --repo-type dataset nvidia/Nemotron-RL-math-advanced_calculations
hf download --repo-type dataset nvidia/Nemotron-RL-math-OpenMathReasoning
hf download --repo-type dataset nvidia/Nemotron-RL-math-stack_overflow
hf download --repo-type dataset nvidia/Nemotron-Math-Proofs-v2
hf download --repo-type dataset nvidia/Nemotron-SFT-Math-v4
hf download --repo-type dataset nvidia/OpenCodeReasoning
hf download --repo-type dataset nvidia/Nemotron-Math-HumanReasoning

# hf download --repo-type dataset nvidia/Nemotron-Math-Proofs-v3-RL

