#!/usr/bin/env python3
"""Leak tests for hybrid (V41) model checkpoint.

Run without --verify for leak-test output.
Run with --verify for assertion-based checks.
"""
import os

import pytest
import torch


def _load_checkpoint():
    """Load the latest hybrid checkpoint."""
    from tinylab.tests.conftest import find_checkpoint
    path = find_checkpoint('best_hybrid__d256__6l256__lr0p0001__uni__1024__*.pt')
    if path is None:
        pytest.skip('Checkpoint not found: best_hybrid__d256__6l256__lr0p0001__uni__1024__*.pt')
    return torch.load(path, map_location='cpu', weights_only=True), path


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
