"""Typed struct for model kwargs assembled from CLI args and config.

Used by ``assemble_model_kwargs()`` in ``train/config.py`` to build the
keyword-argument dict passed to ``build_model()``.  Validation happens
at CLI-parse time (startup); the struct is never touched during training
or inference hot paths.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from m2r.model.depth_sampler import DepthSampler


@dataclass(frozen=True, slots=True)
class ModelKwargs:
    """Immutable container for model kwargs assembled from CLI args.

    Each field is optional (``None`` means the CLI arg was not provided).
    The struct is converted to a plain dict by callers via ``.to_dict()``.
    """

    depth_sampler: "DepthSampler | None" = None
    early_exit: bool = False
    exit_threshold: float | None = None
    exit_patience: int | None = None
    max_r: int | None = None
    prelude_layers: int | None = None
    core_blocks: int | None = None
    loop_r: int | None = None
    coda_layers: int | None = None
    moe_routing: bool = False
    moe_routes: int | None = None
    fp_thresh: float | None = None
    max_iter: int | None = None
    max_iter_dist: str | None = None
    stepsize_decay_eval: float | None = None
    stepsize: float | None = None
    stepsize_decay: float | None = None
    decay_patience: int | None = None
    init_std: float | None = None
    fixed_init: Any = None
    d_model: int | None = None
    n_layers: int | None = None
    encoder_layers: int | None = None
    decoder_layers: int | None = None
    sliding_window: int | None = None
    readout: str | None = None
    sequence_loss: bool = False
    gru_sequence_loss: bool = False
    autoregressive_loss: bool = False
    bce_loss: bool = False
    scheduled_sampling: bool = False
    init_scheme: str | None = None
    adaptive_softmax: bool = False
    chunks: tuple[int, ...] | None = None
    banned_tokens: tuple[int, ...] | None = None
    d_mem: int | None = None
    imitation_loss: bool = False
    imitation_lambda: float | None = None
    professor_forcing: bool = False
    noise_scale: float | None = None

    def to_dict(self) -> dict[str, Any]:
        """Return a plain dict with only fields that were explicitly set.

        Fields with ``None`` are omitted.  Boolean fields are only included
        when ``True``.  Non-bool fields with value ``False`` are omitted.
        """
        d: dict[str, Any] = {}
        for field in self.__dataclass_fields__.values():
            value = getattr(self, field.name)
            if value is None:
                continue
            if isinstance(value, bool):
                if value:
                    d[field.name] = value
                continue
            d[field.name] = value
        return d
