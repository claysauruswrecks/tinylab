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


# ===========================================================================
# Issue #17 task 2 — tier plumbing in harness.py + run_all.py (additive)
# ===========================================================================
#
# Imports for the task-2 section only (the task-1 tests above stay untouched):
import functools  # noqa: E402
import json  # noqa: E402
import os  # noqa: E402
import signal  # noqa: E402
import time  # noqa: E402

import falsification.harness as H  # noqa: E402
import falsification.run_all as RA  # noqa: E402


def _redirected_path_factory(root: Path):
    """Return a Path stand-in that puts every path under ``root``.

    run_all.main() computes its results directory inline as
    ``Path(__file__).parent / "results"``. Tests swap run_all's ``Path``
    for this factory so that even if a guard fails, nothing is ever
    written into the real falsification/results/ directory.
    """
    def fake_path(p):
        return root / "redirected" / Path(p).name
    return fake_path


# ---------------------------------------------------------------------------
# Plan section 2.7 — verdict-combination helper (harness.combine_tier_verdicts)
# ---------------------------------------------------------------------------

def test_combine_kill_if_either_production_tier_kills():
    # Rule 3: KILL if either production tier (16k, 128k) is KILL.
    r = H.combine_tier_verdicts({
        "16k": {"verdict": "PASS"},
        "128k": {"verdict": "KILL"},
    })
    assert r["production_verdict"] == "KILL"
    assert r["exit_code"] == H.EXIT["KILL"] == 1
    # Symmetric case.
    r = H.combine_tier_verdicts({
        "16k": {"verdict": "KILL"},
        "128k": {"verdict": "PASS"},
    })
    assert r["production_verdict"] == "KILL"
    # Both KILL stays KILL.
    r = H.combine_tier_verdicts({
        "16k": {"verdict": "KILL"},
        "128k": {"verdict": "KILL"},
    })
    assert r["production_verdict"] == "KILL"


def test_combine_pass_only_if_both_production_tiers_pass():
    # Rule 3: PASS only if both production tiers PASS.
    r = H.combine_tier_verdicts({
        "16k": {"verdict": "PASS"},
        "128k": {"verdict": "PASS"},
    })
    assert r["production_verdict"] == "PASS"
    assert r["exit_code"] == H.EXIT["PASS"] == 0
    # One PASS + one INCONCLUSIVE is INCONCLUSIVE, never PASS.
    r = H.combine_tier_verdicts({
        "16k": {"verdict": "PASS"},
        "128k": {"verdict": "INCONCLUSIVE"},
    })
    assert r["production_verdict"] == "INCONCLUSIVE"
    assert r["exit_code"] == H.EXIT["INCONCLUSIVE"] == 3
    r = H.combine_tier_verdicts({
        "16k": {"verdict": "INCONCLUSIVE"},
        "128k": {"verdict": "PASS"},
    })
    assert r["production_verdict"] == "INCONCLUSIVE"


def test_combine_inconclusive_tier_status_folds_to_inconclusive():
    # Edge rule (§2.7): a tier that did not run cleanly counts as
    # INCONCLUSIVE in the combination, whatever verdict it carried.
    for status in ("not_applicable", "timeout", "oom", "untrained"):
        r = H.combine_tier_verdicts({
            "16k": {"verdict": "PASS", "tier_status": status},
            "128k": {"verdict": "PASS"},
        })
        assert r["production_verdict"] == "INCONCLUSIVE", status
        assert r["effective"]["16k"] == "INCONCLUSIVE", status
        # Even a carried KILL folds to INCONCLUSIVE when the tier did not
        # run cleanly (the tier produced no usable measurement).
        r = H.combine_tier_verdicts({
            "16k": {"verdict": "KILL", "tier_status": status},
            "128k": {"verdict": "PASS"},
        })
        assert r["production_verdict"] == "INCONCLUSIVE", status
    # A production tier missing from the input did not run: it can never
    # support PASS either.
    r = H.combine_tier_verdicts({"16k": {"verdict": "PASS"}})
    assert r["production_verdict"] == "INCONCLUSIVE"
    assert "missing" in r["production_reason"]


def test_combine_measured_1m_kill_does_not_change_production_verdict():
    # Rule 4: the 1m tier is the bonus; a measured 1m KILL is reported but
    # does not change the production verdict.
    r = H.combine_tier_verdicts({
        "16k": {"verdict": "PASS"},
        "128k": {"verdict": "PASS"},
        "1m": {"verdict": "KILL"},
    })
    assert r["production_verdict"] == "PASS"
    assert r["exit_code"] == 0
    assert r["bonus_1m"] is not None
    assert r["bonus_1m"]["verdict"] == "KILL"
    assert "does not change the production verdict" in r["bonus_1m"]["note"]


def test_combine_extrapolated_1m_never_passes():
    # §2.6 rule 3: an extrapolated result can never PASS, so an
    # extrapolated 1m PASS is downgraded to INCONCLUSIVE in the bonus.
    r = H.combine_tier_verdicts({
        "16k": {"verdict": "PASS"},
        "128k": {"verdict": "PASS"},
        "1m": {"verdict": "PASS", "extrapolated": True},
    })
    assert r["production_verdict"] == "PASS"
    assert r["bonus_1m"]["verdict"] == "INCONCLUSIVE"
    # A measured (not extrapolated) 1m PASS stays PASS in the bonus.
    r = H.combine_tier_verdicts({
        "16k": {"verdict": "PASS"},
        "128k": {"verdict": "PASS"},
        "1m": {"verdict": "PASS", "extrapolated": False},
    })
    assert r["bonus_1m"]["verdict"] == "PASS"
    # No 1m tier at all: bonus report is None.
    r = H.combine_tier_verdicts({
        "16k": {"verdict": "PASS"},
        "128k": {"verdict": "PASS"},
    })
    assert r["bonus_1m"] is None


def test_combine_keeps_mixed_results_never_averages():
    # Rule 5: mixed results are kept as-is. The effective map exposes every
    # input tier's effective verdict untouched.
    r = H.combine_tier_verdicts({
        "smoke": {"verdict": "PASS"},
        "16k": {"verdict": "INCONCLUSIVE"},
        "128k": {"verdict": "KILL"},
        "1m": {"verdict": "PASS"},
    })
    assert r["effective"] == {
        "smoke": "PASS",
        "16k": "INCONCLUSIVE",
        "128k": "KILL",
        "1m": "PASS",
    }
    assert r["production_verdict"] == "KILL"


def test_combine_rejects_unknown_tier_verdict_or_status():
    # Programmer errors raise ValueError (distinct from the never-crash
    # tier_status rule, which is about run results, not bad call sites).
    with pytest.raises(ValueError, match="unknown tier"):
        H.combine_tier_verdicts({"64k": {"verdict": "PASS"}, "128k": {"verdict": "PASS"}})
    with pytest.raises(ValueError, match="unknown verdict"):
        H.combine_tier_verdicts({"16k": {"verdict": "MAYBE"}, "128k": {"verdict": "PASS"}})
    with pytest.raises(ValueError, match="unknown tier_status"):
        H.combine_tier_verdicts({"16k": {"verdict": "PASS", "tier_status": "weird"},
                                 "128k": {"verdict": "PASS"}})


# ---------------------------------------------------------------------------
# Plan section 2.7 rule 6 — finish() filenames, stamps, exit codes
# ---------------------------------------------------------------------------

_SMOKE_FINISH_KEYS = {
    "metric",  # the caller's payload key
    "verdict", "verdict_reason", "kill", "had_non_finite",
    "git_commit", "env", "elapsed_s",
}


def test_finish_smoke_writes_legacy_filename_and_unchanged_shape(tmp_path, monkeypatch):
    # Smoke keeps results/<test>.json EXACTLY as today: same filename and
    # the same key set (no tier stamp fields leak into smoke output).
    monkeypatch.setattr(H, "RESULTS", tmp_path)
    with pytest.raises(SystemExit) as excinfo:
        H.finish("k_shape", {"metric": 1.0}, "PASS", "all good")
    assert excinfo.value.code == 0
    assert (tmp_path / "k_shape.json").exists()
    assert not (tmp_path / "k_shape__smoke.json").exists()
    data = json.loads((tmp_path / "k_shape.json").read_text())
    assert set(data.keys()) == _SMOKE_FINISH_KEYS
    for tier_key in ("tier", "context_length", "tier_status", "extrapolated",
                     "data_rule", "n_eval", "overlap", "provenance"):
        assert tier_key not in data


def test_finish_non_smoke_writes_tier_filename_and_stamps(tmp_path, monkeypatch):
    # Any other tier writes results/<test>__<tier>.json with the tier
    # stamps from plan §2.2 / task 2.
    monkeypatch.setattr(H, "RESULTS", tmp_path)
    with pytest.raises(SystemExit) as excinfo:
        H.finish(
            "k_tier", {"metric": 1.0}, "PASS", "all good",
            tier="16k",
            data_rule=T.DATA_RULE_GUTENBERG_INBOOK,
            n_eval=2,
            overlap={"frac": 0.0},
            provenance={"source": "unit-test"},
        )
    assert excinfo.value.code == 0
    assert (tmp_path / "k_tier__16k.json").exists()
    assert not (tmp_path / "k_tier.json").exists()
    data = json.loads((tmp_path / "k_tier__16k.json").read_text())
    assert data["tier"] == "16k"
    assert data["context_length"] == T.TIERS["16k"].context_length == 16_384
    assert data["tier_status"] == "ok"
    assert data["extrapolated"] is False
    assert data["data_rule"] == T.DATA_RULE_GUTENBERG_INBOOK
    assert data["n_eval"] == 2
    assert data["overlap"] == {"frac": 0.0}
    assert data["provenance"] == {"source": "unit-test"}
    # The smoke-equivalent base keys are still present.
    assert data["verdict"] == "PASS"
    assert data["kill"] is False
    assert data["had_non_finite"] is False


