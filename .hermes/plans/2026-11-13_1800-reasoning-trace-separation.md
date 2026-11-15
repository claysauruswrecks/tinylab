# Reasoning Trace Separation — YAML Dataset Config

> **For Hermes:** Use subagent-driven-development skill to implement this plan task-by-task.

**Goal:** Each dataset gets a declarative YAML config that declares its columns, format, and parsing rules. The `_format_messages()` method reads this config to decide whether to use `reasoning_content`, parse embedded delimiters, or treat content as raw. This makes adding new datasets a YAML edit — no code changes.

**Architecture:**
1. `tinylab/data/datasets.yaml` — declarative config for every dataset
2. `tinylab/data/datasets_config.py` — loader + registry (load YAML once at startup, provide `get_dataset_config(key)`)
3. `tinylab/data/dataset.py` — `_format_messages()` reads config to decide parsing strategy
4. `_parse_reasoning_trace()` — generic delimiter parser (used when config says `fallback: parse_content`)

**Tech Stack:** Python 3.14, tinylab codebase, HuggingFace datasets, PyYAML

**Status:** PENDING

**Plan slug:** `2026-11-13_1800-reasoning-trace-separation`

**Repo root:** `/Users/couchetard/openagent-workspace/private/tinylab`

**Code root:** `/Users/couchetard/openagent-workspace/private/tinylab/tinylab`

---

## Execution tracking

| Phase | Status | Commit |
|-------|--------|--------|
| 0 Plan review | pending | |
| 1.1 Create datasets.yaml with all known datasets | pending | |
| 1.2 Create datasets_config.py loader + registry | pending | |
| 1.3 Add _parse_reasoning_trace() to dataset.py | pending | |
| 1.4 Wire _format_messages() to use dataset config | pending | |
| 1.5 Wire nemotron_datasets.py to use dataset config | pending | |
| 1.6 Add tests for datasets_config | pending | |
| 1.7 Add tests for _parse_reasoning_trace | pending | |
| 1.8 Add tests for _format_messages with YAML config | pending | |
| 1.9 Verify existing tests still pass | pending | |
| Refactor review | pending | |
| Refactor impl | pending | |
| Handoff | pending | |

Update this table after every parent verify+commit. Do not skip rows.

---

## Architecture: YAML dataset config schema

Each dataset gets one entry in `datasets.yaml`. The config declares:
- **source** — HF dataset name (or `local` / `arithmetic`)
- **column** — which column holds the content
- **format** — `multi-turn` (has `messages`), `structured` (has named fields like `solution`/`output`), `raw` (full sequence trained)
- **reasoning** — optional section with parsing rules

```yaml
# tinylab/data/datasets.yaml

datasets:
  nemotron-sft-math-v4:
    source: nvidia/Nemotron-SFT-Math-v4
    column: messages
    format: multi-turn
    reasoning:
      field: reasoning_content      # prefer this field if present
      fallback: parse_content        # if null/missing, parse embedded delimiters
      delimiters:                    # patterns to try in order (first match wins)
        - start: "````thinking````"
          end: "````/thinking````"
        - start: ""
          end: ""
        - start: "```"
          end: "```"
        - start: "<thought>"
          end: "</thought>"

  nemotron-sft-math-v4-opencode:
    source: nvidia/OpenCodeReasoning
    column: input                   # for structured format
    format: structured              # has separate solution/output fields
    reasoning:
      field: solution               # treat 'solution' as reasoning
      answer_field: output          # treat 'output' as answer

  open-r1-math-220k:
    source: open-r1/OpenR1-Math-220k
    column: messages
    format: multi-turn
    reasoning:
      field: reasoning_content
      fallback: parse_content
      delimiters:
        - start: ""
          end: ""

  nemotron-pretrain-formal-logic:
    source: nvidia/Nemotron-Pretraining-Specialized-v1.1
    dataset_config: Nemotron-Pretraining-Formal-Logic
    column: text
    format: raw                     # no special tokens, full sequence trained

  nemotron-pretrain-economics:
    source: nvidia/Nemotron-Pretraining-Specialized-v1.1
    dataset_config: Nemotron-Pretraining-Economics
    column: text
    format: raw

  nemotron-pretrain-multiple-choice:
    source: nvidia/Nemotron-Pretraining-Specialized-v1.1
    dataset_config: Nemotron-Pretraining-Multiple-Choice
    column: text
    format: raw

  nemotron-pretrain-unconditional-algorithmic:
    source: nvidia/Nemotron-Pretraining-Specialized-v1.1
    dataset_config: Nemotron-Pretraining-Unconditional-Algorithmic
    column: text
    format: raw

  local:
    source: local
    column: content
    format: multi-turn
    reasoning:
      field: reasoning_content
      fallback: parse_content
      delimiters: []                # no delimiters — rely on reasoning_content

  arithmetic:
    source: arithmetic
    column: problem                 # generates problem/solution pairs
    format: structured
    reasoning:
      field: solution
      answer_field: answer
