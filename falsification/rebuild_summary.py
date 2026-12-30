#!/usr/bin/env python3
"""Rebuild results/summary.json from the per-test verdict JSONs (no re-run).

Why this exists: run_all.py only rewrites summary.json by re-running every
test, which is far too expensive for a status refresh (K4-big alone is ~90
min). Each test already writes results/<module>.json via harness.finish()
with an authoritative "verdict" field. This script reads those and rebuilds
the aggregate instead of re-running anything.

Verdict source of truth: results/<module>.json["verdict"] in
{PASS, KILL, INCONCLUSIVE}. K0 is a memory baseline: it has no "verdict"
field by design (it records a kill *line*, bpb < 2.0, not a hypothesis
verdict), so it is reported under a separate "baseline" bucket and is not
counted as passed/killed/inconclusive.

Usage:
    uv run python falsification/rebuild_summary.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))

# Source of truth for K-id -> module. Import rather than duplicate so this
# can never drift from run_all.TESTS.
from falsification.run_all import TESTS  # noqa: E402

RESULTS = HERE / "results"

VERDICT_TO_STATUS = {
    "PASS": "passed",
    "KILL": "killed",
    "INCONCLUSIVE": "inconclusive",
}


def main() -> int:
    results: dict[str, dict] = {}
    counts = {"passed": 0, "killed": 0, "inconclusive": 0,
              "baseline": 0, "error": 0}

    for k in sorted(TESTS):
        module = TESTS[k]
        path = RESULTS / f"{module}.json"
        if not path.exists():
            results[str(k)] = {"status": "missing", "module": module}
            counts["error"] += 1
            print(f"  K{k:>2d} ({module}): MISSING result JSON")
            continue

        data = json.loads(path.read_text())
        verdict = data.get("verdict")
        if verdict is None:
            # K0-style baseline: no verdict, records a kill line instead.
            status = "baseline"
            reason = data.get("kill_line", "baseline (no verdict field)")
        else:
            status = VERDICT_TO_STATUS.get(verdict, "error")
            reason = data.get("verdict_reason", "")
        counts[status] = counts.get(status, 0) + 1
        entry = {
            "status": status,
            "module": module,
            "verdict": verdict,
            "verdict_reason": reason,
            "elapsed_s": data.get("elapsed_s"),
        }
        # Issue #7 review item (a): a source verdict JSON can carry
        # "provisional" (+ reason) while a corrected re-run is pending
        # (e.g. the Dec-29 K19/K20 verdicts, computed pre-split-fix).
        # Propagate it so the board never shows a stale verdict as clean.
        if data.get("provisional"):
            entry["provisional"] = True
            entry["provisional_reason"] = data.get("provisional_reason", "")
        results[str(k)] = entry
        print(f"  K{k:>2d} ({module}): {status.upper()}")

    summary = {
        "total": len(results),
        "passed": counts["passed"],
        "killed": counts["killed"],
        "inconclusive": counts["inconclusive"],
        "baseline": counts["baseline"],
        "errors": counts["error"],
        "results": results,
    }
    out = RESULTS / "summary.json"
    out.write_text(json.dumps(summary, indent=2))

    print(f"\n  PASS {summary['passed']} / KILL {summary['killed']} / "
          f"INCONCLUSIVE {summary['inconclusive']} / baseline "
          f"{summary['baseline']} / errors {summary['errors']}")
    print(f"  Written to {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())