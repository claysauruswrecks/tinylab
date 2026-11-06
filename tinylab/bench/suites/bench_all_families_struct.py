"""Bench all families result struct.

Typed result for ``bench/suites/bench_all_families.py`` so the
benchmark does not carry ``dict[str, Any]`` through the call chain.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class BenchSeqResult:
    """Per-sequence-length benchmark result.

    Attributes:
        forward_ms: Forward pass wall time in milliseconds.
        tok_s: Tokens per second (forward throughput).
        loss_step: Loss at the last step.
        l3_cache_mb: Estimated L3 cache usage in megabytes.
        inference_ms: Inference wall time (body + tied_logits) in ms.
        inference_tok_s: Tokens per second (inference throughput).
        tps_lps_ratio: Throughput / loss-step ratio.
        seq_len: Sequence length.
    """

    forward_ms: float
    tok_s: float
    loss_step: float
    l3_cache_mb: float
    inference_ms: float
    inference_tok_s: float
    tps_lps_ratio: float
    seq_len: int
    backward_ms: float = 0.0
    backward_tok_s: float = 0.0
    d_model: int = 64
    n_layers: int = 2
    window: int = 256
    nope_layers: int = 0
    n_experts: int = 0
    rope_base: float = 10000.0
    act: str = "relu2"
    yarn_factor: float = 1.0
    yarn_temp: float = 1.0
    yarn_mode: str = "ntk"
    extension_mode: str = "auto"

    def to_dict(self) -> dict[str, object]:
        """Return a dict for embedding in CSV or W&B."""
        return {
            "forward_ms": self.forward_ms,
            "tok_s": self.tok_s,
            "loss_step": self.loss_step,
            "l3_cache_mb": self.l3_cache_mb,
            "inference_ms": self.inference_ms,
            "inference_tok_s": self.inference_tok_s,
            "backward_ms": self.backward_ms,
            "backward_tok_s": self.backward_tok_s,
            "tps_lps_ratio": self.tps_lps_ratio,
            "seq_len": self.seq_len,
            "d_model": self.d_model,
            "n_layers": self.n_layers,
            "window": self.window,
            "nope_layers": self.nope_layers,
            "n_experts": self.n_experts,
            "rope_base": self.rope_base,
            "act": self.act,
            "yarn_factor": self.yarn_factor,
            "yarn_temp": self.yarn_temp,
            "yarn_mode": self.yarn_mode,
            "extension_mode": self.extension_mode,
        }
