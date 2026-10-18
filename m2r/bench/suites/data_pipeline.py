"""Suite 15: Data Pipeline (ByteTokenizer, ClosedVocabBuilder, SlidingWindowCache).

Tests ByteTokenizer encode, ClosedVocabBuilder fit/build/encode/decode,
and SlidingWindowCache append/get_last/get_all.
"""

from __future__ import annotations

import torch

from typing import Any

from m2r.bench.suites.suite_results import DataPipelineResult


name: str = "data_pipeline"
description: str = "Data pipeline: ByteTokenizer, ClosedVocabBuilder, SlidingWindowCache"


def run(config: dict[str, Any] | None = None) -> DataPipelineResult:
    """Run data pipeline benchmark and return results dict."""
    if config is None:
        config = {}

    from m2r.data.byte_tokenizer import ByteTokenizer
    from m2r.data.closed_vocab import ClosedVocabBuilder, ClosedVocabConfig
    from m2r.model.sliding_window_cache import SlidingWindowCache

    vocab_size_dp = 256
    d_model_dp = 16

    # ByteTokenizer
    bt = ByteTokenizer()
    sample_text = "Hello, world! Testing byte tokenization 123"
    bt_tokens = bt.encode(sample_text)
    assert isinstance(bt_tokens, list), "ByteTokenizer encode must return list"
    assert len(bt_tokens) > 0, "ByteTokenizer must produce tokens"

    # ClosedVocabBuilder
    cv_builder = ClosedVocabBuilder()
    cv_builder.config = ClosedVocabConfig(vocab_size=vocab_size_dp)
    corpus = [sample_text, "Another sentence for vocabulary building."]
    cv_builder.fit(corpus)
    cv_tokenizer = cv_builder.build()
    cv_tokens = cv_tokenizer.encode(sample_text)
    cv_decoded = cv_tokenizer.decode(cv_tokens)
    assert len(cv_tokens) > 0, "ClosedVocabTokenizer must produce tokens"

    # SlidingWindowCache
    cache = SlidingWindowCache(d_model=d_model_dp, window=16)
    cache.reset()
    x_2d = torch.randn(2, d_model_dp)
    cache.append(x_2d)
    last_token = cache.get_last()
    all_tokens = cache.get_all()
    assert last_token is not None, "SlidingWindowCache must return last token"

    return DataPipelineResult(
        byte_tokenizer_tokens=len(bt_tokens),
        closed_vocab_size=cv_tokenizer.vocab_size,
        closed_vocab_tokens=len(cv_tokens),
        cache_last_dim=list(last_token.shape) if last_token is not None else None,
        cache_all_dim=list(all_tokens.shape) if all_tokens is not None else None,
        status="pass",
    )
