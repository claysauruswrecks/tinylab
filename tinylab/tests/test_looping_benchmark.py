"""Phase 5: looped vs stacked harness tests."""

from __future__ import annotations

import sys
from pathlib import Path

import yaml

from tinylab.bench.runners.launch import build_train_args
from tinylab.config import Config, ModelConfig
from tinylab.model.core import Model
from tinylab.model.sandwich_model import SandwichModel
from tinylab.train import build_model, parse_args


REPO_YAML = Path(__file__).resolve().parents[1] / "bench" / "experiments_grid_all.yaml"


def _numel(m) -> int:
    return sum(p.numel() for p in m.parameters())


class TestSandwichCLI:
    def test_parse_loop_flags(self):
        old = sys.argv
        sys.argv = [
            "train",
            "--model",
            "v0-looped-sandwich",
            "--prelude-layers",
            "2",
            "--core-blocks",
            "2",
            "--loop-r",
            "24",
            "--coda-layers",
            "2",
        ]
        try:
            args = parse_args()
        finally:
            sys.argv = old
        assert args.model == "v0-looped-sandwich"
        assert args.prelude_layers == 2
        assert args.core_blocks == 2
        assert args.loop_r == 24
        assert args.coda_layers == 2

    def test_build_model_respects_kwargs(self):
        m = build_model(
            Config(),
            "v0-looped-sandwich",
            prelude_layers=2,
            core_blocks=2,
            loop_r=24,
            coda_layers=2,
        )
        assert m.prelude_layers == 2
        assert m.core_blocks == 2
        assert m.R == 24
        assert m.coda_layers == 2

    def test_build_model_defaults(self):
        m = build_model(Config(), "v0-looped-sandwich")
        assert m.prelude_layers == 2
        assert m.core_blocks == 4
        assert m.R == 4
        assert m.coda_layers == 2


class TestParamBudgets:
    def test_r_does_not_change_params(self):
        c = ModelConfig()
        a = SandwichModel(c, prelude_layers=2, core_blocks=4, R=4, coda_layers=2)
        b = SandwichModel(c, prelude_layers=2, core_blocks=4, R=12, coda_layers=2)
        assert _numel(a) == _numel(b)

    def test_fewer_core_blocks_fewer_params(self):
        c = ModelConfig()
        b = SandwichModel(c, prelude_layers=2, core_blocks=4, R=12, coda_layers=2)
        cmod = SandwichModel(c, prelude_layers=2, core_blocks=2, R=24, coda_layers=2)
        assert _numel(cmod) < _numel(b)

    def test_looped_c_matches_stacked_plus_two(self):
        stacked = Model(ModelConfig(n_layers=6, layer_types=tuple("swa" for _ in range(6))))
        c_looped = SandwichModel(ModelConfig(), prelude_layers=2, core_blocks=2, R=24, coda_layers=2)
        assert _numel(c_looped) == _numel(stacked)

    def test_looped_b_has_more_params_than_stacked_6(self):
        stacked = Model(ModelConfig(n_layers=6, layer_types=tuple("swa" for _ in range(6))))
        b_looped = SandwichModel(ModelConfig(), prelude_layers=2, core_blocks=4, R=12, coda_layers=2)
        assert _numel(b_looped) > _numel(stacked)

    def test_effective_depth_formula(self):
        assert 2 + 4 * 12 + 2 == 52
        assert 2 + 2 * 24 + 2 == 52


class TestExperimentsYaml:
    def test_abc_present(self):
        data = yaml.safe_load(REPO_YAML.read_text())
        names = [e["name"] for e in data["experiments"]]
        assert "allswa-6l" in names
        assert "looped-2-4-2-r12" in names
        assert "looped-2-2-2-r24" in names

    def test_b_and_c_shapes(self):
        data = yaml.safe_load(REPO_YAML.read_text())
        by = {e["name"]: e for e in data["experiments"]}
        b = by["looped-2-4-2-r12"]
        c = by["looped-2-2-2-r24"]
        assert b["model"] == "v0-looped-sandwich"
        assert b["loop_r"] == 12 and b["core_blocks"] == 4
        assert c["loop_r"] == 24 and c["core_blocks"] == 2


class TestLauncherForwardsFlags:
    def test_package_launcher_forwards(self):
        from tinylab.bench.runners.launch import ExperimentDef

        exp = ExperimentDef(
            name="looped-2-4-2-r12",
            model="v0-looped-sandwich",
            wandb_project="m2r-bench",
            data_source="synthetic",
            data_file="synthetic.parquet",
            prelude_layers=2,
            core_blocks=4,
            loop_r=12,
            coda_layers=2,
        )
        args = build_train_args(exp, exp.wandb_project)
        assert args[args.index("--loop-r") + 1] == "12"
        assert args[args.index("--prelude-layers") + 1] == "2"
        assert args[args.index("--core-blocks") + 1] == "4"
        assert args[args.index("--coda-layers") + 1] == "2"
