# Flatten m2r → tinylab Namespace

> **For Hermes:** Use subagent-driven-development skill to implement this plan task-by-task.

**Goal:** Move all contents of `m2r/` up into `tinylab/`, renaming the package from `m2r` to `tinylab`. After this, consumers do `pip install tinylab` then `from tinylab import config`, `from tinylab.model import Model`, etc. The `m2r/` directory and all `m2r` import references are eliminated.

**Import model after flatten:**
- `tinylab/__init__.py` stays at root (the tinylab package)
- `tinylab/config.py` → `from tinylab.config import ModelConfig`
- `tinylab/model/core.py` → `from tinylab.model.core import Model`
- `tinylab/bench/runners/` → `from tinylab.bench.runners import grid`
- `tinylab/train/main.py` → `from tinylab.train.main import train`

**Tech Stack:** Python, setuptools (pyproject.toml), Makefile, uv

---

## Current State Analysis

### Repo root (`tinylab/`) contains:
- `tinylab/__init__.py` — thin wrapper, imports nothing
- `m2r/` — the Python package directory (what we're moving)
- Root-level files that are **duplicates** with m2r/:
  - `CONTRIBUTING.md` (DIFFERENT content)
  - `LICENSE` (DIFFERENT content)
  - `README.md` (DIFFERENT content)
  - `__init__.py` (DIFFERENT content)
  - `pyproject.toml` (DIFFERENT — setuptools backend, m2r name)
  - `uv.lock` (DIFFERENT — auto-generated, irrelevant)
- Root-level unique files: `RELEASE_CHECKLIST.md`, `bench_single.py`, `requirements.txt`, `ruff.toml`, `schema.md`, `test_stored_params.py`, `wandb_analysis.json`
- Root-level `scripts/` — 81 training/debug scripts
- Root-level `bench/` — 55+ dated run result directories + `bench_compile_results.csv`
- Root-level `checkpoints/`, `logs/`, `models/`, `plans/`, `research_notes/`, `vendor/`, `wandb/`, `wandb-data/`, `wiki/`

### `m2r/` package contains:
- Python package files: `__init__.py`, `__main__.py`, `api_server.py`, `catalog.py`, `config.py`, `infer.py`, `check_wandb.py`, `mypy.ini`, `pyproject.toml`, `uv.lock`, `Makefile`
- Subpackages: `bench/` (runners, suites, utils), `data/`, `model/`, `training/`, `tests/`, `scripts/` (14 utility scripts), `train/`, `elicitation/`, `inference/`
- Docs: `CONTRIBUTING.md`, `INFERENCE_BENCHMARK.md`, `LICENSE`, `README.md`, `component_suite_mapping.md`, `training_summary_v1.md`

### Duplicate resolution decisions:
| File | Root | m2r/ | Decision |
|------|------|------|----------|
| `CONTRIBUTING.md` | tinylab version | m2r version | Keep root (tinylab-focused) |
| `LICENSE` | tinylab version | m2r version | Keep root |
| `README.md` | tinylab version | m2r version | Merge: use m2r content (more detailed), add tinylab branding |
| `__init__.py` | tinylab wrapper | m2r package docstring | Rewrite: tinylab package docstring |
| `pyproject.toml` | setuptools, m2r name | hatchling, m2r name, more deps | Rewrite: setuptools, tinylab name, merge deps |
| `uv.lock` | stale | stale | Regenerate after changes |

### Directory merge decisions:
| Directory | Root | m2r/ | Decision |
|-----------|------|------|----------|
| `bench/` | 55+ dated run dirs + `bench_compile_results.csv` | `__init__.py`, `runners/`, `suites/`, `utils/`, YAML configs, scripts | Merge: keep root run dirs, add m2r code |
| `scripts/` | 81 training/debug scripts | 14 utility scripts (`download_data.py`, `train.py`, etc.) | Merge: keep all, no conflicts |

---

## Step-by-Step Plan

### Task 1: Create backup snapshot

**Objective:** Save current state before any changes.

**Files:** None (git operation)

**Step 1:** Create a backup branch

```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
git checkout -b backup/pre-flatten-tinylab
git checkout main
```

**Verification:**
```bash
git branch | grep pre-flatten
```

Expected: `backup/pre-flatten-tinylab` appears in branch list.

---

### Task 2: Write tinylab/__init__.py

**Objective:** Create the new tinylab package init with proper docstring.

**Files:** `tinylab/__init__.py`

**Step 1:** Write the new tinylab/__init__.py

```python
"""TinyLab — Tiny causal LM built for single-core AMX training.

v0 architecture recreated from vendor/amx-reasoning-v1-instruct/m2r/
Source: https://huggingface.co/amx-reasoning-v1-instruct

Architecture (v0):
- d_model=256, n_layers=6
- layer_types = [swa, lin, swa, lin, swa, lin]
- Sliding-window attention (256-token chunks) + gated linear attention
- Tied embeddings, 131k vocab, GLU MLP
- ~3.3M active params, 15 MB bf16

Usage:
    from tinylab.config import ModelConfig
    from tinylab.model.core import Model

    cfg = ModelConfig()          # v0 defaults
    model = Model(cfg)           # build
"""

from __future__ import annotations

__version__ = "0.1.0"
```

---

### Task 3: Move m2r/ Python package files into tinylab/

**Objective:** Move all files from `m2r/` into `tinylab/` (the Python package).

**Files:** All files under `m2r/`

**Step 1:** Create tinylab/ subdirectories

```bash
cd /Users/couchetard/openagent-workspace/private/tinylab

for dir in bench data elicitation inference model scripts tests train training; do
    if [ -d "m2r/$dir" ] && [ ! -d "tinylab/$dir" ]; then
        mkdir -p "tinylab/$dir"
        echo "Created: tinylab/$dir/"
    fi
done
```

**Step 2:** Move Python package files into tinylab/

```bash
cd /Users/couchetard/openagent-workspace/private/tinylab

# Move top-level Python files from m2r/ to tinylab/
for f in __main__.py api_server.py catalog.py config.py infer.py check_wandb.py; do
    if [ -f "m2r/$f" ]; then
        mv "m2r/$f" "tinylab/$f"
        echo "Moved: m2r/$f -> tinylab/$f"
    fi
done

# Move config files into tinylab/
for f in mypy.ini; do
    if [ -f "m2r/$f" ]; then
        mv "m2r/$f" "tinylab/$f"
        echo "Moved: m2r/$f -> tinylab/$f"
    fi
done
```

**Step 3:** Move m2r/ subdirectories into tinylab/

```bash
cd /Users/couchetard/openagent-workspace/private/tinylab

# Move subdirectories from m2r/ to tinylab/
for dir in bench model training tests train elicitation inference; do
    if [ -d "m2r/$dir" ]; then
        # Copy contents (don't overwrite root dirs yet)
        cp -r "m2r/$dir"/* "tinylab/$dir"/ 2>/dev/null || true
        echo "Copied: m2r/$dir/ -> tinylab/$dir/"
    fi
done

# Handle scripts/ specially — merge with root scripts/
if [ -d "m2r/scripts" ] && [ -d "scripts" ]; then
    for f in tinylab/scripts/*.py tinylab/scripts/*.sh; do
        if [ -f "$f" ]; then
            fname=$(basename "$f")
            if [ ! -f "scripts/$fname" ]; then
                cp "$f" scripts/
                echo "Copied: tinylab/scripts/$fname -> scripts/$fname"
            else
                echo "SKIP (conflict): scripts/$fname"
            fi
        fi
    done
fi
```

**Step 4:** Merge root bench/ with tinylab/bench/

```bash
cd /Users/couchetard/openagent-workspace/private/tinylab

# Root bench/ has dated run dirs and bench_compile_results.csv
# tinylab/bench/ has code: runners/, suites/, utils/, configs, __init__.py
# Move bench_single.py into tinylab/bench/ for consistency
if [ -f "bench_single.py" ]; then
    mv bench_single.py tinylab/bench/
    echo "Moved: bench_single.py -> tinylab/bench/"
fi

# Move bench_compile_results.csv into tinylab/bench/
if [ -f "bench_compile_results.csv" ]; then
    mv bench_compile_results.csv tinylab/bench/
    echo "Moved: bench_compile_results.csv -> tinylab/bench/"
fi
```

**Verification:**
```bash
ls tinylab/
ls tinylab/model/ | head -10
ls tinylab/bench/runners/ | head -10
ls tinylab/scripts/ | head -10
```

Expected: All directories and files appear under tinylab/.

---

### Task 4: Merge root-level files with tinylab/ versions

**Objective:** Update root-level files that had duplicates with m2r/.

**Files:** `CONTRIBUTING.md`, `LICENSE`, `README.md`

**Step 1:** README.md — use m2r version (more detailed) but update name

```bash
cd /Users/couchetard/openagent-workspace/private/tinylab

# Copy m2r README (it has better content) but rename project references
cp m2r/README.md README.md
sed -i '' 's/M2R/tinylab/g' README.md
sed -i '' 's/m2r/tinylab/g' README.md
```

**Step 2:** CONTRIBUTING.md — keep root version (tinylab-focused). No action needed.

**Step 3:** LICENSE — keep root version. No action needed.

---

### Task 5: Update pyproject.toml

**Objective:** Create a unified pyproject.toml with tinylab name.

**Files:** `pyproject.toml`

**Step 1:** Write new pyproject.toml — merge root (setuptools) and m2r (more complete deps)

```toml
[build-system]
requires = ["setuptools>=68.0", "wheel"]
build-backend = "setuptools.build_meta"

[project]
name = "tinylab"
version = "0.1.0"
description = "tinylab — Tiny causal LM built for single-core AMX training. Recreated from vendor source."
readme = "README.md"
license = {text = "MIT"}
requires-python = ">=3.11"
authors = [
    {name = "tinylab Contributors"},
]
classifiers = [
    "Development Status :: 3 - Alpha",
    "Intended Audience :: Developers",
    "Intended Audience :: Science/Research",
    "License :: OSI Approved :: MIT License",
    "Programming Language :: Python :: 3",
    "Programming Language :: Python :: 3.11",
    "Programming Language :: Python :: 3.12",
    "Topic :: Scientific/Engineering :: Artificial Intelligence",
    "Topic :: Software Development :: Libraries :: Python Modules",
]
dependencies = [
    "torch>=2.5",
    "pyyaml>=6.0",
    "safetensors>=0.4",
    "tokenizers>=0.20",
    "transformers>=4.40",
    "wandb>=0.30.0",
    "datasets>=5.0.1",
    "numpy>=2.4.6",
    "pytest>=9.1.1",
    "hf>=1.33.0",
]

[project.optional-dependencies]
bench = ["numpy>=1.26"]
dev = ["pytest>=8.0", "numpy>=1.26", "mypy>=1.10", "pydantic>=2.0"]

[project.urls]
Homepage = "https://github.com/0xgang/tinylab"
Repository = "https://github.com/0xgang/tinylab"
Issues = "https://github.com/0xgang/tinylab/issues"

[project.scripts]
"tinylab-infer" = "tinylab.infer:main"
"tinylab-train" = "tinylab.train.main:train"
"tinylab-bench" = "tinylab.bench.runners.grid:main"

[tool.mypy]
config_file = "tinylab/mypy.ini"

[tool.setuptools.packages.find]
where = ["."]
include = ["tinylab*"]

[tool.pyright]
typeCheckingMode = "basic"

[tool.ruff]
line-length = 120
```

---

### Task 6: Update .gitignore

**Objective:** Merge root and m2r .gitignore, removing m2r/ path prefixes.

**Files:** `.gitignore`

**Step 1:** Read both .gitignore files and merge

```bash
cd /Users/couchetard/openagent-workspace/private/tinylab

# m2r/.gitignore paths like "tinylab/data/tokenizer/" become "tinylab/data/tokenizer/"
cat m2r/.gitignore | sed 's|m2r/|tinylab/|g' > /tmp/m2r_gitignore_updated.txt

# Combine: root .gitignore first (more specific), then m2r patterns (broader)
cat .gitignore /tmp/m2r_gitignore_updated.txt | sort -u > .gitignore.new

# Remove empty lines and deduplicate
grep -v '^$' .gitignore.new | awk '!seen[$0]++' > .gitignore
rm .gitignore.new /tmp/m2r_gitignore_updated.txt
```

**Verification:**
```bash
cat .gitignore
```

Expected: Unified gitignore with no `m2r/` prefixes, tinylab/ paths used.

---

### Task 7: Update all Python imports — replace m2r with tinylab

**Objective:** Update 120+ files that import `from tinylab.*` to use `tinylab.*`.

**Files:** All `.py` files under `tinylab/`

**Step 1:** Apply sed replacements across all Python files in tinylab/

```bash
cd /Users/couchetard/openagent-workspace/private/tinylab

# Replace all 'from tinylab.X' with 'from tinylab.X' patterns
find tinylab/ -name '*.py' -not -path '*/__pycache__/*' \
  -not -path '*/.mypy_cache/*' -not -path '*/.pytest_cache/*' \
  -exec sed -i '' 's/from m2r\./from tinylab./g' {} +

# Replace all 'import m2r.' patterns
find tinylab/ -name '*.py' -not -path '*/__pycache__/*' \
  -not -path '*/.mypy_cache/*' -not -path '*/.pytest_cache/*' \
  -exec sed -i '' 's/import m2r\./import tinylab./g' {} +
```

**Step 2:** Verify no remaining m2r imports in tinylab/

```bash
grep -r 'from m2r\.' --include='*.py' tinylab/ | grep -v '__pycache__'
grep -r 'import m2r\.' --include='*.py' tinylab/ | grep -v '__pycache__'
```

Expected: No output (all m2r imports replaced).

**Note:** This handles:
- `from tinylab.config import ModelConfig` → `from tinylab.config import ModelConfig`
- `from tinylab.model.core import Model` → `from tinylab.model.core import Model`
- `from tinylab.bench.runners import grid` → `from tinylab.bench.runners import grid`
- `from tinylab.m2r.config import ...` → `from tinylab.config import ...`

---

### Task 8: Update tinylab/__init__.py imports

**Objective:** Fix any imports in tinylab's own __init__.py.

**Files:** `tinylab/__init__.py`

**Step 1:** The new __init__.py (written in Task 2) has no imports from m2r, so no changes needed.

---

### Task 9: Update Makefile

**Objective:** Fix all m2r. prefixes in the Makefile and move it into tinylab/.

**Files:** `Makefile`

**Step 1:** Move Makefile into tinylab/ and update paths

```bash
cd /Users/couchetard/openagent-workspace/private/tinylab

# Move Makefile into tinylab/
mv Makefile tinylab/Makefile

# Update M2R_MODULE reference
sed -i '' 's|M2R_MODULE := m2r.bench.runners|M2R_MODULE := tinylab.bench.runners|' tinylab/Makefile

# Update PYTHONPATH references — after flattening, PYTHONPATH=.. is no longer needed
sed -i '' 's|PYTHONPATH=.. uv run|uv run|g' tinylab/Makefile
sed -i '' 's|PYTHONPATH=.. uv run -m|uv run -m|g' tinylab/Makefile

# Update all m2r.bench references
sed -i '' 's|m2r\.bench\.|tinylab.bench.|g' tinylab/Makefile
sed -i '' 's|m2r\.bench/select_fastest|tinylab.bench/select_fastest|g' tinylab/Makefile
sed -i '' 's|m2r\.bench/gen_train_top|tinylab.bench/gen_train_top|g' tinylab/Makefile

# Update m2r/training, m2r/model, m2r/train references
sed -i '' 's|m2r\.training\.|tinylab.training.|g' tinylab/Makefile
sed -i '' 's|m2r\.model\.|tinylab.model.|g' tinylab/Makefile
sed -i '' 's|m2r\.train\.|tinylab.train.|g' tinylab/Makefile
sed -i '' 's|m2r\.config\.|tinylab.config.|g' tinylab/Makefile
```

**Step 2:** Verify

```bash
grep -n 'm2r\.' tinylab/Makefile
```

Expected: No matches for `m2r.bench`, `m2r.training`, `m2r.model`, `m2r.train`.

---

### Task 10: Update conftest.py and test fixtures

**Objective:** Fix pytest configuration that references m2r paths.

**Files:** `tinylab/tests/conftest.py`

**Step 1:** Read and update conftest.py

```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
cat tinylab/tests/conftest.py
```

Look for `sys.path` insertions or m2r references and update them.

**Step 2:** Update test files referencing m2r paths

```bash
find tinylab/tests/ -name '*.py' -exec sed -i '' 's|m2r\.|tinylab.|g' {} +
```

---

### Task 11: Update root-level scripts/ imports

**Objective:** Fix imports in root scripts/ that reference m2r.

**Files:** `scripts/*.py`

**Step 1:** Update imports in root scripts

```bash
cd /Users/couchetard/openagent-workspace/private/tinylab

# Scripts at root import from m2r — update to tinylab
find scripts/ -name '*.py' -exec sed -i '' 's/from m2r\./from tinylab./g' {} +
find scripts/ -name '*.py' -exec sed -i '' 's/import m2r\./import tinylab./g' {} +
```

---

### Task 12: Remove old m2r/ directory

**Objective:** Delete the now-empty m2r/ directory.

**Files:** `m2r/`

**Step 1:** Verify m2r/ is empty of meaningful content

```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
find m2r/ -type f -not -path '*/__pycache__/*' -not -path '*/.git/*' -not -path '*/.mypy_cache/*' -not -path '*/.pytest_cache/*' -not -path '*/.ruff_cache/*' -not -path '*/.venv/*' -not -path '*/vendor/*' -not -path '*/m2r.egg-info/*' | head -20
```

**Step 2:** Remove m2r/ directory

```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
rm -rf m2r/
```

**Step 3:** Verify m2r/ is gone

```bash
ls -d m2r/ 2>&1
```

Expected: `ls: m2r/: No such file or directory`

---

### Task 13: Update wiki references

**Objective:** Fix all wiki pages that reference `m2r/` paths.

**Files:** Wiki concept pages (15 files identified earlier)

**Step 1:** Update wiki pages to remove m2r references

```bash
cd /Users/couchetard/openagent-workspace/private/tinylab/wiki

# Find and replace m2r paths in wiki pages
for f in $(grep -rl 'm2r' concepts/ tasks/ references/ 2>/dev/null); do
    sed -i '' 's|tinylab/|tinylab/|g' "$f"
    sed -i '' 's|tinylab/scripts/|tinylab/scripts/|g' "$f"
    sed -i '' 's|tinylab/bench/|tinylab/bench/|g' "$f"
    sed -i '' 's|tinylab/data/|tinylab/data/|g' "$f"
    sed -i '' 's|tinylab/model/|tinylab/model/|g' "$f"
    sed -i '' 's|tinylab/training/|tinylab/training/|g' "$f"
    sed -i '' 's|tinylab/train/|tinylab/train/|g' "$f"
    sed -i '' 's|m2r\.config\.|tinylab.config.|g' "$f"
    sed -i '' 's|m2r\.model\.|tinylab.model.|g' "$f"
    sed -i '' 's|from m2r\.|from tinylab.|g' "$f"
    echo "Updated: $f"
done
```

---

### Task 14: Update .hermes/plans and review notes

**Objective:** Update any plan files that reference m2r/ paths.

**Files:** `.hermes/plans/` and `.hermes/reviews/`

**Step 1:** Update plan files

```bash
cd /Users/couchetard/openagent-workspace/private/tinylab

# Update plan files
for f in .hermes/plans/*.md .hermes/plans/archive/*.md .hermes/reviews/*.md; do
    if [ -f "$f" ]; then
        sed -i '' 's|tinylab/|tinylab/|g' "$f"
        sed -i '' 's|tinylab/scripts/|tinylab/scripts/|g' "$f"
        sed -i '' 's|tinylab/bench/|tinylab/bench/|g' "$f"
        sed -i '' 's|tinylab/data/|tinylab/data/|g' "$f"
        sed -i '' 's|tinylab/model/|tinylab/model/|g' "$f"
        sed -i '' 's|tinylab/training/|tinylab/training/|g' "$f"
        sed -i '' 's|tinylab/train/|tinylab/train/|g' "$f"
        sed -i '' 's|from m2r\.|from tinylab.|g' "$f"
    fi
done
```

---

### Task 15: Final verification and commit

**Objective:** Verify the flattened structure and commit.

**Step 1:** Check directory structure

```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
echo "=== tinylab/ package contents ==="
ls tinylab/
echo ""
echo "=== tinylab/model/ ==="
ls tinylab/model/ | head -10
echo ""
echo "=== tinylab/bench/ ==="
ls tinylab/bench/ | head -10
echo ""
echo "=== m2r/ gone? ==="
ls -d m2r/ 2>&1 || echo "m2r/ successfully removed"
echo ""
echo "=== Any remaining m2r/ imports? ==="
grep -r 'from m2r\.' --include='*.py' . | grep -v '.venv' | grep -v '__pycache__' | grep -v 'vendor/' | head -5 || echo "None found"
```

**Step 2:** Test basic imports

```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
uv run python -c "from tinylab.config import ModelConfig; print('config OK')"
uv run python -c "from tinylab.model.core import Model; print('model.core OK')"
uv run python -c "from tinylab.bench.runners import grid; print('bench.runners OK')"
```

**Step 3:** Commit

```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
git add -A
git status
git commit -m "refactor: flatten m2r → tinylab namespace — all m2r/ contents moved to tinylab/, imports updated"
```

**Step 4:** Verify git status is clean

```bash
git status --short
```

Expected: Only staged/committed files, no untracked files except caches.

---

## Risks and Trade-offs

1. **Import breakage:** Any code that imports `from tinylab.config import ...` will break. After this, use `from tinylab.config import ...`. This is intentional.

2. **bench/ merge:** Root `bench/` has 55+ dated run result directories. `tinylab/bench/` has code. The merge keeps both — run results stay in root `bench/`, code moves to `tinylab/bench/`. The root `bench/` directories are data, not code.

3. **scripts/ merge:** Root `scripts/` has 81 training scripts. `tinylab/scripts/` has 14 utility scripts. Both stay — root scripts are for development/training runs, tinylab scripts are library utilities.

4. **pyproject.toml backend:** Root uses setuptools, m2r/ uses hatchling. The merged version uses setuptools. This is fine for uv run from repo root.

5. **Makefile PYTHONPATH:** The Makefile uses `PYTHONPATH=..` to find the m2r package. After flattening, `PYTHONPATH=..` is no longer needed — `uv run` alone works.

6. **Wiki consistency:** 15+ wiki pages reference m2r paths. All must be updated.

## Open Questions

1. Should `tinylab/__init__.py` re-export common symbols? (e.g., `from tinylab import config, model`) — can be done as a follow-up.

2. The root `bench/` directory has dated run results. Should these be moved to a `bench-results/` directory for cleanliness? — deferred.

3. Should `ruff.toml` at root be moved into `tinylab/`? — keep at root, it applies to the whole repo.

## Files Summary

### Files moved from m2r/ to tinylab/:
- `__init__.py`, `__main__.py`, `api_server.py`, `catalog.py`, `config.py`, `infer.py`, `check_wandb.py`
- `mypy.ini`
- `Makefile`
- `bench/` (full directory with runners/, suites/, utils/, configs, __init__.py)
- `data/` (dataset loaders, tokenizers)
- `model/` (all model implementations)
- `training/` (trainers, helpers)
- `tests/` (all test files)
- `scripts/` (utility scripts — merged with root)
- `train/` (CLI, config, loop, main)
- `elicitation/` (filter, quality, tracer)
- `inference/` (api, server)

### Root files updated:
- `__init__.py` — rewritten with tinylab package docstring
- `pyproject.toml` — tinylab name, setuptools backend, merged deps
- `README.md` — copied from m2r/, updated branding
- `CONTRIBUTING.md` — kept root version
- `LICENSE` — kept root version
- `.gitignore` — merged with m2r version, paths updated
- `scripts/` — merged with tinylab/scripts/

### Root directories updated:
- `bench/` — kept dated run dirs, code moved to tinylab/bench/

### Deleted:
- `m2r/` directory (entire contents moved)
- `m2r.egg-info/` (regenerates on install)
