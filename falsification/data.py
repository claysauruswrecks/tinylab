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


def load_code_corpus(max_bytes: int = 8 * 1024 * 1024) -> tuple[bytes, dict]:
    """Deterministic Python-source corpus from the running interpreter's stdlib.

    Plan §4.4: K11, K12 and K15 need a code domain. Uses the stdlib, NOT
    tinylab's own code (which changes with every commit). Files are the
    sorted *.py files under sysconfig's stdlib path, concatenated with a
    blank line, truncated to max_bytes.

    Returns (corpus, meta) where meta carries python_version, n_files,
    bytes, sha256 and the source path — the sha pins the corpus per
    machine (plan §9.19).
    """
    import hashlib
    import platform
    import sysconfig

    stdlib = Path(sysconfig.get_paths()["stdlib"])
    files = sorted(stdlib.rglob("*.py"))
    parts: list[bytes] = []
    total = 0
    for f in files:
        try:
            b = f.read_bytes()
        except OSError:
            continue
        parts.append(b)
        total += len(b) + 2
        if total >= max_bytes:
            break
    corpus = b"\n\n".join(parts)[:max_bytes]
    meta = {
        "python_version": platform.python_version(),
        "source": str(stdlib),
        "n_files": len(parts),
        "bytes": len(corpus),
        "sha256": hashlib.sha256(corpus).hexdigest(),
    }
    return corpus, meta


def neural_eval_split(corpus: bytes, train_bytes: int, test_bytes: int) -> tuple[bytes, bytes]:
    """Contiguous in-book neural eval split (issue #7): train head, test immediately after.

    train = corpus[:train_bytes]; test = corpus[train_bytes:train_bytes + test_bytes].
    The test slice is the in-book tail right after train — the same slice K3-K10
    compute directly — so neural verdicts stay comparable across tests and never
    score out-of-book prose. Shared by neural_split, K19 and K20. Memory-only
    tests keep train_test_split (full-corpus splits).
    """
    if train_bytes <= 0 or test_bytes <= 0:
        raise ValueError("train_bytes and test_bytes must be positive")
    if train_bytes + test_bytes > len(corpus):
        raise ValueError(
            f"corpus too small for neural eval split: need "
            f"{train_bytes + test_bytes:,} bytes, have {len(corpus):,}"
        )
    return corpus[:train_bytes], corpus[train_bytes:train_bytes + test_bytes]


def neural_split(
    corpus: bytes,
    train_bytes: int,
    test_bytes: int,
    oob_book: int = 2600,
    oob_offset: int = 1024 * 1024,
    oob_bytes: int = 64 * 1024,
) -> dict:
    """Plan-compliant neural split (§4.4) with an optional out-of-book slice.

    - train: corpus[:train_bytes] — verdict runs use VERDICT_TRAIN (1 MiB).
    - test: corpus[train_bytes:train_bytes + test_bytes] — the contiguous
      in-book tail right after train (the slice K3-K10 compute directly);
      verdicts use this slice so results stay comparable and never score
      out-of-book prose (issue #7).
    - test_oob: 64 KiB taken 1 MiB into War and Peace (pg2600) — a
      different book, reported alongside but NOT used for verdicts. It is
      out-of-sample only when train_bytes stops before pg2600 begins
      (true for 1 MiB / 4 MiB trains on the default rotation).

    Returns a dict with train, test, test_oob (or None), overlap_inbook,
    overlap_oob and the byte counts.
    """
    if train_bytes <= 0 or test_bytes <= 0:
        raise ValueError("train_bytes and test_bytes must be positive")
    if train_bytes + test_bytes > len(corpus):
        raise ValueError(
            f"corpus too small for split: need {train_bytes + test_bytes:,} "
            f"have {len(corpus):,}"
        )
    train, test = neural_eval_split(corpus, train_bytes, test_bytes)
    result = {
        "train": train,
        "test": test,
        "test_oob": None,
        "train_bytes": len(train),
        "test_bytes": len(test),
        "overlap_inbook": overlap_fraction(train, test),
        "overlap_oob": None,
    }
    if oob_book is not None:
        wnp = load_book(oob_book)
        oob = wnp[oob_offset:oob_offset + oob_bytes]
        if len(oob) < oob_bytes:
            raise ValueError(f"oob slice short: {len(oob)} < {oob_bytes}")
        # Guard (issue #7): the out-of-sample probe must stay independent of the
        # test slice. With the contiguous in-book test this holds for distinct
        # books; the check catches a misconfiguration where oob_book lands inside
        # the test region (which would silently make the probe in-sample).
        if overlap_fraction(test, oob) > 0.01 or overlap_fraction(oob, test) > 0.01:
            raise ValueError(
                f"oob_book={oob_book} probe overlaps the test slice; the "
                f"out-of-sample probe is not independent — pick a different "
                f"oob_book or oob_offset"
            )
        # Only report as out-of-sample when the train slice cannot contain it.
        pg100_len = len(load_book(100))
        oob_is_out_of_sample = train_bytes <= pg100_len
        result["test_oob"] = oob
        result["overlap_oob"] = overlap_fraction(train, oob)
        result["oob_out_of_sample"] = oob_is_out_of_sample
        result["oob_book"] = oob_book
        result["oob_offset"] = oob_offset
    return result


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
    # Issue #7: the neural eval split is contiguous + in-book (the K3-K10 pattern),
    # never the Pride & Prejudice tail.
    tr, te = neural_eval_split(corpus, 1024 * 1024, 64 * 1024)
    assert tr == corpus[:1024 * 1024], "neural_eval_split train head wrong"
    assert te == corpus[1024 * 1024:1024 * 1024 + 64 * 1024], "neural_eval_split test slice wrong"
    sp = neural_split(corpus, 1024 * 1024, 64 * 1024)
    assert sp["test"] == corpus[1024 * 1024:1024 * 1024 + 64 * 1024], "neural_split test not contiguous in-book"
    pnp_tail = load_book(1342)[-64 * 1024:]
    assert sp["test"] != pnp_tail, "neural_split test is still the Pride & Prejudice tail (issue #7 bug)"
    assert sp["overlap_inbook"] < 0.01, "neural_split in-book overlap too high"
    print(f"  neural_eval_split + neural_split in-book OK (overlap {sp['overlap_inbook']:.4f})")
    print("OK")