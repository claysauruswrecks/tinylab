"""Tests for the inference harness (tinylab.infer).

Covers: tokenizer loading, prompt building, generation padding logic,
SWA window extraction, and real-model smoke tests.
"""

from __future__ import annotations

import sys
from pathlib import Path
from unittest.mock import MagicMock

import pytest
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tinylab.infer import (
    _get_swa_window,
    _pad_sequence,
    build_prompt,
    decode_generation,
    load_tokenizer,
)


class TestLoadTokenizer:
    def test_amx_bpe(self) -> None:
        tok, ttype = load_tokenizer("amx_bpe")
        assert tok is not None
        assert ttype == "amx_bpe"

    def test_unicode(self) -> None:
        tok, ttype = load_tokenizer("unicode")
        assert tok is None
        assert ttype == "unicode"

    def test_unknown(self) -> None:
        with pytest.raises(ValueError, match="Unknown tokenizer type"):
            load_tokenizer("bogus")


class TestBuildPrompt:
    def test_amx_bpe_prompt(self) -> None:
        tok, _ = load_tokenizer("amx_bpe")
        prompt = build_prompt("hello", "amx_bpe", tok)
        assert prompt.ndim == 2
        assert prompt.shape[0] == 1
        assert prompt.shape[1] > 0

    def test_unicode_prompt(self) -> None:
        prompt = build_prompt("hello", "unicode", None)
        assert prompt.ndim == 2
        assert prompt.shape[0] == 1
        assert prompt.shape[1] > 0


class TestDecodeGeneration:
    def test_amx_bpe_decode(self) -> None:
        tok, _ = load_tokenizer("amx_bpe")
        ids = torch.tensor([[1, 2, 3, 4, 5]])
        text = decode_generation(ids, tok, "amx_bpe", 2)
        assert isinstance(text, str)

    def test_unicode_decode(self) -> None:
        ids = torch.tensor([[11, 12, 13]])
        text = decode_generation(ids, None, "unicode", 0)
        assert isinstance(text, str)


class TestPadSequence:
    def test_no_swa_no_chunk(self) -> None:
        seq = torch.tensor([[1, 2, 3, 4, 5]])
        padded = _pad_sequence(seq, swa_window=None)
        T = padded.shape[1]
        C = min(64, max(1, T // 2))
        assert T % C == 0

    def test_swa_window_64(self) -> None:
        seq = torch.tensor([[1, 2, 3]])
        padded = _pad_sequence(seq, swa_window=64)
        T = padded.shape[1]
        C = min(64, max(1, T // 2))
        assert T % C == 0
        assert T % 64 == 0

    def test_swa_window_256(self) -> None:
        seq = torch.tensor([[1, 2, 3, 4, 5]])
        padded = _pad_sequence(seq, swa_window=256)
        T = padded.shape[1]
        C = min(64, max(1, T // 2))
        assert T % C == 0
        assert T % 256 == 0

    def test_long_sequence_no_pad_needed(self) -> None:
        seq = torch.tensor([[1] * 64])
        padded = _pad_sequence(seq, swa_window=64)
        assert padded.shape[1] == 64

    def test_very_short_sequence(self) -> None:
        seq = torch.tensor([[1]])
        padded = _pad_sequence(seq, swa_window=None)
        T = padded.shape[1]
        C = min(64, max(1, T // 2))
        assert T % C == 0

    def test_pad_preserves_dtype_device(self) -> None:
        seq = torch.tensor([[1, 2, 3]])
        padded = _pad_sequence(seq, swa_window=64)
        assert padded.dtype == seq.dtype
        assert padded.device == seq.device


class TestGetSwaWindow:
    def test_no_config(self) -> None:
        model = MagicMock()
        model.c = None
        assert _get_swa_window(model) is None

    def test_no_layer_types(self) -> None:
        model = MagicMock()
        model.c = MagicMock()
        model.c.layer_types = None
        model.c.window = None
        model.c.chunk_size = None
        assert _get_swa_window(model) is None

    def test_swa_layer_type(self) -> None:
        model = MagicMock()
        model.c = MagicMock()
        model.c.layer_types = ["swa", "swa"]
        model.c.window = 128
        assert _get_swa_window(model) == 128

    def test_no_swa_layer_type(self) -> None:
        model = MagicMock()
        model.c = MagicMock()
        model.c.layer_types = ["linear", "linear"]
        model.c.window = 128
        assert _get_swa_window(model) == 128

    def test_chunk_size_fallback(self) -> None:
        model = MagicMock()
        model.c = MagicMock()
        model.c.layer_types = None
        model.c.window = None
        model.c.chunk_size = 64
        assert _get_swa_window(model) == 64


class TestRealModelGeneration:
    """Test generate with a real M2R model (no checkpoint)."""

    def test_v0_model_generate(self) -> None:
        from tinylab.config import Config, ModelConfig, DataConfig
        from tinylab.train import build_model
        from tinylab.infer import generate

        model_cfg = ModelConfig(d_model=64, n_layers=1, readout="tied")
        data_cfg = DataConfig(sequence_length=128)
        config = Config(model=model_cfg, data=data_cfg)

        model = build_model(config, "v0")
        tok, _ = load_tokenizer("amx_bpe")

        prompt = torch.tensor([[1, 2, 3]])
        generated, tok_s = generate(
            model,
            prompt,
            tok,
            "amx_bpe",
            max_new_tokens=5,
            temperature=0.0,
            eos_token_id=-1,
        )

        assert generated.shape[1] >= prompt.shape[1]
        assert generated.shape[1] <= prompt.shape[1] + 5
        assert tok_s > 0

    def test_simcot_model_generate(self) -> None:
        from tinylab.config import Config, ModelConfig, DataConfig
        from tinylab.train import build_model
        from tinylab.infer import generate

        model_cfg = ModelConfig(d_model=64, n_layers=1, readout="tied")
        data_cfg = DataConfig(sequence_length=128)
        config = Config(model=model_cfg, data=data_cfg)

        model = build_model(config, "simcot")
        tok, _ = load_tokenizer("amx_bpe")

        prompt = torch.tensor([[1, 2, 3]])
        generated, tok_s = generate(
            model,
            prompt,
            tok,
            "amx_bpe",
            max_new_tokens=5,
            temperature=0.0,
            eos_token_id=-1,
        )

        assert generated.shape[1] >= prompt.shape[1]
        assert generated.shape[1] <= prompt.shape[1] + 5
        assert tok_s > 0

    def test_v1_model_generate(self) -> None:
        from tinylab.config import Config, ModelConfig, DataConfig
        from tinylab.train import build_model
        from tinylab.infer import generate

        model_cfg = ModelConfig(d_model=64, n_layers=1, readout="tied")
        data_cfg = DataConfig(sequence_length=128)
        config = Config(model=model_cfg, data=data_cfg)

        model = build_model(config, "v1")
        tok, _ = load_tokenizer("amx_bpe")

        prompt = torch.tensor([[1, 2, 3]])
        generated, tok_s = generate(
            model,
            prompt,
            tok,
            "amx_bpe",
            max_new_tokens=5,
            temperature=0.0,
            eos_token_id=-1,
        )

        assert generated.shape[1] >= prompt.shape[1]
        assert generated.shape[1] <= prompt.shape[1] + 5
        assert tok_s > 0
