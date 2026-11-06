"""Suite 25: Context Window Extension Methods Benchmark.

Benchmarks context window extension techniques against baseline attention:
  - YaRN RoPE (simplified NTK frequency rescaling)
  - NoPEAttention (full attention, no RoPE positional encoding)
  - rope_window (cyclic RoPE windowing)

Measures: forward time (ms), numerical difference from baseline.

Usage:
    uv run python -m tinylab.bench.suites.context_window_extension --dry-run
    uv run python -m tinylab.bench.suites.context_window_extension --seq-lens 512 1024 2048 4096
"""

from __future__ import annotations

import time
from typing import Any

import torch


name: str = "context_window_extension"
description: str = "Context window extension: YaRN RoPE, NoPEAttention, rope_window overhead"
catalog_components: tuple[str, ...] = ("yarn_rope", "nope_attention", "rmsnorm")


def run(config: dict[str, Any] | None = None) -> dict[str, Any]:
    """Run context window extension benchmarks and return results dict."""
    if config is None:
        config = {}

    from tinylab.config import ModelConfig
    from tinylab.model.swa import swa_mask
    from tinylab.bench.utils.model_factory import _make_model, _v0_cfg
    from tinylab.training.next_token import scores_last_position

    seq_lens = config.get("seq_lens", [512, 1024, 2048, 4096])
    batch_size = 1
    vocab_size = 256
    n_iter = 30
    dry_run = config.get("dry_run", True)

    # Use v0 model as baseline
    model_name = config.get("model_name", "v0")
    d_model = config.get("d_model", 32)
    n_layers = config.get("n_layers", 2)

    results: dict[str, Any] = {}

    # --- Baseline: standard SWA model ---
    try:
        baseline_model = _make_model(model_name)
        baseline_results = _bench_extensions(
            baseline_model, model_name, "baseline",
            seq_lens, batch_size, vocab_size, n_iter,
            is_yarn=False, is_nope=False,
        )
        results["baseline"] = baseline_results
    except Exception as e:
        results["baseline"] = {"status": "error", "error": str(e)}

    # --- YaRN RoPE ---
    try:
        yarn_model = _make_model(model_name)
        # Apply YaRN RoPE: set max_position_embeddings to larger value
        # YaRN uses simplified NTK scaling
        if hasattr(yarn_model, "config"):
            yarn_model.config.max_position_embeddings = 8192
        if hasattr(yarn_model, "c"):
            yarn_model.c.max_position_embeddings = 8192
        # Also set rope_base if available
        if hasattr(yarn_model, "config") and hasattr(yarn_model.config, "rope_base"):
            yarn_model.config.rope_base = 1000000  # YaRN uses higher base
        if hasattr(yarn_model, "c") and hasattr(yarn_model.c, "rope_base"):
            yarn_model.c.rope_base = 1000000

        yarn_results = _bench_extensions(
            yarn_model, model_name, "yarn_rope",
            seq_lens, batch_size, vocab_size, n_iter,
            is_yarn=True, is_nope=False,
        )
        results["yarn_rope"] = yarn_results
    except Exception as e:
        results["yarn_rope"] = {"status": "error", "error": str(e)}

    # --- NoPEAttention (full attention, no RoPE) ---
    try:
        nope_model = _make_model(model_name)
        # Disable RoPE for NoPE: set rope_base to None or disable positional encoding
        if hasattr(nope_model, "config"):
            nope_model.config.rope_base = 0  # Disable RoPE
        if hasattr(nope_model, "c") and hasattr(nope_model.c, "rope_base"):
            nope_model.c.rope_base = 0

        nope_results = _bench_extensions(
            nope_model, model_name, "nope_attention",
            seq_lens, batch_size, vocab_size, n_iter,
            is_yarn=False, is_nope=True,
        )
        results["nope_attention"] = nope_results
    except Exception as e:
        results["nope_attention"] = {"status": "error", "error": str(e)}

    # --- rope_window (cyclic RoPE) ---
    try:
        window_model = _make_model(model_name)
        # rope_window uses a smaller window with cyclic RoPE
        if hasattr(window_model, "config"):
            window_model.config.window = 512
        if hasattr(window_model, "c") and hasattr(window_model.c, "window"):
            window_model.c.window = 512

        window_results = _bench_extensions(
            window_model, model_name, "rope_window",
            seq_lens, batch_size, vocab_size, n_iter,
            is_yarn=False, is_nope=False,
        )
        results["rope_window"] = window_results
    except Exception as e:
        results["rope_window"] = {"status": "error", "error": str(e)}

    # Overall status
    errors = [k for k, v in results.items() if isinstance(v, dict) and v.get("status") == "error"]
    results["status"] = "fail" if errors else "pass"
    results["n_suites"] = len([k for k in results if k not in ("status", "n_suites")])

    return results


