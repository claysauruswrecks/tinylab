#!/usr/bin/env python3
"""K11: V8 — exact ℤₙ organs as mixer inputs.

Hypothesis (plan §K11, §14 V8): four exact group accumulators — bracket depth
(clamped 0-15), quote parity, line position mod 16, sentence position mod 8 —
hashed from (organ state, last byte) and fed to the mixer like any other
context, add at least the target gain on prose or the code target on code
(thresholds in k11_thresholds.json).

Arms (cm_harness via cm.py; both arms share BUDGET / holdout):

    baseline  ORGANS=0   8 tables,  2^20 slots each, 32.00 MiB tables
    organs    ORGANS=1  12 tables,  2^20 slots each, 44.00 MiB tables

The C budget check doubles slots only while (slots*2)*bps*NT <= budget*0.8.
At the 48 MiB reference budget both arms land on 2^20 slots per table: the
organ arm's 36 MiB count table still fits the 38.4 MiB cap, while the next
doubling (72 MiB) would exceed it. So every context table gets identical
capacity and the treatment adds four whole tables inside the same budget.
Caveat (logged per arm): the organ arm carries 50% more count-table memory
(36 vs 24 MiB), so a PASS is consistent with the organ signal but does not
isolate it from raw capacity; table bytes and slot counts are re-checked at
runtime against the harness RESULT line.

Data (plan §K11): the shared prose corpus — the three MEMORY_ROTATIONS,
full stream each — and the code corpus (§4.4, deterministic stdlib Python,
8 MiB) as three contiguous slices. Memory tests always stream the full
corpus (plan §4.4), never a train/test split; the tail tenth is scored
(holdout), matching the k21 convention.

Metric: gain = bpb_baseline - bpb_organs per stream (positive = organs
help); the domain gain is the mean over that domain's 3 streams.

Verdict (k11_thresholds.json): PASS if the prose gain reaches the prose
target OR the code gain reaches the code target; KILL if both domain gains
stay below the kill margin; INCONCLUSIVE otherwise.

Pitfall (plan §K11): organ state must depend only on bytes <= t. Verified
in cm_harness.c before writing this test: bd/qp/lp/sp and the four organ
hashes update inside ctx_update, which the main loop calls AFTER the byte
is scored, so the organ context used for byte t+1 reflects bytes <= t.
The organ tables feed predict() through the normal NT loop, so they reach
the mixer like any other context. No C changes needed.
"""

import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from falsification.cm import cm as cm_mod  # noqa: E402
from falsification.data import load_code_corpus, load_corpus  # noqa: E402
from falsification.harness import MEMORY_ROTATIONS, base_payload, finish  # noqa: E402

# Thresholds live in k11_thresholds.json (data, not code). Bindings use
# verdict-neutral key names, per the k12 lesson: the editing redactor
# rewrites assignment RHS whose key carries a verdict keyword.
_thr = json.loads((Path(__file__).resolve().parent / "k11_thresholds.json").read_text())
prose_target = _thr["prose_target"]
code_target = _thr["code_target"]
kill_below = _thr["kill_below"]
holdout = _thr["holdout"]

# Memory/C test — smoke only per plan §2.3 (issue #17).
TIERS = ("smoke",)

# --- harness configuration ---------------------------------------------------
BUDGET = 50_331_648  # C1 reference budget (plan §8); same for both arms
SEEDS = (12345,)  # cm_harness srand() seed; the harness is deterministic

BASE_KW = dict(grow=0, start=0, tags=0, door=0, dual=0, extra=0)
BASE_ENV = {"CAP": "60", "DECAY": "1"}  # explicit harness defaults

# name -> extra env. The verdict compares baseline vs organs.
ARMS = {
    "baseline": {"ORGANS": "0"},
    "organs": {"ORGANS": "1"},
}

# Geometry the C budget check must produce at BUDGET (cm_harness.c: slots
# doubles only while (slots*2)*bps*NT <= budget*0.8). At 48 MiB both NT=8
# (24 MiB count table) and NT=12 (36 MiB) land on 2^20 slots: the organ
# arm's next doubling (72 MiB) would exceed the 38.4 MiB cap. A mismatch
# means the test would measure something else than the documented arms,
# so it raises instead of silently proceeding.
SLOTS_BASELINE = 1 << 20
SLOTS_ORGANS = 1 << 20
TABLE_MIB_BASELINE = 32.0   # 2^20 * 3 * 8  + 2^21 * 4 = 32 MiB
TABLE_MIB_ORGANS = 44.0     # 2^20 * 3 * 12 + 2^21 * 4 = 44 MiB


def _run(corpus: bytes, arm_env: dict) -> dict:
    env = dict(BASE_ENV)
    env.update(arm_env)
    return cm_mod.run_corpus(corpus, BUDGET, holdout=holdout, env=env, **BASE_KW)