def test_finish_non_smoke_defaults_n_eval_to_tiers_n_eval(tmp_path, monkeypatch):
    # n_eval=None falls back to the tier table constant (plan §2.4 rule 2).
    monkeypatch.setattr(H, "RESULTS", tmp_path)
    with pytest.raises(SystemExit):
        H.finish("k_neval", {"metric": 1.0}, "INCONCLUSIVE", "seeded once", tier="128k")
    data = json.loads((tmp_path / "k_neval__128k.json").read_text())
    assert data["n_eval"] == T.N_EVAL == 4
    assert data["context_length"] == 131_072


def test_finish_tier_that_did_not_run_cleanly_is_inconclusive_exit3(
    tmp_path, monkeypatch
):
    # §2.6 rule 5: timeout / oom / not_applicable / untrained -> the tier
    # result is INCONCLUSIVE and exit 3. Never crash, never write PASS —
    # even when the caller passed verdict="PASS".
    monkeypatch.setattr(H, "RESULTS", tmp_path)
    cases = [
        ("k_to", "timeout"),
        ("k_oom", "oom"),
        ("k_na", "not_applicable"),
        ("k_untrained", "untrained"),
    ]
    for name, status in cases:
        with pytest.raises(SystemExit) as excinfo:
            H.finish(name, {"metric": 1.0}, "PASS", "caller thought it passed",
                     tier="16k", tier_status=status)
        assert excinfo.value.code == 3, status
        data = json.loads((tmp_path / f"{name}__16k.json").read_text())
        assert data["verdict"] == "INCONCLUSIVE", status
        assert data["tier_status"] == status, status
        assert "did not run cleanly" in data["verdict_reason"], status


def test_finish_rejects_unknown_tier_or_status(tmp_path, monkeypatch):
    monkeypatch.setattr(H, "RESULTS", tmp_path)
    with pytest.raises(ValueError, match="unknown tier"):
        H.finish("k_bad", {"metric": 1.0}, "PASS", "x", tier="64k")
    with pytest.raises(ValueError, match="unknown tier_status"):
        H.finish("k_bad", {"metric": 1.0}, "PASS", "x", tier="16k",
                 tier_status="weird")


def test_smoke_only_exit_codes_are_todays_codes(tmp_path, monkeypatch):
    # Smoke-only runs keep today's exit codes (PASS 0, KILL 1,
    # INCONCLUSIVE 3) — the multi-tier exit-code rule only applies when
    # combine_tier_verdicts is used (plan §2.7 rule 6).
    monkeypatch.setattr(H, "RESULTS", tmp_path)
    expectations = [
        ("k_pass", "PASS", 0),
        ("k_kill", "KILL", 1),
        ("k_inc", "INCONCLUSIVE", 3),
    ]
    for name, verdict, code in expectations:
        with pytest.raises(SystemExit) as excinfo:
            H.finish(name, {"metric": 1.0}, verdict, "unit test")
        assert excinfo.value.code == code, verdict
        assert (tmp_path / f"{name}.json").exists()


def test_multi_tier_exit_code_is_production_verdict_code():
    # The multi-tier exit code equals the production-verdict exit code
    # (combine_tier_verdicts["exit_code"]), for all three verdicts.
    r = H.combine_tier_verdicts({"16k": {"verdict": "PASS"},
                                 "128k": {"verdict": "PASS"}})
    assert r["exit_code"] == H.EXIT["PASS"]
    r = H.combine_tier_verdicts({"16k": {"verdict": "KILL"},
                                 "128k": {"verdict": "INCONCLUSIVE"}})
    assert r["exit_code"] == H.EXIT["KILL"]
    r = H.combine_tier_verdicts({"16k": {"verdict": "PASS"},
                                 "128k": {"verdict": "INCONCLUSIVE"}})
    assert r["exit_code"] == H.EXIT["INCONCLUSIVE"]


def test_status_by_exit_unchanged_and_64_absent():
    # Hard constraint: STATUS_BY_EXIT keeps its exact contents and exit
    # code 64 (EX_USAGE) stays OUT of it, so a usage error can never be
    # misread as a verdict (plan §2.2 S4; the legacy 2 -> inconclusive
    # mapping at run_all.py stays as-is).
    assert RA.STATUS_BY_EXIT == {0: "passed", 1: "killed", 3: "inconclusive",
                                 2: "inconclusive"}
    assert 64 not in RA.STATUS_BY_EXIT


# ---------------------------------------------------------------------------
# Plan section 2.2 (S4) — run_all parse-time conflict check, exit 64
# ---------------------------------------------------------------------------

def test_conflict_check_fires_before_any_test_or_result_json(tmp_path, monkeypatch):
    # --smoke combined with a non-smoke tier must exit 64 AT PARSE TIME:
    # before any test runs (run_test sentinel proves it) and before any
    # result JSON is written (the redirected results dir stays empty).
    monkeypatch.setattr(RA, "Path", _redirected_path_factory(tmp_path))
    ran = []

    def sentinel_run_test(test_num):
        ran.append(test_num)
        raise AssertionError("run_test must not run on a usage error")

    monkeypatch.setattr(RA, "run_test", sentinel_run_test)
    monkeypatch.setattr(sys, "argv", ["run_all.py", "--smoke", "--tier", "16k"])
    monkeypatch.delenv("FALSIFICATION_TIER", raising=False)

    with pytest.raises(SystemExit) as excinfo:
        RA.main()
    assert excinfo.value.code == 64
    assert ran == []
    # No result file (not even the directory) was created anywhere.
    assert not (tmp_path / "redirected" / "results").exists()
    assert not (tmp_path / "redirected").exists()


def test_conflict_check_stderr_message(tmp_path, monkeypatch, capsys):
    # The usage error is printed to stderr before exiting 64.
    monkeypatch.setattr(RA, "Path", _redirected_path_factory(tmp_path))

    def must_not_run(test_num):
        raise AssertionError("run_test must not run on a usage error")

    monkeypatch.setattr(RA, "run_test", must_not_run)
    monkeypatch.setattr(sys, "argv", ["run_all.py", "--smoke", "--tier", "128k,1m"])
    monkeypatch.delenv("FALSIFICATION_TIER", raising=False)
    with pytest.raises(SystemExit) as excinfo:
        RA.main()
    assert excinfo.value.code == 64
    captured = capsys.readouterr()
    assert "usage error" in captured.err
    assert "--smoke" in captured.err


def test_unknown_tier_exits_64_at_parse_time(tmp_path, monkeypatch):
    # An unknown tier name is also a parse-time usage error with exit 64
    # (ValueError branch), before any test runs.
    monkeypatch.setattr(RA, "Path", _redirected_path_factory(tmp_path))
    ran = []
    monkeypatch.setattr(RA, "run_test",
                        lambda n: ran.append(n) or {"status": "passed"})
    monkeypatch.setattr(sys, "argv", ["run_all.py", "--tier", "bogus"])
    monkeypatch.delenv("FALSIFICATION_TIER", raising=False)
    with pytest.raises(SystemExit) as excinfo:
        RA.main()
    assert excinfo.value.code == 64
    assert ran == []


def test_compatible_tier_passes_check_and_sets_env(tmp_path, monkeypatch):
    # A non-conflicting --tier passes the parse-time check and the resolved
    # tier is delivered to in-process tests via FALSIFICATION_TIER (plan
    # §2.2 / M4). --only 999 matches no registered test, so the run loop
    # executes nothing and the suite exits 0.
    monkeypatch.setattr(RA, "Path", _redirected_path_factory(tmp_path))
    monkeypatch.setenv("FALSIFICATION_TIER", "smoke")  # restored by monkeypatch
    monkeypatch.setattr(sys, "argv", ["run_all.py", "--tier", "16k", "--only", "999"])
    with pytest.raises(SystemExit) as excinfo:
        RA.main()
    assert excinfo.value.code == 0
    assert os.environ["FALSIFICATION_TIER"] == "16k"
    # summary.json went to the redirected tmp dir, never the real results/.
    assert (tmp_path / "redirected" / "results" / "summary.json").exists()


def test_smoke_flag_without_tier_conflict(tmp_path, monkeypatch):
    # --smoke alone resolves to the smoke tier: no conflict.
    monkeypatch.setattr(RA, "Path", _redirected_path_factory(tmp_path))
    monkeypatch.setattr(RA, "run_test",
                        lambda n: (_ for _ in ()).throw(AssertionError("must not run")))
    monkeypatch.setattr(sys, "argv", ["run_all.py", "--smoke", "--only", "999"])
    monkeypatch.delenv("FALSIFICATION_TIER", raising=False)
    with pytest.raises(SystemExit) as excinfo:
        RA.main()
    assert excinfo.value.code == 0
    assert os.environ["FALSIFICATION_TIER"] == "smoke"


# ---------------------------------------------------------------------------
# Plan section 2.5 metric 4 (M4, N1, N2) — child-process peak-RSS runner
# ---------------------------------------------------------------------------

def test_run_phase_in_child_reports_peak_rss_in_bytes():
    # A trivial child runs, exits on its own, and the parent collects the
    # child's OWN RUSAGE_SELF ru_maxrss over the queue (N1: never
    # RUSAGE_CHILDREN), normalized to bytes with the unit recorded.
    result = RA.run_phase_in_child(time.sleep, (0.05,))
    assert result["tier_status"] == "ok"
    assert result["error"] is None
    assert isinstance(result["peak_rss_raw"], int)
    assert result["peak_rss_raw"] > 0
    assert isinstance(result["peak_rss_bytes"], int)
    assert result["peak_rss_bytes"] > 0
    # The unit recorded is the platform's raw unit, and normalization is
    # consistent with it (identity on macOS, x1024 elsewhere).
    assert result["rss_unit"] == RA._ru_maxrss_unit()
    expected = result["peak_rss_raw"] if sys.platform == "darwin" else result["peak_rss_raw"] * 1024
    assert result["peak_rss_bytes"] == expected
    assert result["exitcode"] == 0


