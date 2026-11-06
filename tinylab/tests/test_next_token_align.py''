"""The trainer scores the next token. It does not score the token it can see."""

from __future__ import annotations

import torch

from tinylab.model.core import Model, ModelConfig
from tinylab.training.next_token import align_next_token


def test_position_scores_the_next_token():
    labels = torch.tensor([[10, 20, 30, 40]])
    idx, tgt, loss_mask = align_next_token(labels, labels, None)

    assert idx.shape == labels.shape
    assert torch.equal(tgt[0, :-1], labels[0, 1:])
    assert loss_mask[0, -1].item() == 0
    assert torch.all(loss_mask[0, :-1] == 1)


def test_answer_mask_follows_the_predicted_token():
    labels = torch.tensor([[1, 2, 3, 4]])
    # Positions 2 and 3 are the graded tokens.
    graded = torch.tensor([[0, 0, 1, 1]])
    _, _, loss_mask = align_next_token(labels, labels, graded)

    # Position i is graded when it predicts a graded token.
    assert torch.equal(loss_mask, torch.tensor([[0, 1, 1, 0]]))


def test_model_loss_matches_shifted_cross_entropy():
    cfg = ModelConfig(
        d_model=32,
        n_layers=1,
        layer_types=("lin",),
        q_heads=2,
        d_head=16,
        kv_heads=1,
        window=32,
        d_state=8,
        d_ff=64,
        act="relu2",
        vocab_size=64,
        readout="tied",
        logit_bias="none",
        rms_eps=1e-6,
        rope_base=10000.0,
    )
    model = Model(cfg)
    ids = torch.randint(1, 64, (1, 32))
    idx, tgt, loss_mask = align_next_token(ids, ids, None)
    got = model.loss(idx, tgt, None, loss_mask=loss_mask)

    hidden = model.body(ids, None)
    logits = model.tied_logits(hidden)[:, :-1, :]
    expect = torch.nn.functional.cross_entropy(
        logits.reshape(-1, logits.size(-1)),
        ids[:, 1:].reshape(-1),
    )
    assert torch.allclose(got, expect)


def test_last_position_model_does_not_see_its_target():
    ids = torch.tensor([[7, 8, 9, 11]])
    idx, tgt, loss_mask = align_next_token(
        ids,
        ids,
        None,
        last_position_only=True,
    )

    assert idx.shape == ids.shape
    assert 11 not in idx[0].tolist()
    assert tgt[0, -1].item() == 11
    assert loss_mask[0, -1].item() == 1


def test_evaluate_scores_the_next_token():
    from types import SimpleNamespace

    from tinylab.train import evaluate

    cfg = ModelConfig(
        d_model=32,
        n_layers=1,
        layer_types=("lin",),
        q_heads=2,
        d_head=16,
        kv_heads=1,
        window=32,
        d_state=8,
        d_ff=64,
        act="relu2",
        vocab_size=64,
        readout="tied",
        logit_bias="none",
        rms_eps=1e-6,
        rope_base=10000.0,
    )
    model = Model(cfg)
    ids = torch.randint(1, 64, (32,))
    train_cfg = SimpleNamespace(data=SimpleNamespace(sequence_length=32))
    got = evaluate(
        model,
        [ids],
        train_cfg,
        val_tokens=32,
        device=torch.device("cpu"),
    )

    hidden = model.body(ids[None, :], None)
    logits = model.tied_logits(hidden)[:, :-1, :]
    expect = torch.nn.functional.cross_entropy(
        logits.reshape(-1, logits.size(-1)),
        ids[None, 1:].reshape(-1),
    )
    same = torch.nn.functional.cross_entropy(
        model.tied_logits(hidden).reshape(-1, logits.size(-1)),
        ids.reshape(-1),
    )
    assert abs(got - expect.item()) < 1e-4
    assert abs(got - same.item()) > 1e-3
