"""Long-context tiers for the falsification suite (issue #17, task 1).

This module is the single source of truth for the long-context tier design
(plan: .hermes/plans/2026-12-30_110026-longctx-tier-design.md, rev 3):

  - TIERS: the tier table from plan section 2.1 (smoke / 16k / 128k / 1m).
    The smoke tier is the default and keeps every current result comparable.
  - LADDER_LENGTHS: extrapolation-only lengths (NOT verdict tiers).
  - N_EVAL: number of held-out evaluation windows per tier (plan section 2.4
    rule 2).
  - BUCKET_EDGES: position-bucket edges for the bpb-by-bucket metric (plan
    section 2.5 metric 5).
  - resolve_tier(): the --tier / FALSIFICATION_TIER switch (plan section
    2.2). The CLI flag wins over the environment variable; default is smoke.
  - check_smoke_tier_conflict(): the --smoke + non-smoke-tier usage error.
    --smoke keeps its current meaning (1 seed, smaller train), so combining
    it with a long tier is a usage error with exit code 64 (EX_USAGE)
    semantics. run_all.py wiring is task 2 — this module only defines the
    error and its exit code.
  - data_rule constants: the held-out-source labels from plan sections 2.4
    and 3 (rule-5 fallback order), plus the join-exclusion byte count.
  - load_hf_holdout(): offline reader for the pinned HuggingFace holdout
    dataset (plan section 3). Reads only from ~/.cache/huggingface/hub;
    never touches the network.

BOOK_SEPARATOR is imported from falsification.data (reuse, do not
duplicate): documents are joined with it exactly like the Gutenberg corpus.

Usage:
    from falsification.tiers import TIERS, resolve_tier, load_hf_holdout
"""

from __future__ import annotations

import hashlib
import json
import os
from dataclasses import dataclass
from pathlib import Path

# Reuse the corpus separator from the shared data module — the holdout
# stream must join documents the same way load_corpus() joins books.
from falsification.data import BOOK_SEPARATOR

# ---------------------------------------------------------------------------
# Tier table (plan section 2.1) — copy these values, never invent numbers.
# ---------------------------------------------------------------------------

# Exit code for usage errors. 64 = EX_USAGE (sysexits.h). Deliberately NOT
# in harness.STATUS_BY_EXIT so a usage error can never be misread as a
# verdict (plan section 2.2, S4 fix).
EX_USAGE = 64


@dataclass(frozen=True)
class TierSpec:
    """One row of the tier table.

    Attributes:
        name: tier name as used on the command line ("smoke", "16k", ...).
        context_length: the tier length L in tokens (= bytes, byte-level
            model). None means "the test's current length" — the smoke tier
            has no single length (plan section 2.1: "current lengths
            (SEQ_LEN 64, 64 KiB test)"), so each test keeps its own.
        role: one-line role text from the plan table.
        is_default: True only for the smoke tier.
    """

    name: str
    context_length: int | None
    role: str
    is_default: bool


TIERS: dict[str, TierSpec] = {
    "smoke": TierSpec(
        name="smoke",
        context_length=None,
        role="fast check, keeps all current results comparable",
        is_default=True,
    ),
    "16k": TierSpec(
        name="16k",
        context_length=16_384,
        role="main production target",
        is_default=False,
    ),
    "128k": TierSpec(
        name="128k",
        context_length=131_072,
        role="main production target",
        is_default=False,
    ),
    "1m": TierSpec(
        name="1m",
        context_length=1_048_576,
        role="bonus target (8× of 131,072)",
        is_default=False,
    ),
}

# The default tier: smoke. Resolved when neither --tier nor the env var is
# given, and the value of resolve_tier() with no input.
DEFAULT_TIER = "smoke"

# Ladder lengths for extrapolation only — NOT verdict tiers (plan section
# 2.1). Used to show how a metric behaves between measured tiers.
LADDER_LENGTHS: tuple[int, ...] = (32_768, 65_536, 262_144, 524_288)