def test_run_phase_in_child_sigkill_records_oom_not_crash():
    # N2: a child killed by a signal (OOM-killer style SIGKILL) raises
    # nothing in the parent. The runner records tier_status "oom" instead
    # of crashing (§2.6 rule 5), with no peak reported.
    killer = functools.partial(signal.raise_signal, signal.SIGKILL)
    result = RA.run_phase_in_child(killer)
    assert result["tier_status"] == "oom"
    assert result["peak_rss_bytes"] is None
    assert result["peak_rss_raw"] is None
    assert "signal" in result["error"]
    # The runner itself did not crash: combine_tier_verdicts folds the
    # "oom" tier into INCONCLUSIVE (the §2.7 edge rule).
    r = H.combine_tier_verdicts({
        "16k": {"verdict": "PASS", "tier_status": result["tier_status"]},
        "128k": {"verdict": "PASS"},
    })
    assert r["production_verdict"] == "INCONCLUSIVE"


def test_run_phase_in_child_timeout_records_timeout():
    # A child that exceeds its wall-clock limit is killed and recorded as
    # "timeout" (§2.6 rule 5), not as a crash. Kept fast on purpose.
    result = RA.run_phase_in_child(time.sleep, (30.0,), timeout_s=0.3)
    assert result["tier_status"] == "timeout"
    assert result["peak_rss_bytes"] is None
    assert "timeout" in result["error"]


def test_run_phase_in_child_reports_child_exception_as_error():
    # If the phase callable raises inside the child, the child still
    # reports its peak RSS and the exception text travels back as "error"
    # (tier_status stays "ok"; task 4 decides how a phase error maps to a
    # tier result). int("boom") is used because the spawn context needs a
    # picklable callable — a local def could not be sent to the child.
    result = RA.run_phase_in_child(functools.partial(int, "boom"))
    assert result["tier_status"] == "ok"
    assert result["peak_rss_bytes"] is not None
    assert result["error"] is not None
    assert "ValueError" in result["error"]


# ===========================================================================
# Issue #17 task 3a — memory/C tests declare smoke only (plan section 2.3)
# ===========================================================================
#
# The eight memory/C tests (K0, K1, K2, K11, K12, K13, K21, K22) declare
# TIERS = ("smoke",). A request for any other tier must produce a result
# with tier_status "not_applicable" and exit 3 (INCONCLUSIVE) — never 0.
# The requested tier arrives through the FALSIFICATION_TIER env variable
# (the delivery channel run_all sets, plan section 2.2), so the guard in
# each test reads the env.

_SMOKE_ONLY_MODULES = (
    "k0_memory_baseline",
    "k1_count_cap_decay",
    "k2_replay_vs_patch",
    "k11_zn_organs",
    "k12_count_decay_sweep",
    "k13_replay_text_patch",
    "k21_tagged_growth",
    "k22_doorkeeper",
)


def test_k0_not_applicable_exit3(tmp_path, monkeypatch):
    # Requesting 16k for K0 (a smoke-only test) must exit 3 with a result
    # whose tier_status is "not_applicable". The guard must fire before any
    # corpus or training work, so this test runs in well under a second.
    monkeypatch.setenv("FALSIFICATION_TIER", "16k")
    # Redirect the results the same way the task-2 tests do: finish()
    # writes through harness.RESULTS, and the Path factory keeps any stray
    # write out of the real falsification/results/ directory.
    monkeypatch.setattr(H, "RESULTS", tmp_path)
    import falsification.k0_memory_baseline as K0
    monkeypatch.setattr(K0, "Path", _redirected_path_factory(tmp_path))

    # Safety net: if the guard ever stops firing first, this sentinel makes
    # the test fail fast with a clear message instead of loading corpora.
    def _no_corpus(*args, **kwargs):
        raise AssertionError(
            "corpus loading must not run — the tier guard must fire first"
        )

    monkeypatch.setattr(K0, "load_corpus", _no_corpus)

    with pytest.raises(SystemExit) as excinfo:
        K0.main()
    assert excinfo.value.code == 3
    out = tmp_path / "k0_memory_baseline__16k.json"
    assert out.exists()
    data = json.loads(out.read_text())
    assert data["tier_status"] == "not_applicable"
    # Tier stamp: the first requested non-smoke tier, with its context
    # length from the tier table.
    assert data["tier"] == "16k"
    assert data["context_length"] == T.TIERS["16k"].context_length == 16_384
    assert data["verdict"] == "INCONCLUSIVE"


def test_smoke_only_tests_declare_smoke_tiers():
    # Each memory/C test declares TIERS = ("smoke",), and every declared
    # tier exists in falsification.tiers.TIERS. Imports are lazy (inside
    # the test) so one broken module fails this one test, not the file.
    import importlib
    for name in _SMOKE_ONLY_MODULES:
        mod = importlib.import_module(f"falsification.{name}")
        assert mod.TIERS == ("smoke",), name
        for tier in mod.TIERS:
            assert tier in T.TIERS, (name, tier)


# ===========================================================================
# Issue #17 task 3b — neural tests declare tiers (plan section 2.3, Task 3)
# ===========================================================================
#
# The remaining registered tests (K3, K4-big, K5-K10, K19, K20) now declare
# TIERS too. K4-big declares all four tiers as the registered suite
# reference and the #17 baseline (its --tier wiring lands in slice 3c);
# K20 declares all four with the 64-byte state reset KEPT (long tiers are
# throughput-only, plan 2.3). The other neural tests declare smoke only
# until a later issue adds a long-context variant. The memory/C eight are
# covered by test_smoke_only_tests_declare_smoke_tiers above — not
# duplicated here.

# Neural tests that declare smoke only in this slice (task 3b group 1).
_NEURAL_SMOKE_ONLY_MODULES = (
    "k3_integer_phase",
    "k5_surprise_routing",
    "k6_kerr_channels",
    "k7_z256_phases",
    "k8_rotational_fast_weight",
    "k9_spectral_genome",
    "k10_resonance_pruning",
    "k19_context_mixer",
)


def test_every_registered_test_declares_tiers():
    # Suite-wide declaration test (plan Task 3): walk the run_all registry
    # itself so the test follows whatever is registered, and assert every
    # module declares TIERS whose entries all exist in the tier table.
    # Imports are lazy (inside the loop) so one broken module fails this
    # one test, not the file. No registered module does corpus or training
    # work at import time (verified for this slice: module level is
    # constants, threshold-JSON reads and thread setup only).
    import importlib
    assert RA.TESTS, "run_all registry is empty — nothing to check"
    for num, name in RA.TESTS.items():
        mod = importlib.import_module(f"falsification.{name}")
        assert hasattr(mod, "TIERS"), f"{name} (registry #{num}) declares no TIERS"
        for tier in mod.TIERS:
            assert tier in T.TIERS, (name, tier)


def test_neural_smoke_only_tests_declare_smoke_tiers():
    # The task-3b group-1 neural tests declare exactly ("smoke",) — the
    # same shape the memory/C eight use (test above). K19 is in this
    # group on evidence: it has no per-64-byte state reset (see
    # test_k19_guard_or_declaration below).
    import importlib
    for name in _NEURAL_SMOKE_ONLY_MODULES:
        mod = importlib.import_module(f"falsification.{name}")
        assert mod.TIERS == ("smoke",), name
        for tier in mod.TIERS:
            assert tier in T.TIERS, (name, tier)


def test_k4_big_declares_all_four():
    # K4-big is the registered suite reference and the #17 baseline (plan
    # Task 3, N4): it declares all four tiers. Declaration only in this
    # slice — the --tier wiring lands in slice 3c.
    import falsification.k4_big_hybrid as K4B
    assert K4B.TIERS == ("smoke", "16k", "128k", "1m")


def test_k20_declares_state_reset_64():
    # Plan 2.3 decision: K20 resets its state every 64 bytes, so its long
    # tiers are declared throughput-only with the reset KEPT (removing it
    # would change model semantics and is out of #17 scope).
    import falsification.k20_spinor_core as K20
    assert K20.STATE_RESET == 64
    assert K20.LONG_TIER_MODE == "throughput_only_reset_kept"
    assert set(K20.TIERS) >= {"smoke", "16k", "128k", "1m"}
    for tier in K20.TIERS:
        assert tier in T.TIERS


def test_k19_guard_or_declaration():
    # Evidence-based decision (task 3b): k19_context_mixer.py has NO
    # per-64-byte state reset — grep 'reset' finds nothing in the module,
    # and its SEQ_LEN = 64 is a compute chunk length ("same as K4
    # training"), not a state boundary. So K19 takes the group-1
    # treatment: smoke only, no STATE_RESET / LONG_TIER_MODE constants.
    import falsification.k19_context_mixer as K19
    assert K19.TIERS == ("smoke",)
    assert not hasattr(K19, "STATE_RESET")
    assert not hasattr(K19, "LONG_TIER_MODE")


# ===========================================================================
# Slice 3c — K4-big long-tier wiring (plan §2.4 rule 6, §2.7)
# ===========================================================================
# These import falsification.k4_big_hybrid, which pulls in torch and sets
# thread affinity at import time; the import is cached, so the cost is paid
# once per session.

def test_count_training_windows_rule6_arithmetic():
    # Plan §2.4 rule 6: the declared 1 MiB net train at L = 16k / 128k / 1m
    # yields 63 / 7 / 0 windows (iterate_chunks starts from range(0, n-seq, seq)).
    import falsification.k4_big_hybrid as K4B
    assert K4B.count_training_windows(1024 * 1024, 16384) == 63
    assert K4B.count_training_windows(1024 * 1024, 131072) == 7
    assert K4B.count_training_windows(1024 * 1024, 1048576) == 0


