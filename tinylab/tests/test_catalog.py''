"""Lock the catalog tokenizer rule and the sweep axes copied from old grids."""

from tinylab.catalog import AXES, COMPONENTS, FAMILIES, tokenizer_for, trainable_names


def test_every_v0_name_uses_bpe():
    for family in FAMILIES:
        if family.name == "v0" or family.name.startswith("v0-"):
            assert family.tokenizer == "amx_bpe", family.name


def test_non_v0_trainable_uses_unicode():
    for name in trainable_names():
        if name == "v0" or name.startswith("v0-"):
            continue
        assert tokenizer_for(name) == "unicode"


def test_smoke_names_cover_registry_and_layer_variants():
    names = set(trainable_names())
    required = {
        "v0",
        "v1",
        "v2",
        "hybrid",
        "v0-coconut",
        "v0-fprm",
        "v0-looped-sandwich",
        "v0-rlt",
        "lotus",
        "codi",
        "simcot",
        "composition",
        "v0-allswa",
        "v0-d192",
    }
    assert required <= names


def test_axes_keep_old_grid_values():
    assert 256 in AXES["d_model"]
    assert 512 in AXES["d_model"]
    assert 256 in AXES["window"]
    assert 0.0001 in AXES["lr"]
    assert 0.001 in AXES["lr"]
    assert (1, 2) == AXES["encoder_layers"]


def test_component_list_is_unique():
    assert len(COMPONENTS) == len(set(COMPONENTS))
    assert "loop_block" in COMPONENTS
    assert "banded_swa" in COMPONENTS


def test_every_component_name_is_in_a_bench_suite():
    from pathlib import Path

    root = Path(__file__).resolve().parents[1] / "bench"
    blob = "\n".join(path.read_text() for path in root.rglob("*.py"))
    missing = [name for name in COMPONENTS if name not in blob]
    assert missing == []