# Number of held-out evaluation windows per tier (plan section 2.4 rule 2).
# Recorded in every tier result.
N_EVAL = 4

# ---------------------------------------------------------------------------
# Per-tier time / memory budgets (plan section 2.6 rule 4; review item M4).
#
# Rule: a tier's time budget is a fixed multiple of that tier's baseline wall
# time on the reference machine; the RSS limit is a multiple of the baseline
# peak RSS. Both multiples are recorded so the rule is reproducible.
#
# Baselines are the issue #7-gate ladder run of K4-big (the registered suite
# reference, note N4) on the reference machine (Apple M4 Max, 16 cores,
# 48 GiB, torch_threads 12), verified against:
#   - falsification/results/k4_big_hybrid__{16k,128k}.json  -> elapsed_s
#   - wiki/research-logs/2026-12-30-long-context-tier-baseline.md:87-91 -> peak RSS
# The 1m tier has no measured baseline (it is untrained and returns through
# the 0-window guard in ~0 s), so it inherits the largest measured baseline
# as a generous bound. Re-measure once the smoke-recipe protocol (plan
# section 2.4 rule 6b) gives 1m a real run.
# ---------------------------------------------------------------------------

TIME_BUDGET_MULTIPLIER = 4.0
RSS_LIMIT_MULTIPLIER = 2.0

_MIB = 1024 * 1024

# Measured baseline wall time (seconds) and peak RSS (bytes) per tier.
TIER_BASELINE_WALL_S: dict[str, float] = {"16k": 285.5, "128k": 488.1}
TIER_BASELINE_RSS_BYTES: dict[str, int] = {
    "16k": 2317 * _MIB,
    "128k": 7377 * _MIB,
}


def _fallback_baseline(table: dict) -> float:
    """Largest measured baseline — the bound for tiers with no measurement."""
    return max(table.values()) if table else 0.0


def tier_time_budget_s(tier: str, override: float | None = None) -> float:
    """Wall-clock budget for one tier, in seconds (plan section 2.6 rule 4).

    ``override`` (the --time-budget-s CLI flag) wins when given. Otherwise
    the budget is ``TIME_BUDGET_MULTIPLIER`` x the tier's measured baseline
    wall time; a tier with no baseline (1m) uses the largest measured one.
    """
    if override is not None:
        return float(override)
    baseline = TIER_BASELINE_WALL_S.get(tier)
    if baseline is None:
        baseline = _fallback_baseline(TIER_BASELINE_WALL_S)
    return TIME_BUDGET_MULTIPLIER * baseline


def tier_rss_limit_bytes(tier: str, override: int | None = None) -> int:
    """Peak-RSS limit for one tier, in bytes (plan section 2.6 rule 4).

    ``override`` (the --rss-limit-bytes CLI flag) wins when given. Otherwise
    the limit is ``RSS_LIMIT_MULTIPLIER`` x the tier's measured baseline peak
    RSS; a tier with no baseline (1m) uses the largest measured one.
    """
    if override is not None:
        return int(override)
    baseline = TIER_BASELINE_RSS_BYTES.get(tier)
    if baseline is None:
        baseline = int(_fallback_baseline(TIER_BASELINE_RSS_BYTES))
    return int(RSS_LIMIT_MULTIPLIER * baseline)

# Position-bucket edges for bpb-by-bucket (plan section 2.5 metric 5):
# [0,64), [64,1K), [1K,4K), [4K,16K), [16K,32K), [32K,64K), [64K,128K),
# [128K,256K), [256K,512K), [512K,1M). "K" is binary (1K = 1024), the same
# convention as the tier names (16k = 16,384). The list is the sorted set of
# bucket boundaries; bucket i covers [BUCKET_EDGES[i], BUCKET_EDGES[i+1]).
BUCKET_EDGES: tuple[int, ...] = (
    0,
    64,
    1_024,
    4_096,
    16_384,
    32_768,
    65_536,
    131_072,
    262_144,
    524_288,
    1_048_576,
)


