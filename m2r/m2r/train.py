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
from datetime import datetime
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

# Set threading constraints BEFORE torch imports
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
        wandb.login(key=key, anonymous="allow")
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
from m2r.data.dataset import TokenizedDataset, create_dataloader  # noqa: E402


def build_model(config: Config, model_type: str, **kwargs) -> torch.nn.Module:
    """Instantiate the requested model (v0 or v1)."""
    depth_sampler = kwargs.get("depth_sampler")
    early_exit = kwargs.get("early_exit", False)
    exit_threshold = kwargs.get("exit_threshold", 1e-4)
    exit_patience = kwargs.get("exit_patience", 2)
    max_r = kwargs.get("max_r", 64)
    if model_type == "v0":
        return Model(config.model)
    elif model_type == "v1":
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
        # If vocab_size is 131072 (BPE AMX), V1 shouldn't use it — fall back
        # to V1's own default of 16384 (Unicode). Only keep AMX vocab if
        # it was explicitly set via config (not just the default).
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
    elif model_type == "v2":
        # V2: all LinearAttentionBlock layers, same config as V0
        return V2Model(config.model)
    elif model_type == "hybrid":
        # Hybrid: 3 SWA + 3 LinearAttentionBlock, follows V0 interface
        return HybridModel(config.model)
    elif model_type == "v0-allswa":
        # V0 all-SWA: replace all lin layers with swa to test lin layer value
        cfg = ModelConfig(**vars(config.model))
        cfg.layer_types = tuple("swa" for _ in range(cfg.n_layers))
        print(f"All-SWA layer_types: {cfg.layer_types}")
        return Model(cfg)
    elif model_type == "v0-allswa-4l":
        # V0 all-SWA with only 4 layers: faster throughput, tests if fewer layers lose convergence
        cfg = ModelConfig(**vars(config.model))
        cfg.layer_types = tuple("swa" for _ in range(4))
        cfg.n_layers = 4
        print(f"All-SWA 4-layer: {cfg.layer_types}")
        return Model(cfg)
    elif model_type == "v0-allswa-3l":
        # V0 all-SWA with only 3 layers: maximum throughput test
        cfg = ModelConfig(**vars(config.model))
        cfg.layer_types = tuple("swa" for _ in range(3))
        cfg.n_layers = 3
        print(f"All-SWA 3-layer: {cfg.layer_types}")
        return Model(cfg)
    elif model_type == "v0-allswa-2l":
        # V0 all-SWA with only 2 layers: max throughput test
        cfg = ModelConfig(**vars(config.model))
        cfg.layer_types = tuple("swa" for _ in range(2))
        cfg.n_layers = 2
        print(f"All-SWA 2-layer: {cfg.layer_types}")
        return Model(cfg)
    elif model_type == "v0-allswa-2l-d128":
        # V0 all-SWA with 2 layers + d_model=128: tiny model max throughput
        cfg = ModelConfig(**vars(config.model))
        cfg.layer_types = tuple("swa" for _ in range(2))
        cfg.n_layers = 2
        cfg.d_model = 128
        cfg.d_ff = 512
        print(f"All-SWA 2-layer d128: {cfg.layer_types}, d_model={cfg.d_model}")
        return Model(cfg)
    elif model_type == "v0-allswa-2l-f1024":
        # V0 all-SWA with 2 layers + wider MLP: tests if wider MLP boosts convergence
        cfg = ModelConfig(**vars(config.model))
        cfg.layer_types = tuple("swa" for _ in range(2))
        cfg.n_layers = 2
        cfg.d_ff = 1024
        print(f"All-SWA 2-layer dff=1024: {cfg.layer_types}, dff={cfg.d_ff}")
        return Model(cfg)
    elif model_type == "v0-allswa-2l-w128":
        # V0 all-SWA with 2 layers + smaller window: less attention compute per layer
        cfg = ModelConfig(**vars(config.model))
        cfg.layer_types = tuple("swa" for _ in range(2))
        cfg.n_layers = 2
        cfg.window = 128
        print(f"All-SWA 2-layer window=128: {cfg.layer_types}, window={cfg.window}")
        return Model(cfg)
    elif model_type == "v0-d192":
        # V0 baseline with d_model=192: faster throughput, tests smaller dims
        cfg = ModelConfig(**vars(config.model))
        cfg.d_model = 192
        cfg.d_ff = 512  # scale proportionally
        print(f"V0 d_model=192: {cfg.layer_types}, d_model={cfg.d_model}")
        return Model(cfg)
    elif model_type == "v0-allswa-2l-w64":
        # V0 all-SWA with 2 layers + tiny window: max SDPA speed
        cfg = ModelConfig(**vars(config.model))
        cfg.layer_types = tuple("swa" for _ in range(2))
        cfg.n_layers = 2
        cfg.window = 64
        print(f"All-SWA 2-layer window=64: {cfg.layer_types}, window={cfg.window}")
        return Model(cfg)
    elif model_type == "v0-allswa-2l-w128-f1024":
        # V0 all-SWA with 2 layers + wider MLP + tighter window: combo test
        cfg = ModelConfig(**vars(config.model))
        cfg.layer_types = tuple("swa" for _ in range(2))
        cfg.n_layers = 2
        cfg.window = 128
        cfg.d_ff = 1024
        print(f"All-SWA 2-layer w128+f1024: {cfg.layer_types}, w={cfg.window}, dff={cfg.d_ff}")
        return Model(cfg)
    elif model_type == "v0-looped-sandwich":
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
    elif model_type == "v0-allswa-3l-w128":
        # V0 all-SWA with 3 layers + tighter window: middle ground
        cfg = ModelConfig(**vars(config.model))
        cfg.layer_types = tuple("swa" for _ in range(3))
        cfg.n_layers = 3
        cfg.window = 128
        print(f"All-SWA 3-layer window=128: {cfg.layer_types}, window={cfg.window}")
        return Model(cfg)
    elif model_type == "v0-allswa-6l-d192":
        # V0 all-SWA full depth with smaller d_model
        cfg = ModelConfig(**vars(config.model))
        cfg.layer_types = tuple("swa" for _ in range(6))
        cfg.n_layers = 6
        cfg.d_model = 192
        cfg.d_ff = 512
        print(f"All-SWA 6-layer d192: {cfg.layer_types}, d_model={cfg.d_model}")
        return Model(cfg)
    elif model_type == "v0-allswa-2l-d192":
        # V0 all-SWA 2 layers with d_model=192: faster than 256, better than 128
        cfg = ModelConfig(**vars(config.model))
        cfg.layer_types = tuple("swa" for _ in range(2))
        cfg.n_layers = 2
        cfg.d_model = 192
        print(f"All-SWA 2-layer d192: {cfg.layer_types}, d_model={cfg.d_model}")
        return Model(cfg)
    elif model_type == "v0-allswa-1l":
        # V0 all-SWA single layer: minimum viable model
        cfg = ModelConfig(**vars(config.model))
        cfg.layer_types = tuple("swa" for _ in range(1))
        cfg.n_layers = 1
        print(f"All-SWA 1-layer: {cfg.layer_types}")
        return Model(cfg)
    else:
        raise ValueError(f"Unknown model type: {model_type}")


