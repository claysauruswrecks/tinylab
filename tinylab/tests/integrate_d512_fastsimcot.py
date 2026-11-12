#!/usr/bin/env python3
"""Leak tests for d512 FastSimCoT checkpoint.

Run without --verify for leak-test output (prints shapes, logits, generated text).
Run with --verify for assertion-based checks.

Usage:
    pytest tinylab/tests/integrate_d512_fastsimcot.py  # leak-test mode
    pytest tinylab/tests/integrate_d512_fastsimcot.py --verify  # assertion mode
"""
import os

import pytest
import torch

os.environ.setdefault('OMP_NUM_THREADS', '16')


def _load_checkpoint():
    """Load the latest d512 FastSimCoT checkpoint."""
    from tinylab.tests.conftest import find_checkpoint
    path = find_checkpoint('best_fastsimcot__d512__6l512__lr0p0001__uni__1024__*.pt')
    if path is None:
        pytest.skip('Checkpoint not found: best_fastsimcot__d512__6l512__lr0p0001__uni__1024__*.pt')
    return torch.load(path, map_location='cpu', weights_only=True), path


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
    text = '<|atom:tinylab:v0:turn:user|>What is 2 + 2?<|atom:tinylab:v0:turn:assistant|>'
    prompt_ids = torch.tensor([tokenizer.encode(text)], dtype=torch.long)

    if mode == 'body_top5':
        _test_body_top5(model, prompt_ids, verify)
    elif mode == 'generate':
        _test_generate(model, tokenizer, prompt_ids, verify)
    elif mode == 'gru_match':
        _test_gru_match(model, tokenizer, prompt_ids, verify)
    elif mode == 'bpe':
        _test_bpe(model, tokenizer, prompt_ids, verify)

    if verify:
        pass  # assertions run inside each sub-function


def _test_body_top5(model, prompt_ids, verify):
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

    # Re-load checkpoint to get tokenizer name from config
    ckpt, _ = _load_checkpoint()
    cfg = ckpt['config']

    try:
        tok = AutoTokenizer.from_pretrained(cfg['data']['tokenizer'], trust_remote_code=True)
        print(f'Tokenizer loaded: {type(tok).__name__}, vocab_size: {tok.vocab_size}')
    except Exception as e:
        print(f'Failed to load tokenizer: {e}')
        pytest.skip(f'Cannot load BPE tokenizer: {e}')

    from tinylab.infer import generate
    from tinylab.train.snapshot import ids_to_text_amx

    text = '<|atom:tinylab:v0:turn:user|>What is 2 + 2?<|atom:tinylab:v0:turn:assistant|>'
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