# ---------------------------------------------------------------------------
# Tier switch (plan section 2.2)
# ---------------------------------------------------------------------------

def resolve_tier(cli_value: str | None, env_value: str | None) -> str:
    """Resolve the active tier from the CLI flag and the environment.

    Rules (plan section 2.2):
      - The --tier CLI value wins over the FALSIFICATION_TIER env value.
      - An empty or missing CLI value falls back to the env value.
      - If neither is given, the default tier ("smoke") is used.
      - The value may be a single tier name or a comma-separated list
        (e.g. "smoke,16k,128k"); every part must be a known tier name.

    Args:
        cli_value: raw --tier flag value, or None if not given.
        env_value: raw FALSIFICATION_TIER env value, or None if not set.

    Returns:
        The resolved tier string (single name or comma-separated list),
        with parts stripped and rejoined by commas.

    Raises:
        ValueError: if any part is not a known tier name.
    """
    raw = (cli_value or "").strip()
    if not raw:
        raw = (env_value or "").strip()
    if not raw:
        raw = DEFAULT_TIER

    parts = [part.strip() for part in raw.split(",") if part.strip()]
    if not parts:
        raise ValueError(
            f"empty tier value {raw!r}; expected one of {sorted(TIERS)}"
        )
    for part in parts:
        if part not in TIERS:
            raise ValueError(
                f"unknown tier {part!r}; known tiers: {sorted(TIERS)}"
            )
    return ",".join(parts)


class TierUsageError(Exception):
    """Usage error for an invalid tier command line.

    Carries exit-code semantics instead of exiting directly, so each caller
    can map it to its own error path (plan section 2.2):

      - run_all.py (task 2) catches it at parse time, before any test runs,
        and exits with ``exit_code`` (64 = EX_USAGE). Exit 64 is deliberately
        not in harness.STATUS_BY_EXIT, so it can never be misread as a
        verdict.
      - Per-test CLIs may instead map it to an argparse error (exit 2) for
        direct invocations.

    Attributes:
        exit_code: the process exit code callers should use (64 = EX_USAGE).
    """

    exit_code = EX_USAGE


def check_smoke_tier_conflict(smoke: bool, tier: str) -> None:
    """Raise TierUsageError if --smoke is combined with a non-smoke tier.

    --smoke keeps its current meaning (1 seed, smaller train). A long tier
    changes the train/eval shape, so the two flags contradict each other
    (plan section 2.2).

    Args:
        smoke: True when the --smoke flag was given.
        tier: the resolved tier string; may be a comma-separated list.

    Raises:
        TierUsageError: if smoke is True and any tier in the list is not
            "smoke". The exception's exit_code (64) is what run_all.py
            should exit with at parse time.
    """
    if not smoke:
        return
    parts = [part.strip() for part in tier.split(",") if part.strip()]
    bad = [part for part in parts if part != DEFAULT_TIER]
    if bad:
        raise TierUsageError(
            f"--smoke cannot be combined with tier(s) {bad}; "
            f"--smoke means the {DEFAULT_TIER} tier only "
            "(1 seed, smaller train)"
        )


# ---------------------------------------------------------------------------
# Data rules (plan sections 2.4 and 3)
# ---------------------------------------------------------------------------

# Held-out source labels. Every tier result records which one produced its
# held-out text in the "data_rule" field, so results from different sources
# are never silently differenced against each other.
#
# Rule 1 (default): Gutenberg in-book split — train corpus[:train_bytes],
# test corpus[train_bytes : train_bytes + test_bytes]. Never the tail split
# (that was the issue #7 bug).
DATA_RULE_GUTENBERG_INBOOK = "gutenberg_inbook"

