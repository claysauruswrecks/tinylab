"""Unit tests for issue #17 task 1: falsification/tiers.py.

Covers the long-context tier design (plan
.hermes/plans/2026-12-30_110026-longctx-tier-design.md, rev 3):

  1. TIERS table values match plan section 2.1 (smoke / 16k / 128k / 1m),
     with smoke as the only default tier.
  2. LADDER_LENGTHS and N_EVAL match the plan (extrapolation-only ladder
     lengths; 4 eval windows per tier).
  3. resolve_tier: the --tier CLI value wins over the FALSIFICATION_TIER
     env value; the default tier is smoke; unknown names are rejected.
  4. The --smoke + non-smoke-tier conflict helper signals a usage error
     with exit code 64 (EX_USAGE) semantics.
  5. Position-bucket edges match plan section 2.5 metric 5.
  6. data_rule constants and the rule-5 fallback order match plan
     sections 2.4 / 3; BOOK_SEPARATOR is reused from falsification.data.
  7. load_hf_holdout reads the local HuggingFace cache OFFLINE (no mocks,
     no network). If the pinned dataset is not cached on this machine the
     loader tests skip with a clear reason — the tests never fake data.

Run:  uv run pytest tinylab/tests/test_longctx_tiers.py -v
"""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path

import pytest

# Make the repo root importable so `falsification.*` resolves (the falsification
# battery lives at the repo root, sibling of tinylab/).
_REPO_ROOT = str(Path(__file__).resolve().parents[2])
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)

import falsification.tiers as T  # noqa: E402
from falsification.data import BOOK_SEPARATOR  # noqa: E402


# ---------------------------------------------------------------------------
# Plan section 2.1 — tier table
# ---------------------------------------------------------------------------

def test_tier_table_names_and_lengths():
    # Names exactly as in the plan table: smoke, 16k, 128k, 1m (1m = bonus).
    assert set(T.TIERS) == {"smoke", "16k", "128k", "1m"}
    # Context lengths copied from the plan (never invented):
    #   16k  -> 16,384 | 128k -> 131,072 | 1m -> 1,048,576 (8x of 131,072)
    assert T.TIERS["16k"].context_length == 16_384
    assert T.TIERS["128k"].context_length == 131_072
    assert T.TIERS["1m"].context_length == 1_048_576
    assert T.TIERS["1m"].context_length == 8 * T.TIERS["128k"].context_length


def test_tier_table_roles_and_defaults():
    # Roles copied from the plan table.
    assert T.TIERS["smoke"].role == "fast check, keeps all current results comparable"
    assert T.TIERS["16k"].role == "main production target"
    assert T.TIERS["128k"].role == "main production target"
    assert T.TIERS["1m"].role == "bonus target (8× of 131,072)"
    # smoke is the only default tier.
    defaults = [name for name, t in T.TIERS.items() if t.is_default]
    assert defaults == ["smoke"]


def test_smoke_tier_has_no_fixed_length():
    # Plan section 2.1 gives smoke as "current lengths (SEQ_LEN 64, 64 KiB
    # test)" — there is no single context length for the smoke tier, so its
    # L is None and each test keeps its current behavior (ambiguity resolved
    # the simplest way; recorded in the task report).
    assert T.TIERS["smoke"].context_length is None


def test_ladder_lengths_and_n_eval():
    # Plan section 2.1: ladder lengths for extrapolation only (NOT verdict
    # tiers): 32,768 / 65,536 / 262,144 / 524,288.
    assert T.LADDER_LENGTHS == (32_768, 65_536, 262_144, 524_288)
    # Plan section 2.4 rule 2: N_eval = 4 windows per tier.
    assert T.N_EVAL == 4


# ---------------------------------------------------------------------------
# Plan section 2.2 — tier switch semantics
# ---------------------------------------------------------------------------

def test_resolve_tier_defaults_to_smoke():
    assert T.resolve_tier(None, None) == "smoke"
    assert T.resolve_tier("", "") == "smoke"


def test_resolve_tier_cli_wins_over_env():
    assert T.resolve_tier("16k", "128k") == "16k"
    assert T.resolve_tier("1m", "smoke") == "1m"


