#!/usr/bin/env python3
"""Falsification test runner — K0 through K34 (plan §4.2).

Usage:
    uv run python falsification/run_all.py             # run all built tests
    uv run python falsification/run_all.py --skip 3    # skip K3
    uv run python falsification/run_all.py --only 0 2 3   # run K0, K2, K3
    uv run python falsification/run_all.py --phase 0   # only Phase 0

Verdict protocol (plan §4.1-4.2, §9.9-10):
  - A test exits 0 (PASS), 1 (KILL) or 3 (INCONCLUSIVE) via harness.finish().
  - Exit code 2 is legacy-INCONCLUSIVE (K5 used it before the harness);
    still mapped, but tests should use 3.
  - A test that RETURNS from main() without sys.exit is an ERROR, not a
    PASS — that is exactly how K2 lied to the harness before the audit.
  - Exceptions are ERROR; run_all never swallows them silently.
  - Tests in PHASES whose module is not built yet are reported as
    NOT_BUILT (not errors) so the runner can grow with the plan.

Overall exit code: 1 if any KILL or ERROR, else 0.
"""

from __future__ import annotations

import importlib
import json
import sys
import time
import traceback
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from falsification.harness import EXIT, log_env  # noqa: E402

# Built tests: number -> module name (slug without .py).
TESTS = {
    0: "k0_memory_baseline",
    1: "k1_count_cap_decay",
    2: "k2_replay_vs_patch",
    3: "k3_integer_phase",
    4: "k4_big_hybrid",
    5: "k5_surprise_routing",
    6: "k6_kerr_channels",
    7: "k7_z256_phases",
    8: "k8_rotational_fast_weight",
    9: "k9_spectral_genome",
    10: "k10_resonance_pruning",
    # Phase 1 (plan §7.1; K34 pruned by the stop rule after K4-big).
    11: "k11_zn_organs",
    12: "k12_count_decay_sweep",
    13: "k13_replay_text_patch",
    19: "k19_context_mixer",
    20: "k20_spinor_core",
    21: "k21_tagged_growth",
    22: "k22_doorkeeper",
}