# M2 fix label: the registered K4 baseline (k4_big_hybrid) keeps its TAIL
# split (train_test_split) on the smoke tier so smoke stays bit-identical.
# Smoke bpb (tail) and long-tier bpb (in-book) are NOT comparable and must
# be labeled with their data_rule; never difference them against each other.
DATA_RULE_GUTENBERG_TAIL = "gutenberg_tail"

# Rule 5a: cached HuggingFace dataset, read offline from the local cache.
# Preferred over a fresh Gutenberg download because it is already pinned on
# disk (plan section 3).
DATA_RULE_HF_CACHED = "hf_cached"

# Rule 5b: HF documents joined with BOOK_SEPARATOR. Every join offset is
# recorded, and the first JOIN_EXCLUSION_BYTES after a join are excluded
# from position-bucket bpb (text there follows a document break).
DATA_RULE_HF_JOINED = "hf_joined"

# Rule 5c: timing-only synthetic stream, the last resort. Never used for
# bpb, needle, or verdict quality (plan section 2.4 rule 5c).
DATA_RULE_TIMING_ONLY = "timing_only"

# The rule-5 fallback order, made concrete (plan section 3): in-book
# Gutenberg -> cached HF dataset (5a) -> joined HF docs (5b) -> timing-only
# synthetic (5c). Record which step ran in "data_rule". The tail-split label
# (DATA_RULE_GUTENBERG_TAIL) is not a fallback step; it labels the smoke
# tier's existing split.
DATA_RULE_FALLBACK_ORDER: tuple[str, ...] = (
    DATA_RULE_GUTENBERG_INBOOK,
    DATA_RULE_HF_CACHED,
    DATA_RULE_HF_JOINED,
    DATA_RULE_TIMING_ONLY,
)

# Do not score positions in the first 64 bytes after a document join in the
# position-bucket bpb (plan section 2.4 rule 5b): text there follows a doc
# break, not a natural continuation.
JOIN_EXCLUSION_BYTES = 64


# ---------------------------------------------------------------------------
# Offline HF holdout loader (plan section 3, task 1)
# ---------------------------------------------------------------------------

# Pinned holdout source (plan section 3): the only cached dataset large
# enough for 4 x 1 MiB held-out windows. NVIDIA license — not public
# domain; fine for internal falsification artifacts, but stated.
DEFAULT_HF_REPO = "nvidia/Nemotron-Pretraining-Specialized-v1.1"

# Snapshot revision that actually holds the data files in the local cache
# (verified 2026-12-30 by walking ~/.cache/huggingface/hub). The repo's
# refs/main points at a different snapshot (918cf438...) that contains only
# README.md, so the data-bearing revision is pinned explicitly.
DEFAULT_HF_REVISION = "13fa979be2e7f7e62913eee0ec5e97c8fd6e24af"

# Default config subdirectory: the smallest single-part config in the
# dataset (good for a first slice). The dataset has 5 configs; callers
# doing tier work should pass the config they mean.
DEFAULT_HF_CONFIG = "Nemotron-Pretraining-Formal-Logic"

# Default slice size: 64 KiB, the smoke-tier test size from plan section
# 2.1. Callers doing real tier work pass an explicit n_bytes
# (N_EVAL * L plus one byte for the next-byte target).
DEFAULT_HF_N_BYTES = 64 * 1024

# Parquet files start with this 4-byte magic. Used to classify cache files
# by content, never by extension (the cache stores LFS blobs with hash
# names and no useful extension).
_PARQUET_MAGIC = b"PAR1"


def _hf_cache_root() -> Path:
    """Return the root of the local HuggingFace hub cache."""
    return Path(os.path.expanduser("~/.cache/huggingface/hub"))


