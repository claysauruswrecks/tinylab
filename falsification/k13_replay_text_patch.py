#!/usr/bin/env python3
"""K13 — V9: replay the text instead of shipping a table patch (plan §K13).

Hypothesis (plan §K13, §14 V9): for a counting memory, the new text,
compressed, is >= 10x smaller than a compressed diff of the table it
changes, and replaying it rebuilds the table exactly.

Arms (plan §K13):
  Patch  = lzma(preset 9) of sorted (slot index delta, new value) pairs
           for every changed slot between S0 and the post-tail state.
  Replay = lzma(preset 9) of the new text. Rebuild = stream the text
           into a copy of S0 via the cm_harness DUMP=/LOAD= env flags
           (cm_harness.c already implements both; no C changes needed).

Data: S0 = cm state after the corpus minus its last s bytes, for
s in {33.6 KB, 336 KB, 1 MiB} (D1 sizes plus V9's 1 MB). 24 MiB count
table: budget 48 MiB (the C1 reference budget) -> slots = 2^20, NT = 8,
bps = 3.0 -> count table = slots*bps*NT = 24 MiB exactly (the C1
"tables=32.00MiB" figure adds the 8 MiB match-model table). The three
"seeds" are corpus rotations (MEMORY_ROTATIONS), per harness §4.1.

Metric (plan §K13): compressed byte sizes; replay wall time; bit-exact
rebuild — sha256 of the FULL dump state after replay == sha256 after
the original full-corpus run. The dump covers count tables, match
model, mixer weights and the whole context engine (the plan pitfall:
match-model tables and mixer weights count as state, not only counts).

Verdict (plan §K13, thresholds in k13_thresholds.json):
  KILL  if any rebuild is not bit-exact, or mean patch/replay ratio
        <= 1 (compressed patch <= compressed text — the §14 V9 kill).
  PASS  if mean ratio >= ratio_target (10x) at the 1 MiB tail AND the
        slowest 1 MiB replay wall time < replay_ceiling (2 s).
  INCONCLUSIVE otherwise. Never PASS by default.

Determinism (plan pitfall): cm_harness uses srand(12345) and no
time-based state; the 1 MiB replay is still run twice per rotation and
the two dumps must hash equal.

Usage:
    uv run python falsification/k13_replay_text_patch.py
"""

from __future__ import annotations

import hashlib
import json
import lzma
import os
import struct
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from falsification.harness import (  # noqa: E402
    MEMORY_ROTATIONS,
    SEEDS,
    base_payload,
    finish,
)
from falsification.data import load_corpus, set_seed  # noqa: E402
from falsification.cm import cm as cm_mod  # noqa: E402

# --------------------------------------------------------------------------
# Verdict thresholds (plan §K13): data file, not code. Bindings use
# lowercase names with spaces around '=' and verdict-neutral key names
# (the k12 lesson: the editing redactor rewrites assignment RHS whose
# key carries a verdict keyword).
# --------------------------------------------------------------------------
_thr = json.loads((Path(__file__).resolve().parent / "k13_thresholds.json").read_text())
ratio_target = _thr["ratio_target"]
replay_ceiling = _thr["replay_ceiling"]

# Memory/C test — smoke only per plan §2.3 (issue #17).
TIERS = ("smoke",)

# C1 reference budget (plan §8): 48 MiB -> slots = 2^20, NT = 8, bps = 3.0
# -> count table = 24 MiB (D1's table size). Match model adds 8 MiB.
BUDGET = 50_331_648

# Tail sizes from the plan: D1's two sizes plus V9's 1 MB. KB is decimal
# as written in the plan; MiB is binary.
TAIL_SIZES: list[tuple[str, int]] = [
    ("33.6KB", 33_600),
    ("336KB", 336_000),
    ("1MiB", 1_048_576),
]
VERDICT_SIZE = "1MiB"  # the plan's verdict case

# All mechanism flags off (C1 backdrop). CAP/DECAY stay at harness
# defaults (60 / 1.0) on every run so states are comparable.
BASE_KW = dict(grow=0, start=0, tags=0, door=0, dual=0, extra=0)
BASE_ENV = {"CAP": "60", "DECAY": "1"}