def test_resolve_tier_falls_back_to_env():
    assert T.resolve_tier(None, "128k") == "128k"
    assert T.resolve_tier("", "16k") == "16k"  # empty CLI value = not given
    assert T.resolve_tier(None, "1m") == "1m"


def test_resolve_tier_rejects_unknown_names():
    with pytest.raises(ValueError):
        T.resolve_tier("bogus", None)
    with pytest.raises(ValueError):
        T.resolve_tier(None, "64k")


def test_smoke_tier_conflict_helper():
    # --smoke with a non-smoke tier is a usage error with exit code 64
    # (EX_USAGE) semantics — plan section 2.2 (S4 fix).
    with pytest.raises(T.TierUsageError) as excinfo:
        T.check_smoke_tier_conflict(smoke=True, tier="16k")
    assert excinfo.value.exit_code == 64
    with pytest.raises(T.TierUsageError):
        T.check_smoke_tier_conflict(smoke=True, tier="1m")
    # A comma list containing a non-smoke tier also conflicts.
    with pytest.raises(T.TierUsageError):
        T.check_smoke_tier_conflict(smoke=True, tier="smoke,16k")


def test_smoke_tier_conflict_allows_compatible_combos():
    # No exception for the compatible combinations.
    T.check_smoke_tier_conflict(smoke=True, tier="smoke")
    T.check_smoke_tier_conflict(smoke=False, tier="smoke")
    T.check_smoke_tier_conflict(smoke=False, tier="16k")
    T.check_smoke_tier_conflict(smoke=False, tier="128k,1m")


# ---------------------------------------------------------------------------
# Plan section 2.5 metric 5 — position buckets
# ---------------------------------------------------------------------------

def test_bucket_edges_match_plan():
    # [0,64), [64,1K), [1K,4K), [4K,16K), [16K,32K), [32K,64K), [64K,128K),
    # [128K,256K), [256K,512K), [512K,1M)  — binary K (1K = 1024), consistent
    # with 16k = 16,384 in the tier table.
    assert T.BUCKET_EDGES == (
        0, 64, 1_024, 4_096, 16_384, 32_768,
        65_536, 131_072, 262_144, 524_288, 1_048_576,
    )
    buckets = list(zip(T.BUCKET_EDGES, T.BUCKET_EDGES[1:]))
    assert buckets == [
        (0, 64), (64, 1_024), (1_024, 4_096), (4_096, 16_384),
        (16_384, 32_768), (32_768, 65_536), (65_536, 131_072),
        (131_072, 262_144), (262_144, 524_288), (524_288, 1_048_576),
    ]


# ---------------------------------------------------------------------------
# Plan sections 2.4 / 3 — data rules
# ---------------------------------------------------------------------------

def test_data_rule_constants():
    # Rule-5 fallback order from plan section 3: in-book Gutenberg ->
    # cached HF dataset (5a) -> joined HF docs (5b) -> timing-only (5c).
    assert T.DATA_RULE_FALLBACK_ORDER == (
        T.DATA_RULE_GUTENBERG_INBOOK,
        T.DATA_RULE_HF_CACHED,
        T.DATA_RULE_HF_JOINED,
        T.DATA_RULE_TIMING_ONLY,
    )
    # The smoke tail split (M2 fix) is a distinct, labeled data rule.
    assert T.DATA_RULE_GUTENBERG_TAIL not in T.DATA_RULE_FALLBACK_ORDER
    # All rule constants are small, distinct, greppable strings.
    rules = {
        T.DATA_RULE_GUTENBERG_INBOOK,
        T.DATA_RULE_GUTENBERG_TAIL,
        T.DATA_RULE_HF_CACHED,
        T.DATA_RULE_HF_JOINED,
        T.DATA_RULE_TIMING_ONLY,
    }
    assert len(rules) == 5
    for rule in rules:
        assert isinstance(rule, str) and rule


def test_join_exclusion_constant():
    # Plan section 2.4 rule 5b: do not score positions in the first 64 bytes
    # after a document join.
    assert T.JOIN_EXCLUSION_BYTES == 64


