---
title: "nanoswe — $1000 SWE-bench Speedrun"
created: 2026-12-27
updated: 2026-12-27
tags: [speedrun, swe-bench, coding-agent, specialization-maxxing, synthetic-trajectories, nanochat, budget-constrained-training]
confidence: high
type: concept
---

# nanoswe — $1000 SWE-bench Speedrun

**Community speedrun: train a coding agent from randomly initialized weights within a fixed $1000 compute budget (192 B200-hours), scored on SWE-bench Verified.** Fork of Karpathy's nanochat. Record: **25.5% pass@1** (25.47%, 615/2,415 samples, K=5, temp 0.7) on the 483-instance cluster-runnable subset, recorded 2026-10-06.

**Authors:** Ricardo Olmedo, Moritz Hardt, Bernhard Schölkopf (MPI-IS Tübingen), Sanmi Koyejo (Stanford)  
**Code:** https://github.com/nanosweb/nanoswe (fork of https://github.com/karpathy/nanochat)  
**Site:** https://www.nanoswe.com (rules, blog 2026-08-13)  
**Weights:** `nanoswe/nanoswe-192h-261006` on HF Hub  
**Paper:** "nanoswe: Speedrunning SWE-bench" — ICLR 2027 submission (status ambiguous between mirrors: one says under review, one says accepted)

## Key Claims (Verified Against Primary Sources)

1. **Budget rules (nanoswe.com/rules):** timer starts after first training step; no step after budget exhausted (12 or 192 B200-h tracks); training data may not derive from the 12 SWE-bench source repos (astropy, django, matplotlib, seaborn, flask, requests, xarray, pylint, pytest, scikit-learn, sphinx, sympy) or their forks/mirrors/issues/PRs/trajectories. B200-hours chosen over FLOPs because GPU-hours are less gameable (a sparse MoE can use few FLOPs but take much longer on one node).

2. **Record model (`nanoswe-192h-261006`):** 1.68B scaling params (transformer matrices + LM head) / 2.82B total (1.07B value embeddings + 67M input embeddings + 90 scalars). 192.0 B200-h on one 8×B200 node ≈ $960 at $5/B200-h; 24.0 h wall-clock.

3. **Architecture (HF card, verified):** 32 layers × 2048 width, 16 heads × head_dim 128, **no GQA**, context 32,768 (web stage 2,048), SSSL sliding-window attention (8,192-token windows on 3 of every 4 layers), vocab 32,768 (nanoswe RustBPE). bf16 weights + tensorwise fp8 matmuls. Next-token CE, token-normalized, **assistant spans only** in stage 2. WSD schedules both stages; stage 2 on a training-time budget (warmdown follows spent budget fraction).

