"""Suite 8: Elicitation Playbook.

Tests the full elicitation workflow: trace generation, filtering,
and retraining on a small corpus of text samples.
"""

from __future__ import annotations

from pathlib import Path

from typing import Any

from m2r.bench.suites.suite_results import ElicitationResult


name: str = "elicitation"
description: str = "Elicitation playbook: trace generation, filtering, and retraining"


def run(config: dict[str, Any] | None = None) -> ElicitationResult:
    """Run elicitation playbook benchmark and return results dict."""
    if config is None:
        config = {}

    suite8_results = {}
    try:
        import torch
        from m2r.elicitation.tracer import generate_traces
        from m2r.elicitation.filter import (
            filter_traces,
            get_quality_summary,
            save_filtered_traces,
        )
        from m2r.elicitation.retrain import retrain_model
        from m2r.config import ModelConfig
        from m2r.model.core import Model
        from m2r.model.swa import swa_mask
        from m2r.data.tokenizer import UnicodeTokenizer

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

        # Step 1: Tracer
        try:
            samples = [{"problem": t, "answer": t} for t in texts]
            traces = generate_traces(
                model_elic,
                samples,
                sample_size=min(3, len(texts)),
                max_new_tokens=4,
                temperature=0.7,
                seed=42,
            )
            suite8_results["tracer"] = {
                "status": "ok",
                "trace_count": len(traces) if isinstance(traces, list) else 1,
            }
        except Exception as e:
            suite8_results["tracer"] = {"error": str(e)}
            traces = []

        # Step 2: Filter
        try:
            if traces:
                filtered = filter_traces(traces, top_k=0.5, min_score=0.0)
                summary = get_quality_summary(traces)
                tmp_path = Path(__file__).parent.parent / "tmp_elicitation_traces.jsonl"
                save_filtered_traces(filtered, tmp_path)
                suite8_results["filter"] = {
                    "status": "ok",
                    "total_traces": len(traces),
                    "filtered_count": len(filtered),
                    "mean_score": summary.get("mean_score", 0.0),
                }
            else:
                suite8_results["filter"] = {
                    "status": "skipped",
                    "note": "no traces to filter",
                }
        except Exception as e:
            suite8_results["filter"] = {"error": str(e)}

        # Step 3: Retrain
        try:
            if traces and suite8_results.get("filter", {}).get("status") == "ok":
                model_elic.tokenizer = UnicodeTokenizer()
                tmp_dir = Path(__file__).parent.parent / "tmp_elicitation_ckpts"
                trained = retrain_model(
                    model_elic,
                    traces,
                    output_dir=tmp_dir,
                    lr=1e-5,
                    epochs=1,
                    batch_size=2,
                    max_len=32,
                    device="cpu",
                    seed=42,
                )
                suite8_results["retrain"] = {"status": "ok", "epochs": 1}
            else:
                suite8_results["retrain"] = {
                    "status": "skipped",
                    "note": "not enough traces to retrain",
                }
        except Exception as e:
            suite8_results["retrain"] = {"error": str(e)}

    except Exception as e:
        import traceback

        traceback.print_exc()
        suite8_results = {"error": str(e)}

    tracer = suite8_results.get("tracer") or {}
    filter_ = suite8_results.get("filter") or {}
    retrain = suite8_results.get("retrain") or {}
    if isinstance(tracer, dict):
        tracer_status = tracer.get("status", "fail")
        trace_count = tracer.get("trace_count")
    else:
        tracer_status = "fail"
        trace_count = None
    if isinstance(filter_, dict):
        filter_status = filter_.get("status", "fail")
        total_traces = filter_.get("total_traces")
        filtered_count = filter_.get("filtered_count")
        mean_score = filter_.get("mean_score")
    else:
        filter_status = "fail"
        total_traces = None
        filtered_count = None
        mean_score = None
    if isinstance(retrain, dict):
        retrain_status = retrain.get("status", "fail")
        epochs = retrain.get("epochs")
    else:
        retrain_status = "fail"
        epochs = None

    return ElicitationResult(
        tracer_status=tracer_status,
        trace_count=trace_count,
        filter_status=filter_status,
        total_traces=total_traces,
        filtered_count=filtered_count,
        mean_score=mean_score,
        retrain_status=retrain_status,
        epochs=epochs,
        error=suite8_results.get("error"),
    )