def test_count_training_windows_edges():
    import falsification.k4_big_hybrid as K4B
    assert K4B.count_training_windows(64, 128) == 0    # n < seq
    assert K4B.count_training_windows(64, 64) == 0     # n == seq (no full window)
    assert K4B.count_training_windows(100, 64) == 1    # one full window + tail
    assert K4B.count_training_windows(0, 64) == 0
    with pytest.raises(ValueError):
        K4B.count_training_windows(100, 0)             # seq_len must be positive


def test_tier_in_book_split_is_in_book_and_right_size():
    # Plan §2.4 rule 1: long tiers use the in-book Gutenberg split, NOT the
    # smoke tail split. train = corpus[:1 MiB], test = the next N_EVAL*seq+1.
    import falsification.k4_big_hybrid as K4B
    corpus = bytes(range(256)) * 40000  # 10.24 MB synthetic corpus
    for seq in (16384, 131072):
        train, test = K4B.tier_in_book_split(corpus, seq)
        want_test = T.N_EVAL * seq + 1
        assert train == corpus[:K4B.NET_TRAIN_BYTES]
        assert test == corpus[K4B.NET_TRAIN_BYTES:K4B.NET_TRAIN_BYTES + want_test]
        assert len(test) == want_test


def test_tier_result_path_mirrors_finish():
    import falsification.k4_big_hybrid as K4B
    assert K4B._tier_result_path("smoke").name == "k4_big_hybrid.json"
    assert K4B._tier_result_path("16k").name == "k4_big_hybrid__16k.json"
    assert K4B._tier_result_path("128k").name == "k4_big_hybrid__128k.json"
    assert K4B._tier_result_path("1m").name == "k4_big_hybrid__1m.json"


def test_tier_entry_from_run_reads_written_json(tmp_path):
    # The written JSON is the source of truth for the verdict (the child's
    # finish() SystemExit is caught by run_all's worker, not the exit code).
    import falsification.k4_big_hybrid as K4B
    path = tmp_path / "k4_big_hybrid__16k.json"
    path.write_text('{"verdict": "PASS", "tier_status": "ok", "extrapolated": false}')
    report = {"tier_status": "ok", "exitcode": 0, "error": None}
    entry = K4B._tier_entry_from_run("16k", path, report)
    assert entry == {"verdict": "PASS", "tier_status": "ok", "extrapolated": False}


def test_tier_entry_from_run_no_json_uses_child_report(tmp_path):
    # No usable JSON -> the child died before finish() (OOM/timeout/crash):
    # INCONCLUSIVE with the child report's status (plan §2.6 rule 5).
    import falsification.k4_big_hybrid as K4B
    path = tmp_path / "k4_big_hybrid__1m.json"  # does not exist
    report = {"tier_status": "oom", "exitcode": -9, "error": "killed"}
    entry = K4B._tier_entry_from_run("1m", path, report)
    assert entry == {"verdict": "INCONCLUSIVE", "tier_status": "oom", "extrapolated": False}
    # A child that ran but wrote nothing is "not_applicable", not "ok".
    report_ok = {"tier_status": "ok", "exitcode": 0, "error": None}
    entry2 = K4B._tier_entry_from_run("16k", path, report_ok)
    assert entry2["tier_status"] == "not_applicable"
    assert entry2["verdict"] == "INCONCLUSIVE"


def test_run_tier_zero_window_guard_fires_before_corpus(monkeypatch):
    # Plan §2.4 rule 6 guard: 0 training windows -> INCONCLUSIVE "untrained",
    # with NO corpus work and NO quality number. The guard must fire BEFORE
    # load_corpus, so we make load_corpus explode if it is ever reached.
    import falsification.k4_big_hybrid as K4B

    def boom(*a, **k):
        raise AssertionError("load_corpus called before the 0-window guard")
    monkeypatch.setattr(K4B, "load_corpus", boom)

    captured = {}

    def fake_finish(name, payload, verdict, reason, **kw):
        captured.update({"name": name, "payload": payload, "verdict": verdict,
                         "reason": reason, **kw})
        raise SystemExit(3)  # finish() is NoReturn; mimic it
    monkeypatch.setattr(K4B, "finish", fake_finish)

    with pytest.raises(SystemExit):
        K4B._run_tier("1m")  # 1 MiB train at 1m -> 0 windows
    assert captured["verdict"] == "INCONCLUSIVE"
    assert captured["tier_status"] == "untrained"
    assert captured["tier"] == "1m"
    assert captured["payload"]["training_windows_at_seq_len"] == 0
    assert captured["payload"]["seq_len"] == 1048576
    assert captured["data_rule"] == T.DATA_RULE_GUTENBERG_INBOOK
    assert captured["n_eval"] == T.N_EVAL


def test_run_tier_smoke_recipe_length_extrapolation(monkeypatch):
    # R2b / review M6 (plan §2.4 rule 6b): the long-tier quality protocol is
    # the SMOKE RECIPE (train at SEQ_LEN) + LENGTH-EXTRAPOLATION (evaluate the
    # SAME in-memory model at L, no further training), plus the rule-6(a)
    # fixed-step throughput block. Heavy compute is mocked; this verifies the
    # WIRING + the provenance/finish stamps — not the numbers (R8's real run).
    import torch
    import falsification.k4_big_hybrid as K4B

    tiers = K4B._tiers
    seq_len_L = tiers.TIERS["16k"].context_length          # 16384
    n_seeds = len(K4B.SEEDS)

    # --- Minimal synthetic data; every heavy function is mocked below. ---
    monkeypatch.setattr(K4B, "load_corpus", lambda *a, **k: b"x" * 16)
    test_n = tiers.N_EVAL * seq_len_L + 1
    monkeypatch.setattr(K4B, "tier_in_book_split",
                        lambda corpus, sl: (b"\x00" * 2048, b"\x01" * (test_n + 8)))
    monkeypatch.setattr(K4B, "assert_split", lambda *a, **k: 0.0)
    monkeypatch.setattr(K4B, "overlap_fraction", lambda *a, **k: 0.0)
    monkeypatch.setattr(K4B, "memory_only_bpb", lambda mem, test: 3.0)
    monkeypatch.setattr(K4B, "precompute_mem_logits",
                        lambda mem, tokens: torch.zeros(tokens.shape[0], 256))
    # Model objects are constructed but never run (train/eval mocked), so a
    # bare object stands in for the d256/l3 config — keeps the test fast.
    monkeypatch.setattr(K4B, "create_standard_model", lambda: object())
    monkeypatch.setattr(K4B, "base_payload",
                        lambda *a, **k: {"test": "k4_big_hybrid"})

    train_calls, eval_calls, tp_calls = [], [], []

    def fake_train(model, tr, te, mtr, mte, seq_len=None):
        train_calls.append(seq_len)
        return {"bpb": 3.0, "tokens": 8, "avg_epoch_loss": 3.0, "train_s": 1.0,
                "optimizer_steps": 7, "seq_len": seq_len}
    monkeypatch.setattr(K4B, "train_and_eval", fake_train)

    def fake_eval(model, mem, te, sl):
        eval_calls.append(sl)
        return {"bpb": 2.5, "tokens": 8, "seq_len": sl}
    monkeypatch.setattr(K4B, "eval_at_length", fake_eval)

    def fake_tp(model, mem, tr, sl, *, warmup=1, steps=3):
        tp_calls.append(sl)
        return {"protocol": "fixed_step_train_throughput", "seq_len": sl,
                "warmup": warmup, "steps": steps, "median_step_s": 0.01,
                "spread_s": 0.001, "step_times_s": [0.01, 0.01, 0.01],
                "tok_s": 100.0, "quality_claim": False}
    monkeypatch.setattr(K4B, "train_throughput_at_length", fake_tp)

    needle_calls = []
    def fake_needle(model, mem, filler, seq_len, **kwargs):
        # R4 / review M1 (§2.5 metric 6): the needle probe is heavy compute;
        # mock it like the rest and verify it is WIRED (called once at L),
        # not its numbers — R8's real run produces those.
        needle_calls.append(seq_len)
        return {"gate": "continuous_paired_answer_bpb", "seq_len": seq_len,
                "n_pairs_per_depth": kwargs.get("n_pairs", 3), "n_samples": 9,
                "paired_bpb": 0.0, "recall": 0.0, "recall_wilson": [0.0, 0.0],
                "per_depth": {}}
    monkeypatch.setattr(K4B, "needle_recall_probe", fake_needle)

    captured = {}

    def fake_finish(name, payload, verdict, reason, **kw):
        captured.update({"name": name, "payload": payload, "verdict": verdict,
                         "reason": reason, **kw})
        raise SystemExit(3)  # finish() is NoReturn; mimic it
    monkeypatch.setattr(K4B, "finish", fake_finish)

    with pytest.raises(SystemExit):
        K4B._run_tier("16k")

    # (1) QUALITY trains at the SMOKE length (SEQ_LEN), never at L.
    assert len(train_calls) == 2 * n_seeds
    assert all(sl == K4B.SEQ_LEN for sl in train_calls), \
        f"smoke training must use SEQ_LEN={K4B.SEQ_LEN}, got {train_calls}"
    # (2) LENGTH-EXTRAPOLATION evaluates the same model at L (no training).
    assert len(eval_calls) == 2 * n_seeds
    assert all(sl == seq_len_L for sl in eval_calls), \
        f"eval-at-L must use L={seq_len_L}, got {eval_calls}"
    # (3) Rule-6(a) throughput ran once, at L.
    assert tp_calls == [seq_len_L]

    # (4) Provenance + finish stamps (plan §2.4 rule 6b).
    prov = captured["provenance"]
    assert prov["protocol"] == "quality_smoke_length_extrapolation"
    assert prov["trained_at"] == K4B.SEQ_LEN
    assert prov["smoke_seq_len"] == K4B.SEQ_LEN
    assert prov["extrapolated_length"] is True
    assert prov["seq_len"] == seq_len_L
    assert captured["extrapolated"] is True
    assert captured["tier_status"] == "ok"
    assert captured["tier"] == "16k"
    # (5) Payload carries the rule-6(a) throughput block (quality_claim False).
    tp = captured["payload"]["train_throughput"]
    assert tp["quality_claim"] is False
    assert tp["tok_s"] == 100.0
    # (6) R4 / review M1: the needle probe (§2.5 metric 6) is WIRED — it ran
    # once at L and its result is in the payload. Its numbers are R8's concern.
    assert needle_calls == [seq_len_L], \
        f"needle probe must run once at L={seq_len_L}, got {needle_calls}"
    nd = captured["payload"]["needle"]
    assert nd["gate"] == "continuous_paired_answer_bpb"
    assert nd["seq_len"] == seq_len_L


