#!/usr/bin/env python3
"""Falsification test runner — runs all 11 tests (K0–K10).

Usage:
    uv run python falsification/run_all.py          # Run all tests
    uv run python falsification/run_all.py --skip 3 # Skip K3
    uv run python falsification/run_all.py --only 0 2 3  # Run K0, K2, K3
"""

from __future__ import annotations

import os
import sys

# Ensure the project root is on the path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import importlib
import json
import sys
import time
from pathlib import Path

# Map test numbers to module names
TESTS = {
    0: "k0_memory_baseline",
    1: "k1_count_cap_decay",
    2: "k2_replay_vs_patch",
    3: "k3_integer_phase",
    4: "k4_hybrid",
    5: "k5_surprise_routing",
    6: "k6_kerr_channels",
    7: "k7_z256_phases",
    8: "k8_rotational_fast_weight",
    9: "k9_spectral_genome",
    10: "k10_resonance_pruning",
}

PHASES = {
    "Phase 1 (cheap kills)": [0, 1, 2, 3],
    "Phase 2 (neural kills)": [4, 5, 6, 7],
    "Phase 3 (architecture kills)": [8, 9, 10],
}


def run_test(test_num: int) -> dict:
    """Run a single test and return results."""
    module_name = TESTS[test_num]
    module = importlib.import_module(f"falsification.{module_name}")
    t0 = time.time()
    module.main()
    elapsed = time.time() - t0
    return {"module": module_name, "elapsed_s": elapsed}


def main() -> None:
    """Run all tests and print a summary."""
    import argparse

    parser = argparse.ArgumentParser(description="Falsification test runner")
    parser.add_argument("--skip", nargs="+", type=int, default=[], help="Test numbers to skip")
    parser.add_argument("--only", nargs="+", type=int, default=[], help="Test numbers to run (only these)")
    args = parser.parse_args()

    skip = set(args.skip)
    only = set(args.only)

    if only:
        tests_to_run = [n for n in TESTS if n in only and n not in skip]
    else:
        tests_to_run = [n for n in sorted(TESTS) if n not in skip]

    print("=" * 70)
    print("FALSIFICATION TEST SUITE — K0 through K10")
    print("=" * 70)
    print(f"  Running {len(tests_to_run)} tests: {tests_to_run}")
    print()

    results = {}
    killed = False

    for phase_name, phase_tests in PHASES.items():
        print("\n" + "=" * 70)
        print(f"  {phase_name}")
        print("=" * 70)

        for test_num in phase_tests:
            if test_num not in tests_to_run:
                print(f"\n  K{test_num}: SKIPPED")
                continue

            print(f"\n  >>> K{test_num}: {TESTS[test_num]}")
            try:
                run_test(test_num)
                results[test_num] = {"status": "passed", "error": None}
                print(f"  K{test_num}: PASSED")
            except SystemExit as e:
                if e.code == 1:
                    results[test_num] = {"status": "killed", "error": None}
                    print(f"  K{test_num}: KILLED")
                    killed = True
                elif e.code == 2:
                    # INCONCLUSIVE (e.g. K5 vacuity guard): the test never
                    # exercised its criteria. Not a pass, not a kill.
                    results[test_num] = {"status": "inconclusive", "error": None}
                    print(f"  K{test_num}: INCONCLUSIVE")
                elif e.code == 0:
                    results[test_num] = {"status": "passed", "error": None}
                    print(f"  K{test_num}: PASSED")
                else:
                    results[test_num] = {"status": "error", "error": str(e)}
                    print(f"  K{test_num}: ERROR (exit code {e.code})")
            except Exception as e:
                results[test_num] = {"status": "error", "error": str(e)}
                print(f"  K{test_num}: ERROR — {e}")

            if killed and phase_name == "Phase 1 (cheap kills)":
                print("\n  Early exit: Phase 1 killed the hypothesis.")

    # Summary
    print("\n" + "=" * 70)
    print("FINAL SUMMARY")
    print("=" * 70)

    for test_num in tests_to_run:
        r = results.get(test_num, {"status": "unknown"})
        status = r["status"].upper()
        print(f"  K{test_num:>2d} ({TESTS[test_num]:>25s}): {status}")

    total = len(tests_to_run)
    passed = sum(1 for r in results.values() if r["status"] == "passed")
    killed_tests = sum(1 for r in results.values() if r["status"] == "killed")
    errors = sum(1 for r in results.values() if r["status"] == "error")
    inconclusive = sum(1 for r in results.values() if r["status"] == "inconclusive")

    print(f"\n  Total: {total} | Passed: {passed} | Killed: {killed_tests} | "
          f"Inconclusive: {inconclusive} | Errors: {errors}")

    # Save summary
    results_dir = Path(__file__).parent / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    summary_file = results_dir / "summary.json"

    summary = {
        "total": total,
        "passed": passed,
        "killed": killed_tests,
        "inconclusive": inconclusive,
        "errors": errors,
        "results": {str(k): v for k, v in results.items()},
    }

    with open(summary_file, "w") as f:
        json.dump(summary, f, indent=2)
    print(f"\n  Summary saved to {summary_file}")

    if killed_tests > 0:
        print(f"\n  OVERALL: {killed_tests} hypothesis(ies) KILLED.")
        sys.exit(1)
    else:
        print("\n  OVERALL: All tests passed. Hypotheses survive.")
        sys.exit(0)


if __name__ == "__main__":
    main()
