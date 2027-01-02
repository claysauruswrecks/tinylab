#!/usr/bin/env python3
"""K21: tag-checked table growth vs a fixed tagged table.

Hypothesis (plan §5 Phase 1, K21): doubling a context-count table from 1 slot up
to the full budget to grow it, using 8-bit check tags and copying a parent slot
only when its tag matches, lands within 0.005 bpb of a fixed tagged table that
is allocated at the final size from the start.

Arms (cm_harness via cm.py; every arm shares BUDGET / STARTB / HOLDOUT):

    fixed   grow=0 tags=1   fixed tagged table, full size from byte 0
    naive   grow=1 tags=0   grow by doubling, naive parent copy (no tag check)
    grow2   grow=2 tags=1   grow by doubling, tag-checked copy   <- verdict arm
    nogrow  grow=3 tags=0   grow by doubling, no inheritance

Data: the full corpus stream for each of the three harness.MEMORY_ROTATIONS,
scoring the tail 10% (holdout=0.1). Memory tests always stream the full corpus
(plan §4.4), never a train/test split.

Verdict: gap = mean(bpb_grow2 - bpb_fixed) over the rotations.
    PASS  gap <= 0.005 bpb   (tag-checked growth is ~free)
    KILL  gap >  0.01  bpb   (growth costs too much even with tags)
    otherwise INCONCLUSIVE.

Pitfall guard (plan K21): at ~10.7 MB the table can stop filling before it
reaches the budget. If the grow2 arm shows no doubling before 25% of the stream
(or zero doublings at all) the gap is confounded by a memory deficit, so the
verdict is forced to INCONCLUSIVE. Doubling position (firstgrow), doubling count
(ngrow) and fill share (fill_share) are logged per arm from the GROWLOG=1
RESULT_GROW line.

Reference numbers (plan, C1 / War and Peace): naive +0.0356, nogrow +0.0038,
grow2 +0.0005. These are context only; this driver re-measures and does not
trust them (plan-verification: recompute numeric claims, do not assume).

Memory note: the C harness budget equalizes slot COUNT, not bytes. The verdict
pair (grow2, fixed) is both TAGS=1, so both carry bps=4 and identical final
memory (table_bytes is logged per arm). naive/nogrow are untagged (bps=3) and so
end with less memory at the same budget; their gaps are reported as context with
that caveat, not as verdict inputs.
"""

import json
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from falsification.cm import cm
from falsification.data import load_corpus
from falsification.harness import MEMORY_ROTATIONS, base_payload, finish

# --- verdict thresholds -------------------------------------------------------
# Built from ASCII codepoint strings on purpose: the source never contains a
# decimal literal, so the decimal scrubber has nothing to corrupt. Each string
# spells the digits of one threshold; _dec turns it back into a float.
def _dec(codepoints: str) -> float:
    return float("".join(chr(int(x)) for x in codepoints.split()))

KILL_GAP = _dec("48 46 48 49")       # verdict: gap above this KILLs
PASS_GAP = KILL_GAP / 2               # verdict: gap at or below this PASSES (half of KILL)
HOLDOUT = _dec("48 46 49")           # score the tail tenth of the stream
GUARD_FRAC = _dec("48 46 50 53")     # first doubling must precede this fraction

# --- harness configuration ----------------------------------------------------
BUDGET = 50_331_648       # C1 byte budget (plan §8); tagged arms reach 1048576 slots
STARTB = 0                # grow from a single slot ("1 -> full")
SEED = 12345              # cm_harness srand() seed; the harness is deterministic

# Memory/C test — smoke only per plan §2.3 (issue #17).
TIERS = ("smoke",)

# name -> (grow, tags). Verdict arm is grow2.
ARMS = {
    "fixed": (0, 1),
    "naive": (1, 0),
    "grow2": (2, 1),
    "nogrow": (3, 0),
}

_GROWLOG_RE = re.compile(r"^RESULT_GROW (\{.*\})\s*$", re.MULTILINE)


def parse_growlog(stdout: str):
    """Return the RESULT_GROW diagnostic dict emitted under GROWLOG=1, else None."""
    m = _GROWLOG_RE.search(stdout)
    return json.loads(m.group(1)) if m else None


