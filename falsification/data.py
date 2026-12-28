"""Shared real-corpus loader for the falsification suite (K0-K10).

Fixes the root data bug from the 2026-12-27 falsification audit:
every test trained and tested on tiny repeated synthetic strings with
100% train/test overlap ("fraction of 32-byte test windows also seen in
training is 1.000 for every test"). This module provides real,
non-repeating corpora with disjoint splits:

  - load_book: deterministic Gutenberg download + on-disk cache +
    header/footer stripping (the "*** START OF / END OF" boilerplate).
  - load_corpus: concatenate several books with a separator.
  - train_test_split: disjoint sequential split — no overlap by
    construction; verify with overlap_fraction().
  - two_domain_split: a real topic boundary for K1, >4 MB each side
    (audit requirement), from different books/authors.
  - set_seed: fixed seeds so results/*.json are reproducible.

Corpora cached under falsification/data/cache/ (public domain):

  ebook_id  work                              size
  -------   --------------------------------  --------
  100       Complete Works of W. Shakespeare  ~5.4 MB
  2600      War and Peace (translated)        ~3.4 MB
  2701      Moby Dick                         ~1.2 MB
  1342      Pride and Prejudice               ~0.7 MB

Usage:
    from falsification.data import load_corpus, train_test_split, set_seed

    set_seed(42)
    corpus = load_corpus(100, 2600, 2701, 1342)
    train, test = train_test_split(corpus, test_bytes=256 * 1024)
"""

from __future__ import annotations

import os
import random
import re
import urllib.request
from pathlib import Path

CACHE_DIR = Path(__file__).parent / "data" / "cache"

# Deterministic source URLs (Project Gutenberg plain-text UTF-8 mirrors).
GUTENBERG_URLS = {
    100: "https://www.gutenberg.org/files/100/100-0.txt",
    2600: "https://www.gutenberg.org/files/2600/2600-0.txt",
    2701: "https://www.gutenberg.org/files/2701/2701-0.txt",
    1342: "https://www.gutenberg.org/files/1342/1342-0.txt",
}

BOOK_TITLES = {
    100: "Complete Works of William Shakespeare",
    2600: "War and Peace",
    2701: "Moby Dick",
    1342: "Pride and Prejudice",
}

_START_RE = re.compile(rb"\*\*\* START OF THE PROJECT GUTENBERG EBOOK[^\n]*\n")
_END_RE = re.compile(rb"\*\*\* END OF THE PROJECT GUTENBERG EBOOK[^\n]*\n")

# Separator inserted between concatenated books. Plain bytes so the
# corpus stays a pure byte stream for byte-level models.
BOOK_SEPARATOR = b"\n\n"


def set_seed(seed: int = 42) -> None:
    """Fix all RNG seeds used by the suite (reproducible results)."""
    random.seed(seed)
    try:
        import numpy as np

        np.random.seed(seed)
    except ImportError:  # pragma: no cover
        pass
    try:
        import torch

        torch.manual_seed(seed)
    except ImportError:  # pragma: no cover
        pass


def _strip_gutenberg(raw: bytes) -> bytes:
    """Keep only the book text between the START/END markers.

    Also normalizes CRLF -> LF (pg2600 ships CRLF) so byte-level stats
    are comparable across books.
    """
    m = _START_RE.search(raw)
    body = raw[m.end() :] if m else raw
    m = _END_RE.search(body)
    body = body[: m.start()] if m else body
    return body.replace(b"\r\n", b"\n")


def load_book(ebook_id: int) -> bytes:
    """Load one Gutenberg book as clean bytes, downloading if needed.

    Downloads are deterministic (fixed URL per ebook id) and cached on
    disk under falsification/data/cache/, so the suite runs offline
    after the first fetch.
    """
    if ebook_id not in GUTENBERG_URLS:
        raise ValueError(f"unknown ebook id {ebook_id}; known: {sorted(GUTENBERG_URLS)}")
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    path = CACHE_DIR / f"pg{ebook_id}.txt"
    if not path.exists():
        url = GUTENBERG_URLS[ebook_id]
        print(f"  [data] downloading {BOOK_TITLES.get(ebook_id, ebook_id)} from {url}")
        with urllib.request.urlopen(url, timeout=120) as resp:
            data = resp.read()
        path.write_bytes(data)
    raw = path.read_bytes()
    return _strip_gutenberg(raw)


