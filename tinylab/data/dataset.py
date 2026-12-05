from __future__ import annotations

"""Streaming dataset loader for M2R training.

Downloads the Nemotron-Nano-9B tokenizer and streams the
LittleCurriculum dataset (~88B tokens, ODC-BY 1.0) as tokenized
sequences of configurable length.

Usage::

from m2r.data.dataset import create_dataset, create_dataloader

ds = create_dataset()                 # streaming dataset
dl = create_dataloader(ds)             # yields {"input_ids", "labels"}

for batch in dl:
    loss = model(batch["input_ids"], batch["labels"])
    ...

All defaults come from m2r.config.DataConfig / TrainConfig.
"""

# Inline thinking tags — matches NVIDIA Model-Optimizer format
# ---------------------------------------------------------------------------
# The inline mode wraps reasoning_content between these tags and prepends
# to content.  These are the exact tags used by NVIDIA's
# prepare_messages_for_chat_template for reasoning_content="inline".
INLINE_THINKING_OPEN = "<thinking>"
INLINE_THINKING_CLOSE = "</thinking>"




import warnings
from collections.abc import Iterator
from pathlib import Path
from typing import Any, Dict, Optional

import torch
from torch.utils.data import DataLoader
from .special_tokens import name_to_str

# ---------------------------------------------------------------------------
# Tokenizer helpers
# ---------------------------------------------------------------------------

_TOKENIZER_CACHE: dict[str, Any] = {}  # singleton cache by path string


def ensure_tokenizer(
    tokenizer_name: str = "nvidia/NVIDIA-Nemotron-Nano-9B-v2",
    cache_dir: Optional[Path] = None,
) -> Any:
    """Download (if needed) and return a HuggingFace ``AutoTokenizer``.

    Args:
        tokenizer_name: HF repo ID for the tokenizer (e.g. ``nvidia/NVIDIA-Nemotron-Nano-9B-v2``).
        cache_dir: Local directory for cached tokenizer files.  Defaults to
                   ``m2r/data/tokenizer/<repo-slug>``.

    Returns:
        A ``transformers.PreTrainedTokenizerFast`` instance.

    Note:
        The result is cached globally so subsequent calls with the same
        *tokenizer_name* return the same object without re-downloading.
    """
    cache_key = f"{tokenizer_name}:{str(cache_dir) if cache_dir else ''}"

    if cache_key in _TOKENIZER_CACHE:
        return _TOKENIZER_CACHE[cache_key]

    from transformers import AutoTokenizer

    if cache_dir is None:
        cache_dir = Path(__file__).parent / "tokenizer"
    cache_dir = Path(cache_dir)
    cache_dir.mkdir(parents=True, exist_ok=True)

    # Normalise repo ID to a filesystem-safe directory name.
    repo_dir = cache_dir / tokenizer_name.replace("/", "--")

    if (repo_dir / "tokenizer.json").exists():
        # Already cached — load directly to avoid redundant HF calls.
        tokenizer = AutoTokenizer.from_pretrained(str(repo_dir))
    else:
        tokenizer = AutoTokenizer.from_pretrained(
            tokenizer_name,
            cache_dir=str(cache_dir),
        )
        # Also save a standalone copy so that subsequent loads hit the
        # local directory check above.
        tokenizer.save_pretrained(str(repo_dir))

    _TOKENIZER_CACHE[cache_key] = tokenizer
    return tokenizer


# ---------------------------------------------------------------------------
# Streaming dataset
# ---------------------------------------------------------------------------