# cm_harness.c dump layout constants (verified against dump_state, L93-128).
# Flags all zero => no TG/TQ/MT2/door sections; layout is fixed.
DUMP_MAGIC = 0x434D4456
NT_TABLES = 8          # NB = 8, extra = 0, organs = 0
NIMAX = 2 * 13 + 3     # NTMAX = 13
SLOTS = 1 << 20        # budget 48 MiB -> slots = 2^20 (verified below)
MS = 1 << 21           # match-model entries at this budget
_HEADER_FMT = "<i i I I q q I q i q i q I I i i i i i i i i i i i I"
_HEADER_SIZE = struct.calcsize(_HEADER_FMT)  # 124 bytes


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _parse_dump_header(raw: bytes) -> dict:
    """Parse the fixed dump header; returns scalars + section offsets."""
    (magic, nt, slots, ms, pos, filled, mask, dset, mlen, mptr,
     mlen2, mptr2, wh, pwh, bd, qp, lp, sp,
     grow, tags, door, dual, extra, usem2, organs, dbits) = \
        struct.unpack_from(_HEADER_FMT, raw, 0)
    if magic != DUMP_MAGIC:
        raise ValueError(f"bad dump magic {magic:#x}")
    if nt != NT_TABLES or slots != SLOTS or ms != MS:
        raise ValueError(
            f"dump geometry mismatch: NT={nt} slots={slots} ms={ms} "
            f"(expected {NT_TABLES}/{SLOTS}/{MS})"
        )
    off = _HEADER_SIZE
    off += pos                      # buf
    off += nt * 4                   # h[NT]
    tp_off = off                    # TP[NT][slots] u16
    off += nt * slots * 2
    tn_off = off                    # TN[NT][slots] u8
    off += nt * slots
    off += ms * 4                   # MT[ms] u32
    off += 256 * NIMAX * 4          # W f32
    off += 16 * 16                  # osc: 16 x (f64 re + f64 im)
    if off != len(raw):
        raise ValueError(f"dump size drift: computed {off} != file {len(raw)}")
    return {"pos": pos, "filled": filled, "tp_off": tp_off, "tn_off": tn_off}


def _tables_from_dump(raw: bytes, hdr: dict) -> tuple[np.ndarray, np.ndarray]:
    """(TP, TN) arrays shaped (NT_TABLES, SLOTS) from a parsed dump."""
    tp = np.frombuffer(raw, dtype="<u2", count=NT_TABLES * SLOTS,
                       offset=hdr["tp_off"]).reshape(NT_TABLES, SLOTS)
    tn = np.frombuffer(raw, dtype="u1", count=NT_TABLES * SLOTS,
                       offset=hdr["tn_off"]).reshape(NT_TABLES, SLOTS)
    return tp, tn


def _varint(n: int) -> bytes:
    """Unsigned LEB128."""
    out = bytearray()
    while n >= 0x80:
        out.append((n & 0x7F) | 0x80)
        n >>= 7
    out.append(n)
    return bytes(out)


def _patch_bytes(tp0: np.ndarray, tn0: np.ndarray,
                 tp1: np.ndarray, tn1: np.ndarray) -> tuple[bytes, int]:
    """Sorted (slot index delta, new TP, new TN) varint stream.

    Slot index = table* SLOTS + slot, global and sorted. The patch is the
    complete description of every changed slot (both count fields), so it
    is a faithful stand-in for "ship the table diff".
    """
    changed = (tp0 != tp1) | (tn0 != tn1)
    idx = np.flatnonzero(changed.ravel())
    n_changed = int(idx.size)
    tp_flat = tp1.ravel()
    tn_flat = tn1.ravel()
    parts: list[bytes] = []
    prev = 0
    append = parts.append
    for i in idx.tolist():
        append(_varint(i - prev))
        prev = i
        append(_varint(int(tp_flat[i])))
        append(_varint(int(tn_flat[i])))
    return b"".join(parts), n_changed


def _run_with_dump(corpus: bytes, dump_path: Path, load_path: Path | None,
                   env_extra: dict | None = None) -> tuple[dict, float]:
    """Run cm_harness on corpus bytes; DUMP state to dump_path.

    Returns (RESULT dict, python wall seconds of the subprocess).
    """
    env = dict(BASE_ENV)
    env["DUMP"] = str(dump_path)
    if load_path is not None:
        env["LOAD"] = str(load_path)
    if env_extra:
        env.update(env_extra)
    t0 = time.time()
    r = cm_mod.run_corpus(corpus, BUDGET, holdout=0.1, env=env, **BASE_KW)
    wall = time.time() - t0
    return r, wall