def load_corpus(*ebook_ids: int) -> bytes:
    """Load and concatenate several books into one byte corpus.

    Books are separated by BOOK_SEPARATOR so no accidental word
    fusion occurs at the joins. Order of ebook_ids defines corpus order.
    """
    parts = [load_book(eid) for eid in ebook_ids]
    return BOOK_SEPARATOR.join(parts)


def train_test_split(data: bytes, test_bytes: int) -> tuple[bytes, bytes]:
    """Disjoint sequential split: train = data[:-test_bytes], test = tail.

    No overlap by construction (the corpus is non-repeating prose).
    Verify empirically with overlap_fraction() when in doubt.
    """
    if test_bytes <= 0 or test_bytes >= len(data):
        raise ValueError(f"test_bytes={test_bytes} invalid for corpus of {len(data)} bytes")
    return data[:-test_bytes], data[-test_bytes:]


def overlap_fraction(train: bytes, test: bytes, window: int = 32, sample: int = 20000) -> float:
    """Fraction of sampled `window`-byte test windows that also occur in train.

    The audit measured 1.000 for every original test. A correct split on
    non-repeating prose must be ~0.0.
    """
    if len(test) < window:
        return 0.0
    train_set = {train[i : i + window] for i in range(0, max(1, len(train) - window + 1))}
    positions = range(0, len(test) - window + 1)
    if len(positions) > sample:
        rng = random.Random(0)
        positions = sorted(rng.sample(list(positions), sample))
    hits = sum(1 for p in positions if test[p : p + window] in train_set)
    return hits / max(1, len(positions))


def two_domain_split(min_bytes_per_side: int = 4 * 1024 * 1024) -> tuple[bytes, bytes]:
    """Real two-domain corpus for K1's topic-boundary test (audit fix).

    Domain A: Shakespeare (pg100, ~5.4 MB, Early Modern English, verse +
    prose plays).
    Domain B: War and Peace + Moby Dick + Pride and Prejudice
    (pg2600+pg2701+pg1342, ~5.3 MB, 19th-century narrative prose).

    Both sides exceed min_bytes_per_side (default 4 MB) as the audit
    requires, and the domains are genuinely different distributions
    (author, era, genre, vocabulary) — unlike the original test's
    prose-vs-code synthetic switch built from repeated strings.

    Returns:
        (domain_a, domain_b) — concatenate for the full stream.
    """
    domain_a = load_book(100)
    domain_b = load_corpus(2600, 2701, 1342)
    if len(domain_a) < min_bytes_per_side or len(domain_b) < min_bytes_per_side:
        raise ValueError(
            f"domains too small: A={len(domain_a):,} B={len(domain_b):,} "
            f"< required {min_bytes_per_side:,}"
        )
    return domain_a, domain_b


def corpus_info() -> str:
    """One-line-per-book summary of the cache (for test logs)."""
    lines = []
    for eid in sorted(GUTENBERG_URLS):
        path = CACHE_DIR / f"pg{eid}.txt"
        size = path.stat().st_size if path.exists() else 0
        lines.append(f"  pg{eid:<5d} {BOOK_TITLES[eid]:<40s} {size:>10,} bytes raw")
    return "\n".join(lines)


if __name__ == "__main__":
    # Smoke check: load everything, report sizes, verify split hygiene.
    set_seed(42)
    print("Falsification corpus cache:")
    print(corpus_info())
    print()
    corpus = load_corpus(100, 2600, 2701, 1342)
    print(f"Combined corpus: {len(corpus):,} bytes")
    distinct = len(set(corpus))
    print(f"Distinct byte values: {distinct} (audit found only 35 in the old synthetic data)")
    train, test = train_test_split(corpus, 256 * 1024)
    frac = overlap_fraction(train, test)
    print(f"Train/test overlap (32-byte windows): {frac:.4f} (must be ~0.0)")
    a, b = two_domain_split()
    print(f"K1 domains: A={len(a):,} bytes (Shakespeare), B={len(b):,} bytes (novels)")
    assert frac < 0.01, "split hygiene broken"
    print("OK")