class TokenizedDataset:
    """Stream tokenized sequences from the LittleCurriculum dataset.

    This class does **not** materialise the full dataset in memory.
    Instead it pulls text rows from the HF ``datasets`` streaming API,
    tokenises them, and yields fixed-length sequences of tokens.

    Parameters:
        tokenizer_name: HF repo ID for the BPE tokenizer (unused when
            ``tokenizer_type="unicode"``).
        cache_dir: Directory for cached tokenizer and data files.
        seq_length: Output sequence length in tokens (default 16384).
        pad_token_id: Token ID used for padding the final partial batch.
        vocab_size: Vocabulary size for the Unicode tokenizer.  When using
            BPE this is clamped during token-ID normalization.
        tokenizer_type: Which tokenizer to use.  ``"bpe"`` (default) uses a
            HuggingFace ``AutoTokenizer``; ``"unicode"`` uses the built-in
            :class:`~m2r.data.tokenizer.UnicodeTokenizer`.

    Yields:
        ``torch.Tensor`` of shape ``[seq_length]`` containing token IDs.

    Example::

        ds = TokenizedDataset()                      # Unicode (default)
        ds = TokenizedDataset(tokenizer_type="amx_bpe")  # BPE for V0 models

    """

    def __init__(
        self,
        tokenizer_name: str = "nvidia/NVIDIA-Nemotron-Nano-9B-v2",
        cache_dir: Optional[Path] = None,
        seq_length: int = 16384,
        pad_token_id: int = 0,
        vocab_size: int = 16384,
        tokenizer_type: str = "unicode",
        dataset_name: str = "nvidia/Nemotron-Pretraining-Specialized-v1.1",
        dataset_config: Optional[str] = "Nemotron-Pretraining-Formal-Logic",
        data_source: str = "huggingface",
        data_file: str = "",
        seed: int = 0,
        num_samples: int = 8192,
        window: int = 512,
    ) -> None:
        self.tokenizer_name = tokenizer_name
        self.seq_length = seq_length
        self.pad_token_id = pad_token_id
        self.model_vocab_size = vocab_size  # model vocabulary size (may differ from tokenizer)

        self.cache_dir = Path(cache_dir or Path(__file__).parent / "data")
        self.cache_dir.mkdir(parents=True, exist_ok=True)

        # Internal token buffer shared across calls.
        self._buffer: list[int] = []

        # Worker offset for multiprocessing sharding.
        self._worker_offset = 0

        # Dataset configuration.
        self.dataset_name = dataset_name
        self.dataset_config = dataset_config
        self.data_source = data_source
        self.data_file = data_file

        # Arithmetic data source parameters.
        self.seed = seed
        self.num_samples = num_samples
        self.window = window

        # Resolve tokenizer based on type.
        if tokenizer_type == "amx_bpe":
            self.tokenizer = self._load_amx_tokenizer()
        elif tokenizer_type == "bpe":
            self.tokenizer = ensure_tokenizer(tokenizer_name, self.cache_dir / ".." / "tokenizer")
        elif tokenizer_type == "unicode":
            from .tokenizer import UnicodeTokenizer

            self.tokenizer = UnicodeTokenizer(vocab_size=vocab_size)
        elif tokenizer_type == "byte_only":
            from .byte_tokenizer import ByteTokenizer

            self.tokenizer = ByteTokenizer(vocab_size=vocab_size)
        elif tokenizer_type == "closed_vocab":
            from .closed_vocab import build_closed_vocab

            # Build with empty texts; byte-fallback range covers all inputs.
            # For production closed-vocab training, pass texts to
            # build_closed_vocab() so the vocabulary is data-driven.
            self.tokenizer = build_closed_vocab([], vocab_size=vocab_size, min_freq=1)
        else:
            raise ValueError(
                f"Unknown tokenizer_type: {tokenizer_type!r}. "
                "Use 'amx_bpe', 'bpe', 'unicode', 'byte_only', or 'closed_vocab'."
            )

        self._tokenizer_type = tokenizer_type

        # Discover text column (triggers one-row fetch from HF).
        self.text_column = self._find_text_column()

        # Lazy-loaded streaming dataset.
        self._dataset = None  # type: Optional[Any]

    # -- pickling support (spawn-safe multiprocessing) ------------------------

    def __getstate__(self) -> dict:
        """Serialize constructor args for spawn-safe pickling."""
        state = self.__dict__.copy()
        # Remove unpicklable attributes (tokenizers, datasets).
        state["tokenizer"] = None
        state["_dataset"] = None
        return state

    def __setstate__(self, state: dict) -> None:
        """Restore state and reconstruct unpicklable attributes."""
        self.__dict__.update(state)
        # Reconstruct tokenizer from constructor args.
        if self.tokenizer is None:
            if self._tokenizer_type == "amx_bpe":
                self.tokenizer = self._load_amx_tokenizer()
            elif self._tokenizer_type == "bpe":
                self.tokenizer = ensure_tokenizer(
                    self.tokenizer_name, self.cache_dir / ".." / "tokenizer"
                )
            elif self._tokenizer_type == "unicode":
                from .tokenizer import UnicodeTokenizer
                self.tokenizer = UnicodeTokenizer(vocab_size=self.model_vocab_size)
            elif self._tokenizer_type == "byte_only":
                from .byte_tokenizer import ByteTokenizer
                self.tokenizer = ByteTokenizer(vocab_size=self.model_vocab_size)
            elif self._tokenizer_type == "closed_vocab":
                from .closed_vocab import build_closed_vocab
                self.tokenizer = build_closed_vocab(
                    [], vocab_size=self.model_vocab_size, min_freq=1
                )
            else:
                raise ValueError(f"Unknown tokenizer_type: {self._tokenizer_type!r}")
        # _dataset is lazy-loaded and will be reconstructed on access.

    def _load_amx_tokenizer(self) -> Any:
        """Load the AMX vendor's ByteLevel BPE tokenizer.

        This is the exact tokenizer used in gdiamos/amx-reasoning-v1-instruct.
        16,384 vocab, ByteLevel pre-tokenizer, BPE merges.

        Returns a wrapper object that matches our Tokenizer interface:
        - __call__(texts) -> {"input_ids": [[int, ...], ...]}
        - vocab_size property
        """
        amx_path = Path(__file__).parent / "tokenizer" / "amx-v1-16k-bpe.json"
        if not amx_path.exists():
            raise FileNotFoundError(
                f"AMX tokenizer not found at {amx_path}. Copy vendor/amx-reasoning-v1-instruct/tokenizer.json there."
            )
        from tokenizers import Tokenizer

        _tok = Tokenizer.from_file(str(amx_path))

        class _AmxBpeWrapper:
            """Thin wrapper so the vendor tokenizer looks like our UnicodeTokenizer."""

            @property
            def vocab_size(self) -> int:
                return _tok.get_vocab_size()

            def token_to_id(self, token: str) -> Optional[int]:
                """Map token string to ID."""
                try:
                    enc = _tok.encode(token)
                    if not enc.ids:
                        warnings.warn(f"AMX BPE tokenizer returned empty encoding for token: {token}")
                        return None
                    return enc.ids[0]
                except Exception:
                    warnings.warn(f"AMX BPE tokenizer failed to encode token: {token}")
                    return None

            def convert_token_to_id(self, token: str) -> Optional[int]:
                """Alias for token_to_id."""
                return self.token_to_id(token)

            def __call__(
                self,
                texts: list[str],
                truncation: bool = False,
                padding: bool = False,
                return_tensors: str | None = None,
            ) -> dict[str, list[list[int]]]:
                enc = _tok.encode_batch(texts)
                return {"input_ids": [e.ids for e in enc]}

            def __repr__(self) -> str:
                return f"AmxBpeTokenizer(vocab_size={self.vocab_size})"

        return _AmxBpeWrapper()

    # -- internal helpers -----------------------------------------------------

    def _resolve_config_key(self) -> str | None:
        """Map this dataset's params to a YAML config key.

        Uses the datasets_config module to resolve from HF dataset name
        (and optional dataset_config) to a short config key like
        'nemotron-sft-math-v4'.

        Returns:
            Config key string, or None if no mapping found.
        """
        from .datasets_config import resolve_dataset_key

        # Build the composite name for lookup
        if self.dataset_config:
            name = self.dataset_name + "/" + self.dataset_config
        else:
            name = self.dataset_name

        return resolve_dataset_key(name)

    # Explicit text column mapping per dataset — no dynamic detection.
    # Columns are static per dataset; this mapping replaces the old
    # _find_text_column heuristic that chose 'problem' over 'messages'
    # for SFT datasets (losing reasoning context).
    _TEXT_COLUMN_MAP: dict[tuple[str, Optional[str]], str] = {
        # Pretrain configs — all use 'text' column
        ("nvidia/Nemotron-Pretraining-Specialized-v1.1",
         "Nemotron-Pretraining-Formal-Logic"): "text",
        ("nvidia/Nemotron-Pretraining-Specialized-v1.1",
         "Nemotron-Pretraining-Economics"): "text",
        ("nvidia/Nemotron-Pretraining-Specialized-v1.1",
         "Nemotron-Pretraining-Multiple-Choice"): "text",
        ("nvidia/Nemotron-Pretraining-Specialized-v1.1",
         "Nemotron-Pretraining-Unconditional-Algorithmic"): "text",
        # SFT datasets — use 'messages' for full conversation trace
        ("nvidia/Nemotron-SFT-Math-v4", None): "messages",
        ("nvidia/Nemotron-SFT-Math", None): "messages",
        # Code reasoning — structured input/output format, converted to messages
        ("nvidia/OpenCodeReasoning", "split_0"): "input",
        ("nvidia/OpenCodeReasoning-v1", "split_0"): "input",
        # Pretrain — all use 'text' column
        ("nvidia/Nemotron-Pretraining-Specialized-v1.1",
         "Nemotron-Pretraining-Code-Concepts"): "text",
        # Math Proofs v2 — multi-turn messages with reasoning_content
        ("nvidia/Nemotron-Math-Proofs-v2", None): "messages",
        # RL datasets — structured problem/expected_answer (SFT conversion)
        # NOTE: proofs-v3-rl removed — no response/answer field
        ("nvidia/Nemotron-RL-math-OpenMathReasoning", None): "question",
        ("nvidia/Nemotron-RL-math-stack_overflow", None): "question",
        # Advanced calculations — parquet with prompt/ground_truth
        ("nvidia/Nemotron-RL-math-advanced_calculations", None): "prompt",
        # Human reasoning — structured problem/solution (SFT)
        ("nvidia/Nemotron-Math-HumanReasoning", None): "problem",
    }

    def _find_text_column(self) -> str:
        """Return the text column for this dataset configuration.

        Checks fast-path data sources first (arithmetic, local, mathcamps).
        Then looks up an explicit mapping for known HuggingFace datasets.
        Falls back to dynamic column discovery for unknown datasets.
        """
        # Fast-path: data sources that don't need HF datasets import
        if self.data_source == "arithmetic":
            return "text"

        if self.data_source == "local" and self.data_file:
            return "text"

        if self.data_source == "mathcamps":
            return "statement"

        # Explicit text column mapping for known HuggingFace datasets
        key = (self.dataset_name, self.dataset_config)
        if key in self._TEXT_COLUMN_MAP:
            return self._TEXT_COLUMN_MAP[key]

        # Fallback: dynamic discovery for unknown datasets
        if self._is_offline():
            # In offline mode, can't call load_dataset for unknown datasets.
            # Use a reasonable default column name.
            return "text"

        from datasets import load_dataset

        dataset = load_dataset(
            self.dataset_name,
            self.dataset_config if self.dataset_config else None,
            streaming=True,
        )

        splits = list(dataset.keys())
        if not splits:
            raise ValueError(
                f"Dataset {self.dataset_name!r} has no splits."
            )
        split_name = "train" if "train" in splits else splits[0]
        sample = next(iter(dataset[split_name]))
        cols = list(sample.keys())

        for col in ("messages", "problem", "instruction", "input",
                     "text", "content", "message", "dialogue", "summary"):
            if col in sample:
                return col

        raise ValueError(
            f"Cannot find text column. dataset={self.dataset_name!r}, "
            f"config={self.dataset_config!r}, source={self.data_source!r}. "
            f"Available columns: {cols}"
        )

    @property
    def dataset(self) -> Any:
        if self._dataset is None:
            # Fast-path: arithmetic does not need HF datasets import
            if self.data_source == "arithmetic":
                import numpy as np

                rng = np.random.default_rng(self.seed)
                records = []
                for _ in range(self.num_samples):
                    start = rng.integers(0, 256)
                    step = rng.integers(0, 256)
                    seq = [(start + step * j) % 256 for j in range(self.window)]
                    records.append({"text": " ".join(str(x) for x in seq)})
                self._dataset = {"train": records}
                return self._dataset

            from datasets import load_dataset

            if self.data_source == "mathcamps":
                self._dataset = load_dataset(
                    "mathcamps/mathcamps",
                    streaming=True,
                )
            elif self.data_source == "local" and self.data_file:
                # Load local JSONL (preferred) or parquet
                import json
                from datasets import Dataset

                if self.data_file.endswith(".jsonl"):
                    # Load JSONL line by line (memory efficient)
                    records = []
                    with open(self.data_file, "r") as f:
                        for line in f:
                            line = line.strip()
                            if line:
                                records.append(json.loads(line))
                    hf_ds = Dataset.from_list(records)
                else:
                    # Load parquet via pandas
                    import pandas as pd

                    df = pd.read_parquet(self.data_file)
                    hf_ds = Dataset.from_pandas(df)
                self._dataset = {"train": hf_ds}
            elif self._is_nemotron_dataset() and self._is_offline():
                # Load from cached parquet files in HF hub (offline mode).
                self._dataset = self._load_cached_parquet()
            else:
                self._dataset = load_dataset(
                    self.dataset_name,
                    self.dataset_config if self.dataset_config else None,
                    streaming=True,
                )
        return self._dataset

    def _is_nemotron_dataset(self) -> bool:
        """Check if this is a known Nemotron dataset that has cached parquet files."""
        hf_names = {
            "nvidia/Nemotron-Pretraining-Specialized-v1.1",
            "nvidia/Nemotron-Pretraining-Specialized",
            "nvidia/Nemotron-SFT-Math-v4",
            "nvidia/Nemotron-SFT-Math",
            "nvidia/OpenCodeReasoning",
            "nvidia/OpenCodeReasoning-v1",
            "nvidia/Nemotron-Math-Proofs-v2",
            # nemotron-math-proofs-v3-rl removed: no response/answer field
            "nvidia/Nemotron-RL-math-OpenMathReasoning",
            "nvidia/Nemotron-RL-math-stack_overflow",
            "nvidia/Nemotron-RL-math-advanced_calculations",
            "nvidia/Nemotron-Math-HumanReasoning",
        }
        return self.dataset_name in hf_names

    def _is_offline(self) -> bool:
        """Check if HF_DATASETS_OFFLINE is set."""
        import os
        return os.environ.get("HF_DATASETS_OFFLINE") == "1"

    def _load_cached_parquet(self) -> dict:
        """Load Nemotron dataset from cached parquet files in HF hub.

        Uses streaming parquet loading (memory efficient) instead of
        loading all files into memory at once via pandas.

        Handles three cache layouts:
        1. Pretrain: snapshots/<hash>/<ConfigName>/part_*.parquet
        2. SFT Math: snapshots/<hash>/data/train-*.parquet
        3. OpenCodeReasoning: snapshots/<hash>/<split>/train-*.parquet
        """
        import os
        from datasets import load_dataset

        cache_dir = os.environ.get(
            "HF_HOME", os.path.expanduser("~/.cache/huggingface")
        )
        repo_slug = "datasets--" + self.dataset_name.replace("/", "--")
        snapshots_dir = os.path.join(cache_dir, "hub", repo_slug, "snapshots")

        if not os.path.isdir(snapshots_dir):
            raise FileNotFoundError(
                f"Cached parquet files not found for {self.dataset_name!r} "
                f"(config={self.dataset_config!r}). Run with internet access "
                f"once to download, or set HF_DATASETS_OFFLINE=0."
            )

        # Find the snapshot directory (there should be only one)
        snapshot_dirs = [
            d
            for d in os.listdir(snapshots_dir)
            if os.path.isdir(os.path.join(snapshots_dir, d))
        ]
        if not snapshot_dirs:
            raise FileNotFoundError(
                f"No snapshot found in {snapshots_dir}"
            )
        snapshot_dir = os.path.join(snapshots_dir, snapshot_dirs[0])

        # Try to find parquet files in three layouts:
        # 1. snapshots/<hash>/<config_slug>/train-*.parquet or part_*.parquet
        # 2. snapshots/<hash>/data/train-*.parquet (SFT datasets with no config)
        # 3. snapshots/<hash>/ (top-level split dirs)
        parquet_files = []

        # Layout 1: config/split-named directory
        config_dir = os.path.join(snapshot_dir, self.dataset_config or "default")
        if os.path.isdir(config_dir):
            parquet_files = sorted(
                f
                for f in os.listdir(config_dir)
                if f.endswith(".parquet")
            )
            if parquet_files:
                parquet_files = [os.path.join(config_dir, f) for f in parquet_files]

        # Layout 2: data/ subdirectory (SFT datasets)
        if not parquet_files:
            data_dir = os.path.join(snapshot_dir, "data")
            if os.path.isdir(data_dir):
                parquet_files = sorted(
                    f
                    for f in os.listdir(data_dir)
                    if f.endswith(".parquet")
                )
                parquet_files = [os.path.join(data_dir, f) for f in parquet_files]

        # Layout 3: top-level parquet files (unlikely but safe fallback)
        if not parquet_files:
            parquet_files = sorted(
                f
                for f in os.listdir(snapshot_dir)
                if f.endswith(".parquet")
            )
            parquet_files = [os.path.join(snapshot_dir, f) for f in parquet_files]

        if not parquet_files:
            contents = os.listdir(snapshot_dir)
            raise FileNotFoundError(
                f"No parquet files found in snapshot. "
                f"Snapshot: {snapshot_dir}. Contents: {contents}"
            )

        # Use streaming parquet loading — memory efficient
        return {
            "train": load_dataset(
                "parquet",
                data_files=parquet_files,
                split="train",
                streaming=True,
            )
        }

    def _count_cached_parquet_rows(self) -> int:
        """Count total rows in cached parquet files for this dataset.

        Uses pyarrow parquet metadata (fast, no data loading).
        Returns 0 if parquet files are not available.
        """
        import os
        import pyarrow.parquet as pq

        cache_dir = os.environ.get(
            "HF_HOME", os.path.expanduser("~/.cache/huggingface")
        )
        repo_slug = "datasets--" + self.dataset_name.replace("/", "--")
        snapshots_dir = os.path.join(cache_dir, "hub", repo_slug, "snapshots")

        if not os.path.isdir(snapshots_dir):
            return 0

        snapshot_dirs = [
            d for d in os.listdir(snapshots_dir)
            if os.path.isdir(os.path.join(snapshots_dir, d))
        ]
        if not snapshot_dirs:
            return 0
        snapshot_dir = os.path.join(snapshots_dir, snapshot_dirs[0])

        # Try the same three layouts as _load_cached_parquet
        parquet_files = []
        config_dir = os.path.join(snapshot_dir, self.dataset_config or "default")
        if os.path.isdir(config_dir):
            parquet_files = sorted(
                os.path.join(config_dir, f)
                for f in os.listdir(config_dir) if f.endswith(".parquet")
            )
        if not parquet_files:
            data_dir = os.path.join(snapshot_dir, "data")
            if os.path.isdir(data_dir):
                parquet_files = sorted(
                    os.path.join(data_dir, f)
                    for f in os.listdir(data_dir) if f.endswith(".parquet")
                )
        if not parquet_files:
            parquet_files = sorted(
                os.path.join(snapshot_dir, f)
                for f in os.listdir(snapshot_dir) if f.endswith(".parquet")
            )
        if not parquet_files:
            return 0

        total = 0
        for pf in parquet_files:
            try:
                meta = pq.read_metadata(pf)
                total += meta.num_rows
            except Exception:
                pass
        return total

    def _count_cached_parquet_bytes(self) -> int:
        """Count total bytes in the text column of cached parquet files.

        For the unicode tokenizer, 1 byte = 1 token, so this gives
        the exact total token count for the dataset.

        Uses pyarrow streaming read (memory efficient).
        Returns 0 if parquet files are not available.
        """
        import os
        import pyarrow.parquet as pq

        cache_dir = os.environ.get(
            "HF_HOME", os.path.expanduser("~/.cache/huggingface")
        )
        repo_slug = "datasets--" + self.dataset_name.replace("/", "--")
        snapshots_dir = os.path.join(cache_dir, "hub", repo_slug, "snapshots")

        if not os.path.isdir(snapshots_dir):
            return 0

        snapshot_dirs = [
            d for d in os.listdir(snapshots_dir)
            if os.path.isdir(os.path.join(snapshots_dir, d))
        ]
        if not snapshot_dirs:
            return 0
        snapshot_dir = os.path.join(snapshots_dir, snapshot_dirs[0])

        # Try the same three layouts as _load_cached_parquet
        parquet_files = []
        config_dir = os.path.join(snapshot_dir, self.dataset_config or "default")
        if os.path.isdir(config_dir):
            parquet_files = sorted(
                os.path.join(config_dir, f)
                for f in os.listdir(config_dir) if f.endswith(".parquet")
            )
        if not parquet_files:
            data_dir = os.path.join(snapshot_dir, "data")
            if os.path.isdir(data_dir):
                parquet_files = sorted(
                    os.path.join(data_dir, f)
                    for f in os.listdir(data_dir) if f.endswith(".parquet")
                )
        if not parquet_files:
            parquet_files = sorted(
                os.path.join(snapshot_dir, f)
                for f in os.listdir(snapshot_dir) if f.endswith(".parquet")
            )
        if not parquet_files:
            return 0

        total_bytes = 0
        for pf in parquet_files:
            try:
                table = pq.read_table(pf, columns=["text"])
                # table["text"] is a ChunkedArray; iterate its chunks (Arrays)
                for chunk in table["text"].chunks:
                    for v in chunk.to_pylist():
                        if v is not None:
                            total_bytes += len(v.encode("utf-8"))
            except Exception:
                pass
        return total_bytes

    @property
    def num_rows(self) -> int:
        """Total token count for cached Nemotron datasets.

        For cached Nemotron pretrain/SFT datasets loaded from parquet,
        this counts bytes in the text column (1 byte = 1 unicode token).
        For local files, counts rows via pandas.
        For other streaming sources, returns 0.

        This is the correct value to use for epoch-based token calculations:
        total_tokens = num_epochs * num_rows.
        """
        if self._is_nemotron_dataset():
            return self._count_cached_parquet_bytes()
        if self.data_source == "local" and self.data_file:
            import pandas as pd
            try:
                df = pd.read_parquet(self.data_file)
                return len(df)
            except Exception:
                pass
        return 0

    @property
    def pad_id(self) -> int:
        """Pad token ID — tokenizer default or explicitly passed."""
        if getattr(self.tokenizer, "pad_token_id", None) is not None:
            return self.tokenizer.pad_token_id  # type: ignore[no-any-return]
        return self.pad_token_id

    @property
    def vocab_size(self) -> int:
        """Underlying tokenizer vocabulary size."""
        return getattr(self.tokenizer, "vocab_size", None) or int(getattr(self.tokenizer, "vocab_size", 51200))

    # -- iteration (the streaming engine) -------------------------------------

    def __iter__(self) -> Iterator[torch.Tensor]:
        """Yield ``[seq_length]`` token tensors in an infinite loop.

        Text is tokenised in a streaming fashion — no full dataset is
        loaded into RAM.  Tokens are buffered and sliced into fixed-length
        sequences.

        The stream loops over the dataset repeatedly (epoch-after-epoch) so
        the generator is suitable for long-running training loops.  The
        training loop should control termination (e.g. via ``total_tokens``
        or step count).

        Each epoch re-shuffles the stream with a deterministic seed
        ``(self.seed + epoch)`` so every epoch gets a different permutation
        that is still fully reproducible from the same base seed.

        Uses HuggingFace IterableDataset's built-in shuffle + set_epoch
        pattern for memory-efficient, reproducible per-epoch shuffling.
        See: https://huggingface.co/docs/datasets/stream
        """
        import random

        token_buffer: list[Any] = []
        batch_size = 1024  # large batches amortize tokenizer overhead
        epoch = 0

        # Column pruning: only load columns we actually use.
        # 'text' is sufficient for Nemotron pretrain datasets.
        # For structured datasets (problem/solution/answer or messages) we'd
        # need those columns — but for now just load text_column.
        needed_columns = [self.text_column]

        # OpenCodeReasoning needs both input and output to build messages.
        if (self.dataset_name == "nvidia/OpenCodeReasoning"
                and self.dataset_config == "split_0"):
            needed_columns = ["input", "output"]
        elif (self.dataset_name == "nvidia/OpenCodeReasoning-v1"
              and self.dataset_config == "split_0"):
            needed_columns = ["input", "output", "index", "dataset", "split"]

        # RL datasets need the answer column for SFT conversion.
        # NOTE: proofs-v3-rl removed — no response/answer field
        if self.dataset_name in (
            "nvidia/Nemotron-RL-math-OpenMathReasoning",
            "nvidia/Nemotron-RL-math-stack_overflow",
        ):
            needed_columns = ["question", "expected_answer"]
        elif self.dataset_name == "nvidia/Nemotron-RL-math-advanced_calculations":
            needed_columns = ["prompt", "ground_truth"]

        # Human reasoning needs problem + solution for SFT conversion.
        elif self.dataset_name == "nvidia/Nemotron-Math-HumanReasoning":
            needed_columns = ["problem", "solution"]

        while True:
            stream = self.dataset
            splits = list(stream.keys())
            split_name = "train" if "train" in splits else splits[0]
            split_data = stream[split_name]

            # Apply shuffle only for HF IterableDataset objects (not plain lists
            # or map-style Dataset).  HF 5.x shuffle() collapses num_shards to 1,
            # which disables multiprocessing in PyTorch DataLoader.
            _bypass_hf_worker_info = False
            if hasattr(split_data, "shuffle") and hasattr(split_data, "reshard"):
                # Ensure enough logical shards for num_workers parallelism.
                # reshard() splits Parquet by row group, creating more shards.
                split_data = split_data.reshard()
                split_data = split_data.shuffle(
                    seed=self.seed, max_buffer_input_shards=1,
                )
                # HF IterableDataset inherits from torch.utils.data.IterableDataset.
                # When inside a PyTorch worker, HF's __iter__ calls _iter_pytorch
                # which checks ex_iterable.num_shards and may stop workers if
                # num_shards < num_workers. We bypass HF's PyTorch integration
                # by hiding get_worker_info() during iteration — our outer
                # _SpawnIterable already handles correct sharding.
                orig_get_worker_info = torch.utils.data.get_worker_info
                torch.utils.data.get_worker_info = lambda: None
                _bypass_hf_worker_info = True
            elif hasattr(split_data, "shuffle"):
                # Map-style Dataset: just shuffle, no sharding bypass needed.
                split_data = split_data.shuffle(seed=self.seed)

            stream = split_data

            # Prune columns after shuffle to avoid loading unused data.
            # Only select columns that actually exist in the dataset
            # (local parquet files may have different columns than expected).
            if hasattr(stream, "select_columns"):
                available = set(stream.column_names) if hasattr(stream, "column_names") else set()
                cols_to_select = [c for c in needed_columns if c in available]
                if cols_to_select:
                    stream = stream.select_columns(cols_to_select)

            # Tell the dataset which epoch we're on.  The effective seed
            # becomes self.seed + epoch, giving each epoch a different
            # deterministic permutation.
            if hasattr(stream, "set_epoch"):
                stream.set_epoch(epoch)
            epoch += 1

            try:
                for item in stream:
                    if isinstance(item, dict) and "problem" in item and "solution" in item:
                        token_buffer.append(item)
                    elif isinstance(item, dict) and "messages" in item:
                        token_buffer.append(item)
                    elif isinstance(item, dict):
                        token_buffer.append(item[self.text_column])
                    else:
                        token_buffer.append(item)
                    if len(token_buffer) == batch_size:
                        yield from self._process_batch(token_buffer)
                        token_buffer = []

                # Process any remaining text at end of epoch.
                if token_buffer:
                    yield from self._process_batch(token_buffer)
                    token_buffer = []
            finally:
                if _bypass_hf_worker_info:
                    torch.utils.data.get_worker_info = orig_get_worker_info

    @staticmethod
    def _pua_safe_banned_tokens(vocab_size: int) -> set[int]:
        """Return token IDs that must never be predicted during training.

        For the unicode tokenizer (vocab_size <= 256) all byte values
        0-255 are valid content.  No tokens are banned.

        For BPE tokenizers (vocab_size > 256) the ban matches the
        inference-time filter so the model does not learn to predict
        tokens that would be blocked at inference.
        """
        if vocab_size <= 256:
            return set()
        # BPE path: ban everything except PUA-safe bytes.
        _PUA_SAFE_BYTES: frozenset[int] = frozenset(
            {128, 129, 130, 131, 132, 133, 134, 135, 136, 137,
             138, 139, 140, 141, 142, 176, 243}
        )
        return {i for i in range(vocab_size) if i not in _PUA_SAFE_BYTES}

    def _format_lc_row(self, problem: str, answer: str, solution: str) -> str:
        """Format a structured LC row with PUA special-token characters.

        Produces a string where each delimiter is a single PUA code point
        (U+F0000+).  UTF-8 encodes each as 4 bytes → 4 token IDs.

        Args:
            problem: The question/problem text.
            answer: The final answer.
            solution: The step-by-step reasoning/solution.

        Returns:
            Formatted string ready for tokenisation.
        """

        return (
            name_to_str("<|atom:tinylab:v0:turn:user:start|>")
            + "\n"
            + f"{problem}\n"
            + name_to_str("<|atom:tinylab:v0:turn:user:end|>")
            + "\n"
            + name_to_str("<|atom:tinylab:v0:turn:assistant:start|>")
            + "\n"
            + name_to_str("<|atom:tinylab:v0:turn:assistant:reasoning:start|>")
            + "\n"
            + f"{solution}\n"
            + name_to_str("<|atom:tinylab:v0:turn:assistant:reasoning:end|>")
            + "\n"
            + name_to_str("<|atom:tinylab:v0:turn:assistant:answer:start|>")
            + "\n"
            + f"{answer}\n"
            + name_to_str("<|atom:tinylab:v0:turn:assistant:answer:end|>")
            + "\n"
            + name_to_str("<|atom:tinylab:v0:turn:assistant:end|>")
        )

    @staticmethod
    def _parse_reasoning_trace(content: str, delimiters: list[dict[str, str]] | None = None) -> tuple[str, str]:
        """Parse embedded reasoning trace from assistant content.

        Detects reasoning delimiters and splits content into
        (reasoning_text, answer_text).  Returns (content, "") if no
        delimiter is found or no delimiters are configured.

        Delimiters are checked in priority order (first match wins).
        Each delimiter is a dict with 'start' and 'end' keys.

        Args:
            content: Raw assistant content string.
            delimiters: Ordered list of {start, end} patterns.
                        If None, uses built-in default patterns.

        Returns:
            (reasoning_text, answer_text) tuple.
        """
        if not content:
            return ("", "")

        # Use default patterns if none provided
        if delimiters is None:
            delimiters = [
                {"start": "<think>", "end": "</think>"},
                {"start": "<thinking>", "end": "</thinking>"},
                {"start": "<reasoning>", "end": "</reasoning>"},
                {"start": "[REASONING]", "end": "[/REASONING]"},
                {"start": "````thinking````", "end": "````/thinking````"},
                {"start": "<thought>", "end": "</thought>"},
            ]

        for delim in delimiters:
            start = delim.get("start", "")
            end = delim.get("end", "")

            if not start and not end:
                # Empty delimiter — DeepSeek R1 style.
                # Skipped since we now use explicit delimiters above.
                continue

            if start and end:
                parts = content.split(start)
                if len(parts) >= 2:
                    inner = parts[1].split(end)
                    if len(inner) >= 2:
                        reasoning = inner[0].strip()
                        answer = inner[1].strip()
                        if reasoning and answer:
                            return (reasoning, answer)

        # No delimiter found — content is not a reasoning trace
        return (content, "")

    def _format_messages(self, messages: list[dict], reasoning_config: dict | None = None) -> str:
        """Format a list of chat messages with PUA special-token characters.

        Uses NVIDIA Model-Optimizer's ``prepare_messages_for_chat_template``
        for reasoning_content handling (native / inline / strip) and
        tool_call argument normalization.  Then wraps everything in our
        PUA special-token structure for loss masking during training.

        The reasoning_mode from the YAML config controls how
        reasoning_content is handled:

        - native (default): pass reasoning_content through unchanged
        - inline: wrap in thinking tags and prepend to content
        - strip: discard reasoning_content entirely
        - parse: if reasoning_content is missing, parse embedded delimiters

        Tool calls on assistant messages are extracted and wrapped in
        ``<|atom:tinylab:v0:tool_call:start|>`` / ``:end|>`` markers.

        Args:
            messages: List of dicts with 'role', 'content', and optional
                      'reasoning_content', 'tool_calls', 'name', 'tool_call_id'.
            reasoning_config: Optional dict with keys: reasoning_mode,
                              delimiters.  If reasoning_mode is "parse" and
                              reasoning_content is missing, content is parsed
                              for embedded reasoning delimiters.

        Returns:
            Formatted string ready for tokenisation.
        """
        import json


        parts: list[str] = []
        reasoning_mode = "native"
        delimiters = None
        if reasoning_config:
            reasoning_mode = reasoning_config.get("reasoning_mode", "native")
            delimiters = reasoning_config.get("delimiters")

        for msg in messages:
            role = msg.get("role", "")
            content = msg.get("content", "")

            if role == "user":
                parts.append(name_to_str("<|atom:tinylab:v0:turn:user:start|>"))
                parts.append("\n")
                parts.append(content)
                parts.append("\n")
                parts.append(name_to_str("<|atom:tinylab:v0:turn:user:end|>"))
                parts.append("\n")

            elif role == "assistant":
                parts.append(name_to_str("<|atom:tinylab:v0:turn:assistant:start|>"))
                parts.append("\n")

                # --- reasoning handling via NVIDIA Model-Optimizer ---
                reasoning_content = msg.get("reasoning_content")
                reasoning_text = ""
                answer_text = content

                if reasoning_mode == "parse":
                    # Parse mode: try reasoning_content first, fall back to delimiters
                    if reasoning_content:
                        reasoning_text = reasoning_content
                    elif delimiters:
                        parsed_r, parsed_a = self._parse_reasoning_trace(content, delimiters)
                        if parsed_r and parsed_a:
                            reasoning_text = parsed_r
                            answer_text = parsed_a
                        else:
                            reasoning_text = content
                    else:
                        reasoning_text = content

                else:
                    # Use NVIDIA Model-Optimizer for strip/inline/native
                    try:
                        from modelopt.torch.utils import prepare_messages_for_chat_template

                        if reasoning_content is not None:
                            prepared = prepare_messages_for_chat_template(
                                [msg],
                                reasoning_content=reasoning_mode,
                                normalize_tool_calls=True,
                            )
                            processed_msg = prepared[0]
                            if reasoning_mode == "inline":
                                # inline mode: content has "THINK_OPEN\nreasoning\nTHINK_CLOSE\nanswer"
                                processed_content = processed_msg.get("content", "")
                                # Split on the inline closing tag to get reasoning and answer
                                close_with_newline = INLINE_THINKING_CLOSE + "\n"
                                idx = processed_content.find(close_with_newline)
                                if idx >= 0:
                                    reasoning_text = processed_content[len(INLINE_THINKING_OPEN + "\n"):idx]
                                    answer_text = processed_content[idx + len(close_with_newline):]
                                else:
                                    # Fallback: no close tag found, treat entire content as answer
                                    reasoning_text = ""
                                    answer_text = processed_content
                            elif reasoning_mode == "native":
                                reasoning_text = processed_msg.get("reasoning_content", "")
                                answer_text = processed_msg.get("content", "")
                            else:  # strip
                                # strip mode: discard reasoning_content, use only content
                                reasoning_text = ""
                                answer_text = content
                        else:
                            # reasoning_content is None/null — apply reasoning_mode directly
                            if reasoning_mode == "strip":
                                # Strip mode with no reasoning_content field:
                                # Try to parse embedded delimiters (OpenCodeReasoning uses ASCII backtick-think-end-backtick delimiters).
                                # If delimiters found, use parsed answer; otherwise
                                # treat the entire content as the answer.
                                if delimiters:
                                    parsed_r, parsed_a = self._parse_reasoning_trace(content, delimiters)
                                    if parsed_r and parsed_a:
                                        reasoning_text = ""  # strip: discard reasoning
                                        answer_text = parsed_a
                                    else:
                                        reasoning_text = ""
                                        answer_text = content
                                else:
                                    reasoning_text = ""
                                    answer_text = content
                            elif reasoning_mode == "inline":
                                # Nothing to inline; treat content as answer
                                reasoning_text = ""
                                answer_text = content
                            elif reasoning_mode == "native":
                                # Native with no reasoning_content: just content as answer
                                reasoning_text = ""
                                answer_text = content
                            else:  # parse — shouldn't reach here, but be safe
                                reasoning_text = content
                                answer_text = ""
                    except Exception:
                        # Fallback to our own logic if modelopt import fails
                        if reasoning_mode == "inline" and reasoning_content:
                            reasoning_text = (
                                INLINE_THINKING_OPEN
                                + "\n"
                                + reasoning_content
                                + "\n"
                                + INLINE_THINKING_CLOSE
                                + "\n"
                                + content
                            )
                        elif reasoning_mode == "strip":
                            # Strip: discard reasoning_content entirely
                            reasoning_text = ""
                            answer_text = content
                        else:
                            reasoning_text = reasoning_content or content

                # Write reasoning block
                parts.append(name_to_str("<|atom:tinylab:v0:turn:assistant:reasoning:start|>"))
                parts.append("\n")
                parts.append(reasoning_text)
                parts.append("\n")
                parts.append(name_to_str("<|atom:tinylab:v0:turn:assistant:reasoning:end|>"))
                parts.append("\n")

                # --- tool calls ---
                tool_calls = msg.get("tool_calls")
                if tool_calls and isinstance(tool_calls, list):
                    parts.append(name_to_str("<|atom:tinylab:v0:tool_call:start|>"))
                    parts.append("\n")
                    for tc in tool_calls:
                        if isinstance(tc, dict):
                            tc_id = tc.get("id", "")
                            func = tc.get("function", {})
                            if isinstance(func, dict):
                                fn_name = func.get("name", "")
                                fn_args = func.get("arguments", "")
                                # Normalize: json-string args -> dict
                                if isinstance(fn_args, str):
                                    try:
                                        fn_args = json.loads(fn_args)
                                    except (json.JSONDecodeError, TypeError):
                                        pass
                                parts.append(f"function: {fn_name}")
                                parts.append("\narguments: ")
                                parts.append(json.dumps(fn_args, ensure_ascii=False))
                                parts.append("\n")
                            if tc_id:
                                parts.append(f"tool_call_id: {tc_id}")
                                parts.append("\n")
                    parts.append(name_to_str("<|atom:tinylab:v0:tool_call:end|>"))
                    parts.append("\n")

                # Write answer block
                parts.append(name_to_str("<|atom:tinylab:v0:turn:assistant:answer:start|>"))
                parts.append("\n")
                parts.append(answer_text)
                parts.append("\n")
                parts.append(name_to_str("<|atom:tinylab:v0:turn:assistant:answer:end|>"))
                parts.append("\n")

                parts.append(name_to_str("<|atom:tinylab:v0:turn:assistant:end|>"))
                parts.append("\n")

            elif role == "tool":
                # Tool response — wrap in PUA tool_result markers
                tool_call_id = msg.get("tool_call_id", "")
                tool_content = msg.get("content", "")
                parts.append(name_to_str("<|atom:tinylab:v0:tool_result:start|>"))
                parts.append("\n")
                if tool_call_id:
                    parts.append(f"tool_call_id: {tool_call_id}\n")
                parts.append(tool_content)
                parts.append("\n")
                parts.append(name_to_str("<|atom:tinylab:v0:tool_result:end|>"))
                parts.append("\n")

            elif role == "system":
                # System prompt — prepend to first user message or add at top
                parts.append(name_to_str("<|atom:tinylab:v0:turn:user:start|>"))
                parts.append("\n")
                parts.append(content)
                parts.append("\n")
                parts.append(name_to_str("<|atom:tinylab:v0:turn:user:end|>"))
                parts.append("\n")

        return "".join(parts)

    def _process_batch(self, batch_texts: list[str]) -> Iterator[torch.Tensor]:
        """Batch-tokenise *batch_texts* and yield full-length sequences.

        This is a generator helper.  The caller must iterate over it with
        ``yield from`` so that the yielded sequences propagate out to the
        training loop.

        For datasets with ``problem``/``solution``/``answer`` columns
        (e.g. LittleCurriculum-Chat), rows are formatted with the full
        namespace-special-token sequence before tokenisation.
        """
        if not batch_texts:
            return
        # Check if this batch contains structured LC-style rows
        has_lc_format = (
            isinstance(batch_texts[0], dict)
            and "problem" in batch_texts[0]
            and "solution" in batch_texts[0]
        )

        # Extract text from messages list if needed
        texts_to_tokenize = []
        for item in batch_texts:
            if has_lc_format and isinstance(item, dict):
                # Format with special tokens for structured LC data
                texts_to_tokenize.append(
                    self._format_lc_row(
                        item["problem"],
                        item.get("answer", ""),
                        item.get("solution", ""),
                    )
                )
            elif isinstance(item, dict) and "text" in item:
                texts_to_tokenize.append(item["text"])
            elif isinstance(item, dict) and "input" in item and "output" in item:
                # OpenCodeReasoning: convert input/output to messages format.
                # The output contains R1's full response (reasoning + code).
                # We convert to a single-turn assistant message so it gets
                # wrapped in the full PUA token structure.
                config_key = self._resolve_config_key()
                reasoning_config = None
                if config_key:
                    from .datasets_config import get_dataset_config
                    cfg = get_dataset_config(config_key)
                    if cfg:
                        reasoning_config = {
                            "reasoning_mode": cfg.get("reasoning_mode", "native"),
                            "delimiters": cfg.get("reasoning", {}).get("delimiters"),
                        }
                # Build a single-turn messages list from input/output
                messages = [
                    {"role": "user", "content": item["input"]},
                    {"role": "assistant", "content": item["output"]},
                ]
                texts_to_tokenize.append(
                    self._format_messages(messages, reasoning_config)
                )
            elif isinstance(item, dict) and "problem" in item and "expected_answer" in item:
                # RL datasets (proofs-v3-rl, etc.): problem + expected_answer.
                # Convert to single-turn user/assistant messages.
                # These are RLVR prompts — the expected_answer is the ground
                # truth final answer (no reasoning trace). We use it as the
                # assistant response for SFT training.
                config_key = self._resolve_config_key()
                reasoning_config = None
                if config_key:
                    from .datasets_config import get_dataset_config
                    cfg = get_dataset_config(config_key)
                    if cfg:
                        reasoning_config = {
                            "reasoning_mode": cfg.get("reasoning_mode", "native"),
                            "delimiters": cfg.get("reasoning", {}).get("delimiters"),
                        }
                messages = [
                    {"role": "user", "content": item["problem"]},
                    {"role": "assistant", "content": item["expected_answer"]},
                ]
                texts_to_tokenize.append(
                    self._format_messages(messages, reasoning_config)
                )
            elif isinstance(item, dict) and "question" in item and "expected_answer" in item:
                # RL datasets (OpenMathReasoning, stack_overflow):
                # question + expected_answer. Convert to SFT format.
                config_key = self._resolve_config_key()
                reasoning_config = None
                if config_key:
                    from .datasets_config import get_dataset_config
                    cfg = get_dataset_config(config_key)
                    if cfg:
                        reasoning_config = {
                            "reasoning_mode": cfg.get("reasoning_mode", "native"),
                            "delimiters": cfg.get("reasoning", {}).get("delimiters"),
                        }
                messages = [
                    {"role": "user", "content": item["question"]},
                    {"role": "assistant", "content": item["expected_answer"]},
                ]
                texts_to_tokenize.append(
                    self._format_messages(messages, reasoning_config)
                )
            elif isinstance(item, dict) and "prompt" in item and "ground_truth" in item:
                # Advanced calculations (parquet): prompt + expanded_completion
                # (reasoning) + simplified_values (answer).
                # expanded_completion is a list like ['cos(radians=3.0)', '0.14112']
                # representing tool call steps and final result.
                config_key = self._resolve_config_key()
                reasoning_config = None
                if config_key:
                    from .datasets_config import get_dataset_config
                    cfg = get_dataset_config(config_key)
                    if cfg:
                        reasoning_config = {
                            "reasoning_mode": cfg.get("reasoning_mode", "native"),
                            "delimiters": cfg.get("reasoning", {}).get("delimiters"),
                        }
                        # Check for column_reasoning/column_answer overrides
                        reasoning_col = cfg.get("column_reasoning", "expanded_completion")
                        answer_col = cfg.get("column_answer", "ground_truth")
                        if reasoning_col in item and answer_col in item:
                            reasoning_text = str(item[reasoning_col])
                            answer_text = str(item[answer_col])
                            messages = [
                                {"role": "user", "content": item["prompt"]},
                                {"role": "assistant", "content": answer_text, "reasoning_content": reasoning_text},
                            ]
                            texts_to_tokenize.append(
                                self._format_messages(messages, reasoning_config)
                            )
                            continue
                messages = [
                    {"role": "user", "content": item["prompt"]},
                    {"role": "assistant", "content": item["ground_truth"]},
                ]
                texts_to_tokenize.append(
                    self._format_messages(messages, reasoning_config)
                )
            elif isinstance(item, dict) and "problem" in item and "solution" in item:
                # Human reasoning dataset: problem + solution.
                # The solution column is a full human-written reasoning trace
                # with "**Final Answer**" as the delimiter between reasoning
                # and answer. Split at this delimiter.
                config_key = self._resolve_config_key()
                reasoning_config = None
                if config_key:
                    from .datasets_config import get_dataset_config
                    cfg = get_dataset_config(config_key)
                    if cfg:
                        reasoning_config = {
                            "reasoning_mode": cfg.get("reasoning_mode", "native"),
                            "delimiters": cfg.get("reasoning", {}).get("delimiters"),
                        }
                        # Check for column_answer_delimiter override
                        delim = cfg.get("column_answer_delimiter")
                        if delim and delim in item["solution"]:
                            parts = item["solution"].split(delim, 1)
                            reasoning_text = parts[0].strip()
                            answer_text = parts[1].strip()
                            messages = [
                                {"role": "user", "content": item["problem"]},
                                {"role": "assistant", "content": answer_text, "reasoning_content": reasoning_text},
                            ]
                            texts_to_tokenize.append(
                                self._format_messages(messages, reasoning_config)
                            )
                            continue
                # Fallback: no delimiter found, use full solution as answer
                messages = [
                    {"role": "user", "content": item["problem"]},
                    {"role": "assistant", "content": item["solution"]},
                ]
                texts_to_tokenize.append(
                    self._format_messages(messages, reasoning_config)
                )
            elif isinstance(item, dict):
                # Extract and format messages (multi-turn with reasoning)
                messages = item.get("messages", [])
                if messages:
                    # Resolve YAML config for this dataset
                    config_key = self._resolve_config_key()
                    reasoning_config = None
                    if config_key:
                        from .datasets_config import get_dataset_config
                        cfg = get_dataset_config(config_key)
                        if cfg:
                            reasoning_config = {
                                "reasoning_mode": cfg.get("reasoning_mode", "native"),
                                "delimiters": cfg.get("reasoning", {}).get("delimiters"),
                            }
                    texts_to_tokenize.append(
                        self._format_messages(messages, reasoning_config)
                    )
                else:
                    texts_to_tokenize.append(str(item))
            else:
                texts_to_tokenize.append(item)

        encoded = self.tokenizer(
            texts_to_tokenize,
            truncation=False,
            padding=False,
            return_tensors=None,  # plain Python lists
        )
        for ids in encoded["input_ids"]:
            # Clamp token IDs to vocab_size to fit the model's embedding table
            for id_val in ids:
                if id_val >= self.model_vocab_size:
                    warnings.warn(
                        f"Token ID {id_val} >= model vocab_size {self.model_vocab_size}; "
                        f"clamping to {self.model_vocab_size - 1}. "
                        "Tokenizer vocab and model vocab size mismatch."
                    )
                    self._buffer.append(min(id_val, self.model_vocab_size - 1))
                else:
                    self._buffer.append(id_val)

        while len(self._buffer) >= self.seq_length:
            seq = self._buffer[: self.seq_length]
            self._buffer = self._buffer[self.seq_length :]
            yield torch.tensor(seq, dtype=torch.long)

    def __len__(self) -> Optional[int]:
        """Length is unknown for a streaming dataset — return ``None``.

        PyTorch DataLoader uses this to decide between map-style and
        iterable-style loading.  Returning ``None`` tells DataLoader to
        use the iterable path (``__iter__``).
        """
        return None

    # -- convenience ----------------------------------------------------------

    def create_neg_prob(
        self,
        vocab_size: int,
        sample_steps: int = 10000,
        power: float = 0.75,
        smoothing: float = 1.0,
        floor: int = 0,
    ) -> torch.Tensor:
        """Compute unigram proposal distribution from a dataset sample.

        Iterates through ``sample_steps`` sequences, counts token
        frequencies, applies the power-law ``(count + smoothing)^power``,
        and normalizes to a probability distribution.

        Optional count floor: tokens with raw count below ``floor`` are
        bumped to ``floor`` before the power law. This implements the
        AMX paper's recommendation to set a minimum count (32) so that
        zero-count vocab rows do not dominate as ghost-token attractors.

        This matches the Word2Vec tradition (Mikolov et al., 2013):
        the proposal distribution should down-weight frequent tokens
        so that negative sampling is more informative.

        Args:
            vocab_size: Size of the vocabulary.
            sample_steps: Number of sequences to sample (default 10,000).
            power: Exponent for the power-law (default 0.75, per Word2Vec).
            smoothing: Additive smoothing (default 1.0, per Mikolov 2013).
            floor: Minimum count per token before power-law (default 0 =
                disabled; set to 32 to match AMX paper).

        Returns:
            Normalized probability distribution [vocab_size].
        """
        from tinylab.model.adaptive_softmax import compute_neg_prob

        all_ids: list[int] = []
        count = 0
        for seq in self:
            all_ids.extend(seq.tolist())
            count += 1
            if count >= sample_steps:
                break
        if not all_ids:
            return torch.zeros(vocab_size)
        token_ids = torch.tensor(all_ids, dtype=torch.long)
        return compute_neg_prob(token_ids, vocab_size, power, smoothing, floor)

    def _create_training_batch(self, seq: torch.Tensor) -> Dict[str, torch.Tensor]:
        """Wrap a batched token tensor into a training batch dict.

        Handles both single-sequence ``[seq_length]`` and batched
        ``[batch_size, seq_length]`` inputs.  For batched input the
        loss mask is computed per-sequence.

        Args:
            seq: ``[seq_length]`` or ``[batch_size, seq_length]`` tensor.

        Returns:
            Dict with keys ``input_ids``, ``labels``, and ``loss_mask``,
            each shaped ``[1, seq_length]`` or ``[batch_size, seq_length]``.
        """
        if seq.dim() == 1:
            batch = seq.unsqueeze(0)  # [1, seq_length]
        else:
            batch = seq.clone()  # [batch_size, seq_length]
        loss_mask = torch.ones_like(batch, dtype=batch.dtype)

        # For unicode tokenizer, mask out everything before the first
        # turn:assistant PUA sequence (bytes F3 B0 80 81 = 243 176 128 129).
        # For amx_bpe, use text-based detection since PUA tokens decode to
        # actual PUA characters that ids_to_text_amx replaces with markers.
        if hasattr(self.tokenizer, "vocab_size") and self.tokenizer.vocab_size > 256:
            if batch.shape[0] == 1:
                ids = batch[0]  # [seq_length]
                found = False

                if getattr(self, "_tokenizer_type", None) == "amx_bpe":
                    # amx_bpe: use text-based detection
                    try:
                        from tokenizers import Tokenizer
                        amx_path = Path(__file__).parent / "tokenizer" / "amx-v1-16k-bpe.json"
                        amx_tok = Tokenizer.from_file(str(amx_path))

                        from ..train.snapshot import ids_to_text_amx
                        text = ids_to_text_amx(seq if seq.dim() == 1 else seq[0], amx_tok)
                        assistant_marker = "<|atom:tinylab:v0:turn:assistant:start|>"
                        marker_pos = text.find(assistant_marker)
                        if marker_pos >= 0:
                            # Binary search: find token count up to marker
                            lo, hi = 0, len(ids)
                            while lo < hi:
                                mid = (lo + hi) // 2
                                chunk_text = ids_to_text_amx(seq if seq.dim() == 1 else seq[0][:mid], amx_tok)
                                if assistant_marker in chunk_text:
                                    hi = mid
                                else:
                                    lo = mid + 1
                            marker_token_count = lo
                            loss_mask[0, :marker_token_count] = 0
                            found = True
                    except Exception as e:
                        warnings.warn(f"AMX tokenizer unavailable for loss mask: {e}")
                else:
                    # unicode: byte-pattern search
                    for i in range(len(ids) - 3):
                        if ids[i] == 243 and ids[i + 1] == 176 and ids[i + 2] == 128 and ids[i + 3] == 129:
                            # Mask positions 0..i+3 (the turn:assistant PUA marker).
                            # Everything after is graded so the model learns to
                            # generate the newline, reasoning:start marker, and
                            # reasoning content.
                            loss_mask[0, : i + 4] = 0
                            found = True
                            break

                if not found:
                    # No turn:assistant found — train on full sequence
                    loss_mask = torch.ones_like(batch, dtype=batch.dtype)
            else:
                # Batched: compute loss mask per sequence
                for b in range(batch.shape[0]):
                    ids = batch[b]
                    found = False
                    for i in range(len(ids) - 3):
                        if ids[i] == 243 and ids[i + 1] == 176 and ids[i + 2] == 128 and ids[i + 3] == 129:
                            loss_mask[b, : i + 4] = 0
                            found = True
                            break
                    if not found:
                        loss_mask[b] = 1

        # Apply PUA-safe ban during training — matches inference ban.
        # For unicode tokenizers (vocab_size <= 256) no tokens are banned:
        # all byte values 0-255 are valid content (ASCII, UTF-8 multi-byte,
        # PUA delimiters). For BPE tokenizers the ban prevents the model
        # from learning to predict tokens blocked at inference.
        if self.model_vocab_size > 256:
            banned = self._pua_safe_banned_tokens(self.model_vocab_size)
            if banned:
                for b in range(loss_mask.shape[0]):
                    for pos in range(loss_mask.shape[-1]):
                        label_val = batch[b, pos].item()
                        if label_val in banned:
                            loss_mask[b, pos] = 0

        return {
            "input_ids": batch.clone(),
            "labels": batch.clone(),
            "loss_mask": loss_mask,
        }

    def create_training_batch(self, seq: torch.Tensor) -> Dict[str, torch.Tensor]:
        """Wrap a raw token sequence into a training batch.

        The batch stores the tokens. ``labels`` equals ``input_ids``.
        The trainer shifts the target. Position i scores token i+1.
        A ``loss_mask`` marks the graded tokens. The trainer moves that
        mask onto the position that predicts each graded token.

        For BPE tokenizers (no PUA markers) the full sequence is used.

        Args:
            seq: ``[seq_length]`` token tensor.

        Returns:
            Dict with keys ``input_ids``, ``labels``, and ``loss_mask``,
            each ``[1, seq_length]``.
        """
        return self._create_training_batch(seq)


