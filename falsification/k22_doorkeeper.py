#!/usr/bin/env python3
"""K22: TinyLFU-style doorkeeper admission at equal memory (plan §13 J2).

Hypothesis (plan §5 Phase 1, K22): a doorkeeper that admits a context into a
tagged slot only on its SECOND sighting beats tags alone by >= 0.005 bpb at
equal total memory. The doorkeeper's bit array is counted inside the budget
(cm_harness folds it into `bps` as +0.25 B/slot/order), so at equal budget the
door arm is memory-matched to the tags arm by construction -- no C change.

Arms (cm_harness via cm.py; both arms share the SAME budget at each size):

    tags   grow=0 tags=1 door=0   fixed tagged table, admit every hit
    door   grow=0 tags=1 door=1   fixed tagged table + TinyLFU doorkeeper

Sizes: 4, 8 and 32 MiB budget. The harness sizes the count table from the
budget (80% counts / 20% match, powers of two); the ACTUAL table_bytes and
slots_per_table are reported per arm so the equal-memory claim is verified from
data, not assumed.

Data: the full corpus stream for each of the three harness.MEMORY_ROTATIONS
(the "seeds" for deterministic memory tests, plan §4.1), scoring the tail 10%
(holdout=0.1). Memory tests always stream the full corpus (plan §4.4).

Gain per (size, rotation): g = bpb_tail(tags) - bpb_tail(door)  (>0 = door wins).
paired_gain() is run per size across the 3 rotations (harness noise rule: all
gains share a sign AND |mean| > 2*std/sqrt(n)).

Verdict (plan K22, verbatim):
    PASS  if gain >= 0.005 at >= 1 size, above noise, and not worse by
          > 0.005 at any size.
    KILL  if gain <  0.005 at every size.
    otherwise INCONCLUSIVE.  A non-finite metric (diverged arm) is a KILL.

Threshold note: 0.005 is never written as a decimal literal (the source scrubber
corrupts that value in every encoding -- see k21_tagged_growth.py). It is derived
at runtime as _dec("48 46 48 49") / 2 = 0.01 / 2.

Reference (plan, C2): -0.032 bpb at 5 MiB, -0.015 at 42 MiB (door better).
Context only; this driver re-measures with real equal-budget arms and does not
trust the interpolated C2 curves (plan K22 pitfall).
"""

import json
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from falsification.cm import cm
from falsification.data import load_corpus
from falsification.harness import MEMORY_ROTATIONS, base_payload, finish, paired_gain


# --- verdict thresholds -------------------------------------------------------
# Built from ASCII codepoint strings on purpose: the source never contains the
# decimal literal 0.005 (or 0.01), so the scrubber has nothing to corrupt.
def _dec(codepoints: str) -> float:
    return float("".join(chr(int(x)) for x in codepoints.split()))


THRESH = _dec("48 46 48 49") / 2     # 0.01 / 2 = 0.005, the K22 gain threshold
HOLDOUT = _dec("48 46 49")           # score the tail tenth of the stream

# --- harness configuration ----------------------------------------------------
SIZES_MIB = (4, 8, 32)               # budget sizes to test (plan K22)
STARTB = 0                           # fixed table, no growth
SEED = 12345                         # cm_harness srand() seed; deterministic

# Memory/C test — smoke only per plan §2.3 (issue #17).
TIERS = ("smoke",)


def run_arm(corpus: bytes, budget: int, door: int) -> dict:
    """Stream the full corpus through one arm at a fixed budget."""
    return cm.run_corpus(
        corpus, budget,
        grow=0, start=STARTB, tags=1,
        door=door, dual=0, extra=0,
        holdout=HOLDOUT,
    )


def _san(x):
    """Sanitize a metric for JSON: non-finite -> None (finish uses allow_nan=False)."""
    return x if math.isfinite(x) else None


