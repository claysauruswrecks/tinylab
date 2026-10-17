"""CLI override application and model kwargs assembly.

Contains ``apply_cli_overrides()`` for applying CLI arguments to the
Config object, and ``assemble_model_kwargs()`` for building the
``model_kwargs`` dict passed to ``build_model()``.
"""
from __future__ import annotations

import argparse
import os

from m2r.config import Config, ModelConfig
from m2r.model.depth_sampler import DepthSampler


def apply_cli_overrides(args: argparse.Namespace, config: Config) -> None:
    """Apply CLI overrides to the Config object.

    Uses object.__setattr__ because Config is frozen (Pydantic frozen=True).
    """
    if args.log_every is not None:
        object.__setattr__(config.train, 'log_every', args.log_every)
    if args.eval_every is not None:
        object.__setattr__(config.train, 'val_every', args.eval_every)
    if args.lr is not None:
        object.__setattr__(config.optim, 'lr', args.lr)
    if args.warmup is not None:
        object.__setattr__(config.optim, 'warmup_steps', args.warmup)
    if args.weight_decay is not None:
        object.__setattr__(config.optim, 'weight_decay', args.weight_decay)
    if args.grad_clip is not None:
        object.__setattr__(config.optim, 'grad_clip', args.grad_clip)
    if args.total_tokens is not None:
        object.__setattr__(config.train, 'total_tokens', args.total_tokens)
    if args.tokens_per_step is not None:
        object.__setattr__(config.train, 'tokens_per_step', args.tokens_per_step)
    if args.wandb_project is not None:
        object.__setattr__(config.train, 'wandb_project', args.wandb_project)
    if args.wandb_entity is not None:
        object.__setattr__(config.train, 'wandb_entity', args.wandb_entity)
    if args.seq_len is not None:
        object.__setattr__(config.data, 'sequence_length', args.seq_len)
    if args.data_source is not None:
        object.__setattr__(config.data, 'data_source', args.data_source)
    if args.dataset_name is not None:
        object.__setattr__(config.data, 'dataset_name', args.dataset_name)
    if args.dataset_config is not None:
        object.__setattr__(config.data, 'dataset_config', args.dataset_config)
    if args.data_file is not None:
        object.__setattr__(config.data, 'data_file', args.data_file)
    if args.dff is not None:
        object.__setattr__(config.model, 'd_ff_override', args.dff)
        object.__setattr__(config.model, 'd_ff', args.dff)
        print(f"d_ff override: {args.dff} (params: {config.model.stored_params():,})")
    if args.window is not None:
        object.__setattr__(config.model, 'window', args.window)
        print(f"SWA window override: {args.window}")
    if args.d_model is not None:
        object.__setattr__(config.model, 'd_model', args.d_model)
        print(f"d_model override: {args.d_model}")
    if args.n_layers is not None:
        object.__setattr__(config.model, 'n_layers', args.n_layers)
        print(f"n_layers override: {args.n_layers}")
    if args.encoder_layers is not None:
        print(f"encoder_layers override: {args.encoder_layers}")
    if args.decoder_layers is not None:
        print(f"decoder_layers override: {args.decoder_layers}")
    if args.readout is not None:
        object.__setattr__(config.model, 'readout', args.readout)
        print(f"readout override: {args.readout}")
    if args.sliding_window is not None:
        print(f"sliding_window override: {args.sliding_window}")
    if args.d_state is not None:
        object.__setattr__(config.model, 'd_state', args.d_state)
        print(f"d_state override: {args.d_state}")
    if args.act is not None:
        object.__setattr__(config.model, 'act', args.act)
        print(f"act override: {args.act}")
    if args.layer_types is not None:
        object.__setattr__(config.model, 'layer_types', tuple(args.layer_types.split(",")))
        print(f"layer_types override: {config.model.layer_types}")
    if args.bf16:
        args.dtype = "bf16"
    if args.wandb_offline:
        os.environ["WANDB_MODE"] = "offline"
    if args.adaptive_softmax:
        object.__setattr__(config.model, 'adaptive_softmax', True)
        print(f"Adaptive softmax: enabled (chunks={config.model.chunks})")


def assemble_model_kwargs(args: argparse.Namespace, config: Config) -> dict:
    """Build the model_kwargs dict from CLI args and config.

    Returns a dict of keyword arguments to pass to ``build_model()``.
    """
    model_kwargs: dict = {}

    # Phase 4: Randomized training depth — build sampler from CLI args
    if args.depth_mu is not None or args.depth_sigma is not None:
        mu = args.depth_mu if args.depth_mu is not None else 3.0
        sigma = args.depth_sigma if args.depth_sigma is not None else 0.5
        lam = args.depth_lambda if args.depth_lambda is not None else 5
        model_kwargs["depth_sampler"] = DepthSampler(mu=mu, sigma=sigma, lam=lam, device="cpu")
        print(f"Depth sampler: mu={mu}, sigma={sigma}, lam={lam}")
    else:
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

    return model_kwargs
