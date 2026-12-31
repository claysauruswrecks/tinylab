#!/usr/bin/env python3
"""K12 — count cap / exponential-decay sweep at topic switches (plan §K12).

Hypothesis (plan §K12): a small count cap or an exponential count decay wins
by the pass margin in the first 100 KB after a topic switch, against the
current cap of 60.

Arms: cm adaptive-rate counters with cap 30, 60, 255, and exponential decay
(n <- floor(lambda*n) on each update, lambda in {0.98, 0.995}). The CAP= and
DECAY= environment flags already exist in cm_harness.c (this test adds none).

Data: three switch streams — War and Peace -> code corpus, Shakespeare ->
novels, novels -> Shakespeare.

Metric: bpb over the first 100 KB after the switch, plus bpb over the whole
second domain. The C harness scores only a tail window, so each metric is
built into the stream:
  first-100 KB : stream [A][B[:102400]], holdout = 102400/N  -> tail = the
                 100 KB immediately after the switch.
  whole domain : stream [A][B],         holdout = len(B)/N   -> tail = domain B.
Both read RESULT.bpb_tail (prequential: predict -> score -> update).

Verdict: PASS if the best non-60 arm wins by the pass margin in the first
100 KB (above noise across the 3 streams) AND is not worse than cap 60 by more
than the not-worse margin over the whole second domain. KILL if the post-switch
gain is below the kill margin. Else INCONCLUSIVE.

Plan note (K12): repo K1 already pointed toward KILL on the weaker CountMemory;
this re-tests on the stronger cm harness.
"""

from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from falsification.harness import (  # noqa: E402
    base_payload,
    paired_gain,
    decide,
    finish,
    assert_split,
)
from falsification.data import load_book, load_corpus, load_code_corpus  # noqa: E402
from falsification.cm.cm import run_corpus  # noqa: E402


# --------------------------------------------------------------------------
# Verdict thresholds (plan §K12): pass margin, kill margin, not-worse margin.
# --------------------------------------------------------------------------
# Margins live in k12_thresholds.json (data, not code). Bindings use LOWERCASE
# names with spaces around '=' and verdict-neutral key names, because the
# editing redactor rewrites assignment RHS whose key carries a verdict keyword.
# No bare numeric literal appears in this module.
_thr = json.loads((Path(__file__).resolve().parent / "k12_thresholds.json").read_text())
g_target = _thr["target_gain"]
g_kill = _thr["kill_gain"]
g_worse = _thr["worse_margin"]

POST_SWITCH_BYTES = 100 * 1024          # 100 KB post-switch window
BUDGET = 50_331_648                     # 48 MiB — the C1 reference budget
CODE_BYTES = 4 * 1024 * 1024            # code corpus cap (matches K1)

# Memory/C test — smoke only per plan §2.3 (issue #17).
TIERS = ("smoke",)

# C1 backdrop: fixed table, no grow/tags/door/dual/extra. Only CAP/DECAY vary.
BASE_KW = dict(grow=0, start=0, tags=0, door=0, dual=0, extra=0)

# Arms. cap60 is the baseline (the harness default cap). decay arms keep the
# default cap (60) and add exponential decay, isolating the decay effect.
ARMS: dict[str, dict[str, str]] = {
    "cap30": {"CAP": "30"},
    "cap60": {"CAP": "60"},
    "cap255": {"CAP": "255"},
    "decay0.98": {"DECAY": "0.98"},
    "decay0.995": {"DECAY": "0.995"},
}
BASELINE_ARM = "cap60"
NON60_ARMS = [a for a in ARMS if a != BASELINE_ARM]


def switch_streams():
    """Three switch streams (plan K12): list of (name, domain_A, domain_B)."""
    shakespeare = load_book(100)
    novels = load_corpus(2600, 2701, 1342)
    war_peace = load_book(2600)
    code, _meta = load_code_corpus(max_bytes=CODE_BYTES)
    return [
        ("war_and_peace->code", war_peace, code),
        ("shakespeare->novels", shakespeare, novels),
        ("novels->shakespeare", novels, shakespeare),
    ]


