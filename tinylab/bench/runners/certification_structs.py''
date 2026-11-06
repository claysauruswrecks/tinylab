"""Certification bench result struct.

Typed result for ``bench/runners/certification_bench.py`` so the
certification benchmark runner does not carry ``dict[str, Any]``
through the call chain.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class TokenizerCertResult:
    """Result for one tokenizer in the certification benchmark.

    Attributes:
        status: ``"complete"`` or ``"skip"``.
        first_loss: Loss at step 0 (only when complete).
        last_loss: Loss at the final step (only when complete).
        avg_loss: Mean loss across all steps (only when complete).
        min_loss: Minimum loss (only when complete).
        max_loss: Maximum loss (only when complete).
        loss_trend: Final loss minus first loss (only when complete).
        steps: Number of training steps completed (only when complete).
        total_tokens: Total tokens processed (only when complete).
        training_tps: Tokens per second during training (only when complete).
        total_time_s: Wall-clock training time in seconds (only when complete).
        reason: Skip reason when status is ``"skip"`` (only when skipped).
    """

    status: str
    first_loss: float | None = None
    last_loss: float | None = None
    avg_loss: float | None = None
    min_loss: float | None = None
    max_loss: float | None = None
    loss_trend: float | None = None
    steps: int | None = None
    total_tokens: int | None = None
    training_tps: float | None = None
    total_time_s: float | None = None
    reason: str | None = None

    def to_dict(self) -> dict[str, object]:
        """Return a dict suitable for ``csv.DictWriter``."""
        if self.status == "skip":
            return {"status": self.status, "reason": self.reason}
        return {
            "status": self.status,
            "first_loss": self.first_loss,
            "last_loss": self.last_loss,
            "avg_loss": round(self.avg_loss, 6) if self.avg_loss is not None else None,
            "min_loss": round(self.min_loss, 6) if self.min_loss is not None else None,
            "max_loss": round(self.max_loss, 6) if self.max_loss is not None else None,
            "loss_trend": round(self.loss_trend, 6) if self.loss_trend is not None else None,
            "steps": self.steps,
            "total_tokens": self.total_tokens,
            "training_tps": round(self.training_tps, 2) if self.training_tps is not None else None,
            "total_time_s": round(self.total_time_s, 3) if self.total_time_s is not None else None,
        }


@dataclass(frozen=True, slots=True)
class CertificationCsvRow:
    """One CSV row for the certification benchmark output."""

    tokenizer: str
    status: str
    first_loss: float | None
    last_loss: float | None
    avg_loss: float | None
    min_loss: float | None
    max_loss: float | None
    loss_trend: float | None
    steps: int | None
    total_tokens: int | None
    training_tps: float | None
    total_time_s: float | None
    d_model: int
    n_layers: int
    seq_len: int
    vocab_size: int
    lr: float

    def to_dict(self) -> dict[str, object]:
        """Return a dict suitable for ``csv.DictWriter``."""
        return {
            "tokenizer": self.tokenizer,
            "status": self.status,
            "first_loss": self.first_loss,
            "last_loss": self.last_loss,
            "avg_loss": round(self.avg_loss, 6) if self.avg_loss is not None else None,
            "min_loss": round(self.min_loss, 6) if self.min_loss is not None else None,
            "max_loss": round(self.max_loss, 6) if self.max_loss is not None else None,
            "loss_trend": round(self.loss_trend, 6) if self.loss_trend is not None else None,
            "steps": self.steps,
            "total_tokens": self.total_tokens,
            "training_tps": round(self.training_tps, 2) if self.training_tps is not None else None,
            "total_time_s": round(self.total_time_s, 3) if self.total_time_s is not None else None,
            "d_model": self.d_model,
            "n_layers": self.n_layers,
            "seq_len": self.seq_len,
            "vocab_size": self.vocab_size,
            "lr": self.lr,
        }