4. **Two-stage recipe:**
   - Stage 1 (web warmup): 6.71B tokens FineWeb-Edu (4 tokens per scaling param), 17.76 B200-h
   - Stage 2 (specialization): 37.83B tokens ≈ 1.5 passes over the trajectory corpus, 174.24 B200-h — **90.75% of compute** (report's "~90% to specialization" confirmed)
   - No instruction tuning, no RL, random init throughout

5. **Training data:** `nanoswe/nanoswe-trajs-261002` — 1,383,822 deduplicated SWE-smith trajectories from teacher `nemotron-3.5-lightning` in native tool-call format (`bash` + `file_editor`), across 1,133 repositories. Contamination rule enforced: GitHub API fork-parent check, 0 hits against the 12 source repos.

6. **Milestone ladder ($1000 track, verified vs nanoswe.com):**
   | Date | Description | pass@1 |
   |---|---|---|
   | 2026-08-12 | nanochat + long context + Qwen-Coder trajs | 11.0% |
   | 2026-10-02 | + fixed vLLM serving | 11.8% |
   | 2026-10-02 | + Nemotron Lightning trajs | 15.7% |
   | 2026-10-06 | + smaller model, web warmup | **25.5% WR** |
   
   $60 track (12 B200-h): 5.0% (2026-08-12), matching Claude 2 (4.4%) at SWE-bench's release.
   Models to beat: Claude 3 Opus 15.8%, GPT-4o 23.2%, Claude 3.5 Sonnet 33.6%.

7. **Scaling laws:** fitted to smaller runs, forecast the record within 0.3 pp (paper abstract). Two laws: efficiency frontier (best pass@1 per budget) + ability law (R² = 0.98); refit on Marin's Snowball ladder predicts test loss within 2.1% and chains to 41.3% predicted vs 39.7% measured pass@1 (~136× / ~6,600× extrapolation).

8. **Jagged capabilities / one-student hypothesis:** at matched pass@1, speedrun agents solve largely the same SWE-bench problems as trillions-of-tokens pre-trained fine-tunes and generalize about as well to new bugs/codebases. But capabilities are jagged: on MMLU they do **worse than GPT-2**. Hypothesis: pre-training helps a student imitate its teacher, but once imitation quality is known, how the student was pre-trained barely matters — holds even vs a "vintage" model trained only on pre-1931 text. Up to these scores, pre-training is interchangeable with specialization data.

9. **Generalization tests (blog, Aug 2026 era):** four test sets = bug source (LM-synthetic via Opus 4.8 bug injection, <10 diff lines / real 2026 PRs) × codebase (SWE-bench repos / 28 "other" repos matched on star distribution). Speedruns solve synthetic bugs that exist nowhere on the internet; ~10% on natural PR-derived problems.

## Evaluation Protocol (record run, HF card)

- Scaffold: tool-call agent (`bash` + `file_editor`), step limit 100, **8,192 max tokens/turn** (⚠ report says 2,048 — that was the older model's re-eval protocol)
- Serving: vLLM 0.20.1, `--max-model-len 34816`, repaired `nanoswe/modeling_nanoswe.py`, bf16
- All 2,415 eval trajectories public on Harbor Hub (`nanoswe-192h-261006-k5`)
- pass@5: 41.4% (200/483)

## Related Work (arXiv IDs, API-Verified 2026-12-27)

- **2504.21798** — Yang, Lieret, Jimenez, Wettig, Khandpur et al.: "SWE-smith: Scaling Data for Software Engineering Agents" (30 Apr 2025). Automatic environment construction + bug synthesis from arbitrary Python repos. Report's "NeurIPS 2025 D&B Spotlight" venue: UNVERIFIED.
- **2610.22019** — Singhal, Jennings, Shum, Bukharin, Bhardwaj et al.: "Priming Base Models for Agentic Post-Training: An Open Midtraining Recipe" (15 Oct 2026, NVIDIA). Midtraining on packed repos, issue-PR pairs, commit histories, build logs + agentic traces at 256k context improves subsequent SFT.

## Unverified Claims (labeled per policy)

- Nemotron 3.5 Lightning specs (30B total / 3B active MoE) — no source fetched
- SWE-smith "40.2% pass@1" Qwen-2.5-Coder-Instruct fine-tune (5k Claude-3.7-Sonnet trajectories) — not fetched
- SWE-PreTrain: 22.8M non-embedding params solving non-zero instances; 905M solving 34/91 of an easier subset — **no arXiv ID given**
- record.sh commit `74f06cbb747412d408c44b93501e25c1324742d0`; 178k synthesized instances; ~$3k data-generation cost
- SmolLM3 comparison (specialization-maxxing vs >99.5%-pretraining baselines)
- "First successful issue resolutions after only 250 examples" (1930-vintage LM fine-tune; report attributes to "Alec Radford" — wiki's [[talkie-1930]] credits the Levine/Duvenaud/Radford line)
- Architecture details not in fetched sources: softcap 15, RoPE θ=1M, untied embeddings, ReLU², parameterless RMSNorm (nanochat lineage plausible)
- "Frontier labs now devote majority of training FLOPs to post-training" (contextual claim)

## Discrepancies vs Report (corrections on page)

1. Eval token limit: report "2048/turn" → HF card says **8,192** for the record run
2. MMLU: report "near GPT-2 level" → paper says "**worse than** GPT-2"
3. 15.7% run "without web warmup": unconfirmed in fetched sources

## tinylab Hooks

- **Budget-constrained training at tinylab scale:** 1.68B scaling params is above tinylab's range, but the *methodology* (fixed wall-clock budget timer, two-stage specialization, scaling-law forecasting within 0.3 pp) transfers directly to tinylab's bounded-pretraining experiments.
- **Specialization vs pre-training interchangeability** connects to [[bounded-pretraining]] / LittleLearner (does a bounded mix beat unfiltered in-distribution?) and [[elicitation-vs-acquisition]].
- **Jagged capabilities** = the same "self-contained skill without general knowledge" pattern as [[talkie-1930]] (4.5% pass@1 from SFT on SWE-smith trajectories).
- **Trajectory-data flywheel:** 1.38M teacher trajectories across 1,133 repos for ~$3k data cost — the data recipe may matter more than the architecture for tinylab's agent experiments.

## See Also

- [[nanochat-speedrun-autoresearch]] — nanochat time-to-GPT-2 speedrun + autoresearch agents (nanoswe's substrate)
- [[talkie-1930]] — pre-1931 LM; SFT on SWE-smith trajectories (4.5% pass@1); the "vintage model" comparison
- [[bounded-pretraining]] — LittleLearner's temporal/pedagogical bound
- [[elicitation-vs-acquisition]] — specialization vs general capability
- [[forward-only-pretraining-noise-speedrun]] — the other $-budget speedrun family (Noise, forward-only)

---

**Confidence: HIGH** — core numbers verified against nanoswe.com (home/rules/blog), HF model card, and arXiv API. Discrepancies and unverified items labeled above.