def test_main_dispatch_smoke_single_long_and_multi(monkeypatch):
    # main() routing: ["smoke"] -> _run_smoke in-process; a single long tier
    # -> one child + exit with that tier's code; 2+ tiers -> _run_multi_tier.
    # Budget kwargs (R1/M4, plan §2.6 rule 4) flow through to the child and
    # multi-tier calls; absent flags leave them None so the per-tier default
    # (measured baseline x multiple) applies inside _run_one_tier_child.
    import falsification.k4_big_hybrid as K4B

    calls = []
    monkeypatch.setattr(K4B, "_run_smoke", lambda: calls.append("smoke"))
    monkeypatch.setattr(
        K4B, "_run_one_tier_child",
        lambda t, time_budget_s=None, rss_limit_bytes=None: (
            calls.append(("child", t, time_budget_s, rss_limit_bytes)),
            {"verdict": "PASS", "tier_status": "ok", "extrapolated": False})[1])
    monkeypatch.setattr(
        K4B, "_run_multi_tier",
        lambda req, time_budget_s=None, rss_limit_bytes=None:
            calls.append(("multi", req, time_budget_s, rss_limit_bytes)))

    def fake_exit(code):
        raise SystemExit(code)
    monkeypatch.setattr(K4B.sys, "exit", fake_exit)
    monkeypatch.setenv("FALSIFICATION_TIER", "")

    # smoke-only -> in-process _run_smoke, no child, no exit
    sys.argv = ["k4_big_hybrid.py"]
    K4B.main()
    assert calls == ["smoke"]

    # single long tier -> one child, then exit with that tier's verdict code.
    # No budget flags -> both budgets are None (per-tier default applies).
    calls.clear()
    sys.argv = ["k4_big_hybrid.py", "--tier", "16k"]
    with pytest.raises(SystemExit) as ei:
        K4B.main()
    assert ei.value.code == 0  # PASS -> EXIT 0
    assert calls == [("child", "16k", None, None)]

    # single long tier WITH budget flags -> the overrides flow to the child
    calls.clear()
    sys.argv = ["k4_big_hybrid.py", "--tier", "16k",
                "--time-budget-s", "42.5", "--rss-limit-bytes", "1024"]
    with pytest.raises(SystemExit) as ei:
        K4B.main()
    assert ei.value.code == 0
    assert calls == [("child", "16k", 42.5, 1024)]

    # multi-tier -> _run_multi_tier with the de-duplicated list + budgets
    calls.clear()
    sys.argv = ["k4_big_hybrid.py", "--tier", "16k,128k,1m"]
    K4B.main()
    assert calls == [("multi", ["16k", "128k", "1m"], None, None)]

    # multi-tier WITH budget flags -> the overrides flow through
    calls.clear()
    sys.argv = ["k4_big_hybrid.py", "--tier", "16k,128k",
                "--time-budget-s", "99", "--rss-limit-bytes", "2048"]
    K4B.main()
    assert calls == [("multi", ["16k", "128k"], 99.0, 2048)]


def test_main_cli_wins_over_env_and_unknown_tier_exits_2(monkeypatch):
    import falsification.k4_big_hybrid as K4B
    # CLI wins over FALSIFICATION_TIER (plan §2.2)
    assert T.resolve_tier("128k", "smoke") == "128k"
    # unknown tier -> argparse usage error (exit 2), before any run
    monkeypatch.setenv("FALSIFICATION_TIER", "smoke")
    sys.argv = ["k4_big_hybrid.py", "--tier", "bogus"]
    with pytest.raises(SystemExit) as ei:
        K4B.main()
    assert ei.value.code == 2


# ===========================================================================
# R1 (M4) — per-tier budgets + parent-written failure record
# (plan §2.6 rules 4-5; review item M4 on PR #50)
# ===========================================================================
# The long-tier runner must (a) bound each tier's wall time and memory with a
# recorded multiple of the measured baseline, (b) pass that bound to the child
# as a real timeout, and (c) persist an INCONCLUSIVE record when the child
# dies — the stale result file is deleted before the spawn, so a dead child
# would otherwise leave NO file. The smoke tier is excluded from (b)/(c) so
# the committed smoke baseline can never be clobbered.

def test_tier_budget_defaults_from_measured_baseline():
    # §2.6 rule 4: budget = recorded multiple x the tier's measured baseline.
    # Baselines are the issue-#7-gate K4-big ladder run on the reference
    # machine, verified against the result JSONs (elapsed_s) and the research
    # log (peak RSS): 16k = 285.5 s / 2317 MiB, 128k = 488.1 s / 7377 MiB.
    # Pin them so a silent change forces re-verification.
    import falsification.tiers as T
    mib = 1024 * 1024
    assert T.TIME_BUDGET_MULTIPLIER == 4.0
    assert T.RSS_LIMIT_MULTIPLIER == 2.0
    assert T.TIER_BASELINE_WALL_S == {"16k": 285.5, "128k": 488.1}
    assert T.TIER_BASELINE_RSS_BYTES == {"16k": 2317 * mib, "128k": 7377 * mib}
    # budget = multiple x baseline, per tier
    assert T.tier_time_budget_s("16k") == 4.0 * 285.5
    assert T.tier_time_budget_s("128k") == 4.0 * 488.1
    assert T.tier_rss_limit_bytes("16k") == int(2.0 * 2317 * mib)
    assert T.tier_rss_limit_bytes("128k") == int(2.0 * 7377 * mib)
    # 1m has no measured baseline yet -> falls back to the largest (128k).
    assert T.tier_time_budget_s("1m") == 4.0 * 488.1
    assert T.tier_rss_limit_bytes("1m") == int(2.0 * 7377 * mib)


def test_tier_budget_overrides_win():
    # The CLI flags (--time-budget-s / --rss-limit-bytes) override defaults.
    import falsification.tiers as T
    assert T.tier_time_budget_s("16k", override=12.5) == 12.5
    assert T.tier_time_budget_s("1m", override=7.0) == 7.0
    assert T.tier_rss_limit_bytes("128k", override=4096) == 4096


def test_write_tier_failure_persists_inconclusive_record(tmp_path):
    # §2.6 rule 5: a tier whose child died is written INCONCLUSIVE with the
    # child's tier_status, plus the budget record (M4).
    import json
    import falsification.harness as H
    import falsification.tiers as T
    path = tmp_path / "k4_big_hybrid__16k.json"
    report = {"tier_status": "timeout", "peak_rss_bytes": 123,
              "exitcode": -9, "error": "child exceeded timeout"}
    out = H.write_tier_failure(
        "k4_big_hybrid", "16k", "timeout", "child exceeded timeout",
        path=path, data_rule=T.DATA_RULE_GUTENBERG_INBOOK, n_eval=T.N_EVAL,
        budget={"time_budget_s": 1142.0,
                "rss_limit_bytes": 2 * 2317 * 1024 * 1024,
                "time_budget_multiplier": T.TIME_BUDGET_MULTIPLIER},
        report=report)
    assert out == path
    data = json.loads(path.read_text())
    assert data["verdict"] == "INCONCLUSIVE"
    assert data["tier_status"] == "timeout"
    assert data["tier"] == "16k"
    assert data["tier_request"] == "16k"
    assert data["context_length"] == T.TIERS["16k"].context_length
    assert data["extrapolated"] is False
    assert data["kill"] is False
    assert data["had_non_finite"] is False
    assert data["data_rule"] == T.DATA_RULE_GUTENBERG_INBOOK
    assert data["n_eval"] == T.N_EVAL
    assert data["budget"]["time_budget_s"] == 1142.0
    assert data["peak_rss_bytes"] == 123
    assert data["child_exitcode"] == -9
    assert "timeout" in data["verdict_reason"]


def test_write_tier_failure_validates_tier_and_status(tmp_path):
    import falsification.harness as H
    with pytest.raises(ValueError):
        H.write_tier_failure("k4_big_hybrid", "bogus", "timeout", "x",
                             path=tmp_path / "x.json")
    with pytest.raises(ValueError):
        H.write_tier_failure("k4_big_hybrid", "16k", "bogus_status", "x",
                             path=tmp_path / "x.json")


def test_failure_record_round_trips_to_inconclusive_in_combine(tmp_path):
    # The written failure JSON is the source of truth: read it back and fold
    # it through combine_tier_verdicts -> INCONCLUSIVE (the exit-3 path).
    import json
    import falsification.harness as H
    H.write_tier_failure("k4_big_hybrid", "16k", "timeout", "t",
                         path=tmp_path / "a.json")
    H.write_tier_failure("k4_big_hybrid", "128k", "oom", "m",
                         path=tmp_path / "b.json")
    entries = {}
    for p in (tmp_path / "a.json", tmp_path / "b.json"):
        d = json.loads(p.read_text())
        entries[d["tier"]] = {"verdict": d["verdict"],
                              "tier_status": d["tier_status"],
                              "extrapolated": d["extrapolated"]}
    r = H.combine_tier_verdicts(entries)
    assert r["production_verdict"] == "INCONCLUSIVE"
    assert r["exit_code"] == H.EXIT["INCONCLUSIVE"]
    assert r["effective"] == {"16k": "INCONCLUSIVE", "128k": "INCONCLUSIVE"}


