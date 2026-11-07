"""Data loading and preparation for tinylab training."""

from __future__ import annotations

from .byte_tokenizer import ByteTokenizer
from .special_tokens import (
    PUA_TO_NAME,
    SPECIAL_TOKEN_NAMES,
    SPECIAL_TOKEN_PUA,
    name_to_pua,
    name_to_str,
    pua_to_str,
)
from .tokenizer import UnicodeTokenizer, _sanitize

__all__ = [
    "ByteTokenizer",
    "PUA_TO_NAME",
    "SPECIAL_TOKEN_NAMES",
    "SPECIAL_TOKEN_PUA",
    "UnicodeTokenizer",
    "_sanitize",
    "name_to_pua",
    "name_to_str",
    "pua_to_str",
]

# Optional: dataset and closed_vocab require external data files.
# Import them when available, skip silently otherwise.
try:
    from .closed_vocab import (
        ClosedVocabBuilder,
        ClosedVocabConfig,
        ClosedVocabTokenizer,
        build_closed_vocab,
    )

    __all__.extend([
        "ClosedVocabBuilder",
        "ClosedVocabConfig",
        "ClosedVocabTokenizer",
        "build_closed_vocab",
    ])
except ImportError:
    pass

try:
    from .dataset import (
        TokenizedDataset,
        create_dataset,
        create_dataloader,
        create_torch_dataloader,
        ensure_tokenizer,
    )

    __all__.extend([
        "TokenizedDataset",
        "create_dataset",
        "create_dataloader",
        "create_torch_dataloader",
        "ensure_tokenizer",
    ])
except ImportError:
    pass