# ---------------------------------------------------------------------------
# High-level factory functions
# ---------------------------------------------------------------------------


def create_dataset(**kwargs: Any) -> TokenizedDataset:
    """Create a streaming TokenizedDataset with sensible defaults.

    All keyword arguments are forwarded to :class:`TokenizedDataset.__init__`,
    including ``tokenizer_type`` (``"bpe"`` or ``"unicode"``).
    """
    return TokenizedDataset(**kwargs)


# ---------------------------------------------------------------------------
# Worker-aware iterable for multiprocessing DataLoader
# ---------------------------------------------------------------------------


def _build_worker_dataset(kwargs: dict) -> TokenizedDataset:
    """Reconstruct a TokenizedDataset from constructor kwargs (spawn-safe)."""
    return TokenizedDataset(**kwargs)


class _SpawnIterable(torch.utils.data.IterableDataset):
    """Reconstructs TokenizedDataset per worker for spawn mode.

    Each worker process gets its own dataset instance with a unique seed
    offset.  The stream is sharded by yielding every N-th item.
    """

    def __init__(
        self,
        kwargs: dict,
        seed_offset: int = 0,
        num_shards: int = 4,
        device: str = "cpu",
    ) -> None:
        self._kwargs = kwargs
        self._seed_offset = seed_offset
        self.num_shards = num_shards
        self._device = device  # "cpu" or "mps"

    def __iter__(self) -> Iterator[torch.Tensor]:
        worker_info = torch.utils.data.get_worker_info()
        if worker_info is not None:
            worker_id = worker_info.id
            num_workers = worker_info.num_workers

            # macOS QoS routing for data workers.
            # CPU mode:  BACKGROUND QoS → E-cores, freeing P-cores for training.
            # MPS mode:  USER_INITIATED QoS → P-cores, keeping data loading fast
            #            so GPU kernel launches do not starve.
            try:
                import ctypes, ctypes.util
                _libc = ctypes.CDLL(ctypes.util.find_library("c"), use_errno=True)
                _libc.pthread_set_qos_class_self_np.argtypes = [ctypes.c_uint, ctypes.c_int]
                if self._device == "mps":
                    QOS = 0x19  # USER_INITIATED = 25
                    # MPS data workers: allow full parallelism on P-cores.
                    # torch.set_num_threads controls PyTorch's internal
                    # thread pool — this is what matters for MPS tensor ops.
                    torch.set_num_threads(12)
                    torch.set_num_interop_threads(12)
                else:
                    QOS = 0x09  # BACKGROUND = 9
                    # CPU data workers: single-threaded so they stay on
                    # E-cores and don't compete with training threads.
                    torch.set_num_threads(1)
                    torch.set_num_interop_threads(1)
                _libc.pthread_set_qos_class_self_np(QOS, 0)
            except Exception:
                pass  # non-macOS or ctypes unavailable — no-op
        else:
            worker_id = 0
            num_workers = 1

        # Each worker gets a unique seed offset for shuffling.
        wkwargs = dict(self._kwargs)
        wkwargs["seed"] = self._seed_offset + worker_id

        # Reconstruct the dataset in this worker process.
        ds = _build_worker_dataset(wkwargs)

        # Enumerate and shard.
        for i, seq in enumerate(ds):
            if i % num_workers == worker_id:
                yield seq

    def __len__(self) -> Optional[int]:
        return None