def test_book_separator_reused_from_data_module():
    # tiers.py must import BOOK_SEPARATOR from falsification.data, not
    # redefine it (REUSE, do not duplicate).
    assert T.BOOK_SEPARATOR is BOOK_SEPARATOR
    assert T.BOOK_SEPARATOR == b"\n\n"


# ---------------------------------------------------------------------------
# Plan section 3 / task 1 — offline HF holdout loader
# ---------------------------------------------------------------------------

HF_REPO = "nvidia/Nemotron-Pretraining-Specialized-v1.1"
HF_REVISION = "13fa979be2e7f7e62913eee0ec5e97c8fd6e24af"  # data-bearing snapshot
HF_CONFIG = "Nemotron-Pretraining-Formal-Logic"
HF_N_BYTES = 65_536


def _hf_cache_dir() -> Path:
    return (
        Path.home() / ".cache" / "huggingface" / "hub"
        / "datasets--nvidia--Nemotron-Pretraining-Specialized-v1.1"
        / "snapshots" / HF_REVISION / HF_CONFIG
    )


def _hf_available() -> bool:
    """True if the pinned dataset config is in the local cache (offline)."""
    cfg = _hf_cache_dir()
    return cfg.is_dir() and any(cfg.iterdir())


@pytest.mark.skipif(not _hf_available(), reason=(
    f"{HF_REPO} config {HF_CONFIG} not in the local HuggingFace cache; "
    "the loader tests run offline-only and must not fake data"
))
class TestLoadHfHoldout:

    def test_loads_exact_n_bytes_offline(self):
        data, offsets = T.load_hf_holdout(
            repo=HF_REPO, revision=HF_REVISION, config=HF_CONFIG,
            n_bytes=HF_N_BYTES,
        )
        assert isinstance(data, bytes)
        assert len(data) == HF_N_BYTES
        # Join offsets sanity: strictly increasing, inside the slice, and
        # each recorded join has its full separator inside the slice.
        assert offsets == sorted(set(offsets))
        for off in offsets:
            assert 0 < off < HF_N_BYTES
            assert data[off:off + len(BOOK_SEPARATOR)] == BOOK_SEPARATOR
        # The first document is non-empty and sits before the first join.
        if offsets:
            assert len(data[:offsets[0]]) > 0

    def test_load_is_deterministic_and_sha_verifies(self):
        data_a, offsets_a = T.load_hf_holdout(
            repo=HF_REPO, revision=HF_REVISION, config=HF_CONFIG,
            n_bytes=HF_N_BYTES,
        )
        data_b, offsets_b = T.load_hf_holdout(
            repo=HF_REPO, revision=HF_REVISION, config=HF_CONFIG,
            n_bytes=HF_N_BYTES,
        )
        assert data_a == data_b
        # Join offsets are stable across loads too.
        assert offsets_a == offsets_b
        digest = hashlib.sha256(data_a).hexdigest()
        # Passing the correct sha256 verifies cleanly (no raise) and returns
        # the same bytes.
        data_c, _ = T.load_hf_holdout(
            repo=HF_REPO, revision=HF_REVISION, config=HF_CONFIG,
            n_bytes=HF_N_BYTES, sha256_expected=digest,
        )
        assert data_c == data_a
        # Passing a WRONG expected sha256 must raise.
        with pytest.raises(ValueError):
            T.load_hf_holdout(
                repo=HF_REPO, revision=HF_REVISION, config=HF_CONFIG,
                n_bytes=HF_N_BYTES, sha256_expected="0" * 64,
            )

    def test_missing_snapshot_raises_offline_error(self):
        # A repo/revision that is not in the local cache must fail with a
        # clear offline error — the loader never reaches for the network.
        with pytest.raises(FileNotFoundError):
            T.load_hf_holdout(
                repo="nvidia/This-Dataset-Is-Not-Cached",
                revision="0" * 40,
                config=HF_CONFIG,
                n_bytes=1_024,
            )

    def test_n_bytes_larger_than_cache_raises(self):
        # Asking for more bytes than the config can supply must raise
        # ValueError, not silently return a short slice.
        with pytest.raises(ValueError):
            T.load_hf_holdout(
                repo=HF_REPO, revision=HF_REVISION, config=HF_CONFIG,
                n_bytes=10**12,
            )