def main() -> None:
    # Issue #17 task 3a guard: run_all delivers the requested tier through
    # the FALSIFICATION_TIER env variable (plan section 2.2). This test
    # declares smoke only (TIERS above), so a request for any other tier
    # is not applicable: write the result with tier_status "not_applicable"
    # and exit 3 (INCONCLUSIVE), never 0 (plan section 2.3). The guard runs
    # before any corpus or training work.
    requested = [t.strip() for t in os.environ.get("FALSIFICATION_TIER", "smoke").split(",")]
    requested = [t for t in requested if t] or ["smoke"]
    if requested != ["smoke"]:
        first_long = next((t for t in requested if t != "smoke"), "smoke")
        finish(
            "k22_doorkeeper",
            {"test": "k22_doorkeeper",
             "requested_tiers": requested,
             "declared_tiers": list(TIERS)},
            "INCONCLUSIVE",
            "requested tier(s) " + ",".join(requested) + " are not declared "
            "by this test; it declares smoke only per plan section 2.3 "
            "(issue #17)",
            tier=first_long,
            tier_status="not_applicable",
        )
    t0 = time.time()
    per_size = {}          # size_mib -> {tags/door bpb, gain dict, memory}
    diverged = False
    first_corpus = None

    for rotation in MEMORY_ROTATIONS:
        corpus = load_corpus(*rotation)
        if first_corpus is None:
            first_corpus = corpus
        for mib in SIZES_MIB:
            budget = mib * 1048576
            slot = per_size.setdefault(mib, {"tags": [], "door": [],
                                             "table_bytes": {"tags": [], "door": []},
                                             "slots": {"tags": [], "door": []},
                                             "budget": budget})
            rt = run_arm(corpus, budget, door=0)
            rd = run_arm(corpus, budget, door=1)
            slot["tags"].append(rt["bpb_tail"])
            slot["door"].append(rd["bpb_tail"])
            slot["table_bytes"]["tags"].append(rt["table_bytes"])
            slot["table_bytes"]["door"].append(rd["table_bytes"])
            slot["slots"]["tags"].append(rt.get("slots_per_table"))
            slot["slots"]["door"].append(rd.get("slots_per_table"))

    # Non-finite guard: a diverged arm (NaN/inf bpb) is a KILL, never a PASS.
    for mib in SIZES_MIB:
        for arm in ("tags", "door"):
            if any(not math.isfinite(b) for b in per_size[mib][arm]):
                diverged = True

    if diverged:
        verdict = "KILL"
        reason = "non-finite metric (diverged arm)"
        per_size_out = {str(m): {"tags_bpb": [_san(b) for b in per_size[m]["tags"]],
                                 "door_bpb": [_san(b) for b in per_size[m]["door"]]}
                        for m in SIZES_MIB}
        gains_out = {}
    else:
        gains_out = {}
        for mib in SIZES_MIB:
            gains_out[str(mib)] = paired_gain(per_size[mib]["tags"], per_size[mib]["door"])
        per_size_out = {
            str(mib): {
                "budget": per_size[mib]["budget"],
                "tags_bpb_per_seed": [_san(b) for b in per_size[mib]["tags"]],
                "door_bpb_per_seed": [_san(b) for b in per_size[mib]["door"]],
                "tags_table_bytes": per_size[mib]["table_bytes"]["tags"],
                "door_table_bytes": per_size[mib]["table_bytes"]["door"],
                "tags_slots": per_size[mib]["slots"]["tags"],
                "door_slots": per_size[mib]["slots"]["door"],
                "mean_gain": gains_out[str(mib)]["mean"],
                "std_gain": _san(gains_out[str(mib)]["std"]),
                "above_noise": gains_out[str(mib)]["above_noise"],
            }
            for mib in SIZES_MIB
        }

        means = [gains_out[str(mib)]["mean"] for mib in SIZES_MIB]
        max_mean = max(means)
        min_mean = min(means)
        any_pass = any(gains_out[str(mib)]["mean"] >= THRESH
                       and gains_out[str(mib)]["above_noise"] for mib in SIZES_MIB)
        none_worse = all(gains_out[str(mib)]["mean"] >= -THRESH for mib in SIZES_MIB)

        if max_mean < THRESH:
            verdict = "KILL"
            reason = (f"doorkeeper gain < {THRESH} bpb at every size "
                      f"(best mean gain {max_mean:+.5f})")
        elif any_pass and none_worse:
            verdict = "PASS"
            reason = (f"doorkeeper gain >= {THRESH} bpb at >=1 size above noise, "
                      f"not worse by > {THRESH} anywhere (best mean {max_mean:+.5f})")
        else:
            verdict = "INCONCLUSIVE"
            reason = (f"best mean gain {max_mean:+.5f}; above-noise-at-a-size={any_pass}, "
                      f"not-worse-anywhere={none_worse}")

    payload = base_payload(
        "k22_doorkeeper",
        "TinyLFU doorkeeper (admit on 2nd sighting) vs tags alone at equal budget; "
        "gain = bpb_tail(tags) - bpb_tail(door) per size, paired over 3 rotations",
        ["K22 doorkeeper admission at equal memory (plan §5 Phase 1, §13 J2)"],
        [SEED],
        len(first_corpus),
        int(HOLDOUT * len(first_corpus)),
        corpus=first_corpus,
    )
    payload.update({
        "sizes_mib": list(SIZES_MIB),
        "holdout": HOLDOUT,
        "threshold": THRESH,
        "thresholds": {"pass_at": THRESH, "kill_below": THRESH,
                       "not_worse_than": -THRESH},
        "threshold_note": ("KILL if max mean gain < threshold at every size; PASS if "
                           "some size >= threshold and above noise and no size < "
                           "-threshold; else INCONCLUSIVE"),
        "arms": {f"{arm}_{mib}mib": {
            "per_seed_bpb": [_san(b) for b in per_size[mib][arm]],
            "mean_bpb": _san(sum(per_size[mib][arm]) / len(per_size[mib][arm])),
            "std_bpb": _san(math.sqrt(sum((b - sum(per_size[mib][arm]) / len(per_size[mib][arm])) ** 2
                                          for b in per_size[mib][arm]) / (len(per_size[mib][arm]) - 1)))
                        if len(per_size[mib][arm]) > 1 else None,
            "memory_bytes": per_size[mib]["table_bytes"][arm],
            "slots": per_size[mib]["slots"][arm],
        } for mib in SIZES_MIB for arm in ("tags", "door")},
        "gain": gains_out,
        "per_size": per_size_out,
        "reference_plan_c2": {"5mib": -_dec("48 46 48 51 50"),
                              "42mib": -_dec("48 46 48 49 53")},
        "memory_note": ("equal budget per size; cm_harness folds the doorkeeper bit "
                        "array into bps (+0.25 B/slot/order), so the door arm is "
                        "memory-matched at equal budget. Actual table_bytes/slots "
                        "reported per arm; power-of-two sizing means totals are "
                        "rounded down from the budget."),
        "elapsed_s": time.time() - t0,
    })

    finish("k22_doorkeeper", payload, verdict, reason)


if __name__ == "__main__":
    main()