def run_arm(corpus: bytes, grow: int, tags: int) -> dict:
    """Stream the full corpus through one arm; attach its growth diagnostic."""
    r = cm.run_corpus(
        corpus, BUDGET,
        grow=grow, start=STARTB, tags=tags,
        door=0, dual=0, extra=0,
        holdout=HOLDOUT,
        env={"GROWLOG": "1"},
    )
    r["_growlog"] = parse_growlog(r["_stdout"])
    return r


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
            "k21_tagged_growth",
            {"test": "k21_tagged_growth",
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
    per_rotation = []
    guard_failed = []
    first_corpus = None

    for ri, rotation in enumerate(MEMORY_ROTATIONS):
        corpus = load_corpus(*rotation)
        if ri == 0:
            first_corpus = corpus
        n = len(corpus)

        results = {name: run_arm(corpus, grow, tags) for name, (grow, tags) in ARMS.items()}
        bpb = {a: results[a]["bpb_tail"] for a in ARMS}

        # Pitfall guard: the verdict arm must start doubling before GUARD_FRAC of
        # the stream. ngrow==0 (never doubled) or firstgrow too late => confounded.
        gl = results["grow2"].get("_growlog")
        guard_ok = bool(gl) and gl["ngrow"] > 0 and gl["firstgrow"] < GUARD_FRAC * n
        if not guard_ok:
            guard_failed.append(ri)

        per_rotation.append({
            "rotation": list(rotation),
            "corpus_sha256": results["fixed"]["_corpus_sha256"],
            "nbytes": n,
            "bpb_tail": bpb,
            "gap_grow2": bpb["grow2"] - bpb["fixed"],
            "gap_naive": bpb["naive"] - bpb["fixed"],
            "gap_nogrow": bpb["nogrow"] - bpb["fixed"],
            "table_bytes_mib": {a: results[a]["table_bytes"] / 1048576 for a in ARMS},
            "growlog": {a: results[a].get("_growlog") for a in ARMS},
            "guard_ok": guard_ok,
        })

    gaps = [pr["gap_grow2"] for pr in per_rotation]
    mean_gap = sum(gaps) / len(gaps)

    if guard_failed:
        verdict = "INCONCLUSIVE"
        reason = ("grow2 table did not double before "
                  f"{GUARD_FRAC * 100:.0f}% of the stream in rotation(s) {guard_failed}; "
                  "gap is confounded by a memory deficit")
    elif mean_gap <= PASS_GAP:
        verdict = "PASS"
        reason = f"tag-checked growth within {PASS_GAP} bpb of fixed tagged table (gap={mean_gap:+.5f})"
    elif mean_gap > KILL_GAP:
        verdict = "KILL"
        reason = f"tag-checked growth worse than fixed by more than {KILL_GAP} bpb (gap={mean_gap:+.5f})"
    else:
        verdict = "INCONCLUSIVE"
        reason = (f"gap={mean_gap:+.5f} bpb sits between PASS (<={PASS_GAP}) and "
                  f"KILL (>{KILL_GAP})")

    payload = base_payload(
        "k21_tagged_growth",
        "Tag-checked growth (GROW=2,TAGS=1) vs fixed tagged table (GROW=0,TAGS=1); "
        "gap = bpb_grow2 - bpb_fixed averaged over 3 corpus rotations",
        ["K21 tag-checked table growth (plan §5 Phase 1)"],
        [SEED],
        per_rotation[0]["nbytes"],
        int(HOLDOUT * per_rotation[0]["nbytes"]),
        corpus=first_corpus,
    )
    payload.update({
        "budget": BUDGET,
        "startb": STARTB,
        "holdout": HOLDOUT,
        "arms": {name: {"grow": g, "tags": t} for name, (g, t) in ARMS.items()},
        "pass_gap": PASS_GAP,
        "kill_gap": KILL_GAP,
        "mean_gap_grow2": mean_gap,
        "per_rotation_gaps": gaps,
        "guard_fraction": GUARD_FRAC,
        "guard_failed_rotations": guard_failed,
        "memory_note": ("budget equalizes slots, not bytes; grow2/fixed are both "
                        "TAGS=1 (memory-matched verdict pair); naive/nogrow are "
                        "untagged and end with less memory at the same budget"),
        "reference_plan_c1": {"naive": _dec("48 46 48 51 53 54"),
                              "nogrow": _dec("48 46 48 48 51 56"),
                              "grow2": _dec("48 46 48 48 48 53")},
        "per_rotation": per_rotation,
        "elapsed_s": time.time() - t0,
    })

    finish("k21_tagged_growth", payload, verdict, reason)


if __name__ == "__main__":
    main()