```

---

## Phase 0: Plan Review

**Before any implementation starts**, dispatch a review subagent to:
1. Read the actual source at every file path
2. Verify line numbers
3. Confirm constraints are feasible
4. Write `.hermes/plans/2026-11-13_1800-reasoning-trace-separation_review_notes.md`

**Review criteria:**
- [ ] All file paths exist
- [ ] Line numbers match source
- [ ] No two tasks modify the same file without merge instructions
- [ ] Verification commands work in this environment
- [ ] Code snippets parse
- [ ] Verdict: `REVISE PLAN` or `PROCEED TO PHASE 1`

Do not edit product code in Phase 0.

---

## Phase 1: Implementation

### Task 1.1: Create datasets.yaml

**Objective:** Write the YAML config file with entries for all currently known datasets.

**Files:**
- Create: `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/data/datasets.yaml`

**Code (complete, copy-paste):**

```yaml
# Dataset configuration for tinylab data pipeline.
#
# Each dataset entry declares:
#   - source: HuggingFace dataset name (or "local", "arithmetic")
#   - dataset_config: HF dataset_config if applicable (e.g. "Nemotron-Pretraining-Formal-Logic")
#   - column: column name for content
#   - format: "multi-turn" (has messages), "structured" (has named fields), "raw" (full sequence)
#   - reasoning: (optional) how to separate reasoning from answer
#       - field: name of the reasoning_content column (preferred)
#       - fallback: "parse_content" or "none"
#       - delimiters: ordered list of {start, end} patterns to try

datasets:
  nemotron-sft-math-v4:
    source: nvidia/Nemotron-SFT-Math-v4
    column: messages
    format: multi-turn
    reasoning:
      field: reasoning_content
      fallback: parse_content
      delimiters:
        - start: "````thinking````"
          end: "````/thinking````"
        - start: ""
          end: ""
        - start: "```"
          end: "```"
        - start: "<thought>"
          end: "</thought>"

  nemotron-sft-math-v4-opencode:
    source: nvidia/OpenCodeReasoning
    dataset_config: split_0
    column: input
    format: structured
    reasoning:
      field: solution
      answer_field: output

  open-r1-math-220k:
    source: open-r1/OpenR1-Math-220k
    column: messages
    format: multi-turn
    reasoning:
      field: reasoning_content
      fallback: parse_content
      delimiters:
        - start: ""
          end: ""

  nemotron-pretrain-formal-logic:
    source: nvidia/Nemotron-Pretraining-Specialized-v1.1
    dataset_config: Nemotron-Pretraining-Formal-Logic
    column: text
    format: raw

  nemotron-pretrain-economics:
    source: nvidia/Nemotron-Pretraining-Specialized-v1.1
    dataset_config: Nemotron-Pretraining-Economics
    column: text
    format: raw

  nemotron-pretrain-multiple-choice:
    source: nvidia/Nemotron-Pretraining-Specialized-v1.1
    dataset_config: Nemotron-Pretraining-Multiple-Choice
    column: text
    format: raw

  nemotron-pretrain-unconditional-algorithmic:
    source: nvidia/Nemotron-Pretraining-Specialized-v1.1
    dataset_config: Nemotron-Pretraining-Unconditional-Algorithmic
    column: text
    format: raw

  local:
    source: local
    column: content
    format: multi-turn
    reasoning:
      field: reasoning_content
      fallback: parse_content
      delimiters: []

  arithmetic:
    source: arithmetic
    column: problem
    format: structured
    reasoning:
      field: solution
      answer_field: answer
