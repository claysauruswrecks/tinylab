"""Evaluation and ICL probing for M2R training.

Contains ``evaluate()`` for validation loss, and ICL probe functions
for reverse-string and sum-mod-256 tasks.
"""

from __future__ import annotations

import random
import warnings

import torch
import torch.nn.functional as F

from ..config import Config
from ..data.dataset import TokenizedDataset
from ..training.next_token import align_next_token, scores_last_position
from .icl_structs import IclProbeResult, IclSumResult


# ---------------------------------------------------------------------------
# Evaluation
# ---------------------------------------------------------------------------


@torch.no_grad()
def evaluate(
    model: torch.nn.Module,
    dataset: TokenizedDataset,
    config: Config,
    val_tokens: int,
    device: torch.device,
) -> float:
    """Run validation. The score is next-token loss."""
    model.eval()
    total_loss = 0.0
    count = 0
    seq_len = config.data.sequence_length
    mask = None  # SWA mask is computed inside the model

    it = iter(dataset)
    while count * seq_len < val_tokens:
        try:
            seq = next(it)
        except StopIteration:
            break
        seq = seq.to(device)
        ids = seq[None, :seq_len]
        idx, tgt, graded = align_next_token(
            ids,
            ids,
            None,
            last_position_only=scores_last_position(model),
        )

        loss = model.loss(idx, tgt, mask, loss_mask=graded)
        total_loss += loss.item() * idx.shape[1]
        count += idx.shape[1]

    model.train()
    return total_loss / max(count, 1)


# ---------------------------------------------------------------------------
# ICL probes
# ---------------------------------------------------------------------------


