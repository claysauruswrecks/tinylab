"""CPU training loop for M2R with W&B tracking.

Reads WANDB_API_KEY from .env at the repo root so it works inside the
sandboxed execution environment where host env vars are not inherited.

Usage::

    # Train v0 model
    python -m m2r.train --model v0 --wandb-project m2r-v0

    # Train v1 model
    python -m m2r.train --model v1 --wandb-project m2r-v1

    # Override defaults
    python -m m2r.train --lr 1e-3 --warmup 500 --total-tokens 1000000000
"""
from __future__ import annotations

import contextlib
import argparse
import math
import os
import random
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Optional

# ---------------------------------------------------------------------------
# Environment / .env loading (BEFORE any torch/wandb imports)
# ---------------------------------------------------------------------------

_ENV_PATH = Path(__file__).parents[2] / ".env"  # repo root .env


def _load_env(path: Path) -> dict[str, str]:
    """Parse a simple KEY=VALUE .env file (no quoting, no comments in values)."""
    env: dict[str, str] = {}
    if not path.exists():
        return env
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            continue
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip()
    return env


_loaded_env = _load_env(_ENV_PATH)

# Each training session uses all available cores; sessions run sequentially.
os.environ.setdefault("OMP_NUM_THREADS", str(os.cpu_count()))
os.environ.setdefault("MKL_NUM_THREADS", str(os.cpu_count()))
os.environ.setdefault("OPENBLAS_NUM_THREADS", str(os.cpu_count()))
os.environ.setdefault("NUMEXPR_NUM_THREADS", str(os.cpu_count()))
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", str(os.cpu_count()))

# Set W&B env vars BEFORE wandb imports
for k, v in _loaded_env.items():
    if k not in os.environ:
        os.environ[k] = v

# Now safe to import torch
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402
import yaml  # noqa: E402


# ---------------------------------------------------------------------------
# W&B login
# ---------------------------------------------------------------------------

import wandb  # noqa: E402


def _wandb_login(offline: bool = False) -> None:
    """Authenticate with W&B using the key from .env."""
    if offline:
        print("W&B: offline mode (no network)")
        return
    key = _loaded_env.get("WANDB_API_KEY", "")
    if key:
        try:
            wandb.login(key=key, anonymous="allow")
        except (AttributeError, Exception):
            print("W&B: login API changed or unavailable, continuing without explicit login")
    else:
        print("WARNING: WANDB_API_KEY not found in .env — logging disabled")


# ---------------------------------------------------------------------------
# Model / config helpers
# ---------------------------------------------------------------------------

from m2r.config import Config, ModelConfig, OptimConfig, TrainConfig  # noqa: E402
from m2r.model.core import Model, V2Model, HybridModel  # noqa: E402
from m2r.model.sandwich_model import SandwichModel  # noqa: E402
from m2r.model.depth_sampler import DepthSampler  # noqa: E402
from m2r.model.v1.core import V1Model, V1Config  # noqa: E402
from m2r.model.swa import swa_mask  # noqa: E402
from m2r.model.coconut_model import CoconutModel  # noqa: E402
from m2r.model.fprm_model import FPRMModel  # noqa: E402
from m2r.model.rlt_model import RLTModel  # noqa: E402
from m2r.model.lotus_model import LotusModel
from m2r.model.codi_model import CodiModel
from m2r.model.simcot_model import SimCoTModel
from m2r.model.composition_model import CompositionModel
from m2r.data.dataset import TokenizedDataset, create_dataloader  # noqa: E402
from m2r.catalog import tokenizer_for, trainable_names  # noqa: E402



# ---------------------------------------------------------------------------
# Training method trainers
# ---------------------------------------------------------------------------

from m2r.training.next_token import align_next_token, scores_last_position
from m2r.training.trainers import (
    StarTrainer,
    GRPOTrainer,
    TPTTrainer,
    QuietStarTrainer,
    CriticFreeRLTrainer,
)

LAYER_VARIANTS = {
    "v0-allswa": {"all_swa": True},
    "v0-allswa-4l": {"all_swa": True, "n_layers": 4},
    "v0-allswa-3l": {"all_swa": True, "n_layers": 3},
    "v0-allswa-2l": {"all_swa": True, "n_layers": 2},
    "v0-allswa-2l-d128": {"all_swa": True, "n_layers": 2, "d_model": 128, "d_ff": 512},
    "v0-allswa-2l-f1024": {"all_swa": True, "n_layers": 2, "d_ff": 1024},
    "v0-allswa-2l-w128": {"all_swa": True, "n_layers": 2, "window": 128},
    "v0-d192": {"d_model": 192, "d_ff": 512},
    "v0-allswa-2l-w64": {"all_swa": True, "n_layers": 2, "window": 64},
    "v0-allswa-2l-w128-f1024": {"all_swa": True, "n_layers": 2, "window": 128, "d_ff": 1024},
    "v0-allswa-3l-w128": {"all_swa": True, "n_layers": 3, "window": 128},
    "v0-allswa-6l-d192": {"all_swa": True, "n_layers": 6, "d_model": 192, "d_ff": 512},
    "v0-allswa-2l-d192": {"all_swa": True, "n_layers": 2, "d_model": 192},
    "v0-allswa-1l": {"all_swa": True, "n_layers": 1},
}


def _variant_config(base: ModelConfig, spec: dict) -> ModelConfig:
    cfg = ModelConfig(**vars(base))
    if "n_layers" in spec:
        cfg.n_layers = spec["n_layers"]
    if spec.get("all_swa"):
        cfg.layer_types = tuple("swa" for _ in range(cfg.n_layers))
    for key in ("d_model", "d_ff", "window"):
        if key in spec:
            setattr(cfg, key, spec[key])
    return cfg


# ---------------------------------------------------------------------------
# Model type registry
# ---------------------------------------------------------------------------

MODEL_REGISTRY: dict[str, Any] = {}


def register_model(name: str):
    """Decorator to register a model factory function in MODEL_REGISTRY."""
    def decorator(fn):
        MODEL_REGISTRY[name] = fn
        return fn
    return decorator


@register_model("v0")
def _build_v0(config: Config, **kwargs) -> torch.nn.Module:
    return Model(config.model)


@register_model("v1")
def _build_v1(config: Config, **kwargs) -> torch.nn.Module:
    # V1Config defaults to vocab_size=16384 (Unicode), only override if
    # the config explicitly changed V0's vocab (e.g., for experiments).
    v1_cfg = V1Config(
        d_model=config.model.d_model,
        n_layers=config.model.n_layers,
        layer_types=tuple("banded_swa" if t == "swa" else "vectorized_lin"
                          for t in config.model.layer_types),
        q_heads=config.model.q_heads,
        d_head=config.model.d_head,
        kv_heads=config.model.kv_heads,
        window=config.model.window,
        d_state=config.model.d_state,
        d_ff=config.model.d_ff,
        act=config.model.act,
        vocab_size=config.model.vocab_size,
        readout=config.model.readout,
        logit_bias=config.model.logit_bias,
        rms_eps=config.model.rms_eps,
        rope_base=config.model.rope_base,
    )
    # V1 uses unicode tokenizer (vocab_size=16384), not BPE.
    # Auto-selection in train.py enforces this.
    if v1_cfg.vocab_size == 131072:
        # Check if config.model.vocab_size was explicitly changed from V0 default
        # by comparing against what V0Config() would produce
        default_v0 = ModelConfig()
        if config.model.vocab_size != default_v0.vocab_size:
            # Explicitly set — keep it
            pass
        else:
            # Using default — V1 keeps its own 16k
            v1_cfg.vocab_size = 16384
    return V1Model(v1_cfg)


@register_model("v2")
def _build_v2(config: Config, **kwargs) -> torch.nn.Module:
    # V2: all LinearAttentionBlock layers, same config as V0
    return V2Model(config.model)


@register_model("hybrid")
def _build_hybrid(config: Config, **kwargs) -> torch.nn.Module:
    # Hybrid: 3 SWA + 3 LinearAttentionBlock, follows V0 interface
    return HybridModel(config.model)


@register_model("v0-looped-sandwich")
def _build_v0_looped_sandwich(config: Config, **kwargs) -> torch.nn.Module:
    depth_sampler = kwargs.get("depth_sampler")
    early_exit = kwargs.get("early_exit", False)
    exit_threshold = kwargs.get("exit_threshold", 1e-4)
    exit_patience = kwargs.get("exit_patience", 2)
    max_r = kwargs.get("max_r", 64)
    prelude_layers = int(kwargs.get("prelude_layers", 2))
    core_blocks = int(kwargs.get("core_blocks", 4))
    loop_r = int(kwargs.get("loop_r", 4))
    coda_layers = int(kwargs.get("coda_layers", 2))
    model = SandwichModel(
        config.model,
        prelude_layers=prelude_layers,
        core_blocks=core_blocks,
        R=loop_r,
        coda_layers=coda_layers,
        depth_sampler=depth_sampler,
        early_exit=early_exit,
        exit_threshold=exit_threshold,
        exit_patience=exit_patience,
        max_r=max_r,
        moe_routing=bool(kwargs.get("moe_routing", False)),
        moe_routes=int(kwargs.get("moe_routes", 4)),
    )
    print(
        f"SandwichModel: prelude={prelude_layers}, core={core_blocks}, "
        f"R={loop_r}, coda={coda_layers}, params={model.stored_params():,}"
    )
    if depth_sampler is not None:
        print(f"  Depth sampler: {depth_sampler}")
    if early_exit:
        print(f"  Early exit: threshold={exit_threshold}, patience={exit_patience}")
    return model


@register_model("v0-coconut")
def _build_v0_coconut(config: Config, **kwargs) -> torch.nn.Module:
    n_layers = int(kwargs.get("n_layers", 6))
    latent_tokens = int(kwargs.get("latent_tokens", 4))
    model = CoconutModel(config.model, n_layers=n_layers, latent_tokens=latent_tokens)
    print(f"CoconutModel: n_layers={n_layers}, latent_tokens={latent_tokens}, params={model.stored_params():,}")
    return model


@register_model("v0-fprm")
def _build_v0_fprm(config: Config, **kwargs) -> torch.nn.Module:
    # Filter kwargs to only FPRMModel-accepted fields
    fprm_accept = {
        "fp_thresh", "stepsize", "stepsize_decay", "stepsize_decay_eval",
        "decay_patience", "max_iter", "max_iter_dist", "init_std",
        "gamma_alpha", "gamma_scale", "expon_scale", "additive_noise_std",
        "outlier_quantile", "eps", "fixed_init", "use_checkpointing",
    }
    fprm_kwargs = {k: v for k, v in kwargs.items() if k in fprm_accept}
    model = FPRMModel(config.model, **fprm_kwargs)
    print(f"FPRMModel: max_iter={kwargs.get('max_iter', 64)}, fp_thresh={kwargs.get('fp_thresh', 1e-4)}, "
          f"training_mode={kwargs.get('training_mode', 'det')}, params={model.stored_params():,}")
    return model


