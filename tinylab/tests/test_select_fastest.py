"""Tests for bench/select_fastest.py — top-N experiment selection from grid metrics.

Covers load_metrics(), select_top(), write_yaml(), print_report(),
and CLI argument handling.
"""

import json

import pytest
import yaml

from tinylab.bench.select_fastest import (
    load_metrics,
    select_top,
    write_yaml,
    print_report,
)


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture()
def sample_entries(tmp_path):
    """Create a JSONL file with known test data and return the path."""
    entries = [
        {
            "name": "v0-bf16",
            "model": "v0",
            "status": "success",
            "throughput_tok_s": 150000,
            "loss": 2.5,
            "params": 1000000,
            "l3_mb": 4.0,
            "data_source": "local",
            "data_file": "data.parquet",
            "d_model": 256,
            "n_layers": 8,
            "lr": 0.0003,
            "seq_len": 4096,
        },
        {
            "name": "v0-bf16-fast",
            "model": "v0",
            "status": "success",
            "throughput_tok_s": 291000,
            "loss": 2.1,
            "params": 1000000,
            "l3_mb": 4.0,
            "data_source": "local",
            "data_file": "data.parquet",
            "d_model": 256,
            "n_layers": 8,
            "lr": 0.0003,
            "seq_len": 4096,
        },
        {
            "name": "v1-rlt",
            "model": "v1-rlt",
            "status": "success",
            "throughput_tok_s": 170000,
            "loss": 3.0,
            "params": 2000000,
            "l3_mb": 8.0,
            "data_source": "local",
            "data_file": "data.parquet",
            "d_model": 256,
            "n_layers": 6,
            "lr": 0.0003,
            "seq_len": 4096,
        },
        {
            "name": "v0-fprm",
            "model": "v0-fprm",
            "status": "failed",
            "throughput_tok_s": 0,
            "loss": None,
            "params": 500000,
            "l3_mb": 2.0,
            "data_source": "local",
            "data_file": "data.parquet",
            "d_model": 128,
            "n_layers": 4,
            "lr": 0.0003,
            "seq_len": 4096,
        },
        {
            "name": "v0-no-throughput",
            "model": "v0",
            "status": "success",
            "loss": 5.0,
            "params": 1000000,
            "l3_mb": 4.0,
            "data_source": "local",
            "data_file": "data.parquet",
            "d_model": 256,
            "n_layers": 8,
            "lr": 0.0003,
            "seq_len": 4096,
        },
    ]
    p = tmp_path / "grid_metrics.jsonl"
    with open(p, "w") as f:
        for entry in entries:
            f.write(json.dumps(entry) + "\n")
    return p


# ---------------------------------------------------------------------------
# load_metrics tests
# ---------------------------------------------------------------------------


def test_load_metrics_valid(sample_entries):
    entries = load_metrics(str(sample_entries))
    assert len(entries) == 5
    assert entries[0].name == "v0-bf16"
    assert entries[0].throughput_tok_s == 150000


def test_load_metrics_empty_file(tmp_path):
    p = tmp_path / "empty.jsonl"
    p.write_text("")
    entries = load_metrics(str(p))
    assert entries == []


def test_load_metrics_malformed_lines(tmp_path):
    p = tmp_path / "bad.jsonl"
    p.write_text('{"name": "good"}\nnot json\n{"name": "also_good"}\n')
    entries = load_metrics(str(p))
    assert len(entries) == 2
    assert entries[0].name == "good"
    assert entries[1].name == "also_good"


def test_load_metrics_file_not_found(tmp_path):
    with pytest.raises(SystemExit):
        load_metrics(str(tmp_path / "nonexistent.jsonl"))


# ---------------------------------------------------------------------------
# select_top tests
# ---------------------------------------------------------------------------


@pytest.fixture()
def parsed_entries(sample_entries):
    return load_metrics(str(sample_entries))


def test_select_top_filters_failures(parsed_entries):
    result = select_top(parsed_entries, 10)
    names = [e.name for e in result]
    assert "v0-fprm" not in names  # status=failed


def test_select_top_with_grid_metric_row():
    """Regression test: select_top must work with GridMetricRow objects (not just dicts)."""
    from tinylab.bench.metric_row_struct import GridMetricRow

    rows: list[GridMetricRow] = [
        GridMetricRow.from_dict({
            "name": "fast", "throughput_tok_s": 9000, "loss": 10.0,
            "model": "v0", "d_model": 128, "n_layers": 6,
            "data_source": "local", "data_file": "data.parquet",
            "status": "success",
        }),
        GridMetricRow.from_dict({
            "name": "slow", "throughput_tok_s": 3000, "loss": 10.0,
            "model": "v0", "d_model": 128, "n_layers": 1,
            "data_source": "local", "data_file": "data.parquet",
            "status": "success",
        }),
    ]
    result = select_top(rows, 2)
    assert len(result) == 2
    assert result[0].name == "fast"  # highest throughput first


