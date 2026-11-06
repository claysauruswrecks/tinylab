"""Pin build_model CLI names before the DRY table refactor."""

from __future__ import annotations

import torch.nn as nn

from tinylab.config import Config
from tinylab.train import build_model


def _model_choices() -> list[str]:
    return [
        "v0",
        "v1",
        "v2",
        "hybrid",
        "v0-allswa",
        "v0-allswa-4l",
        "v0-allswa-3l",
        "v0-allswa-2l",
        "v0-allswa-2l-d128",
        "v0-allswa-2l-f1024",
        "v0-allswa-2l-w128",
        "v0-d192",
        "v0-allswa-2l-w64",
        "v0-allswa-2l-w128-f1024",
        "v0-allswa-3l-w128",
        "v0-allswa-6l-d192",
        "v0-allswa-2l-d192",
        "v0-allswa-1l",
        "v0-looped-sandwich",
    ]


class TestBuildModelVariants:
    def test_every_cli_name_builds(self):
        c = Config()
        for name in _model_choices():
            m = build_model(c, name)
            assert isinstance(m, nn.Module), name

    def test_allswa_6_is_all_swa(self):
        m = build_model(Config(), "v0-allswa")
        assert m.c.layer_types == tuple("swa" for _ in range(6))
        assert m.c.n_layers == 6

    def test_d192_keeps_mixed_layers(self):
        m = build_model(Config(), "v0-d192")
        assert m.c.d_model == 192
        assert "lin" in m.c.layer_types

    def test_sandwich_defaults(self):
        m = build_model(Config(), "v0-looped-sandwich")
        assert m.prelude_layers == 2 and m.core_blocks == 4 and m.R == 4
