# Integration Test Consolidation

> **For Hermes:** Use subagent-driven-development skill to implement this plan task-by-task.

**Goal:** Consolidate 16 leak-test integration files into 5 focused files with shared helpers, `--verify` flag for assertions, and glob-based checkpoint loading.

**Architecture:** Extract a `conftest.py` with a `load_checkpoint()` helper that finds checkpoints by glob pattern. Group existing tests by model family (d512_fastsimcot, d256_fastsimcot, v1, hybrid, simcot, v43). Each group file keeps the original leak-test output (prints shapes, logits, generated text) and adds a `--verify` mode that runs assertions (top-k sanity, collapse detection, NaN check).

**Tech Stack:** pytest, glob, torch

**Status:** PENDING

**Plan slug:** `2025-01-15_1200-integration-test-consolidation`

**Repo root:** `/Users/couchetard/openagent-workspace/private/tinylab`

**Code root:** `/Users/couchetard/openagent-workspace/private/tinylab/tinylab`

---

## Execution tracking

| Phase | Status | Commit |
|-------|--------|--------|
| 0 Plan review | pending | |
| 1.1 Add conftest helpers | pending | |
| 1.2 Consolidate d512_fastsimcot tests | pending | |
| 1.3 Consolidate v1 tests | pending | |
| 1.4 Consolidate hybrid tests | pending | |
| 1.5 Consolidate simcot + v43 tests | pending | |
| 1.6 Add --verify assertions | pending | |
| 1.7 Run full test suite | pending | |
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
4. Write `.hermes/plans/2025-01-15_1200-integration-test-consolidation_review_notes.md`

**Review criteria:**
- [ ] All file paths exist
- [ ] Line numbers match source
- [ ] No two tasks modify the same file without merge instructions
- [ ] Verification commands work in this environment
- [ ] Code snippets parse
- [ ] Verdict: `REVISE PLAN` or `PROCEED TO PHASE 1`

Do not edit product code in Phase 0.

---

## Phase 1: Consolidation

### Task 1.1: Add conftest helpers for checkpoint loading and verify mode

**Objective:** Create shared fixtures in `conftest.py` that handle glob-based checkpoint finding and provide a `--verify` flag for assertion mode.

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/tests/conftest.py`

**Step 1: Read current conftest**

Read `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/tests/conftest.py` to preserve existing fixtures (config, mask, x).

**Step 2: Add checkpoint helper and verify flag**

Append these functions and fixture to the existing `conftest.py`:

```python
# ---------------------------------------------------------------------------
# Checkpoint loading helpers for integration/leak tests
# ---------------------------------------------------------------------------

import glob
import os

CHECKPOINT_DIR = os.path.join(os.path.dirname(__file__), '..', 'checkpoints')


def find_checkpoint(pattern: str) -> str | None:
    """Find a checkpoint file matching pattern in checkpoints/ dir.
    
    Returns the absolute path of the first match, or None.
    Uses glob with sorting by modification time (newest first).
    """
    search_dir = os.path.join(os.path.dirname(__file__), '..', 'checkpoints')
    matches = sorted(glob.glob(os.path.join(search_dir, pattern)),
                     key=os.path.getmtime, reverse=True)
    return matches[0] if matches else None


def pytest_addoption(parser):
    """Add --verify flag to pytest for assertion-based mode."""
    parser.addoption(
        '--verify',
        action='store_true',
        default=False,
        help='Run assertion-based verification checks (default: leak-test print mode)',
    )


def pytest_configure(config):
    """Make --verify available as a pytest marker."""
    config.addinivalue_line(
        'markers', 'verify: mark test to run with assertion checks'
    )
```

**Step 3: Verify syntax**

Run: `python -c "import ast; ast.parse(open('/Users/couchetard/openagent-workspace/private/tinylab/tinylab/tests/conftest.py').read())"`

Expected: no output (parse succeeds).

**Constraints:**
- Do NOT modify any existing fixtures (config, mask, x)
- Do NOT add any test functions to conftest
- Keep the checkpoint dir relative to the tests/ dir, not absolute paths

---

### Task 1.2: Consolidate d512_fastsimcot tests

**Objective:** Merge 5 d512 fastsimcot files into one with parameterized test modes.

**Files:**
- Create: `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/tests/integrate_d512_fastsimcot.py`
- Delete: `integrate_test_d512_bpe.py`, `integrate_test_d512_correct.py`, `integrate_test_d512_gru_match.py`, `integrate_test_d512_patched_body.py`, `integrate_test_d512_quick.py`

**Step 1: Read all 5 source files**

Read all 5 d512 files to understand the unique test modes:
- `integrate_test_d512_quick.py` — body output + top-5 predictions
- `integrate_test_d512_correct.py` — full autoregressive generation with top-p sampling
- `integrate_test_d512_gru_match.py` — manual GRU sequence matching inference
- `integrate_test_d512_patched_body.py` — body() output with autoregressive generation
- `integrate_test_d512_bpe.py` — BPE tokenizer comparison

**Step 2: Write consolidated file**

Create `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/tests/integrate_d512_fastsimcot.py`:

```python
#!/usr/bin/env python3
"""Leak tests for d512 FastSimCoT checkpoint.

Run without --verify for leak-test output (prints shapes, logits, generated text).
Run with --verify for assertion-based checks.

Usage:
    pytest tinylab/tests/integrate_d512_fastsimcot.py  # leak-test mode
    pytest tinylab/tests/integrate_d512_fastsimcot.py --verify  # assertion mode
"""
import os
import sys

