"""Closed vocabulary builder with byte fallback.

Builds a fixed-size vocabulary (4k-8k tokens) from training data using
character frequency analysis and common word preservation.  Out-of-vocab
characters fall back to byte-level encoding.

This replaces the 16k AMX BPE tokenizer ("pile of hacks") with a clean,
predictable closed vocabulary that has byte-level fallback for any
character not seen in the training corpus.

Architecture:
    - Phase 1: Tokenize training data at character level
    - Phase 2: Count unigram + bigram frequencies
    - Phase 3: Greedily merge most frequent bigrams until vocab cap reached
    - Phase 4: Reserve special token IDs, assign byte fallback range
    - Phase 5: Build lookup tables for fast encoding

Byte fallback:
    Any character not in the vocabulary (including rare Unicode) encodes
    as its UTF-8 byte values mapped into a reserved range at the end of
    the vocabulary.  This guarantees zero OOV — every input sequence
    produces valid token IDs.

Usage:
    builder = ClosedVocabBuilder(
        vocab_size=8192,
        special_tokens=["<|endoftext|>"],
        min_freq=2,
    )
    builder.fit([text1, text2, ...])
    tokenizer = builder.build()
    ids = tokenizer.encode("hello world")  # → [int, ...]
"""

from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional


# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

@dataclass
class ClosedVocabConfig:
    """Configuration for closed vocabulary building."""
    vocab_size: int = 8192        # Total vocabulary size
    special_tokens: list[str] = field(default_factory=list)
    min_freq: int = 2             # Minimum frequency to keep unigram
    max_ngram: int = 2            # Build up to bigrams (1=unigram only)
    byte_offset: int = 0          # Byte fallback starts at this ID
    reserve_special: bool = True  # Reserve first N IDs for special tokens


# ---------------------------------------------------------------------------
# Token counter helpers
# ---------------------------------------------------------------------------

def _char_tokenizer(text: str) -> list[str]:
    """Split text into individual character tokens."""
    return list(text)


def _tokenize_for_vocab(text: str, ngram: int = 2) -> list[str]:
    """Tokenize text into unigrams + n-grams for frequency counting.
    
    Args:
        text: Raw text string.
        ngram: Maximum n-gram size (1=unigram, 2=bigram).
        
    Returns:
        List of token strings (chars + n-grams).
    """
    chars = list(text)
    tokens = chars[:]  # Start with unigrams (all chars)
    
    if ngram >= 2 and len(chars) >= 2:
        # Add bigrams
        for i in range(len(chars) - 1):
            tokens.append(chars[i] + chars[i + 1])
    
    return tokens


# ---------------------------------------------------------------------------
# Vocabulary builder
# ---------------------------------------------------------------------------