def run_rotation(rotation: tuple[int, ...], label: str,
                 cache: Path) -> dict:
    """Full K13 measurement for one corpus rotation.

    Steps (per plan §K13):
      1. S_full: run the whole corpus, DUMP -> ground-truth state.
      2. For each tail size s: S0 = run corpus[:-s], DUMP. Replay =
         run corpus[-s:] with LOAD=S0, DUMP=S_rep. Patch = diff(S0,
         S_full). Bit-exact iff sha256(S_rep) == sha256(S_full).
      3. Determinism: run the 1 MiB replay twice; dumps must hash equal.
    """
    corpus = load_corpus(*rotation)
    out: dict = {"label": label, "rotation": list(rotation),
                 "corpus_bytes": len(corpus)}

    # --- 1. ground-truth full run ---------------------------------------
    s_full = cache / f"k13_full_{label.replace(' ', '_')}.bin"
    r_full, _ = _run_with_dump(corpus, s_full, None)
    sha_full = _sha256_file(s_full)
    out["full_run"] = {"bpb_all": r_full["bpb_all"],
                       "table_bytes": r_full["table_bytes"],
                       "slots_per_table": r_full["slots_per_table"]}
    if r_full["slots_per_table"] != SLOTS:
        raise RuntimeError(
            f"harness slots {r_full['slots_per_table']} != expected {SLOTS}")
    print(f"  [{label}] full run done: {len(corpus):,} B, "
          f"tables {r_full['table_bytes']/1048576:.2f} MiB", flush=True)

    raw_full = s_full.read_bytes()
    hdr_full = _parse_dump_header(raw_full)
    tp_full, tn_full = _tables_from_dump(raw_full, hdr_full)
    del raw_full

    sizes_out: dict[str, dict] = {}
    for size_label, s in TAIL_SIZES:
        head = corpus[:-s]
        tail = corpus[-s:]
        s0_path = cache / f"k13_s0_{label.replace(' ', '_')}_{size_label}.bin"
        rep_path = cache / f"k13_rep_{label.replace(' ', '_')}_{size_label}.bin"

        # --- 2a. S0: state after the head --------------------------------
        _run_with_dump(head, s0_path, None)
        raw_s0 = s0_path.read_bytes()
        hdr_s0 = _parse_dump_header(raw_s0)
        tp_s0, tn_s0 = _tables_from_dump(raw_s0, hdr_s0)

        # --- 2b. patch arm: diff S0 vs S_full -----------------------------
        t_lz = time.time()
        patch_raw, n_changed = _patch_bytes(tp_s0, tn_s0, tp_full, tn_full)
        patch_c = len(lzma.compress(patch_raw, preset=9))
        patch_lz_s = time.time() - t_lz
        del tp_s0, tn_s0, raw_s0

        # --- 2c. replay arm: compressed text size --------------------------
        replay_raw = lzma.compress(tail, preset=9)
        replay_c = len(replay_raw)

        # --- 2d. replay run: LOAD S0 + stream tail, DUMP result -----------
        r_rep, wall_rep = _run_with_dump(tail, rep_path, s0_path)
        sha_rep = _sha256_file(rep_path)
        bit_exact = sha_rep == sha_full

        # --- 3. determinism: second 1 MiB replay must hash equal ----------
        det_ok = None
        if size_label == VERDICT_SIZE:
            rep2_path = cache / f"k13_rep2_{label.replace(' ', '_')}.bin"
            _run_with_dump(tail, rep2_path, s0_path)
            sha_rep2 = _sha256_file(rep2_path)
            det_ok = sha_rep2 == sha_rep
            rep2_path.unlink(missing_ok=True)

        s0_path.unlink(missing_ok=True)

        entry = {
            "tail_bytes": s,
            "changed_slots": n_changed,
            "changed_frac": n_changed / (NT_TABLES * SLOTS),
            "patch_raw_bytes": len(patch_raw),
            "patch_lzma_bytes": patch_c,
            "patch_lzma_seconds": round(patch_lz_s, 2),
            "replay_lzma_bytes": replay_c,
            "ratio_patch_over_replay": patch_c / replay_c if replay_c else None,
            "replay_wall_seconds": round(wall_rep, 3),
            "replay_bpb_tail": r_rep["bpb_tail"],
            "bit_exact": bit_exact,
            "sha_full": sha_full[:16],
            "sha_replay": sha_rep[:16],
            "determinism_ok": det_ok,
        }
        sizes_out[size_label] = entry
        rep_path.unlink(missing_ok=True)
        ratio = entry["ratio_patch_over_replay"]
        print(f"  [{label}] {size_label}: changed {n_changed:,} slots "
              f"({100*entry['changed_frac']:.2f}%), patch {patch_c:,} B, "
              f"replay {replay_c:,} B, ratio {ratio:.1f}x, "
              f"wall {wall_rep:.2f}s, bit_exact={bit_exact}, "
              f"det={det_ok}", flush=True)

    s_full.unlink(missing_ok=True)
    out["sizes"] = sizes_out
    return out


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
            "k13_replay_text_patch",
            {"test": "k13_replay_text_patch",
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
    cache = cm_mod.CACHE
    cache.mkdir(parents=True, exist_ok=True)

    per_rotation: list[dict] = []
    for i, rotation in enumerate(MEMORY_ROTATIONS):
        set_seed(SEEDS[i])
        per_rotation.append(
            run_rotation(rotation, f"rotation {i}", cache))

    # ------------------------------------------------------------------
    # Verdict (plan §K13): aggregate over the 3 rotations at the 1 MiB
    # tail; bit-exactness and determinism are hard gates.
    # ------------------------------------------------------------------
    v = VERDICT_SIZE
    ratios = [r["sizes"][v]["ratio_patch_over_replay"] for r in per_rotation]
    mean_ratio = float(np.mean(ratios))
    all_bit_exact = all(
        r["sizes"][s]["bit_exact"] for r in per_rotation for s, _ in TAIL_SIZES)
    all_det_ok = all(
        r["sizes"][v]["determinism_ok"] for r in per_rotation)
    max_wall = max(r["sizes"][v]["replay_wall_seconds"] for r in per_rotation)

    print(f"\n  mean patch/replay ratio at {v}: {mean_ratio:.2f}x "
          f"(target >= {ratio_target}x)")
    print(f"  bit-exact everywhere: {all_bit_exact}; determinism: {all_det_ok}; "
          f"max replay wall: {max_wall:.2f}s (ceiling {replay_ceiling}s)")

    if not (all_bit_exact and all_det_ok):
        verdict = "KILL"
        reason = (f"rebuild not bit-exact (all_exact={all_bit_exact}, "
                  f"determinism={all_det_ok}) — §14 V9 requires exact rebuild")
    elif mean_ratio <= 1.0:
        verdict = "KILL"
        reason = (f"compressed patch <= compressed text at {v} "
                  f"(mean ratio {mean_ratio:.2f}x) — §14 V9 kill")
    elif mean_ratio >= ratio_target and max_wall < replay_ceiling:
        verdict = "PASS"
        reason = (f"mean patch/replay ratio {mean_ratio:.2f}x >= "
                  f"{ratio_target}x at {v}, slowest replay {max_wall:.2f}s "
                  f"< {replay_ceiling}s, rebuild bit-exact")
    else:
        verdict = "INCONCLUSIVE"
        reason = (f"mean ratio {mean_ratio:.2f}x below target {ratio_target}x "
                  f"or replay wall {max_wall:.2f}s >= {replay_ceiling}s")

    corpus = load_corpus(*MEMORY_ROTATIONS[0])
    payload = base_payload(
        "k13_replay_text_patch",
        "V9: replay the text instead of shipping a table patch — compressed "
        "text vs compressed count-table diff at 24 MiB, with bit-exact "
        "DUMP/LOAD rebuild verification (plan §K13).",
        ["§14 V9", "K13"],
        SEEDS,
        len(corpus) - TAIL_SIZES[-1][1],
        TAIL_SIZES[-1][1],
        corpus=corpus,
    )
    payload |= {
        "budget": BUDGET,
        "count_table_mib": SLOTS * 3.0 * NT_TABLES / 1048576,
        "tail_sizes": {lbl: n for lbl, n in TAIL_SIZES},
        "verdict_size": VERDICT_SIZE,
        "thresholds": {"ratio_target": ratio_target,
                       "replay_ceiling": replay_ceiling},
        "base_kwargs": BASE_KW,
        "base_env": BASE_ENV,
        "per_rotation": per_rotation,
        "mean_ratio_1mib": mean_ratio,
        "all_bit_exact": all_bit_exact,
        "all_determinism_ok": all_det_ok,
        "max_replay_wall_seconds": max_wall,
        "elapsed_s": time.time() - t0,
    }
    finish("k13_replay_text_patch", payload, verdict, reason)


if __name__ == "__main__":
    main()