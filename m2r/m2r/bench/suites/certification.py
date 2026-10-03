"""Suite 2: Certification benchmark (tokenizer-agnostic).

Runs a training run with each tokenizer type and verifies
loss convergence. Used to certify that the model
architecture is tokenizer-agnostic.
"""

from __future__ import annotations

from typing import Any


name: str = "certification"
description: str = "Certification benchmark verifying tokenizer-agnostic training across unicode, byte_only, closed_vocab"


def run(config: dict[str, Any] | None = None) -> dict[str, Any]:
    """Run the certification benchmark and return results dict keyed by tokenizer type."""
    if config is None:
        config = {}

    from m2r.bench.runners.certification_bench import run_certification_benchmark

    cert_results = run_certification_benchmark(
        data_file=config.get("data_file", ""),
        tokenizer_types=config.get("tokenizer_types", ["unicode", "byte_only", "closed_vocab"]),
        total_tokens=config.get("cert_total_tokens", 64),
        d_model=config.get("cert_d_model", 32),
        n_layers=config.get("cert_n_layers", 1),
        seq_len=config.get("cert_seq_len", 64),
        vocab_size=config.get("cert_vocab_size", 256),
        wandb_project=config.get("wandb_project") if config.get("dry_run") is False else None,
        csv_path=None,
    )
    return cert_results