def _snapshot_dir(repo: str, revision: str) -> Path:
    """Return the cached snapshot directory for a repo at a revision.

    The HF cache names dataset directories "datasets--<org>--<name>".

    Raises:
        FileNotFoundError: if the snapshot is not in the local cache. The
            loader is offline-only: it never downloads, so a missing
            snapshot is a hard error with a clear message.
    """
    repo_dir = _hf_cache_root() / f"datasets--{repo.replace('/', '--')}"
    snap = repo_dir / "snapshots" / revision
    if not snap.is_dir():
        raise FileNotFoundError(
            f"HF snapshot not in local cache (offline loader, no network): "
            f"expected {snap}"
        )
    return snap


def _classify_file(path: Path) -> str:
    """Classify a cache file by sniffing its first bytes.

    The HF cache stores data as LFS blobs: snapshot files are symlinks into
    blobs/ with SHA-256 hash names and no useful extension, and a naive
    extension-based walk can look empty. So we read the first bytes and
    decide by content:

      - b"PAR1..."  -> "parquet" (pyarrow-readable)
      - first non-whitespace byte is "{" -> "jsonl" (line-oriented JSON)
      - anything else -> "" (not a data file; e.g. README.md, .gitattributes)

    Returns:
        "parquet", "jsonl", or "" for files that hold no document text.
    """
    try:
        with open(path, "rb") as fh:
            head = fh.read(64)
    except OSError:
        return ""
    if head.startswith(_PARQUET_MAGIC):
        return "parquet"
    stripped = head.lstrip()
    if stripped[:1] == b"{":
        return "jsonl"
    return ""


def _discover_data_files(config_dir: Path) -> list[tuple[Path, str]]:
    """Find data files under a config directory, by content not extension.

    Walks the directory (following symlinks into blobs/), sniffs each
    file's first bytes, and returns (path, kind) pairs sorted by path so
    loads are deterministic.

    Args:
        config_dir: the snapshot's config subdirectory.

    Returns:
        Sorted list of (path, kind) where kind is "parquet" or "jsonl".
        Non-data files (README, gitattributes, ...) are skipped.
    """
    found: list[tuple[Path, str]] = []
    for root, _dirs, files in os.walk(config_dir, followlinks=True):
        for name in files:
            path = Path(root) / name
            kind = _classify_file(path)
            if kind:
                found.append((path, kind))
    found.sort(key=lambda item: str(item[0]))
    return found


def _iter_parquet_docs(path: Path):
    """Yield document byte strings from a parquet file, row by row.

    Uses the "text" column (the plan's pinned column for the Nemotron
    dataset). Streams with iter_batches so a 73 MB file is not loaded at
    once. Rows whose text is None are skipped.

    Raises:
        ValueError: if the file has no "text" column.
    """
    import pyarrow.parquet as pq

    parquet_file = pq.ParquetFile(path)
    names = parquet_file.schema_arrow.names
    if "text" not in names:
        raise ValueError(
            f"parquet file {path} has no 'text' column; found {names}"
        )
    for batch in parquet_file.iter_batches(batch_size=256, columns=["text"]):
        column = batch.column("text")
        for i in range(len(column)):
            value = column[i].as_py()
            if value is None:
                continue
            yield str(value).encode("utf-8")


def _iter_jsonl_docs(path: Path):
    """Yield document byte strings from a JSONL file, line by line.

    Extraction rule (kept simple and honest): a line is a document when it
    parses to a JSON object with a string "text" field, or to a bare JSON
    string. Lines that parse to anything else are skipped — they carry no
    clean document text. Unparseable lines are skipped.
    """
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                continue
            if isinstance(obj, dict):
                text = obj.get("text")
                if isinstance(text, str):
                    yield text.encode("utf-8")
            elif isinstance(obj, str):
                yield obj.encode("utf-8")