@register_model("v0-rlt")
def _build_v0_rlt(config: Config, **kwargs) -> torch.nn.Module:
    encoder_layers = int(kwargs.get("encoder_layers", config.model.n_layers // 2))
    decoder_layers = int(kwargs.get("decoder_layers", config.model.n_layers - encoder_layers))
    sliding_window = int(kwargs.get("sliding_window", 32))
    model = RLTModel(config.model, encoder_layers=encoder_layers, decoder_layers=decoder_layers, sliding_window=sliding_window)
    print(f"RLTModel: encoder_layers={encoder_layers}, decoder_layers={decoder_layers}, sliding_window={sliding_window}, params={model.stored_params():,}")
    return model


@register_model("lotus")
def _build_lotus(config: Config, **kwargs) -> torch.nn.Module:
    n_chains = int(kwargs.get("n_chains", 4))
    model = LotusModel(config.model, n_layers=int(kwargs.get("n_layers", 6)), n_chains=n_chains)
    print("LotusModel: n_chains={}, params={:,}".format(n_chains, model.stored_params()))
    return model


@register_model("codi")
def _build_codi(config: Config, **kwargs) -> torch.nn.Module:
    discovery_lambda = float(kwargs.get("discovery_lambda", 0.1))
    model = CodiModel(config.model, n_layers=int(kwargs.get("n_layers", 6)), discovery_lambda=discovery_lambda)
    print("CodiModel: discovery_lambda={}, params={:,}".format(discovery_lambda, model.stored_params()))
    return model


@register_model("simcot")
def _build_simcot(config: Config, **kwargs) -> torch.nn.Module:
    d_mem = int(kwargs.get("d_mem", config.model.d_model))
    model = SimCoTModel(config.model, n_layers=int(kwargs.get("n_layers", 6)), d_mem=d_mem)
    print("SimCoTModel: d_mem={}, params={:,}".format(d_mem, model.stored_params()))
    return model


@register_model("composition")
def _build_composition(config: Config, **kwargs) -> torch.nn.Module:
    n_rounds = int(kwargs.get("n_rounds", 3))
    n_experts = int(kwargs.get("n_experts", 4))
    depth_scale = float(kwargs.get("depth_scale", 0.1))
    model = CompositionModel(
        config.model,
        n_rounds=n_rounds,
        n_experts=n_experts,
        depth_scale=depth_scale,
    )
    print("CompositionModel: rounds={}, experts={}, scale={}, params={:,}".format(
        n_rounds, n_experts, depth_scale, model.stored_params()))
    return model


def build_model(config: Config, model_type: str, **kwargs) -> torch.nn.Module:
    """Instantiate the requested model (v0 or v1)."""
    if model_type in MODEL_REGISTRY:
        return MODEL_REGISTRY[model_type](config, **kwargs)
    if model_type in LAYER_VARIANTS:
        cfg = _variant_config(config.model, LAYER_VARIANTS[model_type])
        print(f"{model_type}: layer_types={cfg.layer_types}, n_layers={cfg.n_layers}, "
              f"d_model={cfg.d_model}, d_ff={cfg.d_ff}, window={cfg.window}")
        return Model(cfg)
    raise ValueError(f"Unknown model type: {model_type}")

def count_params(model: torch.nn.Module) -> tuple[int, int]:
    """Return (stored_params, trainable_params)."""
    total = sum(p.numel() for p in model.parameters())
    trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
    return total, trainable


# ---------------------------------------------------------------------------
# Scaling-law alpha tracking
# ---------------------------------------------------------------------------


def compute_alpha(history: list[tuple[int, float]], window: int = 50) -> float | None:
    """Compute scaling exponent alpha from recent (tokens_seen, loss) pairs.

    Fits `loss = A * compute^(-alpha)` via log-log linear regression:
        log(loss) = log(A) - alpha * log(compute)
    alpha = -slope.

    Args:
        history: List of (tokens_seen, loss) tuples accumulated during training.
        window: Number of recent points to use for the fit.

    Returns:
        alpha exponent, or None if not enough data.
    """
    if len(history) < min(window, 10):
        return None

    # Take the most recent `window` points
    recent = history[-window:]
    xs = [float(h[0]) for h in recent]  # compute (tokens)
    ys = [float(h[1]) for h in recent]  # loss

    # Filter out zero/negative values (can happen during warmup)
    valid = [(x, y) for x, y in zip(xs, ys) if x > 0 and y > 0]
    if len(valid) < 5:
        return None

    xs_valid, ys_valid = zip(*valid)
    log_x = [math.log(x) for x in xs_valid]
    log_y = [math.log(y) for y in ys_valid]

    n = len(log_x)
    sum_x = sum(log_x)
    sum_y = sum(log_y)
    sum_xy = sum(a * b for a, b in zip(log_x, log_y))
    sum_x2 = sum(a * a for a in log_x)

    denom = n * sum_x2 - sum_x * sum_x
    if abs(denom) < 1e-15:
        return None

    slope = (n * sum_xy - sum_x * sum_y) / denom
    alpha = -slope  # loss = A * compute^(-alpha) => alpha = -slope
    return alpha


class CosineWarmupScheduler:
    """Cosine decay with linear warmup."""

    def __init__(self, warmup_steps: int, total_steps: int, base_lr: float):
        self.warmup_steps = warmup_steps
        self.total_steps = total_steps
        self.base_lr = base_lr

    def get_lr(self, step: int) -> float:
        if step < self.warmup_steps:
            return self.base_lr * (step + 1) / self.warmup_steps
        progress = (step - self.warmup_steps) / max(
            self.total_steps - self.warmup_steps, 1
        )
        return self.base_lr * 0.5 * (1 + math.cos(math.pi * progress))


# ---------------------------------------------------------------------------
# Snapshot decode helpers (module-level so tests can import them)
# ---------------------------------------------------------------------------


def _build_pua_map():
    """Return {fourth_byte: marker} for PUA special tokens."""
    from m2r.data.special_tokens import SPECIAL_TOKEN_PUA
    pua_to_name: dict[int, str] = {}
    for name, pua_code in SPECIAL_TOKEN_PUA.items():
        fourth_byte = pua_code - 0xF0000
        pua_to_name[fourth_byte] = f"<|atom:m2rlab:v0:{name}|>"
    return pua_to_name


def ids_to_text_unicode(ids, show_special=True):
    """Decode a 1-D tensor of token IDs to text (UTF-8 byte encoding).

    The tokenizer uses UTF-8 byte encoding (UBE). PUA special tokens
    (U+F0000+) encode as 4 bytes: F3 B0 80 XX. We recognize these
    sequences and replace them with visible ``<|atom:...|>`` markers.

    For plain byte sequences (no PUA), we reconstruct valid UTF-8 by
    collecting consecutive bytes >= 128 into a multi-byte sequence.
    ID=0 (pad token) is emitted as a space.

    Token IDs >= 256 (possible when vocab_size > 256) cannot be
    decoded as single bytes.  We emit them as ``[N]`` so no token
    is silently dropped during snapshot logging.
    """
    pua_to_name = _build_pua_map()
    tid_list = [int(x) for x in ids]
    parts = []
    i = 0
    n = len(tid_list)
    while i < n:
        # Check for PUA 4-byte sequence BEFORE skipping pad tokens,
        # because the fourth PUA byte can legitimately be 0.
        if (i + 3 < n and
            tid_list[i] == 0xF3 and tid_list[i+1] == 0xB0 and
            tid_list[i+2] == 0x80):
            fourth_byte_val = tid_list[i+3] & 0x0F
            if fourth_byte_val in pua_to_name:
                marker = pua_to_name[fourth_byte_val]
                if show_special:
                    parts.append(marker)
                else:
                    pua_code = 0xF0000 + tid_list[i+3]
                    parts.append(chr(pua_code))
                i += 4
                continue
            else:
                # PUA prefix matched but offset not in dict - fall through to byte decode
                pass
        # Pad token: skip null bytes (not part of PUA sequence)
        elif tid_list[i] == 0:
            i += 1
            continue
        else:
            # Collect a run of bytes and try to decode as UTF-8.
            # Collect ASCII bytes (>= 128 excluded) into the same
            # buffer so that multi-byte UTF-8 sequences stay in
            # the correct position relative to surrounding ASCII.
            byte_run = []
            while i < n:
                if tid_list[i] == 0:
                    # Skip pad tokens (not part of PUA sequence)
                    i += 1
                    continue
                if tid_list[i] >= 256:
                    # Token ID outside single-byte range – emit marker
                    # so the token is never silently dropped.
                    parts.append(f"[{tid_list[i]}]")
                    i += 1
                    break  # break inner loop; outer loop will continue
                if tid_list[i] < 128:
                    # Collect ASCII bytes into the run too, so
                    # multi-byte UTF-8 stays in the correct position.
                    byte_run.append(tid_list[i])
                    i += 1
                else:
                    # Check if this byte starts a PUA sequence
                    if (i + 3 < n and
                        tid_list[i] == 0xF3 and tid_list[i+1] == 0xB0 and
                        tid_list[i+2] == 0x80):
                        # Stop here so the PUA check at the top handles it
                        break
                    byte_run.append(tid_list[i])
                    i += 1
            if byte_run:
                try:
                    text = bytes(byte_run).decode('utf-8')
                    parts.append(text)
                except (UnicodeDecodeError, ValueError):
                    # Invalid UTF-8: emit each byte individually
                    for b in byte_run:
                        parts.append(f"[{b}]")
    return ''.join(parts)


def ids_to_text_amx(ids, amx_tok):
    """Decode token IDs using the AMX BPE tokenizer.

    Falls back to per-token decode when the batch decode returns
    an empty string (happens when all tokens map to whitespace or
    are un-decodable), so no generated token is silently dropped.
    """
    if amx_tok is None:
        return "[no amx tokenizer]"
    flat = ids.tolist()
    text = amx_tok.decode(flat)
    # ByteLevel decode with trim_offsets=True can return '' when
    # the tokens are pad/whitespace or when the subword pieces
    # cancel out.  Fall back to per-token decode so every token
    # gets a visible marker.
    if not text.strip():
        parts = []
        for tok_id in flat:
            t = amx_tok.decode([tok_id])
            if t and t.strip():
                parts.append(t)
            else:
                parts.append(f"[{tok_id}]")
        text = ''.join(parts)
    return text


def truncate_to_first_sample(text):
    """Truncate to content between first two turn:user markers.

    Returns the content after the first turn:user marker and before
    the second turn:user marker (or end of text if no second marker).
    If no turn:user marker exists, returns the first 500 chars.
    """
    if "<|atom:m2rlab:v0:turn:user|>" not in text:
        return text[:500]
    first_pos = text.index("<|atom:m2rlab:v0:turn:user|>")
    after_first = text[first_pos + len("<|atom:m2rlab:v0:turn:user|>"):]
    second_pos = after_first.find("<|atom:m2rlab:v0:turn:user|>")
    if second_pos >= 0:
        truncated = after_first[:second_pos]
    else:
        truncated = after_first
    return truncated


# ---------------------------------------------------------------------------
# Model snapshot helpers
# ---------------------------------------------------------------------------


def top_k_samples(
    model: torch.nn.Module,
    input_ids: torch.Tensor,
    tokenizer_name_or_path: str = "nvidia/NVIDIA-Nemotron-Nano-9B-v2",
    top_k: int = 5,
    tokenizer_cache: Optional[dict] = None,
    tokenizer_type: str = "bpe",
    special_tokens: list[str] | None = None,
) -> list[str]:
    """Sample top-k predictions from the model at a given step.

    Uses the model's tied_logits() → softmax → topk, then decodes
    token ids back to text for inspection.

    Args:
        model: The M2R model.
        input_ids: ``[1, seq_len]`` token tensor.
        tokenizer_name_or_path: HF repo or local path for decoding (BPE mode).
        top_k: Number of top tokens to show.
        tokenizer_cache: Optional shared cache dict (by ref).
        tokenizer_type: 'bpe' uses HF tokenizer, 'unicode' decodes byte IDs.
        special_tokens: List of special token strings for highlighting.

    Returns:
        List of sample strings, one per position sampled.
    """
    if tokenizer_cache is None:
        tokenizer_cache = {}

    # Build a reverse lookup: special_token_string → set of candidate IDs
    special_id_candidates: dict[str, set[int]] = {}
    if tokenizer_type == "unicode" and special_tokens:
        # For Unicode tokenizer: special tokens occupy IDs 0..len(special_tokens)-1
        for i, st in enumerate(special_tokens):
            special_id_candidates[st] = {i}

    if tokenizer_type in ("byte_only", "closed_vocab"):
        # Byte-only and closed-vocab: no special tokens needed.
        special_tokens = []
        special_id_candidates = {}
    elif tokenizer_type == "amx_bpe":
        if "amx_bpe" not in tokenizer_cache:
            from tokenizers import Tokenizer

            amx_path = Path(__file__).parents[0] / "data" / "tokenizer" / "amx-v1-16k-bpe.json"
            tokenizer_cache["amx_bpe"] = Tokenizer.from_file(str(amx_path))
        amx_tokenizer = tokenizer_cache["amx_bpe"]

        # For AMX: collect special token IDs
        special_id_candidates = {}
        for t in (special_tokens or []):
            enc = amx_tokenizer.encode(t)
            if enc.ids:
                special_id_candidates[t] = {enc.ids[0]}

    elif tokenizer_type == "bpe":
        if tokenizer_name_or_path not in tokenizer_cache:
            from transformers import AutoTokenizer

            tokenizer_cache[tokenizer_name_or_path] = AutoTokenizer.from_pretrained(
                tokenizer_name_or_path,
                trust_remote_code=True,
            )
        hf_tokenizer = tokenizer_cache[tokenizer_name_or_path]

        # For BPE: collect special token IDs from HF tokenizer
        special_id_candidates = {
            t: {hf_tokenizer.convert_tokens_to_ids(t)} for t in (special_tokens or [])
        }

    model.eval()
    with torch.no_grad():
        hidden = model.body(input_ids, None)
        # 2D-body models (Composition, RLT) return [B, T, d_model];
        # score only the last position to match training-loop semantics.
        if hidden.ndim == 3:
            hidden = hidden[:, -1, :]  # [B, d_model]
        logits = model.tied_logits(hidden)  # [1, V]

    model.train()

    # Normalize to 3D: [1, 1, V] for uniform indexing
    is_2d = logits.ndim == 2
    if is_2d:
        # [1, V] → unsqueeze to [1, 1, V]
        logits = logits.unsqueeze(1)

    vocab_size = logits.shape[-1]

    # Sample every seq_len//2 positions (half the sequence)
    # For 2D-body models, only sample at position 0
    seq_len = input_ids.shape[1]
    if is_2d:
        positions = [0]
    else:
        positions = list(range(0, seq_len, max(1, seq_len // 2)))
    samples = []

    for pos in positions:
        logits_pos = logits[0, pos, :]  # [V]
        probs = torch.softmax(logits_pos, dim=-1)
        topk_vals, topk_ids = torch.topk(probs, min(top_k, len(probs)))

        # Decode top-k tokens based on tokenizer type
        topk_strs = []
        for tok_id, tok_val in zip(topk_ids.tolist(), topk_vals.tolist()):
            if tokenizer_type == "amx_bpe":
                tok_str = amx_tokenizer.decode([tok_id])
            elif tokenizer_type == "bpe":
                tok_str = hf_tokenizer.convert_ids_to_tokens([tok_id])[0]
            elif tokenizer_type in ("byte_only", "closed_vocab"):
                # Byte-level decoding (no special tokens).
                if 32 <= tok_id <= 126:
                    tok_str = chr(tok_id)
                else:
                    tok_str = f"\\x{tok_id:02x}"
            else:
                # Unicode: byte-level decoding with special tokens.
                if tok_id == 0:
                    tok_str = "NUL"
                elif tok_id >= len(special_tokens):
                    byte_val = tok_id - len(special_tokens)
                    if 32 <= byte_val <= 126:
                        tok_str = chr(byte_val)
                    else:
                        tok_str = f"\\x{byte_val:02x}"
                else:
                    tok_str = f"[SPECIAL:{tok_id}]"

            # Highlight if this token matches a known special token
            is_special = False
            for st, st_ids in special_id_candidates.items():
                if tok_id in st_ids:
                    tok_str = f"**{tok_str}**"
                    is_special = True
                    break

            topk_strs.append(f"{tok_str}({tok_val:.3f})")

        # Also show what the model actually predicts (argmax)
        pred = topk_ids[0].item()
        pred_token = topk_strs[0].split("(")[0] if topk_strs else "?"

        samples.append(f"[pos {pos}] → {pred_token} | top-k: {' '.join(topk_strs)}")

    return samples


def full_io_snapshot(
    model: torch.nn.Module,
    input_ids: torch.Tensor,
    target_ids: torch.Tensor,
    tokenizer,
    device: str | torch.device = "cpu",
    max_new_tokens: int | None = None,
    tokenizer_type: str = "unicode",
    tokenizer_cache: Optional[dict] = None,
    *,
    reasoning_mode: bool = False,
    think_temp: float = 0.7,
    think_top_p: float = 0.95,
    return_latency: bool = False,
) -> str | tuple[str, float, float]:
    """Generate a full I/O snapshot: greedy decode of the prompt + next tokens, with special tokens visible.

    When reasoning_mode=False (default): greedy argmax decoding for all tokens.
    When reasoning_mode=True: top-p sampling for thought tokens, greedy for answers.

    Shows:
      - Input: the prompt tokens decoded (special tokens visible)
      - Target: the target tokens decoded (for comparison)
      - Prediction: model output decoded (special tokens visible)
      - Loss: cross-entropy on the target tokens

    Args:
        model: The model to run inference on.
        input_ids: Input tokens (1, seq_len).
        target_ids: Target tokens (1, seq_len).
        tokenizer: Tokenizer for decoding.
        device: Device to run inference on.
        max_new_tokens: Maximum new tokens to generate.
        reasoning_mode: If True, use top-p sampling for thought tokens
            and greedy decoding for answer tokens (matching training-loop
            reasoning-mode generation).
        think_temp: Temperature for thought-token sampling (default 0.7).
        think_top_p: Top-p threshold for thought-token sampling (default 0.95).

    Returns:
        Formatted snapshot string.
    """
    input_ids = input_ids.to(device)
    target_ids = target_ids.to(device)
    model.eval()

    # Resolve max_new_tokens: use provided value, or fall back to sequence length
    if max_new_tokens is None:
        max_new_tokens = input_ids.shape[1]

    # Get pad/eos token IDs from tokenizer
    pad_id = getattr(tokenizer, 'pad_token_id', None)
    eos_id = getattr(tokenizer, 'eos_token_id', None)
    if pad_id is None:
        pad_id = 0
    if eos_id is None:
        eos_id = 0

    # Find the turn:assistant position in the input (for unicode tokenizer).
    # This is the last token the model should see as context; everything after
    # is what we want to predict.
    assistant_pos = None
    if tokenizer_type == "unicode":
        input_list = input_ids[0].tolist() if hasattr(input_ids[0], 'tolist') else list(input_ids[0])
        from m2r.data.special_tokens import SPECIAL_TOKEN_PUA
        if 0xF0001 in SPECIAL_TOKEN_PUA.values():
            pass  # We look for the byte sequence [243, 176, 128, 1]
        for i in range(len(input_list) - 3):
            if (input_list[i] == 0xF3 and input_list[i+1] == 0xB0 and
                input_list[i+2] == 0x80 and input_list[i+3] == 0x81):
                assistant_pos = i + 4  # position after the 4-byte PUA marker
                break

    with torch.no_grad():
        # Check if this is a 2D-body model (body returns [B, d] not [B, T, d])
        # These include: RLTModel, CoconutModel, LotusModel, CodiModel, SimCoTModel
        model_name = type(model).__name__
        is_2d_body = any(name in model_name for name in ["RLTModel", "CoconutModel", "LotusModel", "CodiModel", "SimCoTModel"])

        # Timing for inference benchmark
        _gen_start = time.time()
        # 2D-body models get a longer generation budget (32 tokens) for meaningful tok/s
        if is_2d_body:
            _gen_tokens = max_new_tokens or 32
        else:
            _gen_tokens = max_new_tokens or min(16, input_ids.shape[1])
        
        # Get logits for the input positions (predict next token)
        if is_2d_body:
            # 2D-body models: body returns [B, d_model], use full_loss for loss computation
            hidden = model.body(input_ids, None)
            logits = model.tied_logits(hidden)  # [B, V]
            # For 2D-body models, we can't compute per-token loss from body() output
            # Use model.loss() instead
            idx, tgt, graded = align_next_token(
                input_ids,
                target_ids,
                None,
                last_position_only=True,
            )
            loss = model.loss(idx, tgt, None, loss_mask=graded)
            # For generation, we'll use a simpler approach
            shift_logits = logits.unsqueeze(1)  # [B, 1, V] for compatibility
        else:
            hidden = model.body(input_ids, None)
            logits = model.tied_logits(hidden)
            # Use model.loss() with align_next_token for masked loss,
            # matching the training loop exactly.
            idx, tgt, graded = align_next_token(
                input_ids,
                target_ids,
                None,
                last_position_only=scores_last_position(model),
            )
            loss = model.loss(idx, tgt, None, loss_mask=graded)

        # Greedy decode: feed prompt only (up to turn:assistant), then generate
        # Must pad to stay within SWA/linear-attention chunk constraints
        generated = None
        if assistant_pos is not None:
            prompt_ids = input_ids[:, :assistant_pos]
        else:
            prompt_ids = input_ids
        generated = prompt_ids.clone()
        if not is_2d_body:
            actual_gen_count = 0
            swa_window = None
            cfg = getattr(model, "c", None)
            if cfg is not None:
                # v0-allswa models: check layer_types
                lt = getattr(cfg, "layer_types", None)
                if lt is not None:
                    has_swa = any("swa" in t for t in lt)
                    if has_swa:
                        swa_window = getattr(cfg, "window", 256)
                # v0/v1/v2/hybrid: check window/stride directly
                if swa_window is None:
                    w = getattr(cfg, "window", None)
                    if w is not None:
                        swa_window = w
                    else:
                        ch = getattr(cfg, "chunk_size", None)
                        if ch is not None:
                            swa_window = ch

            if reasoning_mode:
                # Reasoning-mode generation: top-p sampling for thoughts,
                # greedy for answers.  Matches the training-loop reasoning
                # generation at lines ~1881-1986.
                # Detect think/end/answer token IDs from tokenizer
                think_token_id = getattr(tokenizer, "think_token_id", None)
                think_end_token_id = getattr(tokenizer, "think_end_token_id", None)
                answer_token_id = getattr(tokenizer, "answer_token_id", None)
                answer_end_token_id = getattr(tokenizer, "answer_end_token_id", None)

                # Try tokenizer conversion methods
                if think_token_id is None and hasattr(tokenizer, "token_to_id"):
                    think_token_id = tokenizer.token_to_id("<|scx:v1:think|>")
                    think_end_token_id = tokenizer.token_to_id("<|scx:v1:/think|>")
                    answer_token_id = tokenizer.token_to_id("<|scx:v1:answer|>")
                    answer_end_token_id = tokenizer.token_to_id("<|scx:v1:/answer|>")
                elif think_token_id is None and hasattr(tokenizer, "convert_token_to_id"):
                    think_token_id = tokenizer.convert_token_to_id("<|scx:v1:think|>")
                    think_end_token_id = tokenizer.convert_token_to_id("<|scx:v1:/think|>")
                    answer_token_id = tokenizer.convert_token_to_id("<|scx:v1:answer|>")
                    answer_end_token_id = tokenizer.convert_token_to_id("<|scx:v1:/answer|>")

                # Fallback token IDs
                if think_token_id is None:
                    think_token_id = 11
                    think_end_token_id = 12
                    answer_token_id = 13
                    answer_end_token_id = 14

                in_thought = True
                for _ in range(min(max_new_tokens, 128)):
                    # Pad BEFORE forward pass so length is a multiple of window
                    if swa_window is not None:
                        T = generated.shape[1]
                        if T % swa_window != 0:
                            pad = swa_window - (T % swa_window)
                            pad_ids = torch.zeros((1, pad), dtype=generated.dtype, device=generated.device)
                            generated = torch.cat([generated, pad_ids], dim=1)

                    # Forward pass on current generation
                    h = model.body(generated, None)
                    l = model.tied_logits(h)
                    # Use last position logits
                    if l.ndim == 2:
                        next_logits = l  # [1, V]
                    else:
                        next_logits = l[:, -1, :]  # [1, V]

                    if in_thought:
                        # Top-p sampling for thought tokens
                        last_logits = next_logits.squeeze(0) / think_temp  # [V]
                        probs = torch.softmax(last_logits, dim=-1)
                        sorted_probs, sorted_indices = torch.sort(probs, descending=True)
                        cum_probs = torch.cumsum(sorted_probs, dim=-1)
                        cutoff_idx = torch.searchsorted(cum_probs, think_top_p, right=True)
                        top_p_indices = sorted_indices[:cutoff_idx + 1]
                        top_p_probs = probs[top_p_indices]
                        top_p_probs = top_p_probs / top_p_probs.sum()
                        next_token = torch.multinomial(top_p_probs, 1).unsqueeze(0)
                        if next_token.item() == think_end_token_id:
                            in_thought = False
                            next_token = torch.tensor([[answer_token_id]], dtype=torch.long, device=generated.device)
                            generated = torch.cat([generated, next_token], dim=1)
                            continue
                    else:
                        # Greedy for answer tokens
                        next_token = next_logits.argmax(dim=-1, keepdim=True)
                        if eos_id > 0 and next_token.item() == eos_id:
                            break
                        if answer_end_token_id > 0 and next_token.item() == answer_end_token_id:
                            break

                    generated = torch.cat([generated, next_token], dim=1)
                    actual_gen_count += 1
                    if actual_gen_count >= max_new_tokens:
                        break
            else:
                # Current greedy decode path
                for _ in range(min(max_new_tokens, 128)):
                    # Pad BEFORE forward pass so length is a multiple of window
                    if swa_window is not None:
                        T = generated.shape[1]
                        if T % swa_window != 0:
                            pad = swa_window - (T % swa_window)
                            pad_ids = torch.zeros((1, pad), dtype=generated.dtype, device=generated.device)
                            generated = torch.cat([generated, pad_ids], dim=1)

                    # Forward pass on current generation
                    h = model.body(generated, None)
                    l = model.tied_logits(h)
                    # Use last position logits
                    if l.ndim == 2:
                        next_logits = l  # [1, V]
                    else:
                        next_logits = l[:, -1, :]  # [1, V]
                    # Greedy: argmax
                    next_token = next_logits.argmax(dim=-1, keepdim=True)  # [1, 1]
                    # Check for EOS
                    if eos_id > 0 and next_token.item() == eos_id:
                        break
                    generated = torch.cat([generated, next_token], dim=1)
                    actual_gen_count += 1
                    if actual_gen_count >= max_new_tokens:
                        break
        else:
            # 2D-body models (Coconut, RLT, etc.): body returns [B, d_model].
            # Generate by feeding the final hidden state back through the
            # logit head to sample the next token, then use that token ID
            # as context for the next step.
            #
            # For coconut models the body consumes the full sequence and
            # returns one hidden vector.  We use that to predict one token,
            # then append it and call body() again.
            # Must pad to stay within SWA/linear-attention chunk constraints.
            if assistant_pos is not None:
                prompt_ids = input_ids[:, :assistant_pos]
            else:
                prompt_ids = input_ids
            generated = prompt_ids.clone()
            actual_gen_count = 0
            swa_window = None
            cfg = getattr(model, "c", None)
            if cfg is not None:
                w = getattr(cfg, "window", None)
                if w is not None:
                    swa_window = w
                if swa_window is None:
                    ch = getattr(cfg, "chunk_size", None)
                    if ch is not None:
                        swa_window = ch
            for _ in range(min(max_new_tokens, 128)):
                # Pad BEFORE forward pass so length is a multiple of window
                if swa_window is not None:
                    T = generated.shape[1]
                    if T % swa_window != 0:
                        pad = swa_window - (T % swa_window)
                        pad_ids = torch.zeros((1, pad), dtype=generated.dtype, device=generated.device)
                        generated = torch.cat([generated, pad_ids], dim=1)
                h = model.body(generated, None)  # [B, d_model]
                l = model.tied_logits(h)        # [B, V]

                if reasoning_mode:
                    # Reasoning-mode for 2D-body: top-p for thoughts, greedy for answers
                    think_token_id = getattr(tokenizer, "think_token_id", None)
                    think_end_token_id = getattr(tokenizer, "think_end_token_id", None)
                    answer_token_id = getattr(tokenizer, "answer_token_id", None)
                    answer_end_token_id = getattr(tokenizer, "answer_end_token_id", None)
                    if think_token_id is None and hasattr(tokenizer, "token_to_id"):
                        think_token_id = tokenizer.token_to_id("<|scx:v1:think|>")
                        think_end_token_id = tokenizer.token_to_id("<|scx:v1:/think|>")
                        answer_token_id = tokenizer.token_to_id("<|scx:v1:answer|>")
                        answer_end_token_id = tokenizer.token_to_id("<|scx:v1:/answer|>")
                    elif think_token_id is None and hasattr(tokenizer, "convert_token_to_id"):
                        think_token_id = tokenizer.convert_token_to_id("<|scx:v1:think|>")
                        think_end_token_id = tokenizer.convert_token_to_id("<|scx:v1:/think|>")
                        answer_token_id = tokenizer.convert_token_to_id("<|scx:v1:answer|>")
                        answer_end_token_id = tokenizer.convert_token_to_id("<|scx:v1:/answer|>")
                    if think_token_id is None:
                        think_token_id = 11
                        think_end_token_id = 12
                        answer_token_id = 13
                        answer_end_token_id = 14

                    # Start in thought mode; emit first thought token
                    in_thought = True
                    if in_thought:
                        # Top-p sampling for thought tokens (l is [1, V] for 2D-body)
                        last_logits = l.squeeze(0) / think_temp  # [V]
                        probs = torch.softmax(last_logits, dim=-1)
                        sorted_probs, sorted_indices = torch.sort(probs, descending=True)
                        cum_probs = torch.cumsum(sorted_probs, dim=-1)
                        cutoff_idx = torch.searchsorted(cum_probs, think_top_p, right=True)
                        top_p_indices = sorted_indices[:cutoff_idx + 1]
                        top_p_probs = probs[top_p_indices]
                        top_p_probs = top_p_probs / top_p_probs.sum()
                        next_token = torch.multinomial(top_p_probs, 1).unsqueeze(0)
                        if next_token.item() == think_end_token_id:
                            in_thought = False
                            next_token = torch.tensor([[answer_token_id]], dtype=torch.long, device=generated.device)
                        generated = torch.cat([generated, next_token], dim=1)
                        actual_gen_count += 1
                        if actual_gen_count >= max_new_tokens:
                            break
                    else:
                        # Greedy for answer tokens
                        next_token = l.argmax(dim=-1, keepdim=True)
                        if eos_id > 0 and next_token.item() == eos_id:
                            break
                        if answer_end_token_id > 0 and next_token.item() == answer_end_token_id:
                            break
                        generated = torch.cat([generated, next_token], dim=1)
                        actual_gen_count += 1
                        if actual_gen_count >= max_new_tokens:
                            break
                else:
                    next_token = l.argmax(dim=-1, keepdim=True)  # [1, 1]
                    if eos_id > 0 and next_token.item() == eos_id:
                        break
                    generated = torch.cat([generated, next_token], dim=1)
                    actual_gen_count += 1
                    if actual_gen_count >= max_new_tokens:
                        break

    # Decode token IDs to text based on tokenizer type.
    # - amx_bpe: use the AMX tokenizer's decode() method
    # - unicode/bpe: use byte-level or HF decoding

    # Lazy-load AMX tokenizer for snapshots
    if tokenizer_type == "amx_bpe" and tokenizer_cache is not None:
        if "amx_bpe" not in tokenizer_cache:
            from tokenizers import Tokenizer
            amx_path = Path(__file__).parents[0] / "data" / "tokenizer" / "amx-v1-16k-bpe.json"
            tokenizer_cache["amx_bpe"] = Tokenizer.from_file(str(amx_path))
        amx_tok = tokenizer_cache.get("amx_bpe")
    else:
        amx_tok = None

    if tokenizer_type == "amx_bpe":
        input_text = ids_to_text_amx(input_ids[0], amx_tok)
        target_text = ids_to_text_amx(target_ids[0], amx_tok)
        gen_text = ids_to_text_amx(generated[0], amx_tok) if generated is not None else "[2D-body: no generation]"
    else:
        input_text = ids_to_text_unicode(input_ids[0])
        target_text = ids_to_text_unicode(target_ids[0])
        gen_text = ids_to_text_unicode(generated[0]) if generated is not None else "[2D-body: no generation]"

    # Truncate input/target to show the intended training behavior:
    # INPUT = prompt up to turn:assistant (what the model sees)
    # TARGET = assistant response (what the model should predict)
    # For unicode tokenizer, split at the first turn:assistant marker.
    # For amx_bpe: no special markers, show first ~800 chars of each.
    
    # First, truncate to a single record to avoid multi-record artifacts.
    # For amx_bpe: find the last EOT token (4-byte PUA prefix [184,117,231,241])
    # in the raw token IDs and slice there.  For unicode: find the last eot
    # marker in the decoded text.
    def truncate_to_single_record(input_ids_tensor, tokenizer_type):
        """Return (sliced_ids, decoded_text, is_valid) for one complete record.

        A complete record spans from the start up to and including the last
        eot marker.  For multi-record sequences this removes trailing
        records that bled into the buffer.

        is_valid is True when the record contains a complete EOT marker,
        indicating the record is not a mid-window fragment.
        """
        raw_ids = input_ids_tensor[0].tolist() if hasattr(input_ids_tensor[0], 'tolist') else list(input_ids_tensor[0])

        if tokenizer_type == "amx_bpe":
            # EOT PUA = U+F000A → UTF-8 4-byte sequence [243, 176, 128, 138]
            # Find the FIRST EOT to isolate the first complete record.
            eot_suffix = 138  # 0x8A = lower nibble of 0xF000A
            first_eot_idx = None
            for i in range(len(raw_ids) - 3):
                if (raw_ids[i] == 243 and raw_ids[i+1] == 176 and
                        raw_ids[i+2] == 128 and raw_ids[i+3] == eot_suffix):
                    first_eot_idx = i + 4  # one past the 4-byte marker
                    break
            if first_eot_idx is not None:
                sliced = raw_ids[:first_eot_idx]
            else:
                # No eot found — take first 2048 tokens
                sliced = raw_ids[:2048]
            # Decode the sliced IDs using ids_to_text_amx for per-token fallback
            # Replace PUA characters with readable markers
            if amx_tok is not None:
                decoded = ids_to_text_amx(torch.tensor(sliced), amx_tok)
                # Replace PUA characters (U+F0000+) with readable markers
                # using the canonical SPECIAL_TOKEN_PUA mapping.
                from m2r.data.special_tokens import SPECIAL_TOKEN_PUA
                for name, pua_code in SPECIAL_TOKEN_PUA.items():
                    pua_char = chr(pua_code)
                    marker = f"<|atom:m2rlab:v0:{name}|>"
                    decoded = decoded.replace(pua_char, marker)
            else:
                decoded = "[amx tokenizer unavailable]"
            return sliced, decoded, (first_eot_idx is not None)
        else:
            # Unicode: find first eot marker in raw token IDs (not decoded text).
            # The decoded text is much longer than the raw token list because
            # multi-byte UTF-8 sequences decode to single characters, so a
            # character position in decoded text does NOT correspond to a
            # token position in raw_ids.  Search the raw IDs directly.
            # EOT PUA = U+F000A → UTF-8 4-byte sequence [243, 176, 128, 138]
            eot_suffix = 138  # 0x8A
            first_eot_idx = None
            for i in range(len(raw_ids) - 3):
                if (raw_ids[i] == 243 and raw_ids[i+1] == 176 and
                        raw_ids[i+2] == 128 and raw_ids[i+3] == eot_suffix):
                    first_eot_idx = i + 4  # one past the 4-byte marker
                    break
            if first_eot_idx is not None:
                sliced = raw_ids[:first_eot_idx]
            else:
                sliced = raw_ids[:2000]
            decoded = ids_to_text_unicode(sliced)
            return sliced, decoded, (first_eot_idx is not None)

    # Truncate input to a single record BEFORE splitting.
    # This fixes: multi-record artifacts, displaced ×, adjacent record leakage,
    # and target cut off at record boundary.
    # For TARGET display we derive it from input_ids (not shifted labels) so it
    # shows the actual assistant response the model should predict.
    input_sliced, input_text, input_valid = truncate_to_single_record(input_ids, tokenizer_type)
    
    def split_prompt_and_response_first(text, tokenizer_type):
        """Split at the FIRST turn:assistant marker for INPUT display.

        INPUT should show only what the model sees as context (before
        turn:assistant).  Use the first marker so we don't pull content
        from a later record.
        """
        assistant_marker = "<|atom:m2rlab:v0:turn:assistant|>"
        idx = text.find(assistant_marker)  # FIRST marker
        if idx < 0:
            return text, ""
        return text[:idx], text[idx + len(assistant_marker):]

    def split_target_from_input(text, tokenizer_type):
        """Derive the TARGET (assistant response) from input text.

        Since target_ids == input_ids (shifted) the old approach of decoding
        target_ids and splitting gave garbage.  Instead we split the raw input
        text at the first turn:assistant marker — everything after is what the
        model should predict.
        """
        assistant_marker = "<|atom:m2rlab:v0:turn:assistant|>"
        idx = text.find(assistant_marker)
        if idx < 0:
            return ""
        return text[idx + len(assistant_marker):]

    def split_prompt_and_response(text, tokenizer_type):
        """Split decoded text into (prompt, response) at turn:assistant marker.

        For multi-turn sequences the target contains all turns concatenated.
        We split at the **last** turn:assistant so the response shows the
        final assistant turn (what the model should predict next).
        """
        if tokenizer_type == "amx_bpe":
            # BPE tokenizer strips special markers — return full text as prompt
            # with empty response. The snapshot will show the truncated prompt.
            return text, ""
        # Unicode: find the LAST turn:assistant marker
        assistant_marker = "<|atom:m2rlab:v0:turn:assistant|>"
        idx = text.rfind(assistant_marker)
        if idx < 0:
            # No assistant marker found — show everything as-is
            return text, ""
        # Prompt = everything before the last turn:assistant
        prompt = text[:idx]
        # Response = everything after the last turn:assistant
        response = text[idx + len(assistant_marker):]
        return prompt, response

    # Split the decoded texts, handling mid-record fragments gracefully.
    # When the sliding window starts mid-record, truncate_to_single_record
    # returns is_valid=False because no EOT marker was found.
    gen_prompt, gen_response = split_prompt_and_response(gen_text, tokenizer_type)

    fragment_note = "[fragment: no complete record found]"

    if tokenizer_type == "amx_bpe":
        # For amx_bpe: the full text is concatenated training samples.
        # Truncate to the first sample so the snapshot shows one record.
        # PUA markers are still present in the decoded text (ids_to_text_amx
        # replaces them with readable strings), so we can split at turn:assistant.
        if not input_valid:
            # Fragment: show truncated text with a fragment note
            input_prompt, _ = split_prompt_and_response_first(input_text, tokenizer_type)
            snapshot_input = input_text + chr(10) + fragment_note
            snapshot_target = split_target_from_input(input_text, tokenizer_type)
        else:
            input_prompt, _ = split_prompt_and_response_first(input_text, tokenizer_type)
            snapshot_input = truncate_to_first_sample(input_prompt) if input_prompt else ""
            # TARGET: derive from input text (not shifted labels)
            snapshot_target = split_target_from_input(input_text, tokenizer_type)
            snapshot_target = snapshot_target[:2000] if snapshot_target else ""
        # Prediction: show the model's generated continuation as decoded text
        if gen_response:
            snapshot_gen = gen_response[-500:]
        elif generated is not None:
            # For amx_bpe, decode the generated portion using ids_to_text_amx
            prompt_len = len(input_ids[0])
            gen_ids = generated[0][prompt_len:].tolist()
            if gen_ids and amx_tok is not None:
                # Decode generated tokens as text, with per-token [ID] fallback
                gen_text = ids_to_text_amx(torch.tensor(gen_ids), amx_tok)
                snapshot_gen = gen_text[-500:] if gen_text else ""
                if not snapshot_gen.strip():
                    # Fallback to token IDs if decode produces nothing
                    snapshot_gen = " ".join(f"[{tid}]" for tid in gen_ids[:50])
                    if len(gen_ids) > 50:
                        snapshot_gen += f" ... ({len(gen_ids)} total tokens)"
            else:
                snapshot_gen = " ".join(f"[{tid}]" for tid in gen_ids[:50])
                if len(gen_ids) > 50:
                    snapshot_gen += f" ... ({len(gen_ids)} total tokens)"
        else:
            snapshot_gen = ""
    else:
        # Unicode tokenizer
        if not input_valid:
            # Fragment: show truncated text with a fragment note
            input_prompt, _ = split_prompt_and_response_first(input_text, tokenizer_type)
            snapshot_input = input_text + chr(10) + fragment_note
            # TARGET: derive from input text (not shifted labels)
            snapshot_target = split_target_from_input(input_text, tokenizer_type)
        else:
            input_prompt, _ = split_prompt_and_response_first(input_text, tokenizer_type)
            snapshot_input = input_prompt if input_prompt else ""
            # TARGET: derive from input text (not shifted labels)
            snapshot_target = split_target_from_input(input_text, tokenizer_type)
            snapshot_target = snapshot_target if snapshot_target else ""
        snapshot_gen = gen_response if gen_response else ""

    # Tag thought/answer sections in the prediction display for reasoning mode.
    # This helps debug reasoning models by visually separating [THOUGHT] and
    # [ANSWER] content in the snapshot PREDICTION section.  No-op when
    # reasoning_mode is False or when no markers are found.
    if reasoning_mode and snapshot_gen:
        think_marker = "<|atom:m2rlab:v0:think|>"
        answer_marker = "<|atom:m2rlab:v0:answer|>"
        # For amx_bpe, also try the scx:v1 token names (BPE decodes them
        # as readable text rather than PUA).
        if tokenizer_type == "amx_bpe":
            think_marker = "<|scx:v1:think|>"
            answer_marker = "<|scx:v1:answer|>"
        if think_marker in snapshot_gen:
            parts = snapshot_gen.split(think_marker, 1)
            before = parts[0]
            after_think = parts[1]
            if answer_marker in after_think:
                thought_text, answer_text = after_think.split(answer_marker, 1)
                snapshot_gen = (
                    before
                    + "[THOUGHT]\n"
                    + thought_text
                    + "\n\n[ANSWER]\n"
                    + answer_text
                )
            else:
                snapshot_gen = before + "[THOUGHT]\n" + after_think

    # Show the full generated sequence with EOT boundary clearly marked.
    # No caps, no truncations — show everything the model produced.
    if generated is not None and tokenizer_type != "amx_bpe":
        full_gen_text = ids_to_text_unicode(generated[0])
        eot_marker = "<|atom:m2rlab:v0:eot|>"
        eot_pos = full_gen_text.find(eot_marker)
        if eot_pos >= 0:
            gen_before_eot = full_gen_text[:eot_pos + len(eot_marker)]
            gen_after_eot = full_gen_text[eot_pos + len(eot_marker):]
            gen_display = f"  [before_eot]\n  {gen_before_eot}"
            if gen_after_eot.strip():
                gen_display += f"\n\n  [after_eot] ({len(gen_after_eot.strip())} chars)\n  {gen_after_eot}"
        else:
            gen_display = f"  [no_eot_seen]\n  {full_gen_text}"
    elif generated is not None and tokenizer_type == "amx_bpe":
        gen_display = f"  [amx_bpe generation]\n  {ids_to_text_amx(generated[0], amx_tok) if amx_tok else '[generation unavailable]'}"
    else:
        gen_display = "  [2D-body model: no generation]"

    lines = [
        "  [INPUT]",
        f"  {snapshot_input}",
        "",
        "  [TARGET]",
        f"  {snapshot_target}",
        "",
        "  [PREDICTION]",
        f"  {snapshot_gen}",
        "",
        f"  [loss={loss.item():.4f}]",
        "",
        f"  [total_input_tokens={len(input_ids[0])} | total_target_tokens={len(target_ids[0])} | total_generated_tokens={actual_gen_count if generated is not None else 0} | prompt_length_tokens={len(prompt_ids[0])} | newly_generated_tokens={actual_gen_count if generated is not None else 0}]",
    ]
    _gen_elapsed = time.time() - _gen_start
    _gen_tok_s = _gen_tokens / _gen_elapsed if _gen_elapsed > 0 else 0.0
    _actual_gen_count = actual_gen_count if 'actual_gen_count' in dir() else 0
    if return_latency:
        return "\\n".join(lines), round(_gen_elapsed, 3), round(_gen_tok_s, 1), _actual_gen_count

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


@torch.no_grad()
def icl_probe_reverse_string(
    model: torch.nn.Module,
    seq_len: int,
    device: torch.device,
    n_trials: int = 50,
) -> dict[str, float]:
    """Measure in-context learning (ICL) via reverse-string task.

    For each trial the model sees a few examples of (x, reverse(x))
    then must reverse a new string.  Success = perfect character-by-character match.

    Returns dict with ``accuracy`` and ``loss_on_reverse``.
    """
    import random as _rand

    # Skip ICL probes for 2D-body models (coconut, rlt, lotus, codi, simcot)
    # These models return [B, d_model] from body(), not [B, T, d_model]
    # Detect by running a quick test forward pass
    test_input = torch.randint(0, 100, (1, 16), device=device)
    test_output = model.body(test_input, None)
    if test_output.ndim == 2:
        print("  ICL probes: SKIPPED (2D-body model)")
        return {"icl_accuracy": 0.0, "icl_reverse_loss": 0.0, "icl_trials": 0}

    # Build ASCII printable alphabet for probing
    alphabet = list(range(32, 127))  # ' ' through '~'

    correct = 0
    total_reverse_loss = 0.0
    trials = 0

    model.eval()
    for _ in range(n_trials):
        length = _rand.randint(4, seq_len // 4)  # keep short for reliable signal
        # Generate a random string
        target_chars = [_rand.choice(alphabet) for _ in range(length)]
        target = torch.tensor(
            [c + 11 for c in target_chars],  # unicode tokenizer offset (alphabet is ints)
            dtype=torch.long,
            device=device,
        ).unsqueeze(0)  # [1, length]

        # Build prefix: 2 random examples + the target
        prefix_parts: list[torch.Tensor] = []
        for _ in range(2):
            src_len = _rand.randint(3, min(10, length))
            src_chars = [_rand.choice(alphabet) for __ in range(src_len)]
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
            # Model stores config as self.c (not self.config)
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
                    x = torch.cat([x, torch.zeros((1, pad), dtype=x.dtype, device=x.device)], dim=1)
                    T = x.shape[1]
                    continue
                # Check SWA window constraint
                if swa_window is not None and T % swa_window != 0:
                    pad = swa_window - (T % swa_window)
                    x = torch.cat([x, torch.zeros((1, pad), dtype=x.dtype, device=x.device)], dim=1)
                    T = x.shape[1]
                    continue
                return x

        full_input = _pad_to_fit(full_input)

        # Target = prefix targets + reversed source
        prefix_targets = torch.cat(
            [p[:, len(p[0] // 4):] for p in (prefix_parts[:2])], dim=1
        ) if len(prefix_parts) >= 2 else full_input[:, :0]
        # Simpler: target is full_input shifted, reversed source at end
        reversed_src = torch.flip(source, dims=[1])
        target_full = torch.cat([full_input[:, 1:], reversed_src], dim=1)

        # Compute loss on the reverse portion only
        # reverse_start = position where source begins in full_input
        reverse_start = sum(p.shape[1] for p in prefix_parts)
        reverse_end = reverse_start + length
        pred_logits = model.body(full_input, None)  # [1, L, D] or [1, D] for 2D-body models
        if pred_logits.ndim == 2:
            # Some models (coconut, rlt, lotus, codi, simcot) return [1, D]
            pred_logits = pred_logits.unsqueeze(1)  # [1, 1, D]
        # Readout: emb @ hidden.T
        logits_out = pred_logits @ model.emb.t()  # [1, L, V] or [1, 1, V]
        if hasattr(model, "logit_bias") and model.logit_bias is not None:
            logits_out = logits_out + model.logit_bias
        logits_target = logits_out[0, reverse_start:reverse_end, :]  # [length, V]
        target_ids = reversed_src[0]  # [length]
        loss = F.cross_entropy(logits_target, target_ids)
        total_reverse_loss += loss.item()
        trials += 1

        # Check accuracy: argmax on each position
        preds = logits_target.argmax(dim=-1)  # [length]
        if torch.equal(preds, target_ids):
            correct += 1

    model.train()
    accuracy = correct / max(trials, 1)
    avg_loss = total_reverse_loss / max(trials, 1)
    return {"icl_accuracy": accuracy, "icl_reverse_loss": avg_loss, "icl_trials": trials}


@torch.no_grad()
def icl_probe_sum_mod_256(
    model: torch.nn.Module,
    seq_len: int,
    device: torch.device,
    n_trials: int = 50,
) -> dict[str, float]:
    """Measure ICL via one-shot addition mod 256.

    Model sees: "a = X, b = Y, a+b mod 256 = Z" then must predict Z for new X,Y.
    """
    import random as _rand

    correct = 0
    total_loss = 0.0
    trials = 0

    model.eval()
    for _ in range(n_trials):
        x = _rand.randint(0, 255)
        y = _rand.randint(0, 255)
        z = (x + y) % 256

        # Encode as unicode token IDs (+11 offset)
        x_tok = torch.tensor([[x + 11]], dtype=torch.long, device=device)
        y_tok = torch.tensor([[y + 11]], dtype=torch.long, device=device)
        z_tok = torch.tensor([[z + 11]], dtype=torch.long, device=device)

        # Input: [x, y]  Target: [z]
        full_input = torch.cat([x_tok, y_tok], dim=1)  # [1, 2]
        target = z_tok

        # Forward
        hidden = model.body(full_input, None)  # [1, 2, D] or [1, D] for 2D-body models
        if hidden.ndim == 2:
            # 2D-body models (coconut, rlt, lotus, codi, simcot) return [1, D]
            # For ICL sum probe, we need the last-position logit.
            # Stack to [1, 2, D] by repeating the hidden state.
            hidden = hidden.unsqueeze(1).expand(-1, 2, -1)
        logits = hidden @ model.emb.t()  # [1, L, V]
        if hasattr(model, "logit_bias") and model.logit_bias is not None:
            logits = logits + model.logit_bias
        # Predict from last position
        logit_z = logits[0, 1, :]  # [V]
        loss = F.cross_entropy(logit_z.unsqueeze(0), target.reshape(-1))
        total_loss += loss.item()
        trials += 1

        pred = logit_z.argmax(dim=-1).item() - 11  # undo offset
        if pred == z:
            correct += 1

    model.train()
    accuracy = correct / max(trials, 1)
    avg_loss = total_loss / max(trials, 1)
    return {"icl_sum_accuracy": accuracy, "icl_sum_loss": avg_loss, "icl_trials": trials}


def icl_probes(
    model: torch.nn.Module,
    config: Config,
    device: torch.device,
) -> dict[str, float]:
    """Run all ICL probe tasks and return metric dict."""
    result: dict[str, float] = {}
    result.update(icl_probe_reverse_string(model, config.data.sequence_length, device))
    result.update(icl_probe_sum_mod_256(model, config.data.sequence_length, device))
    return result


# ---------------------------------------------------------------------------
# Main training loop
# ---------------------------------------------------------------------------


def train(args: argparse.Namespace) -> None:
    _wandb_login(offline=args.wandb_offline)

    # ------------------------------------------------------------------
    # Reproducibility
    # ------------------------------------------------------------------
    config = Config()

    # ------------------------------------------------------------------
    # CLI overrides (apply after Config() is built)
    # ------------------------------------------------------------------
    if args.log_every is not None:
        config.train.log_every = args.log_every
    if args.eval_every is not None:
        config.train.val_every = args.eval_every
    if args.lr is not None:
        config.optim.lr = args.lr
    if args.warmup is not None:
        config.optim.warmup_steps = args.warmup
    if args.weight_decay is not None:
        config.optim.weight_decay = args.weight_decay
    if args.grad_clip is not None:
        config.optim.grad_clip = args.grad_clip
    if args.total_tokens is not None:
        config.train.total_tokens = args.total_tokens
    if args.tokens_per_step is not None:
        config.train.tokens_per_step = args.tokens_per_step
    if args.wandb_project is not None:
        config.train.wandb_project = args.wandb_project
    if args.wandb_entity is not None:
        config.train.wandb_entity = args.wandb_entity
    if args.seq_len is not None:
        config.data.sequence_length = args.seq_len
    if args.data_source is not None:
        config.data.data_source = args.data_source
    if args.dataset_name is not None:
        config.data.dataset_name = args.dataset_name
    if args.dataset_config is not None:
        config.data.dataset_config = args.dataset_config
    if args.data_file is not None:
        config.data.data_file = args.data_file
    if args.dff is not None:
        config.model.d_ff_override = args.dff
        # Re-apply in __post_init__ by directly modifying d_ff
        config.model.d_ff = args.dff
        print(f"d_ff override: {args.dff} (params: {config.model.stored_params():,})")
    if args.window is not None:
        config.model.window = args.window
        print(f"SWA window override: {args.window}")
    if args.d_model is not None:
        config.model.d_model = args.d_model
        print(f"d_model override: {args.d_model}")
    if args.n_layers is not None:
        config.model.n_layers = args.n_layers
        print(f"n_layers override: {args.n_layers}")
    if args.encoder_layers is not None:
        print(f"encoder_layers override: {args.encoder_layers}")
    if args.decoder_layers is not None:
        print(f"decoder_layers override: {args.decoder_layers}")
    if args.readout is not None:
        config.model.readout = args.readout
        print(f"readout override: {args.readout}")
    if args.sliding_window is not None:
        print(f"sliding_window override: {args.sliding_window}")
    if args.d_state is not None:
        config.model.d_state = args.d_state
        print(f"d_state override: {args.d_state}")
    if args.act is not None:
        config.model.act = args.act
        print(f"act override: {args.act}")
    if args.layer_types is not None:
        config.model.layer_types = tuple(args.layer_types.split(","))
        print(f"layer_types override: {config.model.layer_types}")
    if args.bf16:
        args.dtype = "bf16"
    if args.wandb_offline:
        os.environ["WANDB_MODE"] = "offline"
    if args.adaptive_softmax:
        config.model.adaptive_softmax = True
        print(f"Adaptive softmax: enabled (chunks={config.model.chunks})")

    # Phase 4: Randomized training depth — build sampler from CLI args
    model_kwargs: dict[str, object] = {}
    if args.depth_mu is not None or args.depth_sigma is not None:
        mu = args.depth_mu if args.depth_mu is not None else 3.0
        sigma = args.depth_sigma if args.depth_sigma is not None else 0.5
        lam = args.depth_lambda if args.depth_lambda is not None else 5
        model_kwargs["depth_sampler"] = DepthSampler(mu=mu, sigma=sigma, lam=lam, device="cpu")
        print(f"Depth sampler: mu={mu}, sigma={sigma}, lam={lam}")
    else:
        # Check config defaults (if any explicit ones were set via YAML)
        if config.model.depth_sampler_mu is not None or config.model.depth_sampler_sigma is not None:
            mu = config.model.depth_sampler_mu if config.model.depth_sampler_mu is not None else 3.0
            sigma = config.model.depth_sampler_sigma if config.model.depth_sampler_sigma is not None else 0.5
            lam = config.model.depth_sampler_lam if config.model.depth_sampler_lam is not None else 5
            model_kwargs["depth_sampler"] = DepthSampler(mu=mu, sigma=sigma, lam=lam, device="cpu")
            print(f"Depth sampler (config): mu={mu}, sigma={sigma}, lam={lam}")

    if args.early_exit:
        model_kwargs["early_exit"] = True
    if args.exit_threshold is not None:
        model_kwargs["exit_threshold"] = args.exit_threshold
    if args.exit_patience is not None:
        model_kwargs["exit_patience"] = args.exit_patience
    if args.max_r is not None:
        model_kwargs["max_r"] = args.max_r

    if args.prelude_layers is not None:
        model_kwargs["prelude_layers"] = args.prelude_layers
    if args.core_blocks is not None:
        model_kwargs["core_blocks"] = args.core_blocks
    if args.loop_r is not None:
        model_kwargs["loop_r"] = args.loop_r
    if args.coda_layers is not None:
        model_kwargs["coda_layers"] = args.coda_layers
    if getattr(args, "moe_routing", False):
        model_kwargs["moe_routing"] = True
    if getattr(args, "moe_routes", None) is not None:
        model_kwargs["moe_routes"] = args.moe_routes

    # FPRM-specific kwargs
    if args.fprm:
        # CLI defaults are training-tuned (not vendor-matching) for stability:
        #   vendor: fp_thresh=0.1, max_iter=1000, stepsize=1.0, init_std=1.0
        #   CLI:    fp_thresh=1e-4, max_iter=64,  stepsize=0.01,  init_std=0.02
        model_kwargs["fp_thresh"] = args.fp_thresh
        model_kwargs["max_iter"] = args.max_iter
        model_kwargs["max_iter_dist"] = args.training_mode
        model_kwargs["stepsize_decay_eval"] = getattr(config.model, 'stepsize_decay_eval', 0.99)
        model_kwargs["stepsize"] = args.stepsize
        model_kwargs["stepsize_decay"] = args.stepsize_decay
        model_kwargs["decay_patience"] = args.decay_patience
        model_kwargs["init_std"] = args.init_std
        model_kwargs["fixed_init"] = args.fixed_init

    # Model dimension/depth overrides for gridbench
    if args.d_model is not None:
        model_kwargs["d_model"] = args.d_model
    if args.n_layers is not None:
        model_kwargs["n_layers"] = args.n_layers
    if args.encoder_layers is not None:
        model_kwargs["encoder_layers"] = args.encoder_layers
    if args.decoder_layers is not None:
        model_kwargs["decoder_layers"] = args.decoder_layers
    if args.sliding_window is not None:
        model_kwargs["sliding_window"] = args.sliding_window
    if args.readout is not None:
        model_kwargs["readout"] = args.readout

    # Phase 15: Adaptive softmax routing
    if config.model.adaptive_softmax:
        model_kwargs["adaptive_softmax"] = True
        model_kwargs["chunks"] = config.model.chunks

    if args.model == "v0-looped-sandwich" and model_kwargs:
        print(f"Model kwargs: {model_kwargs}")

    # Tokenizer comes from the catalog. Do not keep a second name list here.
    if args.model not in trainable_names():
        raise ValueError(
            f"Model {args.model!r} is not in the catalog. "
            "Add it to m2r/catalog.py before training."
        )
    required = tokenizer_for(args.model)
    if args.tokenizer_type is None:
        args.tokenizer_type = required
        print(f"Tokenizer: auto-selected {required!r} for model {args.model!r}")
    elif args.tokenizer_type != required:
        raise ValueError(
            f"Model {args.model!r} requires {required!r} tokenizer, "
            f"got {args.tokenizer_type!r}. See m2r/catalog.py."
        )

    torch.manual_seed(config.train.seed)
    random.seed(config.train.seed)

    device = torch.device("cpu")

    # ------------------------------------------------------------------
    # Model
    # ------------------------------------------------------------------
    model = build_model(config, args.model, **model_kwargs)
    model = model.to(device)
    stored, trainable = count_params(model)
    # ------------------------------------------------------------------
    # Experiment header — clear summary for data engineers / scientists
    # ------------------------------------------------------------------
    total_steps = config.train.total_tokens // config.train.tokens_per_step
    # Adaptive log_every: cap at total_steps // 4 so short runs still get metrics
    effective_log_every = min(config.train.log_every, max(1, total_steps // 4))

    # Build dataset early so header can show tokenizer info
    dataset = TokenizedDataset(
        seq_length=config.data.sequence_length,
        vocab_size=config.model.vocab_size,
        tokenizer_type=args.tokenizer_type,
        dataset_name=config.data.dataset_name,
        dataset_config=config.data.dataset_config,
        data_source=config.data.data_source,
        data_file=config.data.data_file,
    )

    print("\n" + "=" * 80)
    run_label = args.wandb_run_name or args.model
    print(f"  EXPERIMENT: {run_label}")
    print(f"  Model:      {args.model}  (stored={stored:,} | trainable={trainable:,})")
    print(f"  Data:       {args.data_source}")
    if args.data_file:
        print(f"  Data file:  {args.data_file}")
    print(f"  Dataset:    {config.data.dataset_name} (config={config.data.dataset_config})")
    print(f"  Tokenizer:  {args.tokenizer_type} (vocab={dataset.tokenizer.vocab_size:,})")
    print(f"  Seq len:    {config.data.sequence_length:,}")
    print(f"  Tokens/step: {config.train.tokens_per_step:,}")
    print(f"  Total steps: {total_steps:,}  (total tokens: {config.train.total_tokens:,})")
    print(f"  Log every:   {effective_log_every} steps | Eval every: {config.train.val_every} steps | Snapshot every: {effective_log_every * 2} steps")
    print(f"  Seed:        {config.train.seed}")
    use_amp = args.dtype is not None and args.dtype != "fp32"
    use_cp = args.use_checkpointing
    amp_dtype = torch.bfloat16 if args.dtype == "bf16" else torch.float16
    if use_amp:
        model = model.to(amp_dtype)
        print(f"  Mixed precision: {args.dtype}")
    if use_cp:
        print(f"  Gradient checkpointing: ON")
    print("=" * 80)

    # Make all parameters trainable
    for p in model.parameters():
        p.requires_grad = True

    # ------------------------------------------------------------------
    # Optimizer
    # ------------------------------------------------------------------
    optimizer = torch.optim.AdamW(
        model.parameters(),
        lr=config.optim.lr,
        weight_decay=config.optim.weight_decay,
        betas=(config.optim.beta1, config.optim.beta2),
    )

    # ------------------------------------------------------------------
    # LR scheduler
    # ------------------------------------------------------------------
    scheduler = CosineWarmupScheduler(
        warmup_steps=config.optim.warmup_steps,
        total_steps=total_steps,
        base_lr=config.optim.lr,
    )

    # ------------------------------------------------------------------
    # W&B run
    # ------------------------------------------------------------------
    # Use UTC timestamp + experiment index for unique, sortable run names
    # Slug format: {suite}__{model}__{size}l{d}__{tok}__{seq}__{ts}
    # Example: train__v1__6l256__unicode__1024__20261003_1300
    utc_ts = datetime.now().strftime('%Y%m%d_%H%M')
    exp_idx = getattr(args, 'experiment_idx', None)
    size_tag = f"{config.model.n_layers}l{config.model.d_model}"
    tok_tag = args.tokenizer_type
    seq_tag = str(config.data.sequence_length)
    base_run_name = f"train__{args.model}__{size_tag}__{tok_tag}__{seq_tag}__{utc_ts}"
    run_name = base_run_name if exp_idx is None else f"{base_run_name}-{exp_idx:04d}"

    # Checkpoint slug: includes model, size, tokens, and run name for identification
    tok_tag_abbrev = {"amx_bpe": "bpe", "unicode": "uni"}.get(tok_tag, tok_tag)
    ckpt_slug = f"{args.model}__{size_tag}__{tok_tag_abbrev}__{seq_tag}__{utc_ts}"
    if exp_idx is not None:
        ckpt_slug += f"-{exp_idx:04d}"

    # Effective depth: unique transformations per token (key for self-play benchmaxxing)
    # Sandwich: effective_depth = R * n_layers (loop rounds × layer count)
    # Standard: effective_depth = n_layers (no looping)
    _effective_depth = config.model.n_layers
    _loop_r = getattr(args, "loop_r", None) or model_kwargs.get("loop_r")
    if args.model == "v0-looped-sandwich" and _loop_r:
        _effective_depth = _loop_r * config.model.n_layers

    # Auto-generate unique project name per run when no project specified
    # (falls back to config.train.wandb_project if still None)
    if args.wandb_project is None:
        args.wandb_project = config.train.wandb_project
    # Retry wandb.init on transient network errors (timed out on long grids)
    run = None
    for _attempt in range(3):
        try:
            run = wandb.init(
                project=args.wandb_project,
                name=args.wandb_run_name or run_name,
                config={
                    "model_type": args.model,
                    "stored_params": stored,
                    "trainable_params": trainable,
                    "d_model": config.model.d_model,
                    "n_layers": config.model.n_layers,
                    "loop_r": _loop_r,
                    "effective_depth": _effective_depth,
                    "layer_types": list(config.model.layer_types),
                    "q_heads": config.model.q_heads,
                    "d_head": config.model.d_head,
                    "kv_heads": config.model.kv_heads,
                    "window": config.model.window,
                    "d_state": config.model.d_state,
                    "d_ff": config.model.d_ff,
                    "vocab_size": config.model.vocab_size,  # logged for reference, may differ from actual for V1
                    "act": config.model.act,
                    "adaptive_softmax": config.model.adaptive_softmax,
                    "chunks": config.model.chunks,
                    "learning_rate": config.optim.lr,
                    "min_lr_ratio": config.optim.min_lr_ratio,
                    "warmup_steps": config.optim.warmup_steps,
                    "weight_decay": config.optim.weight_decay,
                    "beta1": config.optim.beta1,
                    "beta2": config.optim.beta2,
                    "grad_clip": config.optim.grad_clip,
                    "sequence_length": config.data.sequence_length,
                    "tokens_per_step": config.train.tokens_per_step,
                    "total_tokens": config.train.total_tokens,
                    "total_steps": total_steps,
                    "seed": config.train.seed,
                    "dtype": config.train.dtype,
                    "tokenizer_type": args.tokenizer_type,
                },
                dir=args.wandb_dir,
                # Use default transport (avoid gRPC service crashes on macOS)
                settings=wandb.Settings(),
            )
            break
        except Exception as exc:
            print(f"W&B init attempt {_attempt+1}/3 failed: {exc}, retrying in 5s...")
            time.sleep(5)
    if run is None:
        print("W&B: all init attempts failed, running offline")
        run = wandb.init(mode="offline", project=args.wandb_project, name=args.wandb_run_name or run_name)

    # ------------------------------------------------------------------
    # Model vocab size (must be before compile warmup)
    # ------------------------------------------------------------------
    model_vocab_size = model.emb.shape[0]
    model_vocab_entropy = math.log(model_vocab_size)
    print(f"Model vocab (actual): {model_vocab_size:,}")
    print(f"Vocab entropy baseline: {model_vocab_entropy:.4f} nats (log({model_vocab_size}))")
    print(f"Loss normalization: enabled (raw / {model_vocab_entropy:.4f})")

    # ------------------------------------------------------------------
    # torch.compile (after model is on device and in train mode)
    # ------------------------------------------------------------------
    if args.compile:
        print("torch.compile: ON (mode=reduce-overhead)")
        model.enable_compile(mode="reduce-overhead")
        # Warmup: run one forward+backward through the compiled path
        warmup_input = torch.randint(0, model_vocab_size, (1, min(1024, config.data.sequence_length)), device=device)
        warmup_target = torch.randint(0, model_vocab_size, (1, min(1024, config.data.sequence_length)), device=device)
        with torch.autocast(device_type="cpu", dtype=amp_dtype) if use_amp else contextlib.nullcontext():
            loss = model.compiled_loss(warmup_input, warmup_target, None, use_checkpointing=use_cp)
            loss.backward()
        print("torch.compile warmup: done")
    else:
        print("torch.compile: OFF")

    # ------------------------------------------------------------------
    # Quiet-STaR-Lite: reasoning mode setup
    # ------------------------------------------------------------------
    reasoning_mode = getattr(args, "reasoning_mode", False)
    THINK_TOKEN = getattr(args, "think_token_id", None)
    THINk_END_TOKEN = getattr(args, "think_end_token_id", None)
    ANSWER_TOKEN = getattr(args, "answer_token_id", None)
    ANSWER_END_TOKEN = getattr(args, "answer_end_token_id", None)

    if reasoning_mode:
        print("=" * 60)
        print("Quiet-STaR-Lite: REASONING MODE ENABLED")
        print("=" * 60)
        print(f"  Thought length: {args.think_min_len}-{args.think_max_len} tokens")
        print(f"  Temperature: {args.think_temperature}")
        print(f"  Top-p: {args.think_top_p}")
        print(f"  REINFORCE baseline: {args.reinforce_baseline} (alpha={args.reinforce_baseline_alpha})")
        print(f"  Advantage clip: {args.reinforce_advantage_clip}")
        print(f"  REINFORCE lambda: {args.reinforce_lambda}")

        # Use separate log interval for reasoning metrics
        reasoning_log_every = args.reasoning_mode_log_every or effective_log_every
        effective_log_every = min(effective_log_every, reasoning_log_every)

        # Initialize REINFORCE baseline state
        reinforce_baseline_value: float | None = None
        reinforce_ema_alpha = args.reinforce_baseline_alpha
    else:
        reasoning_log_every = effective_log_every

    # ------------------------------------------------------------------
    # Timing
    # ------------------------------------------------------------------
    train_start = time.time()

    # ------------------------------------------------------------------
    # Training loop
    # ------------------------------------------------------------------
    best_val_loss = float("inf")
    step = 0
    tokens_seen = 0
    batch_size = 1  # streaming always yields one sequence at a time

    # Tokenizer cache for snapshots
    tk_cache: dict[str, Any] = {}

    # Scaling-law alpha tracking: (tokens_seen, loss) history
    loss_history: list[tuple[int, float]] = []

    # Gradient-overlap tracking: flat running average (EMA)
    _beta_grad = 0.99  # EMA decay for gradient average
    _grad_avg: torch.Tensor | None = None

    try:
        print("Starting training loop...", flush=True)
        dl = create_dataloader(dataset)
        batch_iter = iter(dl)
        for batch in batch_iter:
            input_ids = batch["input_ids"].to(device)  # [1, seq_len]
            labels = batch["labels"].to(device)  # [1, seq_len]
            loss_mask = batch.get("loss_mask", None)  # [1, seq_len] or None
            if loss_mask is not None:
                loss_mask = loss_mask.to(device)

            # DEBUG: Entering loop body — disabled for production runs
            # if step % 10 == 0:
            #     print(f"DEBUG: Entering loop body at step={step}, tokens_seen={tokens_seen}", flush=True)

            # Apply seq_len_cap: truncate if over, then pad to satisfy
            # linear-attention chunk and SWA window constraints.
            # Linear attention: T % C == 0 where C = min(64, max(1, T//2))
            # SWA layers: T % window == 0
            cap = args.seq_len_cap or config.data.sequence_length
            if input_ids.shape[1] > cap:
                input_ids = input_ids[:, :cap]
                labels = labels[:, :cap]
                if loss_mask is not None:
                    loss_mask = loss_mask[:, :cap]

            # Pad to satisfy alignment constraints (linear attention + SWA)
            def _pad_to_fit(x: torch.Tensor) -> tuple[torch.Tensor, int]:
                """Pad tensor to satisfy all layer constraints. Returns (padded, new_length)."""
                T = x.shape[1]
                swa_window = None
                cfg = getattr(model, "c", None)
                if cfg is not None:
                    lt = getattr(cfg, "layer_types", None)
                    if lt is not None:
                        if any("swa" in t for t in lt):
                            swa_window = getattr(cfg, "window", 256)
                while True:
                    C = min(64, max(1, T // 2))
                    if T % C != 0:
                        pad = C - (T % C)
                        x = torch.cat([x, torch.zeros((1, pad), dtype=x.dtype, device=x.device)], dim=1)
                        T = x.shape[1]
                        continue
                    if swa_window is not None and T % swa_window != 0:
                        pad = swa_window - (T % swa_window)
                        x = torch.cat([x, torch.zeros((1, pad), dtype=x.dtype, device=x.device)], dim=1)
                        T = x.shape[1]
                        continue
                    return x, T

            # DEBUG: print shape before padding
            if step < 3:
                print(f"DEBUG step {step}: input_ids shape={input_ids.shape[1]}, "
                      f"model layer_types={getattr(model.c, 'layer_types', None)}, "
                      f"window={getattr(model.c, 'window', None)}", flush=True)

            # Apply padding to input_ids, labels, and loss_mask
            input_ids, _ = _pad_to_fit(input_ids)
            labels, _ = _pad_to_fit(labels)
            if loss_mask is not None:
                loss_mask, _ = _pad_to_fit(loss_mask)

            # ------------------------------------------------------------------
            # Quiet-STaR-Lite: thought generation + REINFORCE
            # ------------------------------------------------------------------
            if reasoning_mode:
                # Build thought+answer sequence using autoregressive generation
                # Structure: <|scx:v1:think|>thought_tokens<|scx:v1:/think|><|scx:v1:answer|>answer_tokens<|scx:v1:/answer|>

                # Step 1: Generate thoughts autoregressively
                think_min = args.think_min_len
                think_max = args.think_max_len
                think_temp = args.think_temperature
                think_top_p = args.think_top_p

                # Get the think/end/answer token IDs from the tokenizer
                tokenizer = dataset.tokenizer
                if hasattr(tokenizer, "token_to_id"):
                    think_token_id = tokenizer.token_to_id("<|scx:v1:think|>")
                    think_end_token_id = tokenizer.token_to_id("<|scx:v1:/think|>")
                    answer_token_id = tokenizer.token_to_id("<|scx:v1:answer|>")
                    answer_end_token_id = tokenizer.token_to_id("<|scx:v1:/answer|>")
                elif hasattr(tokenizer, "convert_token_to_id"):
                    think_token_id = tokenizer.convert_token_to_id("<|scx:v1:think|>")
                    think_end_token_id = tokenizer.convert_token_to_id("<|scx:v1:/think|>")
                    answer_token_id = tokenizer.convert_token_to_id("<|scx:v1:answer|>")
                    answer_end_token_id = tokenizer.convert_token_to_id("<|scx:v1:/answer|>")
                else:
                    # Fallback: assume AMX tokenizer with special token mapping
                    think_token_id = 11
                    think_end_token_id = 12
                    answer_token_id = 13
                    answer_end_token_id = 14

                if any(x is None for x in [think_token_id, think_end_token_id, answer_token_id, answer_end_token_id]):
                    # Tokenizer doesn't have the new tokens — fall back to standard mode
                    reasoning_mode = False
                    print("WARNING: Reasoning tokens not found in tokenizer, falling back to standard mode")
                else:
                    # Build the augmented sequence: input + <|scx:v1:think|>...<|scx:v1:/think|><|scx:v1:answer|>...<|scx:v1:/answer|>
                    with torch.no_grad():
                        # Start with the input sequence + think token
                        generated_ids = input_ids.clone()

                        # Generate thought tokens (4-16 tokens)
                        think_tokens = [think_token_id]
                        for _ in range(think_max):
                            # Apply seq_len_cap BEFORE forward pass to prevent OOB
                            cap = args.seq_len_cap or config.data.sequence_length
                            if generated_ids.shape[1] >= cap:
                                break  # Stop generating, we've hit the cap
                            # Sample next token
                            hidden = model.body(generated_ids, None)  # [1, L, D]
                            logits = model.tied_logits(hidden)  # [1, L, V]

                            # Get logits for the last position
                            last_logits = logits[0, -1, :] / think_temp

                            # Top-p sampling
                            probs = torch.softmax(last_logits, dim=-1)
                            sorted_probs, sorted_indices = torch.sort(probs, descending=True)
                            cum_probs = torch.cumsum(sorted_probs, dim=-1)
                            cutoff_idx = torch.searchsorted(cum_probs, think_top_p, right=True)
                            top_p_indices = sorted_indices[:cutoff_idx + 1]
                            top_p_probs = probs[top_p_indices]
                            top_p_probs = top_p_probs / top_p_probs.sum()

                            next_token = torch.multinomial(top_p_probs, 1).item()
                            think_tokens.append(next_token)

                            # Stop if we hit the think-end token
                            if next_token == think_end_token_id:
                                break

                            # Stop if we reached the max thought length
                            if len(think_tokens) >= think_max:
                                break

                        # Append thought tokens to the sequence
                        think_tensor = torch.tensor([think_tokens], dtype=torch.long, device=device)
                        generated_ids = torch.cat([generated_ids, think_tensor], dim=1)

                        # Append answer token
                        answer_start = torch.tensor([[answer_token_id]], dtype=torch.long, device=device)
                        generated_ids = torch.cat([generated_ids, answer_start], dim=1)

                        # Generate answer tokens (until end of sequence or answer-end token)
                        max_total_len = input_ids.shape[1] + think_max + 1 + 64  # generous answer budget
                        while generated_ids.shape[1] < max_total_len:
                            # Apply seq_len_cap BEFORE forward pass to prevent OOB
                            cap = args.seq_len_cap or config.data.sequence_length
                            if generated_ids.shape[1] >= cap:
                                break  # Stop generating, we've hit the cap
                            hidden = model.body(generated_ids, None)
                            logits = model.tied_logits(hidden)
                            # No temperature scaling: argmax is invariant to scaling,
                            # and answer generation uses greedy decoding.
                            last_logits = logits[0, -1, :]

                            # Simple argmax for answer generation (deterministic)
                            next_token = last_logits.argmax(dim=-1).item()
                            if next_token == answer_end_token_id:
                                break

                            next_tok_tensor = torch.tensor([[next_token]], dtype=torch.long, device=device)
                            generated_ids = torch.cat([generated_ids, next_tok_tensor], dim=1)

                            if generated_ids.shape[1] >= max_total_len - 1:
                                break

                        # Append answer-end token
                        answer_end_tensor = torch.tensor([[answer_end_token_id]], dtype=torch.long, device=device)
                        generated_ids = torch.cat([generated_ids, answer_end_tensor], dim=1)

                        # Apply seq_len_cap to the generated sequence before loss computation
                        # (already enforced in the loop, but keep for safety)
                        cap = args.seq_len_cap or config.data.sequence_length
                        if generated_ids.shape[1] > cap:
                            generated_ids = generated_ids[:, :cap]

                        # Pad truncated sequence to satisfy alignment constraints
                        # (truncation to cap may leave T not divisible by chunk/window)
                        def _pad_seq(x: torch.Tensor) -> torch.Tensor:
                            T = x.shape[1]
                            swa_window = None
                            cfg = getattr(model, "c", None)
                            if cfg is not None:
                                lt = getattr(cfg, "layer_types", None)
                                if lt is not None and any("swa" in t for t in lt):
                                    swa_window = getattr(cfg, "window", 256)
                            while True:
                                C = min(64, max(1, T // 2))
                                if T % C != 0:
                                    pad = C - (T % C)
                                    x = torch.cat(
                                        [x, torch.zeros((1, pad), dtype=x.dtype, device=x.device)],
                                        dim=1,
                                    )
                                    T = x.shape[1]
                                    continue
                                if swa_window is not None and T % swa_window != 0:
                                    pad = swa_window - (T % swa_window)
                                    x = torch.cat(
                                        [x, torch.zeros((1, pad), dtype=x.dtype, device=x.device)],
                                        dim=1,
                                    )
                                    T = x.shape[1]
                                    continue
                                return x

                        generated_ids = _pad_seq(generated_ids)

                        # Now we have the full augmented sequence in generated_ids
                        # Split into thought portion and answer portion for loss computation

                    # Find token positions
                    think_start_pos = input_ids.shape[1]  # right after input
                    think_end_pos = think_start_pos + len(think_tokens)  # after thought tokens

                    # Answer starts after the think-end token, at answer_token position
                    answer_start_pos = think_end_pos  # includes <|answer|> token
                    answer_end_pos = generated_ids.shape[1] - 1  # before <|/answer|>

                    # Prepare inputs and labels for the full sequence
                    # Input: all tokens except last, Labels: all tokens except first
                    # Slice, then pad the sliced tensor ([:, :-1] drops 1 token,
                    # so the result may no longer be a multiple of chunk/window).
                    augmented_input = generated_ids[:, :-1].contiguous()
                    augmented_labels = generated_ids[:, 1:].contiguous()
                    augmented_input = _pad_seq(augmented_input)
                    augmented_labels = _pad_seq(augmented_labels)

                    # Build graded mask: 0 for input prompt tokens, 1 for thought+answer tokens
                    # graded[i] corresponds to position i in generated_ids.
                    # model.loss() flattens the mask to 1D and applies it to log-probs.
                    graded = torch.zeros(1, generated_ids.shape[1], device=device)
                    graded[0, think_start_pos:answer_end_pos] = 1.0
                    graded = graded.flatten()  # [T]

                    # Compute loss over the FULL sequence (thought + answer), excluding input prompt
                    optimizer.zero_grad()

                    if use_amp:
                        with torch.autocast(device_type="cpu", dtype=amp_dtype):
                            # augmented_input = generated_ids[:, :-1] then padded.
                            # graded[0:T-1] covers the unpadded portion (positions 0..T-2 in gen_ids).
                            # Padded positions get mask=0 (don't grade padding tokens).
                            orig_len = generated_ids.shape[1] - 1  # T-1 (after the slice)
                            full_mask = torch.cat([
                                graded[:orig_len],
                                torch.zeros(augmented_input.shape[1] - orig_len, device=device),
                            ]).contiguous()
                            loss = model.loss(
                                augmented_input, augmented_labels, None,
                                loss_mask=full_mask, use_checkpointing=use_cp,
                            )

                        # Also compute answer-only loss for REINFORCE advantage
                        with torch.autocast(device_type="cpu", dtype=amp_dtype):
                            answer_input = generated_ids[:, answer_start_pos:answer_end_pos].contiguous()
                            answer_label = generated_ids[:, answer_start_pos + 1:answer_end_pos + 1].contiguous()
                            if answer_input.shape[1] > 0:
                                # graded_answer covers answer_label positions (shifted by +1)
                                graded_answer = graded[
                                    answer_start_pos + 1:answer_end_pos + 1
                                ].contiguous()
                                answer_loss = model.loss(
                                    answer_input, answer_label, None,
                                    loss_mask=graded_answer, use_checkpointing=use_cp,
                                )
                            else:
                                answer_loss = torch.tensor(0.0, device=device)
                    else:
                        orig_len = generated_ids.shape[1] - 1  # T-1 (after the slice)
                        full_mask = torch.cat([
                            graded[:orig_len],
                            torch.zeros(augmented_input.shape[1] - orig_len, device=device),
                        ]).contiguous()
                        loss = model.loss(
                            augmented_input, augmented_labels, None,
                            loss_mask=full_mask, use_checkpointing=use_cp,
                        )

                        answer_input = generated_ids[:, answer_start_pos:answer_end_pos].contiguous()
                        answer_label = generated_ids[:, answer_start_pos + 1:answer_end_pos + 1].contiguous()
                        if answer_input.shape[1] > 0:
                            # graded_answer covers answer_label positions (shifted by +1)
                            graded_answer = graded[
                                answer_start_pos + 1:answer_end_pos + 1
                            ].contiguous()
                            answer_loss = model.loss(
                                answer_input, answer_label, None,
                                loss_mask=graded_answer, use_checkpointing=use_cp,
                            )
                        else:
                            answer_loss = torch.tensor(0.0, device=device)

                    # Compute REINFORCE advantage
                    # Advantage = (answer_loss - baseline) — negative because lower loss = better
                    # We want to UPWEIGHT thoughts that lead to LOWER answer loss
                    advantage = -(answer_loss.item() - model_vocab_entropy)

                    # Update baseline
                    if reinforce_baseline_value is None:
                        reinforce_baseline_value = answer_loss.item()
                    else:
                        alpha = reinforce_ema_alpha
                        reinforce_baseline_value = alpha * reinforce_baseline_value + (1 - alpha) * answer_loss.item()

                    # Clip advantage
                    advantage = max(-args.reinforce_advantage_clip, min(args.reinforce_advantage_clip, advantage))

                    # Use the full-sequence loss (computed above) as the training loss.
                    # It already covers thought + answer positions and has a valid
                    # autograd graph through the model body.
                    #
                    # Compute think/answer losses separately for logging only.
                    # Guard against empty sequences: if the input is empty, keep the
                    # full-sequence loss as-is rather than combining zero-tensors
                    # that lack requires_grad.
                    think_loss = None
                    answer_loss_logged = None
                    think_input = generated_ids[:, think_start_pos:think_end_pos - 1].contiguous()
                    think_label = generated_ids[:, think_start_pos + 1:think_end_pos].contiguous()
                    if think_input.shape[1] > 0:
                        think_loss = model.loss(think_input, think_label, None, use_checkpointing=use_cp)

                    if answer_input.shape[1] > 0:
                        answer_loss_logged = answer_loss.item()

                    # Keep the full-sequence loss for backprop (it already covers
                    # thought + answer and has a valid gradient graph).
                    total_loss = loss

                    # Log reasoning metrics
                    wandb.log({
                        "reasoning/think_loss": think_loss.item() if think_loss is not None else 0.0,
                        "reasoning/answer_loss": answer_loss_logged if answer_loss_logged is not None else 0.0,
                        "reasoning/advantage": advantage,
                        "reasoning/reinforce_weight": 1.0,
                        "reasoning/think_length": len(think_tokens) - 2 if len(think_tokens) > 2 else 0,
                        "reasoning/answer_length": answer_end_pos - answer_start_pos,
                        "reasoning/baseline_value": reinforce_baseline_value,
                        "reasoning/total_loss": total_loss.item(),
                    }, step=step)

                    # Use total_loss for backprop
                    loss = total_loss

            else:
                # Standard training. Position i scores token i+1.
                optimizer.zero_grad()
                idx, tgt, graded = align_next_token(
                    input_ids,
                    labels,
                    loss_mask,
                    last_position_only=scores_last_position(model),
                )

                def _compiled_next_token_loss():
                    hidden = model._compiled_logits(model, idx, None)
                    h = hidden.reshape(-1, config.model.d_model)
                    t = tgt.reshape(-1)
                    w = graded.reshape(-1).to(h.dtype)
                    total = h.new_zeros(())
                    for i in range(0, h.shape[0], 512):
                        z = h[i: i + 512] @ model.emb.t()
                        if model.logit_bias is not None:
                            z = z + model.logit_bias
                        nll = -F.log_softmax(z.float(), -1).gather(
                            1, t[i: i + 512, None],
                        )[:, 0]
                        total = total + (nll * w[i: i + 512]).sum()
                    return total / w.sum().clamp(min=1.0)

                if use_amp:
                    with torch.autocast(device_type="cpu", dtype=amp_dtype):
                        if args.compile and hasattr(model, "_compiled_logits"):
                            loss = _compiled_next_token_loss()
                        else:
                            loss = model.loss(
                                idx, tgt, None,
                                loss_mask=graded,
                                use_checkpointing=use_cp,
                            )
                else:
                    if args.compile and hasattr(model, "_compiled_logits"):
                        loss = _compiled_next_token_loss()
                    else:
                        loss = model.loss(
                            idx, tgt, None,
                            loss_mask=graded,
                            use_checkpointing=use_cp,
                        )

            # Backward pass
            loss.backward()

            # Gradient clipping
            if config.optim.grad_clip > 0:
                torch.nn.utils.clip_grad_norm_(
                    model.parameters(), config.optim.grad_clip
                )

            # Step
            lr = scheduler.get_lr(step)
            for param_group in optimizer.param_groups:
                param_group["lr"] = lr
            optimizer.step()

            # Gradient-overlap tracking (self-play reward proxy)
            # Compute dot product of current gradient with running average.
            # High overlap = data segment aligned with recent parameter movement.
            grad_norm_sq = 0.0
            grad_dot_avg = 0.0
            has_grad = False
            with torch.no_grad():
                params = [p for p in model.parameters() if p.grad is not None]
                if len(params) > 0:
                    # Build flat current gradient vector
                    curr_flat = torch.cat([p.grad.flatten() for p in params])
                    grad_norm_sq = curr_flat.norm().item() ** 2
                    has_grad = True
                    if _grad_avg is not None:
                        grad_dot_avg = torch.dot(curr_flat, _grad_avg).item()
                    # Update running average (exponential moving average)
                    if _grad_avg is None:
                        _grad_avg = curr_flat.clone()
                    else:
                        _grad_avg = _beta_grad * _grad_avg + (1 - _beta_grad) * curr_flat

            # Normalize overlap: <g, avg> / (||g|| * ||avg||) -> cosine similarity
            _avg_norm_sq = _grad_avg.norm().item() ** 2 if _grad_avg is not None else 0.0
            _grad_norm_sqrt = grad_norm_sq ** 0.5 if has_grad else 0.0
            _avg_norm_sqrt = _avg_norm_sq ** 0.5 if _avg_norm_sq > 0 else 0.0
            if _grad_norm_sqrt > 1e-12 and _avg_norm_sqrt > 1e-12:
                grad_overlap = grad_dot_avg / (_grad_norm_sqrt * _avg_norm_sqrt)
            else:
                grad_overlap = 0.0

            # Logging
            if step % effective_log_every == 0:
                elapsed = time.time() - train_start
                tok_per_sec = tokens_seen / elapsed if elapsed > 0 else 0

                # Per-step gradient stats
                grad_norm = 0.0
                for p in model.parameters():
                    if p.grad is not None:
                        grad_norm += p.grad.norm().item() ** 2
                grad_norm = grad_norm ** 0.5

                # Normalized loss: fraction of vocab entropy (0=perfect, 1=random)
                normalized_loss = loss.item() / model_vocab_entropy

                # 4-axis metrics (from wiki/concepts/four-axis-benchmarking.md)
                # Axis 3: L3 cache pressure — actual training dtype model size in MB
                # bf16 = 2 bytes/param, fp32 = 4 bytes/param
                l3_mb = stored * (2 if args.dtype == "bf16" or args.bf16 else 4) / (1024.0 ** 2)

                # Axis 4: Efficiency ratio — throughput per unit loss reduction (tok/s ÷ loss)
                efficiency_ratio = tok_per_sec / loss.item() if loss.item() > 0 else 0.0

                # Scale-law alpha tracking: update history and compute exponent
                loss_history.append((tokens_seen, loss.item()))
                alpha = compute_alpha(loss_history, window=50)

                wandb.log({
                    "loss": loss.item(),
                    "normalized_loss": normalized_loss,
                    "lr": lr,
                    "tokens_seen": tokens_seen,
                    "step": step,
                    "throughput_tok_s": tok_per_sec,
                    "grad_norm": grad_norm,
                    "grad_overlap": grad_overlap,
                    "elapsed_s": elapsed,
                    "alpha": alpha,
                    # 4-axis metrics
                    "l3_mb": l3_mb,
                    "efficiency_ratio": efficiency_ratio,
                }, step=step)

                print(
                    f"Step {step:>8d} | "
                    f"Loss {loss.item():.4f} ({normalized_loss:.3f} norm) | "
                    f"LR {lr:.6e} | "
                    f"Toks {tokens_seen:>12d} | "
                    f"{tok_per_sec:.0f} tok/s | "
                    f"Gnorm {grad_norm:.4f} | "
                    f"Elapsed {elapsed:.0f}s",
                    flush=True,
                )

                # Model I/O snapshots: show full input/target/prediction with special tokens visible
                # Only call full_io_snapshot at logging intervals to avoid expensive forward pass every step
                if step % effective_log_every == 0:
                    # For 2D-body models and looped models (RLT, Coconut, FPRM, Lotus, Codi,
                    # SimCoT, Composition, Sandwich), body() is O(T×R) per token where R is
                    # loop iterations. Generating 64 tokens would be extremely slow on CPU.
                    # Limit to 4 tokens for these models; enough for inspection.
                    _name = type(model).__name__
                    _is_slow = any(_k in _name for _k in [
                        "RLTModel", "CoconutModel", "FPRMModel", "LotusModel",
                        "CodiModel", "SimCoTModel", "CompositionModel", "SandwichModel",
                    ])
                    _snap_tokens = 16 if _is_slow else 64
                    _snap_result = full_io_snapshot(
                        model,
                        input_ids,
                        labels,
                        dataset.tokenizer,
                        device=device,
                        max_new_tokens=_snap_tokens,
                        tokenizer_type=args.tokenizer_type,
                        tokenizer_cache=tk_cache,
                        reasoning_mode=reasoning_mode,
                        think_temp=getattr(args, "think_temperature", 0.7),
                        think_top_p=getattr(args, "think_top_p", 0.95),
                        return_latency=True,
                    )
                    if isinstance(_snap_result, tuple):
                        snapshot_str, _snap_latency, _snap_tok_s, _snap_actual_gen = _snap_result
                    else:
                        snapshot_str = _snap_result
                        _snap_latency = None
                        _snap_tok_s = None
                        _snap_actual_gen = None

                    if step % max(1, effective_log_every * 2) == 0:
                        print(f"\n  {'─' * 76}", flush=True)
                        print(f"  I/O SNAPSHOT — step {step}  |  tokens_seen={tokens_seen:,}", flush=True)
                        print(f"  {'─' * 76}", flush=True)
                        print(snapshot_str, flush=True)
                        print(f"  {'─' * 76}", flush=True)
                        print(flush=True)

            # Validation + ICL probes (runs independently of logging interval)
            if step > 0 and step % config.train.val_every == 0:
                val_loss = evaluate(
                    model, dataset, config,
                    config.train.val_tokens, device,
                )
                wandb.log({"val_loss": val_loss}, step=step)
                print(f"  Val loss: {val_loss:.4f} (best: {best_val_loss:.4f})")

                # ICL capability probes (only on validation steps)
                icl_results = icl_probes(model, config, device)
                wandb.log(icl_results, step=step)
                acc = icl_results.get("icl_accuracy", 0)
                sacc = icl_results.get("icl_sum_accuracy", 0)
                print(f"  ICL probes: reverse_acc={acc:.3f}, sum_acc={sacc:.3f}")

                # Inference metrics to W&B (reuse snapshot if available, else run one)
                _slat = _stoks = _sagen = None
                if '_snap_latency' in dir() and _snap_latency is not None:
                    _sagen_tok_s = (_snap_actual_gen / _snap_latency) if (_snap_actual_gen and _snap_latency > 0) else None
                else:
                    # Run a lightweight snapshot just for wandb logging
                    _is_slow = any(_k in type(model).__name__ for _k in [
                        "RLTModel", "CoconutModel", "FPRMModel", "LotusModel",
                        "CodiModel", "SimCoTModel", "CompositionModel", "SandwichModel",
                    ])
                    _wbtoks = 16 if _is_slow else 64
                    _wb_snap = full_io_snapshot(
                        model, input_ids, labels, dataset.tokenizer, device=device,
                        max_new_tokens=_wbtoks,
                        tokenizer_type=args.tokenizer_type, tokenizer_cache=tk_cache,
                        reasoning_mode=reasoning_mode,
                        think_temp=getattr(args, "think_temperature", 0.7),
                        think_top_p=getattr(args, "think_top_p", 0.95),
                        return_latency=True,
                    )
                    if isinstance(_wb_snap, tuple):
                        _slat, _stoks, _sagen = _wb_snap[1], _wb_snap[2], _wb_snap[3]
                    else:
                        _slat, _stoks, _sagen = None, None, None
                    _sagen_tok_s = (_sagen / _slat) if (_sagen and _slat and _slat > 0) else None

                # 5-axis composite score (from INFERENCE_BENCHMARK.md):
                #   geometric mean of training throughput × inference speed
                #   = (throughput_tok_s × inference_tok_s) ^ 0.5
                # This is the same formula as select_fastest.py for ranking experiments.
                _train_tok_s = max(1, tok_per_sec)
                _infer_tok_s = _stoks if _stoks else 1
                _five_axis = (_train_tok_s * _infer_tok_s) ** 0.5

                wandb.log({
                    # Existing 4-axis metrics (also logged per-step at line ~2460)
                    "throughput_tok_s": tok_per_sec,
                    "loss": loss.item(),
                    "l3_mb": l3_mb,
                    "efficiency_ratio": efficiency_ratio,
                    # Inference (5th axis)
                    "inference_latency_s": _slat if '_slat' in dir() else None,
                    "inference_tok_s": _stoks if '_stoks' in dir() else None,
                    "inference_actual_gen_count": _sagen if '_sagen' in dir() else None,
                    "inference_actual_gen_tok_s": _sagen_tok_s,
                    # Composite
                    "five_axis_score": _five_axis,
                    # Scale-law alpha (bonus)
                    "alpha": alpha,
                }, step=step)
                if '_slat' in dir() and _slat:
                    print(f"  Inference: {_slat:.3f}s ({_stoks:.1f} tok/s, {_sagen or 0} gen, {_sagen_tok_s:.1f} actual tok/s)")
                    print(f"  5-axis score: {_five_axis:.0f} (train={_train_tok_s:.0f} tok/s × infer={_infer_tok_s:.1f} tok/s)^0.5")

                if val_loss < best_val_loss:
                    best_val_loss = val_loss
                    # Save checkpoint
                    ckpt_path = Path(args.ckpt_dir) / f"best_{ckpt_slug}.pt"
                    ckpt_path.parent.mkdir(parents=True, exist_ok=True)
                    torch.save({
                        "step": step,
                        "model_state": model.state_dict(),
                        "optimizer_state": optimizer.state_dict(),
                        "config": config.to_dict(),
                        "best_val_loss": best_val_loss,
                        "tokens_seen": tokens_seen,
                        "run_name": run_name,
                    }, str(ckpt_path))
                    print(f"  New best checkpoint saved to {ckpt_path}")

                # Regular checkpointing
                if step > 0 and step % config.train.ckpt_every == 0:
                    ckpt_path = Path(args.ckpt_dir) / f"ckpt_{ckpt_slug}__step{step:07d}.pt"
                    ckpt_path.parent.mkdir(parents=True, exist_ok=True)
                    torch.save({
                        "step": step,
                        "model_state": model.state_dict(),
                        "optimizer_state": optimizer.state_dict(),
                        "config": config.to_dict(),
                        "best_val_loss": best_val_loss,
                        "tokens_seen": tokens_seen,
                        "run_name": run_name,
                    }, str(ckpt_path))
                    print(f"  Checkpoint saved: {ckpt_path}")

            # Step advance (always, not just on validation)
            step += 1
            tokens_seen += config.train.tokens_per_step

            # Termination
            if tokens_seen >= config.train.total_tokens:
                print(f"Reached target tokens ({tokens_seen:,}). Stopping.")
                break

    except KeyboardInterrupt:
        print(f"\nInterrupted at step {step}, tokens_seen={tokens_seen:,}")
    except Exception as exc:
        import traceback
        print(f"\nFATAL ERROR at step {step}, tokens_seen={tokens_seen:,}: {exc}", flush=True)
        traceback.print_exc()
        raise

    # ------------------------------------------------------------------
    # Final
    # ------------------------------------------------------------------
    final_ckpt = Path(args.ckpt_dir) / f"final_{ckpt_slug}.pt"
    final_ckpt.parent.mkdir(parents=True, exist_ok=True)
    torch.save({
        "step": step,
        "model_state": model.state_dict(),
        "optimizer_state": optimizer.state_dict(),
        "config": config.to_dict(),
        "best_val_loss": best_val_loss,
        "tokens_seen": tokens_seen,
        "run_name": run_name,
    }, str(final_ckpt))
    print(f"Final checkpoint: {final_ckpt}")

    # ------------------------------------------------------------------
    # W&B: log inference metrics from the last snapshot (if available)
    # ------------------------------------------------------------------
    if '_snap_latency' in dir() and _snap_latency is not None:
        _snap_actual_gen_tok_s = (_snap_actual_gen / _snap_latency) if (_snap_actual_gen and _snap_latency > 0) else None
        wandb.log({
            "inference_latency_s": _snap_latency,
            "inference_tok_s": _snap_tok_s,
            "inference_actual_gen_count": _snap_actual_gen if '_snap_actual_gen' in dir() else None,
            "inference_actual_gen_tok_s": _snap_actual_gen_tok_s,
        })
        print(f"\n  Inference (from snapshot): {_snap_latency}s ({_snap_tok_s:.1f} tok/s requested, {_snap_actual_gen or 0} tokens actually generated)", flush=True)

    run.finish()

    # ------------------------------------------------------------------
    # Metrics JSON — machine-readable summary for grid aggregation
    # ------------------------------------------------------------------
    elapsed_total = time.time() - train_start
    tok_per_sec = tokens_seen / elapsed_total if elapsed_total > 0 else 0.0
    _loss_val = 0.0
    try:
        _loss_val = loss.item()
    except Exception:
        pass
    final_loss = _loss_val
    l3_mb = stored * (2 if args.dtype == "bf16" or args.bf16 else 4) / (1024.0 ** 2)
    efficiency_ratio = tok_per_sec / final_loss if final_loss > 0 else 0.0

    run_slug = args.wandb_run_name or ckpt_slug
    metrics = {
        "run_slug": run_slug,
        "status": "success",
        "throughput_tok_s": round(tok_per_sec, 1),
        "loss": round(final_loss, 6),
        "params": stored,
        "trainable_params": trainable,
        "l3_mb": round(l3_mb, 2),
        "efficiency_ratio": round(efficiency_ratio, 1),
        "duration_s": round(elapsed_total, 1),
        "tokens_seen": tokens_seen,
        "steps": step,
        "best_val_loss": round(best_val_loss, 6) if best_val_loss < float("inf") else None,
        "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "run_name": run_name,
        "ckpt_slug": ckpt_slug,
        # Full experiment config (for select_fastest.py to reconstruct YAML)
        "model": args.model,
        "tokenizer_type": args.tokenizer_type,
        "d_model": config.model.d_model,
        "n_layers": config.model.n_layers,
        "layer_types": list(config.model.layer_types),
        "window": config.model.window,
        "d_ff": config.model.d_ff,
        "d_state": config.model.d_state,
        "act": config.model.act,
        "lr": config.optim.lr,
        "warmup": config.optim.warmup_steps,
        "weight_decay": config.optim.weight_decay,
        "grad_clip": config.optim.grad_clip,
        "seq_len": config.data.sequence_length,
        "tokens_per_step": config.train.tokens_per_step,
        "total_tokens": config.train.total_tokens,
        "dtype": args.dtype,
        "use_checkpointing": args.use_checkpointing,
        "compile": args.compile,
        "data_source": config.data.data_source,
        "data_file": config.data.data_file,
        "dataset_name": config.data.dataset_name,
        "dataset_config": config.data.dataset_config,
        # Inference metrics from last snapshot (None if no snapshot ran)
        "inference_latency_s": _snap_latency if '_snap_latency' in dir() else None,
        "inference_tok_s": _snap_tok_s if '_snap_tok_s' in dir() else None,
        "inference_actual_gen_count": _snap_actual_gen if '_snap_actual_gen' in dir() else None,
    }

    # Write metrics JSON next to W&B output dir (or cwd/wandb/)
    metrics_dir = Path(args.wandb_dir) if args.wandb_dir else Path("wandb-data")
    _write_metrics(metrics, metrics_dir)

    print("\n" + "=" * 80)
    print(f"  EXPERIMENT COMPLETE: {run_slug}")
    print(f"  Status: SUCCESS")
    print(f"  Steps: {step} | Tokens: {tokens_seen:,} | Best val_loss: {best_val_loss:.4f}")
    print(f"  Throughput: {tok_per_sec:.0f} tok/s | Loss: {final_loss:.4f}")
    print(f"  Params: {stored:,} | L3: {l3_mb:.1f} MB")
    print(f"  Final checkpoint: {final_ckpt}")
    print("=" * 80 + "\n")


def _write_metrics(metrics: dict, metrics_dir: Path) -> None:
    """Write training metrics to a JSON file.

    Parameters
    ----------
    metrics : dict
        Metrics dict with keys: run_slug, total_tokens, total_steps,
        elapsed_seconds, throughput_tok_per_sec, avg_loss, params,
        l3_bytes, l3_mib, efficiency.
    metrics_dir : Path
        Directory to write the JSON file into.
    """
    import json as _json
    metrics_dir.mkdir(parents=True, exist_ok=True)
    metrics_path = metrics_dir / f"metrics-{metrics['run_slug']}.json"
    with open(metrics_path, "w") as _f:
        _json.dump(metrics, _f, indent=2)
    print(f"Metrics written: {metrics_path}")


# ---------------------------------------------------------------------------
# CLI entrypoint
# ---------------------------------------------------------------------------

def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="M2R training loop")
    p.add_argument(
        "--model", type=str, default="v1",
        choices=list(trainable_names()),
        help="Model variant (default: v1)",
    )
    p.add_argument("--lr", type=float, default=None, help="Override learning rate")
    p.add_argument("--warmup", type=int, default=None, help="Override warmup steps")
    p.add_argument("--weight-decay", type=float, default=None)
    p.add_argument("--grad-clip", type=float, default=None)
    p.add_argument("--total-tokens", type=int, default=None)
    p.add_argument("--tokens-per-step", type=int, default=None)
    p.add_argument("--wandb-project", type=str, default=None)
    p.add_argument("--wandb-run-name", type=str, default=None)
    p.add_argument("--wandb-entity", type=str, default=None)
    p.add_argument("--wandb-dir", type=str, default=None,
                    help="Directory for local W&B run files (default: ./wandb)")
    p.add_argument("--ckpt-dir", type=str, default="checkpoints")
    p.add_argument("--seq-len", type=int, default=None, help="Override sequence length (default: config value)")
    p.add_argument(
        "--tokenizer-type",
        type=str,
        default=None,
        choices=["amx_bpe", "bpe", "unicode"],
        help="Tokenizer type: 'amx_bpe' (AMX vendor 16k ByteLevel BPE, default for v0), 'bpe' (HF tokenizer), or 'unicode' (default for v1)",
    )
    p.add_argument("--data-source", type=str, default=None,
                   choices=["huggingface", "mathcamps", "local", "arithmetic"],
                   help="Data source: 'huggingface' (default), 'mathcamps', 'local', or 'arithmetic'.")
    p.add_argument("--dataset-name", type=str, default=None,
                   help="HuggingFace dataset repo (default: config value).")
    p.add_argument("--dataset-config", type=str, default=None,
                   help="Dataset config name (e.g. 'math', 'general_knowledge').")
    p.add_argument("--data-file", type=str, default=None,
                   help="Local parquet file path when data_source='local'.")
    p.add_argument("--log-every", type=int, default=None,
                   help="Log metrics every N steps (default: config.train.log_every)")
    p.add_argument("--eval-every", type=int, default=None,
                   help="Run full evaluation every N steps (default: config.train.val_every)")
    p.add_argument(
        "--dtype",
        type=str,
        default=None,
        choices=["bf16", "fp32", "fp16"],
        help="Training dtype (default: bf16). fp16 may produce NaN on this CPU/PyTorch build.",
    )
    p.add_argument(
        "--use-checkpointing",
        action="store_true",
        default=False,
        help="Enable gradient checkpointing in Model.body() to save activation memory.",
    )
    p.add_argument("--seq-len-cap", type=int, default=None,
                   help="Cap sequence length to max tokens (truncates longer sequences).")
    p.add_argument(
        "--compile",
        action="store_true",
        default=False,
        help="Enable torch.compile (mode=reduce-overhead) for the model forward pass.",
    )
    p.add_argument(
        "--dff",
        type=int,
        default=None,
        help="Override d_ff for ablation (e.g. 640→256). Defaults to config value.",
    )
    p.add_argument(
        "--window",
        type=int,
        default=None,
        help="Override SWA window size. Defaults to config value (256).",
    )
    p.add_argument(
        "--d-model",
        type=int,
        default=None,
        help="Override d_model. Defaults to config value (256).",
    )
    p.add_argument(
        "--n-layers",
        type=int,
        default=None,
        help="Override n_layers. Defaults to config value (6).",
    )
    p.add_argument(
        "--encoder-layers",
        type=int,
        default=None,
        help="Override encoder_layers for RLT models. Defaults to n_layers // 2.",
    )
    p.add_argument(
        "--decoder-layers",
        type=int,
        default=None,
        help="Override decoder_layers for RLT models. Defaults to n_layers - encoder_layers.",
    )
    p.add_argument(
        "--readout",
        type=str,
        default=None,
        choices=["tied", "factorized"],
        help="Readout mode: 'tied' (default) or 'factorized' (separate head).",
    )
    p.add_argument(
        "--sliding-window",
        type=int,
        default=None,
        help="Override sliding_window for RLT models. Defaults to config value (32).",
    )
    p.add_argument(
        "--d-state",
        type=int,
        default=None,
        help="Override d_state for v1/v2 models. Defaults to config value (64).",
    )
    p.add_argument(
        "--act",
        type=str,
        default=None,
        help="Override activation for v1/v2 models (relu2, silu, gelu, relu). Defaults to config value.",
    )
    p.add_argument(
        "--layer-types",
        type=str,
        default=None,
        help="Override layer types for v1 models as comma-separated list (e.g. banded_swa,vectorized_lin). Defaults to config value.",
    )
    p.add_argument(
        "--bf16",
        action="store_true",
        default=False,
        help="Alias for --dtype=bf16 mixed precision training.",
    )
    p.add_argument(
        "--wandb-offline",
        action="store_true",
        default=False,
        help="Skip W&B authentication (set WANDB_MODE=offline).",
    )
    # Phase 15: Adaptive softmax + closed vocab
    p.add_argument(
        "--adaptive-softmax",
        action="store_true",
        default=False,
        help="Enable adaptive softmax (factorized head) instead of full softmax.",
    )
    # Phase 4: Randomized training depth
    p.add_argument(
        "--depth-mu",
        type=float,
        default=None,
        help="Log-normal μ for depth sampling (None → uniform). Default 3.0 ≈ mean R≈20.",
    )
    p.add_argument(
        "--depth-sigma",
        type=float,
        default=None,
        help="Log-normal σ for depth sampling (None → uniform). Default 0.5.",
    )
    p.add_argument(
        "--depth-lambda",
        type=int,
        default=None,
        help="Poisson λ for depth sampling floor (None → pure log-normal). Default 5.",
    )
    p.add_argument(
        "--early-exit",
        action="store_true",
        default=False,
        help="Enable adaptive early exit based on hidden-state convergence.",
    )
    p.add_argument(
        "--exit-threshold",
        type=float,
        default=None,
        help="Step-size convergence threshold for early exit (default: 1e-4).",
    )
    p.add_argument(
        "--exit-patience",
        type=int,
        default=None,
        help="Consecutive steps below threshold to exit (default: 2).",
    )
    p.add_argument(
        "--max-r",
        type=int,
        default=None,
        help="Maximum R when using depth sampling (default: 64).",
    )
    p.add_argument(
        "--prelude-layers",
        type=int,
        default=None,
        help="Sandwich prelude SWA layers (default 2). Ignored unless --model=v0-looped-sandwich.",
    )
    p.add_argument(
        "--core-blocks",
        type=int,
        default=None,
        help="Sandwich unique core SWA blocks (default 4). Ignored unless --model=v0-looped-sandwich.",
    )
    p.add_argument(
        "--loop-r",
        type=int,
        default=None,
        help="Sandwich core loop rounds R (default 4). Ignored unless --model=v0-looped-sandwich.",
    )
    p.add_argument(
        "--coda-layers",
        type=int,
        default=None,
        help="Sandwich coda SWA layers (default 2). Ignored unless --model=v0-looped-sandwich.",
    )
    p.add_argument(
        "--moe-routing",
        action="store_true",
        help="Enable MoR per-token depth routing on sandwich LoopBlock.",
    )
    p.add_argument(
        "--moe-routes",
        type=int,
        default=None,
        help="MoR depth levels (1..4). Default 4 when --moe-routing is set.",
    )
    p.add_argument(
        "--coconut",
        action="store_true",
        default=False,
        help="Use Coconut latent-token looping model (v0-coconut).",
    )
    p.add_argument(
        "--latent-tokens",
        type=int,
        default=4,
        help="Number of latent tokens for Coconut model (default 4).",
    )
    # FPRM: Fixed-Point Reasoning Model
    p.add_argument(
        "--fprm",
        action="store_true",
        default=False,
        help="Use FPRM fixed-point adaptive halting model.",
    )
    p.add_argument(
        "--max-iter",
        type=int,
        default=64,
        help="FPRM max iteration cap (default 64).",
    )
    p.add_argument(
        "--fp-thresh",
        type=float,
        default=1e-4,
        help="FPRM convergence threshold (default 1e-4).",
    )
    p.add_argument(
        "--training-mode",
        type=str,
        default="det",
        choices=["det", "gamma", "expon"],
        help="FPRM training mode: det (deterministic), gamma (stochastic), expon (exponential decay). Default: det.",
    )
    p.add_argument(
        "--stepsize",
        type=float,
        default=0.01,
        help="FPRM initial stepsize (default 0.01).",
    )
    p.add_argument(
        "--stepsize-decay",
        type=float,
        default=0.99,
        help="FPRM stepsize decay per iteration (default 0.99).",
    )
    p.add_argument(
        "--decay-patience",
        type=int,
        default=3,
        help="FPRM patience for decay-based halting (default 3).",
    )
    p.add_argument(
        "--init-std",
        type=float,
        default=0.02,
        help="FPRM initialization std (default 0.02).",
    )
    p.add_argument(
        "--fixed-init",
        action="store_true",
        default=False,
        help="Use fixed (non-random) init for FPRM.",
    )
    # Quiet-STaR-Lite: reasoning-mode thought generation + REINFORCE
    p.add_argument(
        "--reasoning-mode",
        action="store_true",
        default=False,
        help="Enable Quiet-STaR-Lite: generate <|scx:v1:think|>thought<|scx:v1:/think|><|scx:v1:answer|>answer<|scx:v1:/answer|> sequences and apply REINFORCE advantage upweighting for thoughts that improve answer likelihood.",
    )
    p.add_argument(
        "--think-min-len",
        type=int,
        default=4,
        help="Minimum thought length in tokens (default 4).",
    )
    p.add_argument(
        "--think-max-len",
        type=int,
        default=256,
        help="Maximum thought length in tokens (default 256).",
    )
    p.add_argument(
        "--think-temperature",
        type=float,
        default=1.0,
        help="Sampling temperature for thought generation (default 1.0).",
    )
    p.add_argument(
        "--think-top-p",
        type=float,
        default=0.95,
        help="Nucleus sampling top-p for thought generation (default 0.95).",
    )
    p.add_argument(
        "--reinforce-baseline",
        type=str,
        default="ema",
        choices=["none", "ema", "running"],
        help="REINFORCE baseline type: 'none' (no baseline), 'ema' (exponential moving average), 'running' (per-step running average). Default: ema.",
    )
    p.add_argument(
        "--reinforce-baseline-alpha",
        type=float,
        default=0.99,
        help="EMA decay for REINFORCE baseline (default 0.99).",
    )
    p.add_argument(
        "--reinforce-advantage-clip",
        type=float,
        default=2.0,
        help="Clip REINFORCE advantage to [-value, +value] (default 2.0).",
    )
    p.add_argument(
        "--reinforce-lambda",
        type=float,
        default=1.0,
        help="REINFORCE loss weight multiplier (default 1.0).",
    )
    p.add_argument(
        "--reasoning-mode-log-every",
        type=int,
        default=None,
        help="Log reasoning metrics every N steps. Overrides --log-every for reasoning mode.",
    )
    p.add_argument(
        "--training-method",
        type=str,
        default="standard",
        choices=["standard", "tpt", "quiet-star", "grpo", "critic-free"],
        help="Training method: 'standard' (supervised), 'tpt' (Think-Prune-Train), "
             "'quiet-star' (generate only for uncertain), 'grpo' (Group Relative Policy Optimization), "
             "'critic-free' (GRPO-like without critic model).",
    )
    return p.parse_args()


# ---------------------------------------------------------------------------
# Training method factory
# ---------------------------------------------------------------------------


def _make_trainer(
    training_method: str,
    model: torch.nn.Module,
    tokenizer: Any,
    num_traces_per_problem: int = 8,
    device: str = "cpu",
) -> Any:
    """Create the appropriate trainer based on training_method."""
    if training_method == "standard":
        return None  # Standard supervised training, no special trainer

    if training_method == "tpt":
        trainer = TPTTrainer(model=model, tokenizer=tokenizer, num_traces_per_problem=num_traces_per_problem)
        trainer.dataset = None
        return trainer

    if training_method == "quiet-star":
        trainer = QuietStarTrainer(model=model, tokenizer=tokenizer, seed=42)
        trainer.dataset = None
        return trainer

    if training_method == "grpo":
        trainer = GRPOTrainer(
            model=model,
            tokenizer=tokenizer,
            num_traces_per_problem=num_traces_per_problem,
            gamma=0.99,
            clip_epsilon=0.2,
            beta=0.1,
        )
        return trainer

    if training_method == "critic-free":
        trainer = CriticFreeRLTrainer(
            model=model,
            tokenizer=tokenizer,
            num_traces_per_problem=num_traces_per_problem,
            gamma=0.99,
            clip_epsilon=0.2,
            beta=0.1,
        )
        return trainer

    raise ValueError(f"Unknown training method: {training_method}")


if __name__ == "__main__":
    train_start = time.time()
    args = parse_args()

    # If using a non-standard training method, we need minimal setup
    if args.training_method != "standard":
        # Import tokenizer for the trainer
        from m2r.data.tokenizer import UnicodeTokenizer
        tok = UnicodeTokenizer()
        model_vocab = tok.max_id + 1 if hasattr(tok, 'max_id') else 256

        # Create a minimal model for training method training
        from m2r.model.rlt_model import RLTModel
        from m2r.config import ModelConfig
        mini_cfg = ModelConfig(
            d_model=64, n_layers=2, layer_types=("swa", "swa"),
            vocab_size=model_vocab, q_heads=2, d_head=32,
            kv_heads=1, d_ff=128, rms_eps=1e-6, logit_bias="none",
        )
        model = RLTModel(mini_cfg, encoder_layers=2, decoder_layers=2)
        device = "cpu"
        lr = getattr(args, "lr", 1e-4) or 1e-4
        steps = getattr(args, "steps", 10) or 10

        trainer = _make_trainer(
            training_method=args.training_method,
            model=model,
            tokenizer=tok,
            device=device,
        )

        # Use a small sample for training method demos
        problems = [
            "What is 2 + 3?",
            "What is 5 + 5?",
        ]
        answers = ["5", "10"]

        if args.training_method in ("tpt", "quiet-star"):
            model = trainer.train_iteration(model, problems, answers, steps=steps, lr=lr, device=device)
        elif args.training_method in ("grpo", "critic-free"):
            metrics = trainer.train_step(problems, answers, steps=steps, lr=lr, device=device)
            print(f"RL metrics: {metrics}")
        else:
            print(f"Training method '{args.training_method}' does not have a demo")
    else:
        train(args)
