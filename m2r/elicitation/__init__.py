"""Elicitation modules — tracer, filter, and retrain for the elicitation loop.

This package implements the three core components of the reasoning elicitation
playbook:
- ``tracer`` — generate candidate reasoning traces
- ``filter`` — score and select top traces
- ``retrain`` — fine-tune the model on selected traces

Usage::

    from m2r.elicitation.tracer import generate_traces
    from m2r.elicitation.filter import filter_traces
    from m2r.elicitation.retrain import retrain_model

    traces = generate_traces(model, dataset)
    filtered = filter_traces(traces, top_k=0.2)
    model = retrain_model(model, filtered, output_dir)
"""

from __future__ import annotations

__all__ = ["tracer", "filter", "retrain"]