def _spawn_collate_fn(dataset: TokenizedDataset, batch: list[torch.Tensor]) -> Dict[str, torch.Tensor]:
    """Collate a batch of sequences using the dataset's create_training_batch.

    Runs in the main process (spawn mode) — dataset is pickled and sent
    to the collate worker.
    """
    return dataset.create_training_batch(torch.stack(batch))


def create_dataloader(
    dataset: TokenizedDataset,
    batch_size: int = 1,
    collate_fn: Any = None,
    num_workers: int = 0,
    device: str = "cpu",
) -> Iterator[Dict[str, torch.Tensor]]:
    """Create an iterator that yields training-ready batches.

    When ``num_workers`` is 0 the loader uses the legacy single-threaded
    generator path (backward-compatible).  When ``num_workers > 0`` the
    loader uses a real ``torch.utils.data.DataLoader`` with multiprocessing
    workers so that tokenization, message formatting, and loss-mask
    computation happen in parallel with the training loop.

    The dataset streams sequences one at a time.  When ``batch_size > 1``
    the loader collects ``batch_size`` consecutive sequences, collates
    them into ``[batch_size, seq_length]`` tensors, and yields each
    batch.  This enables true multi-sequence training on top of the
    infinite-streaming dataset.

    Args:
        dataset: A :class:`TokenizedDataset` instance.
        batch_size: Number of sequences per batch.  1 = single-sequence
                    streaming (the legacy default).
        collate_fn: Optional custom collate.  Defaults to wrapping each
                    sequence with ``dataset.create_training_batch(seq)``.
        num_workers: Number of worker processes for parallel preprocessing.
                     0 = single-threaded (legacy default).  Recommended
                     2-8 for CPU training.
        device: Device string for QoS routing.  "cpu" pins workers to
                E-cores (BACKGROUND).  "mps" pins workers to P-cores
                (USER_INITIATED).

    Yields:
        Dict with keys ``input_ids``, ``labels`` (and optionally
        ``loss_mask``), each shaped ``[batch_size, seq_length]``.

    Returns:
        An ``Iterator[Dict[str, torch.Tensor]]``.
    """
    # ------------------------------------------------------------------
    # Collate helpers for the legacy (single-threaded) path.
    # ------------------------------------------------------------------
    def _collate_single(seq: torch.Tensor) -> Dict[str, torch.Tensor]:
        """Collate one sequence into [1, seq_length] batch."""
        return dataset.create_training_batch(seq)

    def _collate_batch(seqs: list[torch.Tensor]) -> Dict[str, torch.Tensor]:
        """Collate multiple sequences into [batch_size, seq_length] batch."""
        stacked_input = torch.stack(seqs)
        stacked_labels = torch.stack(seqs)
        batch: Dict[str, torch.Tensor] = {
            "input_ids": stacked_input,
            "labels": stacked_labels,
        }
        # For unicode tokenizer, mask out everything before the first
        # turn:assistant PUA sequence.
        if hasattr(dataset.tokenizer, "vocab_size") and dataset.tokenizer.vocab_size > 256:
            loss_mask = torch.ones_like(stacked_input, dtype=stacked_input.dtype)
            for b in range(stacked_input.shape[0]):
                ids = stacked_input[b]
                found = False

                if getattr(dataset, "_tokenizer_type", None) == "amx_bpe":
                    try:
                        from tokenizers import Tokenizer
                        amx_path = Path(__file__).parent / "tokenizer" / "amx-v1-16k-bpe.json"
                        amx_tok = Tokenizer.from_file(str(amx_path))
                        from ..train.snapshot import ids_to_text_amx
                        text = ids_to_text_amx(ids, amx_tok)
                        assistant_marker = "<|atom:tinylab:v0:turn:assistant:start|>"
                        marker_pos = text.find(assistant_marker)
                        if marker_pos >= 0:
                            lo, hi = 0, len(ids)
                            while lo < hi:
                                mid = (lo + hi) // 2
                                t = ids_to_text_amx(ids[:mid], amx_tok)
                                if t.find(assistant_marker) >= 0:
                                    hi = mid
                                else:
                                    lo = mid + 1
                            loss_mask[b, :lo] = 0
                            found = True
                    except Exception:
                        pass

                if not found:
                    if getattr(dataset, "_tokenizer_type", None) == "unicode":
                        # Byte-pattern search for turn:assistant PUA marker
                        # (F3 B0 80 81).  This is the correct path for unicode
                        # tokenizers regardless of vocab_size.
                        ids_arr = stacked_input[b]
                        for j in range(len(ids_arr) - 3):
                            if (ids_arr[j].item() == 243
                                    and ids_arr[j + 1].item() == 176
                                    and ids_arr[j + 2].item() == 128
                                    and ids_arr[j + 3].item() == 129):
                                loss_mask[b, : j + 4] = 0
                                found = True
                                break
                    else:
                        for j in range(len(ids)):
                            if ids[j] in dataset._pua_safe_banned_tokens(
                                    dataset.vocab_size):
                                loss_mask[b, :j] = 0
                                found = True
                                break
            batch["loss_mask"] = loss_mask
        return batch

    if num_workers <= 0:
        # ---- Legacy single-threaded generator path ----
        if batch_size <= 1:
            if collate_fn is None:
                collate_fn = _collate_single
            def _batch_stream() -> Iterator[Dict[str, torch.Tensor]]:
                for seq in dataset:
                    yield collate_fn(seq)
            return _batch_stream()
        else:
            def _batch_stream() -> Iterator[Dict[str, torch.Tensor]]:
                buffer: list[torch.Tensor] = []
                for seq in dataset:
                    buffer.append(seq)
                    if len(buffer) == batch_size:
                        yield _collate_batch(buffer)
                        buffer = []
            return _batch_stream()

    else:
        # ---- Multiprocessing DataLoader path ----
        # Use spawn start method (safe with multi-threaded PyTorch).
        # We pass constructor args (not the dataset itself) so each worker
        # can reconstruct its own dataset from picklable state.

        # Determine dataset type and extract picklable kwargs.
        if isinstance(dataset, TokenizedDataset):
            ds_type = "tokenized"
            ds_kwargs = {
                "tokenizer_name": dataset.tokenizer_name,
                "cache_dir": str(dataset.cache_dir),
                "seq_length": dataset.seq_length,
                "pad_token_id": dataset.pad_token_id,
                "vocab_size": dataset.model_vocab_size,
                "tokenizer_type": dataset._tokenizer_type,
                "dataset_name": dataset.dataset_name,
                "dataset_config": dataset.dataset_config,
                "data_source": dataset.data_source,
                "data_file": dataset.data_file,
                "seed": dataset.seed,
                "num_samples": dataset.num_samples,
                "window": dataset.window,
            }
        else:
            # NemotronPretrainDataset or NemotronSFTDataset wrapper.
            # Extract the first inner TokenizedDataset's args.
            from .nemotron_datasets import (
                NemotronPretrainDataset,
                NemotronSFTDataset,
            )
            if isinstance(dataset, NemotronPretrainDataset):
                # Use the first inner dataset's config.
                inner = dataset._datasets[0]
                from .nemotron_datasets import HF_PRETRAIN_NAME

                ds_type = "nemotron_pretrain"
                ds_kwargs = {
                    "tokenizer_name": inner.tokenizer_name,
                    "cache_dir": str(inner.cache_dir),
                    "seq_length": dataset.seq_length,
                    "pad_token_id": inner.pad_token_id,
                    "vocab_size": dataset.vocab_size,
                    "tokenizer_type": dataset._tokenizer_type,
                    "dataset_name": HF_PRETRAIN_NAME,
                    "dataset_config": dataset.dataset_config,
                    "data_source": "huggingface",
                    "data_file": "",
                    "seed": dataset.seed,
                    "num_samples": 8192,
                    "window": 512,
                }
            elif isinstance(dataset, NemotronSFTDataset):
                inner = dataset._math_ds
                from .nemotron_datasets import HF_SFT_MATH_NAME

                ds_type = "nemotron_sft"
                ds_kwargs = {
                    "tokenizer_name": inner.tokenizer_name,
                    "cache_dir": str(inner.cache_dir),
                    "seq_length": dataset.seq_length,
                    "pad_token_id": inner.pad_token_id,
                    "vocab_size": dataset.vocab_size,
                    "tokenizer_type": dataset._tokenizer_type,
                    "dataset_name": HF_SFT_MATH_NAME,
                    "dataset_config": None,
                    "data_source": "huggingface",
                    "data_file": "",
                    "seed": dataset.seed,
                    "num_samples": 8192,
                    "window": 512,
                }
            else:
                raise TypeError(
                    f"Unsupported dataset type {type(dataset).__name__}. "
                    f"Expected TokenizedDataset, NemotronPretrainDataset, or NemotronSFTDataset."
                )

        import multiprocessing
        ctx = multiprocessing.get_context('spawn')

        # IterableDataset that reconstructs the dataset per worker.
        worker_ds = _SpawnIterable(
            ds_kwargs,
            seed_offset=dataset.seed,
            num_shards=num_workers,
            device=device,
        )

        # Use functools.partial to bind the dataset to the collate function.
        from functools import partial
        collate = partial(_spawn_collate_fn, dataset)

        loader = torch.utils.data.DataLoader(
            worker_ds,
            batch_size=batch_size,
            collate_fn=collate,
            num_workers=num_workers,
            prefetch_factor=2,
            persistent_workers=num_workers > 1,
            pin_memory=False,
        )

        print(f"  [DATALOADER] num_workers={num_workers}, dataset.num_shards={getattr(worker_ds, 'num_shards', 'NOT_FOUND')}", flush=True)
        return iter(loader)

