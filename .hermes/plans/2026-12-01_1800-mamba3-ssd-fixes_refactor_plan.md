# Phase N: Refactor Review — Mamba-3 SSD Fixes

**Date:** 2026-12-01 18:00 MST
**Scope:** 4 modified files

---

## 1. `tinylab/config.py`

### Issues Found

| # | Line(s) | Issue | Severity | Suggested Fix |
|---|---------|-------|----------|---------------|
| 1 | 168-170 | Three new Mamba-3 config fields added but not listed in `from_dict` `known` set in `Config` class (lines 527-633). They ARE in `ModelConfig.from_dict` (lines 629-632) and `ModelConfig.model()` (lines 409-412), but `Config.from_dict` calls `ModelConfig.from_dict` so this is covered. **No issue.** | — | — |
| 2 | 168-170 | Config fields use `int = 0` / `bool = False` defaults. Consistent with existing pattern (e.g., `wasi_rank`, `stochastic_act`). | — | OK |
| 3 | 167 | Comment says `# Mamba-3 alignment (arXiv:2603.15569, ICLR 2026)`. The arXiv date format `2603.15569` implies March 2026 — future-dated. Verify citation accuracy. | Low | Confirm arXiv reference |
| 4 | 168 | `mamba3_mimo_rank: int = 0` — default of 0 means "disabled", but `mimo_rank` internal default is 1. The `model_post_init` validation at line 281 checks `mamba3_mimo_rank > 1` but also `> self.d_head`. With `mamba3_mimo_rank=0`, the condition `0 > 1` is False, so no validation runs. **This is fine** since 0 disables MIMO. | — | OK |

### Verdict: CLEAN (no actionable issues)

---

## 2. `tinylab/model/ssd.py`

### Issues Found

| # | Line(s) | Issue | Severity | Suggested Fix |
|---|---------|-------|----------|---------------|
| 1 | 118-130 | MIMO `mimo_rank` logic: reads `mamba3_mimo_rank` from config, but the default is `0` in config (disabled). The code at line 123 checks `if rank > 1`, so `rank=0` falls through to `self.mimo_rank = 1` (SISO default). This means **MIMO is disabled** by default, which is correct. However, the comment at line 119 says "When R=1, recovers SISO" — this is misleading because R=1 is the *default*, not an explicit MIMO config. | Low | Clarify comment: "R=1 = SISO (default); R>1 = MIMO enabled" |
| 2 | 242 | **Long line (256+ chars).** BC normalization reshape in parallel mode exceeds reasonable line length. | Medium | Split into multiple lines with intermediate variables. |
| 3 | 398 | **Long line (256+ chars).** Same BC normalization pattern in recurrent mode. | Medium | Split into multiple lines with intermediate variables. |
| 4 | 258-260 | Magic number `10000.0` hardcoded before config fallback. The pattern is: default 10000.0 → override from config. This is consistent with existing style (line 408-410 has the same pattern). | — | OK — consistent with existing code |
| 5 | 172-184 | `_trapezoidal_gamma` returns `0.5 * dt_c`. The comment says "lam = 0.5 (midpoint interpolation)" — but the actual formula is just `0.5 * dt_c`, not `lam * dt_c` where lam comes from somewhere. The comment is slightly misleading: it implies a parameter `lam` but 0.5 is hardcoded. | Low | Rename to reflect it's a hardcoded midpoint factor, or add `lam = 0.5` explicitly. |
| 6 | 279-280 | Comment says `# MIMO expansion: [B, nc, h, C, n_state*R] -> [B, nc, h, C, n_state]` but the actual einsum input `B_flat` has shape `[B*nc, h, C, n_state*R]` and output is `[B*nc, h, C, n_state]`. The comment's batch dimensions don't match the actual reshape. Minor. | Low | Update comment to reflect flattened batch dimensions. |
| 7 | 289-292 | Trapezoidal check: `if self._c is not None and getattr(self._c, "mamba3_trapezoidal", False):` — repeated 3 times (lines 289, 433, 443). Consider a helper method or property. | Low | Extract to `def _trapezoidal_enabled(self) -> bool:` |
| 8 | 313 | Einsum string `'bhzc,bchpn->bzhpn'` — the variable `decay_chunk` has shape `[B, h, nc+1, nc+1]` and `states_padded` has shape `[B, nc+1, h, n_state, d_head]`. The einsum indices `bhzc` and `bchpn` don't directly correspond to tensor dimensions without careful mapping. This is complex but appears correct per the reference rearrangement comment at lines 298-301. | — | OK (complex but correct) |
| 9 | 507-511 | Recurrent mode in `forward()` falls through to `_chunkwise_forward` anyway. The comment says "Use step() instead" but the code ignores the mode. This is intentional (see line 509: "fallback for compatibility"), but the docstring could be clearer that recurrent mode's `forward()` is a no-op passthrough. | Low | Add to docstring: "In recurrent mode, forward() falls through to _chunkwise_forward for compat; use step() for autoregressive decoding." |