import pytest
import torch

os.environ.setdefault('OMP_NUM_THREADS', '16')

CHECKPOINT_PATTERN = 'best_fastsimcot__d512__6l512__lr0p0001__uni__1024__*.pt'


def _load_checkpoint():
    """Load the latest d512 FastSimCoT checkpoint."""
    import glob
    import os
    search_dir = os.path.join(os.path.dirname(__file__), '..', 'checkpoints')
    matches = sorted(glob.glob(os.path.join(search_dir, CHECKPOINT_PATTERN)),
                     key=os.path.getmtime, reverse=True)
    if not matches:
        pytest.skip(f'Checkpoint not found: {CHECKPOINT_PATTERN}')
    ckpt = torch.load(matches[0], map_location='cpu', weights_only=True)
    return ckpt, matches[0]


# ---------------------------------------------------------------------------
# Test 1: body output + top-5 predictions (from integrate_test_d512_quick.py)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('mode', ['body_top5', 'generate', 'gru_match', 'bpe'])
def test_d512_fastsimcot(mode, pytestconfig):
    """Run d512 FastSimCoT leak test in the specified mode.
    
    mode='body_top5':    body output shape + top-5 predictions
    mode='generate':     full autoregressive generation
    mode='gru_match':    manual GRU sequence matching inference
    mode='bpe':          BPE tokenizer comparison
    """
    verify = pytestconfig.getoption('verify')
    
    ckpt, ckpt_path = _load_checkpoint()
    cfg = ckpt['config']
    
    print(f'Checkpoint: {ckpt_path}')
    print(f'Trained vocab_size: {cfg["model"]["vocab_size"]}')
    print(f'Trained tokenizer: {cfg["data"]["tokenizer"]}')
    
    from tinylab.config import Config
    from tinylab.train import build_model
    from tinylab.data.tokenizer import UnicodeTokenizer
    from tinylab.train.snapshot import ids_to_text_unicode
    
    config = Config()
    object.__setattr__(config.data, 'sequence_length', 1024)
    object.__setattr__(config.data, 'data_source', 'local')
    object.__setattr__(config.data, 'data_file', 
        os.path.expanduser('~/openagent-workspace/public/littlelearner-chat/math.parquet'))
    object.__setattr__(config.model, 'd_model', 512)
    object.__setattr__(config.model, 'n_layers', 6)
    object.__setattr__(config.model, 'd_ff', 1024)
    object.__setattr__(config.model, 'vocab_size', 16384)
    
    model = build_model(config, 'fastsimcot', n_layers=6, d_mem=512,
                        sequence_loss=False, gru_sequence_loss=True)
    model.load_state_dict(ckpt, strict=False)
    model.eval()
    
    tokenizer = UnicodeTokenizer(vocab_size=16384)
    text = '<|atom:m2rlab:v0:turn:user|>What is 2 + 2?<|atom:m2rlab:v0:turn:assistant|>'
    prompt_ids = torch.tensor([tokenizer.encode(text)], dtype=torch.long)
    
    if mode == 'body_top5':
        _test_body_top5(model, tokenizer, prompt_ids, verify)
    elif mode == 'generate':
        _test_generate(model, tokenizer, prompt_ids, verify)
    elif mode == 'gru_match':
        _test_gru_match(model, tokenizer, prompt_ids, verify)
    elif mode == 'bpe':
        _test_bpe(model, tokenizer, prompt_ids, verify)
    
    if verify:
        # Common verify assertions
        pass  # assertions go here


def _test_body_top5(model, tokenizer, prompt_ids, verify):
    """Test body output and top-5 predictions."""
    with torch.no_grad():
        body_out = model.body(prompt_ids, None)
        print(f'body() output shape: {body_out.shape}')
        
        if body_out.ndim == 3:
            logits = model.tied_logits(body_out[:, -1, :])
        else:
            logits = model.tied_logits(body_out)
        print(f'tied_logits(last) shape: {logits.shape}')
        
        pred = logits.argmax(dim=-1)
        print(f'Top prediction at last pos: {pred}')
        
        probs = torch.softmax(logits.squeeze(0), dim=-1)
        top5_vals, top5_ids = torch.topk(probs, 5)
        print(f'Top-5 predictions at last position:')
        for i, (val, tid) in enumerate(zip(top5_vals, top5_ids)):
            print(f'  {i}: ID={tid} ({val:.4f})')
        
        if verify:
            assert body_out.ndim == 3, f'Expected 3D body output, got {body_out.ndim}D'
            assert body_out.shape[0] == 1, f'Expected batch=1, got {body_out.shape[0]}'
            assert not torch.isnan(body_out).any(), 'NaN in body output'
            assert not torch.isinf(body_out).any(), 'Inf in body output'
            assert logits.shape[-1] == 16384, f'Expected vocab=16384, got {logits.shape[-1]}'
            assert not torch.isnan(logits).any(), 'NaN in logits'