def test_print_report_with_grid_metric_row(capsys):
    """Regression test: print_report must work with GridMetricRow objects.
    
    This caught the bug where line 223 called e.get("name") on GridMetricRow.
    """
    from tinylab.bench.metric_row_struct import GridMetricRow

    rows: list[GridMetricRow] = [
        GridMetricRow.from_dict({
            "name": "exp1", "throughput_tok_s": 5000, "inference_tok_s": 100,
            "loss": 10.0, "model": "v0", "d_model": 128, "n_layers": 4,
            "data_source": "local", "data_file": "data.parquet",
            "total_tokens": 100000, "status": "success",
        }),
        GridMetricRow.from_dict({
            "name": "exp2", "throughput_tok_s": 8000, "inference_tok_s": None,
            "loss": 10.0, "model": "v0", "d_model": 128, "n_layers": 6,
            "data_source": "local", "data_file": "data.parquet",
            "total_tokens": 100000, "status": "success",
        }),
        GridMetricRow.from_dict({
            "name": "exp3", "throughput_tok_s": 0, "loss": None,
            "model": "v0", "d_model": 128, "n_layers": 2,
            "data_source": "local", "data_file": "data.parquet",
            "total_tokens": 100000, "status": "failed",
        }),
    ]
    # This must NOT raise ValueError on format codes
    print_report(rows, top_n=2)
    captured = capsys.readouterr()
    assert "GRID METRICS REPORT" in captured.out
    assert "exp2" in captured.out
    assert "exp1" in captured.out


def test_select_top_sorts_by_pareto_score(parsed_entries):
    # parsed_entries is already list[GridMetricRow] from load_metrics
    from tinylab.bench.utils.score import pareto_score
    result = select_top(parsed_entries, 10)
    scores = [pareto_score(e) for e in result]
    valid_scores = [s for s in scores if s is not None]
    assert valid_scores == sorted(valid_scores, reverse=True)


def test_select_top_picks_n(parsed_entries):
    result = select_top(parsed_entries, 3)
    assert len(result) == 3


def test_select_top_no_throughput(parsed_entries):
    result = select_top(parsed_entries, 10)
    names = [e.name for e in result]
    assert "v0-no-throughput" not in names  # no throughput_tok_s


def test_select_top_all_failed():
    from tinylab.bench.metric_row_struct import GridMetricRow

    entries: list[GridMetricRow] = [
        GridMetricRow.from_dict({"name": "bad1", "status": "failed", "throughput_tok_s": 0}),
        GridMetricRow.from_dict({"name": "bad2", "status": "failed", "throughput_tok_s": 0}),
    ]
    result = select_top(entries, 10)
    assert result == []


def test_select_top_zero_n(parsed_entries):
    result = select_top(parsed_entries, 0)
    assert result == []


def test_select_top_larger_than_available(parsed_entries):
    result = select_top(parsed_entries, 100)
    # Should return all successful-with-throughput entries (3)
    assert len(result) == 3


# ---------------------------------------------------------------------------
# write_yaml tests
# ---------------------------------------------------------------------------


def test_write_yaml_structure(parsed_entries, tmp_path):
    selected = select_top(parsed_entries, 2)
    out = tmp_path / "output.yaml"
    write_yaml(selected, str(out))
    assert out.exists()
    config = yaml.safe_load(out.read_text())
    assert "wandb_project" in config
    assert "data_source" in config
    assert "data_file" in config
    assert "experiments" in config
    assert len(config["experiments"]) == 2


def test_write_yaml_preserves_params(parsed_entries, tmp_path):
    selected = select_top(parsed_entries, 1)
    out = tmp_path / "output.yaml"
    write_yaml(selected, str(out))
    config = yaml.safe_load(out.read_text())
    exp = config["experiments"][0]
    assert exp["d_model"] == 291000 or exp["d_model"] == 256  # one of them
    assert "lr" in exp
    assert "n_layers" in exp


def test_write_yaml_multiple_experiments(parsed_entries, tmp_path):
    selected = select_top(parsed_entries, 3)
    out = tmp_path / "output.yaml"
    write_yaml(selected, str(out))
    config = yaml.safe_load(out.read_text())
    assert len(config["experiments"]) == 3


def test_write_yaml_empty_input(tmp_path):
    out = tmp_path / "empty.yaml"
    write_yaml([], str(out))
    config = yaml.safe_load(out.read_text())
    assert config["experiments"] == []
    assert config["wandb_project"] == "m2r-train-fast"


# ---------------------------------------------------------------------------
# print_report tests (capture stdout)
# ---------------------------------------------------------------------------


def test_print_report_format(capsys, parsed_entries):
    print_report(parsed_entries, top_n=3)
    captured = capsys.readouterr()
    assert "GRID METRICS REPORT" in captured.out
    assert "Total experiments: 5" in captured.out
    assert "Successful: 4" in captured.out
    assert "Failed: 1" in captured.out
    assert "Median throughput:" in captured.out


def test_print_report_top_n(capsys, parsed_entries):
    print_report(parsed_entries, top_n=2)
    captured = capsys.readouterr()
    # Should show only 2 entries in the top-N list
    lines = captured.out.split("\n")
    top_section = False
    count = 0
    for line in lines:
        if "Top 2" in line and "by" in line:
            top_section = True
            continue
        if top_section:
            # Raw line: "   1. v0-bf16-fast..." → after lstrip: "1. v0-bf16-fast..."
            stripped = line.lstrip()
            if stripped.startswith("1.") or stripped.startswith("2."):
                count += 1
            elif stripped == "=" * 80:
                break
    assert count == 2