# Phase plan (§7.1). IDs without a built module yet are NOT_BUILT.
PHASES = {
    "Phase 0 (re-runs)": [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
    "Phase 1": [19, 20, 13, 21, 22, 12, 11],
    # K30 dropped: pruned by the K4-big stop rule (memory-only beats the hybrid by
    # 1.0315 bpb — see the Phase-0 research log). K25/K28 in Phase 3 are pruned the
    # same way; they stay listed until Phase-3 planning re-checks membership.
    "Phase 2": [18, 14, 24, 23, 17, 31, 33],
    "Phase 3": [15, 28, 29, 25, 26, 32, 16, 27],
}

STATUS_BY_EXIT = {0: "passed", 1: "killed", 3: "inconclusive", 2: "inconclusive"}


def run_test(test_num: int) -> dict:
    """Run one test; classify by exit code. Never treats a plain return as PASS."""
    module_name = TESTS[test_num]
    module = importlib.import_module(f"falsification.{module_name}")
    t0 = time.time()
    try:
        module.main()
    except SystemExit as e:
        code = e.code
        if code in STATUS_BY_EXIT:
            status = STATUS_BY_EXIT[code]
            if code == 2:
                print("  (legacy exit code 2 — test should migrate to harness EXIT 3)")
            return {"status": status, "error": None, "elapsed_s": time.time() - t0}
        return {"status": "error", "error": f"unexpected exit code {code}",
                "elapsed_s": time.time() - t0}
    # Reached main()'s end without sys.exit: the verdict was never recorded.
    return {"status": "error",
            "error": "main() returned without sys.exit — verdict never recorded (K2 bug)",
            "elapsed_s": time.time() - t0}


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description="Falsification test runner")
    parser.add_argument("--skip", nargs="+", type=int, default=[], help="test numbers to skip")
    parser.add_argument("--only", nargs="+", type=int, default=[], help="run only these numbers")
    parser.add_argument("--phase", type=int, default=None, help="run only this phase number (0-3)")
    args = parser.parse_args()
    # Suite flags are consumed here. Tests run in-process (module.main()) and
    # inherit sys.argv, so strip them: k19/k20 use strict parse_args() and
    # would reject --only/--skip/--phase as unrecognized arguments.
    sys.argv = [sys.argv[0]]

    skip = set(args.skip)
    only = set(args.only) if args.only else None

    print("=" * 70)
    print("FALSIFICATION TEST SUITE — K0 through K34")
    print("=" * 70)
    env = log_env()
    print(f"  git={env.get('git_commit')}  cpus={env.get('cpu_count')}  "
          f"torch_threads={env.get('torch_threads')}  python={env.get('python')}")
    print()

    results: dict[int, dict] = {}
    phases = PHASES
    if args.phase is not None:
        key = next((k for k in PHASES if k.startswith(f"Phase {args.phase}")), None)
        if key is None:
            print(f"no phase {args.phase}")
            sys.exit(2)
        phases = {key: PHASES[key]}

    for phase_name, phase_tests in phases.items():
        print("\n" + "=" * 70)
        print(f"  {phase_name}")
        print("=" * 70)

        for test_num in phase_tests:
            if only is not None and test_num not in only:
                continue
            if test_num in skip:
                print(f"\n  K{test_num}: SKIPPED")
                continue
            if test_num not in TESTS:
                results[test_num] = {"status": "not_built", "error": None, "elapsed_s": 0.0}
                print(f"\n  >>> K{test_num}: NOT BUILT YET (planned in {phase_name})")
                continue

            print(f"\n  >>> K{test_num}: {TESTS[test_num]}")
            try:
                r = run_test(test_num)
            except Exception as e:
                r = {"status": "error", "error": f"{type(e).__name__}: {e}",
                     "traceback": traceback.format_exc(), "elapsed_s": 0.0}
                print(f"  K{test_num}: ERROR — {e}")
                traceback.print_exc()
            results[test_num] = r
            label = {"passed": "PASSED", "killed": "KILLED",
                     "inconclusive": "INCONCLUSIVE", "error": "ERROR",
                     "not_built": "NOT BUILT"}.get(r["status"], r["status"].upper())
            print(f"  K{test_num}: {label}")

    # Summary
    print("\n" + "=" * 70)
    print("FINAL SUMMARY")
    print("=" * 70)

    for test_num in sorted(results):
        r = results[test_num]
        name = TESTS.get(test_num, "?")
        print(f"  K{test_num:>2d} ({name:>28s}): {r['status'].upper()}")

    counts: dict[str, int] = {}
    for r in results.values():
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    total = len(results)
    passed = counts.get("passed", 0)
    killed = counts.get("killed", 0)
    inconclusive = counts.get("inconclusive", 0)
    errors = counts.get("error", 0)
    not_built = counts.get("not_built", 0)

    print(f"\n  Total: {total} | Passed: {passed} | Killed: {killed} | "
          f"Inconclusive: {inconclusive} | Errors: {errors} | Not built: {not_built}")

    results_dir = Path(__file__).parent / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    summary = {
        "total": total,
        "passed": passed,
        "killed": killed,
        "inconclusive": inconclusive,
        "errors": errors,
        "not_built": not_built,
        "env": env,
        "results": {str(k): v for k, v in results.items()},
    }
    summary_file = results_dir / "summary.json"
    summary_file.write_text(json.dumps(summary, indent=2))
    print(f"\n  Summary saved to {summary_file}")

    if killed > 0:
        print(f"\n  OVERALL: {killed} hypothesis(ies) KILLED.")
    if errors > 0:
        print(f"  OVERALL: {errors} test(s) errored — suite did not complete cleanly.")
    if killed == 0 and errors == 0:
        print("\n  OVERALL: no kills, no errors.")
    sys.exit(1 if (killed > 0 or errors > 0) else 0)


if __name__ == "__main__":
    main()