def _test_generate(model, tokenizer, prompt_ids, verify):
    """Test full autoregressive generation."""
    with torch.no_grad():
        generated = prompt_ids.clone()
        for step in range(64):
            h = model.body(generated, None)
            if h.ndim == 3:
                logits = model.tied_logits(h)[:, -1, :]
            else:
                logits = model.tied_logits(h)
            logits = logits / 0.7
            probs = torch.softmax(logits, dim=-1)
            last_logits = logits.squeeze(0)
            last_probs = torch.softmax(last_logits / 0.7, dim=-1)
            sorted_probs, sorted_indices = torch.sort(last_probs, descending=True)
            cum_probs = torch.cumsum(sorted_probs, dim=-1)
            cutoff_idx = torch.searchsorted(cum_probs, 0.95, right=True)
            top_p_indices = sorted_indices[:cutoff_idx + 1]
            top_p_probs = last_probs[top_p_indices]
            top_p_probs = top_p_probs / top_p_probs.sum()
            next_token = torch.multinomial(top_p_probs, 1).unsqueeze(0)
            generated = torch.cat([generated, next_token], dim=1)
        
        input_len = prompt_ids.shape[1]
        full_text = ids_to_text_unicode(generated[0])
        new_text = ids_to_text_unicode(generated[0, input_len:])
        
        print(f'\n=== FULL OUTPUT ===')
        print(full_text[:600])
        print(f'\n=== NEW TOKENS ONLY ===')
        print(new_text[:400])
        
        # Token distribution
        all_ids = generated[0].tolist()
        ascii_ids = [i for i in all_ids if i < 128]
        byte_ids = [i for i in all_ids if 128 <= i < 256]
        pua_ids = [i for i in all_ids if 256 <= i < 16384]
        print(f'\n=== TOKEN DISTRIBUTION ===')
        print(f'Total: {len(all_ids)}')
        print(f'ASCII (<128): {len(ascii_ids)} ({100*len(ascii_ids)/len(all_ids):.0f}%)')
        print(f'Non-ASCII byte (128-255): {len(byte_ids)} ({100*len(byte_ids)/len(all_ids):.0f}%)')
        print(f'Special (>=256): {len(pua_ids)} ({100*len(pua_ids)/len(all_ids):.0f}%)')
        
        if verify:
            # Collapse detection
            new_ids = generated[0, input_len:].tolist()
            if len(new_ids) >= 8:
                for i in range(len(new_ids) - 7):
                    window = new_ids[i:i+8]
                    if len(set(window)) == 1:
                        pytest.fail(f'Collapse detected: repeated token {window[0]} 8 times in a row')
            
            # Check no NaN in generation
            assert not torch.isnan(generated).any(), 'NaN in generated tokens'


