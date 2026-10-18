"""Suite 5: Training Methods (TPT, STaR, Quiet-STaR, GRPO, CriticFree).

Tests each training method with a minimal model and tiny problem-answer
pairs to verify trace generation, pruning, and training iteration.
"""

from __future__ import annotations

from typing import Any

from m2r.bench.suites.suite_results import TrainingMethodResult


name: str = "training_methods"
description: str = "Training methods: STaR, TPT, Quiet-STaR, GRPO, CriticFreeRL, ScoreCenter"


def run(config: dict[str, Any] | None = None) -> dict[str, TrainingMethodResult]:
    """Run training methods benchmark and return results dict keyed by trainer name."""
    if config is None:
        config = {}

    suite5_results: dict[str, TrainingMethodResult] = {}
    try:
        from m2r.config import ModelConfig
        from m2r.model.core import Model
        from m2r.training import (
            StarTrainer,
            TPTTrainer,
            QuietStarTrainer,
            GRPOTrainer,
            CriticFreeRLTrainer,
            ScoreCenter,
        )
        from m2r.data.tokenizer import UnicodeTokenizer

        cfg = ModelConfig(d_model=16, n_layers=1, vocab_size=64, layer_types=("lin",))
        model = Model(cfg).to("cpu")
        tokenizer = UnicodeTokenizer()
        model.tokenizer = tokenizer

        problems = ["What is 1 + 1?", "What is 2 + 3?"]
        answers = ["2", "5"]

        # --- StarTrainer (STaR) ---
        try:
            star = StarTrainer(model=model, tokenizer=tokenizer, seed=42)
            traces = star.generate_traces(problems, answers)
            star_model = star.train_iteration(model, problems, answers, steps=1, lr=1e-4, device="cpu")
            suite5_results["star_trainer"] = TrainingMethodResult(
                status="pass",
                traces_generated=len(traces),
                final_loss=None,
            )
        except Exception as e:
            suite5_results["star_trainer"] = TrainingMethodResult(status="fail", error=str(e))

        # --- TPTTrainer (Think-Prune-Train) ---
        try:
            tpt = TPTTrainer(model=model, tokenizer=tokenizer, seed=42)
            traces = tpt.generate_traces(problems, answers)
            pruned = tpt.prune_traces(traces)
            tpt_model = tpt.train_iteration(model, problems, answers, steps=1, lr=1e-4, device="cpu")
            suite5_results["tpt_trainer"] = TrainingMethodResult(
                status="pass",
                traces_generated=len(traces),
                traces_pruned=len(pruned),
            )
        except Exception as e:
            suite5_results["tpt_trainer"] = TrainingMethodResult(status="fail", error=str(e))

        # --- QuietStarTrainer ---
        try:
            quiet = QuietStarTrainer(model=model, tokenizer=tokenizer, seed=42)
            traces = quiet.generate_traces_uncertain(problems, answers, device="cpu")
            quiet_model = quiet.train_iteration(model, problems, answers, steps=1, lr=1e-4, device="cpu")
            suite5_results["quiet_star_trainer"] = TrainingMethodResult(
                status="pass",
                traces_generated=len(traces),
            )
        except Exception as e:
            suite5_results["quiet_star_trainer"] = TrainingMethodResult(status="fail", error=str(e))

        # --- GRPOTrainer ---
        try:
            grpo = GRPOTrainer(model=model, tokenizer=tokenizer, num_traces_per_problem=3, seed=42)
            grpo_results = grpo.train_step(problems, answers, steps=1, lr=1e-5, device="cpu")
            suite5_results["grpo_trainer"] = TrainingMethodResult(
                status="pass",
                loss=grpo_results.get("loss"),
                mean_reward=grpo_results.get("mean_reward"),
                num_traces=None,
            )
        except Exception as e:
            suite5_results["grpo_trainer"] = TrainingMethodResult(status="fail", error=str(e))

        # --- CriticFreeRLTrainer ---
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
            suite5_results["critic_free_rl_trainer"] = TrainingMethodResult(
                status="pass",
                loss=cf_results.get("loss"),
                mean_reward=cf_results.get("mean_reward"),
                kl_penalty=cf_results.get("kl_penalty"),
            )
        except Exception as e:
            suite5_results["critic_free_rl_trainer"] = TrainingMethodResult(status="fail", error=str(e))

        # --- ScoreCenter standalone ---
        try:
            sc_test = ScoreCenter()
            vals = [1.0, 2.0, 3.0, 4.0, 5.0]
            standardized = sc_test.update_batch(vals)
            suite5_results["score_center"] = TrainingMethodResult(
                status="pass",
                final_mean=round(sc_test.mean, 4),
                final_std=round(sc_test.std, 4),
                count=sc_test.count,
            )
        except Exception as e:
            suite5_results["score_center"] = TrainingMethodResult(status="fail", error=str(e))

    except Exception as e:
        import traceback

        traceback.print_exc()
        suite5_results = {"error": TrainingMethodResult(status="fail", error=str(e))}

    return suite5_results