class ClosedVocabBuilder:
    """Builds a closed vocabulary from training text.
    
    Uses a greedy bigram merge strategy (similar to BPE but simpler):
    1. Count all character and bigram frequencies
    2. Start with unigram vocabulary
    3. Repeatedly merge the most frequent bigram into a single token
    4. Stop when vocab_size is reached or min_freq not met
    
    Byte fallback is automatically added for all 256 byte values.
    
    Args:
        config: Vocabulary configuration.
    """
    
    def __init__(self, config: Optional[ClosedVocabConfig] = None) -> None:
        self.config = config or ClosedVocabConfig()
        self._vocab: dict[str, int] = {}  # token -> ID
        self._freq: Counter = Counter()
        self._merged: list[tuple[str, str, str]] = []  # (left, right, merged)
        
    def fit(self, texts: list[str]) -> ClosedVocabBuilder:
        """Count token frequencies from training texts.
        
        Args:
            texts: List of training text strings.
            
        Returns:
            self for chaining.
        """
        self._freq = Counter()
        
        for text in texts:
            # Count unigrams (all characters)
            for ch in text:
                self._freq[ch] += 1
            
            # Count bigrams
            chars = list(text)
            for i in range(len(chars) - 1):
                bigram = chars[i] + chars[i + 1]
                self._freq[bigram] += 1
        
        return self
    
    def _build_vocab(self) -> dict[str, int]:
        """Build vocabulary from frequency counts.
        
        Strategy:
        1. Reserve special token IDs (0..N-1)
        2. Add all characters with frequency >= min_freq
        3. Greedily merge most frequent bigrams until vocab_size reached
        4. Reserve byte fallback range at end
        
        Returns:
            token -> ID mapping.
        """
        special = self.config.special_tokens
        reserved = len(special)
        min_freq = self.config.min_freq
        max_size = self.config.vocab_size
        
        # Reserve special token IDs
        vocab: dict[str, int] = {tok: i for i, tok in enumerate(special)}
        
        # Calculate byte fallback range (last 256 IDs)
        byte_start = max_size - 256
        byte_end = max_size
        
        # Add all unique characters with sufficient frequency
        chars_seen = set()
        for token, freq in self._freq.items():
            if freq >= min_freq:
                if len(token) == 1 and len(vocab) < byte_start - reserved:
                    vocab[token] = len(vocab)
                    chars_seen.add(token)
        
        # Greedy bigram merge (BPE-style)
        for _ in range(byte_start - reserved - len(chars_seen)):
            # Find most frequent mergeable bigram
            best_merge = None
            best_freq = 0
            
            for token, freq in self._freq.items():
                if len(token) != 2:
                    continue
                left, right = token[0], token[1]
                # Check if both left and right are in vocab
                if left in vocab and right in vocab:
                    # Count occurrences of this bigram in texts
                    count = self._freq[token]
                    if count > best_freq:
                        best_freq = count
                        best_merge = token
            
            if best_merge is None or best_freq < min_freq:
                break
            
            # Merge: create new token from bigram
            merged = best_merge
            if len(vocab) < byte_start:
                vocab[merged] = len(vocab)
                self._merged.append((best_merge[0], best_merge[1], merged))
        
        # Build reverse mapping (ID -> token) for inference
        return vocab
    
    def build(self) -> ClosedVocabTokenizer:
        """Build the tokenizer from the accumulated vocabulary.
        
        Returns:
            ClosedVocabTokenizer instance.
        """
        vocab = self._build_vocab()
        special = self.config.special_tokens
        
        return ClosedVocabTokenizer(
            vocab=vocab,
            special_tokens=special,
            byte_start=self.config.vocab_size - 256,
        )


# ---------------------------------------------------------------------------
# Tokenizer
# ---------------------------------------------------------------------------

