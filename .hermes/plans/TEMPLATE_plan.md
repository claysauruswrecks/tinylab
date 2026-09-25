# [Feature Name] Implementation Plan

> **For Hermes:** Use subagent-driven-development skill to implement this plan task-by-task.

**Goal:** [One sentence]

**Architecture:** [2-3 sentences]

**Tech Stack:** [Libraries]

**Status:** PENDING | IN PROGRESS | COMPLETE

**Plan slug:** `YYYY-MM-DD_HHMMSS-slug`

**Repo root:** `/home/hermes/workspace/private/littlemachines`

**Code root:** `/home/hermes/workspace/private/littlemachines/m2r`

**Parent plan:** `.hermes/plans/looping-benchmark-13-phase.md` Phase N.

---

## Execution tracking

| Phase | Status | Commit |
|-------|--------|--------|
| 0 Plan review | pending | |
| 1.1 … | pending | |
| N Refactor review | pending | |
| N+1 Refactor impl | pending | |
| Handoff | pending | |

Update this table after every parent verify+commit. Do not skip rows.

---

## Phase 0: Plan Review

**Before any implementation starts**, dispatch a review subagent to:
1. Read the actual source at every file path
2. Verify line numbers
3. Confirm constraints are feasible
4. Write `.hermes/plans/[PLAN_SLUG]_review_notes.md`

**Review criteria:**
- [ ] All file paths exist
- [ ] Line numbers match source
- [ ] No two tasks modify the same file without merge instructions
- [ ] Verification commands work in this environment
- [ ] Code snippets parse
- [ ] Verdict: `REVISE PLAN` or `PROCEED TO PHASE 1`

Do not edit product code in Phase 0.

---

## Phase 1: …

### Task 1.1: …

**Objective:** One sentence.

**Files:**
- Create / Modify / Test: absolute paths

**Code (complete, copy-paste):**

```python
# full snippet
```

**Verification:** exact command + expected output

**Constraints:** what NOT to do. One file per task. No commit. No training.

---

## Phase N: Refactor Review

Dispatch a refactor review subagent. Write `_refactor_plan.md`. No product edits.

---

## Phase N+1: Refactor Implementation

REQUIRED always. Do not skip when CLEAN. Re-read every modified file, apply residual nits, re-verify, write `_refactor_handoff.md`.

---

## Handoff

Write `_handoff.md`. Mark **Status: COMPLETE**. Parent verifies pytest then commits.