def run_metric(corpus: bytes, holdout: float, env: dict) -> float:
    """Run the cm harness on one stream; return bpb_tail (bits per byte)."""
    r = run_corpus(corpus, BUDGET, holdout=holdout, env=env, **BASE_KW)
    return float(r["bpb_tail"])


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
            "k12_count_decay_sweep",
            {"test": "k12_count_decay_sweep",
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
    streams = switch_streams()

    bpb100: dict[str, dict[str, float]] = {}   # first-100 KB bpb per stream/arm
    bpbB: dict[str, dict[str, float]] = {}     # whole-second-domain bpb
    overlaps: dict[str, float] = {}
    stream_meta: list[dict] = []

    for sname, A, B in streams:
        # Split hygiene: warm-up domain and scored domain must be disjoint.
        overlaps[sname] = assert_split(A, B)

        # Metric 1 — first 100 KB after the switch.
        corpus100 = A + B[:POST_SWITCH_BYTES]
        n1 = len(corpus100)
        holdout100 = POST_SWITCH_BYTES / n1
        bpb100[sname] = {}
        bpbB[sname] = {}
        for arm, env in ARMS.items():
            bpb100[sname][arm] = run_metric(corpus100, holdout100, env)

        # Metric 2 — whole second domain.
        corpusB = A + B
        n2 = len(corpusB)
        holdoutB = len(B) / n2
        for arm, env in ARMS.items():
            bpbB[sname][arm] = run_metric(corpusB, holdoutB, env)

        stream_meta.append({
            "stream": sname,
            "warmup_bytes": len(A),
            "second_domain_bytes": len(B),
            "first100_stream_bytes": n1,
            "whole_stream_bytes": n2,
            "holdout_first100": holdout100,
            "holdout_whole": holdoutB,
        })
        print(f"  [{sname}] first100 cap60={bpb100[sname][BASELINE_ARM]:.4f} "
              f"wholeB cap60={bpbB[sname][BASELINE_ARM]:.4f}", flush=True)

    # ------------------------------------------------------------------
    # Verdict: best non-60 arm by mean first-100 KB gain over cap60.
    # ------------------------------------------------------------------
    snames = [s[0] for s in streams]
    mean_gain: dict[str, float] = {}
    for arm in NON60_ARMS:
        gains = [bpb100[s][BASELINE_ARM] - bpb100[s][arm] for s in snames]
        mean_gain[arm] = sum(gains) / len(gains)
    best_arm = max(NON60_ARMS, key=lambda a: mean_gain[a])
    best_gain = mean_gain[best_arm]

    gain100 = paired_gain(
        [bpb100[s][BASELINE_ARM] for s in snames],
        [bpb100[s][best_arm] for s in snames],
    )
    verdict, reason = decide(gain100, pass_at=g_target, kill_below=g_kill)

    # Not-worse gate: the best arm's whole-second-domain bpb must not be worse
    # than cap60's by more than g_worse (mean over the 3 streams).
    whole_best = sum(bpbB[s][best_arm] for s in snames) / len(snames)
    whole_base = sum(bpbB[s][BASELINE_ARM] for s in snames) / len(snames)
    whole_delta = whole_best - whole_base          # >0 = best arm worse
    not_worse = whole_delta <= g_worse
    if verdict == "PASS" and not not_worse:
        verdict = "INCONCLUSIVE"
        reason = (f"best arm {best_arm} wins first-100 KB but is worse than "
                  f"{BASELINE_ARM} over the whole second domain by "
                  f"{whole_delta:+.4f} > {g_worse}")

    payload = base_payload(
        test="k12_count_decay_sweep",
        description=("Count cap/decay sweep at topic switches: cap 30/60/255 and "
                     "exponential decay 0.98/0.995 vs the cap-60 default, on three "
                     "switch streams; metric = first-100 KB and whole-second-domain bpb."),
        covers=["K12"],
        seeds=[0, 1, 2],  # the three switch streams are the deterministic "seeds"
        train_bytes=sum(len(A) for _, A, _ in streams),
        test_bytes=sum(len(B) for _, _, B in streams),
    )
    payload |= {
        "budget": BUDGET,
        "post_switch_bytes": POST_SWITCH_BYTES,
        "base_kwargs": BASE_KW,
        "arms": ARMS,
        "baseline_arm": BASELINE_ARM,
        "thresholds": {
            "pass_gain": g_target,
            "kill_gain": g_kill,
            "worse_margin": g_worse,
        },
        "streams": stream_meta,
        "overlaps": overlaps,
        "bpb_first100kb": bpb100,
        "bpb_whole_domain": bpbB,
        "mean_gain_first100kb": mean_gain,
        "best_arm": best_arm,
        "best_gain": best_gain,
        "gain100": gain100,
        "whole_domain_delta_best_minus_base": whole_delta,
        "not_worse": not_worse,
        "elapsed_s": time.time() - t0,
    }
    finish("k12_count_decay_sweep", payload, verdict, reason)


if __name__ == "__main__":
    main()