### Verdict: 7 minor issues, 2 medium (long lines)

---

## 3. `tinylab/tests/test_ssd.py`

### Issues Found

| # | Line(s) | Issue | Severity | Suggested Fix |
|---|---------|-------|----------|---------------|
| 1 | 17 | `from tinylab.model.logo_attention import LoGoAttention` — imported at top level but only used in `TestLoGoAttentionSSD` and `TestMamba3SSD.test_logo_step_with_mamba3`. In `test_logo_step_with_mamba3` (line 329), it's re-imported locally. The top-level import is fine (avoids circular import at module load). | — | OK |
| 2 | 78 | `import time` inside `test_linear_scaling` method body. | Low | Move `import time` to top-level imports for consistency. |
| 3 | 114-117 | `test_parameter_count`: Expected param count formula assumes SISO (mimo_rank=1). If the test's SSD has `mimo_rank=1` (default), this is correct. But the formula `3 * self.d_model + self.n_heads + 2 * self.n_heads * self.n_state` for `in_dim` doesn't account for BC normalization params. With `bc_norm=False` (default), this is fine. | — | OK |
| 4 | 236-237 | `test_mimo_ssm_parallel`: Checks `mimo_B_expand.shape == (2, 16, 32)` for `n_heads=2, n_state=16, mimo_rank=2`. Shape is `(n_heads, n_state, n_state * mimo_rank) = (2, 16, 32)`. **Correct.** | — | OK |
| 5 | 329 | Local import `from tinylab.model.logo_attention import LoGoAttention` inside `test_logo_step_with_mamba3`. Redundant since already imported at top of file (line 17). | Low | Remove the local import; use the top-level one. |

### Verdict: 2 minor issues (import placement)

---

## 4. `scripts/bench_mamba3.py`

### Issues Found

| # | Line(s) | Issue | Severity | Suggested Fix |
|---|---------|-------|----------|---------------|
| 1 | 20-21 | `os.environ.setdefault("OMP_NUM_THREADS", str(os.cpu_count()))` — sets thread count to CPU count. On machines with hyperthreading, this can oversubscribe. Consider using `os.cpu_count() // 2` or leaving unset. | Low | Add comment explaining thread count choice, or use `os.cpu_count() // 2` for safer default. |
| 2 | 37 | `optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3)` — optimizer created fresh each step. This is a benchmark, so it's fine, but it means optimizer state is never carried over. The benchmark measures pure forward+backward+step throughput. | — | OK for benchmark purposes |
| 3 | 39 | `model.loss(x, x, None)` — passes `None` for the third argument (likely `labels` or `mask`). Verify this matches `Model.loss()` signature. | Low | Confirm `loss()` accepts `None` for third arg |
| 4 | 46-47 | Only prints loss for step 0. Other steps are silent. This is fine for a benchmark (only first-step loss matters for sanity check). | — | OK |
| 5 | 64-70 | Config combinations are hardcoded as a list of tuples. Easy to extend but not programmatic. | — | OK — appropriate for a benchmark script |
| 6 | 96-98 | Results saved to `bench_mamba3_results.json` in current working directory with no path validation. | Low | Consider using `os.path.join(os.path.dirname(__file__), "results", ...)` or argparse `--output` flag. |

### Verdict: 3 minor issues (safety/UX)

---

## Summary

| File | Issues | Medium | Low | Verdict |
|------|--------|--------|-----|---------|
| `config.py` | 0 | 0 | 0 | **CLEAN** |
| `model/ssd.py` | 7 | 2 | 5 | **Minor fixes needed** |
| `tests/test_ssd.py` | 2 | 0 | 2 | **Minor fixes needed** |
| `scripts/bench_mamba3.py` | 3 | 0 | 3 | **Minor fixes needed** |

**Total actionable items: 12** (2 medium, 10 low)

### Medium Priority (fix before merge):
1. **ssd.py:242** — Split long BC normalization line in parallel mode
2. **ssd.py:398** — Split long BC normalization line in recurrent mode

### Low Priority (nice-to-have):
1. ssd.py:119 — Clarify MIMO SISO comment
2. ssd.py:175 — Clarify hardcoded `0.5` in trapezoidal gamma
3. ssd.py:279 — Fix MIMO expansion comment dimensions
4. ssd.py:289 — Extract trapezoidal enabled check to helper
5. ssd.py:509 — Clarify recurrent forward() docstring
6. test_ssd.py:78 — Move `import time` to top
7. test_ssd.py:329 — Remove redundant local import
8. bench_mamba3.py:20 — Add thread-count comment or safer default
9. bench_mamba3.py:39 — Verify loss() signature
10. bench_mamba3.py:96 — Add output path safety
11. config.py:167 — Verify arXiv citation date