def test_run_one_tier_child_enforces_timeout_and_writes_failure_record(
        tmp_path, monkeypatch):
    # M4 core fix: a long tier that blows its time budget is killed (the
    # timeout is passed to run_phase_in_child) and the PARENT persists the
    # INCONCLUSIVE record — the stale file was deleted before the spawn, so
    # nothing would otherwise remain.
    import json
    import falsification.k4_big_hybrid as K4B
    fake_path = tmp_path / "k4_big_hybrid__16k.json"
    monkeypatch.setattr(K4B, "_tier_result_path", lambda tier: fake_path)
    captured = {}

    def spy(fn, args=(), timeout_s=None):
        captured["timeout_s"] = timeout_s
        # Child timed out and wrote no result file.
        return {"tier_status": "timeout", "peak_rss_bytes": None,
                "exitcode": -9, "error": "child exceeded timeout"}

    monkeypatch.setattr(K4B, "run_phase_in_child", spy)
    entry = K4B._run_one_tier_child("16k")
    budget_s = K4B._tiers.tier_time_budget_s("16k")
    # The per-tier time budget was enforced as the child timeout.
    assert captured["timeout_s"] == budget_s
    # The parent wrote the failure record (the delete-then-no-rewrite fix).
    assert fake_path.exists()
    data = json.loads(fake_path.read_text())
    assert data["verdict"] == "INCONCLUSIVE"
    assert data["tier_status"] == "timeout"
    assert data["budget"]["time_budget_s"] == budget_s
    assert data["budget"]["time_budget_multiplier"] == K4B._tiers.TIME_BUDGET_MULTIPLIER
    assert data["budget"]["time_budget_overridden"] is False
    # The combine entry reflects the failure.
    assert entry["verdict"] == "INCONCLUSIVE"
    assert entry["tier_status"] == "timeout"


def test_run_one_tier_child_smoke_writes_no_failure_record(tmp_path, monkeypatch):
    # Smoke guard: a failure write for smoke would clobber the committed
    # baseline (results/k4_big_hybrid.json), so smoke never gets one — and
    # never gets a timeout (today's exact behaviour).
    import falsification.k4_big_hybrid as K4B
    fake_path = tmp_path / "k4_big_hybrid.json"  # the smoke result path
    monkeypatch.setattr(K4B, "_tier_result_path", lambda tier: fake_path)
    captured = {}

    def spy(fn, args=(), timeout_s=None):
        captured["timeout_s"] = timeout_s
        return {"tier_status": "ok", "peak_rss_bytes": None,
                "exitcode": 0, "error": None}

    monkeypatch.setattr(K4B, "run_phase_in_child", spy)
    entry = K4B._run_one_tier_child("smoke")
    # No timeout for smoke, and no failure file written.
    assert captured["timeout_s"] is None
    assert not fake_path.exists()
    # No file -> _tier_entry_from_run maps the clean-but-fileless child to
    # not_applicable / INCONCLUSIVE (unchanged behaviour).
    assert entry["verdict"] == "INCONCLUSIVE"
    assert entry["tier_status"] == "not_applicable"


# ===========================================================================
# Slice 4a — long-context metrics foundation (plan §2.5, Task 4)
# ===========================================================================
# Pure, model-independent pieces: position-bucket bpb + join-offset exclusion,
# the timing-hygiene repeat wrapper, and the non-smoke gate.

def test_position_buckets_match_plan_spec():
    # §2.5 metric 5 bucket list, verbatim, in bytes.
    import falsification.longctx_metrics as LCM
    assert LCM.POSITION_BUCKETS == (
        (0, 64), (64, 1024), (1024, 4096), (4096, 16384), (16384, 32768),
        (32768, 65536), (65536, 131072), (131072, 262144), (262144, 524288),
        (524288, 1048576),
    )
    assert LCM.JOIN_EXCLUSION_BYTES == 64
    assert LCM.BUCKET_BPB_SCOPE == "no-degradation-only"


def test_buckets_for_tier_uses_only_buckets_inside_length():
    import falsification.longctx_metrics as LCM
    # 16k tier -> [0,64) [64,1K) [1K,4K) [4K,16K); the next starts at 16384.
    assert LCM.buckets_for_tier(16384) == [
        (0, 64), (64, 1024), (1024, 4096), (4096, 16384),
    ]
    # 128k tier -> 7 buckets (start < 131072).
    assert len(LCM.buckets_for_tier(131072)) == 7
    # 1m tier -> all 10.
    assert len(LCM.buckets_for_tier(1048576)) == 10


def test_metrics_enabled_gate_smoke():
    # smoke stays bit-identical -> no metric executes there; every other tier runs.
    import falsification.longctx_metrics as LCM
    assert LCM.metrics_enabled("smoke") is False
    for tier in ("16k", "128k", "1m"):
        assert LCM.metrics_enabled(tier) is True


def test_join_excluded_mask_marks_sixty_four_bytes_and_clips():
    import falsification.longctx_metrics as LCM
    mask = LCM.join_excluded_mask(10, [2])  # exclude [2, 66) clipped to [2, 10)
    assert mask == [False, False] + [True] * 8
    # negative offset ignored; offset past the end contributes nothing
    assert LCM.join_excluded_mask(4, [-5]) == [False] * 4
    assert LCM.join_excluded_mask(4, [99]) == [False] * 4
    assert LCM.join_excluded_mask(0, [0]) == []


def test_bucket_bpb_mean_per_bucket():
    import falsification.longctx_metrics as LCM
    seq_len = 16384
    values = [1.0] * 64 + [2.0] * (seq_len - 64)
    out = LCM.bucket_bpb(values, seq_len)
    assert out["[0,64)"] == {"mean_bpb": 1.0, "n": 64}
    assert out["[64,1024)"]["mean_bpb"] == 2.0
    assert out["[64,1024)"]["n"] == 1024 - 64


def test_bucket_bpb_excludes_join_region():
    import falsification.longctx_metrics as LCM
    # join at offset 2 with the 64-byte exclusion swallows positions 2..9.
    values = [1.0] * 10
    out = LCM.bucket_bpb(values, 10, join_offsets=[2])
    assert out["[0,64)"] == {"mean_bpb": 1.0, "n": 2}  # only positions 0,1 scored


def test_bucket_bpb_ignores_positions_past_seq_len():
    import falsification.longctx_metrics as LCM
    values = [1.0] * 20
    out = LCM.bucket_bpb(values, 10)  # seq_len=10 -> only positions 0..9
    assert out["[0,64)"]["n"] == 10


def test_bucket_bpb_uses_distinct_values_to_prove_exclusion():
    import falsification.longctx_metrics as LCM
    # positions 100..163 carry a spiked bpb; a join at 100 must drop them.
    values = [2.0] * 1024
    for p in range(100, 164):
        values[p] = 10.0
    out = LCM.bucket_bpb(values, 1024, join_offsets=[100])
    assert out["[64,1024)"]["mean_bpb"] == 2.0  # spike excluded
    # without the join the spike would raise the mean
    out_nojoin = LCM.bucket_bpb(values, 1024)
    assert out_nojoin["[64,1024)"]["mean_bpb"] > 2.0


def test_timed_repeats_warmup_and_repeat_count():
    import falsification.longctx_metrics as LCM
    calls = []
    res = LCM.timed_repeats(lambda: calls.append(1), warmup=2, repeats=3)
    assert len(calls) == 2 + 3          # warm-up is untimed but still runs
    assert res["repeats"] == 3
    assert res["warmup"] == 2
    assert len(res["times_s"]) == 3
    assert res["spread_s"] >= 0.0
    assert min(res["times_s"]) <= res["median_s"] <= max(res["times_s"])


def test_timed_repeats_rejects_fewer_than_three():
    import falsification.longctx_metrics as LCM
    with pytest.raises(ValueError):
        LCM.timed_repeats(lambda: None, repeats=2)


def test_timed_repeats_median_and_spread_are_exact(monkeypatch):
    # Drive perf_counter with a fixed sequence so median/spread are exact.
    import falsification.longctx_metrics as LCM
    seq = iter([0.0, 2.0, 1.0, 4.0, 3.0, 7.0])  # 3 timed pairs -> [2, 3, 4]
    monkeypatch.setattr(LCM.time, "perf_counter", lambda: next(seq))
    res = LCM.timed_repeats(lambda: None, warmup=0, repeats=3)
    assert res["times_s"] == [2.0, 3.0, 4.0]
    assert res["median_s"] == 3.0
    assert res["spread_s"] == 2.0


# ===========================================================================
# Slice 4b — long-context environment stamp (plan §2.5 metric 7, §2.9 S1, N5)
# ===========================================================================
# The provenance block a long-tier result must carry on top of log_env():
# position-encoding policy, extrapolation flag, and the decode-path blob SHA.

def test_extrapolation_flag():
    import falsification.longctx_metrics as LCM
    assert LCM.extrapolation_flag(65536, 131072) is True    # eval past trained
    assert LCM.extrapolation_flag(131072, 131072) is False  # equal
    assert LCM.extrapolation_flag(131072, 16384) is False   # shorter


def test_longctx_env_stamp_production_config():
    import falsification.longctx_metrics as LCM
    stamp = LCM.longctx_env_stamp(
        tier="128k", eval_L=131072, trained_at=65536,
        rope_base=262144, rope_scaling="none",
        data_rule="gutenberg_inbook", n_rounds=2,
        decode_path="default", infer_sha="a" * 40,
    )
    assert stamp == {
        "tier": "128k",
        "eval_L": 131072,
        "trained_at": 65536,
        "extrapolated": True,
        "rope_base": 262144,
        "rope_scaling": "none",
        "data_rule": "gutenberg_inbook",
        "n_rounds": 2,
        "decode_path": "default",
        "infer_blob_sha": "a" * 40,
    }