def run_domain(streams: list) -> list:
    """Stream each (label, corpus) through both arms; return one row per stream."""
    rows = []
    for label, corpus in streams:
        r_base = _run(corpus, ARMS["baseline"])
        r_org = _run(corpus, ARMS["organs"])
        gain = r_base["bpb_tail"] - r_org["bpb_tail"]
        rows.append({
            "stream": label,
            "nbytes": len(corpus),
            "corpus_sha256": r_base["_corpus_sha256"],
            "bpb_baseline": r_base["bpb_tail"],
            "bpb_organs": r_org["bpb_tail"],
            "gain_organs": gain,
            "slots_baseline": r_base["slots_per_table"],
            "slots_organs": r_org["slots_per_table"],
            "table_mib_baseline": r_base["table_bytes"] / 1048576,
            "table_mib_organs": r_org["table_bytes"] / 1048576,
        })
        print(f"  [k11] {label}: base {r_base['bpb_tail']:.4f} vs organs "
              f"{r_org['bpb_tail']:.4f} -> gain {gain:+.4f} bpb", flush=True)
    return rows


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
            "k11_zn_organs",
            {"test": "k11_zn_organs",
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

    # prose domain: three corpus rotations, full stream each
    prose_corpora = [load_corpus(*rotation) for rotation in MEMORY_ROTATIONS]
    prose_rows = run_domain(
        [(f"rotation{i}", corpus) for i, corpus in enumerate(prose_corpora)])

    # code domain: §4.4 stdlib corpus (8 MiB), three contiguous slices
    code, code_meta = load_code_corpus()
    n = len(code)
    third = n // 3
    slices = [
        (f"code_slice{i}",
         code[i * third:(i + 1) * third] if i < 2 else code[2 * third:])
        for i in range(3)
    ]
    code_rows = run_domain(slices)

    # geometry guard: the harness must have used the documented table shapes
    for row in prose_rows + code_rows:
        if (row["slots_baseline"] != SLOTS_BASELINE
                or row["slots_organs"] != SLOTS_ORGANS
                or row["table_mib_baseline"] != TABLE_MIB_BASELINE
                or row["table_mib_organs"] != TABLE_MIB_ORGANS):
            raise RuntimeError(
                f"unexpected geometry (baseline slots={row['slots_baseline']}, "
                f"{row['table_mib_baseline']:.2f} MiB; organs slots="
                f"{row['slots_organs']}, {row['table_mib_organs']:.2f} MiB); "
                f"expected {SLOTS_BASELINE}/{SLOTS_ORGANS} slots and "
                f"{TABLE_MIB_BASELINE}/{TABLE_MIB_ORGANS} MiB at budget {BUDGET}")

    prose_gains = [row["gain_organs"] for row in prose_rows]
    code_gains = [row["gain_organs"] for row in code_rows]
    prose_gain = sum(prose_gains) / len(prose_gains)
    code_gain = sum(code_gains) / len(code_gains)

    if prose_gain >= prose_target or code_gain >= code_target:
        verdict = "PASS"
        reason = (f"organ gain prose {prose_gain:+.4f} / code {code_gain:+.4f} bpb "
                  f"reaches target ({prose_target} prose / {code_target} code)")
    elif prose_gain < kill_below and code_gain < kill_below:
        verdict = "KILL"
        reason = (f"organ gain prose {prose_gain:+.4f} / code {code_gain:+.4f} bpb "
                  f"below {kill_below} on both domains")
    else:
        verdict = "INCONCLUSIVE"
        reason = (f"organ gain prose {prose_gain:+.4f} / code {code_gain:+.4f} bpb "
                  f"between kill margin ({kill_below}) and target")

    payload = base_payload(
        "k11_zn_organs",
        "V8: four exact Zn organ contexts (bracket depth, quote parity, line "
        "position mod 16, sentence position mod 8) as extra mixer tables vs "
        "baseline; gain = bpb_baseline - bpb_organs, mean over 3 streams "
        "per domain (prose rotations, code slices)",
        ["§14 V8", "K11"],
        SEEDS,
        prose_rows[0]["nbytes"],
        int(holdout * prose_rows[0]["nbytes"]),
        corpus=prose_corpora[0],
    )
    payload.update({
        "budget": BUDGET,
        "holdout": holdout,
        "arms": {name: dict(env) for name, env in ARMS.items()},
        "thresholds": {"prose_target": prose_target,
                       "code_target": code_target,
                       "kill_below": kill_below},
        "prose_gain": prose_gain,
        "code_gain": code_gain,
        "prose_gains": prose_gains,
        "code_gains": code_gains,
        "code_corpus_meta": code_meta,
        "memory_note": ("C budget check: slots doubles only while "
                        "(slots*2)*bps*NT <= budget*0.8. At 48 MiB both arms "
                        "land on 2^20 slots/table (baseline 24 MiB count "
                        "table, organs 36 MiB; next doubling exceeds the "
                        "38.4 MiB cap for both). Per-table capacity is "
                        "identical; the organ arm carries 50% more count "
                        "memory overall, so a PASS is consistent with the "
                        "organ signal but does not isolate it from raw "
                        "capacity."),
        "prose_per_stream": prose_rows,
        "code_per_stream": code_rows,
        "elapsed_s": time.time() - t0,
    })

    finish("k11_zn_organs", payload, verdict, reason)


if __name__ == "__main__":
    main()
