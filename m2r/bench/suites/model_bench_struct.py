"""Model bench result struct.

Typed result for ``bench/suites/model_bench.py`` so the
benchmark runner does not carry ``dict[str, Any]`` through
the call chain.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ModelBenchRow:
    """One row in the model bench CSV output.

    Attributes:
        model: Model name (e.g. ``best_block``, ``v1``).
        n_params: Number of stored parameters.
        forward_ms: Wall-clock forward pass time in milliseconds.
        loss: Cross-entropy loss on the forward pass.
    """

    model: str
    n_params: int
    forward_ms: float
    loss: float

    def to_dict(self) -> dict[str, object]:
        """Return a dict suitable for ``csv.DictWriter``."""
        return {
            "model": self.model,
            "n_params": self.n_params,
            "forward_ms": self.forward_ms,
            "loss": self.loss,
        }