```

**Verification:**

Run:
```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
python -c "
import yaml
data = yaml.safe_load(open('tinylab/data/datasets.yaml'))
assert 'datasets' in data
assert len(data['datasets']) >= 9
assert data['datasets']['nemotron-sft-math-v4']['reasoning']['field'] == 'reasoning_content'
assert data['datasets']['nemotron-pretrain-formal-logic']['format'] == 'raw'
assert data['datasets']['nemotron-sft-math-v4-opencode']['format'] == 'structured'
print('YAML config valid —', len(data['datasets']), 'datasets defined')
"
```

Expected: `YAML config valid — 9 datasets defined`

**Constraints:**
- Do NOT modify any other file
- Do NOT commit
- Must be valid YAML (verified by Python yaml.safe_load)
- Must include all datasets from nemotron_datasets.py + local + arithmetic

---

### Task 1.2: Create datasets_config.py loader + registry

**Objective:** Create a module that loads the YAML once at import time and provides a `get_dataset_config(key)` function.

**Files:**
- Create: `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/data/datasets_config.py`

**Code (complete, copy-paste):**

```python
"""Declarative dataset configuration loader.

Loads tinylab/data/datasets.yaml at import time and provides
get_dataset_config(key) for looking up parsing rules.

Each dataset entry maps to a dataset key used in training configs.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Optional

import yaml

# Absolute path to the YAML config — loaded once at import time.
_CONFIG_PATH = Path(__file__).parent / "datasets.yaml"
_DATASETS: dict[str, dict[str, Any]] | None = None


def _load_datasets() -> dict[str, dict[str, Any]]:
    """Load and return the datasets YAML as a dict."""
    with open(_CONFIG_PATH, "r") as f:
        data = yaml.safe_load(f)
    return data.get("datasets", {})


def get_dataset_config(key: str) -> dict[str, Any] | None:
    """Return the config for *key*, or None if not found.

    The key is the short name used in training configs (e.g.
    ``"nemotron-sft-math-v4"``), not the full HF dataset name.

    Returns a dict with keys: source, column, format, reasoning (optional).
    """
    global _DATASETS
    if _DATASETS is None:
        _DATASETS = _load_datasets()
    return _DATASETS.get(key)


def resolve_dataset_key(dataset_name: str) -> str | None:
    """Map a dataset name (HF alias or key) to a YAML config key.

    Known HF dataset names map to their config key. If the name
    matches a YAML key directly, return it. Otherwise return None.

    Args:
        dataset_name: HF dataset name (e.g. "nvidia/Nemotron-SFT-Math-v4")
                      or config key (e.g. "nemotron-sft-math-v4").

    Returns:
        Config key string, or None if no mapping found.
    """
    global _DATASETS
    if _DATASETS is None:
        _DATASETS = _load_datasets()

    # Direct key match
    if dataset_name in _DATASETS:
        return dataset_name

    # Build reverse map: HF name -> config key
    _reverse: dict[str, str] = {}
    for cfg_key, cfg in _DATASETS.items():
        source = cfg.get("source", "")
        if source:
            _reverse[source] = cfg_key
        dc = cfg.get("dataset_config", "")
        if dc:
            _reverse[f"{source}/{dc}"] = cfg_key

    return _reverse.get(dataset_name)


def format_type(key: str) -> str | None:
    """Return the format type for a dataset key, or None."""
    cfg = get_dataset_config(key)
    return cfg.get("format") if cfg else None
```

**Verification:**

Run:
```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
python -c "
from tinylab.data.datasets_config import get_dataset_config, resolve_dataset_key

# Direct key lookup
cfg = get_dataset_config('nemotron-sft-math-v4')
assert cfg is not None
assert cfg['reasoning']['field'] == 'reasoning_content'
assert cfg['reasoning']['fallback'] == 'parse_content'
assert len(cfg['reasoning']['delimiters']) == 4

# Reverse resolution from HF name
key = resolve_dataset_key('nvidia/Nemotron-SFT-Math-v4')
assert key == 'nemotron-sft-math-v4'

# Pretrain format
key = resolve_dataset_key('nvidia/Nemotron-Pretraining-Specialized-v1.1')
assert key == 'nemotron-pretrain-formal-logic'

# Unknown returns None
assert resolve_dataset_key('nonexistent') is None

print('datasets_config.py verified — all lookups correct')
"
```

Expected: `datasets_config.py verified — all lookups correct`

**Constraints:**
- Do NOT modify any other file
- Do NOT commit
- YAML loaded once at first call (lazy singleton)
- Must handle both direct key and HF name lookup
- Must return None for unknown keys (not raise)

---

### Task 1.3: Add _parse_reasoning_trace() to dataset.py

**Objective:** Add a static method that detects reasoning delimiters and splits content into (reasoning_text, answer_text).

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/data/dataset.py` (add after line 488, before `_format_messages`)

**Code (complete, copy-paste):**

Add this static method to the `TokenizedDataset` class, right after `_format_lc_row()` (after line 488):

```python
    @staticmethod
    def _parse_reasoning_trace(content: str, delimiters: list[dict[str, str]] | None = None) -> tuple[str, str]:
        """Parse embedded reasoning trace from assistant content.

        Detects reasoning delimiters and splits content into
        (reasoning_text, answer_text).  Returns (content, "") if no
        delimiter is found or no delimiters are configured.

        Delimiters are checked in priority order (first match wins).
        Each delimiter is a dict with 'start' and 'end' keys.

        Args:
            content: Raw assistant content string.
            delimiters: Ordered list of {start, end} patterns.
                        If None, uses built-in default patterns.

        Returns:
            (reasoning_text, answer_text) tuple.
        """
        if not content:
            return ("", "")

        # Use default patterns if none provided
        if delimiters is None:
            delimiters = [
                {"start": "````thinking````", "end": "````/thinking````"},
                {"start": "", "end": ""},
                {"start": "```", "end": "```"},
                {"start": "<thought>", "end": "</thought>"},
            ]

        for delim in delimiters:
            start = delim.get("start", "")
            end = delim.get("end", "")

            if not start and not end:
                # Empty delimiter — DeepSeek R1 style
                if "<think>
</think>

" in content and "</think>" in content:
                    reasoning = content.split("<think>
</think>

")[1].split("</think>")[0].strip()
                    answer = content.split("</think>")[1].strip()
                    if reasoning and answer:
                        return (reasoning, answer)
                continue

            if start and end:
                parts = content.split(start)
                if len(parts) >= 2:
                    inner = parts[1].split(end)
                    if len(inner) >= 2:
                        reasoning = inner[0].strip()
                        answer = inner[1].strip()
                        if reasoning and answer:
                            return (reasoning, answer)

        # No delimiter found — content is not a reasoning trace
        return (content, "")
```

**Verification:**

Run:
```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
python -c "
from tinylab.data.dataset import TokenizedDataset

# Test Qwen3 style
r, a = TokenizedDataset._parse_reasoning_trace(
    '````thinking\nLet me compute: 2+2=4\n````/thinking\n\nThe answer is 4.',
    [{'start': '````thinking````', 'end': '````/thinking````'}]
)
assert r == 'Let me compute: 2+2=4', f'Expected reasoning, got: {r!r}'
assert a == 'The answer is 4.', f'Expected answer, got: {a!r}'

# Test DeepSeek style
r, a = TokenizedDataset._parse_reasoning_trace(
    '<think>
</think>

[TRUNCATED — output exceeded 100K chars, full text saved to disk]

<tool_call>
<function=read_file>
<parameter=limit>
200