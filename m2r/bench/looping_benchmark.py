"""Phase 5 helper: stored-param comparison for stacked vs looped.

Does not train. Instantiates models on CPU and prints a table.

Usage:
    cd /home/hermes/workspace/private/littlemachines/m2r
    uv run python bench/looping_benchmark.py
"""

from __future__ import annotations

from m2r.config import ModelConfig
from m2r.model.core import Model
from m2r.model.sandwich_model import SandwichModel


def _numel(model) -> int:
    return sum(p.numel() for p in model.parameters())


def stacked_allswa(n_layers: int = 6) -> Model:
    cfg = ModelConfig(
        n_layers=n_layers,
        layer_types=tuple("swa" for _ in range(n_layers)),
    )
    return Model(cfg)


def sandwich(prelude: int, core: int, r: int, coda: int) -> SandwichModel:
    return SandwichModel(
        ModelConfig(),
        prelude_layers=prelude,
        core_blocks=core,
        R=r,
        coda_layers=coda,
    )


def effective_depth(prelude: int, core: int, r: int, coda: int) -> int:
    return prelude + core * r + coda


def main() -> None:
    rows = [
        ("A allswa-6l", stacked_allswa(), 6, 1, 6),
        (
            "B looped-2-4-2-r12",
            sandwich(2, 4, 12, 2),
            8,
            12,
            effective_depth(2, 4, 12, 2),
        ),
        (
            "C looped-2-2-2-r24",
            sandwich(2, 2, 24, 2),
            6,
            24,
            effective_depth(2, 2, 24, 2),
        ),
    ]
    print(f"{'name':<24} {'unique':>7} {'R':>4} {'eff_d':>6} {'params':>12}")
    for name, model, unique, r, eff in rows:
        print(f"{name:<24} {unique:>7} {r:>4} {eff:>6} {_numel(model):>12,}")


if __name__ == "__main__":
    main()