def count_params(model: torch.nn.Module) -> tuple[int, int]:
    """Return (stored_params, trainable_params)."""
    total = sum(p.numel() for p in model.parameters())
    trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
    return total, trainable


# ---------------------------------------------------------------------------
# LR scheduler
# ---------------------------------------------------------------------------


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
        # For Unicode tokenizer: byte IDs start at reserved_offset
        reserved_offset = 0  # computed per-tokenizer below
        for st in special_tokens:
            special_id_candidates[st] = set()

    if tokenizer_type == "amx_bpe":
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
        logits = model.tied_logits(hidden)  # [1, T, V]

    model.train()

    vocab_size = logits.shape[-1]

    # Sample every seq_len//2 positions (half the sequence)
    seq_len = input_ids.shape[1]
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
            else:
                # Unicode: byte-level decoding
                if tok_id == 0:
                    tok_str = "NUL"
                elif tok_id >= 11:
                    byte_val = tok_id - 11
                    if 32 <= byte_val <= 126:
                        tok_str = chr(byte_val)
                    else:
                        tok_str = f"\\x{byte_val:02x}"
                else:
                    # Special token ID (0-10)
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
    """Run validation: compute full_loss on val_tokens of data."""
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
        idx = seq[None, :seq_len]  # [1, seq_len]
        tgt = seq[None, 1:seq_len + 1]  # [1, seq_len]

        loss = model.full_loss(idx, tgt, mask)
        total_loss += loss.item() * idx.shape[1]
        count += idx.shape[1]

    model.train()
    return total_loss / max(count, 1)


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
    if args.bf16:
        args.dtype = "bf16"
    if args.wandb_offline:
        os.environ["WANDB_MODE"] = "offline"

    # Phase 4: Randomized training depth — build sampler from CLI args
    phase4_kwargs: dict[str, object] = {}
    if args.depth_mu is not None or args.depth_sigma is not None:
        mu = args.depth_mu if args.depth_mu is not None else 3.0
        sigma = args.depth_sigma if args.depth_sigma is not None else 0.5
        lam = args.depth_lambda if args.depth_lambda is not None else 5
        phase4_kwargs["depth_sampler"] = DepthSampler(mu=mu, sigma=sigma, lam=lam, device="cpu")
        print(f"Depth sampler: mu={mu}, sigma={sigma}, lam={lam}")
    else:
        # Check config defaults (if any explicit ones were set via YAML)
        if config.model.depth_sampler_mu is not None or config.model.depth_sampler_sigma is not None:
            mu = config.model.depth_sampler_mu if config.model.depth_sampler_mu is not None else 3.0
            sigma = config.model.depth_sampler_sigma if config.model.depth_sampler_sigma is not None else 0.5
            lam = config.model.depth_sampler_lam if config.model.depth_sampler_lam is not None else 5
            phase4_kwargs["depth_sampler"] = DepthSampler(mu=mu, sigma=sigma, lam=lam, device="cpu")
            print(f"Depth sampler (config): mu={mu}, sigma={sigma}, lam={lam}")

    if args.early_exit:
        phase4_kwargs["early_exit"] = True
    if args.exit_threshold is not None:
        phase4_kwargs["exit_threshold"] = args.exit_threshold
    if args.exit_patience is not None:
        phase4_kwargs["exit_patience"] = args.exit_patience
    if args.max_r is not None:
        phase4_kwargs["max_r"] = args.max_r

    if args.prelude_layers is not None:
        phase4_kwargs["prelude_layers"] = args.prelude_layers
    if args.core_blocks is not None:
        phase4_kwargs["core_blocks"] = args.core_blocks
    if args.loop_r is not None:
        phase4_kwargs["loop_r"] = args.loop_r
    if args.coda_layers is not None:
        phase4_kwargs["coda_layers"] = args.coda_layers

    if args.model == "v0-looped-sandwich" and phase4_kwargs:
        print(f"Phase 4 kwargs: {phase4_kwargs}")

    # Auto-select tokenizer: V0 uses AMX vendor tokenizer, V1 uses Unicode
    if args.tokenizer_type is None:
        if args.model == "v0":
            args.tokenizer_type = "amx_bpe"
            print("Tokenizer: auto-selected 'amx_bpe' (AMX vendor 16k ByteLevel BPE)")
        else:
            args.tokenizer_type = "unicode"
            print("Tokenizer: auto-selected 'unicode' (built-in byte-level)")

    torch.manual_seed(config.train.seed)
    random.seed(config.train.seed)

    device = torch.device("cpu")

    # ------------------------------------------------------------------
    # Model
    # ------------------------------------------------------------------
    model = build_model(config, args.model, **phase4_kwargs)
    model = model.to(device)
    stored, trainable = count_params(model)
    print(f"Model: {args.model} | stored={stored:,} | trainable={trainable:,}")

    # Make all parameters trainable
    for p in model.parameters():
        p.requires_grad = True

    # ------------------------------------------------------------------
    # Mixed precision / gradient checkpointing setup
    # ------------------------------------------------------------------
    use_amp = args.dtype is not None and args.dtype != "fp32"
    amp_dtype = torch.bfloat16 if args.dtype == "bf16" else torch.float16
    use_cp = args.use_checkpointing

    if use_amp:
        model = model.to(amp_dtype)
        print(f"Mixed precision: {args.dtype} weights, fp32 optimizer state")
    if use_cp:
        print("Gradient checkpointing: ON (activation memory savings ~1693MB at seq=16384)")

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
    total_steps = config.train.total_tokens // config.train.tokens_per_step
    scheduler = CosineWarmupScheduler(
        warmup_steps=config.optim.warmup_steps,
        total_steps=total_steps,
        base_lr=config.optim.lr,
    )

    # ------------------------------------------------------------------
    # Dataset
    # ------------------------------------------------------------------
    dataset = TokenizedDataset(
        seq_length=config.data.sequence_length,
        vocab_size=config.model.vocab_size,
        tokenizer_type=args.tokenizer_type,
        dataset_name=config.data.dataset_name,
        dataset_config=config.data.dataset_config,
        data_source=config.data.data_source,
        data_file=config.data.data_file,
    )
    print(f"Model vocab (actual): {model.emb.shape[0]:,}")
    print(f"Tokenizer vocab: {dataset.tokenizer.vocab_size:,}")
    print(f"Sequence length: {config.data.sequence_length:,}")
    print(f"Tokens per step: {config.train.tokens_per_step:,}")
    print(f"Total steps: {total_steps:,}")

    # ------------------------------------------------------------------
    # W&B run
    # ------------------------------------------------------------------
    run_name = f"{args.model}-{datetime.now().strftime('%Y%m%d-%H%M')}"
    run = wandb.init(
        project=args.wandb_project or config.train.wandb_project,
        name=args.wandb_run_name or run_name,
        config={
            "model_type": args.model,
            "stored_params": stored,
            "trainable_params": trainable,
            "d_model": config.model.d_model,
            "n_layers": config.model.n_layers,
            "layer_types": list(config.model.layer_types),
            "q_heads": config.model.q_heads,
            "d_head": config.model.d_head,
            "kv_heads": config.model.kv_heads,
            "window": config.model.window,
            "d_state": config.model.d_state,
            "d_ff": config.model.d_ff,
            "vocab_size": config.model.vocab_size,  # logged for reference, may differ from actual for V1
            "act": config.model.act,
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
        # Use gRPC transport to avoid W&B service thread crashes
        settings=wandb.Settings(x_service_transport="grpc"),
    )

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

    try:
        print("Starting training loop...", flush=True)
        dl = create_dataloader(dataset)
        for batch in dl:
            input_ids = batch["input_ids"].to(device)  # [1, seq_len]
            labels = batch["labels"].to(device)  # [1, seq_len]

            # Apply seq_len_cap: truncate sequences that exceed max length
            if args.seq_len_cap is not None:
                cap = args.seq_len_cap
                if input_ids.shape[1] > cap:
                    input_ids = input_ids[:, :cap]
                    labels = labels[:, :cap]

            # Forward pass — use compiled path when available
            optimizer.zero_grad()

            if use_amp:
                with torch.autocast(device_type="cpu", dtype=amp_dtype):
                    if args.compile and hasattr(model, "_compiled_logits"):
                        # Compiled path: body + tied_logits in one graph
                        logits = model._compiled_logits(model, input_ids, None)
                        h = logits.reshape(-1, config.model.d_model)
                        t = labels.reshape(-1)
                        loss = 0.0
                        for i in range(0, h.shape[0], 512):
                            z = h[i: i + 512] @ model.emb.t()
                            if model.logit_bias is not None:
                                z = z + model.logit_bias
                            loss += -F.log_softmax(z.float(), -1).gather(1, t[i: i + 512, None])[:, 0].sum()
                        loss = loss / max(t.numel(), 1)
                    else:
                        loss = model.full_loss(input_ids, labels, None, use_checkpointing=use_cp)
            else:
                if args.compile and hasattr(model, "_compiled_logits"):
                    logits = model._compiled_logits(model, input_ids, None)
                    h = logits.reshape(-1, config.model.d_model)
                    t = labels.reshape(-1)
                    loss = 0.0
                    for i in range(0, h.shape[0], 512):
                        z = h[i: i + 512] @ model.emb.t()
                        if model.logit_bias is not None:
                            z = z + model.logit_bias
                        loss += -F.log_softmax(z.float(), -1).gather(1, t[i: i + 512, None])[:, 0].sum()
                    loss = loss / max(t.numel(), 1)
                else:
                    loss = model.full_loss(input_ids, labels, None, use_checkpointing=use_cp)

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

            # Logging
            if step % config.train.log_every == 0:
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

                wandb.log({
                    "loss": loss.item(),
                    "normalized_loss": normalized_loss,
                    "lr": lr,
                    "tokens_seen": tokens_seen,
                    "step": step,
                    "throughput_tok_s": tok_per_sec,
                    "grad_norm": grad_norm,
                    "elapsed_s": elapsed,
                }, step=step)

                print(
                    f"Step {step:>8d} | "
                    f"Loss {loss.item():.4f} ({normalized_loss:.3f} norm) | "
                    f"LR {lr:.6e} | "
                    f"Toks {tokens_seen:>12d} | "
                    f"{tok_per_sec:.0f} tok/s | "
                    f"Gnorm {grad_norm:.4f} | "
                    f"Elapsed {elapsed:.0f}s"
                )

                # Model I/O snapshots: show what the model predicts
                # Build special tokens list for highlighting
                special_tok_list = []
                if hasattr(dataset.tokenizer, "special_tokens"):
                    special_tok_list = dataset.tokenizer.special_tokens
                    if not special_tok_list:
                        special_tok_list = []

                model_snapshot = top_k_samples(
                    model,
                    input_ids,
                    tokenizer_name_or_path=config.data.tokenizer,
                    top_k=5,
                    tokenizer_cache=tk_cache,
                    tokenizer_type=args.tokenizer_type,
                    special_tokens=special_tok_list,
                )
                snapshot_str = "\n".join(model_snapshot)
                wandb.log({
                    "model_samples": wandb.Table(
                        columns=["step", "top_k_predictions"],
                        data=[[str(step), s] for s in model_snapshot],
                    ),
                }, step=step)

                if step % (config.train.log_every * 20) == 0:
                    print(f"\n  === Model Snapshot (step {step}) ===")
                    print(snapshot_str)
                    print()

            # Validation
            if step > 0 and step % config.train.val_every == 0:
                val_loss = evaluate(
                    model, dataset, config,
                    config.train.val_tokens, device,
                )
                wandb.log({"val_loss": val_loss}, step=step)
                print(f"  Val loss: {val_loss:.4f} (best: {best_val_loss:.4f})")

                if val_loss < best_val_loss:
                    best_val_loss = val_loss
                    # Save checkpoint
                    ckpt_path = Path(args.ckpt_dir) / f"best_{args.model}.pt"
                    ckpt_path.parent.mkdir(parents=True, exist_ok=True)
                    torch.save({
                        "step": step,
                        "model_state": model.state_dict(),
                        "optimizer_state": optimizer.state_dict(),
                        "config": config.to_dict(),
                        "best_val_loss": best_val_loss,
                    }, str(ckpt_path))
                    print(f"  New best checkpoint saved to {ckpt_path}")

            # Regular checkpointing
            if step > 0 and step % config.train.ckpt_every == 0:
                ckpt_path = Path(args.ckpt_dir) / f"checkpoint_{step}.pt"
                ckpt_path.parent.mkdir(parents=True, exist_ok=True)
                torch.save({
                    "step": step,
                    "model_state": model.state_dict(),
                    "optimizer_state": optimizer.state_dict(),
                    "config": config.to_dict(),
                    "best_val_loss": best_val_loss,
                }, str(ckpt_path))
                print(f"  Checkpoint saved: {ckpt_path}")

            step += 1
            tokens_seen += config.train.tokens_per_step

            # Termination
            if tokens_seen >= config.train.total_tokens:
                print(f"Reached target tokens ({tokens_seen:,}). Stopping.")
                break

    except KeyboardInterrupt:
        print(f"\nInterrupted at step {step}, tokens_seen={tokens_seen:,}")

    # ------------------------------------------------------------------
    # Final
    # ------------------------------------------------------------------
    final_ckpt = Path(args.ckpt_dir) / f"final_{args.model}.pt"
    final_ckpt.parent.mkdir(parents=True, exist_ok=True)
    torch.save({
        "step": step,
        "model_state": model.state_dict(),
        "optimizer_state": optimizer.state_dict(),
        "config": config.to_dict(),
        "best_val_loss": best_val_loss,
        "tokens_seen": tokens_seen,
    }, str(final_ckpt))
    print(f"Final checkpoint: {final_ckpt}")

    run.finish()
    print(f"Done. {step} steps, {tokens_seen:,} tokens, best val_loss={best_val_loss:.4f}")


# ---------------------------------------------------------------------------
# CLI entrypoint
# ---------------------------------------------------------------------------

def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="M2R training loop")
    p.add_argument(
        "--model", type=str, default="v1",
        choices=["v0", "v1", "v2", "hybrid", "v0-allswa", "v0-allswa-4l", "v0-allswa-3l", "v0-allswa-2l", "v0-allswa-2l-d128", "v0-allswa-2l-f1024", "v0-allswa-2l-w128", "v0-d192", "v0-allswa-2l-w64", "v0-allswa-2l-w128-f1024", "v0-allswa-3l-w128", "v0-allswa-6l-d192", "v0-allswa-2l-d192", "v0-allswa-1l", "v0-looped-sandwich"],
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
                   choices=["huggingface", "mathcamps", "local"],
                   help="Data source: 'huggingface' (default), 'mathcamps', or 'local'.")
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
    return p.parse_args()


if __name__ == "__main__":
    train_start = time.time()
    args = parse_args()
    train(args)
