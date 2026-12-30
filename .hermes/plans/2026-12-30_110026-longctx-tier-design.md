# Long-Context Tier Harness — Design Notes (Issue #17)

> **For Hermes:** Use subagent-driven-development skill to implement this plan task-by-task.
> Code is UNBLOCKED: PR #9 merged 2026-12-30T17:48Z as `5a5c4100` (closes #7, #11).
> Issue: https://github.com/claysauruswrecks/tinylab/issues/17 — "Work order is self-contained."

**Goal:** Add long-context tiers (smoke / 16k / 128k / bonus 1M) to the falsification suite in
`falsification/`, keeping the smoke tier unchanged and default. One tier switch, one data rule,
one metric set, one verdict rule — shared by K40–K43 (#13–#16).

**Architecture:** A new `falsification/tiers.py` holds the tier table + data rules. Each test
declares `TIERS`; `run_all.py` and per-test CLIs gain `--tier` (comma list) + `FALSIFICATION_TIER`
env. `harness.finish()` writes one JSON per (test, tier): `results/<test>__<tier>.json`; smoke
keeps `results/<test>.json`. Verdicts combine per issue §6 (production = 16k+128k; 1M bonus).

**Tech Stack:** Python 3, torch 2.15.0 CPU, `time.perf_counter`, `resource.getrusage`,
pyarrow (HF cache reads), existing `falsification/` harness primitives.

**Status:** Design notes only. No code written yet. All "proposed" issue defaults are confirmed
or changed below, per issue §11 ("values marked 'proposed' are design defaults for the
implementer to confirm or change, and to record").

---

## 1. Verified facts (probes run 2026-12-30, on this box)

### 1.1 Machine
- Apple M4 Max, `hw.ncpu` = **16** logical cores, `hw.memsize` = 51,539,607,552 = **48 GiB**
  unified memory.
- **Discrepancy vs issue §4:** the issue says "This box has 8 cores." Measured: 16. The suite
  default of 12 threads (≤ 16) stands. Record the measured core count in the env stamp.
- **Discrepancy vs Dec-1 benchmark:** that run was on a 128 GB M4 Max. This box has 48 GB.
  All Dec-1 numbers are reference-only; the baseline run (issue §7 gate) must re-measure here.

### 1.2 Corpus sizes (re-measured via `load_corpus`, local cache, after header/footer removal)
| Book | id | Measured bytes | Issue's number | Match |
|---|---:|---:|---:|---|
| Shakespeare | pg100 | 5,422,625 | 5,422,625 | ✓ |
| War and Peace | pg2600 | **3,274,132** | 3,274,134 | ✗ (−2 B) |
| Moby Dick | pg2701 | 1,234,548 | 1,234,548 | ✓ |
| Pride and Prejudice | pg1342 | 737,948 | 737,948 | ✓ |

- The 2-byte pg2600 difference does not change any tier arithmetic (pg2600 is not the binding
  corpus for any tier). **Record the measured value as authoritative** in the baseline log.
- Suite is byte-level: 1 byte = 1 token.

### 1.3 Tier-fit arithmetic (Shakespeare pg100, the binding book)
Held-out need = `N_eval × L + 1` bytes (N_eval = 4 proposed; +1 = next-byte target, issue §3.4 rule 2).

| Train size | Bytes left after train | 16k need 65,537 | 128k need 524,289 | ladder 524k need 2,097,153 | 1M need 4,194,305 |
|---|---:|---|---|---|---|
| 1 MiB (VERDICT_TRAIN) | 4,374,049 | ✓ (huge margin) | ✓ (margin 3.85M) | ✓ (margin 2.28M) | ✓ **margin 179,744 B (4.1%)** |
| 4 MiB (CONFIRM_TRAIN) | 1,228,321 | ✓ | ✓ (margin 704k) | ✗ | ✗ |

- **Conclusion:** Gutenberg books cover smoke/16k/128k and even 1M at the standard 1 MiB verdict
  train — but the 1M margin is only 4.1%, and any larger train or larger N_eval breaks it.
  This is exactly when the HF-dataset fallback (issue §3.4 rule 5) engages. See §3.

### 1.4 Code anchors (verified on master `5a5c4100`)
- `falsification/harness.py`: `SEEDS` L47, `EXIT` L57 (PASS=0/KILL=1/INCONCLUSIVE=3),
  `SMOKE_TRAIN`/`VERDICT_TRAIN`/`CONFIRM_TRAIN` L60-62, `decide` L99, `decide_parity` L115,
  `decide_floor` L145, `wall_tok_s` L230, `wall_tok_s_by_arm` L240, `finish` L271.
- `falsification/data.py`: `BOOK_SEPARATOR = b"\n\n"` L65, `load_corpus` L119,
  `overlap_fraction` L140 (32-byte windows), `neural_eval_split` L223 (PR #9 in-book split).
- `falsification/run_all.py`: `TESTS` dict L37, `PHASES` L60, CLI L99-101 — only
  `--skip`/`--only`/`--phase`. **No tier switch yet.**
- `tinylab/infer.py`: `generate` L188, `use_recurrent` flag L208 (recurrent path L262+);
  default path calls `model.body()` on the full prefix per token (issue §1, L274-329).
- `falsification/k4_hybrid.py`: `TRAIN_BYTES` 256 KiB / `TEST_BYTES` 64 KiB / `SEQ_LEN` 64 /
  `EPOCHS` 2 (L78-81).
- Test CLIs: K19 L574-578 (`--smoke`, `--save-ckpt`, `--mixer-epochs`), K20 L528 (`--smoke`).
  **No tier switch yet.**

### 1.5 HF cache inventory (for the rule-5 fallback, `~/.cache/huggingface/hub`)
| Dataset | Size | Form | Text column |
|---|---:|---|---|
| `nvidia/Nemotron-Pretraining-Specialized-v1.1` | **32 GB** | parquet, 5 configs | `text` |
| `nvidia/Nemotron-Math-Proofs-v2` | 17 GB | JSONL | all strings |
| `nvidia/Nemotron-RL-math-stack_overflow` | 271 MB | JSONL | `question` |
| `nvidia/OpenCodeReasoning` | (split_0) | parquet | `input` |
| `littlelearner/LittleCurriculum-Chat` | 120 MB | parquet | math / general_knowledge |
| others (mathcamps, SFT-v4, RL-math*) | ≤ 68 MB | mixed | — |

- **Offline loading pattern already exists:** `scripts/count_dataset_tokens_exact.py` walks the
  HF cache directly (no network), reads parquet via `pyarrow` and JSONL via line iteration, and
  counts UTF-8 bytes (`len(str(val).encode("utf-8"))`) — exactly the suite's byte-level model.
- **Only `Nemotron-Pretraining-Specialized-v1.1` (32 GB) is large enough** for 4 × 1 MiB held-out
  windows with room to spare.

---

## 2. Design decisions (confirm / change / record — issue §11)

### 2.1 Tier table — CONFIRM (issue §3.1)
`falsification/tiers.py` holds one table: name, context length L, role, data rules.

| tier | L (tokens = bytes) | role | default |
|---|---:|---|---|
| `smoke` | current lengths (SEQ_LEN 64, 64 KiB test) | fast check, keeps all current results comparable | **yes** |
| `16k` | 16,384 | main production target | no |
| `128k` | 131,072 | main production target | no |
| `1m` | 1,048,576 | bonus target (8× of 131,072) | no |

Ladder lengths for extrapolation only (NOT verdict tiers): 32,768 / 65,536 / 262,144 / 524,288.

### 2.2 Tier switch — CONFIRM (issue §3.2)
- `--tier {smoke,16k,128k,1m}` on each neural test and on `run_all.py`; accepts a comma list
  (`--tier smoke,16k,128k`). Default `smoke`.
- Env `FALSIFICATION_TIER`, same values. **CLI flag wins.**
- Keep `--smoke` with its current meaning (1 seed, smaller train).
  `--smoke` + a non-smoke tier → **clear error, exit 2** (argparse error).
- Tier table lives in `falsification/tiers.py` only (single source of truth).

### 2.3 Per-test tier declaration — CONFIRM (issue §3.3), with one decision recorded
- Each test declares `TIERS = (...)`, e.g. `("smoke",)` or `("smoke", "16k", "128k", "1m")`.
- Requested tier not declared → result with `"tier_status": "not_applicable"` + reason,
  **exit 3 (INCONCLUSIVE), never 0**.
- Memory/C tests (K0, K1, K2, K11, K12, K13, K21, K22) declare `smoke` only (streaming byte
  models; a later issue may add long-context variants).
- **Decision (recorded):** K20 (and any test that resets state every 64 bytes) declares long
  tiers as **throughput-only with the reset KEPT** (`"state_reset": 64` in the JSON). Removing
  the reset changes model semantics and is out of scope for #17 (issue §8: "no model
  architecture changes"). A later issue can add a no-reset long-context variant.

### 2.4 Data rules — CONFIRM with the HF fallback made concrete (issue §3.4 + owner input)
Owner direction (Dec 30): when the books are not enough for the longer-context windows, use the
cached HF datasets on disk with the existing offline loading code. **Adopted**, as follows:

1. **Default held-out = Gutenberg in-book split** (issue rule 1): train `corpus[:train_bytes]`,
   test `corpus[train_bytes : train_bytes + test_bytes]`, default corpus
   `load_corpus(100, 2600, 2701, 1342)`. Never `corpus[-test_bytes:]` (the #7 bug, now fixed).
   This covers smoke / 16k / 128k and 1M at 1 MiB train (§1.3).
2. **N_eval = 4 windows per tier — CONFIRM.** Record `N_eval` in every result.
3. **Single-book rule** (issue rule 3): held-out slice stays inside one book where possible.
   If a larger train moves the test start past the end of Shakespeare, the tier is INCONCLUSIVE
   for quality unless rule 5 applies.
4. **Overlap checks are mandatory and recorded** (issue rule 4): `overlap_fraction` (32-byte
   windows) < 0.01, plus a 256-byte window check, plus `assert_split`. Record both overlap
   numbers. **This applies even when the held-out source changes to HF** — Nemotron
   (math/code/logic domain) vs Gutenberg (literary domain) overlap is expected ≈ 0, but the
   check is what makes it verified rather than assumed.
5. **Rule-5 fallback order, made concrete** (record which step in `"data_rule"`):
   - **(a) cached HF dataset — PREFERRED over a fresh Gutenberg download**, because it is
     offline and already pinned on disk. Source: `nvidia/Nemotron-Pretraining-Specialized-v1.1`
     (32 GB, `text` column). Pin by **repo id + snapshot revision (commit hash) + sha256 of the
     extracted byte slice**. Load offline from `~/.cache/huggingface/hub` (pattern:
     `scripts/count_dataset_tokens_exact.py`); set `HF_HUB_OFFLINE=1` so no network is touched
     at verdict time.
   - **(b) join documents with `BOOK_SEPARATOR`** (`b"\n\n"`): Nemotron docs are small, so a
     1 MiB window will span many docs. Record **every join offset**; do **not** score positions
     in the first 64 bytes after a join in the position-bucket bpb (text there follows a doc
     break). This is the expected path for the 1M tier at larger train sizes.
   - **(c) timing-only synthetic stream** as last resort: `"timing_only_stream": true`; never
     for bpb, needle, or verdict quality.
6. **Training length** (issue rule 6): long tiers train at context length L, keeping the same
   number of training tokens as the smoke verdict run of that test (unless declared otherwise).
   Record `train_tokens`, `seq_len`, `epochs`. If a test cannot train at length L (memory),
   record the length that ran and mark `"trained_at": <length>`; say plainly whether the result
   is long-context training or length extrapolation.
   - **Risk recorded:** training the composition production config at 128k/1M on a 48 GiB box
     is unproven (Dec-1 trained at 131k on a 128 GB box). The `trained_at` marker covers it.
7. **Record in every tier result:** `corpus_sha256`, book ids (or HF repo+revision), train and
   test byte ranges, `N_eval`, `data_rule`, overlap numbers.
8. **Domain-comparability note (recorded):** smoke bpb (Gutenberg) and long-tier bpb (possibly
   HF/Nemotron domain) are **not comparable across sources**. Paired comparisons within a tier
   (baseline vs treatment, same held-out text, same seed) remain valid. The `data_rule` field
   makes the source explicit per result.

### 2.5 Metrics per tier — CONFIRM order and values (issue §4), with decode applicability decided
Report in this order; **wall tok/s first**:
1. **Training wall tok/s** at tier length, per arm, fixed threads, via `wall_tok_s_by_arm`.
   Count all epochs in `train_tokens`.
2. **Prefill tok/s:** one forward pass over a prompt of length L, per arm.
3. **Decode tok/s** at context L: generate a fixed **64 tokens** (CONFIRM) after a prompt of
   length L. Report the **default full-prefix path** and the **recurrent path** separately;
   record which path ran.
   - **Decision (recorded):** the two-path decode metric runs on the **production composition
     config via `tinylab/infer.py`** (`generate(..., use_recurrent=False/True)`) — that is where
     both paths exist. Falsification toy models (K4, K20 SpinorCore, etc.) have no
     cache/recurrent distinction: each declares its decode path(s) in its `TIERS` declaration or
     marks decode `not_applicable` with a reason. The harness provides a generic sequential
     decode timer (prompt L → generate N tokens, whatever path the model exposes).
4. **Peak RSS** (bytes) for training, prefill, decode; plus **cache/state bytes per layer** where
   the model exposes them. Mechanism: `resource.getrusage(RUSAGE_SELF).ru_maxrss` (macOS reports
   bytes; normalize per platform and record the unit).
5. **bpb by position bucket** — CONFIRM the bucket list: [0,64), [64,1K), [1K,4K), [4K,16K),
   [16K,32K), [32K,64K), [64K,128K), [128K,256K), [256K,512K), [512K,1M). Use only buckets
   inside the tier length. Report mean bpb per bucket per seed.
6. **Needle / passkey probe** — CONFIRM: 8 random-byte passkey at depths 10% / 50% / 90% of L,
   fixed cue byte string, same passkeys+depths for baseline and treatment (paired by seed).
   Report recall per depth + bpb of the passkey answer bytes. Near-zero recall for a small byte
   model is a valid result. **Gate: needle probe runs on long tiers only — the smoke tier must
   stay bit-identical, so no new metric may execute at smoke.**
7. **Environment stamp:** commit, machine, thread count (`OMP_NUM_THREADS`,
   `torch.get_num_threads()`), dtype, tier, path, `data_rule`.

**Timing hygiene — CONFIRM (issue §4), per the #11 rule already in the falsification-battery
skill:**
- Time only model work. Diagnostics (causality, mixing, norm drift, overlap, needle setup)
  run **outside** the timed region.
- `time.perf_counter`, raw seconds, round only the final tok/s.
- 1 warm-up pass, then ≥ 3 timed repeats; report median and spread.
- Compare arms only at the same thread count, machine, commit, dtype, tier.
- Default 12 threads; `FALSIFICATION_THREADS` overrides; **do not compare across thread
  counts**. (This box: 16 cores measured — 12 threads is valid; record it.)

### 2.6 The 1M tier policy — CONFIRM (issue §5)
1. **Direct measurement first** if peak RSS stays inside the memory limit and the run stays
   inside the time budget. Record that the number is measured.
2. **Extrapolation when direct is not possible:** measure at 16k/32k/65k/128k/262k (+524k if it
   fits); fit time-per-token (or decode step time) vs T with a stated model — constant `a`,
   linear `a + b·T`, or quadratic total `a·T + c·T²`; choose by residuals; report fit,
   residuals, and the extrapolated value at 1,048,576. Mark every extrapolated value
   `"extrapolated": true`.
3. **Quality at 1M:** extrapolate bpb/needle only as a trend line, labeled extrapolated.
   **An extrapolated quality value can never give PASS.**
4. **Budgets:** `--time-budget-s` per tier and `--rss-limit-bytes`. No measured default yet —
   the baseline run (issue §7 gate) sets them and the PR records them. Proposed rule (CONFIRM
   as the starting point): tier time budget = a fixed multiple of that tier's baseline wall time
   on the same machine; record the multiple.
5. **Timeouts / OOM:** write the tier result as INCONCLUSIVE with `"tier_status": "timeout"` or
   `"oom"`, the largest length that ran, exit 3. Never crash, never write PASS.

**Feasibility estimate (reference-only, from Dec-1 on a different machine + larger l5 model):**
- Eager decode degrades ~quadratically: 1.5 tok/s @16k → 0.2 tok/s @131k. Extrapolating the
  per-step cost as O(T): ~0.025 tok/s @1M → 64 tokens ≈ **43 min per arm** (within a generous
  budget, but slow).
- Recurrent decode is O(1)-per-token but degraded with length on Dec-1 (17 → 5.1 tok/s
  16k→128k); at 1M expect further degradation and memory pressure.
- Prefill on the SSD composition model is ~O(T): Dec-1 ~25k tok/s @131k → ~42 s @1M if linear.
- **This box has 48 GiB (vs Dec-1's 128 GiB)** → 1M direct measurement is plausible for
  inference, uncertain for training. The `trained_at` fallback (§2.4 rule 6) and the
  INCONCLUSIVE-on-OOM path (§2.6 rule 5) cover the downside. The baseline run sets real budgets.

### 2.7 Verdict rules — CONFIRM (issue §6)
1. **One verdict per tier** from the existing `decide` / `decide_parity` / `decide_floor`,
   applied to that tier's declared paired metric (bpb gain for quality tests; wall tok/s ratio
   for throughput tests). Throughput tests state their minimum tok/s gain for PASS and quality
   floor (max bpb regression) in their thresholds file.
2. **Smoke stays as it is** — the smoke verdict is the current verdict; it does not change.
3. **Production verdict** uses 16k + 128k: KILL if either is KILL; PASS only if both PASS;
   INCONCLUSIVE otherwise.
4. **Bonus verdict:** 1M reported separately. A measured 1M KILL is reported but does not change
   the production verdict. An extrapolated 1M result is never PASS.
5. **Mixed results are kept** (PASS smoke + KILL 128k is reported as-is; never averaged away).
6. **Output:** `finish()` writes `results/<test>__<tier>.json` with `tier`, `context_length`,
   `tier_status`, `extrapolated`, and the §4 metrics. **Smoke keeps `results/<test>.json`** so
   current readers do not break. Multi-tier run exit code = production-verdict exit code;
   smoke-only run = smoke verdict exit code (as today).
   - Edge: a tier that is not_applicable / timeout / oom → INCONCLUSIVE for that tier; the
     production combination treats an INCONCLUSIVE tier per rule 3 (→ INCONCLUSIVE overall).

### 2.8 Baseline (issue §7 gate) — decision recorded
- **K4 standard model, unchanged** = the falsification-suite reference; run at smoke / 16k /
  128k / 1M (measured or extrapolated) through the new harness.
- **Composition production config** (`experiments/composition-d256-l3-r3-w128-optimized.yaml`)
  "where it runs" = the production reference for the **decode-path** metrics (16k/128k/1M).
  - **Open question (implementation):** which checkpoint? Dec-1 used
    `final_composition__d256__5l256__...` (an **l5** model); the current production config is
    **l3/r3** — different. If no l3 checkpoint exists, record: throughput baseline on the
    production config with the available checkpoint or freshly initialized weights (timing is
    architecture-determined, not weight-determined), and quality (bpb) baseline from K4 only.
    Do **not** train a new l3 checkpoint inside #17 (out of scope, expensive).
- Record results in a **new wiki research log**, linked from `wiki/log.md` and `wiki/index.md`
  (issue §7 gate; llm-wiki conventions).

---

## 3. HF-dataset fallback — the owner's question, answered in design terms

**Question (owner, Dec 30):** if the books are not enough for the longer-context windows, can we
use the cached HF datasets on disk with the existing offline loading code?

**Answer: yes — adopted as the concrete rule-5(a)/(b) source.** Rationale and constraints:

- **The books run out:** at 1 MiB train the 1M tier fits Shakespeare with only a 4.1% margin
  (179,744 B); at 4 MiB train it does not fit at all (§1.3). The HF fallback is therefore
  needed for 1M at larger train sizes and for the 524k ladder at 4 MiB train.
- **The source is on disk and offline:** `nvidia/Nemotron-Pretraining-Specialized-v1.1`
  (32 GB, `text` column) is the only cached dataset large enough. `scripts/count_dataset_tokens_exact.py`
  already demonstrates the offline load pattern (direct cache walk, pyarrow/JSONL, UTF-8 byte
  counting = the suite's byte-level model). No network at verdict time (`HF_HUB_OFFLINE=1`).
- **Preference over a fresh Gutenberg download (rule 5a as literally written):** a new PG book
  needs network + a new pin; the HF dataset is cached, pinned by snapshot revision, and large.
  So the order becomes: in-book Gutenberg → cached HF dataset (5a) → joined HF docs (5b) →
  timing-only synthetic (5c). Record which step in `data_rule`.
- **Single-doc rule vs joins:** Nemotron docs are small, so a 1 MiB window spans many docs →
  use rule 5(b): join with `BOOK_SEPARATOR`, record every join offset, exclude the first 64
  bytes after each join from the position-bucket bpb.
- **Mandatory overlap checks** (§2.4 rule 4) even across domains; record the numbers.
- **Pinning + provenance:** repo id + snapshot revision + sha256 of the extracted byte slice;
  record the license (NVIDIA — not public domain; fine for internal falsification artifacts,
  but stated).
- **Keep Gutenberg as the default held-out for smoke/16k/128k** (issue rule 1; it fits). The HF
  datasets are the fallback, not the default.

---

## 4. Implementation plan (code unblocked — PR #9 merged)

Branch: `feat/issue-17-longctx-tiers` off master `5a5c4100`. One PR closes #17; **do not merge**
(issue §7 gate). Follow subagent-driven-development: fresh subagent per task, two-stage review.

### Task 1 — `falsification/tiers.py` (tier table + data rules + HF loader)
- **Create:** `falsification/tiers.py`.
- Contents: `TIERS` table (name → L, role, default); `LADDER_LENGTHS`; `N_EVAL = 4`;
  `resolve_tier(cli_value, env_value)` (CLI wins, default smoke); `--smoke`-conflict error
  helper; bucket-edge list; `data_rule` constants.
- **HF loader:** `load_hf_holdout(repo, revision, config, n_bytes, sha256_expected)` — reads
  offline from `~/.cache/huggingface/hub` (pyarrow for parquet, line iteration for JSONL),
  returns `(bytes, doc_offsets)`; joins with `BOOK_SEPARATOR`, records join offsets; verifies
  sha256. Pin: `nvidia/Nemotron-Pretraining-Specialized-v1.1`.
- **Test:** `tinylab/tests/test_longctx_tiers.py` — tier table values, default tier, CLI/env
  precedence, `--smoke` conflict error, bucket edges. (TDD: write failing tests first.)
- **Verify:** `cd tinylab && uv run pytest tests/test_longctx_tiers.py -v`; `py_compile`
  `falsification/tiers.py`; scan for `***` scrubbing artifacts.

### Task 2 — harness tier plumbing (`harness.py` + `run_all.py`)
- **Modify:** `falsification/harness.py` — `finish()` gains tier-aware output naming
  (`results/<test>__<tier>.json`; smoke keeps `results/<test>.json`), stamps `tier`,
  `context_length`, `tier_status`, `extrapolated`, `data_rule`, overlap numbers; add verdict
  combination helper (production = 16k+128k per §2.7) and the multi-tier exit-code rule.
  Additive only — **do not change smoke `finish()` behavior or any verdict math** (the #7/#11
  discipline).
- **Modify:** `falsification/run_all.py` — add `--tier` (comma list) + `FALSIFICATION_TIER`
  env; pass the tier to each test subprocess; registry `TESTS`/`PHASES` unchanged.
- **Test:** extend `test_longctx_tiers.py` — verdict combination (KILL-if-either, PASS-only-if-
  both, else INCONCLUSIVE), smoke filename unchanged, multi-tier exit code, timeout/oom →
  INCONCLUSIVE + exit 3 path.
- **Verify:** pytest; `py_compile` both files; `run_all.py --help` shows `--tier`.

### Task 3 — per-test `TIERS` declarations (K4 baseline first)
- **Modify:** `falsification/k4_hybrid.py` — declare `TIERS = ("smoke", "16k", "128k", "1m")`
  (K4 is the suite reference; small model, trains at L per §2.4 rule 6). Wire `--tier` into its
  CLI; train at context length L with the same train-token count as the smoke verdict run;
  record `train_tokens`/`seq_len`/`epochs`/`trained_at`.
- **Modify:** the neural tests' declarations per issue §3.3 (K19/K20 etc.); memory/C tests
  (K0,K1,K2,K11,K12,K13,K21,K22) declare `("smoke",)` only.
- **Test:** a declaration test asserting every registered test has `TIERS` and that declared
  tiers ⊆ the tier table; K20 declares `state_reset: 64` for long tiers.
- **Verify:** pytest; `py_compile` each touched module.

### Task 4 — metrics (prefill / decode / RSS / bpb buckets / needle)
- **Modify:** `falsification/harness.py` (or a new `falsification/longctx_metrics.py`) —
  prefill timer, generic sequential decode timer, peak-RSS sampler (per phase), position-bucket
  bpb scorer (with join-offset 64 B exclusion), needle/probe builder (8-byte passkey, depths
  10/50/90%, fixed cue, paired by seed). **All new metrics gated to non-smoke tiers** so smoke
  stays bit-identical.
- **Decode two-path:** a composition-config baseline runner that calls `infer.generate(...,
  use_recurrent=False/True)` at each tier and times both paths (the §2.5 decision).
- **Test:** `test_longctx_tiers.py` — bucket edges, join-offset exclusion, needle pairing,
  RSS sampler returns bytes, decode timer excludes diagnostics (#11 rule), warm-up + ≥3 repeats
  + median/spread.
- **Verify:** pytest; smoke re-run of K4 produces a **bit-identical** verdict + filename
  (issue §7 gate: before/after table for K4, K19, K20).

### Task 5 — baseline run + wiki research log
- **Run:** K4 (and the composition config for decode, per the §2.8 checkpoint decision) at
  smoke / 16k / 128k / 1M (measured or extrapolated), 12 threads, `python -u`, logs to file.
  Set the `--time-budget-s` / `--rss-limit-bytes` defaults from the measured baseline (§2.6
  rule 4).
- **Create:** `wiki/research-logs/2026-12-30-long-context-tier-baseline.md` (llm-wiki
  conventions: frontmatter, sources, link from `wiki/log.md` + `wiki/index.md`). Record the
  before/after smoke table for K4/K19/K20 (issue §7 gate).
- **Verify:** research log links resolve; baseline numbers carry thread count + machine stamp.

### Task 6 — close-out
- **Diff every shared file** (`harness.py`, `run_all.py`, `data.py`, registry) before commit —
  legitimate work vs debris (falsification-battery skill §5).
- Revert smoke-artifact churn; `git status --short` clean except real artifacts.
- **One PR** closes #17; **do not merge** (issue §7 gate; merge is reserved to the owner).
- PR body: tier table, confirmed/changed defaults, baseline table, 1M measured-vs-extrapolated
  status, the `data_rule` provenance (incl. HF fallback if used), test count.

---

## 5. Risks, tradeoffs, open questions

- **R1 — 48 GiB box vs 1M tier.** Direct 1M measurement may OOM (training especially). Mitigation:
  §2.6 policy (extrapolate, `trained_at`, INCONCLUSIVE-on-OOM). The baseline run sets real
  budgets; nothing is hard-coded.
- **R2 — Smoke-tier regression.** Any change to shared `finish()`/verdict paths risks breaking
  the "smoke stays bit-identical" gate. Mitigation: additive-only changes + the K4/K19/K20
  before/after table (Task 5) + the existing 29-test suite must still pass.
- **R3 — HF domain mismatch.** Nemotron held-out text ≠ Gutenberg domain → cross-source bpb is
  not comparable. Mitigation: `data_rule` + the §2.4 rule-8 note; paired within-tier comparisons
  only.
- **R4 — pg2600 2-byte discrepancy.** Measured 3,274,132 vs issue's 3,274,134. No tier arithmetic
  depends on it; record the measured value as authoritative.
- **R5 — Composition l3 checkpoint availability** (§2.8 open question). If absent, the decode
  quality baseline falls back to K4; record plainly.
- **Open question 1:** Confirm N_eval = 4 is enough for the 1M tier's paired-by-seed needle
  recall (4 windows × 3 seeds = 12 recall samples per depth). The issue proposes 4; we confirm
  but flag the small sample.
- **Open question 2:** Whether the 1M tier should also run at CONFIRM_TRAIN (4 MiB) once a
  suitable HF holdout is pinned — that is when the HF fallback is mandatory. Propose: yes, as a
  follow-up issue, not inside #17 (scope control).
- **Out of scope (issue §8, unchanged):** smoke lengths/thresholds/verdicts; model architectures;
  GPU runs; #11 timing fix (done) and #12 reruns (separate); the `infer.py` full-prefix decode
  fix (this issue only times and names both paths).

---

## 6. Dependency status (updated 2026-12-30 post-merge)

- **#7 / PR #9:** MERGED `5a5c4100` → #7, #11 CLOSED.
- **#12 (K19/K20 reruns):** now UNBLOCKED — the declared next Phase-2 step (replace provisional
  verdicts). Separate from #17; can run before or after.
- **#17 harness code:** now UNBLOCKED (was "start the code after PR #9 is merged").
- **Downstream #13–#16 (K40–K43):** unblocked once #17 lands (they consume this harness).