# Phase 0 review — 2026-09-25_194807-phase6-mor

Read live source under `/home/hermes/workspace/private/littlemachines/m2r`. No product edits.

## File paths

| Plan path | Exists |
|-----------|--------|
| `m2r/m2r/model/loop_block.py` | yes |
| `m2r/m2r/model/sandwich_model.py` | yes |
| `m2r/m2r/train.py` | yes |
| `m2r/m2r/bench/launch.py` | yes |
| `m2r/bench/experiments.yaml` | yes |
| Create: `m2r/m2r/tests/test_mor.py` | no (expected) |
| Create: `m2r/m2r/model/mor_router.py` | no (expected) |
| `m2r/m2r/tests/test_loop_block.py` | yes |
| `m2r/m2r/tests/test_depth_sampler.py` | yes |

## Line numbers vs live source

| Claim | Live |
|-------|------|
| `LoopBlock.forward` `loop_block.py:122-206` | **match** (`def forward` 122, `return s` 206) |
| Sandwich `LoopBlock(...)` `sandwich_model.py:143-150` | **match** |
| Sandwich `__init__` ends `max_r: int = 64` at line 103 | **match** |
| `build_model` sandwich branch `train.py:185-210` | **match** (`elif model_type == "v0-looped-sandwich"` 185, `return model` 210) |
| `model_kwargs` block `train.py:478-513` | **match** (starts 478; sandwich print 512-513) |
| `parse_args` returns `train.py:1023` | **match** (`return p.parse_args()`) |
| Launcher sandwich flags end `launch.py:92-101` | **match** (prelude/core/loop_r/coda 92-99, `return args` 101) |

Inner apply today is `s = self.inner(h, mask, doc)` at 176-177; DeepLoop scale 179-181. Task 3.1 insert after `e = x.clone()` / `s = x` (159-162) is valid.

## Tasks vs files (one file each)

| Task | File | Conflict |
|------|------|----------|
| 1.1 | create `test_mor.py` | sequential overwrite in 8.1 (not concurrent) |
| 2.1 | create `mor_router.py` | unique |
| 3.1 | `loop_block.py` | unique |
| 4.1 | `sandwich_model.py` | unique |
| 5.1 | `train.py` | unique |
| 6.1 | `bench/launch.py` | unique |
| 7.1 | `bench/experiments.yaml` | unique |
| 8.1 | modify `test_mor.py` | same file as 1.1, later phase |

No two **implementation** tasks share a product module.

## YAML

15 experiment names today:

`v0-bf16-cp`, `allswa-1l`, `allswa-2l`, `allswa-2l-w64`, `allswa-2l-w128`, `allswa-2l-f1024`, `allswa-2l-d128`, `allswa-3l`, `allswa-6l`, `v0-d192`, `allswa-2l-d192`, `allswa-6l-d192`, `v1-bf16-cp`, `looped-2-4-2-r12`, `looped-2-2-2-r24`.

`looped-2-4-2-r12-mor` is new. `total_tokens: 250000` on `&bench`.

## Verification commands

`uv run python -m pytest --collect-only -q` from `m2r/` works: **191 tests collected**.

## Snippets / `ast.parse`

- Full copy-paste files (Task 1.1, 2.1, 8.1) parse.
- Indented fragments (Tasks 3–6) fail standalone parse due to indent; they are not Ellipsis. `...` in plan text means keep live block.

## Other criteria

- KV packing: plan out of scope; `Block` not in modify list.
- Task 1.1: no `MoRRouter` import; `test_mor.py` does not exist. Tests would pass on current `LoopBlock` (`router` not in `__init__`; forward `[B,T,d]`).
- Task 8 freeze uses `deeploop_scale=False` so DeepLoop after mask-out does not break `allclose` vs R=1.
- `mor_router.py` only imports torch; no cycle with `loop_block` / `sandwich_model`.
- No numeric param-count inequalities in this plan.

## Verdict notes

Line numbers have not drifted. Paths exist. pytest from `m2r/` works.

Verdict: PROCEED TO PHASE 1
