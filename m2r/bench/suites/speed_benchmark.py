"""Suite 13: Speed Benchmark (v0 vs v1 forward/fb timing).

Times forward and backward passes for V1Model at 1, 2, and 3 layers.
"""

from __future__ import annotations

import time

from typing import Any

from m2r.bench.suites.suite_results import SpeedBenchmarkResult


name: str = "speed_benchmark"
description: str = "Speed benchmark: V1Model forward/backward timing at 1/2/3 layers"


def run(config: dict[str, Any] | None = None) -> SpeedBenchmarkResult:
    """Run speed benchmark and return results dict."""
    if config is None:
        config = {}

    import torch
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

        # Backward timing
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

    result = SpeedBenchmarkResult(
        d_model=cfg_speed.d_model,
        steps=2,
        speed_n1_fwd_ms=speed_results.get("n1", {}).get("fwd_ms"),
        speed_n1_fb_ms=speed_results.get("n1", {}).get("fb_ms"),
        speed_n2_fwd_ms=speed_results.get("n2", {}).get("fwd_ms"),
        speed_n2_fb_ms=speed_results.get("n2", {}).get("fb_ms"),
        speed_n3_fwd_ms=speed_results.get("n3", {}).get("fwd_ms"),
        speed_n3_fb_ms=speed_results.get("n3", {}).get("fb_ms"),
        status="pass",
    )

    return result