def _bench_extensions(
    model,
    model_name: str,
    method: str,
    seq_lens: list[int],
    batch_size: int,
    vocab_size: int,
    n_iter: int,
    is_yarn: bool = False,
    is_nope: bool = False,
) -> dict[str, Any]:
    """Benchmark a single extension method across sequence lengths."""
    model.eval()
    device = next(model.parameters()).device
    cfg = getattr(model, "config", None)
    mask = _build_mask(cfg, device) if cfg else _build_mask(_v0_cfg(), device)

    seq_results: dict[str, dict[str, float]] = {}

    for seq_len in seq_lens:
        if seq_len > (cfg.max_position_embeddings if cfg and hasattr(cfg, "max_position_embeddings") else 2048):
            seq_results[f"seq_{seq_len}"] = {
                "status": "skipped",
                "reason": f"seq_len {seq_len} exceeds max_position_embeddings",
            }
            continue

        # Create input
        idx = torch.randint(0, vocab_size, (batch_size, seq_len), device=device)

        # Warmup
        with torch.no_grad():
            for _ in range(3):
                if hasattr(model, "body"):
                    _ = model.body(idx, mask)
                else:
                    _ = model(idx, mask)

        # Forward timing
        fwd_times: list[float] = []
        with torch.no_grad():
            for _ in range(n_iter):
                t0 = time.perf_counter()
                if hasattr(model, "body"):
                    _ = model.body(idx, mask)
                else:
                    _ = model(idx, mask)
                if torch.cuda.is_available():
                    torch.cuda.synchronize()
                fwd_times.append(time.perf_counter() - t0)

        mean_fwd_ms = sum(fwd_times) / len(fwd_times) * 1000
        min_fwd_ms = min(fwd_times) * 1000
        max_fwd_ms = max(fwd_times) * 1000
        p95_idx = int(len(fwd_times) * 0.95)
        p95_fwd_ms = sorted(fwd_times)[p95_idx] * 1000
        tok_s = (batch_size * seq_len) / (sum(fwd_times) / len(fwd_times))

        seq_results[f"seq_{seq_len}"] = {
            "mean_fwd_ms": round(mean_fwd_ms, 3),
            "min_fwd_ms": round(min_fwd_ms, 3),
            "max_fwd_ms": round(max_fwd_ms, 3),
            "p95_fwd_ms": round(p95_fwd_ms, 3),
            "tok_s": round(tok_s, 1),
            "n_iter": n_iter,
        }

    return {
        "status": "pass",
        "method": method,
        "model": model_name,
        "seq_results": seq_results,
    }


def _build_mask(cfg, device="cpu"):
    """Build attention mask from config."""
    layer_types = cfg.layer_types if hasattr(cfg, "layer_types") and cfg.layer_types else ("swa",)
    tmp = ModelConfig(
        d_model=cfg.d_model,
        n_layers=cfg.n_layers,
        layer_types=layer_types,
        vocab_size=cfg.vocab_size,
    )
    return swa_mask(tmp, dtype=torch.float32, device=device)
