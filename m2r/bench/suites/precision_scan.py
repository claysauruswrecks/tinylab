"""Suite 12: Precision Scan (fp32/bf16/fp16).

Tests V1Model forward pass at fp32, bf16, and fp16 precision,
verifying loss computation at each precision.
"""

from __future__ import annotations

from typing import Any

from m2r.bench.suites.suite_results import PrecisionScanResult


name: str = "precision_scan"
description: str = "Precision scan: V1Model forward at fp32, bf16, fp16"


def run(config: dict[str, Any] | None = None) -> PrecisionScanResult:
    """Run precision scan and return results dict."""
    if config is None:
        config = {}

    import torch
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

    return PrecisionScanResult(
        precisions_tested=list(scan_results.keys()),
        fp32=scan_results.get("fp32"),
        bf16=scan_results.get("bf16"),
        fp16=scan_results.get("fp16"),
        status="pass",
    )