def load_hf_holdout(
    repo: str = DEFAULT_HF_REPO,
    revision: str = DEFAULT_HF_REVISION,
    config: str = DEFAULT_HF_CONFIG,
    n_bytes: int = DEFAULT_HF_N_BYTES,
    sha256_expected: str | None = None,
) -> tuple[bytes, list[int]]:
    """Load a held-out byte slice from the cached HF dataset, offline.

    This is the concrete rule-5(a)/(b) source from plan section 3: when the
    Gutenberg books are not enough for the longer-context windows, the
    holdout comes from the pinned HuggingFace dataset already on disk. The
    loader reads ONLY from ~/.cache/huggingface/hub — it never imports
    huggingface_hub and never touches the network (callers should also set
    HF_HUB_OFFLINE=1 at verdict time; that is task 2's wiring).

    Documents are read in deterministic order (sorted file paths, then row
    or line order) and joined with BOOK_SEPARATOR, exactly like
    falsification.data.load_corpus joins books. Every join position is
    recorded so position-bucket bpb can exclude the first
    JOIN_EXCLUSION_BYTES after a join (plan section 2.4 rule 5b).

    Args:
        repo: dataset repo id. Default: the pinned Nemotron repo.
        revision: snapshot revision (commit hash) to load. Pinned to the
            data-bearing snapshot; refs/main may point at a README-only
            snapshot.
        config: config subdirectory inside the snapshot.
        n_bytes: exact number of holdout bytes to return. The joined stream
            is truncated to this length; the last document may be partial
            (the holdout is a byte stream, not a document list).
        sha256_expected: optional hex digest. When given, the returned
            bytes must hash to it (case-insensitive), or a ValueError is
            raised. This is the pin that makes a slice reproducible.

    Returns:
        (data, doc_offsets):
          - data: exactly n_bytes bytes of joined holdout text.
          - doc_offsets: sorted, unique byte positions in `data` where a
            full BOOK_SEPARATOR join starts. Joins cut by the truncation
            are not recorded.

    Raises:
        ValueError: n_bytes <= 0; the cache cannot supply n_bytes bytes;
            a parquet file has no "text" column; or sha256 mismatch.
        FileNotFoundError: the repo/revision snapshot (or config dir) is
            not in the local cache. Offline-only: no download is attempted.
    """
    if n_bytes <= 0:
        raise ValueError(f"n_bytes must be positive, got {n_bytes}")

    snap = _snapshot_dir(repo, revision)
    config_dir = snap / config
    if not config_dir.is_dir():
        raise FileNotFoundError(
            f"HF config {config!r} not found in snapshot {snap}"
        )

    data_files = _discover_data_files(config_dir)
    if not data_files:
        raise FileNotFoundError(
            f"no parquet/jsonl data files found under {config_dir} "
            "(sniffed by content, symlinks followed)"
        )

    # Build the joined stream incrementally, stopping as soon as we have
    # enough bytes. `offsets` records where each separator starts.
    buf = bytearray()
    offsets: list[int] = []
    for path, kind in data_files:
        if kind == "parquet":
            docs = _iter_parquet_docs(path)
        else:
            docs = _iter_jsonl_docs(path)
        for doc in docs:
            if not doc:
                continue  # skip empty documents
            if buf:
                # This document is a join: the separator goes at len(buf).
                offsets.append(len(buf))
                buf.extend(BOOK_SEPARATOR)
            buf.extend(doc)
            if len(buf) >= n_bytes:
                break
        if len(buf) >= n_bytes:
            break

    if len(buf) < n_bytes:
        raise ValueError(
            f"cached dataset supplies only {len(buf)} bytes; "
            f"n_bytes={n_bytes} requested (offline, no network fallback)"
        )

    data = bytes(buf[:n_bytes])
    # Keep only joins whose full separator fits inside the returned slice;
    # a separator cut by the truncation is not a usable join marker.
    doc_offsets = [
        off for off in offsets if off + len(BOOK_SEPARATOR) <= len(data)
    ]

    if sha256_expected is not None:
        digest = hashlib.sha256(data).hexdigest()
        if digest != sha256_expected.strip().lower():
            raise ValueError(
                f"sha256 mismatch for HF holdout slice: got {digest}, "
                f"expected {sha256_expected.strip().lower()}"
            )

    return data, doc_offsets