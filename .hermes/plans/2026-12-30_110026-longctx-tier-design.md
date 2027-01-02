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

**Revision 2 (2026-12-31):** revised per the PR #21 review ("needs changes before code
lands"). All five must-fix items (M1–M5) and all six should-fix items (S1–S6) are addressed;
nice-to-haves are adopted where cheap. Branch rebased onto master `729f4554` (merge of
PR #27). Every new code anchor was re-verified against the working tree (§1.6).

**Revision 3 (2026-12-31):** folds in the five non-blocking implementation notes (N1–N5)
from the PR #21 final review (approved on content). These notes **override conflicting
details** in this document (§0b). Implementation branch:
`feat/issue-17-longctx-tiers-impl`, off master `8504a4d6`.

---

## 0. Review response (rev 2) — where each item is addressed

The PR #21 review (head `65d3c4cb`) verdict: **"needs changes before code lands."** Every
must-fix and should-fix item is fixed below; the nice-to-haves are adopted. All review code
anchors were re-verified against the working tree before writing (§1.6).

| Item | Fix (short) | Where |
|---|---|---|
| M1 — #18 dependency, decode crash | #18 named a hard dependency; each decode path wrapped (`path_status: "error"` → INCONCLUSIVE) — refined by N2 (child-process runner) and N5 (default-path timing stays a valid baseline); bpb/needle scored with **teacher-forced logits**, not `generate`; pinned timing kwargs; `infer.py` blob SHA stamped; re-baseline planned after #18 | §2.5 metric 3, §2.6, §5 R6 |
| M2 — wrong K4 file | K4-big (`k4_big_hybrid`, the registered baseline) named explicitly; `seq_len` passed as an **argument** (module constants untouched); per-tier held-out source documented; smoke-vs-long bpb marked non-comparable | §2.4 rule 1, §2.8, §4 task 3 |
| M3 — zero training steps at 1M | Protocol split: (a) throughput-only fixed-step timing, (b) quality = smoke-train + length-extrapolate **or** continue-training with a stated budget; `optimizer_steps` recorded; 0-window guard → INCONCLUSIVE `"untrained"`; the two 131k claims reconciled with sources | §2.4 rule 6 |
| M4 — peak RSS per phase | Fresh **child process** per (test, tier, phase); peak read via the child's own `RUSAGE_SELF` `ru_maxrss` (N1 supersedes `RUSAGE_CHILDREN`); tier passed via env / `main(tier=...)`, not suite `sys.argv` | §2.5 metric 4, §4 task 2 |
| M5 — needle power/controls | Primary gate = **continuous paired metric** (answer-byte bpb, true key vs wrong key, expected null 0); positive control inside the receptive window; K4 declared **negative control**; multi-key NIAH per window (RULER style); binary recall demoted to secondary | §2.5 metric 6 |
| S1 — position-encoding policy | `rope_base` / scaling / `trained_at`-vs-eval-L recorded per result; production-config analysis (SWA w64 + no-RoPE cross-round attention → SSD-state risk, not RoPE); global-attention arms (K41/K42) need YaRN/NTK | §2.5 metric 7, §2.9 |
| S2 — decode time at 1M | Fixed **8-step** timing after warm-up; `tok/s = 1 / median(step time)`; step count stated in the result | §2.5 metric 3 |
| S3 — unsourced numbers | Dec-1 prefill cited (24,892 tok/s @131k eager, research log); `n_rounds: 2` read from the YAML, not the filename | §2.6, §2.8, §2.5 metric 7 |
| S4 — exit 2 must not look like INCONCLUSIVE | `--smoke` + long-tier conflict checked in `run_all` **before** any test runs; usage error, exit 64 (EX_USAGE), not in `STATUS_BY_EXIT` | §2.2 |
| S5 — bucket-bpb scope | Label `"no-degradation-only"` on joined docs (and on Shakespeare's separate plays) — bucket bpb can never show long-range gain there | §2.5 metric 5 |
| S6 — K4 memory-logit budget | 1 KiB/byte float32 logits budgeted at 1M, or the scorer computes them in chunks | §2.5 metric 4, §4 task 4 |
| NTH — prior work | Added | §7 |
| NTH — state bytes per layer | Analysis + measurement side by side, so #13 can cross-check | §2.5 metric 4 |
| NTH — open question 1 | Answered: random-init timing is valid (shapes, not weights); quality comes from K4-big only (N4) | §5 |
| NTH — open question 3 (CONFIRM_TRAIN follow-up; numbered "open question 2" in this doc) | Answered: follow-up issue for 1M at CONFIRM_TRAIN is fine, out of #17 scope | §5 |

### 0b. Implementation notes (PR #21 final review — override conflicting details)

The final review (approved on content) left five non-blocking notes. Where they conflict
with the body of this document, **these notes win**:

| # | Note | Applied to |
|---|---|---|
| N1 | Do not read peak memory from `RUSAGE_CHILDREN`: each child reports its own `RUSAGE_SELF` `ru_maxrss` over a queue/pipe, or the parent reads it via `os.wait4` | §2.5 metric 4, §4 tasks 2, 4 |
| N2 | An OOM kill raises no exception in the parent: run each decode path in a child-process runner; a child killed by a signal is INCONCLUSIVE | §2.5 metric 3, §4 task 4 |
| N3 | Add the post-#18 re-baseline to Task 6 (or record it as a follow-up issue) | §4 task 6 |
| N4 | Use K4-big (`k4_big_hybrid`) as the baseline, and as the negative control, wherever the plan says K4 | §2.5 metric 6, §2.8, §4 tasks 4, 5 |
| N5 | Until #18 merges, record decode timing on the default path with the `infer.py` blob SHA — that timing is the baseline; only generated-token quality and the recurrent path are INCONCLUSIVE | §2.5 metric 3, §5 R6, §6 |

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

### 1.6 Review-verified anchors (rev 2 — re-read in the working tree, master `729f4554`, 2026-12-31)
- `falsification/run_all.py:42` registers `4: "k4_big_hybrid"` — **not** `k4_hybrid`. The suite
  reference is K4-big.
- `falsification/run_all.py:70` `STATUS_BY_EXIT = {0: "passed", 1: "killed", 3: "inconclusive",
  2: "inconclusive"}` — legacy exit 2 is classified INCONCLUSIVE (S4).
- `falsification/run_all.py:76-79` runs tests **in-process** (`module.main()`); `:106` strips
  suite flags from `sys.argv` — there is no test subprocess to pass a tier to (M4).
- `falsification/k4_hybrid.py:77` single `SEED = 42`; `:155` `precompute_mem_logits` allocates
  `(n, 256)` float32; `:210-222` the net is 3 SWA layers, `window=64`; `:230` `iterate_chunks`
  yields `range(0, n - seq_len, seq_len)` — the zero-steps arithmetic of M3.
- `falsification/k4_big_hybrid.py:61-63` imports `HybridModel` / `NetOnly` /
  `create_standard_model` / `train_and_eval` from `k4_hybrid` — changing `k4_hybrid` constants
  changes K4-big too (M2); `:109` held-out via `train_test_split(corpus, TEST_BYTES)` (tail
  split, 256 KiB); `:80` memory logits `(n, 256)` float32 (S6).
- `tinylab/infer.py:420,518` call `model.reinject_q_proj` — the model defines
  `reinject_wq/wk/wv/wo` (`tinylab/model/composition_model.py:269-272`) → `AttributeError` on
  the recurrent path (M1, issue #18 summary §4).
- `tinylab/model/logo_attention.py:943` the SWA `step()` builds
  `torch.tril(torch.ones(T_k, T_k, ...))` every step, re-applies RoPE to the full cache, and
  concatenates K/V without a trim (M1, issue #18 addendum).
- `tinylab/model/composition_model.py:437` cross-round chunk attention: "no RoPE — cross-round
  mixing" (S1).
- `experiments/composition-d256-l3-r3-w128-optimized.yaml:49` `n_rounds: 2` (the filename says
  r3); `:52` `rope_base: 262144` (S1, S3).
- `wiki/concepts/m2r-benchmark-production-reasoning.md:311` "Backward pass is not measurable
  for 131k context on CPU (PyTorch autograd hangs)" — the M2R-benchmark claim (M3).
- `wiki/research-logs/2026-12-01-mamba3-training-inference-analysis.md` Stage 2: SFT at
  `seq_len=131,072`, 8 steps, 1,448 tok/s — the actual Dec-1 131k training run (M3).
- `wiki/research-logs/2026-12-01-inference-throughput-benchmark.md` prompt processing at
  131,072 = 24,892 tok/s (eager) — the source of the "~25k tok/s @131k" prefill figure (S3).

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
  `--smoke` + a non-smoke tier → **clear error** (per-test CLIs: argparse error, exit 2;
  `run_all`: parse-time check, exit 64 — see the S4 bullet below).
- **Conflict handling (S4 fix):** `run_all.py:70` maps exit 2 to "inconclusive" (legacy), so a
  usage error must never surface through the test-exit path. `run_all.main()` validates the
  `--smoke` + long-tier conflict **at parse time, before any test runs**: print a usage error
  and exit **64 (EX_USAGE)** — a code not in `STATUS_BY_EXIT`, so it can never be misread as
  a verdict. Per-test CLIs keep the argparse error for direct invocations. Test: the conflict
  check fires before any result JSON is written.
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
   - **Baseline held-out sources (M2 fix):** the registered K4 baseline is `k4_big_hybrid`
     (`run_all.py:42`), not `k4_hybrid`. K4-big's smoke tier keeps its tail split
     `train_test_split(corpus, TEST_BYTES)` (`k4_big_hybrid.py:109`) — smoke stays
     bit-identical. Long tiers add the in-book Gutenberg split above. The two splits are
     **not comparable**: smoke bpb (tail) vs long-tier bpb (in-book) must be labeled with
     their `data_rule` and never differenced against each other. Record the held-out source
     per tier in the baseline table (Task 5).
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
6. **Training protocol for long tiers (M3 fix — split in two).** Keeping the smoke token count
   at context length L (issue rule 6) gives near-zero optimizer steps at long tiers:
   `iterate_chunks` (`k4_hybrid.py:230`) yields `range(0, n - seq_len, seq_len)` windows, so
   K4-big's 1 MiB of net train data at L = 16k / 128k / 1M gives 63 / 7 / **0** windows
   (×2 epochs = 126 / 14 / 0 steps). Long-tier bpb would measure undertraining, not context
   use. The protocol is therefore:
   - **(a) Throughput protocol:** time a fixed number of optimizer steps at length L
     (1 warm-up + ≥3 timed, same timing hygiene as §2.5). Report train wall tok/s only.
     **No quality claim comes from this protocol.**
   - **(b) Quality protocol:** train with the test's existing smoke recipe, then one of two
     declared modes:
     - **length extrapolation:** evaluate the smoke-trained model at L with no further
       training. Record `trained_at: <smoke length>`, `extrapolated_length: true`.
     - **continued training (PI/YaRN style):** continue training at L with a **stated** token
       and step budget. Record `optimizer_steps`, `train_tokens`, `seq_len`, `epochs`,
       `trained_at: L`.
   - **Guard:** if the declared train data yields 0 windows at L, the tier is INCONCLUSIVE
     with `"tier_status": "untrained"` — never a quality number from 0 steps.
   - Every long-tier result records `optimizer_steps` (not only tokens).
   - **The two 131k claims reconciled (M3/S3):** (i) the Dec-1 run that trained at
     seq_len=131,072 is the **l5** composition checkpoint
     (`final_composition__d256__5l256__...__131072__20261201_2252.pt`), 8 SFT steps / 1M tokens
     at 1,448 tok/s (`wiki/research-logs/2026-12-01-mamba3-training-inference-analysis.md`
     L15, L21, L41) — a different model from the l3 production config, on a 128 GB box, and
     itself a near-zero-step regime. (ii) "Backward pass is not measurable for 131k context on
     CPU (PyTorch autograd hangs)" (`wiki/concepts/m2r-benchmark-production-reasoning.md:311`)
     comes from the **M2R benchmark** (Nov 2026), a different model family and codebase.
     Neither statement proves the **l3 production config** can train at 128k/1M on this
     48 GiB box. This design therefore makes no such claim; the throughput/quality split and
     the `trained_at` marker carry the uncertainty.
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
3. **Decode tok/s** at context L (M1 + S2 fix). Report the **default full-prefix path** and
   the **recurrent path** separately; record which path ran.
   - **Hard dependency: #18.** Both decode paths are broken on the production config today:
     `infer.py:420,518` call `model.reinject_q_proj`, but the model defines
     `reinject_wq/wk/wv/wo` (`composition_model.py:269-272`) → `AttributeError` on the
     recurrent path; the default path right-pads and reads next-token logits from a pad
     position when the length is not a multiple of 64 (#18 body), so its generated tokens
     are not usable for quality. And "recurrent decode is O(1)-per-token" is **false today**
     (retraction of the rev-1 draft): `LogoAttention.step` concatenates K/V without a trim,
     re-applies RoPE to the full cache, and builds a `T_k × T_k` mask every step
     (`logo_attention.py:943`) — 16 GiB at T=131,072, 1 TiB at T=1,048,576 (#18 addendum).
     This also explains the Dec-1 recurrent drop 17.0 → 5.1 tok/s (16k→128k).
   - **Wrapper (N2):** each decode path runs inside a **child-process runner**. An OOM kill
     raises no exception in the parent: a child killed by a signal is recorded INCONCLUSIVE
     (`"path_status": "signal"` + the signal name). An in-process try/except alone is not
     sufficient. On any in-process exception, write `"path_status": "error"`, the exception
     text, and a link to #18. The tier never crashes.
   - **Baseline until #18 (N5):** until #18 merges, decode timing on the **default path**
     (`use_recurrent` as configured) is a valid baseline — record it with the blob SHA of
     `tinylab/infer.py`. Only generated-token quality and the recurrent path
     (`use_recurrent=True`) are INCONCLUSIVE. A re-baseline is planned after the #18 fix
     (Task 6, N3).
   - **Quality scoring is decoupled from generation:** bpb and the needle probe are scored
     with **teacher-forced logits from one forward pass** over the held-out sequence —
     never with `infer.generate` output.
   - **Timing protocol:** `generate` kwargs pinned for timing — greedy (temperature 0),
     lz/DRY penalties off, no EOS stop, fixed `max_new_tokens` — so all N tokens are
     produced. At 1M (and any tier where 64 tokens × 4 repeats exceed the time budget),
     time a fixed small step count (**8 steps** after warm-up) and report
     `tok/s = 1 / median(step time)`; state the step count in the result (S2).
   - Record the **blob SHA of `tinylab/infer.py`** in the env stamp — decode behavior is
     code-determined, and the two paths are mid-flux until #18 lands.
   - **Decision (recorded):** the two-path decode metric runs on the **production composition
     config via `tinylab/infer.py`** (`generate(..., use_recurrent=False/True)`) — that is where
     both paths exist. Falsification toy models (K4, K20 SpinorCore, etc.) have no
     cache/recurrent distinction: each declares its decode path(s) in its `TIERS` declaration or
     marks decode `not_applicable` with a reason. The harness provides a generic sequential
     decode timer (prompt L → generate N tokens, whatever path the model exposes).
4. **Peak RSS** (bytes) for training, prefill, decode **per phase** (M4 + S6 fix); plus
   **cache/state bytes per layer** where the model exposes them.
   - **Method (M4, N1):** `ru_maxrss` is a per-process high-water mark, so train/prefill/decode
     measured in one process all report the training peak. And `run_all` runs tests
     **in-process** (`run_all.py:76-79`, `sys.argv` stripped at `:106`) — there is no test
     subprocess to pass a tier to. Each (test, tier, phase) measurement therefore runs in a
     **fresh child process** (`multiprocessing` spawn). The peak is the child's own
     `RUSAGE_SELF` `ru_maxrss`, reported back over a `multiprocessing.Queue` (or pipe); the
     parent may cross-check with `os.wait4(pid, 0)` — **do not** read `RUSAGE_CHILDREN`
     (it aggregates every child, so it cannot attribute a peak to one phase). The tier
     reaches the test via `FALSIFICATION_TIER` or `main(tier=...)`, never via suite
     `sys.argv`. Units: macOS `ru_maxrss` reports bytes; normalize per platform and record
     the unit.
   - **State bytes by analysis (nice-to-have):** report per-layer state bytes computed
     analytically next to the measured value — SWA K/V bytes = window × kv_heads × d_head ×
     2 × dtype-bytes; SSD state from `logo_n_state` — so the K40 (#13) cache profile can
     cross-check the numbers.
   - **K4 memory-logit budget (S6):** `precompute_mem_logits` allocates `(n, 256)` float32
     = 1 KiB per byte (`k4_big_hybrid.py:80`, `k4_hybrid.py:155`). A 4 × 1 MiB held-out
     slice needs 4 GiB for test logits alone, filled by a Python loop over ~4.2M positions.
     The 1M budget must include this, or the scorer computes the logits in chunks.
5. **bpb by position bucket** — CONFIRM the bucket list: [0,64), [64,1K), [1K,4K), [4K,16K),
   [16K,32K), [32K,64K), [64K,128K), [128K,256K), [256K,512K), [512K,1M). Use only buckets
   inside the tier length. Report mean bpb per bucket per seed.
   - **Scope label (S5):** on joined short HF documents there is no information across
     documents, so bucket bpb can show **"no degradation" only, never long-range gain**.
     Stamp `"bucket_bpb_scope": "no-degradation-only"` on every result. The same caveat
     applies in part to Shakespeare (many separate plays).
6. **Needle / passkey probe** — 8 random-byte passkey at depths 10% / 50% / 90% of L,
   fixed cue byte string, same passkeys+depths for baseline and treatment (paired by seed).
   **Redesigned per M5:**
   - **Power:** 4 windows × 3 seeds = 12 binary samples per depth cannot separate arms
     (Wilson 95% upper bound ≈ 0.24 at 0/12). Keep `N_eval = 4` windows but put
     **multiple key/value pairs per window** (RULER multi-key NIAH style, e.g. 8 pairs →
     32 recall samples per depth × 3 seeds).
   - **Primary gate — continuous paired metric:** answer-byte bpb with the true passkey,
     minus the same prompt where the earlier passkey is a **different random key**
     (expected null = 0), paired by seed and window. Recall (binary) is reported as a
     secondary number with a Wilson interval, never as the gate.
   - **Positive control:** a needle inside the receptive window (e.g. 32 bytes before the
     cue) proves the probe can detect recall at all.
   - **Negative control (declared):** K4-big's net is 3 SWA layers, window 64
     (`k4_hybrid.py:210-222`) — receptive field ≤ 3 × 64 = 192 bytes plus order-5 memory.
     A needle at 10% depth of 16k is out of reach **by construction**. K4-big is therefore
     the declared expected-null (negative) control for long needles (N4); the design says
     so plainly instead of treating near-zero recall as a failure.
   - **Gate: needle probe runs on long tiers only — the smoke tier must
     stay bit-identical, so no new metric may execute at smoke.**
7. **Environment stamp:** commit, machine, thread count (`OMP_NUM_THREADS`,
   `torch.get_num_threads()`), dtype, tier, path, `data_rule`, **`n_rounds` read from the
   experiment YAML** (not the filename — the production YAML says `n_rounds: 2` while the
   file is named r3, S3), **blob SHA of `tinylab/infer.py`** (M1), and the
   position-encoding fields of §2.9 (`rope_base`, scaling policy, `trained_at` vs eval L).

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

**Feasibility estimate (reference-only, from Dec-1 on a different machine + larger l5 model;
numbers cited per S3):**
- Eager decode degrades ~quadratically: 1.5 tok/s @16k → 0.2 tok/s @131k
  (`wiki/research-logs/2026-12-01-inference-throughput-benchmark.md`, decode table; also
  quoted in #18). Extrapolating the per-step cost as O(T): ~0.025 tok/s @1M → 64 tokens
  ≈ **43 min per arm**. With the S2 protocol (8 timed steps after warm-up), the 1M decode
  timing cost drops to ~5 min per arm.
- Recurrent decode degraded with length on Dec-1 (17 → 5.1 tok/s 16k→128k, same log).
  **The rev-1 claim "recurrent is O(1)-per-token" is retracted** (M1): the SWA step builds
  a T×T mask and re-applies RoPE to the full cache (`logo_attention.py:943`, #18 addendum) —
  16 GiB at 131k, 1 TiB at 1M. Until #18 merges, the recurrent path is expected to crash or
  OOM at long tiers; the wrapper (§2.5 metric 3) records that as INCONCLUSIVE.
- Prefill on the SSD composition model is ~O(T): Dec-1 measured 24,892 tok/s eager /
  27,798 tok/s compiled at 131,072 (`wiki/research-logs/2026-12-01-inference-throughput-
  benchmark.md`, prompt-processing table) → ~42 s @1M if linear.
- **This box has 48 GiB (vs Dec-1's 128 GiB)** → 1M direct measurement is plausible for
  inference, uncertain for training. The throughput/quality protocol split (§2.4 rule 6)
  and the INCONCLUSIVE-on-OOM path (§2.6 rule 5) cover the downside. The baseline run sets
  real budgets.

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
- **K4-big, unchanged** = the falsification-suite reference (M2 fix): the registered baseline
  is `k4_big_hybrid` (`run_all.py:42` `TESTS[4]`), not `k4_hybrid`. Run at smoke / 16k /
  128k / 1M (measured or extrapolated) through the new harness. `seq_len` is passed as an
  **argument** — `k4_hybrid` module constants stay untouched, because `k4_big_hybrid` imports
  `train_and_eval`/`create_standard_model` from `k4_hybrid` (`k4_big_hybrid.py:61-63`) and
  the smoke tier must stay bit-identical. Per-tier held-out source: smoke = K4-big tail split
  (`k4_big_hybrid.py:109`), long tiers = in-book Gutenberg split (§2.4 rule 1); the two are
  **not comparable** and are labeled per result.
  - Note: `k4_hybrid.py` itself is single-seed (`SEED = 42`, L77), writes its own JSON, and
    does not use `harness.finish` — it is not a registered suite test. Do not confuse the two.
- **Composition production config** (`experiments/composition-d256-l3-r3-w128-optimized.yaml`)
  "where it runs" = the production reference for the **decode-path** metrics (16k/128k/1M).
  The YAML sets **`n_rounds: 2`** (L49) — the filename says "r3" but the config does not
  (S3; also noted in #18 body). Record `n_rounds` from the YAML in every result.
  - **Open question (implementation):** which checkpoint? Dec-1 used
    `final_composition__d256__5l256__...` (an **l5** model); the current production config is
    **l3, n_rounds 2** — different. If no l3 checkpoint exists, record: throughput baseline on
    the production config with the available checkpoint or freshly initialized weights (timing
    is architecture-determined, not weight-determined — see §5 open question 1), and quality
    (bpb) baseline from K4-big only (N4). Do **not** train a new l3 checkpoint inside #17 (out of
    scope, expensive).
- Record results in a **new wiki research log**, linked from `wiki/log.md` and `wiki/index.md`
  (issue §7 gate; llm-wiki conventions).

### 2.9 Position-encoding policy per tier (S1)
- Every long-tier result records `rope_base`, the RoPE scaling in force (none / PI / NTK /
  YaRN — `tinylab/model/yarn_rope.py`), and `trained_at` vs eval L.
- **Production config:** layer-0 attention is SWA window 64, so relative distances stay
  ≤ 64; the cross-round chunk attention has **no RoPE** (`composition_model.py:437`).
  For this config the length risk is in the **SSD state** (decay and state saturation),
  not in RoPE. No scaling is applied; say so.
- **Global-attention arms** (K41 #14, K42 #15): scaling applies. Reviewer's calculation
  for `rope_base` 262,144 and `d_head` 64 (re-verified in rev 2): 11 of 32 frequency pairs
  have a wavelength above 16,384 tokens, 6 above 131,072, slowest ≈ 1.1M tokens (reviewer:
  ~1,115,297). Those dimensions do not complete one turn within training, so eval L >
  `trained_at` needs YaRN/NTK treatment; record which policy ran.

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

Branch: `feat/issue-17-longctx-tiers-impl`, off master `8504a4d6`. One PR closes #17;
**do not merge** (issue §7 gate). Follow subagent-driven-development: fresh subagent per task,
two-stage review. Implementation notes N1–N5 (§0b) override conflicting task details below.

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
  env; add the `--smoke`-conflict parse-time check (S4, exit 64). Registry `TESTS`/`PHASES`
  unchanged. **M4 correction:** tests run **in-process** (`run_test` → `module.main()`,
  `run_all.py:76-79`); there is no test subprocess. The tier reaches each test via the
  `FALSIFICATION_TIER` env or `main(tier=...)`. Per-phase peak-RSS measurement adds a separate
  **child-process runner** (`multiprocessing` spawn, one child per (test, tier, phase)); each
  child reports its own `RUSAGE_SELF` `ru_maxrss` over a `multiprocessing.Queue` — not
  `RUSAGE_CHILDREN` (N1, §2.5 metric 4).
- **Test:** extend `test_longctx_tiers.py` — verdict combination (KILL-if-either, PASS-only-if-
  both, else INCONCLUSIVE), smoke filename unchanged, multi-tier exit code, timeout/oom →
  INCONCLUSIVE + exit 3 path.
- **Verify:** pytest; `py_compile` both files; `run_all.py --help` shows `--tier`.

### Task 3 — per-test `TIERS` declarations (K4-big baseline first)
- **Modify:** `falsification/k4_big_hybrid.py` — declare `TIERS = ("smoke", "16k", "128k", "1m")`
  (K4-big is the registered suite reference, `run_all.py:42`; M2 fix). Wire `--tier` into its
  CLI; pass `seq_len` as an **argument** through `train_and_eval` — do **not** change
  `k4_hybrid` module constants (K4-big imports from there, `k4_big_hybrid.py:61-63`; smoke must
  stay bit-identical). Implement the §2.4 rule-6 protocol split: throughput protocol (fixed step
  count, no quality claim) and quality protocol (smoke recipe + extrapolate or continue with
  stated budget); record `optimizer_steps`/`train_tokens`/`seq_len`/`epochs`/`trained_at`; the
  0-window guard marks the tier `"untrained"` (INCONCLUSIVE).
- **Modify:** the neural tests' declarations per issue §3.3 (K19/K20 etc.); memory/C tests
  (K0,K1,K2,K11,K12,K13,K21,K22) declare `("smoke",)` only.
- **Test:** a declaration test asserting every registered test has `TIERS` and that declared
  tiers ⊆ the tier table; K20 declares `state_reset: 64` for long tiers.
- **Verify:** pytest; `py_compile` each touched module.

### Task 4 — metrics (prefill / decode / RSS / bpb buckets / needle)
- **Modify:** `falsification/harness.py` (or a new `falsification/longctx_metrics.py`) —
  prefill timer, generic sequential decode timer, **child-process per-phase peak-RSS runner**
  (M4), position-bucket bpb scorer (with join-offset 64 B exclusion + `"no-degradation-only"`
  scope label, S5), needle/probe builder (multi-key NIAH per window, continuous paired
  answer-byte bpb gate, positive/negative controls, M5), **chunked memory-logit scorer** (S6).
  **All new metrics gated to non-smoke tiers** so smoke stays bit-identical.
- **Decode two-path:** a composition-config baseline runner that calls `infer.generate(...,
  use_recurrent=False/True)` at each tier and times both paths (the §2.5 decision). Each path
  runs in a **child-process runner**: a child killed by a signal (OOM) is INCONCLUSIVE because
  no exception reaches the parent (N2); in-process exceptions write `path_status: "error"`
  (M1). Until #18 merges, the default-path timing is the baseline, stamped with the `infer.py`
  blob SHA (N5). bpb/needle are scored with teacher-forced logits, not generate output; pinned
  timing kwargs; 8-step protocol at 1M (S2).
- **Test:** `test_longctx_tiers.py` — bucket edges, join-offset exclusion, needle pairing
  (+ wrong-key control, + positive/negative controls), RSS child runner returns bytes,
  decode timer excludes diagnostics (#11 rule), warm-up + ≥3 repeats + median/spread,
  decode-wrapper error path writes `path_status: "error"`.
- **Verify:** pytest; smoke re-run of K4-big (`k4_big_hybrid`, the suite reference — N4)
  produces a **bit-identical** verdict + filename; the issue §7 before/after table covers
  K4, K19, K20 as the issue names them.

### Task 5 — baseline run + wiki research log
- **Run:** K4-big (`k4_big_hybrid` — N4; and the composition config for decode, per the §2.8
  checkpoint decision) at smoke / 16k / 128k / 1M (measured or extrapolated), 12 threads,
  `python -u`, logs to file.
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
- **Re-baseline after #18 (N3):** decode numbers recorded before #18 merges are baseline-only
  (stamped with the `infer.py` blob SHA). After #18 merges, either re-run the decode metrics
  and re-baseline, or file a follow-up issue that names this PR — record which path was chosen.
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
  quality baseline falls back to K4-big (N4); record plainly.
- **R6 — #18 dependency (M1, N5).** Until #18 merges, the recurrent path is INCONCLUSIVE
  (`reinject_q_proj` AttributeError) and generated-token quality is INCONCLUSIVE (the default
  path reads logits from pad positions); the SWA step mask is O(T²) memory (16 GiB @131k,
  1 TiB @1M). **Default-path timing remains a valid baseline** — record it with the
  `infer.py` blob SHA (N5). Mitigation: the §2.5 metric-3 child-process runner records
  crashes and signal deaths (`path_status: "error"` / `"signal"`, N2); quality scoring uses
  teacher-forced logits, which do not depend on the decode fix; a re-baseline is planned
  after #18 merges (Task 6, N3).
- **Open question 1 — ANSWERED (rev 2):** timing the production config with random-init weights
  is valid — decode/prefill/training time depends on shapes, not weight values. Quality (bpb)
  baselines come from K4-big only (§2.8; N4). N_eval = 4 windows stays, but the needle gate is now the
  continuous paired metric with multi-key samples (M5), so the 12-sample binary-recall weakness
  no longer gates anything.
- **Open question 2** (the reviewer's "open question 3"): Whether the 1M tier should also run at
  CONFIRM_TRAIN (4 MiB) once a suitable HF holdout is pinned — that is when the HF fallback is
  mandatory. Propose: yes, as a follow-up issue, not inside #17 (scope control). **Answer
  (rev 2):** a follow-up issue for 1M at CONFIRM_TRAIN is fine; keep it out of #17.
- **Out of scope (issue §8, unchanged):** smoke lengths/thresholds/verdicts; model architectures;
  GPU runs; #11 timing fix (done) and #12 reruns (separate); the `infer.py` full-prefix decode
  fix (this issue only times and names both paths).

---

## 6. Dependency status (updated 2026-12-31, rev 2)

- **#7 / PR #9:** MERGED `5a5c4100` → #7, #11 CLOSED.
- **#12 (K19/K20 reruns):** now UNBLOCKED — the declared next Phase-2 step (replace provisional
  verdicts). Separate from #17; can run before or after.
- **#17 harness code:** now UNBLOCKED (was "start the code after PR #9 is merged"). PR #27
  merged `729f4554` (steering queue); this branch rebased onto it.
- **#18 is the top code lever for long-context decode** and the hard dependency of the decode
  metrics here: `reinject_q_proj` AttributeError, pad-position logits, O(T²) SWA step mask
  (16 GiB @131k, 1 TiB @1M). Until #18 merges, the recurrent path and generated-token quality
  are INCONCLUSIVE; default-path timing is a valid baseline stamped with the `infer.py` blob
  SHA (N5). Plan a re-baseline after the #18 fix (Task 6, N3).
- **Downstream #13–#16 (K40–K43):** unblocked once #17 lands (they consume this harness).
  #13 (K40 cache profile) can cross-check the state-bytes analysis of §2.5 metric 4.
- K50 (#31) / K51 (#32) are smoke-tier ready; long-context decode waits on #17 + #18 (steering
  doc).

---

## 7. Prior work (nice-to-have — adopted in rev 2)

Why the design looks the way it does, and what a reviewer should compare against:

- **Position interpolation / scaling:** PI (Chen et al., 2023, arXiv:2306.15595), NTK-aware
  RoPE (bloc97 rLLaMA), YaRN (Peng et al., 2023, arXiv:2309.00071), LongRoPE (Ding et al.,
  2024, arXiv:2402.13753). These motivate §2.9: eval L beyond `trained_at` needs a declared
  scaling policy, not silence.
- **Position-free / windowed alternatives:** ALiBi (Press et al., 2021, arXiv:2108.12409),
  StreamingLLM (Xiao et al., 2023, arXiv:2309.17453 — attention sinks + rolling KV), Landmark
  Attention passkey tokens (Mohtashami & Jaggi, 2023, arXiv:2305.16300). The production config's
  SWA-64 layer-0 already lives in this family; the cross-round chunk attention (no RoPE) is
  effectively a landmark-style compression.
- **Long-context evaluation:** RULER (Li et al., 2024, arXiv:2404.06654 — multi-key NIAH, the
  template for §2.5 metric 6), Lost in the Middle (Liu et al., 2023, arXiv:2307.03172 — position
  effects that bucket-bpb must not over-claim, S5), BABILong (Kuratov et al., 2024,
  arXiv:2406.10149 — needle-in-haystack at extreme lengths).
- **State-space long context:** DeciMamba (2024, arXiv:2406.14528) and Stuffed Mamba (2024,
  arXiv:2410.07145) on why mean perplexity hides long-context failure; LongPPL (2024,
  arXiv:2410.23771) on length-controlled perplexity reporting. Both support the §2.5 rule:
  report per-bucket and per-length numbers, never a single mean.