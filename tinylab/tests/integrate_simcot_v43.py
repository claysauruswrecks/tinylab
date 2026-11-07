#!/usr/bin/env python3
"""Leak tests for simcot and v43 model checkpoints.

Run without --verify for leak-test output.
Run with --verify for assertion-based checks.
"""
import os

import pytest
import torch


def _load_checkpoint(pattern):
    """Load the latest checkpoint matching *pattern*."""
    from tinylab.tests.conftest import find_checkpoint
    path = find_checkpoint(pattern)
    if path is None:
        pytest.skip(f'Checkpoint not found: {pattern}')
    return torch.load(path, map_location='cpu', weights_only=True), path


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
    ckpt, ckpt_path = _load_checkpoint(pattern)
    print(f'Checkpoint: {ckpt_path}')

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