class ClosedVocabTokenizer:
    """Tokenizer built on a closed vocabulary with byte fallback.
    
    Uses the built vocabulary for common tokens, falling back to
    byte-level encoding for any character not in the vocabulary.
    
    This guarantees zero OOV — every character encodes as at least
    one valid token ID.
    
    Args:
        vocab: Mapping from token string to integer ID.
        special_tokens: List of special token strings (IDs 0..N-1).
        byte_start: ID where byte fallback values begin.
    """
    
    def __init__(
        self,
        vocab: dict[str, int],
        special_tokens: list[str] = None,
        byte_start: int = 7936,
    ) -> None:
        self._vocab = vocab
        self._inv_vocab: dict[int, str] = {v: k for k, v in vocab.items()}
        self._special_tokens = special_tokens or []
        self._special_map: dict[str, int] = {
            tok: i for i, tok in enumerate(self._special_tokens)
        }
        self._byte_start = byte_start
        self._vocab_size = len(vocab) + (256 - (byte_start - len(vocab)))
        
    @property
    def vocab_size(self) -> int:
        return self._vocab_size
    
    @property
    def special_tokens(self) -> list[str]:
        return self._special_tokens
    
    @property
    def reserved_offset(self) -> int:
        return len(self._special_tokens)
    
    def encode(self, text: str) -> list[int]:
        """Encode a single text string to token IDs.
        
        Uses longest-match decoding: tries to match the longest
        possible token from the vocabulary, falling back to
        byte-level encoding for unmatched characters.
        
        Args:
            text: Input text string.
            
        Returns:
            List of token IDs.
        """
        ids: list[int] = []
        i = 0
        length = len(text)
        
        while i < length:
            # Try longest match first (up to 2 characters for bigrams)
            matched = False
            
            # Try bigram (2 chars)
            if i + 2 <= length:
                bigram = text[i:i + 2]
                if bigram in self._vocab:
                    ids.append(self._vocab[bigram])
                    i += 2
                    matched = True
            
            # Try unigram (1 char)
            if not matched and i < length:
                char = text[i]
                if char in self._vocab:
                    ids.append(self._vocab[char])
                else:
                    # Byte fallback: encode as UTF-8 byte values
                    for byte_val in char.encode('utf-8'):
                        fallback_id = self._byte_start + byte_val
                        ids.append(fallback_id)
                i += 1
                matched = True
        
        return ids
    
    def __call__(
        self,
        texts: list[str],
        truncation: bool = False,
        padding: bool = False,
        return_tensors: str | None = None,
    ) -> dict[str, list[list[int]]]:
        """Tokenize a batch of strings (HuggingFace-compatible interface).
        
        Args:
            texts: List of text strings.
            truncation: Unused (not implemented).
            padding: Unused (not implemented).
            return_tensors: Unused (not implemented).
            
        Returns:
            Dict with "input_ids" key containing token ID lists.
        """
        all_ids: list[list[int]] = []
        
        for text in texts:
            # Check if entire text is a special token
            if text in self._special_map:
                all_ids.append([self._special_map[text]])
            else:
                all_ids.append(self.encode(text))
        
        return {"input_ids": all_ids}
    
    def decode(self, ids: list[int]) -> str:
        """Decode token IDs back to text.
        
        Args:
            ids: List of token IDs.
            
        Returns:
            Decoded text string.
        """
        chars: list[str] = []
        
        for token_id in ids:
            if token_id in self._inv_vocab:
                token = self._inv_vocab[token_id]
                # Expand bigrams back to characters
                if len(token) == 2:
                    chars.extend(list(token))
                else:
                    chars.append(token)
            elif self._byte_start <= token_id < self._byte_start + 256:
                # Byte fallback: decode as single byte
                byte_val = token_id - self._byte_start
                chars.append(chr(byte_val).encode('latin-1').decode('utf-8', errors='replace'))
        
        return ''.join(chars)
    
    def save(self, path: str | Path) -> None:
        """Save vocabulary to JSON file.
        
        Args:
            path: Output file path.
        """
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        data = {
            "vocab": self._vocab,
            "special_tokens": self._special_tokens,
            "byte_start": self._byte_start,
            "vocab_size": self._vocab_size,
        }
        Path(path).write_text(json.dumps(data, indent=2, ensure_ascii=False))
    
    @classmethod
    def load(cls, path: str | Path) -> "ClosedVocabTokenizer":
        """Load vocabulary from JSON file.
        
        Args:
            path: Input file path.
            
        Returns:
            Loaded ClosedVocabTokenizer instance.
        """
        data = json.loads(Path(path).read_text())
        return cls(
            vocab=data["vocab"],
            special_tokens=data.get("special_tokens", []),
            byte_start=data.get("byte_start", 7936),
        )
    
    def __repr__(self) -> str:
        return (
            f"ClosedVocabTokenizer("
            f"vocab_size={self._vocab_size}, "
            f"special={len(self._special_tokens)}, "
            f"byte_start={self._byte_start})"
        )


# ---------------------------------------------------------------------------
# Convenience functions
# ---------------------------------------------------------------------------

def build_closed_vocab(
    texts: list[str],
    vocab_size: int = 8192,
    special_tokens: list[str] = None,
    min_freq: int = 2,
    output_path: str | Path = None,
) -> ClosedVocabTokenizer:
    """Build a closed vocabulary from texts and optionally save it.
    
    Args:
        texts: Training texts.
        vocab_size: Target vocabulary size.
        special_tokens: List of special token strings.
        min_freq: Minimum frequency threshold.
        output_path: Optional path to save the vocabulary.
        
    Returns:
        Built ClosedVocabTokenizer.
    """
    config = ClosedVocabConfig(
        vocab_size=vocab_size,
        special_tokens=special_tokens or [],
        min_freq=min_freq,
    )
    builder = ClosedVocabBuilder(config)
    builder.fit(texts)
    tokenizer = builder.build()
    
    if output_path is not None:
        tokenizer.save(output_path)
    
    return tokenizer
