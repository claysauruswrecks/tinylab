"""Data loading and preparation for M2R training."""

from m2r.data.byte_tokenizer import ByteTokenizer
from m2r.data.closed_vocab import (
    ClosedVocabBuilder,
    ClosedVocabConfig,
    ClosedVocabTokenizer,
    build_closed_vocab,
)
from m2r.data.dataset import (
    TokenizedDataset,
    create_dataset,
    create_dataloader,
    create_torch_dataloader,
    ensure_tokenizer,
)
from m2r.data.special_tokens import SPECIAL_TOKENS, TOKEN_IDS, TOKEN_ID_MAP, register_special_tokens
from m2r.data.tokenizer import UnicodeTokenizer

__all__ = [
    "ByteTokenizer",
    "ClosedVocabBuilder",
    "ClosedVocabConfig",
    "ClosedVocabTokenizer",
    "SPECIAL_TOKENS",
    "TOKEN_IDS",
    "TOKEN_ID_MAP",
    "UnicodeTokenizer",
    "build_closed_vocab",
    "create_dataset",
    "create_dataloader",
    "create_torch_dataloader",
    "ensure_tokenizer",
    "register_special_tokens",
    "TokenizedDataset",
]
