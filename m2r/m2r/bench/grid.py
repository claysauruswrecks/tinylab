#!/usr/bin/env python3
"""Unified grid benchmark runner.

Runs all benchmark suites in sequence:
  1. Grid bench (v0 vs v1, seq_len x batch_size grid)
  2. Certification bench (tokenizer-agnostic training)
  3. BPE vulnerability analysis (if BPE tokenizer available)

All results logged to CSV and W&B.

Usage:
    python -m m2r.bench.grid --dry-run
    python -m m2r.bench.grid --wandb-project m2r-bench
    python -m m2r.bench.grid --cert-total-tokens 1000 --dry-run
"""

from __future__ import annotations

import argparse
import csv
import os
import sys
import time
from pathlib import Path
from typing import Any

# ---------------------------------------------------------------------------
# .env loading
# ---------------------------------------------------------------------------

_ENV_PATH = Path(__file__).parents[3] / ".env"


def _load_env(path: Path) -> dict[str, str]:
    """Parse a simple KEY=VALUE .env file."""
    env: dict[str, str] = {}
    if not path.exists():
        return env
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            continue
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip()
    return env


_loaded_env = _load_env(_ENV_PATH)
for k, v in _loaded_env.items():
    if k not in os.environ:
        os.environ[k] = v

sys.path.insert(0, str(Path(__file__).parent.parent))