@torch.no_grad()
def icl_probe_reverse_string(
    model: torch.nn.Module,
    seq_len: int,
    device: torch.device,
    n_trials: int = 50,
) -> IclProbeResult:
    """Measure in-context learning (ICL) via reverse-string task.

    For each trial the model sees a few examples of (x, reverse(x))
    then must reverse a new string.  Success = perfect character-by-character match.

    Returns ``IclProbeResult`` with ``icl_accuracy``, ``icl_reverse_loss``, and ``icl_trials``.
    """
    # Skip ICL probes for 2D-body models (coconut, rlt, lotus, codi, simcot)
    # These models return [B, d_model] from body(), not [B, T, d_model]
    # Detect by running a quick test forward pass
    test_input = torch.randint(0, 100, (1, 16), device=device)
    test_output = model.body(test_input, None)
    if test_output.ndim == 2:
        warnings.warn("ICL probes: SKIPPED (2D-body model)")
        return IclProbeResult(icl_accuracy=0.0, icl_reverse_loss=0.0, icl_trials=0)

    # Build ASCII printable alphabet for probing
    alphabet = list(range(32, 127))  # ' ' through '~'

    correct = 0
    total_reverse_loss = 0.0
    trials = 0

    model.eval()
    for _ in range(n_trials):
        length = random.randint(4, seq_len // 4)  # keep short for reliable signal
        # Generate a random string
        target_chars = [random.choice(alphabet) for _ in range(length)]
        target = torch.tensor(
            [c + 11 for c in target_chars],  # unicode tokenizer offset (alphabet is ints)
            dtype=torch.long,
            device=device,
        ).unsqueeze(0)  # [1, length]

        # Build prefix: 2 random examples + the target
        prefix_parts: list[torch.Tensor] = []
        for _ in range(2):
            src_len = random.randint(3, min(10, length))
            src_chars = [random.choice(alphabet) for __ in range(src_len)]
            src = torch.tensor(
                [c + 11 for c in src_chars],
                dtype=torch.long,
                device=device,
            ).unsqueeze(0)
            tgt = torch.tensor(
                [c + 11 for c in reversed(src_chars)],
                dtype=torch.long,
                device=device,
            ).unsqueeze(0)
            # Concat example: source + target tokens
            example = torch.cat([src, tgt], dim=1)
            prefix_parts.append(example)

        # Final: source only, model must predict reverse
        source = target
        example = source
        full_input = torch.cat(prefix_parts + [example], dim=1)

        # Pad to a length that satisfies ALL layer constraints:
        # 1. Linear attention: T % C == 0 where C = min(64, max(1, T//2))
        # 2. SWA layers: T % window == 0 (if any SWA/banded_swa layers exist)
        # We find the smallest T >= current that satisfies all constraints.
        def _pad_to_fit(x: torch.Tensor) -> torch.Tensor:
            # Determine SWA window if model has SWA layers
            swa_window = None
            cfg = getattr(model, "c", None)
            if cfg is not None:
                lt = getattr(cfg, "layer_types", None)
                if lt is not None:
                    has_swa = any("swa" in t for t in lt)
                    if has_swa:
                        swa_window = getattr(cfg, "window", 256)

            T = x.shape[1]
            while True:
                # Check linear attention constraint
                C = min(64, max(1, T // 2))
                if T % C != 0:
                    pad = C - (T % C)
                    x = torch.cat(
                        [x, torch.zeros((1, pad), dtype=x.dtype, device=x.device)],
                        dim=1,
                    )
                    T = x.shape[1]
                    continue
                # Check SWA window constraint
                if swa_window is not None and T % swa_window != 0:
                    pad = swa_window - (T % swa_window)
                    x = torch.cat(
                        [x, torch.zeros((1, pad), dtype=x.dtype, device=x.device)],
                        dim=1,
                    )
                    T = x.shape[1]
                    continue
                return x

        full_input = _pad_to_fit(full_input)

        # Target = prefix targets + reversed source
        reversed_src = torch.flip(source, dims=[1])
        target_full = torch.cat([full_input[:, 1:], reversed_src], dim=1)

        # Compute loss on the reverse portion only
        reverse_start = sum(p.shape[1] for p in prefix_parts)
        reverse_end = reverse_start + length
        pred_logits = model.body(full_input, None)
        if pred_logits.ndim == 2:
            pred_logits = pred_logits.unsqueeze(1)
        logits_out = pred_logits @ model.emb.t()
        if hasattr(model, "logit_bias") and model.logit_bias is not None:
            logits_out = logits_out + model.logit_bias
        logits_target = logits_out[0, reverse_start:reverse_end, :]
        target_ids = reversed_src[0]
        loss = F.cross_entropy(logits_target, target_ids)
        total_reverse_loss += loss.item()
        trials += 1

        # Check accuracy: argmax on each position
        preds = logits_target.argmax(dim=-1)
        if torch.equal(preds, target_ids):
            correct += 1

    model.train()
    accuracy = correct / max(trials, 1)
    avg_loss = total_reverse_loss / max(trials, 1)
    return IclProbeResult(icl_accuracy=accuracy, icl_reverse_loss=avg_loss, icl_trials=trials)


@torch.no_grad()
def icl_probe_sum_mod_256(
    model: torch.nn.Module,
    seq_len: int,
    device: torch.device,
    n_trials: int = 50,
) -> IclSumResult:
    """Measure ICL via one-shot addition mod 256.

    Model sees: "a = X, b = Y, a+b mod 256 = Z" then must predict Z for new X,Y.
    """
    correct = 0
    total_loss = 0.0
    trials = 0

    model.eval()
    for _ in range(n_trials):
        x = random.randint(0, 255)
        y = random.randint(0, 255)
        z = (x + y) % 256

        x_tok = torch.tensor([[x + 11]], dtype=torch.long, device=device)
        y_tok = torch.tensor([[y + 11]], dtype=torch.long, device=device)
        z_tok = torch.tensor([[z + 11]], dtype=torch.long, device=device)

        full_input = torch.cat([x_tok, y_tok], dim=1)  # [1, 2]
        target = z_tok

        hidden = model.body(full_input, None)
        if hidden.ndim == 2:
            hidden = hidden.unsqueeze(1).expand(-1, 2, -1)
        logits = hidden @ model.emb.t()
        if hasattr(model, "logit_bias") and model.logit_bias is not None:
            logits = logits + model.logit_bias
        logit_z = logits[0, 1, :]  # [V]
        loss = F.cross_entropy(logit_z.unsqueeze(0), target.reshape(-1))
        total_loss += loss.item()
        trials += 1

        pred = logit_z.argmax(dim=-1).item() - 11
        if pred == z:
            correct += 1

    model.train()
    accuracy = correct / max(trials, 1)
    avg_loss = total_loss / max(trials, 1)
    return IclSumResult(icl_sum_accuracy=accuracy, icl_sum_loss=avg_loss, icl_trials=trials)


def icl_probes(
    model: torch.nn.Module,
    config: Config,
    device: torch.device,
) -> dict[str, float]:
    """Run all ICL probe tasks and return metric dict."""
    result: dict[str, float] = {}
    reverse_result = icl_probe_reverse_string(model, config.data.sequence_length, device)
    result.update(reverse_result.to_dict())
    sum_result = icl_probe_sum_mod_256(model, config.data.sequence_length, device)
    result.update(sum_result.to_dict())
    return result
