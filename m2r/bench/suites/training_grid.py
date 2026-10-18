"""Suite 18: 20m-Token Training Grid (Top Model Variations).

Trains 6 model configurations (v0-small, v1-small, v1-medium,
ultra-small, best_block-small, composition-small) sweeping
top model variations at 20m tokens each.
"""

from __future__ import annotations

import time
import torch
import torch.optim as optim
from typing import Any

from m2r.bench.suites.suite_results import TrainingGridConfigResult, TrainingGridResult


name: str = "training_grid"
description: str = "Training grid: 6 model variations at 20m tokens each"


def run(config: dict[str, Any] | None = None) -> TrainingGridResult:
    """Run training grid and return results dict keyed by config name."""
    if config is None:
        config = {}

    from m2r.config import ModelConfig
    from m2r.model.core import Model
    from m2r.model.v1.core import V1Model
    from m2r.model.ultra_model import UltraModel
    from m2r.model.best_block_model import BestBlockModel
    from m2r.model.composition_model import CompositionModel
    from m2r.model.v1.config import V1Config
    from m2r.model.swa import swa_mask
    from m2r.catalog import BENCH_TRAIN_ROWS, GRID_TOKENS
    from m2r.training.next_token import align_next_token, scores_last_position

    SUITE18_CONFIGS = [dict(row) for row in BENCH_TRAIN_ROWS]

    dry_run = config.get("dry_run", True)
    token_budget = 1024 if dry_run else config.get("total_tokens", GRID_TOKENS)
    for _cfg in SUITE18_CONFIGS:
        _cfg["total_tokens"] = token_budget

    suite18_results: dict[str, Any] = {}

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
            _model_cfg = ModelConfig(
                d_model=_d_model,
                n_layers=_n_layers,
                layer_types=("swa",) * _n_layers,
                vocab_size=128,
            )
            _mask = swa_mask(_model_cfg, dtype=torch.float32, device="cpu")

            if _model_type == "v0":
                _model = Model(_model_cfg)
            elif _model_type == "v1":
                _v1_cfg = V1Config(
                    d_model=_d_model,
                    n_layers=_n_layers,
                    layer_types=("banded_swa",) * _n_layers,
                    vocab_size=128,
                    latent_dim=_d_model // 4,
                )
                _model = V1Model(_v1_cfg)
            elif _model_type == "ultra":
                _model = UltraModel(_model_cfg, n_layers=1, n_experts=2)
            elif _model_type == "best_block":
                _model = BestBlockModel(_model_cfg, n_layers=1, n_experts=2)
            elif _model_type == "composition":
                _model = CompositionModel(_model_cfg, n_rounds=1, n_experts=2, depth_scale=1.0, n_blocks=1)
            else:
                raise ValueError(f"Unknown model type: {_model_type}")

            _n_params = sum(p.numel() for p in _model.parameters())
            _model.train()

            _tokens_per_step = _batch_size * _seq_len
            _steps = max(1, _total_tokens // _tokens_per_step)

            _optimizer = optim.Adam(_model.parameters(), lr=1e-3)
            _loss_fn = torch.nn.CrossEntropyLoss()

            initial_loss = None
            final_loss = None
            _loss_log: list[float] = []
            _log_every = max(1, _steps // 10)

            _t0 = time.perf_counter()
            for _step in range(_steps):
                _input_ids = torch.randint(0, 128, (_seq_len, _seq_len), device="cpu")
                _idx, _tgt, _graded = align_next_token(
                    _input_ids,
                    _input_ids,
                    None,
                    last_position_only=scores_last_position(_model),
                )
                if _model_type == "v1":
                    _loss = _model.loss(_idx, _tgt, _mask, loss_mask=_graded)
                else:
                    _loss = _model.full_loss(_idx, _tgt, _mask, loss_mask=_graded)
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

        except Exception as _e:
            import traceback

            traceback.print_exc()
            suite18_results[_name] = {"status": "fail", "error": str(_e)}

    suite18_results["status"] = "pass"

    # Convert each config entry to TrainingGridConfigResult
    converted: dict[str, TrainingGridConfigResult] = {}
    for name, entry in suite18_results.items():
        if name == "status":
            continue
        if isinstance(entry, dict):
            converted[name] = TrainingGridConfigResult(**{k: v for k, v in entry.items()})
        else:
            converted[name] = TrainingGridConfigResult(status=str(entry))

    return TrainingGridResult(results=converted, status="pass")