def _test_gru_match(model, tokenizer, prompt_ids, verify):
    """Test manual GRU sequence matching inference."""
    with torch.no_grad():
        # Encode prompt
        doc = None
        x = model._emb[prompt_ids]  # [1, T, d]
        for block in model.blocks:
            x = block(x, None, doc)
        
        T = x.shape[1]
        print(f'Encoded shape: {x.shape}')
        
        # Initialize GRU memory
        m = torch.zeros(1, model.d_mem, dtype=x.dtype, device=x.device)
        
        # Process each encoder state through GRU
        for t in range(T):
            h_t = x[:, t, :]  # [1, d]
            concat = torch.cat([h_t, m], dim=-1)
            z = torch.sigmoid(model.gru.gru_wz(concat))
            r = torch.sigmoid(model.gru.gru_wr(concat))
            n = torch.tanh(model.gru.gru_wn(concat))
            r_exp = r.repeat_interleave(model.c.d_model // model.d_mem, dim=-1)
            x_gated = h_t * r_exp
            n_gated = torch.tanh(model.gru.gru_wn(torch.cat([x_gated, m], dim=-1)))
            m = (1 - z) * m + z * n_gated
            h_out = model.gru.gru_wo(m)
            combined = torch.cat([h_out, m], dim=-1)
            h_read = model.readout(combined)
            h_read = h_read + h_t
            h_norm = model.nf(h_read)
            logits_t = h_read @ model._emb.t()  # [1, vocab]
        
        print(f'Final GRU memory: {m.shape}')
        
        probs = torch.softmax(logits_t.squeeze(0), dim=-1)
        top5_vals, top5_ids = torch.topk(probs, 5)
        print(f'Top-5 predictions:')
        for i, (val, tid) in enumerate(zip(top5_vals, top5_ids)):
            print(f'  {i}: ID={tid} ({val:.4f})')
        
        if verify:
            assert not torch.isnan(m).any(), 'NaN in GRU memory'
            assert logits_t.shape[-1] == 16384


def _test_bpe(model, tokenizer, prompt_ids, verify):
    """Test BPE tokenizer comparison (requires transformers)."""
    try:
        from transformers import AutoTokenizer
    except ImportError:
        pytest.skip('transformers not installed')
    
    cfg = torch.load(open(__import__('glob').glob(
        os.path.join(os.path.dirname(__file__), '..', 'checkpoints', 
                     'best_fastsimcot__d512__6l512__lr0p0001__uni__1024__*.pt')[0]
    ), map_location='cpu', weights_only=True)['config']
    
    try:
        tok = AutoTokenizer.from_pretrained(cfg['data']['tokenizer'], trust_remote_code=True)
        print(f'Tokenizer loaded: {type(tok).__name__}, vocab_size: {tok.vocab_size}')
    except Exception as e:
        print(f'Failed to load tokenizer: {e}')
        pytest.skip(f'Cannot load BPE tokenizer: {e}')
    
    from tinylab.infer import generate
    from tinylab.train.snapshot import ids_to_text_amx
    
    text = '<|atom:m2rlab:v0:turn:user|>What is 2 + 2?<|atom:m2rlab:v0:turn:assistant|>'
    enc = tok.encode(text)
    prompt_ids_bpe = torch.tensor([enc], dtype=torch.long)
    print(f'Prompt tokens: {len(enc)}')
    
    with torch.no_grad():
        generated, tok_s = generate(model, prompt_ids_bpe, tok, 'bpe',
                                     max_new_tokens=64, temperature=0.7, top_p=0.95)
    
    input_len = prompt_ids_bpe.shape[1]
    full_text = ids_to_text_amx(generated[0], tok)
    new_text = ids_to_text_amx(generated[0, input_len:], tok)
    
    print(f'\n=== FULL OUTPUT ===')
    print(full_text[:600])
    print(f'\n=== NEW TOKENS ONLY ===')
    print(new_text[:400])
    print(f'\n=== SPEED ===')
    print(f'{tok_s:.1f} tok/s')
    
    if verify:
        assert generated.shape[1] > input_len, 'No tokens generated'
```

**Step 3: Delete old files**

Run: `rm tinylab/tests/integrate_test_d512_bpe.py tinylab/tests/integrate_test_d512_correct.py tinylab/tests/integrate_test_d512_gru_match.py tinylab/tests/integrate_test_d512_patched_body.py tinylab/tests/integrate_test_d512_quick.py`

**Step 4: Verify**

Run: `cd /Users/couchetard/openagent-workspace/private/tinylab && PYTHONPATH=.. uv run python -m pytest tinylab/tests/integrate_d512_fastsimcot.py -v --tb=short 2>&1 | head -30`

Expected: tests skip (no checkpoint) or pass with leak-test output.

**Constraints:**
- Preserve all 4 test modes (body_top5, generate, gru_match, bpe)
- Use relative path for checkpoint directory
- Replace hardcoded `~/.cache/huggingface/...` path with `~/openagent-workspace/...`
- Keep all print output identical to original tests

---

### Task 1.3: Consolidate v1 tests

**Objective:** Merge 5 v1 files into one consolidated test.

**Files:**
- Create: `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/tests/integrate_v1.py`
- Delete: `integrate_test_v1_byte.py`, `integrate_test_v1_debug.py`, `integrate_test_v1_final.py`, `integrate_test_v1_inference.py`, `integrate_test_v1_inference2.py`

**Step 1: Read all 5 v1 source files**

**Step 2: Write consolidated file**

Create `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/tests/integrate_v1.py`:

```python
#!/usr/bin/env python3
"""Leak tests for v1 model checkpoint.

Run without --verify for leak-test output.
Run with --verify for assertion-based checks.
"""
import os

import pytest
import torch

CHECKPOINT_PATTERN = 'best_v1__d256__6l512__lr0p0001__uni__1024__*.pt'


def _load_checkpoint():
    import glob
    search_dir = os.path.join(os.path.dirname(__file__), '..', 'checkpoints')
    matches = sorted(glob.glob(os.path.join(search_dir, CHECKPOINT_PATTERN)),
                     key=os.path.getmtime, reverse=True)
    if not matches:
        pytest.skip(f'Checkpoint not found: {CHECKPOINT_PATTERN}')
    return torch.load(matches[0], map_location='cpu', weights_only=True), matches[0]


@pytest.mark.parametrize('mode', ['debug', 'predictions', 'generate', 'temp_compare'])
def test_v1(mode, pytestconfig):
    """Run v1 leak test in the specified mode.
    
    mode='debug':         checkpoint structure inspection, embedding stats, entropy
    mode='predictions':   top-20 predictions with byte/PUA breakdown
    mode='generate':      generation with temperature=0.7
    mode='temp_compare':  greedy vs high-temp comparison
    """
    verify = pytestconfig.getoption('verify')
    
    ckpt, ckpt_path = _load_checkpoint()
    print(f'Checkpoint: {ckpt_path}')
    
    from tinylab.data.tokenizer import UnicodeTokenizer
    from tinylab.infer import build_prompt, generate, decode_generation, _pad_sequence, _get_swa_window
    from tinylab.train import build_model
    from tinylab.config import Config
    
    tokenizer = UnicodeTokenizer()
    config = Config()
    object.__setattr__(config.model, 'd_model', 256)
    object.__setattr__(config.model, 'n_layers', 6)
    object.__setattr__(config.model, 'vocab_size', 16384)
    model = build_model(config, 'v1')
    
    state_dict = ckpt.get('model_state', ckpt.get('state_dict', ckpt))
    model.load_state_dict(state_dict, strict=False)
    model.eval()
    
    prompt = 'What is 15 + 27?'
    prompt_ids = build_prompt(prompt, 'unicode', tokenizer)
    swa_window = _get_swa_window(model)
    padded = _pad_sequence(prompt_ids, swa_window)
    
    if mode == 'debug':
        _test_debug(model, ckpt, padded, prompt_ids, verify)
    elif mode == 'predictions':
        _test_predictions(model, padded, prompt_ids, verify)
    elif mode == 'generate':
        _test_generate(model, prompt_ids, tokenizer, verify)
    elif mode == 'temp_compare':
        _test_temp_compare(model, prompt_ids, tokenizer, verify)
    
    if verify:
        pass  # assertions go here


def _test_debug(model, ckpt, padded, prompt_ids, verify):
    """Debug: checkpoint structure, embedding stats, entropy."""
    print('Checkpoint keys:', list(ckpt.keys()))
    for key in ['model_state', 'state_dict', 'model']:
        if key in ckpt:
            print(f"Found '{key}' with {len(ckpt[key])} keys")
            break
    
    print(f'Embedding shape: {model.emb.shape}')
    print(f'Embedding min: {model.emb.min().item():.4f}, max: {model.emb.max().item():.4f}')
    print(f'Embedding std: {model.emb.std().item():.4f}')
    print(f'Random init std would be: {16384**-0.5:.4f}')
    
    print(f'Prompt length: {prompt_ids.shape[1]}, padded: {padded.shape[1]}')
    
    with torch.no_grad():
        h = model.body(padded, None)
        print(f'Body output shape: {h.shape}')
        print(f'Body output min: {h.min().item():.4f}, max: {h.max().item():.4f}')
        print(f'Body output std: {h.std().item():.4f}')
        
        logits = model.tied_logits(h)
        probs = torch.softmax(logits[0, -1, :], dim=-1)
        top_probs, top_ids = torch.topk(probs, 10)
        print('\nTop 10 predictions:')
        for p, i in zip(top_probs, top_ids):
            print(f'  ID {i.item():5d} (prob={p.item():.6f})')
        
        entropy = -torch.sum(probs * torch.log(probs + 1e-10))
        max_entropy = torch.log2(torch.tensor(16384)).item()
        print(f'\nEntropy: {entropy.item():.4f} bits (max: {max_entropy:.4f})')
        print(f'Probability mass on byte tokens (0-255): {probs[:256].sum().item():.4f}')
        
        if verify:
            assert h.ndim == 3
            assert not torch.isnan(h).any()
            assert not torch.isinf(h).any()


def _test_predictions(model, padded, prompt_ids, verify):
    """Top-20 predictions with byte/PUA breakdown."""
    with torch.no_grad():
        h = model.body(padded, None)
        logits = model.tied_logits(h)
        orig_last = prompt_ids.shape[1] - 1
        probs = torch.softmax(logits[0, orig_last, :] / 0.5, dim=-1)
        top_probs, top_ids = torch.topk(probs, 20)
        
        print('\nTop 20 predictions (at last prompt position):')
        byte_count = 0
        for p, i in zip(top_probs, top_ids):
            tid = i.item()
            if tid < 256:
                byte_count += 1
                try:
                    char = bytes([tid]).decode('utf-8')
                    display = repr(char)
                except Exception:
                    display = f'[{tid}]'
            else:
                display = f'[{tid}]'
            print(f'  ID {tid:5d} (prob={p.item():.4f}) -> {display}')
        
        print(f'\nByte tokens (< 256) in top-20: {byte_count}/20')
        print(f'\nLogit stats: min={logits[0, orig_last, :].min().item():.4f}, '
              f'max={logits[0, orig_last, :].max().item():.4f}, '
              f'mean={logits[0, orig_last, :].mean().item():.4f}, '
              f'std={logits[0, orig_last, :].std().item():.4f}')
        
        if verify:
            assert byte_count > 0, 'No byte tokens in top-20 predictions'


def _test_generate(model, prompt_ids, tokenizer, verify):
    """Generation with temperature=0.7."""
    generated, tok_s = generate(model, prompt_ids, tokenizer, 'unicode',
        max_new_tokens=64, temperature=0.7, top_p=0.95)
    text = decode_generation(generated, tokenizer, 'unicode', prompt_ids.shape[1])
    print(f'Generated text:\n{text}')
    print(f'Speed: {tok_s:.1f} tok/s')
    
    if verify:
        assert generated.shape[1] > prompt_ids.shape[1]
        assert tok_s > 0


def _test_temp_compare(model, prompt_ids, tokenizer, verify):
    """Greedy vs high-temp comparison."""
    for temp in [0.0, 1.0]:
        generated, tok_s = generate(model, prompt_ids, tokenizer, 'unicode',
            max_new_tokens=64, temperature=temp, top_p=1.0)
        text = decode_generation(generated, tokenizer, 'unicode', prompt_ids.shape[1])
        print(f'\n=== Temperature {temp} ===')
        print(f'Text: {text[:300]}')
        print(f'Speed: {tok_s:.1f} tok/s')
        
        if verify:
            assert generated.shape[1] > prompt_ids.shape[1]
```

**Step 3: Delete old files**

Run: `rm tinylab/tests/integrate_test_v1_byte.py tinylab/tests/integrate_test_v1_debug.py tinylab/tests/integrate_test_v1_final.py tinylab/tests/integrate_test_v1_inference.py tinylab/tests/integrate_test_v1_inference2.py`

**Step 4: Verify**

Run: `cd /Users/couchetard/openagent-workspace/private/tinylab && PYTHONPATH=.. uv run python -m pytest tinylab/tests/integrate_v1.py -v --tb=short 2>&1 | head -30`

Expected: tests skip (no checkpoint) or pass.

---

### Task 1.4: Consolidate hybrid tests

**Objective:** Merge 2 hybrid files (`integrate_test_hybrid_v41_inference.py` and `integrate_test_v41_inference_latest.py`) into one.

**Files:**
- Create: `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/tests/integrate_hybrid.py`
- Delete: `integrate_test_hybrid_v41_inference.py`, `integrate_test_v41_inference_latest.py`

**Step 1: Read both hybrid source files**

**Step 2: Write consolidated file**

Create `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/tests/integrate_hybrid.py`:

```python
#!/usr/bin/env python3
"""Leak tests for hybrid (V41) model checkpoint.

Run without --verify for leak-test output.
Run with --verify for assertion-based checks.
"""
import os

import pytest
import torch

CHECKPOINT_PATTERN = 'best_hybrid__d256__6l256__lr0p0001__uni__1024__*.pt'


def _load_checkpoint():
    import glob
    search_dir = os.path.join(os.path.dirname(__file__), '..', 'checkpoints')
    matches = sorted(glob.glob(os.path.join(search_dir, CHECKPOINT_PATTERN)),
                     key=os.path.getmtime, reverse=True)
    if not matches:
        pytest.skip(f'Checkpoint not found: {CHECKPOINT_PATTERN}')
    return torch.load(matches[0], map_location='cpu', weights_only=True), matches[0]


@pytest.mark.parametrize('mode', ['body_test', 'generation', 'banned_tokens'])
def test_hybrid(mode, pytestconfig):
    """Run hybrid V41 leak test in the specified mode.
    
    mode='body_test':      body output shape verification
    mode='generation':     multi-prompt generation
    mode='banned_tokens':  PUA-safe generation with banned tokens
    """
    verify = pytestconfig.getoption('verify')
    
    ckpt, ckpt_path = _load_checkpoint()
    print(f'Loading checkpoint from {ckpt_path}...')
    
    from tinylab.config import Config
    from tinylab.train import build_model
    from tinylab.infer import generate, build_prompt, decode_generation
    from tinylab.data.dataset import TokenizedDataset
    
    config = Config()
    object.__setattr__(config.data, 'sequence_length', 1024)
    object.__setattr__(config.data, 'data_source', 'local')
    object.__setattr__(config.data, 'data_file',
        os.path.expanduser('~/openagent-workspace/public/littlelearner-chat/math.parquet'))
    object.__setattr__(config.model, 'd_model', 256)
    object.__setattr__(config.model, 'n_layers', 6)
    object.__setattr__(config.model, 'd_ff', 512)
    
    model = build_model(config, 'hybrid', n_gru=2, n_lin=2, n_swa=2, d_mem=64)
    model.load_state_dict(ckpt['model_state'], strict=False)
    model.eval()
    model.to('cpu')
    print(f'Model loaded. Type: {type(model).__name__}')
    
    tokenizer, tokenizer_type = None, 'unicode'
    
    if mode == 'body_test':
        _test_body(model, verify)
    elif mode == 'generation':
        _test_generation(model, tokenizer, tokenizer_type, verify)
    elif mode == 'banned_tokens':
        _test_banned(model, tokenizer, tokenizer_type, verify)
    
    if verify:
        pass  # assertions go here


def _test_body(model, verify):
    """Body output shape test."""
    test_out = model.body(torch.zeros((1, 16), dtype=torch.long), None)
    print(f'Body output test: {test_out.shape}')
    
    if verify:
        assert test_out.ndim == 3
        assert test_out.shape[0] == 1


def _test_generation(model, tokenizer, tokenizer_type, verify):
    """Multi-prompt generation."""
    prompts = [
        'What is 2 + 2?',
        'The square root of 144 is',
        'If a train travels 60 miles in 1 hour, it travels',
    ]
    
    for prompt in prompts:
        print(f'\n{"="*60}')
        print(f'Prompt: {prompt}')
        print(f'{"="*60}')
        
        prompt_ids = build_prompt(prompt, tokenizer_type, tokenizer)
        
        with torch.no_grad():
            generated, tok_s = generate(
                model, prompt_ids, tokenizer, tokenizer_type,
                max_new_tokens=64, temperature=0.7, top_p=0.95,
            )
        
        input_len = prompt_ids.shape[1]
        text = decode_generation(generated, tokenizer, tokenizer_type, input_len)
        print(f'Generated: {text[:300]}')
        print(f'[{generated.shape[1] - input_len} tokens in {tok_s:.1f} tok/s]')
        
        if verify:
            assert generated.shape[1] > input_len
            assert tok_s > 0


def _test_banned(model, tokenizer, tokenizer_type, verify):
    """PUA-safe generation with banned tokens."""
    prompt = 'What is 2 + 2?'
    prompt_ids = build_prompt(prompt, tokenizer_type, tokenizer)
    
    pua_bytes = {128, 129, 130, 131, 132, 133, 134, 135, 136, 137,
                 138, 139, 140, 141, 142, 176, 243}
    banned_non_pua = sorted(set(range(128, 256)) - pua_bytes)
    banned_high = list(range(256, 16384))
    banned_tokens = tuple(banned_non_pua + banned_high)
    
    print(f'\n{"="*60}')
    print('Test with banned tokens (PUA-safe)...')
    print(f'{"="*60}')
    
    with torch.no_grad():
        generated, tok_s = generate(
            model, prompt_ids, tokenizer, tokenizer_type,
            max_new_tokens=64, temperature=0.7, top_p=0.95,
            banned_tokens=banned_tokens,
        )
    
    input_len = prompt_ids.shape[1]
    text = decode_generation(generated, tokenizer, tokenizer_type, input_len)
    print(f'Prompt: {prompt}')
    print(f'Generated: {text[:300]}')
    print(f'[{generated.shape[1] - input_len} tokens in {tok_s:.1f} tok/s]')
    
    # Collapse detection
    collapse_indicator = '>' in text[:input_len + 20] or text.count('>') > 5
    if collapse_indicator:
        print('\nWARNING: Possible collapse detected (repeated ">" characters)')
    else:
        print('\nOK: No obvious collapse detected')
    
    if verify:
        assert generated.shape[1] > input_len
        assert not collapse_indicator, 'Possible collapse detected'
```

**Step 3: Delete old files**

Run: `rm tinylab/tests/integrate_test_hybrid_v41_inference.py tinylab/tests/integrate_test_v41_inference_latest.py`

**Step 4: Verify**

Run: `cd /Users/couchetard/openagent-workspace/private/tinylab && PYTHONPATH=.. uv run python -m pytest tinylab/tests/integrate_hybrid.py -v --tb=short 2>&1 | head -30`

---

### Task 1.5: Consolidate simcot + v43 tests

**Objective:** Merge simcot coherent tests and v43 inference tests.

**Files:**
- Create: `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/tests/integrate_simcot_v43.py`
- Delete: `integrate_test_fastsimcot_coherent.py`, `integrate_test_simcot_coherent.py`, `integrate_test_v43_3d_body.py`, `integrate_test_v43_inference.py`

**Step 1: Read all 4 source files**

**Step 2: Write consolidated file**

Create `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/tests/integrate_simcot_v43.py`:

```python
#!/usr/bin/env python3
"""Leak tests for simcot and v43 model checkpoints.

Run without --verify for leak-test output.
Run with --verify for assertion-based checks.
"""
import os

import pytest
import torch


@pytest.mark.parametrize('checkpoint_type', ['simcot', 'fastsimcot_d256', 'v43'])
def test_simcot_v43(checkpoint_type, pytestconfig):
    """Run simcot/v43 leak test.
    
    checkpoint_type='simcot':           simcot checkpoint
    checkpoint_type='fastsimcot_d256':  fastsimcot d256 checkpoint
    checkpoint_type='v43':              v43 checkpoint
    """
    verify = pytestconfig.getoption('verify')
    
    patterns = {
        'simcot': 'best_simcot__d256__6l256__lr3e-05__uni__4096__*.pt',
        'fastsimcot_d256': 'best_fastsimcot__d256__6l256__lr0p0001__uni__1024__*.pt',
        'v43': 'best_fastsimcot__d512__6l512__lr0p0001__uni__1024__*.pt',
    }
    
    pattern = patterns[checkpoint_type]
    import glob
    search_dir = os.path.join(os.path.dirname(__file__), '..', 'checkpoints')
    matches = sorted(glob.glob(os.path.join(search_dir, pattern)),
                     key=os.path.getmtime, reverse=True)
    if not matches:
        pytest.skip(f'Checkpoint not found: {pattern}')
    
    ckpt = torch.load(matches[0], map_location='cpu', weights_only=True)
    print(f'Checkpoint: {matches[0]}')
    
    from tinylab.config import Config
    from tinylab.data.tokenizer import UnicodeTokenizer
    from tinylab.infer import build_prompt, generate, decode_generation, load_tokenizer
    from tinylab.train import build_model
    from tinylab.train.snapshot import ids_to_text_unicode
    
    if checkpoint_type == 'simcot':
        config = Config(**ckpt['config'])
        model = build_model(config, 'simcot')
        model.load_state_dict(ckpt['model_state'], strict=False)
        model.eval()
        tokenizer = UnicodeTokenizer()
        prompt = 'What is 2 + 2?'
        prompt_ids = build_prompt(prompt, 'unicode', tokenizer)
        
        with torch.no_grad():
            generated, tok_s = generate(
                model, prompt_ids, tokenizer, 'unicode',
                max_new_tokens=64, temperature=0.0,
            )
        
        input_len = prompt_ids.shape[1]
        text = decode_generation(generated, tokenizer, 'unicode', input_len)
        print(f'\n[GENERATED]: {text}')
        print(f'[tok/s]: {tok_s:.1f}')
        
        if verify:
            assert generated.shape[1] > input_len
    
    elif checkpoint_type == 'fastsimcot_d256':
        config = Config(**ckpt['config'])
        model = build_model(config, 'fastsimcot')
        model.load_state_dict(ckpt['model_state'], strict=False)
        model.eval()
        tokenizer = UnicodeTokenizer()
        prompt = 'What is 2 + 2?'
        prompt_ids = build_prompt(prompt, 'unicode', tokenizer)
        
        with torch.no_grad():
            generated, tok_s = generate(
                model, prompt_ids, tokenizer, 'unicode',
                max_new_tokens=64, temperature=0.0,
            )
        
        input_len = prompt_ids.shape[1]
        text = decode_generation(generated, tokenizer, 'unicode', input_len)
        print(f'\n[GENERATED]: {text}')
        print(f'[tok/s]: {tok_s:.1f}')
        
        if verify:
            assert generated.shape[1] > input_len
    
    elif checkpoint_type == 'v43':
        config = Config()
        object.__setattr__(config.data, 'sequence_length', 1024)
        object.__setattr__(config.data, 'data_source', 'local')
        object.__setattr__(config.data, 'data_file',
            os.path.expanduser('~/openagent-workspace/public/littlelearner-chat/math.parquet'))
        object.__setattr__(config.model, 'd_model', 512)
        object.__setattr__(config.model, 'n_layers', 6)
        object.__setattr__(config.model, 'd_ff', 1024)
        object.__setattr__(config.model, 'vocab_size', 16384)
        
        model = build_model(config, 'fastsimcot', n_layers=6, d_mem=512,
                            sequence_loss=False, gru_sequence_loss=False)
        model.load_state_dict(ckpt, strict=False)
        model.eval()
        
        tokenizer, tokenizer_type = load_tokenizer('unicode')
        text_prompt = 'What is 2 + 2?'
        prompt_ids = build_prompt(text_prompt, tokenizer_type, tokenizer)
        print(f'Prompt IDs shape: {prompt_ids.shape}')
        
        with torch.no_grad():
            body_out = model.body(prompt_ids, None)
            print(f'Body output shape: {body_out.shape}')
            
            generated, tok_s = generate(
                model, prompt_ids, tokenizer, tokenizer_type,
                max_new_tokens=32, temperature=0.7, top_p=0.95,
            )
        
        input_len = prompt_ids.shape[1]
        gen_text = decode_generation(generated, tokenizer, tokenizer_type, input_len)
        print(f'Generated text: {repr(gen_text[:200])}')
        print(f'Speed: {tok_s:.1f} tok/s')
        
        if verify:
            assert body_out.ndim == 3
            assert not torch.isnan(body_out).any()
            assert generated.shape[1] > input_len
```

**Step 3: Delete old files**

Run: `rm tinylab/tests/integrate_test_fastsimcot_coherent.py tinylab/tests/integrate_test_simcot_coherent.py tinylab/tests/integrate_test_v43_3d_body.py tinylab/tests/integrate_test_v43_inference.py`

**Step 4: Verify**

Run: `cd /Users/couchetard/openagent-workspace/private/tinylab && PYTHONPATH=.. uv run python -m pytest tinylab/tests/integrate_simcot_v43.py -v --tb=short 2>&1 | head -30`

---

### Task 1.6: Run full test suite

**Objective:** Verify all tests still pass after consolidation.

**Step 1: Run unit tests**

Run: `cd /Users/couchetard/openagent-workspace/private/tinylab && make test-all-parallel 2>&1 | tail -5`

Expected: `1094 passed` (same count as before).

**Step 2: Run integration tests (without checkpoints)**

Run: `cd /Users/couchetard/openagent-workspace/private/tinylab && make integrate-all-parallel 2>&1 | tail -10`

Expected: all tests skip (no checkpoints) with exit 0.

**Step 3: Verify no stale files remain**

Run: `ls tinylab/tests/integrate_test_*.py 2>&1`

Expected: `No such file or directory` (all old files deleted).

**Step 4: Verify new files exist**

Run: `ls tinylab/tests/integrate_*.py`

Expected: 4 new files:
- `integrate_d512_fastsimcot.py`
- `integrate_v1.py`
- `integrate_hybrid.py`
- `integrate_simcot_v43.py`

**Constraints:**
- Do NOT modify any non-test files
- Do NOT commit yet
- Verify exact test count matches before committing

---

## Phase N: Refactor Review

Dispatch a refactor review subagent. Re-read every modified file, check for:
- DRY violations (shared code extracted to conftest)
- Consistent naming conventions
- No leftover debug prints
- Proper error handling in checkpoint loading
- Write `.hermes/plans/2025-01-15_1200-integration-test-consolidation_refactor_plan.md`

---

## Phase N+1: Refactor Implementation

Apply residual nits from review. Re-verify. Write `_refactor_handoff.md`.

---

## Handoff

Write `_handoff.md`. Mark **Status: COMPLETE**. Parent verifies pytest then commits.
