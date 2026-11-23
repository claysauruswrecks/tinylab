#!/usr/bin/env python3

# ============================================================================
# ARCHIVED — mark for archival
# ============================================================================
# This file is marked for archival in the tinylab cleanup (2026-11-23).
# It is dead weight: superseded by the modern training pipeline
# (``python -m tinylab.train``) and the golden on-ramps
# (``make train-composition-ramp`` / ``make bench-composition-*``).
#
# Reason: One-off debug script for Suite 5 experiments. Uses hardcoded paths and is specific to a single experiment run.
#
# Future integration plan: Convert any reusable debug patterns into tests in tinylab/tests/.
# ============================================================================
#from tinylab.config import ModelConfig
from tinylab.model.core import Model
from tinylab.training import (
    StarTrainer,
    TPTTrainer,
    QuietStarTrainer,
    GRPOTrainer,
    CriticFreeRLTrainer,
    ScoreCenter,
)
from tinylab.data.tokenizer import UnicodeTokenizer

cfg = ModelConfig(d_model=16, n_layers=1, vocab_size=64, layer_types=("lin",))
model = Model(cfg).to("cpu")
tokenizer = UnicodeTokenizer()
model.tokenizer = tokenizer
problems = ["What is 1 + 1?", "What is 2 + 3?"]
answers = ["2", "5"]

# StarTrainer
try:
    star = StarTrainer(model=model, tokenizer=tokenizer, seed=42)
    star_model = star.train_iteration(model, problems, answers, steps=1, lr=1e-4, device="cpu")
    print("StarTrainer: PASS")
except Exception as e:
    import traceback

    print(f"StarTrainer: FAIL - {e}")
    traceback.print_exc()
    print("---")

# TPTTrainer
try:
    tpt = TPTTrainer(model=model, tokenizer=tokenizer, seed=42)
    tpt_model = tpt.train_iteration(model, problems, answers, steps=1, lr=1e-4, device="cpu")
    print("TPT: PASS")
except Exception as e:
    import traceback

    print(f"TPT: FAIL - {e}")
    traceback.print_exc()
    print("---")

# QuietStarTrainer
try:
    quiet = QuietStarTrainer(model=model, tokenizer=tokenizer, seed=42)
    traces = quiet.generate_traces_uncertain(problems, answers, device="cpu")
    print(f"QuietStar traces: {len(traces)}")
    quiet_model = quiet.train_iteration(model, problems, answers, steps=1, lr=1e-4, device="cpu")
    print("QuietStar: PASS")
except Exception as e:
    import traceback

    print(f"QuietStar: FAIL - {e}")
    traceback.print_exc()
    print("---")

# GRPOTrainer
try:
    grpo = GRPOTrainer(model=model, tokenizer=tokenizer, num_traces_per_problem=3, seed=42)
    grpo_results = grpo.train_step(problems, answers, steps=1, lr=1e-5, device="cpu")
    print(f"GRPO: {grpo_results}")
    print("GRPO: PASS")
except Exception as e:
    import traceback

    print(f"GRPO: FAIL - {e}")
    traceback.print_exc()
    print("---")

# CriticFreeRLTrainer
try:
    sc = ScoreCenter()
    critic_free = CriticFreeRLTrainer(
        model=model,
        tokenizer=tokenizer,
        num_traces_per_problem=3,
        score_center=sc,
        seed=42,
    )
    cf_results = critic_free.train_step(problems, answers, steps=1, lr=1e-5, device="cpu")
    print(f"CriticFree: {cf_results}")
    print("CriticFree: PASS")
except Exception as e:
    import traceback

    print(f"CriticFree: FAIL - {e}")
    traceback.print_exc()
    print("---")

# ScoreCenter standalone
try:
    sc_test = ScoreCenter()
    vals = [1.0, 2.0, 3.0, 4.0, 5.0]
    standardized = sc_test.update_batch(vals)
    print(f"ScoreCenter: mean={sc_test.mean}, std={sc_test.std}, count={sc_test.count}")
    print("ScoreCenter: PASS")
except Exception as e:
    import traceback

    print(f"ScoreCenter: FAIL - {e}")
    traceback.print_exc()