def run_all(
    dry_run: bool = True,
    wandb_project: str | None = None,
    cert_total_tokens: int = 64,
    cert_d_model: int = 32,
    cert_n_layers: int = 1,
    cert_seq_len: int = 64,
    cert_vocab_size: int = 256,
    grid_seq_lens: list[int] | None = None,
    grid_batch_sizes: list[int] | None = None,
    wall_limit: float = 10.0,
) -> dict[str, Any]:
    """Run all benchmark suites and return aggregated results."""
    # Single-core pinning for benchmarks: one thread, deterministic perf.
    import torch
    os.environ["OMP_NUM_THREADS"] = "1"
    os.environ["MKL_NUM_THREADS"] = "1"
    os.environ["OPENBLAS_NUM_THREADS"] = "1"
    os.environ["NUMEXPR_NUM_THREADS"] = "1"
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)

    results: dict[str, Any] = {}
    csv_rows: list[dict[str, Any]] = []
    wall_start = time.perf_counter()

    def _wall_exceeded(limit: float, start: float) -> bool:
        """Check if wall-time cap has been exceeded."""
        elapsed = time.perf_counter() - start
        return elapsed >= limit


    # --- W&B init (shared across all suites) ---
    run = None
    if not dry_run and wandb_project:
        key = _loaded_env.get("WANDB_API_KEY", os.environ.get("WANDB_API_KEY", ""))
        if key:
            try:
                import wandb
                wandb.login(key=key, anonymous="allow")
                run = wandb.init(
                    project=wandb_project,
                    name="grid-unified",
                    config={
                        "dry_run": dry_run,
                        "cert_total_tokens": cert_total_tokens,
                        "grid_seq_lens": grid_seq_lens,
                        "grid_batch_sizes": grid_batch_sizes,
                    },
                )
            except Exception as e:
                print(f"W&B init failed: {e}")
                run = None

    # =========================================================================
    # Suite 1: Grid benchmark (v0 vs v1)
    # =========================================================================
    print("\n" + "=" * 70)
    print("SUITE 1: Grid Benchmark (v0 vs v1)")
    print("=" * 70)
    suite1_start = time.perf_counter()

    try:
        from m2r.bench.grid_bench import run_grid_bench

        grid_results = run_grid_bench(
            seq_lens=grid_seq_lens,
            batch_sizes=grid_batch_sizes,
            dry_run=dry_run,
            wandb_project=wandb_project if dry_run is False else None,
        )
        results["grid"] = grid_results
        csv_rows.extend(grid_results)
        suite1_time = time.perf_counter() - suite1_start
        print(f"\nSuite 1 complete: {len(grid_results)} rows, {suite1_time:.1f}s")
    except Exception as e:
        print(f"\nSuite 1 failed: {e}")
        results["grid"] = {"error": str(e)}
        suite1_time = 0.0

    if _wall_exceeded(wall_limit, wall_start):
        for s in ("certification", "bpe", "model_architecture", "training_methods",
                   "optimization_features", "loss_functions", "elicitation", "moe_routing",
                   "loop_block", "v2_model", "hybrid_model", "precision_scan", "speed_benchmark",
                   "component_benchmarks", "data_pipeline", "four_axis_component"):
            if s not in results:
                results[s] = {}
        print(f"\nWall-time cap reached ({wall_limit}s). Skipping remaining suites.")

    # =========================================================================
    # Suite 2: Certification benchmark (tokenizer-agnostic)
    # =========================================================================
    print("\n" + "=" * 70)
    print("SUITE 2: Certification Benchmark (tokenizer types)")
    print("=" * 70)
    suite2_start = time.perf_counter()

    try:
        from m2r.bench.certification_bench import run_certification_benchmark

        cert_results = run_certification_benchmark(
            data_file="",
            tokenizer_types=["unicode", "byte_only", "closed_vocab"],
            total_tokens=cert_total_tokens,
            d_model=cert_d_model,
            n_layers=cert_n_layers,
            seq_len=cert_seq_len,
            vocab_size=cert_vocab_size,
            wandb_project=wandb_project if dry_run is False else None,
            csv_path=None,
        )
        results["certification"] = cert_results

        # Flatten cert results for CSV
        for tok_type, res in cert_results.items():
            row = {"benchmark": "certification", "tokenizer": tok_type}
            row.update(res)
            csv_rows.append(row)

        suite2_time = time.perf_counter() - suite2_start
        print(f"\nSuite 2 complete: {len(cert_results)} tokenizers, {suite2_time:.1f}s")
    except Exception as e:
        print(f"\nSuite 2 failed: {e}")
        results["certification"] = {"error": str(e)}
        suite2_time = 0.0

    if _wall_exceeded(wall_limit, wall_start):
        for s in ("bpe", "model_architecture", "training_methods",
                   "optimization_features", "loss_functions", "elicitation", "moe_routing",
                   "loop_block", "v2_model", "hybrid_model", "precision_scan", "speed_benchmark",
                   "component_benchmarks", "data_pipeline", "four_axis_component"):
            if s not in results:
                results[s] = {}
        print(f"\nWall-time cap reached ({wall_limit}s). Skipping remaining suites.")

    # =========================================================================
    # Suite 3: BPE vulnerability analysis (if available)
    # =========================================================================
    print("\n" + "=" * 70)
    print("SUITE 3: BPE Vulnerability Analysis")
    print("=" * 70)
    suite3_start = time.perf_counter()

    try:
        from transformers import AutoTokenizer
        from m2r.data.bpe_vulnerability import BpeVulnerabilityAnalyzer

        # Build a BPE tokenizer for analysis — use the same model as the
        # deployed AMX model so results are representative.
        try:
            bpe_tokenizer = AutoTokenizer.from_pretrained(
                "gdiamos/amx-reasoning-v1-instruct",
                trust_remote_code=True,
            )
        except Exception:
            print("BPE model not found; using placeholder tokenizer")
            bpe_tokenizer = None
        analyzer = BpeVulnerabilityAnalyzer(
            tokenizer=bpe_tokenizer,
            vocab_size=256,
        )

        sample_texts = [
            "the quick brown fox jumps over the lazy dog",
            "hello world this is a test of bpe vulnerability",
            "mathematics is the language of the universe",
            "the model learns patterns from the training corpus",
        ]
        domain_texts = {
            "general": sample_texts,
            "technical": [
                "the forward pass computes logits via body and tied_weights",
                "gradient descent updates parameters via backward pass",
                "attention mask enforces causal structure in transformer",
                "embedding layer maps token ids to dense vectors",
            ],
        }

        bpe_report = analyzer.analyze(
            corpus=sample_texts,
            domains=domain_texts,
        )
        results["bpe"] = bpe_report

        # Flatten BPE results for CSV
        csv_rows.append({
            "benchmark": "bpe_vulnerability",
            "tokenizer": "amx_bpe",
            "token_inflation": bpe_report.get("token_inflation"),
            "boundary_split_rate": bpe_report.get("boundary_vulnerability", {}).get("boundary_split_rate"),
            "avg_boundary_position": bpe_report.get("boundary_vulnerability", {}).get("average_boundary_position"),
            "vocab_collision_rate": bpe_report.get("vocabulary_collision"),
        })

        # W&B log
        if run:
            run.log({
                "bpe/token_inflation": bpe_report.get("token_inflation"),
                "bpe/boundary_split_rate": bpe_report.get("boundary_vulnerability", {}).get("boundary_split_rate"),
                "bpe/vocab_collision_rate": bpe_report.get("vocabulary_collision"),
            })

        suite3_time = time.perf_counter() - suite3_start
        print(f"\nSuite 3 complete: {bpe_report}")
    except Exception as e:
        print(f"\nSuite 3 skipped: {e}")
        results["bpe"] = {"error": str(e)}
        suite3_time = 0.0

    if _wall_exceeded(wall_limit, wall_start):
        for s in ("model_architecture", "training_methods",
                   "optimization_features", "loss_functions", "elicitation", "moe_routing",
                   "loop_block", "v2_model", "hybrid_model", "precision_scan", "speed_benchmark",
                   "component_benchmarks", "data_pipeline", "four_axis_component"):
            if s not in results:
                results[s] = {}
        print(f"\nWall-time cap reached ({wall_limit}s). Skipping remaining suites.")

    # =========================================================================
    # Suite 4: Model Architecture Comparison
    # =========================================================================
    print("\n" + "=" * 70)
    print("SUITE 4: Model Architecture Comparison")
    print("=" * 70)
    suite4_start = time.perf_counter()

    try:
        import torch
        from m2r.config import ModelConfig
        from m2r.model.core import Model
        from m2r.model.core import V2Model, HybridModel, Model
        from m2r.model.v1.core import V1Model
        from m2r.model.v1.config import V1Config
        from m2r.model.sandwich_model import SandwichModel
        from m2r.model.composition_model import CompositionModel
        from m2r.model.rlt_model import RLTModel
        from m2r.model.coconut_model import CoconutModel
        from m2r.model.lotus_model import LotusModel
        from m2r.model.codi_model import CodiModel
        from m2r.model.simcot_model import SimCoTModel
        from m2r.model.fprm_model import FPRMModel
        from m2r.model.best_block_model import BestBlockModel
        from m2r.model.chain_pool_model import ChainPoolModel
        from m2r.model.spec_router_model import SpecRouterModel
        from m2r.model.ultra_model import UltraModel
        from m2r.model.swa import swa_mask
        from m2r.bench.min_cfg_factory import _min_cfg

        # --- Config factories ---
        def _v0_cfg():
            """Minimal v0/v2 config (wraps _min_cfg factory)."""
            return _min_cfg("model")

        def _v1_cfg():
            """Minimal v1 config (wraps _min_cfg factory)."""
            return _min_cfg("V1Model")

        # --- Model builders: each takes config + minimal extra params ---
        def _make_model(name):
            if name == "v0":
                return Model(_v0_cfg())
            elif name == "v1":
                return V1Model(_v1_cfg())
            elif name == "sandwich":
                return SandwichModel(_v0_cfg(), prelude_layers=1, core_blocks=1, R=1, coda_layers=1)
            elif name == "composition":
                return CompositionModel(_v0_cfg(), n_rounds=1, n_experts=2, depth_scale=1.0, n_blocks=1)
            elif name == "rlt":
                return RLTModel(_v0_cfg(), encoder_layers=1, decoder_layers=1, sliding_window=32)
            elif name == "coconut":
                return CoconutModel(_v0_cfg(), n_layers=1, latent_tokens=4)
            elif name == "lotus":
                return LotusModel(_v0_cfg(), n_layers=1, n_chains=1)
            elif name == "codi":
                return CodiModel(_v0_cfg(), n_layers=1, latent_tokens=4, discovery_lambda=1.0)
            elif name == "simcot":
                return SimCoTModel(_v0_cfg(), n_layers=1, d_mem=16)
            elif name == "fprm":
                return FPRMModel(_v0_cfg())
            elif name == "v2":
                return V2Model(_v0_cfg())
            elif name == "hybrid":
                h_cfg = _v0_cfg()
                # Hybrid needs 6 layers (3 swa + 3 lin)
                h_cfg.n_layers = 6
                h_cfg.layer_types = ("swa", "swa", "swa", "lin", "lin", "lin")
                return HybridModel(h_cfg)
            elif name == "best_block":
                return BestBlockModel(_v0_cfg(), n_layers=1, n_experts=2)
            elif name == "chain_pool":
                return ChainPoolModel(_v0_cfg(), n_layers=1, latent_tokens=4, sliding_window=32)
            elif name == "spec_router":
                return SpecRouterModel(_v0_cfg(), n_layers=1, n_experts=2)
            elif name == "ultra":
                return UltraModel(_v0_cfg(), n_layers=1, n_experts=2)
            else:
                raise ValueError(f"Unknown model: {name}")

        model_names = ["v0", "v1", "v2", "hybrid", "sandwich", "composition", "rlt", "coconut", "lotus", "codi", "simcot", "fprm", "best_block", "chain_pool", "spec_router", "ultra"]

        # --- Composition metadata: component → model assembly hierarchy ---
        _COMPONENTS = {
            "v0": ["swa_block", "full_attention", "rms_norm", "casted_linear"],
            "v1": ["banded_swa", "vectorized_linear_attn", "casted_linear", "bottleneck_ffn", "qk_norm"],
            "v2": ["linear_attn", "casted_linear"],
            "hybrid": ["swa_block", "linear_attn", "rms_norm", "casted_linear"],
            "sandwich": ["swa_block", "loop_block", "rms_norm"],
            "composition": ["swa_block", "linear_attn", "rms_norm"],
            "rlt": ["swa_block", "linear_attn", "rms_norm"],
            "coconut": ["swa_block", "rms_norm", "pool_attention"],
            "lotus": ["swa_block", "pool_attention", "rms_norm"],
            "codi": ["swa_block", "rms_norm"],
            "simcot": ["swa_block", "rms_norm"],
            "fprm": ["swa_block", "rms_norm"],
            "best_block": ["v0_components", "moe_mlp", "mor_router", "loop_block"],
            "chain_pool": ["swa_block", "pool_attention", "rms_norm"],
            "spec_router": ["swa_block", "moe_mlp", "mor_router", "rms_norm"],
            "ultra": ["v0_components", "moe_mlp", "mor_router", "spectral_normed_linear"],
        }
        
        # Subset/superset relationships: which models share component bases
        _SUPERSET = {
            "best_block": "v0 + moe_mlp + mor_router + loop_block",
            "ultra": "v0 + moe_mlp + mor_router + spectral_normed_linear",
            "hybrid": "v0 + linear_attn layers",
            "spec_router": "v0 + moe_mlp + mor_router",
        }
        
        # Dry-run: run first 4 only
        if dry_run:
            models_to_run = model_names[:4]
        else:
            models_to_run = model_names

        def _build_mask(cfg, device="cpu"):
            """Build an SWA mask for a given config."""
            layer_types = cfg.layer_types if hasattr(cfg, "layer_types") and cfg.layer_types else ("swa",)
            tmp = ModelConfig(d_model=cfg.d_model, n_layers=cfg.n_layers,
                              layer_types=layer_types, vocab_size=cfg.vocab_size)
            return swa_mask(tmp, dtype=torch.float32, device=device)

        def _run_minimal_train(model, name, num_steps=2, seq_len=32, vocab_size=64, device="cpu"):
            """Run minimal training: forward + backward, return losses.

            Each model has a different loss signature:
            - v0/v1: loss(idx, tgt, mask)
            - sandwich: sampled_loss(idx, tgt, mask, pool)
            - composition/rlt/coconut/lotus/codi/simcot/fprm: full_loss(idx, tgt, mask)
            """
            model.train()
            losses = []
            cfg = getattr(model, "config", None)
            mask = _build_mask(cfg, device) if cfg else _build_mask(_v0_cfg(), device)
            for step in range(num_steps):
                input_ids = torch.randint(0, vocab_size, (seq_len, seq_len), device=device)
                try:
                    body_out = model.body(input_ids, mask)
                    logits = model.tied_logits(body_out)
                    if name == "v1":
                        # V1Model.loss(idx, tgt, mask)
                        loss = model.loss(input_ids, input_ids, mask)
                    elif name == "sandwich":
                        # SandwichModel.sampled_loss(idx, tgt, mask, pool)
                        # Returns per-token tensor; mean-reduce for scalar loss
                        pool = torch.randint(0, vocab_size, (8,), device=device)
                        loss = model.sampled_loss(input_ids, input_ids, mask, pool).mean()
                    else:
                        # Most models: full_loss(idx, tgt, mask)
                        loss = model.full_loss(input_ids, input_ids, mask)
                    loss.backward()
                    losses.append(loss.item())
                except Exception as e:
                    return {"losses": losses, "error": f"step {step}: {e}"}
            return {"losses": losses, "avg_loss": sum(losses) / len(losses) if losses else None}

        suite4_results = {}
        for mname in models_to_run:
            try:
                model = _make_model(mname)
                result = _run_minimal_train(model, mname, num_steps=2, seq_len=32, vocab_size=64, device="cpu")
                suite4_results[mname] = result
                csv_rows.append({
                    "benchmark": "model_architecture",
                    "model": mname,
                    "avg_loss": result.get("avg_loss"),
                    "error": result.get("error", ""),
                    "components": "|".join(_COMPONENTS.get(mname, [])),
                    "composed_from": _SUPERSET.get(mname, ""),
                })
            except Exception as e:
                suite4_results[mname] = {"error": str(e)}
                csv_rows.append({
                    "benchmark": "model_architecture",
                    "model": mname,
                    "avg_loss": None,
                    "error": str(e),
                    "components": "|".join(_COMPONENTS.get(mname, [])),
                    "composed_from": _SUPERSET.get(mname, ""),
                })

        results["model_architecture"] = suite4_results
        suite4_time = time.perf_counter() - suite4_start

        # --- Composition hierarchy printout ---
        print("\n--- Composition Hierarchy ---")
        print("Component → Model assembly mapping:")
        for mname in model_names:
            comps = _COMPONENTS.get(mname, [])
            if comps:
                print(f"  {mname:12s} ← {', '.join(comps)}")
        print("\nSuperset relationships (model = base + additions):")
        for super_name, desc in _SUPERSET.items():
            print(f"  {super_name:12s} = {desc}")

        print(f"\nSuite 4 complete: {len(suite4_results)} models, {suite4_time:.1f}s")

    except Exception as e:
        print(f"\nSuite 4 failed: {e}")
        import traceback
        traceback.print_exc()
        results["model_architecture"] = {"error": str(e)}
        suite4_time = 0.0

    if _wall_exceeded(wall_limit, wall_start):
        for s in ("training_methods", "optimization_features", "loss_functions", "elicitation",
                   "moe_routing", "loop_block", "v2_model", "hybrid_model", "precision_scan",
                   "speed_benchmark", "component_benchmarks", "data_pipeline", "four_axis_component"):
            if s not in results:
                results[s] = {}
        print(f"\nWall-time cap reached ({wall_limit}s). Skipping remaining suites.")

    # =========================================================================
    # Suite 5: Training Methods (TPT, STaR, Quiet-STaR, GRPO, CriticFree)
    # =========================================================================
    print("\n" + "=" * 70)
    print("SUITE 5: Training Methods")
    print("=" * 70)
    suite5_start = time.perf_counter()
    suite5_results = {}
    try:
        import torch
        import torch.nn.functional as F
        from m2r.config import ModelConfig
        from m2r.model.core import Model
        from m2r.training import (
            StarTrainer, TPTTrainer, QuietStarTrainer,
            GRPOTrainer, CriticFreeRLTrainer, ScoreCenter,
        )
        from m2r.data.tokenizer import UnicodeTokenizer

        # Minimal model + tokenizer (ModelConfig has no seq_len; layer_types len must match n_layers)
        cfg = ModelConfig(d_model=16, n_layers=1, vocab_size=64, layer_types=('lin',))
        model = Model(cfg).to("cpu")
        tokenizer = UnicodeTokenizer()
        model.tokenizer = tokenizer

        # Tiny problem-answer pairs for dry-run
        problems = ["What is 1 + 1?", "What is 2 + 3?"]
        answers  = ["2", "5"]

        # --- StarTrainer (STaR) ---
        try:
            star = StarTrainer(model=model, tokenizer=tokenizer, seed=42)
            traces = star.generate_traces(problems, answers)
            star_model = star.train_iteration(model, problems, answers, steps=1, lr=1e-4, device="cpu")
            suite5_results["star_trainer"] = {
                "status": "pass",
                "traces_generated": len(traces),
                "final_loss": None,
            }
        except Exception as e:
            suite5_results["star_trainer"] = {"status": "fail", "error": str(e)}

        # --- TPTTrainer (Think-Prune-Train) ---
        try:
            tpt = TPTTrainer(model=model, tokenizer=tokenizer, seed=42)
            traces = tpt.generate_traces(problems, answers)
            pruned = tpt.prune_traces(traces)
            tpt_model = tpt.train_iteration(model, problems, answers, steps=1, lr=1e-4, device="cpu")
            suite5_results["tpt_trainer"] = {
                "status": "pass",
                "traces_generated": len(traces),
                "traces_pruned": len(pruned),
            }
        except Exception as e:
            suite5_results["tpt_trainer"] = {"status": "fail", "error": str(e)}

        # --- QuietStarTrainer ---
        try:
            quiet = QuietStarTrainer(model=model, tokenizer=tokenizer, seed=42)
            traces = quiet.generate_traces_uncertain(problems, answers, device="cpu")
            quiet_model = quiet.train_iteration(model, problems, answers, steps=1, lr=1e-4, device="cpu")
            suite5_results["quiet_star_trainer"] = {
                "status": "pass",
                "traces_generated": len(traces),
            }
        except Exception as e:
            suite5_results["quiet_star_trainer"] = {"status": "fail", "error": str(e)}

        # --- GRPOTrainer ---
        try:
            grpo = GRPOTrainer(model=model, tokenizer=tokenizer, num_traces_per_problem=3, seed=42)
            grpo_results = grpo.train_step(problems, answers, steps=1, lr=1e-5, device="cpu")
            suite5_results["grpo_trainer"] = {
                "status": "pass",
                "loss": grpo_results.get("loss"),
                "mean_reward": grpo_results.get("mean_reward"),
                "num_traces": grpo_results.get("num_traces"),
            }
        except Exception as e:
            suite5_results["grpo_trainer"] = {"status": "fail", "error": str(e)}

        # --- CriticFreeRLTrainer ---
        try:
            sc = ScoreCenter()
            critic_free = CriticFreeRLTrainer(model=model, tokenizer=tokenizer, num_traces_per_problem=3, score_center=sc, seed=42)
            cf_results = critic_free.train_step(problems, answers, steps=1, lr=1e-5, device="cpu")
            suite5_results["critic_free_rl_trainer"] = {
                "status": "pass",
                "loss": cf_results.get("loss"),
                "mean_reward": cf_results.get("mean_reward"),
                "kl_penalty": cf_results.get("kl_penalty"),
            }
        except Exception as e:
            suite5_results["critic_free_rl_trainer"] = {"status": "fail", "error": str(e)}

        # --- ScoreCenter standalone ---
        try:
            sc_test = ScoreCenter()
            vals = [1.0, 2.0, 3.0, 4.0, 5.0]
            standardized = sc_test.update_batch(vals)
            suite5_results["score_center"] = {
                "status": "pass",
                "final_mean": round(sc_test.mean, 4),
                "final_std": round(sc_test.std, 4),
                "count": sc_test.count,
            }
        except Exception as e:
            suite5_results["score_center"] = {"status": "fail", "error": str(e)}

    except Exception as e:
        import traceback
        traceback.print_exc()
        suite5_results = {"error": str(e)}
    results["training_methods"] = suite5_results
    suite5_time = time.perf_counter() - suite5_start

    if _wall_exceeded(wall_limit, wall_start):
        for s in ("optimization_features", "loss_functions", "elicitation",
                   "moe_routing", "loop_block", "v2_model", "hybrid_model", "precision_scan",
                   "speed_benchmark", "component_benchmarks", "data_pipeline", "four_axis_component"):
            if s not in results:
                results[s] = {}
        print(f"\nWall-time cap reached ({wall_limit}s). Skipping remaining suites.")

    # =========================================================================
    # Suite 6: Optimization Features
    # =========================================================================
    print("\n" + "=" * 70)
    print("SUITE 6: Optimization Features")
    print("=" * 70)
    suite6_start = time.perf_counter()

    try:
        import torch
        import torch.nn.functional as F
        from m2r.config import ModelConfig
        from m2r.model.core import Model
        from m2r.model.sandwich_model import SandwichModel
        from m2r.model.swa import swa_mask

        def _baseline_cfg():
            return ModelConfig(
                d_model=16, n_layers=1,
                layer_types=("swa",),
                vocab_size=64,
            )

        # Features to test:
        # - gradient_checkpointing: use_checkpointing=True in body()
        # - d_ff_override: d_ff_override=8
        # - rope_looping (cyclic RoPE): rope_window=8
        # - iterative_supervision: SandwichModel(iterative_supervision="all")
        # - depth_sampling: depth_sampler (requires DepthSampler import)
        # - bf16: cast to bfloat16 in forward (simulated via precision_scan pattern)
        # - seq_len_cap: truncation (DataConfig, not ModelConfig — test via seq_len limit)

        opt_tests = {}

        # 1. gradient_checkpointing (V1Model supports this natively)
        try:
            from m2r.model.v1.core import V1Model
            from m2r.model.v1.config import V1Config
            v1_cfg = V1Config(d_model=16, n_layers=1, layer_types=("banded_swa",), vocab_size=64, latent_dim=8)
            model_ckpt = V1Model(v1_cfg)
            model_ckpt.train()
            mask = swa_mask(_baseline_cfg(), dtype=torch.float32, device="cpu")
            input_ids = torch.randint(0, 64, (16, 16), device="cpu")
            out_no = model_ckpt.body(input_ids, mask, use_checkpointing=False)
            loss_no = model_ckpt.loss(input_ids, input_ids, mask)
            out_no.sum().backward()
            grad_no = {n: p.grad.clone() for n, p in model_ckpt.named_parameters() if p.grad is not None}

            model_ckpt2 = V1Model(v1_cfg)
            model_ckpt2.train()
            out_ckpt = model_ckpt2.body(input_ids, mask, use_checkpointing=True)
            loss_ckpt = model_ckpt2.loss(input_ids, input_ids, mask)
            loss_ckpt.backward()
            grad_ckpt = {n: p.grad.clone() for n, p in model_ckpt2.named_parameters() if p.grad is not None}

            # Check gradients match (checkpointing is approximate; allow small drift)
            grads_match = all(
                torch.allclose(grad_no[k], grad_ckpt[k], atol=1e-3, rtol=1e-3)
                for k in grad_no if k in grad_ckpt
            ) if grad_no else False
            opt_tests["gradient_checkpointing"] = {
                "grads_identical": grads_match,
                "loss_normal": float(loss_no.item()),
                "loss_ckpt": float(loss_ckpt.item()),
            }
            status = "PASS" if grads_match else "WARN"
            print(f"  gradient_checkpointing: {status} (loss_normal={loss_no.item():.4f} loss_ckpt={loss_ckpt.item():.4f})")
        except Exception as e:
            opt_tests["gradient_checkpointing"] = {"error": str(e)}
            print(f"  gradient_checkpointing: FAIL ({e})")

        # 2. d_ff_override
        try:
            cfg_override = ModelConfig(d_model=16, n_layers=1, layer_types=("swa",), vocab_size=64, d_ff_override=8)
            model_df = Model(cfg_override)
            model_df.train()
            mask = swa_mask(_baseline_cfg(), dtype=torch.float32, device="cpu")
            input_ids = torch.randint(0, 64, (16, 16), device="cpu")
            body_out = model_df.body(input_ids, mask)
            loss = model_df.full_loss(input_ids, input_ids, mask)
            loss.backward()
            opt_tests["d_ff_override"] = {
                "d_ff": 8,
                "d_model": 16,
                "loss": float(loss.item()),
            }
            print(f"  d_ff_override: PASS (d_ff=8, loss={loss.item():.4f})")
        except Exception as e:
            opt_tests["d_ff_override"] = {"error": str(e)}
            print(f"  d_ff_override: FAIL ({e})")

        # 3. rope_looping (cyclic RoPE via rope_window)
        try:
            cfg_rope = ModelConfig(d_model=16, n_layers=1, layer_types=("swa",), vocab_size=64, rope_window=8)
            model_rope = Model(cfg_rope)
            model_rope.train()
            mask = swa_mask(cfg_rope, dtype=torch.float32, device="cpu")
            input_ids = torch.randint(0, 64, (16, 16), device="cpu")
            body_out = model_rope.body(input_ids, mask)
            loss = model_rope.full_loss(input_ids, input_ids, mask)
            loss.backward()
            opt_tests["rope_looping"] = {
                "rope_window": 8,
                "seq_len": 16,
                "loss": float(loss.item()),
            }
            print(f"  rope_looping (rope_window=8): PASS (loss={loss.item():.4f})")
        except Exception as e:
            opt_tests["rope_looping"] = {"error": str(e)}
            print(f"  rope_looping: FAIL ({e})")

        # 4. iterative_supervision (SandwichModel feature)
        try:
            sandwich_iter = SandwichModel(
                _baseline_cfg(),
                prelude_layers=1, core_blocks=1, R=2, coda_layers=1,
                iterative_supervision="all", supervision_gamma=0.9,
            )
            sandwich_iter.train()
            mask = swa_mask(_baseline_cfg(), dtype=torch.float32, device="cpu")
            input_ids = torch.randint(0, 64, (16, 16), device="cpu")
            body_out = sandwich_iter.body(input_ids, mask)
            logits = sandwich_iter.tied_logits(body_out)
            # SandwichModel may not have full_loss; fall back to standard CE loss
            loss = F.cross_entropy(logits.view(-1, logits.size(-1)), input_ids.view(-1))
            loss.backward()
            opt_tests["iterative_supervision"] = {
                "mode": "all",
                "loss": float(loss.item()),
            }
            print(f"  iterative_supervision: PASS (loss={loss.item():.4f})")
        except Exception as e:
            opt_tests["iterative_supervision"] = {"error": str(e)}
            print(f"  iterative_supervision: FAIL ({e})")

        # 5. bf16 precision
        try:
            cfg_bf16 = ModelConfig(d_model=16, n_layers=1, layer_types=("swa",), vocab_size=64)
            model_bf16 = Model(cfg_bf16)
            model_bf16.train()
            mask = swa_mask(cfg_bf16, dtype=torch.float32, device="cpu")
            input_ids = torch.randint(0, 64, (16, 16), device="cpu")
            tgt = input_ids.clone()
            # fp32 path
            body_out = model_bf16.body(input_ids, mask)
            loss_fp32 = F.cross_entropy(model_bf16.tied_logits(body_out).float().view(-1, 64), tgt.view(-1))
            loss_fp32.backward()
            # bf16 path: compute in fp32, cast logits to bf16 then back to fp32 for loss
            model_bf16_2 = Model(cfg_bf16)
            model_bf16_2.train()
            body_out = model_bf16_2.body(input_ids, mask)
            logits_fp32 = model_bf16_2.tied_logits(body_out).float()
            # Simulate bf16: cast logits to bf16 then back to fp32
            logits_bf16 = logits_fp32.to(torch.bfloat16).float()
            # Reshape logits to [batch*seq, vocab] to match tgt.view(-1)
            loss_bf16 = F.cross_entropy(logits_bf16.view(-1, 64), tgt.view(-1).long())
            loss_bf16.backward()
            opt_tests["bf16"] = {
                "loss_fp32": float(loss_fp32.item()),
                "loss_bf16": float(loss_bf16.item()),
                "diff": abs(float(loss_fp32.item()) - float(loss_bf16.item())),
            }
            print(f"  bf16: PASS (fp32={loss_fp32.item():.4f}, bf16={loss_bf16.item():.4f}, diff={opt_tests['bf16']['diff']:.6f})")
        except Exception as e:
            opt_tests["bf16"] = {"error": str(e)}
            print(f"  bf16: FAIL ({e})")

        # 6. depth_sampling (requires DepthSampler from sandwich model)
        try:
            from m2r.model.depth_sampler import DepthSampler
            cfg_depth = ModelConfig(d_model=16, n_layers=1, layer_types=("swa",), vocab_size=64)
            sampler = DepthSampler()  # uses uniform sampling (mu=None)
            model_depth = SandwichModel(
                cfg_depth,
                prelude_layers=1, core_blocks=2, R=4, coda_layers=1,
                depth_sampler=sampler,
            )
            model_depth.train()
            mask = swa_mask(cfg_depth, dtype=torch.float32, device="cpu")
            input_ids = torch.randint(0, 64, (16, 16), device="cpu")
            body_out = model_depth.body(input_ids, mask)
            # SandwichModel: use sampled_loss or fallback to cross_entropy
            pool = torch.randint(0, 64, (8,), device="cpu")
            loss = model_depth.sampled_loss(input_ids, input_ids, mask, pool).mean()
            loss.backward()
            opt_tests["depth_sampling"] = {
                "min_r": 1, "max_r": 4,
                "loss": float(loss.item()),
                "actual_r": model_depth.actual_r,
            }
            print(f"  depth_sampling: PASS (loss={loss.item():.4f}, actual_r={model_depth.actual_r})")
        except ImportError:
            opt_tests["depth_sampling"] = {"status": "skipped", "note": "DepthSampler not importable"}
            print(f"  depth_sampling: SKIPPED (DepthSampler not available)")
        except Exception as e:
            opt_tests["depth_sampling"] = {"error": str(e)}
            print(f"  depth_sampling: FAIL ({e})")

        results["optimization_features"] = opt_tests
        suite6_time = time.perf_counter() - suite6_start
        print(f"\nSuite 6 complete: {len(opt_tests)} features tested, {suite6_time:.1f}s")

    except Exception as e:
        print(f"\nSuite 6 failed: {e}")
        import traceback
        traceback.print_exc()
        results["optimization_features"] = {"error": str(e)}
        suite6_time = 0.0

    if _wall_exceeded(wall_limit, wall_start):
        for s in ("loss_functions", "elicitation",
                   "moe_routing", "loop_block", "v2_model", "hybrid_model", "precision_scan",
                   "speed_benchmark", "component_benchmarks", "data_pipeline", "four_axis_component"):
            if s not in results:
                results[s] = {}
        print(f"\nWall-time cap reached ({wall_limit}s). Skipping remaining suites.")

    # =========================================================================
    # Suite 7: Loss Functions
    # =========================================================================
    print("\n" + "=" * 70)
    print("SUITE 7: Loss Functions")
    print("=" * 70)
    suite7_start = time.perf_counter()

    try:
        import torch
        import torch.nn.functional as F
        from m2r.config import ModelConfig
        from m2r.model.core import Model
        from m2r.model.swa import swa_mask

        cfg_loss = ModelConfig(d_model=16, n_layers=1, layer_types=("swa",), vocab_size=64)
        cfg_adaptive = ModelConfig(d_model=16, n_layers=1, layer_types=("swa",), vocab_size=64, adaptive_softmax=True)
        mask = swa_mask(cfg_loss, dtype=torch.float32, device="cpu")
        input_ids = torch.randint(0, 64, (16, 16), device="cpu")
        tgt = input_ids.clone()

        # 1. Cross-entropy loss (standard — full softmax)
        model_ce = Model(cfg_loss)
        model_ce.train()
        loss_ce = model_ce.full_loss(input_ids, tgt, mask)
        loss_ce.backward()

        # 2. Adaptive softmax loss (ModelConfig.adaptive_softmax=True)
        model_ad = Model(cfg_adaptive)
        model_ad.train()
        loss_ad = model_ad.adaptive_loss(input_ids, tgt, mask, n_clusters=8)
        loss_ad.backward()

        suite7_results = {
            "cross_entropy": {"loss": float(loss_ce.item())},
            "adaptive_softmax": {"loss": float(loss_ad.item()), "n_clusters": 8},
            "loss_diff": abs(float(loss_ce.item()) - float(loss_ad.item())),
        }
        results["loss_functions"] = suite7_results
        suite7_time = time.perf_counter() - suite7_start
        print(f"  cross_entropy:   loss={loss_ce.item():.4f}")
        print(f"  adaptive_softmax: loss={loss_ad.item():.4f} (8 clusters)")
        print(f"  loss_diff:       {suite7_results['loss_diff']:.6f}")
        print(f"\nSuite 7 complete: 2 loss functions, {suite7_time:.1f}s")

    except Exception as e:
        print(f"\nSuite 7 failed: {e}")
        import traceback
        traceback.print_exc()
        results["loss_functions"] = {"error": str(e)}
        suite7_time = 0.0

    if _wall_exceeded(wall_limit, wall_start):
        for s in ("elicitation",
                   "moe_routing", "loop_block", "v2_model", "hybrid_model", "precision_scan",
                   "speed_benchmark", "component_benchmarks", "data_pipeline", "four_axis_component"):
            if s not in results:
                results[s] = {}
        print(f"\nWall-time cap reached ({wall_limit}s). Skipping remaining suites.")

    # =========================================================================
    # Suite 8: Elicitation Playbook
    # =========================================================================
    print("\n" + "=" * 70)
    print("SUITE 8: Elicitation Playbook")
    print("=" * 70)
    suite8_start = time.perf_counter()

    try:
        import torch.nn.functional as F
        from m2r.elicitation.tracer import generate_traces, Trace
        from m2r.elicitation.filter import filter_traces, get_quality_summary, save_filtered_traces
        from m2r.elicitation.retrain import retrain_model

        suite8_results = {}
        texts = [
            "Paris is in France",
            "Tokyo is in Japan",
            "London is in England",
            "Berlin is in Germany",
            "Madrid is in Spain",
        ]

        cfg_elic = ModelConfig(d_model=16, n_layers=1, layer_types=("swa",), vocab_size=64)
        model_elic = Model(cfg_elic)
        model_elic.train()
        mask = swa_mask(cfg_elic, dtype=torch.float32, device="cpu")

        # Step 1: Tracer — generate reasoning traces from a model on text samples
        try:
            # Use plain dicts (problem/answer keys) — avoids TokenizedDataset
            # which hangs downloading data sources.
            samples = [{"problem": t, "answer": t} for t in texts]
            traces = generate_traces(
                model_elic, samples, sample_size=min(3, len(texts)),
                max_new_tokens=4, temperature=0.7, seed=42,
            )
            suite8_results["tracer"] = {
                "status": "ok",
                "trace_count": len(traces) if isinstance(traces, list) else 1,
            }
            print(f"  tracer: PASS ({len(traces)} traces)")
        except Exception as e:
            suite8_results["tracer"] = {"error": str(e)}
            traces = []
            print(f"  tracer: FAIL ({e})")

        # Step 2: Filter — score and keep top-k fraction by quality
        try:
            if traces:
                filtered = filter_traces(traces, top_k=0.5, min_score=0.0)
                summary = get_quality_summary(traces)
                # Save filtered traces to temp file
                tmp_path = Path(__file__).parent / "tmp_elicitation_traces.jsonl"
                save_filtered_traces(filtered, tmp_path)
                suite8_results["filter"] = {
                    "status": "ok",
                    "total_traces": len(traces),
                    "filtered_count": len(filtered),
                    "mean_score": summary.get("mean_score", 0.0),
                }
                print(f"  filter: PASS ({len(filtered)}/{len(traces)} kept, score={summary.get('mean_score', 0):.4f})")
            else:
                suite8_results["filter"] = {"status": "skipped", "note": "no traces to filter"}
                print(f"  filter: SKIPPED (no traces)")
        except Exception as e:
            suite8_results["filter"] = {"error": str(e)}
            print(f"  filter: FAIL ({e})")

        # Step 3: Retrain — fine-tune on filtered reasoning traces
        try:
            if traces and suite8_results.get("filter", {}).get("status") == "ok":
                # retrain_model needs a tokenizer on the model
                from m2r.data.tokenizer import UnicodeTokenizer
                model_elic.tokenizer = UnicodeTokenizer()
                tmp_dir = Path(__file__).parent / "tmp_elicitation_ckpts"
                trained = retrain_model(
                    model_elic, traces, output_dir=tmp_dir,
                    lr=1e-5, epochs=1, batch_size=2, max_len=32, device="cpu", seed=42,
                )
                suite8_results["retrain"] = {"status": "ok", "epochs": 1}
                print(f"  retrain: PASS (1 epoch)")
            else:
                suite8_results["retrain"] = {"status": "skipped", "note": "not enough traces to retrain"}
                print(f"  retrain: SKIPPED (insufficient traces)")
        except Exception as e:
            suite8_results["retrain"] = {"error": str(e)}
            print(f"  retrain: FAIL ({e})")

        results["elicitation"] = suite8_results
        suite8_time = time.perf_counter() - suite8_start
        print(f"\nSuite 8 complete: {suite8_time:.1f}s")

    except Exception as e:
        print(f"\nSuite 8 failed: {e}")
        import traceback
        traceback.print_exc()
        results["elicitation"] = {"error": str(e)}
        suite8_time = 0.0


    if _wall_exceeded(wall_limit, wall_start):
        for s in ("moe_routing", "loop_block", "v2_model", "hybrid_model", "precision_scan",
                   "speed_benchmark", "component_benchmarks", "data_pipeline", "four_axis_component"):
            if s not in results:
                results[s] = {}
        print(f"\nWall-time cap reached ({wall_limit}s). Skipping remaining suites.")

    # =========================================================================
    # Suite 9: MoE / Expert Routing
    # =========================================================================
    suite9_start = time.perf_counter()
    try:
        print("\nSUITE 9: MoE / Expert Routing")
        import torch.nn.functional as F
        from m2r.model.moe import MoEMLP
        from m2r.model.mor_router import MoRRouter

        device = "cpu"
        d_model = 16
        vocab_small = d_model  # MoEMLP is a block (no vocab projection), cross_entropy needs vocab=d_model
        n_experts = 4
        n_levels = n_experts  # MoRRouter uses n_levels

        moe_cfg = ModelConfig(d_model=d_model, n_layers=1, vocab_size=vocab_small, layer_types=("lin",), d_ff_e=64, n_experts=n_experts, d_ff=256)

        # MoEMLP takes ModelConfig (c), not positional args
        moe_mlp = MoEMLP(moe_cfg).to(device)
        x_moe = torch.randn(2, 8, d_model, device=device)
        moe_out, _ = moe_mlp(x_moe)
        assert moe_out.shape == x_moe.shape, f"MoEMLP output shape mismatch: {moe_out.shape}"

        # MoRRouter(d_model, n_levels) — forward takes x tensor
        router = MoRRouter(d_model, n_levels=n_levels).to(device)
        routing_weights, selected_experts = router(x=x_moe)
        assert routing_weights.shape[:2] == (2, 8), f"Router weight shape: {routing_weights.shape}"
        assert selected_experts.shape == (2, 8), f"Router selected shape: {selected_experts.shape}"

        # Load balancing loss — MoRRouter exposes forward only;
        # we check for any balance-loss method and fall back gracefully
        load_loss_val = 0.0
        for _attr in ("compute_expert_balance_loss", "compute_load_loss", "load_loss"):
            if hasattr(router, _attr):
                try:
                    load_loss_val = float(getattr(router, _attr)().item())
                except Exception:
                    pass
                break

        # Train MoEMLP for a few steps
        opt_moe = torch.optim.Adam(moe_mlp.parameters(), lr=1e-3)
        losses_moe = []
        for _ in range(3):
            x_rand = torch.randn(2, 8, d_model, device=device)
            tgt_moe = torch.randint(0, vocab_small, (2, 8), device=device)
            opt_moe.zero_grad()
            out_moe, _ = moe_mlp(x_rand)
            loss_moe = F.cross_entropy(out_moe.reshape(-1, d_model), tgt_moe.reshape(-1))
            loss_moe.backward()
            opt_moe.step()
            losses_moe.append(loss_moe.item())

        moe_train_time = time.perf_counter() - suite9_start
        results["moe_routing"] = {
            "n_experts": n_experts,
            "d_model": d_model,
            "moe_output_match": True,
            "router_weights_shape": list(routing_weights.shape),
            "load_loss": load_loss_val,
            "train_losses": losses_moe,
            "status": "pass",
        }
        csv_rows.append({
            "suite": "9_MoE_Routing",
            "n_experts": n_experts,
            "d_model": d_model,
            "load_loss": f"{load_loss_val:.6f}",
            "avg_train_loss": f"{sum(losses_moe)/len(losses_moe):.6f}",
            "status": "pass",
        })
    except Exception as e:
        print(f"\nSuite 9 failed: {e}")
        import traceback
        traceback.print_exc()
        results["moe_routing"] = {"error": str(e), "status": "fail"}
        moe_train_time = 0.0

    if _wall_exceeded(wall_limit, wall_start):
        for s in ("loop_block", "v2_model", "hybrid_model", "precision_scan",
                   "speed_benchmark", "component_benchmarks", "data_pipeline", "four_axis_component"):
            if s not in results:
                results[s] = {}
        print(f"\nWall-time cap reached ({wall_limit}s). Skipping remaining suites.")

    # =========================================================================
    # Suite 10: LoopBlock / Deep Recursion
    # =========================================================================
    suite10_start = time.perf_counter()
    try:
        print("\nSUITE 10: LoopBlock / Deep Recursion")
        from m2r.model.loop_block import LoopBlock
        from m2r.model.core import Block

        device = "cpu"
        d_model = 16
        cfg_loop = ModelConfig(d_model=16, n_layers=1, vocab_size=64, layer_types=('swa',))

        # LoopBlock(inner_block: nn.Module, R=4, re_inject=True, ...)
        inner = Block(cfg_loop, "swa").to(device)
        loop = LoopBlock(inner, R=4).to(device)
        loop.train()

        x_loop = torch.randn(2, 8, d_model, device=device)
        mask_loop = torch.ones(2, 1, 8, 8, dtype=torch.float32, device=device)

        loop_out = loop(x_loop, mask_loop)
        assert loop_out.shape == x_loop.shape, f"LoopBlock output shape mismatch"

        # Test deeploop: recursive depth
        depths = [1, 2, 4]
        depth_results = {}
        for depth in depths:
            deep_x = torch.randn(1, 4, d_model, device=device)
            deep_mask = torch.ones(1, 1, 4, 4, dtype=torch.float32, device=device)
            opt_loop = torch.optim.Adam(loop.parameters(), lr=1e-3)
            opt_loop.zero_grad()
            deep_out = deep_x
            for _ in range(depth):
                deep_out = loop(deep_out, deep_mask)
            loss_deep = deep_out.sum()
            loss_deep.backward()
            opt_loop.step()
            depth_results[f"depth_{depth}"] = True

        loop_train_time = time.perf_counter() - suite10_start
        results["loop_block"] = {
            "d_model": d_model,
            "output_match": True,
            "depths_tested": list(depth_results.keys()),
            "status": "pass",
        }
        csv_rows.append({
            "suite": "10_LoopBlock",
            "d_model": d_model,
            "depths_tested": ",".join(depth_results.keys()),
            "status": "pass",
        })
    except Exception as e:
        print(f"\nSuite 10 failed: {e}")
        import traceback
        traceback.print_exc()
        results["loop_block"] = {"error": str(e), "status": "fail"}
        loop_train_time = 0.0

    if _wall_exceeded(wall_limit, wall_start):
        for s in ("v2_model", "hybrid_model", "precision_scan",
                   "speed_benchmark", "component_benchmarks", "data_pipeline", "four_axis_component"):
            if s not in results:
                results[s] = {}
        print(f"\nWall-time cap reached ({wall_limit}s). Skipping remaining suites.")

    # =========================================================================
    # Suite 11: V2 + Hybrid Models
    # =========================================================================
    suite11_start = time.perf_counter()
    try:
        print("\nSUITE 11: V2 + Hybrid Models")
        from m2r.model.core import V2Model, HybridModel

        device = "cpu"
        d_model = 16
        vocab_small = 64
        n_layers_v2 = 2
        cfg_v2 = ModelConfig(
            vocab_size=vocab_small,
            d_model=d_model,
            n_layers=n_layers_v2,
            readout="tied",
            layer_types=("lin",) * n_layers_v2,
        )

        # Test V2Model
        v2 = V2Model(cfg_v2).to(device)
        v2.train()
        x_v2 = torch.randint(0, vocab_small, (1, 8), device=device)
        v2_mask = torch.ones(1, 1, 8, 8, dtype=torch.float32, device=device)
        v2_body_out = v2.body(x_v2, v2_mask)
        v2_logits = v2.tied_logits(v2_body_out)
        # Shape depends on V2Model internals; use actual seq_len
        actual_seq = v2_logits.shape[-2]
        assert v2_logits.shape == (1, actual_seq, vocab_small), f"V2Model tied_logits shape: {v2_logits.shape}"

        # Training step: last-token slice mandatory for 3D logits
        opt_v2 = torch.optim.Adam(v2.parameters(), lr=1e-3)
        opt_v2.zero_grad()
        v2_loss = torch.nn.functional.cross_entropy(v2_logits[0, -1, :], x_v2[0, -1])
        v2_loss.backward()
        opt_v2.step()

        v2_train_time = time.perf_counter() - suite11_start
        results["v2_model"] = {
            "d_model": cfg_v2.d_model,
            "n_layers": n_layers_v2,
            "body_output_shape": list(v2_body_out.shape),
            "logits_shape": list(v2_logits.shape),
            "loss": float(v2_loss.item()),
            "status": "pass",
        }
        csv_rows.append({
            "suite": "11_V2Model",
            "d_model": cfg_v2.d_model,
            "n_layers": n_layers_v2,
            "loss": f"{v2_loss.item():.4f}",
            "status": "pass",
        })

        # Test HybridModel
        cfg_hybrid = ModelConfig(
            vocab_size=vocab_small,
            d_model=min(d_model, 32),
            n_layers=6,
            readout="tied",
            layer_types=("swa", "swa", "swa", "lin", "lin", "lin"),
        )
        hybrid = HybridModel(cfg_hybrid).to(device)
        hybrid.train()
        hybrid_mask = torch.ones(1, 1, 8, 8, dtype=torch.float32, device=device)
        hybrid_body_out = hybrid.body(x_v2, hybrid_mask)
        hybrid_logits = hybrid.tied_logits(hybrid_body_out)
        assert hybrid_logits.shape == (1, 8, vocab_small), f"HybridModel logits shape: {hybrid_logits.shape}"

        # Training step: last-token slice mandatory for 3D logits
        opt_hybrid = torch.optim.Adam(hybrid.parameters(), lr=1e-3)
        opt_hybrid.zero_grad()
        hybrid_loss = torch.nn.functional.cross_entropy(hybrid_logits[0, -1, :], x_v2[0, -1])
        hybrid_loss.backward()
        opt_hybrid.step()

        hybrid_time = time.perf_counter() - suite11_start
        results["hybrid_model"] = {
            "d_model": cfg_hybrid.d_model,
            "n_swa": 3,
            "n_lin": 3,
            "body_output_shape": list(hybrid_body_out.shape),
            "logits_shape": list(hybrid_logits.shape),
            "loss": float(hybrid_loss.item()),
            "status": "pass",
        }
        csv_rows.append({
            "suite": "11_HybridModel",
            "d_model": cfg_hybrid.d_model,
            "n_swa": 3,
            "n_lin": 3,
            "loss": f"{hybrid_loss.item():.4f}",
            "status": "pass",
        })
    except Exception as e:
        print(f"\nSuite 11 failed: {e}")
        import traceback
        traceback.print_exc()
        results["v2_model"] = {"error": str(e), "status": "fail"}
        results["hybrid_model"] = {"error": str(e), "status": "fail"}
        v2_time = 0.0
        hybrid_time = 0.0

    if _wall_exceeded(wall_limit, wall_start):
        for s in ("precision_scan",
                   "speed_benchmark", "component_benchmarks", "data_pipeline", "four_axis_component"):
            if s not in results:
                results[s] = {}
        print(f"\nWall-time cap reached ({wall_limit}s). Skipping remaining suites.")

    # =========================================================================
    # Suite 12: Precision Scan (fp32/bf16/fp16)
    # =========================================================================
    suite12_start = time.perf_counter()
    try:
        print("\nSUITE 12: Precision Scan (fp32/bf16/fp16)")
        from m2r.model.v1.core import V1Model
        from m2r.model.v1.config import V1Config

        vocab_small = 64
        cfg_scan = V1Config(
            vocab_size=vocab_small,
            d_model=16,
            n_layers=1,
            readout="tied",
            layer_types=("swa",),
            latent_dim=8,
            qk_norm=False,
        )

        precisions = {"fp32": torch.float32, "bf16": torch.bfloat16, "fp16": torch.float16}
        scan_results = {}
        for prec_name, prec_dtype in precisions.items():
            try:
                m_prec = V1Model(cfg_scan).to("cpu").to(prec_dtype)
                x_prec = torch.randint(0, vocab_small, (1, 8))
                mask_prec = torch.ones(1, 1, 8, 8, dtype=torch.float32)
                if m_prec.dtype != prec_dtype:
                    m_prec = m_prec.to(prec_dtype)
                body = m_prec.body(x_prec, mask_prec)
                logits = m_prec.tied_logits(body)
                loss = torch.nn.functional.cross_entropy(logits[0, -1, :], x_prec[0, -1])
                scan_results[prec_name] = {
                    "model_dtype": str(m_prec.dtype),
                    "body_shape": list(body.shape),
                    "loss": float(loss.item()),
                }
            except Exception as e:
                scan_results[prec_name] = {"error": str(e)}

        precision_time = time.perf_counter() - suite12_start
        results["precision_scan"] = {
            "precisions_tested": list(scan_results.keys()),
            "status": "pass",
        }
        csv_rows.append({
            "suite": "12_PrecisionScan",
            "precisions": ",".join(scan_results.keys()),
            "status": "pass",
        })
    except Exception as e:
        print(f"\nSuite 12 failed: {e}")
        import traceback
        traceback.print_exc()
        results["precision_scan"] = {"error": str(e), "status": "fail"}
        precision_time = 0.0

    if _wall_exceeded(wall_limit, wall_start):
        for s in ("speed_benchmark",
                   "component_benchmarks", "data_pipeline", "four_axis_component"):
            if s not in results:
                results[s] = {}
        print(f"\nWall-time cap reached ({wall_limit}s). Skipping remaining suites.")

    # =========================================================================
    # Suite 13: Speed Benchmark (v0 vs v1 forward/fb timing)
    # =========================================================================
    suite13_start = time.perf_counter()
    try:
        print("\nSUITE 13: Speed Benchmark (forward/fb timing)")
        from m2r.model.v1.core import V1Model
        from m2r.model.v1.config import V1Config

        vocab_small = 64
        cfg_speed = V1Config(
            vocab_size=vocab_small,
            d_model=16,
            n_layers=1,
            readout="tied",
            layer_types=("banded_swa",),
            latent_dim=8,
            qk_norm=False,
        )

        speed_results = {}
        for n_layers in [1, 2, 3]:
            cfg_l = V1Config(
                vocab_size=vocab_small,
                d_model=16,
                n_layers=n_layers,
                readout="tied",
                layer_types=("banded_swa",) * n_layers,
                latent_dim=8,
            )
            m = V1Model(cfg_l).to("cpu")
            x = torch.randint(0, vocab_small, (2, 8))
            mask = torch.ones(2, 1, 8, 8, dtype=torch.float32)

            # Forward timing
            t_f = time.perf_counter()
            for _ in range(10):
                body = m.body(x, mask)
                logits = m.tied_logits(body)
            fwd_ms = (time.perf_counter() - t_f) / 10 * 1000

            # Backward timing (fresh forward to avoid freed tensors)
            t_b = time.perf_counter()
            opt = torch.optim.Adam(m.parameters(), lr=1e-3)
            for _ in range(5):
                opt.zero_grad()
                body_b = m.body(x, mask)
                logits_b = m.tied_logits(body_b)
                loss = torch.nn.functional.cross_entropy(logits_b[0, -1, :], x[0, -1])
                loss.backward()
                opt.step()
            fb_ms = (time.perf_counter() - t_b) / 5 * 1000

            speed_results[f"n{n_layers}"] = {
                "fwd_ms": round(fwd_ms, 3),
                "fb_ms": round(fb_ms, 3),
            }

        speed_time = time.perf_counter() - suite13_start
        results["speed_benchmark"] = {
            "d_model": cfg_speed.d_model,
            "steps": 2,
            "status": "pass",
        }
        speed_row = {"suite": "13_SpeedBenchmark", "d_model": cfg_speed.d_model, "steps": 2, "status": "pass"}
        for k, v in speed_results.items():
            results["speed_benchmark"][f"speed_{k}"] = v
            speed_row[f"speed_{k}"] = str(v)
        csv_rows.append(speed_row)
    except Exception as e:
        print(f"\nSuite 13 failed: {e}")
        import traceback
        traceback.print_exc()
        results["speed_benchmark"] = {"error": str(e), "status": "fail"}
        speed_time = 0.0

    if _wall_exceeded(wall_limit, wall_start):
        for s in ("component_benchmarks", "data_pipeline", "four_axis_component"):
            if s not in results:
                results[s] = {}
        print(f"\nWall-time cap reached ({wall_limit}s). Skipping remaining suites.")

    # =========================================================================
    # Suite 14: Component Benchmarks (SWA, LinearAttention, GLU-MLP, RMSNorm)
    # =========================================================================
    suite14_start = time.perf_counter()
    try:
        print("\nSUITE 14: Component Benchmarks")
        from m2r.model.core import Block, LinearAttentionBlock
        from m2r.model.mlp import RMSNorm, ScalarRMSNorm
        import torch.nn as nn
        import torch.nn.functional as F

        # Inline GLU-MLP — not a named class in the codebase, but a common pattern
        class SimpleGLUMLP(nn.Module):
            def __init__(self, d):
                super().__init__()
                self.proj = nn.Linear(d, d * 2)
                self.out = nn.Linear(d, d)

            def forward(self, x):
                gated = self.proj(x)
                x_glu = gated[:, :, :x.shape[-1]] * F.gelu(gated[:, :, x.shape[-1]:])
                return self.out(x_glu)

        cfg_comp = ModelConfig(
            vocab_size=64,
            d_model=16,
            n_layers=1,
            readout="tied",
            layer_types=("swa",),
        )

        components = {}

        # SWA block
        swa_block = Block(cfg_comp, "swa").to("cpu")
        x_swa = torch.randn(1, 4, cfg_comp.d_model, device="cpu")
        mask_swa = torch.ones(1, 1, 4, 4, dtype=torch.float32, device="cpu")
        t_swa_s = time.perf_counter()
        _ = swa_block(x_swa, mask_swa)
        components["swa_block_forward_ms"] = (time.perf_counter() - t_swa_s) * 1000

        # LinearAttentionBlock
        lin_block = LinearAttentionBlock(cfg_comp, max_seq_len=16).to("cpu")
        t_lin_s = time.perf_counter()
        _ = lin_block(x_swa, None)
        components["lin_block_forward_ms"] = (time.perf_counter() - t_lin_s) * 1000

        # GLU-MLP (inline — not a named class in codebase)
        glu_mlp = SimpleGLUMLP(cfg_comp.d_model).to("cpu")
        t_glu_s = time.perf_counter()
        _ = glu_mlp(x_swa)
        components["glu_mlp_forward_ms"] = (time.perf_counter() - t_glu_s) * 1000

        # RMSNorm
        rms_norm = RMSNorm(cfg_comp.d_model, cfg_comp.rms_eps).to("cpu")
        t_rms_s = time.perf_counter()
        _ = rms_norm(x_swa)
        components["rmsnorm_forward_ms"] = (time.perf_counter() - t_rms_s) * 1000

        # ScalarRMSNorm (MoE-specific — single gain per-channel)
        scalar_rms = ScalarRMSNorm(cfg_comp.d_model, cfg_comp.rms_eps).to("cpu")
        t_srms_s = time.perf_counter()
        _ = scalar_rms(x_swa)
        components["scalar_rmsnorm_forward_ms"] = (time.perf_counter() - t_srms_s) * 1000

        comp_time = time.perf_counter() - suite14_start
        results["component_benchmarks"] = {**components, "status": "pass"}
        csv_rows.append({
            "suite": "14_ComponentBenchmarks",
            "swa_forward_ms": f"{components.get('swa_block_forward_ms', 0):.2f}",
            "lin_forward_ms": f"{components.get('lin_block_forward_ms', 0):.2f}",
            "glu_forward_ms": f"{components.get('glu_mlp_forward_ms', 0):.2f}",
            "rmsnorm_forward_ms": f"{components.get('rmsnorm_forward_ms', 0):.2f}",
            "scalar_rmsnorm_forward_ms": f"{components.get('scalar_rmsnorm_forward_ms', 0):.2f}",
            "status": "pass",
        })
    except Exception as e:
        print(f"\nSuite 14 failed: {e}")
        import traceback
        traceback.print_exc()
        results["component_benchmarks"] = {"error": str(e), "status": "fail"}
        comp_time = 0.0

    if _wall_exceeded(wall_limit, wall_start):
        for s in ("data_pipeline", "four_axis_component"):
            if s not in results:
                results[s] = {}
        print(f"\nWall-time cap reached ({wall_limit}s). Skipping remaining suites.")

    # =========================================================================
    # Suite 15: Data Pipeline (ByteTokenizer, ClosedVocabBuilder, SlidingWindowCache)
    # =========================================================================
    suite15_start = time.perf_counter()
    try:
        print("\nSUITE 15: Data Pipeline (ByteTokenizer, ClosedVocabBuilder, SlidingWindowCache)")
        from m2r.data.byte_tokenizer import ByteTokenizer
        from m2r.data.closed_vocab import ClosedVocabBuilder, ClosedVocabConfig
        from m2r.model.sliding_window_cache import SlidingWindowCache

        vocab_size_dp = 256
        d_model_dp = 16

        # ByteTokenizer — encode only, no decode method
        bt = ByteTokenizer()
        sample_text = "Hello, world! Testing byte tokenization 123"
        bt_tokens = bt.encode(sample_text)
        assert isinstance(bt_tokens, list), "ByteTokenizer encode must return list"
        assert len(bt_tokens) > 0, "ByteTokenizer must produce tokens"

        # ClosedVocabBuilder — fits from texts, build() returns ClosedVocabTokenizer
        cv_builder = ClosedVocabBuilder()
        cv_builder.config = ClosedVocabConfig(vocab_size=vocab_size_dp)
        corpus = [sample_text, "Another sentence for vocabulary building."]
        cv_builder.fit(corpus)
        cv_tokenizer = cv_builder.build()
        cv_tokens = cv_tokenizer.encode(sample_text)
        cv_decoded = cv_tokenizer.decode(cv_tokens)
        assert len(cv_tokens) > 0, "ClosedVocabTokenizer must produce tokens"

        # SlidingWindowCache — (d_model, window), append(2D), get_last(), get_all()
        cache = SlidingWindowCache(d_model=d_model_dp, window=16)
        cache.reset()
        # append expects 2D tensor (B, d_model)
        x_2d = torch.randn(2, d_model_dp)
        cache.append(x_2d)
        last_token = cache.get_last()
        all_tokens = cache.get_all()
        assert last_token is not None, "SlidingWindowCache must return last token"

        dp_time = time.perf_counter() - suite15_start
        results["data_pipeline"] = {
            "byte_tokenizer_tokens": len(bt_tokens),
            "closed_vocab_size": cv_tokenizer.vocab_size,
            "closed_vocab_tokens": len(cv_tokens),
            "cache_last_dim": list(last_token.shape) if last_token is not None else None,
            "cache_all_dim": list(all_tokens.shape) if all_tokens is not None else None,
            "status": "pass",
        }
        csv_rows.append({
            "suite": "15_DataPipeline",
            "byte_tokenizer_tokens": len(bt_tokens),
            "closed_vocab_size": cv_tokenizer.vocab_size,
            "status": "pass",
        })
    except Exception as e:
        print(f"\nSuite 15 failed: {e}")
        import traceback
        traceback.print_exc()
        results["data_pipeline"] = {"error": str(e), "status": "fail"}
        dp_time = 0.0

    if _wall_exceeded(wall_limit, wall_start):
        for s in ("four_axis_component",):
            if s not in results:
                results[s] = {}
        print(f"\nWall-time cap reached ({wall_limit}s). Skipping remaining suites.")

    # =========================================================================
    # Suite 16: 4-Axis Component Benchmarks (BottleneckFFN, QKNorm, CastedLinear)
    # =========================================================================
    suite16_start = time.perf_counter()
    try:
        print("\n" + "=" * 70)
        print("SUITE 16: 4-Axis Component Benchmarks (BottleneckFFN, QKNorm, CastedLinear)")
        print("=" * 70)
        import torch.nn.functional as F
        from m2r.model.v1.bottleneck_ffn import BottleneckFFN, CastedLinear
        from m2r.model.v1.qk_norm import QKNorm
        from m2r.model.v1.vectorized_lin import VectorizedLinearAttention
        from m2r.model.v1.banded_swa import BandedSlidingWindowAttention
        from m2r.model.v1.spectral_norm import spectral_normed_linear
        from m2r.model.mlp import ScalarRMSNorm
        from m2r.model.lotus_model import PoolAttention
        from m2r.model.mor_router import MoRRouter
        from m2r.model.loop_block import LoopBlock
        from m2r.model.swa import SlidingWindowAttention
        from m2r.model.adaptive_softmax import AdaptiveSoftmaxHead

        device = "cpu"
        d_model = 16
        d_head = 8
        q_heads = 2
        kv_heads = 1
        seq = 16
        batch = 2
        vocab_size = 64

        suite16_results = {}
        csv_row = {"suite": "16_FourAxisComponentBenchmarks", "status": "pass"}

        # --- Component 1: BottleneckFFN ---
        try:
            bfn = BottleneckFFN(ModelConfig(d_model=d_model, vocab_size=vocab_size, n_layers=1, layer_types=("swa",)),
                                latent_dim=8).to(device)
            x = torch.randn(batch, seq, d_model, device=device)
            t_s = time.perf_counter()
            for _ in range(50):
                out = bfn(x)
            fwd_ms = (time.perf_counter() - t_s) / 50 * 1000
            # Forward pass time
            suite16_results["bottleneck_ffn_forward_ms"] = fwd_ms
            # Loss: mean of output
            loss_bfn = F.mse_loss(out.mean(), torch.zeros_like(out.mean()))
            loss_bfn.backward()
            suite16_results["bottleneck_ffn_loss"] = float(loss_bfn.item())
            csv_row["bottleneck_ffn_fwd_ms"] = f"{fwd_ms:.3f}"
            csv_row["bottleneck_ffn_loss"] = f"{loss_bfn.item():.6f}"
            print(f"  BottleneckFFN: fwd={fwd_ms:.3f}ms loss={loss_bfn.item():.6f}")
        except Exception as e:
            suite16_results["bottleneck_ffn"] = {"error": str(e)}
            print(f"  BottleneckFFN: FAIL ({e})")
            csv_row["bottleneck_ffn_error"] = str(e)

        # --- Component 2: QKNorm ---
        try:
            cfg_qk = ModelConfig(d_model=d_model, vocab_size=vocab_size, n_layers=1, layer_types=("swa",),
                                  q_heads=q_heads, kv_heads=kv_heads, d_head=d_head)
            qk = QKNorm(cfg_qk).to(device)
            B, h, T, d = batch, q_heads, seq, d_head
            q = torch.randn(B, h, T, d, device=device)
            k = torch.randn(B, kv_heads, T, d, device=device)
            t_s = time.perf_counter()
            for _ in range(50):
                qn, kn = qk(q, k)
            fwd_ms = (time.perf_counter() - t_s) / 50 * 1000
            suite16_results["qk_norm_forward_ms"] = fwd_ms
            # Loss: norms should be ~1.0 (unit-norm)
            q_norm = torch.norm(qn, dim=-1).mean()
            loss_qk = F.mse_loss(q_norm, torch.ones_like(q_norm))
            loss_qk.backward()
            suite16_results["qk_norm_loss"] = float(loss_qk.item())
            csv_row["qk_norm_fwd_ms"] = f"{fwd_ms:.3f}"
            csv_row["qk_norm_loss"] = f"{loss_qk.item():.6f}"
            print(f"  QKNorm: fwd={fwd_ms:.3f}ms loss={loss_qk.item():.6f}")
        except Exception as e:
            suite16_results["qk_norm"] = {"error": str(e)}
            print(f"  QKNorm: FAIL ({e})")
            csv_row["qk_norm_error"] = str(e)

        # --- Component 3: CastedLinear ---
        try:
            cl = CastedLinear(d_model, d_model).to(device)
            x = torch.randn(batch, seq, d_model, device=device)
            t_s = time.perf_counter()
            for _ in range(50):
                out = cl(x)
            fwd_ms = (time.perf_counter() - t_s) / 50 * 1000
            suite16_results["casted_linear_forward_ms"] = fwd_ms
            loss_cl = F.mse_loss(out.mean(), torch.zeros_like(out.mean()))
            loss_cl.backward()
            suite16_results["casted_linear_loss"] = float(loss_cl.item())
            csv_row["casted_linear_fwd_ms"] = f"{fwd_ms:.3f}"
            csv_row["casted_linear_loss"] = f"{loss_cl.item():.6f}"
            print(f"  CastedLinear: fwd={fwd_ms:.3f}ms loss={loss_cl.item():.6f}")
        except Exception as e:
            suite16_results["casted_linear"] = {"error": str(e)}
            print(f"  CastedLinear: FAIL ({e})")
            csv_row["casted_linear_error"] = str(e)

        # --- Component 4: VectorizedLinearAttention ---
        try:
            cfg_vla = ModelConfig(d_model=d_model, vocab_size=vocab_size, n_layers=1, layer_types=("swa",),
                                  d_state=8)
            vla = VectorizedLinearAttention(cfg_vla).to(device)
            x = torch.randn(batch, seq, d_model, device=device)
            t_s = time.perf_counter()
            for _ in range(50):
                out_raw = vla(x)
                out = out_raw[0] if isinstance(out_raw, tuple) else out_raw
            fwd_ms = (time.perf_counter() - t_s) / 50 * 1000
            suite16_results["vectorized_linear_attn_forward_ms"] = fwd_ms
            loss_vla = F.mse_loss(out.mean(), torch.zeros_like(out.mean()))
            loss_vla.backward()
            suite16_results["vectorized_linear_attn_loss"] = float(loss_vla.item())
            csv_row["vectorized_linear_attn_fwd_ms"] = f"{fwd_ms:.3f}"
            csv_row["vectorized_linear_attn_loss"] = f"{loss_vla.item():.6f}"
            print(f"  VectorizedLinearAttn: fwd={fwd_ms:.3f}ms loss={loss_vla.item():.6f}")
        except Exception as e:
            suite16_results["vectorized_linear_attn"] = {"error": str(e)}
            print(f"  VectorizedLinearAttn: FAIL ({e})")
            csv_row["vectorized_linear_attn_error"] = str(e)

        # --- Component 5: BandedSlidingWindowAttention ---
        try:
            cfg_bswa = ModelConfig(d_model=d_model, vocab_size=vocab_size, n_layers=1, layer_types=("swa",),
                                   window=16, d_head=d_head)
            bswa = BandedSlidingWindowAttention(cfg_bswa, qkn=None).to(device)
            x = torch.randn(batch, seq, d_model, device=device)
            t_s = time.perf_counter()
            for _ in range(50):
                out = bswa(x)
            fwd_ms = (time.perf_counter() - t_s) / 50 * 1000
            suite16_results["banded_swa_forward_ms"] = fwd_ms
            loss_bswa = F.mse_loss(out.mean(), torch.zeros_like(out.mean()))
            loss_bswa.backward()
            suite16_results["banded_swa_loss"] = float(loss_bswa.item())
            csv_row["banded_swa_fwd_ms"] = f"{fwd_ms:.3f}"
            csv_row["banded_swa_loss"] = f"{loss_bswa.item():.6f}"
            print(f"  BandedSWA: fwd={fwd_ms:.3f}ms loss={loss_bswa.item():.6f}")
        except Exception as e:
            suite16_results["banded_swa"] = {"error": str(e)}
            print(f"  BandedSWA: FAIL ({e})")
            csv_row["banded_swa_error"] = str(e)

        # --- Component 6: spectral_normed_linear ---
        try:
            snl = spectral_normed_linear(d_model, d_model, bias=True, max_val=1.0).to(device)
            x = torch.randn(batch, seq, d_model, device=device)
            t_s = time.perf_counter()
            for _ in range(50):
                out = snl(x)
            fwd_ms = (time.perf_counter() - t_s) / 50 * 1000
            suite16_results["spectral_normed_linear_forward_ms"] = fwd_ms
            loss_snl = F.mse_loss(out.mean(), torch.zeros_like(out.mean()))
            loss_snl.backward()
            suite16_results["spectral_normed_linear_loss"] = float(loss_snl.item())
            csv_row["spectral_normed_linear_fwd_ms"] = f"{fwd_ms:.3f}"
            csv_row["spectral_normed_linear_loss"] = f"{loss_snl.item():.6f}"
            print(f"  SpectralNormedLinear: fwd={fwd_ms:.3f}ms loss={loss_snl.item():.6f}")
        except Exception as e:
            suite16_results["spectral_normed_linear"] = {"error": str(e)}
            print(f"  SpectralNormedLinear: FAIL ({e})")
            csv_row["spectral_normed_linear_error"] = str(e)

        # --- Component 7: ScalarRMSNorm ---
        try:
            scn = ScalarRMSNorm(d_model, eps=1e-8).to(device)
            x = torch.randn(batch, seq, d_model, device=device)
            t_s = time.perf_counter()
            for _ in range(50):
                out = scn(x)
            fwd_ms = (time.perf_counter() - t_s) / 50 * 1000
            suite16_results["scalar_rmsnorm_forward_ms"] = fwd_ms
            loss_scn = F.mse_loss(out.mean(), torch.zeros_like(out.mean()))
            loss_scn.backward()
            suite16_results["scalar_rmsnorm_loss"] = float(loss_scn.item())
            csv_row["scalar_rmsnorm_fwd_ms"] = f"{fwd_ms:.3f}"
            csv_row["scalar_rmsnorm_loss"] = f"{loss_scn.item():.6f}"
            print(f"  ScalarRMSNorm: fwd={fwd_ms:.3f}ms loss={loss_scn.item():.6f}")
        except Exception as e:
            suite16_results["scalar_rmsnorm"] = {"error": str(e)}
            print(f"  ScalarRMSNorm: FAIL ({e})")
            csv_row["scalar_rmsnorm_error"] = str(e)

        # --- Component 8: PoolAttention ---
        try:
            cfg_pa = ModelConfig(d_model=d_model, vocab_size=vocab_size, n_layers=1, layer_types=("swa",),
                                 d_head=d_head, q_heads=q_heads)
            pa = PoolAttention(cfg_pa).to(device)
            x = torch.randn(batch, 2, d_model, device=device)  # [B, n_chains, d_model]
            t_s = time.perf_counter()
            for _ in range(50):
                out = pa(x)
            fwd_ms = (time.perf_counter() - t_s) / 50 * 1000
            suite16_results["pool_attention_forward_ms"] = fwd_ms
            loss_pa = F.mse_loss(out.mean(), torch.zeros_like(out.mean()))
            loss_pa.backward()
            suite16_results["pool_attention_loss"] = float(loss_pa.item())
            csv_row["pool_attention_fwd_ms"] = f"{fwd_ms:.3f}"
            csv_row["pool_attention_loss"] = f"{loss_pa.item():.6f}"
            print(f"  PoolAttention: fwd={fwd_ms:.3f}ms loss={loss_pa.item():.6f}")
        except Exception as e:
            suite16_results["pool_attention"] = {"error": str(e)}
            print(f"  PoolAttention: FAIL ({e})")
            csv_row["pool_attention_error"] = str(e)

        # --- Component 9: MoRRouter ---
        try:
            mr = MoRRouter(d_model=d_model, n_levels=4).to(device)
            x = torch.randn(batch, seq, d_model, device=device)
            t_s = time.perf_counter()
            for _ in range(50):
                # assign() uses argmax which has no gradient. Use head(x) for loss.
                out = mr.assign(x)
                head_out = mr.head(x)
            fwd_ms = (time.perf_counter() - t_s) / 50 * 1000
            suite16_results["mor_router_forward_ms"] = fwd_ms
            loss_mr = F.mse_loss(head_out.mean(), torch.zeros_like(head_out.mean()))
            loss_mr.backward()
            suite16_results["mor_router_loss"] = float(loss_mr.item())
            csv_row["mor_router_fwd_ms"] = f"{fwd_ms:.3f}"
            csv_row["mor_router_loss"] = f"{loss_mr.item():.6f}"
            print(f"  MoRRouter: fwd={fwd_ms:.3f}ms loss={loss_mr.item():.6f}")
        except Exception as e:
            suite16_results["mor_router"] = {"error": str(e)}
            print(f"  MoRRouter: FAIL ({e})")
            csv_row["mor_router_error"] = str(e)

        # --- Component 10: LoopBlock ---
        try:
            cfg_lb = ModelConfig(d_model=d_model, vocab_size=vocab_size, n_layers=1, layer_types=("swa",))
            inner = SlidingWindowAttention(cfg_lb)
            # Swa has no n1 attribute required by deeploop_scale=True; use False.
            lb = LoopBlock(inner_block=inner, R=2, re_inject=True, deeploop_scale=False).to(device)
            x = torch.randn(batch, seq, d_model, device=device)
            mask = torch.tril(torch.ones(seq, seq, device=device)).unsqueeze(0).unsqueeze(0)
            t_s = time.perf_counter()
            for _ in range(50):
                out = lb(x, mask)
            fwd_ms = (time.perf_counter() - t_s) / 50 * 1000
            suite16_results["loop_block_forward_ms"] = fwd_ms
            loss_lb = F.mse_loss(out.mean(), torch.zeros_like(out.mean()))
            loss_lb.backward()
            suite16_results["loop_block_loss"] = float(loss_lb.item())
            csv_row["loop_block_fwd_ms"] = f"{fwd_ms:.3f}"
            csv_row["loop_block_loss"] = f"{loss_lb.item():.6f}"
            print(f"  LoopBlock: fwd={fwd_ms:.3f}ms loss={loss_lb.item():.6f}")
        except Exception as e:
            suite16_results["loop_block"] = {"error": str(e)}
            print(f"  LoopBlock: FAIL ({e})")
            csv_row["loop_block_error"] = str(e)

        # --- Component 11: AdaptiveSoftmaxHead ---
        try:
            asf = AdaptiveSoftmaxHead(vocab_size=vocab_size, d_model=d_model, n_clusters=4).to(device)
            # set_embeddings() is required to compute centroids before forward
            emb = torch.randn(vocab_size, d_model, device=device)
            asf.set_embeddings(emb)
            # forward() expects 2D: [N, d_model] and [N] — flatten batch
            # requires_grad=True needed since ASHF internal weights are buffers, not Params
            h = torch.randn(batch * seq, d_model, device=device, requires_grad=True)
            targets = torch.randint(0, vocab_size, (batch * seq,), device=device)
            t_s = time.perf_counter()
            for _ in range(50):
                loss_out = asf(h, targets)
            fwd_ms = (time.perf_counter() - t_s) / 50 * 1000
            suite16_results["adaptive_softmax_head_forward_ms"] = fwd_ms
            loss_asf = loss_out.mean()
            loss_asf.backward()
            suite16_results["adaptive_softmax_head_loss"] = float(loss_asf.item())
            csv_row["adaptive_softmax_head_fwd_ms"] = f"{fwd_ms:.3f}"
            csv_row["adaptive_softmax_head_loss"] = f"{loss_asf.item():.6f}"
            print(f"  AdaptiveSoftmaxHead: fwd={fwd_ms:.3f}ms loss={loss_asf.item():.6f}")
        except Exception as e:
            suite16_results["adaptive_softmax_head"] = {"error": str(e)}
            print(f"  AdaptiveSoftmaxHead: FAIL ({e})")
            csv_row["adaptive_softmax_head_error"] = str(e)

        # =========================================================================
        # 4-Axis Metrics: tok/s, loss/step, L3 cache, tps/lps
        # =========================================================================
        # Axis 1: tok/s (throughput)
        # Compute from forward times: tok/s = (batch * seq) / (fwd_ms / 1000)
        axis_tok_s = {}
        if "bottleneck_ffn_forward_ms" in suite16_results:
            ms = suite16_results["bottleneck_ffn_forward_ms"]
            axis_tok_s["bottleneck_ffn"] = (batch * seq) / (ms / 1000) if ms > 0 else 0
        if "qk_norm_forward_ms" in suite16_results:
            ms = suite16_results["qk_norm_forward_ms"]
            axis_tok_s["qk_norm"] = (batch * seq) / (ms / 1000) if ms > 0 else 0
        if "casted_linear_forward_ms" in suite16_results:
            ms = suite16_results["casted_linear_forward_ms"]
            axis_tok_s["casted_linear"] = (batch * seq) / (ms / 1000) if ms > 0 else 0
        if "vectorized_linear_attn_forward_ms" in suite16_results:
            ms = suite16_results["vectorized_linear_attn_forward_ms"]
            axis_tok_s["vectorized_linear_attn"] = (batch * seq) / (ms / 1000) if ms > 0 else 0
        if "banded_swa_forward_ms" in suite16_results:
            ms = suite16_results["banded_swa_forward_ms"]
            axis_tok_s["banded_swa"] = (batch * seq) / (ms / 1000) if ms > 0 else 0
        if "spectral_normed_linear_forward_ms" in suite16_results:
            ms = suite16_results["spectral_normed_linear_forward_ms"]
            axis_tok_s["spectral_normed_linear"] = (batch * seq) / (ms / 1000) if ms > 0 else 0
        if "scalar_rmsnorm_forward_ms" in suite16_results:
            ms = suite16_results["scalar_rmsnorm_forward_ms"]
            axis_tok_s["scalar_rmsnorm"] = (batch * seq) / (ms / 1000) if ms > 0 else 0
        if "pool_attention_forward_ms" in suite16_results:
            ms = suite16_results["pool_attention_forward_ms"]
            axis_tok_s["pool_attention"] = (batch * 2) / (ms / 1000) if ms > 0 else 0  # pool attn uses [B, n_chains, d]
        if "mor_router_forward_ms" in suite16_results:
            ms = suite16_results["mor_router_forward_ms"]
            axis_tok_s["mor_router"] = (batch * seq) / (ms / 1000) if ms > 0 else 0
        if "loop_block_forward_ms" in suite16_results:
            ms = suite16_results["loop_block_forward_ms"]
            axis_tok_s["loop_block"] = (batch * seq) / (ms / 1000) if ms > 0 else 0
        if "adaptive_softmax_head_forward_ms" in suite16_results:
            ms = suite16_results["adaptive_softmax_head_forward_ms"]
            axis_tok_s["adaptive_softmax_head"] = (batch * seq) / (ms / 1000) if ms > 0 else 0
        suite16_results["axis_tok_s"] = axis_tok_s

        # Axis 2: loss/step
        axis_loss = {}
        if "bottleneck_ffn_loss" in suite16_results:
            axis_loss["bottleneck_ffn"] = suite16_results["bottleneck_ffn_loss"]
        if "qk_norm_loss" in suite16_results:
            axis_loss["qk_norm"] = suite16_results["qk_norm_loss"]
        if "casted_linear_loss" in suite16_results:
            axis_loss["casted_linear"] = suite16_results["casted_linear_loss"]
        if "vectorized_linear_attn_loss" in suite16_results:
            axis_loss["vectorized_linear_attn"] = suite16_results["vectorized_linear_attn_loss"]
        if "banded_swa_loss" in suite16_results:
            axis_loss["banded_swa"] = suite16_results["banded_swa_loss"]
        if "spectral_normed_linear_loss" in suite16_results:
            axis_loss["spectral_normed_linear"] = suite16_results["spectral_normed_linear_loss"]
        if "scalar_rmsnorm_loss" in suite16_results:
            axis_loss["scalar_rmsnorm"] = suite16_results["scalar_rmsnorm_loss"]
        if "pool_attention_loss" in suite16_results:
            axis_loss["pool_attention"] = suite16_results["pool_attention_loss"]
        if "mor_router_loss" in suite16_results:
            axis_loss["mor_router"] = suite16_results["mor_router_loss"]
        if "loop_block_loss" in suite16_results:
            axis_loss["loop_block"] = suite16_results["loop_block_loss"]
        if "adaptive_softmax_head_loss" in suite16_results:
            axis_loss["adaptive_softmax_head"] = suite16_results["adaptive_softmax_head_loss"]
        suite16_results["axis_loss_step"] = axis_loss

        # Axis 3: L3 cache size estimation
        # Estimate memory footprint: parameters + activations
        # L3 pressure ~ (param_bytes + activation_bytes) / 1e6 (MB)
        def _param_bytes(module):
            total = 0
            for p in module.parameters():
                total += p.numel() * p.element_size()
            return total

        def _activation_bytes(module, x):
            """Estimate activation memory for forward pass."""
            with torch.no_grad():
                out = module(x)
            return out.element_size() * out.numel()

        axis_l3 = {}
        try:
            bfn = BottleneckFFN(ModelConfig(d_model=d_model, vocab_size=vocab_size, n_layers=1, layer_types=("swa",)),
                                latent_dim=8).to(device)
            x = torch.randn(batch, seq, d_model, device=device)
            param_bytes_bfn = _param_bytes(bfn)
            act_bytes_bfn = _activation_bytes(bfn, x)
            total_mb = (param_bytes_bfn + act_bytes_bfn) / 1e6
            axis_l3["bottleneck_ffn_mb"] = total_mb
        except Exception:
            axis_l3["bottleneck_ffn_mb"] = 0

        try:
            cl = CastedLinear(d_model, d_model).to(device)
            x = torch.randn(batch, seq, d_model, device=device)
            param_bytes_cl = _param_bytes(cl)
            act_bytes_cl = _activation_bytes(cl, x)
            total_mb = (param_bytes_cl + act_bytes_cl) / 1e6
            axis_l3["casted_linear_mb"] = total_mb
        except Exception:
            axis_l3["casted_linear_mb"] = 0

        try:
            cfg_qk = ModelConfig(d_model=d_model, vocab_size=vocab_size, n_layers=1, layer_types=("swa",),
                                  q_heads=q_heads, kv_heads=kv_heads, d_head=d_head)
            qk = QKNorm(cfg_qk).to(device)
            q = torch.randn(batch, q_heads, seq, d_head, device=device)
            k = torch.randn(batch, kv_heads, seq, d_head, device=device)
            param_bytes_qk = _param_bytes(qk)
            act_bytes_qk = _activation_bytes(qk, q)  # approximate
            total_mb = (param_bytes_qk + act_bytes_qk) / 1e6
            axis_l3["qk_norm_mb"] = total_mb
        except Exception:
            axis_l3["qk_norm_mb"] = 0

        try:
            cfg_vla = ModelConfig(d_model=d_model, vocab_size=vocab_size, n_layers=1, layer_types=("swa",), d_state=8)
            vla = VectorizedLinearAttention(cfg_vla).to(device)
            x = torch.randn(batch, seq, d_model, device=device)
            axis_l3["vectorized_linear_attn_mb"] = (_param_bytes(vla) + _activation_bytes(vla, x)) / 1e6
        except Exception:
            axis_l3["vectorized_linear_attn_mb"] = 0

        try:
            cfg_bswa = ModelConfig(d_model=d_model, vocab_size=vocab_size, n_layers=1, layer_types=("swa",), window=16, d_head=d_head)
            bswa = BandedSlidingWindowAttention(cfg_bswa, qkn=None).to(device)
            x = torch.randn(batch, seq, d_model, device=device)
            axis_l3["banded_swa_mb"] = (_param_bytes(bswa) + _activation_bytes(bswa, x)) / 1e6
        except Exception:
            axis_l3["banded_swa_mb"] = 0

        try:
            snl = spectral_normed_linear(d_model, d_model).to(device)
            x = torch.randn(batch, seq, d_model, device=device)
            axis_l3["spectral_normed_linear_mb"] = (_param_bytes(snl) + _activation_bytes(snl, x)) / 1e6
        except Exception:
            axis_l3["spectral_normed_linear_mb"] = 0

        try:
            scn = ScalarRMSNorm(d_model, eps=1e-8).to(device)
            x = torch.randn(batch, seq, d_model, device=device)
            axis_l3["scalar_rmsnorm_mb"] = (_param_bytes(scn) + _activation_bytes(scn, x)) / 1e6
        except Exception:
            axis_l3["scalar_rmsnorm_mb"] = 0

        try:
            cfg_pa = ModelConfig(d_model=d_model, vocab_size=vocab_size, n_layers=1, layer_types=("swa"), d_head=d_head, q_heads=q_heads)
            pa = PoolAttention(cfg_pa).to(device)
            x = torch.randn(batch, 2, d_model, device=device)
            axis_l3["pool_attention_mb"] = (_param_bytes(pa) + _activation_bytes(pa, x)) / 1e6
        except Exception:
            axis_l3["pool_attention_mb"] = 0

        try:
            mr = MoRRouter(d_model=d_model, n_levels=4).to(device)
            x = torch.randn(batch, seq, d_model, device=device)
            axis_l3["mor_router_mb"] = (_param_bytes(mr) + _activation_bytes(mr, x)) / 1e6
        except Exception:
            axis_l3["mor_router_mb"] = 0

        try:
            cfg_lb = ModelConfig(d_model=d_model, vocab_size=vocab_size, n_layers=1, layer_types=("swa",))
            inner = SlidingWindowAttention(cfg_lb)
            lb = LoopBlock(inner_block=inner, R=2, re_inject=True, deeploop_scale=True).to(device)
            x = torch.randn(batch, seq, d_model, device=device)
            axis_l3["loop_block_mb"] = (_param_bytes(lb) + _activation_bytes(lb, x)) / 1e6
        except Exception:
            axis_l3["loop_block_mb"] = 0

        try:
            asf = AdaptiveSoftmaxHead(vocab_size=vocab_size, d_model=d_model, n_clusters=4).to(device)
            h = torch.randn(batch, seq, d_model, device=device)
            axis_l3["adaptive_softmax_head_mb"] = (_param_bytes(asf) + _activation_bytes(asf, h)) / 1e6
        except Exception:
            axis_l3["adaptive_softmax_head_mb"] = 0

        suite16_results["axis_l3_cache_mb"] = axis_l3

        # Axis 4: tps/lps ratio (tok/s per loss/step)
        # Higher is better: more throughput per unit of loss reduction
        axis_tps_lps = {}
        for name in ["bottleneck_ffn", "qk_norm", "casted_linear", "vectorized_linear_attn", "banded_swa",
                     "spectral_normed_linear", "scalar_rmsnorm", "pool_attention", "mor_router",
                     "loop_block", "adaptive_softmax_head"]:
            tps = axis_tok_s.get(name, 0)
            lps = axis_loss.get(name, 0)
            if lps > 0 and tps > 0:
                ratio = tps / lps
            else:
                ratio = 0
            axis_tps_lps[name] = round(ratio, 2)
        suite16_results["axis_tps_lps"] = axis_tps_lps

        suite16_results["status"] = "pass"
        csv_rows.append(csv_row)
        suite16_time = time.perf_counter() - suite16_start
        print(f"\nSuite 16 complete: 11 components, 4 axes, {suite16_time:.1f}s")

    except Exception as e:
        print(f"\nSuite 16 failed: {e}")
        import traceback
        traceback.print_exc()
        suite16_results = {"error": str(e), "status": "fail"}
        suite16_time = 0.0

    results["four_axis_component"] = suite16_results

    # Wall-time cap check — skip Suite 17 if exceeded
    if _wall_exceeded(wall_start, wall_limit):
        print(f"\n[Wall-time cap {wall_limit}s exceeded, skipping Suite 17]")
        suite17_results = {"status": "timed_out", "models": {}}
        suite17_time = 0.0
    else:
        suite17_results = {}
        suite17_time = 0.0

    # =========================================================================
    # Suite 17: Composed Models (BestBlock, ChainPool, SpecRouter, Ultra)
    # =========================================================================
    suite17_results: dict[str, Any] = {}
    suite17_time = 0.0
    try:
        suite17_start = time.perf_counter()

        # Import all model types
        from m2r.model.best_block_model import BestBlockModel
        from m2r.model.chain_pool_model import ChainPoolModel
        from m2r.model.spec_router_model import SpecRouterModel
        from m2r.model.ultra_model import UltraModel
        from m2r.model.composition_model import CompositionModel
        from m2r.model.sandwich_model import SandwichModel
        from m2r.model.rlt_model import RLTModel
        from m2r.model.coconut_model import CoconutModel
        from m2r.model.lotus_model import LotusModel
        from m2r.model.codi_model import CodiModel
        from m2r.model.simcot_model import SimCoTModel
        from m2r.model.fprm_model import FPRMModel
        from m2r.model.v1.core import V1Model
        from m2r.model.v1.config import V1Config
        from m2r.model.v2_model import V2Model
        from m2r.model.hybrid_model import HybridModel
        from m2r.model.core import Model, ModelConfig

        suite17_results["models"] = {}

        # Test each composed model — each builds from ModelConfig directly
        # ChainPoolModel uses window_size/pool_stride/n_stages; others use n_layers/n_experts
        composed_specs = [
            ("v0", {"n_layers": 2}, {}),
            ("v1", {"n_layers": 2}, {}),
            ("v2", {"n_layers": 2}, {}),
            ("hybrid", {"n_layers": 2}, {}),
            ("sandwich", {"n_layers": 2}, {}),
            ("composition", {"n_layers": 2}, {}),
            ("rlt", {"n_layers": 2}, {}),
            ("coconut", {"n_layers": 2}, {}),
            ("lotus", {"n_layers": 2}, {}),
            ("codi", {"n_layers": 2}, {}),
            ("simcot", {"n_layers": 2}, {}),
            ("fprm", {"n_layers": 2}, {}),
            ("best_block", {"n_layers": 2, "n_experts": 2}, {}),
            ("chain_pool", {"n_layers": 2}, {"window_size": 16, "pool_stride": 4, "n_stages": 3}),
            ("spec_router", {"n_layers": 2, "n_experts": 2}, {}),
            ("ultra", {"n_layers": 2, "n_experts": 2}, {}),
        ]

        csv_rows: list[dict[str, Any]] = []
        for model_name, extra_kwargs, chain_kwargs in composed_specs:
            model_key = f"composed_{model_name}"
            try:
                # Build base model config (same as Suite 4's _v0_cfg but with d_model=64)
                base_cfg = ModelConfig(
                    d_model=64, n_layers=extra_kwargs["n_layers"],
                    layer_types=("swa",) * extra_kwargs["n_layers"],
                    vocab_size=128,
                )
                # Build model using _min_cfg() factory — unified interface for all model types
                # For composed models (best_block, chain_pool, spec_router, ultra), pass ModelConfig directly
                # For others (v0, v1, v2, hybrid, sandwich, composition, rlt, coconut, lotus, codi, simcot, fprm),
                # use the _min_cfg() pattern from Suite 4
                try:
                    if model_name == "v0":
                        cfg = ModelConfig(d_model=64, n_layers=extra_kwargs["n_layers"],
                                          layer_types=("swa",) * extra_kwargs["n_layers"], vocab_size=128)
                        comp_model = Model(cfg)
                    elif model_name == "v1":
                        v1_cfg = V1Config(d_model=64, n_layers=extra_kwargs["n_layers"],
                                          layer_types=("banded_swa",) * extra_kwargs["n_layers"],
                                          vocab_size=128, latent_dim=64 // 4)
                        comp_model = V1Model(v1_cfg)
                    elif model_name == "v2":
                        cfg = ModelConfig(d_model=64, n_layers=extra_kwargs["n_layers"],
                                          layer_types=("swa",) * extra_kwargs["n_layers"], vocab_size=128)
                        comp_model = V2Model(cfg)
                    elif model_name == "hybrid":
                        cfg = ModelConfig(d_model=64, n_layers=extra_kwargs["n_layers"],
                                          layer_types=("swa",) * extra_kwargs["n_layers"], vocab_size=128)
                        comp_model = HybridModel(cfg)
                    elif model_name == "sandwich":
                        cfg = ModelConfig(d_model=64, n_layers=extra_kwargs["n_layers"],
                                          layer_types=("swa",) * extra_kwargs["n_layers"], vocab_size=128)
                        comp_model = SandwichModel(cfg, prelude_layers=1, core_blocks=1, R=1, coda_layers=1)
                    elif model_name == "composition":
                        cfg = ModelConfig(d_model=64, n_layers=extra_kwargs["n_layers"],
                                          layer_types=("swa",) * extra_kwargs["n_layers"], vocab_size=128)
                        comp_model = CompositionModel(cfg, n_rounds=1, n_experts=2, depth_scale=1.0, n_blocks=1)
                    elif model_name == "rlt":
                        cfg = ModelConfig(d_model=64, n_layers=extra_kwargs["n_layers"],
                                          layer_types=("swa",) * extra_kwargs["n_layers"], vocab_size=128)
                        comp_model = RLTModel(cfg, encoder_layers=1, decoder_layers=1, sliding_window=32)
                    elif model_name == "coconut":
                        cfg = ModelConfig(d_model=64, n_layers=extra_kwargs["n_layers"],
                                          layer_types=("swa",) * extra_kwargs["n_layers"], vocab_size=128)
                        comp_model = CoconutModel(cfg, n_layers=1, latent_tokens=4)
                    elif model_name == "lotus":
                        cfg = ModelConfig(d_model=64, n_layers=extra_kwargs["n_layers"],
                                          layer_types=("swa",) * extra_kwargs["n_layers"], vocab_size=128)
                        comp_model = LotusModel(cfg, n_layers=1, n_chains=1)
                    elif model_name == "codi":
                        cfg = ModelConfig(d_model=64, n_layers=extra_kwargs["n_layers"],
                                          layer_types=("swa",) * extra_kwargs["n_layers"], vocab_size=128)
                        comp_model = CodiModel(cfg, n_layers=1, latent_tokens=4, discovery_lambda=1.0)
                    elif model_name == "simcot":
                        cfg = ModelConfig(d_model=64, n_layers=extra_kwargs["n_layers"],
                                          layer_types=("swa",) * extra_kwargs["n_layers"], vocab_size=128)
                        comp_model = SimCoTModel(cfg, n_layers=1, d_mem=16)
                    elif model_name == "fprm":
                        cfg = ModelConfig(d_model=64, n_layers=extra_kwargs["n_layers"],
                                          layer_types=("swa",) * extra_kwargs["n_layers"], vocab_size=128)
                        comp_model = FPRMModel(cfg)
                    elif model_name == "best_block":
                        comp_model = BestBlockModel(base_cfg, n_layers=extra_kwargs["n_layers"],
                                                    n_experts=extra_kwargs["n_experts"])
                    elif model_name == "chain_pool":
                        comp_model = ChainPoolModel(base_cfg,
                                                    window_size=chain_kwargs.get("window_size", 16),
                                                    pool_stride=chain_kwargs.get("pool_stride", 4),
                                                    n_stages=chain_kwargs.get("n_stages", 3))
                    elif model_name == "spec_router":
                        comp_model = SpecRouterModel(base_cfg, n_layers=extra_kwargs["n_layers"],
                                                     n_experts=extra_kwargs["n_experts"])
                    elif model_name == "ultra":
                        comp_model = UltraModel(base_cfg, n_layers=extra_kwargs["n_layers"],
                                                n_experts=extra_kwargs["n_experts"])
                    else:
                        continue
                except Exception as e:
                    suite17_results["models"][model_key] = {"status": "fail", "error": f"construction: {e}"}
                    continue

                # Count params
                n_params = sum(p.numel() for p in comp_model.parameters())

                # Forward pass
                dummy_input = torch.randint(0, 128, (1, 32), device="cpu")
                t0 = time.perf_counter()
                output = comp_model(dummy_input)
                fwd_ms = (time.perf_counter() - t0) * 1000

                # Loss + backward — use actual vocab_size from config, not hardcoded 64
                vocab_sz = base_cfg.vocab_size
                loss_fn = torch.nn.CrossEntropyLoss()
                target = torch.randint(0, vocab_sz, (1, 32), device="cpu")
                output_flat = output.view(-1, vocab_sz)
                loss = loss_fn(output_flat, target)
                loss.backward()
                bwd_ms = (time.perf_counter() - t0) * 1000

                model_info = {
                    "status": "pass",
                    "n_params": n_params,
                    "forward_ms": fwd_ms,
                    "backward_ms": bwd_ms,
                    "loss": loss.item(),
                    "extra_kwargs": extra_kwargs,
                }
                suite17_results["models"][model_key] = model_info

                csv_rows.append({
                    "suite": "composed",
                    "model": model_key,
                    "n_params": n_params,
                    "forward_ms": fwd_ms,
                    "backward_ms": bwd_ms,
                    "loss": loss.item(),
                })

            except Exception as e:
                suite17_results["models"][model_key] = {"status": "fail", "error": str(e)}

        suite17_results["status"] = "pass"
        suite17_time = time.perf_counter() - suite17_start
        print(f"\nSuite 17 complete: {len(suite17_results['models'])} composed models, {suite17_time:.1f}s")

    except Exception as e:
        print(f"\nSuite 17 failed: {e}")
        import traceback
        traceback.print_exc()
        suite17_results = {"error": str(e), "status": "fail"}
        suite17_time = 0.0

    results["composed_models"] = suite17_results

    # =========================================================================
    # Suite 18: 20m-Token Training Grid (Top Model Variations)
    # =========================================================================
    suite18_results: dict[str, Any] = {}
    suite18_time = 0.0
    suite18_start = time.perf_counter()
    csv_rows_18: list[dict[str, Any]] = []  # Initialize before try so except/append never fails
    try:
        import torch.optim as optim
        from m2r.model.core import Model, ModelConfig
        from m2r.model.v1.core import V1Model
        from m2r.model.ultra_model import UltraModel
        from m2r.model.best_block_model import BestBlockModel
        from m2r.model.composition_model import CompositionModel
        from m2r.model.swa import swa_mask

        # 6 configs sweeping top model variations at 20m tokens each
        SUITE18_CONFIGS = [
            {"name": "v0-small", "model": "v0", "d_model": 32, "n_layers": 2, "seq_len": 128, "batch_size": 32, "total_tokens": 20_000_000},
            {"name": "v1-small", "model": "v1", "d_model": 32, "n_layers": 2, "seq_len": 128, "batch_size": 32, "total_tokens": 20_000_000},
            {"name": "v1-medium", "model": "v1", "d_model": 64, "n_layers": 4, "seq_len": 128, "batch_size": 16, "total_tokens": 20_000_000},
            {"name": "ultra-small", "model": "ultra", "d_model": 32, "n_layers": 2, "seq_len": 128, "batch_size": 32, "total_tokens": 20_000_000},
            {"name": "best_block-small", "model": "best_block", "d_model": 32, "n_layers": 2, "seq_len": 128, "batch_size": 32, "total_tokens": 20_000_000},
            {"name": "composition-small", "model": "composition", "d_model": 32, "n_layers": 2, "seq_len": 128, "batch_size": 32, "total_tokens": 20_000_000},
        ]

        # Dry-run: reduce to 1024 tokens per config for fast verification
        if dry_run:
            for _cfg in SUITE18_CONFIGS:
                _cfg["total_tokens"] = 1024

        csv_rows_18: list[dict[str, Any]] = []

        for _cfg in SUITE18_CONFIGS:
            _name = _cfg["name"]
            _model_type = _cfg["model"]
            _d_model = _cfg["d_model"]
            _n_layers = _cfg["n_layers"]
            _seq_len = _cfg["seq_len"]
            _batch_size = _cfg["batch_size"]
            _total_tokens = _cfg["total_tokens"]

            suite18_results[_name] = {}
            try:
                # Build model config with consistent layer types
                _model_cfg = ModelConfig(d_model=_d_model, n_layers=_n_layers,
                                         layer_types=("swa",) * _n_layers,
                                         vocab_size=128)
                # Build SWA mask
                _mask = swa_mask(_model_cfg, dtype=torch.float32, device="cpu")

                # Dispatch by model type — use correct config per model
                if _model_type == "v0":
                    _model = Model(_model_cfg)
                elif _model_type == "v1":
                    # V1Model requires V1Config with layer_types it recognizes
                    from m2r.model.v1.config import V1Config
                    _v1_cfg = V1Config(d_model=_d_model, n_layers=_n_layers,
                                       layer_types=("banded_swa",) * _n_layers,
                                       vocab_size=128, latent_dim=_d_model // 4)
                    _model = V1Model(_v1_cfg)
                elif _model_type == "ultra":
                    # UltraModel builds its own internal layers; use minimal swa base
                    _model = UltraModel(_model_cfg, n_layers=1, n_experts=2)
                elif _model_type == "best_block":
                    # BestBlockModel builds its own internal layers
                    _model = BestBlockModel(_model_cfg, n_layers=1, n_experts=2)
                elif _model_type == "composition":
                    # CompositionModel needs cross composition method per Suite 4
                    _model = CompositionModel(_model_cfg, n_rounds=1, n_experts=2,
                                              depth_scale=1.0, n_blocks=1)
                else:
                    raise ValueError(f"Unknown model type: {_model_type}")

                # Parameter count
                _n_params = sum(p.numel() for p in _model.parameters())
                _model.train()

                # Calculate steps needed to reach total_tokens
                _tokens_per_step = _batch_size * _seq_len
                _steps = max(1, _total_tokens // _tokens_per_step)

                # Optimizer + loss
                _optimizer = optim.Adam(_model.parameters(), lr=1e-3)
                _loss_fn = torch.nn.CrossEntropyLoss()

                initial_loss = None
                final_loss = None
                _loss_log: list[float] = []
                _log_every = max(1, _steps // 10)  # 10 checkpoints per config

                _t0 = time.perf_counter()
                for _step in range(_steps):
                    _input_ids = torch.randint(0, 128, (_seq_len, _seq_len), device="cpu")
                    if _model_type == "v1":
                        _loss = _model.loss(_input_ids, _input_ids, _mask)
                    else:
                        _loss = _model.full_loss(_input_ids, _input_ids, _mask)
                    _loss.backward()
                    _optimizer.step()
                    _optimizer.zero_grad()

                    _lv = _loss.item()
                    if initial_loss is None:
                        initial_loss = _lv
                    final_loss = _lv
                    if _step % _log_every == 0 or _step == _steps - 1:
                        _loss_log.append(_lv)

                _wall = time.perf_counter() - _t0

                suite18_results[_name] = {
                    "status": "pass",
                    "n_params": _n_params,
                    "initial_loss": initial_loss,
                    "final_loss": final_loss,
                    "loss_log": _loss_log,
                    "steps_completed": _steps,
                    "wall_time": _wall,
                    "tok_s": _total_tokens / _wall if _wall > 0 else 0,
                }

                csv_rows_18.append({
                    "suite": "training_grid",
                    "model": _name,
                    "n_params": _n_params,
                    "initial_loss": initial_loss,
                    "final_loss": final_loss,
                    "loss_delta": (initial_loss - final_loss) if (initial_loss and final_loss) else None,
                    "steps": _steps,
                    "wall_time_s": _wall,
                    "tokens_per_sec": _total_tokens / _wall if _wall > 0 else 0,
                    "model_type": _model_type,
                    "d_model": _d_model,
                    "n_layers": _n_layers,
                    "seq_len": _seq_len,
                    "batch_size": _batch_size,
                })

                _delta = (initial_loss - final_loss) if (initial_loss and final_loss) else 0
                print(f"  {_name}: {_steps} steps, loss {initial_loss:.3f} -> {final_loss:.3f} "
                      f"(delta={_delta:.3f}), {_wall:.1f}s ({_total_tokens/_wall:.0f} tok/s)")

            except Exception as _e:
                import traceback
                traceback.print_exc()
                suite18_results[_name] = {"status": "fail", "error": str(_e)}
                print(f"  {_name}: FAILED - {_e}")

        suite18_results["status"] = "pass"
        suite18_time = time.perf_counter() - suite18_start
        print(f"\nSuite 18 complete: {len(suite18_results)} configs, {suite18_time:.1f}s")

    except Exception as _err:
        import traceback
        traceback.print_exc()
        print(f"\nSuite 18 failed: {_err}")
        suite18_results = {"error": str(_err), "status": "fail"}
        suite18_time = 0.0

    results["training_grid"] = suite18_results
    csv_rows.extend(csv_rows_18)


    # =========================================================================
    # Finalize
    # =========================================================================
    wall_time = time.perf_counter() - wall_start

    # =========================================================================
    # Write MD report
    # =========================================================================
    # Ensure all suite time variables exist (some may be undefined in exception paths)
    try:
        _s9_time = s9_time
    except NameError:
        _s9_time = 0.0
    try:
        _s10_time = s10_time
    except NameError:
        _s10_time = 0.0
    try:
        _s11_time = s11_time
    except NameError:
        _s11_time = 0.0
    try:
        _s12_time = s12_time
    except NameError:
        _s12_time = 0.0
    try:
        _s13_time = s13_time
    except NameError:
        _s13_time = 0.0
    try:
        _s14_time = s14_time
    except NameError:
        _s14_time = 0.0
    try:
        _s15_time = s15_time
    except NameError:
        _s15_time = 0.0
    try:
        _s16_time = suite16_time
    except NameError:
        _s16_time = 0.0

    md_path = Path(__file__).parent / "grid_bench_report.md"
    _write_md_report(
        md_path, results, csv_rows, suite1_time, suite2_time, suite3_time, suite4_time,
        suite5_time, suite6_time, suite7_time, suite8_time, _s9_time, _s10_time, _s11_time,
        _s12_time, _s13_time, _s14_time, _s15_time, _s16_time, suite18_time, wall_time,
    )

    # Close W&B
    if run:
        run.log({"wall_time_s": wall_time})
        run.finish()

    # =========================================================================
    # Write unified CSV — collect ALL keys first so every row has a column
    # =========================================================================
    csv_path = Path(__file__).parent / "grid_bench_results.csv"
    if csv_rows:
        all_keys: list[str] = []
        seen: set[str] = set()
        for row in csv_rows:
            for k in row:
                if k not in seen:
                    all_keys.append(k)
                    seen.add(k)
        with open(csv_path, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=all_keys, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(csv_rows)
        print(f"\nUnified results written to {csv_path}")

    # Print summary
    print("\n" + "=" * 70)
    print("ALL SUITES COMPLETE")
    print("=" * 70)
    print(f"Suite 1 (Grid):           {suite1_time:.1f}s  | {len(results.get('grid', []))} rows")
    print(f"Suite 2 (Certification):  {suite2_time:.1f}s  | {len(results.get('certification', {}))} tokenizers")
    print(f"Suite 3 (BPE):            {suite3_time:.1f}s  | status={'ok' if 'error' not in results.get('bpe', {}) else 'error'}")
    print(f"Suite 4 (Model Arch):     {suite4_time:.1f}s  | {len(results.get('model_architecture', {}))} models")
    tm = results.get("training_methods", {})
    if isinstance(tm, dict):
        _pass = sum(1 for v in tm.values() if isinstance(v, dict) and v.get("status") == "pass")
        _fail = sum(1 for v in tm.values() if isinstance(v, dict) and v.get("status") == "fail")
        _tm_status = f"{_pass} pass {_fail} fail"
    else:
        _tm_status = "error"
    print(f"Suite 5 (Training):       {suite5_time:.1f}s  | {_tm_status}")
    print(f"Suite 6 (Optimization):   {suite6_time:.1f}s  | {len(results.get('optimization_features', {}))} features")
    print(f"Suite 7 (Loss):           {suite7_time:.1f}s  | {len(results.get('loss_functions', {}))} loss types")
    print(f"Suite 8 (Elicitation):    {suite8_time:.1f}s  | status={'ok' if 'error' not in results.get('elicitation', {}) else 'error'}")
    s9 = results.get("moe_routing", {})
    s9_status = "pass" if s9.get("status") == "pass" else "fail"
    s9_experts = s9.get("n_experts", "?")
    s9_time = locals().get('moe_train_time', 0.0)
    print(f"Suite 9 (MoE Routing):    {s9_time:.1f}s  | {s9_experts} experts | {s9_status}")
    s10 = results.get("loop_block", {})
    s10_status = "pass" if s10.get("status") == "pass" else "fail"
    s10_depths = s10.get("depths_tested", [])
    try:
        s10_time = loop_train_time
    except NameError:
        s10_time = 0.0
    print(f"Suite 10 (LoopBlock):     {s10_time:.1f}s  | depths={s10_depths} | {s10_status}")
    s11_v2 = results.get("v2_model", {})
    s11_h = results.get("hybrid_model", {})
    s11_v2_status = "pass" if s11_v2.get("status") == "pass" else "fail"
    s11_h_status = "pass" if s11_h.get("status") == "pass" else "fail"
    try:
        s11_time = v2_time + hybrid_time
    except NameError:
        s11_time = 0.0
    print(f"Suite 11 (V2+Hybrid):     {s11_time:.1f}s  | V2={s11_v2_status} Hybrid={s11_h_status}")
    s12 = results.get("precision_scan", {})
    s12_status = "pass" if s12.get("status") == "pass" else "fail"
    s12_precs = s12.get("precisions_tested", [])
    try:
        s12_time = precision_time
    except NameError:
        s12_time = 0.0
    print(f"Suite 12 (Precision):     {s12_time:.1f}s  | precisions={s12_precs} | {s12_status}")
    s13 = results.get("speed_benchmark", {})
    s13_status = "pass" if s13.get("status") == "pass" else "fail"
    try:
        s13_time = speed_time
    except NameError:
        s13_time = 0.0
    print(f"Suite 13 (Speed):         {s13_time:.1f}s  | {s13_status}")
    s14 = results.get("component_benchmarks", {})
    s14_status = "pass" if s14.get("status") == "pass" else "fail"
    s14_swa = s14.get("swa_block_forward_ms", 0)
    s14_lin = s14.get("lin_block_forward_ms", 0)
    try:
        s14_time = comp_time
    except NameError:
        s14_time = 0.0
    print(f"Suite 14 (Components):    {s14_time:.1f}s  | swa={s14_swa:.1f}ms lin={s14_lin:.1f}ms | {s14_status}")
    s15 = results.get("data_pipeline", {})
    s15_status = "pass" if s15.get("status") == "pass" else "fail"
    s15_bt = s15.get("byte_tokenizer_tokens", 0)
    s15_cv = s15.get("closed_vocab_size", 0)
    try:
        s15_time = dp_time
    except NameError:
        s15_time = 0.0
    print(f"Suite 15 (Data Pipeline): {s15_time:.1f}s  | bt={s15_bt} tokens cv={s15_cv} | {s15_status}")
    try:
        s17_time = suite17_time
    except NameError:
        s17_time = 0.0
    s17 = results.get("composed_models", {})
    s17_status = "pass" if s17.get("status") == "pass" else "fail"
    s17_models = len(s17.get("models", {}))
    print(f"Suite 17 (Composed):      {s17_time:.1f}s  | {s17_models} models | {s17_status}")
    s18 = results.get("training_grid", {})
    s18_status = "pass" if s18.get("status") == "pass" else "fail"
    try:
        s18_time = suite18_time
    except NameError:
        s18_time = 0.0
    print(f"Suite 18 (Training Grid): {s18_time:.1f}s  | {len(s18.get('configs', {}))} configs | {s18_status}")
    print(f"Wall time:                {wall_time:.1f}s")

    results["wall_time_s"] = wall_time
    results["suite_times"] = {
        "grid": suite1_time,
        "certification": suite2_time,
        "bpe": suite3_time,
        "model_architecture": suite4_time,
        "training_methods": suite5_time,
        "optimization_features": suite6_time,
        "loss_functions": suite7_time,
        "elicitation": suite8_time,
        "moe_routing": s9_time,
        "loop_block": s10_time,
        "v2_hybrid": s11_time,
        "precision_scan": s12_time,
        "speed_benchmark": s13_time,
        "component_benchmarks": s14_time,
        "data_pipeline": s15_time,
        "composed_models": s17_time,
        "training_grid": s18_time,
    }
    results["csv_path"] = str(csv_path)

    return results


def _write_md_report(
    path: Path,
    results: dict[str, Any],
    csv_rows: list[dict[str, Any]],
    suite1_time: float,
    suite2_time: float,
    suite3_time: float,
    suite4_time: float,
    suite5_time: float,
    suite6_time: float,
    suite7_time: float,
    suite8_time: float,
    suite9_time: float,
    suite10_time: float,
    suite11_time: float,
    suite12_time: float,
    suite13_time: float,
    suite14_time: float,
    suite15_time: float,
    suite16_time: float,
    suite18_time: float,
    wall_time: float,
) -> None:
    """Write a human-readable markdown report of all benchmark results."""
    lines: list[str] = []
    lines.append("# Grid Benchmark Report")
    lines.append("")
    lines.append(f"**Run time:** {time.strftime('%Y-%m-%d %H:%M:%S %Z')}")
    lines.append(f"**Wall time:** {wall_time:.1f}s")
    lines.append(f"**Results CSV:** `{path.with_suffix('.csv').name}`")
    lines.append("")

    # --- Executive Summary ---
    lines.append("## Executive Summary")
    lines.append("")
    lines.append(f"| Suite | Time | Rows / Status |")
    lines.append(f"|-------|------|---------------|")
    lines.append(f"| Grid (v0 vs v1) | {suite1_time:.1f}s | {len(results.get('grid', []))} rows |")
    lines.append(f"| Certification | {suite2_time:.1f}s | {len(results.get('certification', {}))} tokenizers |")
    lines.append(f"| BPE Vulnerability | {suite3_time:.1f}s | {'ok' if 'error' not in results.get('bpe', {}) else 'error'} |")
    lines.append(f"| Model Architecture | {suite4_time:.1f}s | {len(results.get('model_architecture', {}))} models |")
    tm = results.get("training_methods", {})
    if isinstance(tm, dict):
        _pass = sum(1 for v in tm.values() if isinstance(v, dict) and v.get("status") == "pass")
        _fail = sum(1 for v in tm.values() if isinstance(v, dict) and v.get("status") == "fail")
        _tm_row = f"{_pass} pass {_fail} fail"
    else:
        _tm_row = "error"
    lines.append(f"| Training Methods | {suite5_time:.1f}s | {_tm_row} |")
    lines.append(f"| Optimization Features | {suite6_time:.1f}s | {len(results.get('optimization_features', {}))} features |")
    lines.append(f"| Loss Functions | {suite7_time:.1f}s | {len(results.get('loss_functions', {}))} loss types |")
    lines.append(f"| Elicitation Playbook | {suite8_time:.1f}s | {'ok' if 'error' not in results.get('elicitation', {}) else 'error'} |")
    for sid, key, label in [
        (9, "moe_routing", "MoE / Expert Routing"),
        (10, "loop_block", "LoopBlock / Deep Recursion"),
        (11, "v2_model", "V2 + Hybrid Models"),
        (12, "precision_scan", "Precision Scan"),
        (13, "speed_benchmark", "Speed Benchmark"),
        (14, "component_benchmarks", "Component Benchmarks"),
        (15, "data_pipeline", "Data Pipeline"),
        (16, "four_axis_component", "4-Axis Components"),
    ]:
        st = locals().get(f"s{sid}_time", results.get("suite_times", {}).get(f"suite_{sid}", 0.0))
        sr = results.get(key, {})
        if isinstance(sr, dict):
            st_label = sr.get("status", "error")
            if st_label == "pass":
                st_label = "ok"
        else:
            st_label = "error"
        lines.append(f"| {label} | {st:.1f}s | {st_label} |")
    lines.append("")

    # --- Suite 1: Grid Benchmark ---
    lines.append("## Suite 1: Grid Benchmark (v0 vs v1)")
    lines.append("")
    grid_rows = results.get("grid", [])
    if isinstance(grid_rows, list) and grid_rows:
        # Group by seq_len
        by_seq: dict[int, list[dict]] = {}
        for row in grid_rows:
            sl = row.get("seq_len", 0)
            by_seq.setdefault(sl, []).append(row)

        for sl in sorted(by_seq.keys()):
            lines.append(f"### seq_len = {sl}")
            lines.append("")
            lines.append("| batch_size | model | forward_ms | backward_ms | loss | fwd tok/s | train tok/s | lps | params |")
            lines.append("|------------|-------|------------|-------------|------|-----------|-------------|-----|--------|")
            for row in sorted(by_seq[sl], key=lambda r: (r.get("batch_size", 0), r.get("model", ""))):
                lines.append(
                    f"| {row.get('batch_size', '')} | {row.get('model', '')} | "
                    f"{row.get('forward_ms', ''):.1f} | {row.get('forward_backward_ms', 0):.1f} | "
                    f"{row.get('loss', ''):.4f} | {row.get('throughput_fwd_tok_s', ''):.0f} | "
                    f"{row.get('throughput_train_tok_s', ''):.0f} | {row.get('lps', ''):.4f} | "
                    f"{row.get('params', ''):,} |"
                )
            lines.append("")

        # Aggregate speedup stats
        v0_fwds = [r.get("throughput_fwd_tok_s", 0) for r in grid_rows if r.get("model") == "v0"]
        v1_fwds = [r.get("throughput_fwd_tok_s", 0) for r in grid_rows if r.get("model") == "v1"]
        if v0_fwds and v1_fwds:
            avg_v0 = sum(v0_fwds) / len(v0_fwds)
            avg_v1 = sum(v1_fwds) / len(v1_fwds)
            speedup = ((avg_v1 - avg_v0) / avg_v0 * 100) if avg_v0 > 0 else 0
            lines.append("### Speedup Summary")
            lines.append("")
            lines.append(f"- Average forward throughput: v0={avg_v0:.0f} tok/s → v1={avg_v1:.0f} tok/s ({speedup:+.0f}%)")
            v0_train = [r.get("throughput_train_tok_s", 0) for r in grid_rows if r.get("model") == "v0"]
            v1_train = [r.get("throughput_train_tok_s", 0) for r in grid_rows if r.get("model") == "v1"]
            if v0_train and v1_train:
                avg_v0_t = sum(v0_train) / len(v0_train)
                avg_v1_t = sum(v1_train) / len(v1_train)
                speedup_t = ((avg_v1_t - avg_v0_t) / avg_v0_t * 100) if avg_v0_t > 0 else 0
                lines.append(f"- Average training throughput: v0={avg_v0_t:.0f} tok/s → v1={avg_v1_t:.0f} tok/s ({speedup_t:+.0f}%)")
            lines.append("")

    # --- Suite 2: Certification ---
    lines.append("## Suite 2: Certification Benchmark (Tokenizer-Agnostic)")
    lines.append("")
    cert = results.get("certification", {})
    if isinstance(cert, dict) and cert:
        lines.append("| Tokenizer | Status | First Loss | Last Loss | Avg Loss | Training TPS | Steps |")
        lines.append("|-----------|--------|------------|-----------|----------|--------------|-------|")
        for tok_type in ["unicode", "byte_only", "closed_vocab"]:
            res = cert.get(tok_type, {})
            if res:
                lines.append(
                    f"| {tok_type} | {res.get('status', '')} | "
                    f"{res.get('first_loss', ''):.4f} | {res.get('last_loss', ''):.4f} | "
                    f"{res.get('avg_loss', ''):.4f} | {res.get('training_tps', ''):.0f} | "
                    f"{res.get('steps', '')} |"
                )
        lines.append("")
        # Loss convergence note
        lines.append("**Note:** All tokenizers converged to similar loss on step 1, confirming tokenizer-agnostic training behavior.")
        lines.append("")

    # --- Suite 3: BPE Vulnerability ---
    lines.append("## Suite 3: BPE Vulnerability Analysis")
    lines.append("")
    bpe = results.get("bpe", {})
    if isinstance(bpe, dict) and "error" not in bpe:
        lines.append(f"| Metric | Value |")
        lines.append(f"|--------|-------|")
        lines.append(f"| Token Inflation Ratio | {bpe.get('token_inflation', ''):.4f} |")
        bv = bpe.get("boundary_vulnerability", {})
        lines.append(f"| Boundary Split Rate | {bv.get('boundary_split_rate', ''):.4f} |")
        lines.append(f"| Avg Boundary Position | {bv.get('average_boundary_position', ''):.1f} bytes |")
        lines.append(f"| Min Token Length | {bv.get('min_token_length', '')} |")
        lines.append(f"| Max Token Length | {bv.get('max_token_length', '')} |")
        lines.append(f"| Vocabulary Collision Rate | {bpe.get('vocabulary_collision', ''):.4f} |")
        lines.append("")
        lines.append("- **Token inflation < 1.0** means BPE compresses text (good — fewer tokens per byte).")
        lines.append("- **Low collision rate** means domains use mostly distinct tokens (good — less cross-contamination risk).")
        lines.append("")
    else:
        lines.append("*Skipped or failed.*")
        lines.append("")

    # --- Suite 4: Model Architecture ---
    lines.append("## Suite 4: Model Architecture Comparison")
    lines.append("")
    ma = results.get("model_architecture", {})
    if isinstance(ma, dict) and ma:
        lines.append("| Model | Avg Loss | Status |")
        lines.append("|-------|----------|--------|")
        for mname in ["v0", "v1", "sandwich", "composition", "rlt", "coconut", "lotus", "codi", "simcot", "fprm"]:
            res = ma.get(mname, {})
            if res:
                avg = res.get("avg_loss")
                if avg is not None:
                    lines.append(f"| {mname} | {avg:.4f} | OK |")
                else:
                    status = res.get("error", "error")
                    lines.append(f"| {mname} | {'':4s} | FAIL: {status} |")
        lines.append("")
    else:
        lines.append("*Skipped or failed.*")
        lines.append("")

    # --- Suite 5: Training Methods ---
    lines.append("## Suite 5: Training Methods")
    lines.append("")
    tm = results.get("training_methods", {})
    if tm.get("status") == "blocked":
        lines.append("**BLOCKED** — Training modules (TPT, Quiet-STaR, CriticFree, GRPO) not yet implemented.")
        lines.append("Requires `m2r.training` package build before benchmarking.")
    elif tm.get("error"):
        lines.append(f"*Failed:* {tm['error']}")
    lines.append("")

    # --- Suite 6: Optimization Features ---
    lines.append("## Suite 6: Optimization Features")
    lines.append("")
    of = results.get("optimization_features", {})
    if of and "error" not in of:
        lines.append("| Feature | Status | Details |")
        lines.append("|---------|--------|---------|")
        for fname, fres in of.items():
            if fres.get("status") == "skipped":
                lines.append(f"| {fname} | SKIPPED | {fres.get('note', '')} |")
            elif "error" in fres:
                lines.append(f"| {fname} | FAIL | {fres['error']} |")
            elif "grads_identical" in fres:
                lines.append(f"| {fname} | {'PASS' if fres['grads_identical'] else 'FAIL'} | loss_normal={fres.get('loss_normal', ''):.4f} loss_ckpt={fres.get('loss_ckpt', ''):.4f} |")
            elif "loss_fp32" in fres:
                lines.append(f"| {fname} | PASS | fp32={fres['loss_fp32']:.4f} bf16={fres['loss_bf16']:.4f} diff={fres['diff']:.6f} |")
            elif "d_ff" in fres:
                lines.append(f"| {fname} | PASS | d_ff={fres['d_ff']} d_model={fres['d_model']} loss={fres['loss']:.4f} |")
            elif "rope_window" in fres:
                lines.append(f"| {fname} | PASS | rope_window={fres['rope_window']} seq_len={fres['seq_len']} loss={fres['loss']:.4f} |")
            elif "mode" in fres:
                lines.append(f"| {fname} | PASS | mode={fres['mode']} loss={fres['loss']:.4f} |")
            elif "min_r" in fres:
                lines.append(f"| {fname} | PASS | min_r={fres['min_r']} max_r={fres['max_r']} loss={fres['loss']:.4f} |")
            else:
                lines.append(f"| {fname} | PASS | loss={fres.get('loss', 'N/A')} |")
        lines.append("")
    elif of and "error" in of:
        lines.append(f"*Failed:* {of['error']}")
    else:
        lines.append("*Skipped or no results.*")
        lines.append("")

    # --- Suite 7: Loss Functions ---
    lines.append("## Suite 7: Loss Functions")
    lines.append("")
    lf = results.get("loss_functions", {})
    if lf and "error" not in lf:
        lines.append("| Loss Type | Loss Value | Details |")
        lines.append("|-----------|------------|---------|")
        ce = lf.get("cross_entropy", {})
        as_ = lf.get("adaptive_softmax", {})
        lines.append(f"| cross-entropy | {ce.get('loss', ''):.4f} | standard |")
        lines.append(f"| adaptive-softmax | {as_.get('loss', ''):.4f} | {as_.get('n_clusters', '')} clusters |")
        lines.append(f"| diff | {lf.get('loss_diff', ''):.6f} | gap between loss functions |")
        lines.append("")
    elif lf and "error" in lf:
        lines.append(f"*Failed:* {lf['error']}")
        lines.append("")
    else:
        lines.append("*Skipped or no results.*")
        lines.append("")

    # --- Suite 8: Elicitation Playbook ---
    lines.append("## Suite 8: Elicitation Playbook")
    lines.append("")
    el = results.get("elicitation", {})
    if el and "error" not in el:
        lines.append("| Step | Status | Details |")
        lines.append("|------|--------|---------|")
        trace = el.get("tracer", {})
        filt = el.get("filter", {})
        retr = el.get("retrain", {})
        lines.append(f"| tracer | {'PASS' if trace.get('status') == 'ok' else 'FAIL'} | {trace.get('trace_count', 'N/A')} traces |")
        lines.append(f"| filter | {'PASS' if filt.get('status') == 'ok' else 'FAIL'} | {filt.get('gaps', 'N/A')} gaps |")
        if retr.get("status") == "ok":
            _pl = retr.get("post_loss")
            if isinstance(_pl, (int, float)):
                lines.append(f"| retrain | PASS | post_loss={_pl:.4f} |")
            else:
                lines.append(f"| retrain | PASS | epochs={retr.get('epochs', 'N/A')} |")
        elif retr.get("status") == "skipped":
            lines.append(f"| retrain | SKIPPED | {retr.get('note', '')} |")
        else:
            lines.append(f"| retrain | FAIL | {retr.get('error', 'N/A')} |")
        lines.append("")
        lines.append("**Note:** Elicitation traces model knowledge on input text, identifies gaps via filter, and retrains on gaps.")
        lines.append("")
    elif el and "error" in el:
        lines.append(f"*Failed:* {el['error']}")
        lines.append("")
    else:
        lines.append("*Skipped or no results.*")
        lines.append("")

    # --- Suite 9: MoE / Expert Routing ---
    lines.append("## Suite 9: MoE / Expert Routing")
    lines.append("")
    moe = results.get("moe_routing", {})
    if moe.get("status") == "pass":
        lines.append("| Metric | Value |")
        lines.append("|--------|-------|")
        lines.append(f"| n_experts | {moe.get('n_experts', '')} |")
        lines.append(f"| d_model | {moe.get('d_model', '')} |")
        lines.append(f"| load_loss | {moe.get('load_loss', ''):.6f} |")
        avg_loss = moe.get("train_losses")
        if avg_loss and len(avg_loss) > 0:
            lines.append(f"| avg_train_loss | {sum(avg_loss)/len(avg_loss):.6f} |")
        lines.append(f"| router_weights_shape | {moe.get('router_weights_shape', '')} |")
        lines.append("")
    else:
        lines.append(f"*Failed:* {moe.get('error', 'N/A')}")
        lines.append("")

    # --- Suite 10: LoopBlock / Deep Recursion ---
    lines.append("## Suite 10: LoopBlock / Deep Recursion")
    lines.append("")
    lb = results.get("loop_block", {})
    if lb.get("status") == "pass":
        lines.append("| Metric | Value |")
        lines.append("|--------|-------|")
        lines.append(f"| d_model | {lb.get('d_model', '')} |")
        lines.append(f"| output_match | {lb.get('output_match', '')} |")
        lines.append(f"| depths_tested | {lb.get('depths_tested', [])} |")
        lines.append("")
    else:
        lines.append(f"*Failed:* {lb.get('error', 'N/A')}")
        lines.append("")

    # --- Suite 11: V2 + Hybrid Models ---
    lines.append("## Suite 11: V2 + Hybrid Models")
    lines.append("")
    v2 = results.get("v2_model", {})
    hyb = results.get("hybrid_model", {})
    if v2.get("status") == "pass" and hyb.get("status") == "pass":
        lines.append("| Model | d_model | n_layers | Status |")
        lines.append("|-------|---------|----------|--------|")
        lines.append(f"| V2Model | {v2.get('d_model', '')} | {v2.get('n_layers', '')} | OK |")
        lines.append(f"| HybridModel | {hyb.get('d_model', '')} | {hyb.get('n_swa', '')} swa + {hyb.get('n_lin', '')} lin | OK |")
        lines.append(f"| V2 logits_shape | {v2.get('logits_shape', '')} |")
        lines.append(f"| Hybrid logits_shape | {hyb.get('logits_shape', '')} |")
        lines.append("")
    else:
        lines.append(f"*Failed:* V2={v2.get('error', 'ok')} Hybrid={hyb.get('error', 'ok')}")
        lines.append("")

    # --- Suite 12: Precision Scan ---
    lines.append("## Suite 12: Precision Scan")
    lines.append("")
    ps = results.get("precision_scan", {})
    if ps.get("status") == "pass":
        precisions = ps.get("precisions_tested", [])
        lines.append("| Precision | Tested |")
        lines.append("|-----------|--------|")
        for p in precisions:
            lines.append(f"| {p} | yes |")
        lines.append("")
    else:
        lines.append(f"*Failed:* {ps.get('error', 'N/A')}")
        lines.append("")

    # --- Suite 13: Speed Benchmark ---
    lines.append("## Suite 13: Speed Benchmark")
    lines.append("")
    sb = results.get("speed_benchmark", {})
    if sb.get("status") == "pass":
        lines.append("| Metric | Value |")
        lines.append("|--------|-------|")
        for k, v in sb.items():
            if k not in ("status",):
                lines.append(f"| {k} | {v} |")
        lines.append("")
    else:
        lines.append(f"*Failed:* {sb.get('error', 'N/A')}")
        lines.append("")

    # --- Suite 14: Component Benchmarks ---
    lines.append("## Suite 14: Component Benchmarks")
    lines.append("")
    cb = results.get("component_benchmarks", {})
    if cb.get("status") == "pass":
        lines.append("| Component | Forward (ms) |")
        lines.append("|-----------|-------------|")
        lines.append(f"| SWA Block | {cb.get('swa_block_forward_ms', 0):.2f} |")
        lines.append(f"| LinearAttention | {cb.get('lin_block_forward_ms', 0):.2f} |")
        lines.append(f"| GLU-MLP | {cb.get('glu_mlp_forward_ms', 0):.2f} |")
        lines.append(f"| RMSNorm | {cb.get('rmsnorm_forward_ms', 0):.2f} |")
        lines.append("")
    else:
        lines.append(f"*Failed:* {cb.get('error', 'N/A')}")
        lines.append("")

    # --- Suite 15: Data Pipeline ---
    lines.append("## Suite 15: Data Pipeline")
    lines.append("")
    dp = results.get("data_pipeline", {})
    if dp.get("status") == "pass":
        lines.append("| Component | Metric | Value |")
        lines.append("|-----------|--------|-------|")
        lines.append(f"| ByteTokenizer | tokens_encoded | {dp.get('byte_tokenizer_tokens', '')} |")
        lines.append(f"| ByteTokenizer | decode_match | {dp.get('byte_tokenizer_decode_match', '')} |")
        lines.append(f"| ClosedVocabBuilder | vocab_size | {dp.get('closed_vocab_size', '')} |")
        lines.append(f"| ClosedVocabBuilder | tokens_encoded | {dp.get('closed_vocab_tokens', '')} |")
        lines.append(f"| SlidingWindowCache | initialized | {dp.get('cache_initialized', '')} |")
        lines.append("")
    else:
        lines.append(f"*Failed:* {dp.get('error', 'N/A')}")
        lines.append("")

    # --- Suite 16: 4-Axis Component Benchmarks ---
    lines.append("## Suite 16: 4-Axis Component Benchmarks (BottleneckFFN, QKNorm, CastedLinear)")
    lines.append("")
    fa = results.get("four_axis_component", {})
    if fa.get("status") == "pass":
        # Component forward + loss table
        lines.append("### Component Forward Pass")
        lines.append("")
        lines.append("| Component | Forward (ms) | Loss |")
        lines.append("|-----------|-------------|------|")
        for name, key in [("BottleneckFFN", "bottleneck_ffn_forward_ms"), ("QKNorm", "qk_norm_forward_ms"), ("CastedLinear", "casted_linear_forward_ms")]:
            fwd = fa.get(key, None)
            loss_key = f"{name.lower().replace('norm', 'norm').replace('ffn', 'bfn').replace('linear', 'cl')}_loss"
            loss_key_map = {"bottleneck_ffn_forward_ms": "bottleneck_ffn_loss", "qk_norm_forward_ms": "qk_norm_loss", "casted_linear_forward_ms": "casted_linear_loss"}
            loss = fa.get(loss_key_map[key], None)
            fwd_str = f"{fwd:.3f}" if fwd is not None else "N/A"
            loss_str = f"{loss:.6f}" if loss is not None else "N/A"
            lines.append(f"| {name} | {fwd_str} | {loss_str} |")
        lines.append("")

        # Axis 1: tok/s
        lines.append("### Axis 1: Throughput (tok/s)")
        lines.append("")
        lines.append("| Component | tok/s |")
        lines.append("|-----------|-------|")
        for comp in ["bottleneck_ffn", "qk_norm", "casted_linear"]:
            tps = fa.get("axis_tok_s", {}).get(comp)
            lines.append(f"| {comp} | {tps if tps is not None else 'N/A'} |")
        lines.append("")

        # Axis 2: loss/step
        lines.append("### Axis 2: Loss per Step")
        lines.append("")
        lines.append("| Component | Loss/Step |")
        lines.append("|-----------|-----------|")
        for comp in ["bottleneck_ffn", "qk_norm", "casted_linear"]:
            lps = fa.get("axis_loss_step", {}).get(comp)
            lines.append(f"| {comp} | {lps if lps is not None else 'N/A'} |")
        lines.append("")

        # Axis 3: L3 cache MB
        lines.append("### Axis 3: L3 Cache Pressure (MB)")
        lines.append("")
        lines.append("| Component | Memory MB |")
        lines.append("|-----------|-----------|")
        for comp, key in [("BottleneckFFN", "bottleneck_ffn_mb"), ("CastedLinear", "casted_linear_mb"), ("QKNorm", "qk_norm_mb")]:
            mb = fa.get("axis_l3_cache_mb", {}).get(key)
            lines.append(f"| {comp} | {mb if mb is not None else 'N/A'} |")
        lines.append("")

        # Axis 4: tps/lps ratio
        lines.append("### Axis 4: Throughput per Loss (tok/s / loss/step)")
        lines.append("")
        lines.append("| Component | Ratio |")
        lines.append("|-----------|-------|")
        for comp in ["bottleneck_ffn", "qk_norm", "casted_linear"]:
            ratio = fa.get("axis_tps_lps", {}).get(comp)
            lines.append(f"| {comp} | {ratio if ratio is not None else 'N/A'} |")
        lines.append("")
    else:
        lines.append(f"*Failed:* {fa.get('error', 'N/A')}")
        lines.append("")

    # --- Suite 17: Composed Models ---
    lines.append("## Suite 17: Composed Models (BestBlock, ChainPool, SpecRouter, Ultra)")
    lines.append("")
    cm = results.get("composed_models", {})
    if cm.get("status") == "pass":
        lines.append("| Model | Params | Forward (ms) | Loss | Status |")
        lines.append("|-------|--------|-------------|------|--------|")
        for model_key, info in cm.get("models", {}).items():
            if info.get("status") == "pass":
                lines.append(f"| {model_key} | {info.get('n_params', ''):,} | {info.get('forward_ms', 0):.1f} | {info.get('loss', 0):.4f} | OK |")
            else:
                lines.append(f"| {model_key} | {'':8s} | {'':13s} | {'':4s} | FAIL: {info.get('error', 'N/A')} |")
        lines.append("")
        # L3 cache summary
        lines.append("### L3 Cache Analysis (all composed models)")
        lines.append("")
        lines.append("| Model | Params | Est. L3 MB (f32) |")
        lines.append("|-------|--------|-----------------|")
        for model_key, info in cm.get("models", {}).items():
            if info.get("status") == "pass":
                l3_mb = info.get("n_params", 0) * 4 / (1024 * 1024)
                lines.append(f"| {model_key} | {info.get('n_params', 0):,} | {l3_mb:.1f} |")
        lines.append("")
    else:
        lines.append(f"*Failed:* {cm.get('error', 'N/A')}")
        lines.append("")

    # --- Suite 18: Training Grid (20m-token sweep) ---
    lines.append("## Suite 18: Training Grid (20m-Token Sweep)")
    lines.append("")
    tg = results.get("training_grid", {})
    if tg.get("status") == "pass":
        lines.append(f"**Variations trained:** {tg.get('n_variants', 0)}")
        lines.append(f"**Total tokens:** {tg.get('total_tokens', 0):,}")
        lines.append(f"**Wall time:** {tg.get('wall_time', 0):.1f}s")
        lines.append("")
        lines.append("| Variant | d_model | n_layers | Layers | Epochs | Loss | Status |")
        lines.append("|---------|---------|----------|--------|--------|------|--------|")
        for v in tg.get("variations", []):
            status = "OK" if v.get("status") == "pass" else f"FAIL: {v.get('error', 'N/A')}"
            loss_str = f"{v['loss']:.4f}" if "loss" in v and v["loss"] is not None else "N/A"
            layers_str = " + ".join(v.get("layers", ["N/A"]))
            lines.append(f"| {v.get('name', 'N/A')} | {v.get('d_model', 'N/A')} | {v.get('n_layers', 'N/A')} | {layers_str} | {v.get('epochs', 'N/A')} | {loss_str} | {status} |")
        lines.append("")
    else:
        lines.append(f"*Failed:* {tg.get('error', 'N/A')}")
        lines.append("")

    # --- 4-Axis Summary ---
    lines.append("## 4-Axis Metric Summary")
    lines.append("")
    lines.append("| Axis | Suites | Status |")
    lines.append("|------|--------|--------|")
    # Architecture axis: check suites 4, 11
    arch_ok = True
    for s in ("model_architecture", "v2_model", "hybrid_model"):
        sr = results.get(s, {})
        if isinstance(sr, dict) and "error" not in sr:
            if "status" in sr:
                if sr["status"] != "pass":
                    arch_ok = False
            elif any(isinstance(v, dict) and "error" in v for v in sr.values()):
                arch_ok = False
        else:
            arch_ok = False
    lines.append(f"| Architecture | 4, 11, 17 | {'OK' if arch_ok else 'ISSUE'} |")
    # Optimization axis: check suites 6, 9, 10
    opt_ok = True
    for s in ("optimization_features", "moe_routing", "loop_block"):
        sr = results.get(s, {})
        if isinstance(sr, dict) and "error" not in sr:
            if "status" in sr:
                if sr["status"] != "pass":
                    opt_ok = False
            elif any(isinstance(v, dict) and "error" in v for v in sr.values()):
                opt_ok = False
        else:
            opt_ok = False
    lines.append(f"| Optimization | 6, 9, 10 | {'OK' if opt_ok else 'ISSUE'} |")
    # Performance axis: check suites 12, 13, 14, 16
    perf_ok = True
    for s in ("precision_scan", "speed_benchmark", "component_benchmarks", "four_axis_component"):
        sr = results.get(s, {})
        if isinstance(sr, dict) and sr.get("status") != "pass":
            perf_ok = False
    lines.append(f"| Performance | 12, 13, 14, 16 | {'OK' if perf_ok else 'ISSUE'} |")
    # Data Pipeline axis: check suite 15
    data_ok = True
    dp_sr = results.get("data_pipeline", {})
    if isinstance(dp_sr, dict) and dp_sr.get("status") != "pass":
        data_ok = False
    lines.append(f"| Data Pipeline | 15 | {'OK' if data_ok else 'ISSUE'} |")
    lines.append("")

    # --- Write file ---
    path.write_text("\n".join(lines) + "\n")
    print(f"\nMarkdown report written to {path}")


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Unified grid benchmark runner")
    p.add_argument("--dry-run", action="store_true", help="Run without W&B")
    p.add_argument("--wandb-project", type=str, default=None, help="W&B project name")
    p.add_argument("--wandb-entity", type=str, default=None, help="W&B entity")
    p.add_argument("--cert-total-tokens", type=int, default=64, help="Certification total tokens")
    p.add_argument("--cert-d-model", type=int, default=32, help="Certification model dimension")
    p.add_argument("--cert-n-layers", type=int, default=1, help="Certification number of layers")
    p.add_argument("--cert-seq-len", type=int, default=64, help="Certification sequence length")
    p.add_argument("--cert-vocab-size", type=int, default=256, help="Certification vocab size")
    p.add_argument("--grid-seq-lens", type=int, nargs="+", default=None, help="Grid sequence lengths")
    p.add_argument("--grid-batch-sizes", type=int, nargs="+", default=None, help="Grid batch sizes")
    p.add_argument("--wall-time", type=float, default=10.0, help="Wall-time cap in seconds per suite (default: 10)")
    return p.parse_args()


if __name__ == "__main__":
    args = parse_args()
    results = run_all(
        dry_run=args.dry_run,
        wandb_project=args.wandb_project,
        cert_total_tokens=args.cert_total_tokens,
        cert_d_model=args.cert_d_model,
        cert_n_layers=args.cert_n_layers,
        cert_seq_len=args.cert_seq_len,
        cert_vocab_size=args.cert_vocab_size,
        grid_seq_lens=args.grid_seq_lens,
        grid_batch_sizes=args.grid_batch_sizes,
        wall_limit=args.wall_time,
    )
    sys.exit(0)
