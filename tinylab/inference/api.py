"""Inference API — thin re-exports.

The actual API server lives in `tinylab/api_server.py`.
This module re-exports common helpers for backwards compatibility.
"""

from .common import (
    build_prompt,
    decode_generation,
    get_swa_window,
    ids_to_text_amx,
    ids_to_text_unicode,
    load_tokenizer,
    pad_sequence,
    sample_top_p,
)

__all__ = [
    "build_prompt",
    "decode_generation",
    "get_swa_window",
    "ids_to_text_amx",
    "ids_to_text_unicode",
    "load_tokenizer",
    "pad_sequence",
    "sample_top_p",
]