def test_longctx_env_stamp_not_extrapolated_when_equal():
    import falsification.longctx_metrics as LCM
    stamp = LCM.longctx_env_stamp(
        tier="16k", eval_L=16384, trained_at=16384, rope_base=262144,
        rope_scaling=None, data_rule="gutenberg_tail", n_rounds=1,
        decode_path="default",
    )
    assert stamp["extrapolated"] is False
    assert stamp["rope_scaling"] is None      # None is allowed (not applicable)
    assert stamp["infer_blob_sha"] is None    # optional, defaults to None


def test_longctx_env_stamp_rejects_unknown_scaling_policy():
    import falsification.longctx_metrics as LCM
    with pytest.raises(ValueError):
        LCM.longctx_env_stamp(
            tier="1m", eval_L=1048576, trained_at=65536, rope_base=262144,
            rope_scaling="Bogus", data_rule="x", n_rounds=1,
            decode_path="default",
        )
    # every declared policy is accepted
    for pol in LCM.ROPE_SCALING_POLICIES:
        s = LCM.longctx_env_stamp(
            tier="1m", eval_L=1048576, trained_at=65536, rope_base=262144,
            rope_scaling=pol, data_rule="x", n_rounds=1, decode_path="default",
        )
        assert s["rope_scaling"] == pol


def test_infer_blob_sha_is_40_hex_and_matches_git():
    import subprocess
    from pathlib import Path
    import falsification.longctx_metrics as LCM
    infer_py = str(Path(_REPO_ROOT) / "tinylab" / "infer.py")
    sha = LCM.infer_blob_sha(infer_py)
    assert len(sha) == 40
    assert all(c in "0123456789abcdef" for c in sha)
    # cross-check: the wrapper must return exactly what git hash-object reports
    direct = subprocess.run(
        ["git", "hash-object", infer_py],
        capture_output=True, text=True, check=True,
    ).stdout.strip()
    assert sha == direct


# ===========================================================================
# Issue #17 task 4c — N2 decode-path wrapper (plan section 2.5 metric 3, N2)
# ===========================================================================
#
# Each decode path runs in a child-process runner. run_decode_path maps that
# child result onto the metric-3 path_status contract so an OOM kill, an
# in-process exception, or a timeout is RECORDED, never a tier crash. The pure
# mapper (decode_path_status) is tested on mock child results; the integration
# (run_decode_path) is tested against real spawned children using the same
# picklable callables as the metric-4 RSS tests above.

def test_decode_path_status_ok():
    import falsification.longctx_metrics as LCM
    out = LCM.decode_path_status({"tier_status": "ok", "error": None, "exitcode": 0})
    assert out["path_status"] == "ok"
    assert out["signal"] is None
    assert out["error"] is None
    assert out["issue_link"] is None


def test_decode_path_status_error_carries_issue_link():
    # In-process exception in the child: tier_status stays "ok" but the child
    # reported an error. path_status becomes "error" with the text + #18 link.
    import falsification.longctx_metrics as LCM
    out = LCM.decode_path_status({
        "tier_status": "ok",
        "error": "ValueError: decode boom",
        "exitcode": 0,
    })
    assert out["path_status"] == "error"
    assert out["error"] == "ValueError: decode boom"
    assert out["issue_link"] == "#18"


def test_decode_path_status_signal_names_the_signal():
    # Signal death (OOM-killer style): negative exit code -> path_status
    # "signal" plus the signal name (N2: no exception reaches the parent).
    import falsification.longctx_metrics as LCM
    out = LCM.decode_path_status({
        "tier_status": "oom",
        "error": "child killed by signal 9",
        "exitcode": -9,
    })
    assert out["path_status"] == "signal"
    assert out["signal"] == "SIGKILL"
    assert out["issue_link"] is None


def test_decode_path_status_timeout():
    import falsification.longctx_metrics as LCM
    out = LCM.decode_path_status({
        "tier_status": "timeout",
        "error": "child exceeded timeout of 0.3s and was killed",
        "exitcode": None,
    })
    assert out["path_status"] == "timeout"
    assert out["issue_link"] is None


def test_decode_path_status_honors_custom_issue_link():
    import falsification.longctx_metrics as LCM
    out = LCM.decode_path_status(
        {"tier_status": "ok", "error": "RuntimeError: x", "exitcode": 0},
        issue_link="#99",
    )
    assert out["path_status"] == "error"
    assert out["issue_link"] == "#99"


def test_run_decode_path_error_path_writes_status_error():
    # THE task-4 decode-wrapper test: a decode callable that raises inside the
    # child must yield path_status "error" with the exception text and the #18
    # link — not a crash. int("boom") is picklable (a local def is not).
    import falsification.longctx_metrics as LCM
    result = LCM.run_decode_path(functools.partial(int, "boom"))
    assert result["path_status"] == "error"
    assert "ValueError" in result["error"]
    assert "boom" in result["error"]
    assert result["issue_link"] == "#18"
    # the child still reported its own peak RSS (metric 4 passes through)
    assert result["peak_rss_bytes"] is not None


def test_run_decode_path_signal_path_is_recorded_not_raised():
    # A child killed by SIGKILL (OOM style) is recorded as path_status
    # "signal"; run_decode_path itself does not raise.
    import falsification.longctx_metrics as LCM
    killer = functools.partial(signal.raise_signal, signal.SIGKILL)
    result = LCM.run_decode_path(killer)
    assert result["path_status"] == "signal"
    assert result["signal"] == "SIGKILL"


def test_run_decode_path_ok_path():
    # A clean child yields path_status "ok" and passes the peak RSS through.
    import falsification.longctx_metrics as LCM
    result = LCM.run_decode_path(time.sleep, (0.01,))
    assert result["path_status"] == "ok"
    assert result["peak_rss_bytes"] is not None
    assert result["exitcode"] == 0


# ===========================================================================
# Issue #17 task 4d — multi-key needle / NIAH probe pieces (plan §2.5 metric 6,
# M5). Pure, model-independent: needle depths, passkey generation, the
# continuous paired answer-byte bpb gate, the Wilson interval for the secondary
# recall number, and the positive / negative control constants.
# ===========================================================================


def test_needle_depths_are_ten_fifty_ninety():
    import falsification.longctx_metrics as LCM
    # floor(0.10/0.50/0.90 * 16384) = 1638 / 8192 / 14745.
    assert LCM.needle_depths(16384) == (1638, 8192, 14745)


def test_needle_depths_scale_with_seq_len():
    import falsification.longctx_metrics as LCM
    assert LCM.needle_depths(1000) == (100, 500, 900)
    assert LCM.needle_depths(1048576)[0] == 104857  # floor(0.10 * 1M)


def test_needle_depths_rejects_non_positive():
    import falsification.longctx_metrics as LCM
    with pytest.raises(ValueError):
        LCM.needle_depths(0)
    with pytest.raises(ValueError):
        LCM.needle_depths(-5)


def test_generate_passkeys_distinct_and_sized():
    import random
    import falsification.longctx_metrics as LCM
    keys = LCM.generate_passkeys(8, random.Random(42))
    assert len(keys) == 8
    assert all(len(k) == LCM.NEEDLE_PASSKEY_BYTES for k in keys)
    assert len(set(keys)) == 8  # all distinct


def test_generate_passkeys_reproducible_with_seed():
    import random
    import falsification.longctx_metrics as LCM
    a = LCM.generate_passkeys(4, random.Random(7))
    b = LCM.generate_passkeys(4, random.Random(7))
    assert a == b


def test_generate_passkeys_default_rng_works():
    import falsification.longctx_metrics as LCM
    keys = LCM.generate_passkeys(3)  # no rng -> uses a fresh Random
    assert len(keys) == 3
    assert all(len(k) == LCM.NEEDLE_PASSKEY_BYTES for k in keys)


def test_generate_passkeys_rejects_empty():
    import falsification.longctx_metrics as LCM
    with pytest.raises(ValueError):
        LCM.generate_passkeys(0)


def test_paired_answer_bpb_null_is_zero():
    # No long-range recall -> true and wrong-key arms score identically -> 0.
    import falsification.longctx_metrics as LCM
    assert LCM.paired_answer_bpb(2.5, 2.5) == 0.0


def test_paired_answer_bpb_recall_is_negative():
    # A model that recalls the true passkey scores it lower -> negative gate.
    import falsification.longctx_metrics as LCM
    assert LCM.paired_answer_bpb(1.0, 3.0) == -2.0


def test_wilson_interval_matches_spec_at_zero_twelve():
    # Plan §2.5 metric 6: "Wilson 95% upper bound ~= 0.24 at 0/12" — the fact
    # that forced the redesign from binary recall to a continuous metric (M5).
    import falsification.longctx_metrics as LCM
    lower, upper = LCM.wilson_interval(0, 12)
    assert lower == pytest.approx(0.0, abs=1e-9)
    assert 0.24 < upper < 0.25


def test_wilson_interval_centered_near_half():
    import falsification.longctx_metrics as LCM
    lower, upper = LCM.wilson_interval(5, 10)
    assert lower < 0.5 < upper
    assert (lower + upper) / 2 == pytest.approx(0.5, abs=0.02)


def test_wilson_interval_bounds_are_valid():
    import falsification.longctx_metrics as LCM
    for k, n in [(0, 5), (3, 5), (5, 5)]:
        lower, upper = LCM.wilson_interval(k, n)
        assert 0.0 <= lower <= upper <= 1.0


def test_wilson_interval_rejects_bad_input():
    import falsification.longctx_metrics as LCM
    with pytest.raises(ValueError):
        LCM.wilson_interval(0, 0)
    with pytest.raises(ValueError):
        LCM.wilson_interval(6, 5)  # successes > n


def test_needle_control_constants():
    import falsification.longctx_metrics as LCM
    # Positive control: needle inside the receptive window (32 B before cue).
    assert LCM.NEEDLE_POSITIVE_CONTROL_OFFSET == 32
    # Negative control (N4): K4-big receptive field = 3 SWA layers x 64 = 192 B.
    assert LCM.K4_BIG_RECEPTIVE_FIELD_BYTES == 192
    # A 10%-depth needle at 16k is 1638 B out — beyond K4-big's 192-byte reach
    # by construction, which is why K4-big is the declared expected-null control.
    assert LCM.needle_depths(16384)[0] > LCM.K4_BIG_RECEPTIVE_FIELD_BYTES


