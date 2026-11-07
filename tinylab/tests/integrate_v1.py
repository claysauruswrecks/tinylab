#!/usr/bin/env python3
"""Leak tests for v1 model checkpoint.

Run without --verify for leak-test output.
Run with --verify for assertion-based checks.
"""
import os

import pytest
import torch


def _load_checkpoint():
    """Load the latest v1 checkpoint."""
    from tinylab.tests.conftest import find_checkpoint
    path = find_checkpoint('best_v1__d256__6l256__lr0p0001__uni__1024__*.pt')
    if path is None:
        pytest.skip('Checkpoint not found: best_v1__d256__6l256__lr0p0001__uni__1024__*.pt')
    return torch.load(path, map_location='cpu', weights_only=True), path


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
