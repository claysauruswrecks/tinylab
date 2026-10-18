"""Tests for m2r.bench.certification_bench.CertificationBenchmark."""

from m2r.bench.runners.certification_bench import (
    load_corpus,
    run_certification_benchmark,
)
from m2r.catalog import ANALYSIS_TOKENIZERS


class TestCertificationBench:
    """Tests for the 20m-token certification benchmark harness."""

    def test_load_corpus_from_file(self) -> None:
        """load_corpus returns list of strings from JSONL."""
        import tempfile
        from pathlib import Path

        with tempfile.NamedTemporaryFile(mode="w", suffix=".jsonl", delete=False) as f:
            f.write('{"text": "hello world"}\n')
            f.write('{"text": "test data"}\n')
            f.flush()
            texts = load_corpus(f.name)
            assert len(texts) == 2
            assert texts[0] == "hello world"
            Path(f.name).unlink()

    def test_load_corpus_missing_file(self) -> None:
        """load_corpus returns fallback text when file not found."""
        texts = load_corpus("/nonexistent/path/to/file.jsonl")
        assert len(texts) > 0
        assert isinstance(texts[0], str)

    def test_load_corpus_empty_file(self) -> None:
        """load_corpus returns fallback text when file is empty."""
        import tempfile
        from pathlib import Path

        with tempfile.NamedTemporaryFile(mode="w", suffix=".jsonl", delete=False) as f:
            f.write("")
            f.flush()
            texts = load_corpus(f.name)
            assert len(texts) > 0  # Falls back to default text
            Path(f.name).unlink()

    def test_run_benchmark_returns_results(self) -> None:
        """run_certification_benchmark returns dict with tokenizer results."""
        results = run_certification_benchmark(
            data_file="",
            tokenizer_types=["unicode"],
            total_tokens=64,  # 64 / (4*64) = 1 step max
            d_model=32,
            n_layers=1,
            seq_len=64,
            vocab_size=256,
            lr=1e-2,
        )
        assert "unicode" in results
        assert results["unicode"]["status"] == "complete"
        # New fields: training_tps, avg_loss, min_loss, max_loss
        res = results["unicode"]
        assert res["training_tps"] > 0, "training_tps must be positive"
        assert res["avg_loss"] is not None, "avg_loss must be recorded"
        assert res["min_loss"] is not None, "min_loss must be recorded"
        assert res["max_loss"] is not None, "max_loss must be recorded"
        assert res["total_time_s"] > 0, "total_time_s must be positive"

    def test_multiple_tokenizer_types(self) -> None:
        """Benchmark runs with multiple tokenizer types."""
        results = run_certification_benchmark(
            data_file="",
            tokenizer_types=["unicode", "byte_only"],
            total_tokens=64,
            d_model=32,
            n_layers=1,
            seq_len=64,
            vocab_size=256,
            lr=1e-2,
        )
        assert "unicode" in results
        assert "byte_only" in results

    def test_benchmark_default_tokenizers(self) -> None:
        """Default tokenizer types come from the catalog analysis set."""
        results = run_certification_benchmark(
            data_file="",
            total_tokens=32,  # Minimal
            d_model=32,
            n_layers=1,
            seq_len=64,
            vocab_size=256,
        )
        # All three should be in results
        for tok_type in ANALYSIS_TOKENIZERS:
            assert tok_type in results, f"Missing tokenizer type: {tok_type}"

    def test_csv_output_created(self) -> None:
        """certification_bench writes CSV when csv_path is provided."""
        import tempfile
        import csv as csvmod
        from pathlib import Path

        tmp = tempfile.NamedTemporaryFile(suffix=".csv", delete=False)
        tmp.close()
        try:
            run_certification_benchmark(
                data_file="",
                tokenizer_types=["unicode"],
                total_tokens=32,
                d_model=32,
                n_layers=1,
                seq_len=64,
                vocab_size=256,
                csv_path=tmp.name,
            )
            assert Path(tmp.name).exists()
            with open(tmp.name) as f:
                reader = csvmod.DictReader(f)
                rows = list(reader)
            assert len(rows) >= 1
            # Check new columns exist
            row = rows[0]
            assert "training_tps" in row
            assert "avg_loss" in row
            assert "min_loss" in row
            assert "max_loss" in row
            assert float(row["training_tps"]) > 0
        finally:
            Path(tmp.name).unlink(missing_ok=True)