# ===========================================================================
# Issue #17 task 4e — generic prefill / decode throughput timers (plan §2.5
# metrics 2 & 3, timing-hygiene rule #11, S2). The timers wrap ONE model-work
# callable in the warm-up + >=3 timed-repeat protocol and convert median
# seconds to tok/s; the timed region excludes diagnostics. Tested with a fixed
# perf_counter so median / spread / tok/s are exact.
# ===========================================================================


def test_time_prefill_tok_s_and_hygiene(monkeypatch):
    import falsification.longctx_metrics as LCM
    # Warm-up untimed, then 3 timed forward passes; fixed clock -> [1, 2, 3].
    seq = iter([0.0, 1.0, 1.0, 3.0, 2.0, 5.0])
    monkeypatch.setattr(LCM.time, "perf_counter", lambda: next(seq))
    calls = []
    res = LCM.time_prefill(lambda: calls.append(1), n_tokens=16384, warmup=1, repeats=3)
    assert len(calls) == 1 + 3            # warm-up runs but is untimed
    assert res["metric"] == "prefill"
    assert res["median_s"] == 2.0         # median([1, 2, 3])
    assert res["spread_s"] == 2.0         # 3 - 1
    assert res["tok_s"] == 8192.0         # 16384 / 2


def test_decode_timer_excludes_diagnostics(monkeypatch):
    # Rule #11: the timer times ONLY the model callable; diagnostics the runner
    # does separately are outside the timed region and never inflate tok/s.
    import falsification.longctx_metrics as LCM
    seq = iter([0.0, 2.0, 2.0, 6.0, 4.0, 10.0])  # 3 pairs -> [2, 4, 6]
    monkeypatch.setattr(LCM.time, "perf_counter", lambda: next(seq))
    model_calls = []
    diag_calls = []

    def model_work():
        model_calls.append(1)

    def diagnostic():  # runner-side; NOT handed to the timer
        diag_calls.append(1)

    res = LCM.time_decode(model_work, n_tokens=64, warmup=1, repeats=3)
    assert len(model_calls) == 1 + 3     # warm-up + 3 timed model calls only
    assert diag_calls == []              # diagnostics never touched by the timer
    assert res["metric"] == "decode"
    assert res["median_s"] == 4.0        # median([2, 4, 6])
    assert res["tok_s"] == 16.0          # 64 / 4


def test_time_decode_tok_s_and_rounding(monkeypatch):
    import falsification.longctx_metrics as LCM
    seq = iter([0.0, 2.0, 2.0, 5.0, 4.0, 8.0])  # 3 pairs -> [2, 3, 4]
    monkeypatch.setattr(LCM.time, "perf_counter", lambda: next(seq))
    res = LCM.time_decode(lambda: None, n_tokens=1000, warmup=0, repeats=3)
    assert res["metric"] == "decode"
    assert res["median_s"] == 3.0
    assert res["spread_s"] == 2.0
    assert res["tok_s"] == 333.3333      # 1000 / 3 rounded to 4 dp


def test_decode_step_protocol_s2(monkeypatch):
    # S2: at 1M time 8 steps after warm-up (the default); tok/s = 1 / median
    # step time; the step count is stated in the result.
    import falsification.longctx_metrics as LCM
    seq = iter([0.5 * i for i in range(17)])  # each timed pair differs by 0.5
    monkeypatch.setattr(LCM.time, "perf_counter", lambda: next(seq))
    calls = []
    res = LCM.time_decode_steps(lambda: calls.append(1), warmup=1)  # steps=8
    assert len(calls) == 1 + 8            # warm-up + 8 timed steps
    assert res["metric"] == "decode"
    assert res["protocol"] == "s2_steps"
    assert res["steps"] == 8              # step count stated (S2)
    assert res["median_s"] == 0.5
    assert res["tok_s"] == 2.0            # 1 / 0.5


def test_timers_reject_bad_input():
    import falsification.longctx_metrics as LCM
    with pytest.raises(ValueError):
        LCM.time_prefill(lambda: None, n_tokens=0)
    with pytest.raises(ValueError):
        LCM.time_decode(lambda: None, n_tokens=-5)
    with pytest.raises(ValueError):
        LCM.time_decode_steps(lambda: None, steps=2)  # < 3 timed steps


# ===========================================================================
# Issue #17 task 4f — the decode two-path runner (the §2.5 decision). Times
# BOTH decode paths, each isolated in its own N2 child, and flows the timing
# back through a JSON verdict file (run_phase_in_child does not return the
# child fn's value). Until #18 merges the default path is the baseline (N5),
# stamped with the infer.py blob SHA; a signal-killed path is INCONCLUSIVE.
# ===========================================================================


def test_decode_child_worker_writes_ok_verdict(monkeypatch, tmp_path):
    # The child worker times the decode and writes an ok verdict with the timing.
    import falsification.longctx_metrics as LCM
    seq = iter([0.0, 1.0, 1.0, 3.0, 2.0, 5.0])  # warm-up untimed -> times [1, 2, 3]
    monkeypatch.setattr(LCM.time, "perf_counter", lambda: next(seq))
    verdict_path = str(tmp_path / "verdict.json")
    calls = []
    LCM._decode_child_worker(
        lambda: calls.append(1), verdict_path, n_tokens=16, warmup=1, repeats=3,
    )
    assert len(calls) == 1 + 3              # warm-up + 3 timed
    verdict = json.loads((tmp_path / "verdict.json").read_text())
    assert verdict["ok"] is True
    assert verdict["timing"]["metric"] == "decode"
    assert verdict["timing"]["n_tokens"] == 16
    assert verdict["timing"]["median_s"] == 2.0
    assert verdict["timing"]["tok_s"] == 8.0   # 16 / 2


def test_decode_child_worker_error_writes_verdict_and_reraises(tmp_path):
    # M1: a decode that raises writes an error verdict AND re-raises, so the
    # child wrapper records path_status "error" instead of a silent ok.
    import falsification.longctx_metrics as LCM
    verdict_path = str(tmp_path / "verdict.json")

    def boom():
        raise ValueError("decode exploded")

    with pytest.raises(ValueError, match="decode exploded"):
        LCM._decode_child_worker(boom, verdict_path, n_tokens=16, warmup=1, repeats=3)
    verdict = json.loads((tmp_path / "verdict.json").read_text())
    assert verdict["ok"] is False
    assert "ValueError" in verdict["error"]
    assert "decode exploded" in verdict["error"]


def test_decode_child_worker_steps_protocol(monkeypatch, tmp_path):
    # S2: the 1M step protocol routes through time_decode_steps and states the
    # step count in the verdict.
    import falsification.longctx_metrics as LCM
    seq = iter([0.5 * i for i in range(17)])
    monkeypatch.setattr(LCM.time, "perf_counter", lambda: next(seq))
    verdict_path = str(tmp_path / "verdict.json")
    LCM._decode_child_worker(
        lambda: None, verdict_path, n_tokens=1000, steps_protocol=True, steps=8, warmup=1,
    )
    verdict = json.loads((tmp_path / "verdict.json").read_text())
    assert verdict["ok"] is True
    assert verdict["timing"]["protocol"] == "s2_steps"
    assert verdict["timing"]["steps"] == 8


def test_read_decode_verdict_handles_missing_corrupt_valid(tmp_path):
    # The verdict channel is the written JSON; a missing or corrupt file is
    # simply "no timing", never an exception.
    import falsification.longctx_metrics as LCM
    assert LCM.read_decode_verdict(str(tmp_path / "nope.json")) is None
    corrupt = tmp_path / "corrupt.json"
    corrupt.write_text("not json{{{")
    assert LCM.read_decode_verdict(str(corrupt)) is None
    valid = tmp_path / "valid.json"
    valid.write_text('{"ok": true, "timing": {"tok_s": 5.0}}')
    assert LCM.read_decode_verdict(str(valid)) == {"ok": True, "timing": {"tok_s": 5.0}}


def test_run_decode_two_path_default_ok_recurrent_signal(tmp_path):
    # THE task-4 two-path test: both paths run in their own child. The default
    # path completes (ok + timing); the recurrent path is SIGKILLed (OOM style)
    # and is INCONCLUSIVE (signal, no timing). N5 stamps the infer.py blob SHA
    # and marks the default path the baseline until #18 merges.
    import falsification.longctx_metrics as LCM
    ok_path = functools.partial(time.sleep, 0.01)          # zero-arg, picklable
    kill_path = functools.partial(signal.raise_signal, signal.SIGKILL)
    infer_file = tmp_path / "infer.py"
    infer_file.write_text("# stand-in infer entry point for the blob SHA\n")
    verdict_dir = tmp_path / "verdicts"
    verdict_dir.mkdir()
    result = LCM.run_decode_two_path(
        ok_path, kill_path,
        n_tokens=8,
        infer_path=str(infer_file),
        verdict_dir=str(verdict_dir),
    )
    # Default path: ok, with timing from the verdict channel.
    assert result["default_path"]["path"] == "default"
    assert result["default_path"]["path_status"] == "ok"
    assert result["default_path"]["timing"] is not None
    assert result["default_path"]["timing"]["metric"] == "decode"
    # Recurrent path: signal-killed -> INCONCLUSIVE, no timing.
    assert result["recurrent_path"]["path"] == "recurrent"
    assert result["recurrent_path"]["path_status"] == "signal"
    assert result["recurrent_path"]["timing"] is None
    # N5 stamp + issue link + baseline marker.
    assert len(result["infer_blob_sha"]) == 40
    assert result["decode_issue_link"] == "#18"
    assert result["baseline_path"] == "default"
    assert result["protocol"] == "timed_repeats"