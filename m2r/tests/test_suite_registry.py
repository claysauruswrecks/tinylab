"""The suite runner must read the catalog. It must not keep a second list."""
from __future__ import annotations

from pathlib import Path

from m2r.catalog import (
    ANALYSIS_TOKENIZERS,
    ARCH_BUILDERS,
    BENCH_TRAIN_ROWS,
    FAMILIES,
    SUITES,
    cli_suites,
    family_by_name,
    runner_suites,
)


SUITE_DIR = Path(__file__).resolve().parents[1] / "bench" / "suites"


def test_every_suite_module_exists():
    for spec in SUITES:
        path = SUITE_DIR / f"{spec.module}.py"
        assert path.is_file(), spec.module
        assert spec.kind in {"runner", "cli"}


def test_runner_and_cli_do_not_overlap():
    runner = {spec.module for spec in runner_suites()}
    cli = {spec.module for spec in cli_suites()}
    assert runner.isdisjoint(cli)
    assert len(runner) == 18
    assert len(cli) == 7


def test_runner_modules_export_run():
    for spec in runner_suites():
        text = (SUITE_DIR / f"{spec.module}.py").read_text()
        assert "def run(" in text, spec.module


def test_arch_builders_cover_model_classes():
    covered = {family for _key, family in ARCH_BUILDERS}
    # Layer-count names share the v0 class. The architecture suite covers the class once.
    required = {
        family.name
        for family in FAMILIES
        if not family.name.startswith("v0-allswa") and family.name != "v0-d192"
    }
    assert required <= covered
    for _key, family in ARCH_BUILDERS:
        family_by_name(family)


def test_bench_train_rows_point_at_catalog_families():
    assert "ultra" in {row["catalog_family"] for row in BENCH_TRAIN_ROWS}
    assert "best-block" in {row["catalog_family"] for row in BENCH_TRAIN_ROWS}
    for row in BENCH_TRAIN_ROWS:
        family_by_name(row["catalog_family"])


def test_analysis_tokenizers_keep_old_avenues_and_paper_bpe():
    assert "unicode" in ANALYSIS_TOKENIZERS
    assert "amx_bpe" in ANALYSIS_TOKENIZERS
    assert "byte_only" in ANALYSIS_TOKENIZERS
    assert "closed_vocab" in ANALYSIS_TOKENIZERS
