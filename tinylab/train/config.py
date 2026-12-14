"""CLI override application and model kwargs assembly.

Contains ``apply_cli_overrides()`` for applying CLI arguments to the
Config object, and ``assemble_model_kwargs()`` for building the
``model_kwargs`` dict passed to ``build_model()``.
"""

from __future__ import annotations

import argparse
import os
import warnings

from ..config import Config
from ..model.depth_sampler import DepthSampler
from .model_kwargs_struct import ModelKwargs


def apply_cli_overrides(args: argparse.Namespace, config: Config) -> None:
    """Apply CLI overrides to the Config object.

    Uses object.__setattr__ because Config is frozen (Pydantic frozen=True).
    """
    if args.log_every is not None:
        object.__setattr__(config.train, "log_every", args.log_every)
    if args.eval_every is not None:
        object.__setattr__(config.train, "val_every", args.eval_every)
    if args.lr is not None:
        object.__setattr__(config.optim, "lr", args.lr)
    if args.warmup is not None:
        object.__setattr__(config.optim, "warmup_steps", args.warmup)
    if args.weight_decay is not None:
        object.__setattr__(config.optim, "weight_decay", args.weight_decay)
    if args.grad_clip is not None:
        object.__setattr__(config.optim, "grad_clip", args.grad_clip)
    if args.min_tok_s is not None:
        object.__setattr__(config.train, "min_tok_s", args.min_tok_s)
    if args.throughput_sample_every is not None:
        object.__setattr__(config.train, "throughput_sample_every", args.throughput_sample_every)
    if args.total_tokens is not None:
        object.__setattr__(config.train, "total_tokens", args.total_tokens)
    if args.tokens_per_step is not None:
        object.__setattr__(config.train, "tokens_per_step", args.tokens_per_step)
    if args.batch_size is not None:
        object.__setattr__(config.data, "batch_size", args.batch_size)
    if args.wandb_project is not None:
        object.__setattr__(config.train, "wandb_project", args.wandb_project)
    if args.wandb_entity is not None:
        object.__setattr__(config.train, "wandb_entity", args.wandb_entity)
    if args.seq_len is not None:
        object.__setattr__(config.data, "sequence_length", args.seq_len)
    if args.data_source is not None:
        object.__setattr__(config.data, "data_source", args.data_source)
    if args.dataset_name is not None:
        object.__setattr__(config.data, "dataset_name", args.dataset_name)
    if args.dataset_config is not None:
        object.__setattr__(config.data, "dataset_config", args.dataset_config)
    if args.data_file is not None:
        object.__setattr__(config.data, "data_file", args.data_file)
    if args.num_epochs is not None:
        object.__setattr__(config.data, "num_epochs", args.num_epochs)
    if args.dff is not None:
        object.__setattr__(config.model, "d_ff_override", args.dff)
        object.__setattr__(config.model, "d_ff", args.dff)
        warnings.warn(f"d_ff override: {args.dff} (params: {config.model.stored_params():,})")
    if args.window is not None:
        object.__setattr__(config.model, "window", args.window)
        warnings.warn(f"SWA window override: {args.window}")
    if args.d_model is not None:
        object.__setattr__(config.model, "d_model", args.d_model)
        warnings.warn(f"d_model override: {args.d_model}")
    if args.n_layers is not None:
        object.__setattr__(config.model, "n_layers", args.n_layers)
        warnings.warn(f"n_layers override: {args.n_layers}")
    if args.encoder_layers is not None:
        warnings.warn(f"encoder_layers override: {args.encoder_layers}")
    if args.decoder_layers is not None:
        warnings.warn(f"decoder_layers override: {args.decoder_layers}")
    if args.readout is not None:
        object.__setattr__(config.model, "readout", args.readout)
        warnings.warn(f"readout override: {args.readout}")
    if args.sliding_window is not None:
        warnings.warn(f"sliding_window override: {args.sliding_window}")
    if args.d_state is not None:
        object.__setattr__(config.model, "d_state", args.d_state)
        warnings.warn(f"d_state override: {args.d_state}")
    if args.act is not None:
        object.__setattr__(config.model, "act", args.act)
        warnings.warn(f"act override: {args.act}")
    if args.layer_types is not None:
        object.__setattr__(config.model, "layer_types", tuple(args.layer_types.split(",")))
        warnings.warn(f"layer_types override: {config.model.layer_types}")
    if args.bf16:
        args.dtype = "bf16"
    if args.dtype is not None:
        object.__setattr__(config.train, "dtype", args.dtype)
    if args.wandb_offline:
        os.environ["WANDB_MODE"] = "disabled"
    if args.adaptive_softmax:
        object.__setattr__(config.model, "adaptive_softmax", True)
        warnings.warn(f"Adaptive softmax: enabled (chunks={config.model.chunks})")
    if hasattr(args, "adaptive_softmax_sample_softmax") and args.adaptive_softmax_sample_softmax:
        object.__setattr__(config.model, "adaptive_softmax_sample_softmax", True)
        warnings.warn("Adaptive softmax sampled softmax: enabled")
    if hasattr(args, "n_negatives") and args.n_negatives is not None:
        object.__setattr__(config.model, "n_negatives", args.n_negatives)
        warnings.warn(f"Negative samples: {args.n_negatives}")
    if hasattr(args, "neg_power") and args.neg_power is not None:
        object.__setattr__(config.model, "neg_power", args.neg_power)
        warnings.warn(f"Sampled softmax neg_power: {args.neg_power}")
    if hasattr(args, "neg_floor") and args.neg_floor is not None:
        object.__setattr__(config.model, "neg_floor", args.neg_floor)
        warnings.warn(f"Sampled softmax neg_floor: {args.neg_floor}")
    if hasattr(args, "imitation_lambda") and args.imitation_lambda is not None:
        object.__setattr__(config.model, "imitation_lambda", args.imitation_lambda)
        warnings.warn(f"Imitation loss weight: {args.imitation_lambda}")
    if hasattr(args, "imitation_use_hidden_mse") and args.imitation_use_hidden_mse:
        object.__setattr__(config.model, "imitation_use_hidden_mse", True)
        warnings.warn("Imitation hidden-state MSE: enabled")
    if hasattr(args, "unlikelihood_alpha") and args.unlikelihood_alpha is not None:
        object.__setattr__(config.model, "unlikelihood_alpha", args.unlikelihood_alpha)
        warnings.warn(f"Unlikelihood loss weight: {args.unlikelihood_alpha}")
    if hasattr(args, "unlikelihood_level") and args.unlikelihood_level is not None:
        object.__setattr__(config.model, "unlikelihood_level", args.unlikelihood_level)
        warnings.warn(f"Unlikelihood level: {args.unlikelihood_level}")
    if hasattr(args, "unlikelihood_window") and args.unlikelihood_window is not None:
        object.__setattr__(config.model, "unlikelihood_window", args.unlikelihood_window)
        warnings.warn(f"Unlikelihood window: {args.unlikelihood_window}")
    if hasattr(args, "gating_type") and args.gating_type is not None:
        object.__setattr__(config.model, "gating_type", args.gating_type)
        warnings.warn(f"MoE gating type: {args.gating_type}")
    if hasattr(args, "spark_density") and args.spark_density is not None:
        object.__setattr__(config.model, "spark_density", args.spark_density)
        warnings.warn(f"Spark Transformer density: {args.spark_density}")
    if args.hapax:
        object.__setattr__(config.model, "hapax", True)
        warnings.warn("Hapax loss masking: enabled")
    if args.hapax_window is not None:
        object.__setattr__(config.model, "hapax_window", args.hapax_window)
        warnings.warn(f"Hapax window: {args.hapax_window}")
    # LookupFFN: replace GEMM FFN with memory lookups
    if args.lookup_ffn:
        object.__setattr__(config.model, "lookup_ffn", True)
        warnings.warn("LookupFFN: enabled (replace GLU-MLP with hash-table lookups)")
    if args.lookup_hash_bits is not None:
        object.__setattr__(config.model, "lookup_hash_bits", args.lookup_hash_bits)
        warnings.warn(f"LookupFFN hash bits: {args.lookup_hash_bits}")
    if args.lookup_n_hashes is not None:
        object.__setattr__(config.model, "lookup_n_hashes", args.lookup_n_hashes)
        warnings.warn(f"LookupFFN n_hashes: {args.lookup_n_hashes}")
    # Stochastic activations
    if args.stochastic_act:
        object.__setattr__(config.model, "stochastic_act", True)
        warnings.warn("Stochastic activations: enabled")
    if args.stochastic_sparsity is not None:
        object.__setattr__(config.model, "stochastic_sparsity", args.stochastic_sparsity)
        warnings.warn(f"Stochastic sparsity: {args.stochastic_sparsity}")
    # Venom 2:4 activation sparsity
    if args.venom_sparsity is not None:
        object.__setattr__(config.model, "venom_sparsity", args.venom_sparsity)
        warnings.warn(f"Venom 2:4 sparsity: {args.venom_sparsity}")
    # WASI attention
    if args.wasi_rank is not None:
        object.__setattr__(config.model, "wasi_rank", args.wasi_rank)
        warnings.warn(f"WASI attention subspace rank: {args.wasi_rank}")
    # Shared experts (DeepSeekMoE)
    if args.n_shared is not None:
        object.__setattr__(config.model, "n_shared", args.n_shared)
        warnings.warn(f"Shared experts: {args.n_shared}")
    # Mixture of Layers (arXiv:2605.09516)
    if args.mol_enabled:
        object.__setattr__(config.model, "mol_enabled", True)
        warnings.warn("Mixture of Layers: enabled")
    if args.mol_d_thin is not None:
        object.__setattr__(config.model, "mol_d_thin", args.mol_d_thin)
        warnings.warn(f"MoL d_thin: {args.mol_d_thin}")
    if args.mol_n_blocks is not None:
        object.__setattr__(config.model, "mol_n_blocks", args.mol_n_blocks)
        warnings.warn(f"MoL n_blocks: {args.mol_n_blocks}")
    if args.mol_k_active is not None:
        object.__setattr__(config.model, "mol_k_active", args.mol_k_active)
        warnings.warn(f"MoL k_active: {args.mol_k_active}")
    if args.mol_d_ff is not None:
        object.__setattr__(config.model, "mol_d_ff", args.mol_d_ff)
        warnings.warn(f"MoL d_ff: {args.mol_d_ff}")
    if args.mol_n_shared is not None:
        object.__setattr__(config.model, "mol_n_shared", args.mol_n_shared)
        warnings.warn(f"MoL n_shared: {args.mol_n_shared}")
    if args.mol_lb_coef is not None:
        object.__setattr__(config.model, "mol_load_balancing_coef", args.mol_lb_coef)
        warnings.warn(f"MoL lb_coef: {args.mol_lb_coef}")
    if args.mol_layers is not None and args.mol_layers.strip():
        mol_layers = tuple(int(x) for x in args.mol_layers.split(","))
        object.__setattr__(config.model, "mol_layers", mol_layers)
        warnings.warn(f"MoL layers: {mol_layers}")
    # LoGo attention (arXiv:2608.29539)
    if args.logo:
        object.__setattr__(config.model, "logo", True)
        warnings.warn("LoGo attention: enabled")
    if args.logo_pool_ratio is not None:
        object.__setattr__(config.model, "logo_pool_ratio", args.logo_pool_ratio)
        warnings.warn(f"LoGo pool ratio: {args.logo_pool_ratio}")
    if args.yarn_factor is not None:
        object.__setattr__(config.model, "yarn_factor", args.yarn_factor)
        warnings.warn(f"YaRN context extension factor: {args.yarn_factor}")
    if args.yarn_temp is not None:
        object.__setattr__(config.model, "yarn_temp", args.yarn_temp)
        warnings.warn(f"YaRN attention temperature: {args.yarn_temp}")
    if args.yarn_mode is not None:
        object.__setattr__(config.model, "yarn_mode", args.yarn_mode)
        warnings.warn(f"YaRN mode: {args.yarn_mode}")
    if args.nope_layers is not None:
        if isinstance(args.nope_layers, str):
            args.nope_layers = [int(x) for x in args.nope_layers.split(",")]
        object.__setattr__(config.model, "nope_layers", args.nope_layers)
        warnings.warn(f"NoPE layers: {args.nope_layers}")
    if args.nope_log_a is not None:
        object.__setattr__(config.model, "nope_log_a", args.nope_log_a)
        warnings.warn(f"NoPE log_a: {args.nope_log_a}")
    if args.extension_mode is not None:
        object.__setattr__(config.model, "extension_mode", args.extension_mode)
        warnings.warn(f"Extension mode: {args.extension_mode}")
    # LoGo attention: auxiliary flags
    if hasattr(args, "logo_local_mode") and args.logo_local_mode is not None:
        object.__setattr__(config.model, "logo_local_mode", args.logo_local_mode)
        warnings.warn(f"LoGo local mode: {args.logo_local_mode}")
    if hasattr(args, "logo_gate") and args.logo_gate:
        object.__setattr__(config.model, "logo_gate", True)
        warnings.warn("LoGo gate: enabled")
    if hasattr(args, "logo_ctx_norm") and args.logo_ctx_norm:
        object.__setattr__(config.model, "logo_ctx_norm", True)
        warnings.warn("LoGo context norm: enabled")
    if hasattr(args, "logo_hymba") and args.logo_hymba:
        object.__setattr__(config.model, "logo_hymba", True)
        warnings.warn("LoGo HybA: enabled")
    if hasattr(args, "logo_window") and args.logo_window is not None:
        object.__setattr__(config.model, "logo_window", args.logo_window)
        warnings.warn(f"LoGo window: {args.logo_window}")
    if hasattr(args, "logo_local_window") and args.logo_local_window is not None:
        object.__setattr__(config.model, "logo_local_window", args.logo_local_window)
        warnings.warn(f"LoGo local window: {args.logo_local_window}")
    if hasattr(args, "logo_local_chunk_size") and args.logo_local_chunk_size is not None:
        object.__setattr__(config.model, "logo_local_chunk_size", args.logo_local_chunk_size)
        warnings.warn(f"LoGo local chunk size: {args.logo_local_chunk_size}")
    if hasattr(args, "logo_global_window") and args.logo_global_window is not None:
        object.__setattr__(config.model, "logo_global_window", args.logo_global_window)
        warnings.warn(f"LoGo global window: {args.logo_global_window}")
    if hasattr(args, "logo_global_chunk_size") and args.logo_global_chunk_size is not None:
        object.__setattr__(config.model, "logo_global_chunk_size", args.logo_global_chunk_size)
        warnings.warn(f"LoGo global chunk size: {args.logo_global_chunk_size}")
    if hasattr(args, "logo_local_recurrent") and args.logo_local_recurrent:
        object.__setattr__(config.model, "logo_local_recurrent", True)
        warnings.warn("LoGo local recurrent: enabled")
    if hasattr(args, "logo_global_recurrent") and args.logo_global_recurrent:
        object.__setattr__(config.model, "logo_global_recurrent", True)
        warnings.warn("LoGo global recurrent: enabled")
    if hasattr(args, "logo_n_state") and args.logo_n_state is not None:
        object.__setattr__(config.model, "logo_n_state", args.logo_n_state)
        warnings.warn(f"LoGo n_state: {args.logo_n_state}")
    if hasattr(args, "logo_dt_min") and args.logo_dt_min is not None:
        object.__setattr__(config.model, "logo_dt_min", args.logo_dt_min)
        warnings.warn(f"LoGo dt_min: {args.logo_dt_min}")
    if hasattr(args, "logo_dt_max") and args.logo_dt_max is not None:
        object.__setattr__(config.model, "logo_dt_max", args.logo_dt_max)
        warnings.warn(f"LoGo dt_max: {args.logo_dt_max}")
    if hasattr(args, "logo_reinject_chunk_size") and args.logo_reinject_chunk_size is not None:
        object.__setattr__(config.model, "logo_reinject_chunk_size", args.logo_reinject_chunk_size)
        warnings.warn(f"LoGo reinject chunk size: {args.logo_reinject_chunk_size}")
    if hasattr(args, "logo_anchor_local_mode") and args.logo_anchor_local_mode is not None:
        object.__setattr__(config.model, "logo_anchor_local_mode", args.logo_anchor_local_mode)
        warnings.warn(f"LoGo anchor local mode: {args.logo_anchor_local_mode}")
    if hasattr(args, "logo_looped_local_mode") and args.logo_looped_local_mode is not None:
        object.__setattr__(config.model, "logo_looped_local_mode", args.logo_looped_local_mode)
        warnings.warn(f"LoGo looped local mode: {args.logo_looped_local_mode}")
    # Composition model overrides
    if hasattr(args, "n_rounds") and args.n_rounds is not None:
        object.__setattr__(config.model, "n_rounds", args.n_rounds)
        warnings.warn(f"Composition n_rounds: {args.n_rounds}")
    if hasattr(args, "depth_scale") and args.depth_scale is not None:
        object.__setattr__(config.model, "depth_scale", args.depth_scale)
        warnings.warn(f"Composition depth_scale: {args.depth_scale}")
    if hasattr(args, "sample_softmax") and args.sample_softmax:
        object.__setattr__(config.model, "adaptive_softmax_sample_softmax", True)
        warnings.warn("Sampled softmax: enabled")
    # MoE / gating
    if hasattr(args, "n_experts") and args.n_experts is not None:
        object.__setattr__(config.model, "k_experts", args.n_experts)
        warnings.warn(f"MoE n_experts: {args.n_experts}")
    # FPRM / Phase 4
    if hasattr(args, "fp_thresh") and args.fp_thresh is not None:
        object.__setattr__(config.model, "fp_thresh", args.fp_thresh)
        warnings.warn(f"FPRM fp_thresh: {args.fp_thresh}")
    if hasattr(args, "max_iter") and args.max_iter is not None:
        object.__setattr__(config.model, "max_iter", args.max_iter)
        warnings.warn(f"FPRM max_iter: {args.max_iter}")
    if hasattr(args, "stepsize") and args.stepsize is not None:
        object.__setattr__(config.model, "stepsize", args.stepsize)
        warnings.warn(f"FPRM stepsize: {args.stepsize}")
    if hasattr(args, "stepsize_decay") and args.stepsize_decay is not None:
        object.__setattr__(config.model, "stepsize_decay", args.stepsize_decay)
        warnings.warn(f"FPRM stepsize_decay: {args.stepsize_decay}")
    if hasattr(args, "decay_patience") and args.decay_patience is not None:
        object.__setattr__(config.model, "decay_patience", args.decay_patience)
        warnings.warn(f"FPRM decay_patience: {args.decay_patience}")
    if hasattr(args, "init_std") and args.init_std is not None:
        object.__setattr__(config.model, "init_std", args.init_std)
        warnings.warn(f"FPRM init_std: {args.init_std}")
    if hasattr(args, "fixed_init") and args.fixed_init:
        object.__setattr__(config.model, "fixed_init", True)
        warnings.warn("FPRM fixed_init: enabled")
    if hasattr(args, "training_mode") and args.training_mode is not None:
        object.__setattr__(config.model, "training_mode", args.training_mode)
        warnings.warn(f"FPRM training_mode: {args.training_mode}")
    # Sandwich looped
    if hasattr(args, "prelude_layers") and args.prelude_layers is not None:
        object.__setattr__(config.model, "prelude_layers", args.prelude_layers)
        warnings.warn(f"Looped prelude_layers: {args.prelude_layers}")
    if hasattr(args, "core_blocks") and args.core_blocks is not None:
        object.__setattr__(config.model, "core_blocks", args.core_blocks)
        warnings.warn(f"Looped core_blocks: {args.core_blocks}")
    if hasattr(args, "loop_r") and args.loop_r is not None:
        object.__setattr__(config.model, "loop_r", args.loop_r)
        warnings.warn(f"Looped loop_r: {args.loop_r}")
    if hasattr(args, "coda_layers") and args.coda_layers is not None:
        object.__setattr__(config.model, "coda_layers", args.coda_layers)
        warnings.warn(f"Looped coda_layers: {args.coda_layers}")
    # MoE routing
    if hasattr(args, "moe_routing") and args.moe_routing:
        object.__setattr__(config.model, "moe_routing", True)
        warnings.warn("MoE routing: enabled")
    if hasattr(args, "moe_routes") and args.moe_routes is not None:
        object.__setattr__(config.model, "moe_routes", args.moe_routes)
        warnings.warn(f"MoE routes: {args.moe_routes}")
    # Early exit
    if hasattr(args, "early_exit") and args.early_exit:
        object.__setattr__(config.model, "early_exit", True)
        warnings.warn("Early exit: enabled")
    if hasattr(args, "exit_threshold") and args.exit_threshold is not None:
        object.__setattr__(config.model, "exit_threshold", args.exit_threshold)
        warnings.warn(f"Early exit threshold: {args.exit_threshold}")
    if hasattr(args, "exit_patience") and args.exit_patience is not None:
        object.__setattr__(config.model, "exit_patience", args.exit_patience)
        warnings.warn(f"Early exit patience: {args.exit_patience}")
    if hasattr(args, "max_r") and args.max_r is not None:
        object.__setattr__(config.model, "max_r", args.max_r)
        warnings.warn(f"max_r: {args.max_r}")
    # MoL layers
    if hasattr(args, "mol_layers") and args.mol_layers is not None and args.mol_layers.strip():
        mol_layers = tuple(int(x) for x in args.mol_layers.split(","))
        object.__setattr__(config.model, "mol_layers", mol_layers)
        warnings.warn(f"MoL layers: {mol_layers}")
    # Reinforce / reasoning
    if hasattr(args, "reinforce_lambda") and args.reinforce_lambda is not None:
        object.__setattr__(config.model, "reinforce_lambda", args.reinforce_lambda)
        warnings.warn(f"Reinforce lambda: {args.reinforce_lambda}")
    if hasattr(args, "reinforce_advantage_clip") and args.reinforce_advantage_clip is not None:
        object.__setattr__(config.model, "reinforce_advantage_clip", args.reinforce_advantage_clip)
        warnings.warn(f"Reinforce advantage_clip: {args.reinforce_advantage_clip}")
    if hasattr(args, "reinforce_baseline") and args.reinforce_baseline is not None:
        object.__setattr__(config.model, "reinforce_baseline", args.reinforce_baseline)
        warnings.warn(f"Reinforce baseline: {args.reinforce_baseline}")
    if hasattr(args, "reinforce_baseline_alpha") and args.reinforce_baseline_alpha is not None:
        object.__setattr__(config.model, "reinforce_baseline_alpha", args.reinforce_baseline_alpha)
        warnings.warn(f"Reinforce baseline_alpha: {args.reinforce_baseline_alpha}")
    if hasattr(args, "reinforcement_weight") and args.reinforcement_weight is not None:
        object.__setattr__(config.model, "reinforcement_weight", args.reinforcement_weight)
        warnings.warn(f"Reinforcement_weight: {args.reinforcement_weight}")
    if hasattr(args, "reasoning_mode") and args.reasoning_mode is not None:
        object.__setattr__(config.model, "reasoning_mode", args.reasoning_mode)
        warnings.warn(f"Reasoning mode: {args.reasoning_mode}")
    if hasattr(args, "thought_max_length") and args.thought_max_length is not None:
        object.__setattr__(config.model, "thought_max_length", args.thought_max_length)
        warnings.warn(f"Thought max_length: {args.thought_max_length}")
    if hasattr(args, "thought_max_len") and args.thought_max_len is not None:
        object.__setattr__(config.model, "thought_max_len", args.thought_max_len)
        warnings.warn(f"Thought max_len: {args.thought_max_len}")
    if hasattr(args, "thought_min_length") and args.thought_min_length is not None:
        object.__setattr__(config.model, "thought_min_length", args.thought_min_length)
        warnings.warn(f"Thought min_length: {args.thought_min_length}")
    if hasattr(args, "thought_min_len") and args.thought_min_len is not None:
        object.__setattr__(config.model, "thought_min_len", args.thought_min_len)
        warnings.warn(f"Thought min_len: {args.thought_min_len}")
    if hasattr(args, "thought_temp") and args.thought_temp is not None:
        object.__setattr__(config.model, "thought_temp", args.thought_temp)
        warnings.warn(f"Thought temp: {args.thought_temp}")
    if hasattr(args, "thought_temperature") and args.thought_temperature is not None:
        object.__setattr__(config.model, "thought_temperature", args.thought_temperature)
        warnings.warn(f"Thought temperature: {args.thought_temperature}")
    if hasattr(args, "thought_top_p") and args.thought_top_p is not None:
        object.__setattr__(config.model, "thought_top_p", args.thought_top_p)
        warnings.warn(f"Thought top_p: {args.thought_top_p}")
    # Route stat
    if hasattr(args, "route_stat") and args.route_stat is not None:
        object.__setattr__(config.model, "route_stat", args.route_stat)
        warnings.warn(f"Route stat: {args.route_stat}")
    # Disable / coconut / latent / seq_len_cap / top_p
    if hasattr(args, "disabled") and args.disabled:
        object.__setattr__(config.model, "disabled", True)
        warnings.warn("Model disabled: enabled")
    if hasattr(args, "coconut") and args.coconut:
        object.__setattr__(config.model, "coconut", True)
        warnings.warn("Coconut: enabled")
    if hasattr(args, "latent_tokens") and args.latent_tokens is not None:
        object.__setattr__(config.model, "latent_tokens", args.latent_tokens)
        warnings.warn(f"Latent tokens: {args.latent_tokens}")
    if hasattr(args, "seq_len_cap") and args.seq_len_cap is not None:
        object.__setattr__(config.model, "seq_len_cap", args.seq_len_cap)
        warnings.warn(f"Seq len cap: {args.seq_len_cap}")
    if hasattr(args, "top_p") and args.top_p is not None:
        object.__setattr__(config.model, "top_p", args.top_p)
        warnings.warn(f"Top_p: {args.top_p}")
    if args.loss is not None:
        warnings.warn(f"Loss type: {args.loss}")
    if args.d_head is not None:
        object.__setattr__(config.model, "d_head", args.d_head)
        warnings.warn(f"d_head override: {args.d_head}")
    if args.kv_heads is not None:
        object.__setattr__(config.model, "kv_heads", args.kv_heads)
        warnings.warn(f"kv_heads override: {args.kv_heads}")
    if args.q_heads is not None:
        object.__setattr__(config.model, "q_heads", args.q_heads)
        warnings.warn(f"q_heads override: {args.q_heads}")
    if args.vocab_size is not None:
        object.__setattr__(config.model, "vocab_size", args.vocab_size)
        warnings.warn(f"vocab_size override: {args.vocab_size}")


def assemble_model_kwargs(args: argparse.Namespace, config: Config) -> dict:
    """Build the model_kwargs dict from CLI args and config.

    Returns a dict of keyword arguments to pass to ``build_model()``.
    """
    # Phase 4: Randomized training depth — build sampler from CLI args
    depth_sampler = None
    if args.depth_mu is not None or args.depth_sigma is not None:
        mu = args.depth_mu if args.depth_mu is not None else 3.0
        sigma = args.depth_sigma if args.depth_sigma is not None else 0.5
        lam = args.depth_lambda if args.depth_lambda is not None else 5
        depth_sampler = DepthSampler(mu=mu, sigma=sigma, lam=lam, device="cpu")
        warnings.warn(f"Depth sampler (CLI): mu={mu}, sigma={sigma}, lam={lam}")
    else:
        if config.model.depth_sampler_mu is not None or config.model.depth_sampler_sigma is not None:
            mu = config.model.depth_sampler_mu if config.model.depth_sampler_mu is not None else 3.0
            sigma = config.model.depth_sampler_sigma if config.model.depth_sampler_sigma is not None else 0.5
            lam = config.model.depth_sampler_lam if config.model.depth_sampler_lam is not None else 5
            depth_sampler = DepthSampler(mu=mu, sigma=sigma, lam=lam, device="cpu")
            warnings.warn(f"Depth sampler (config): mu={mu}, sigma={sigma}, lam={lam}")

    kwargs = ModelKwargs(
        depth_sampler=depth_sampler,
        early_exit=bool(args.early_exit),
        exit_threshold=args.exit_threshold,
        exit_patience=args.exit_patience,
        max_r=args.max_r,
        prelude_layers=args.prelude_layers,
        core_blocks=args.core_blocks,
        loop_r=args.loop_r,
        coda_layers=args.coda_layers,
        moe_routing=bool(getattr(args, "moe_routing", False)),
        moe_routes=getattr(args, "moe_routes", None),
        fp_thresh=args.fp_thresh if args.fprm else None,
        max_iter=args.max_iter if args.fprm else None,
        max_iter_dist=args.training_mode if args.fprm else None,
        stepsize_decay_eval=(getattr(config.model, "stepsize_decay_eval", 0.99) if args.fprm else None),
        stepsize=args.stepsize if args.fprm else None,
        stepsize_decay=args.stepsize_decay if args.fprm else None,
        decay_patience=args.decay_patience if args.fprm else None,
        init_std=args.init_std if args.fprm else None,
        fixed_init=args.fixed_init if args.fprm else None,
        d_model=args.d_model,
        n_layers=args.n_layers,
        encoder_layers=args.encoder_layers,
        decoder_layers=args.decoder_layers,
        sliding_window=args.sliding_window,
        readout=args.readout,
        adaptive_softmax=bool(config.model.adaptive_softmax),
        chunks=config.model.chunks if config.model.adaptive_softmax else None,
    )

    model_kwargs = kwargs.to_dict()
    # Composition model overrides
    if args.model == "composition":
        if args.n_rounds is not None:
            model_kwargs["n_rounds"] = args.n_rounds
        if args.depth_scale is not None:
            model_kwargs["depth_scale"] = args.depth_scale
        # re_inject: read from config model section (default True for compat)
        if hasattr(config.model, "re_inject"):
            val = bool(config.model.re_inject)
            print(f"[DEBUG] re_inject from config.model = {val} (type={type(config.model.re_inject).__name__})")
            model_kwargs["re_inject"] = val
        elif args.re_inject:
            model_kwargs["re_inject"] = True
        if hasattr(args, "imitation_lambda") and args.imitation_lambda is not None:
            model_kwargs["imitation_lambda"] = args.imitation_lambda
        # AMX v1: adaptive softmax for composition model
        if config.model.adaptive_softmax:
            model_kwargs["adaptive_softmax"] = True
            model_kwargs["chunks"] = config.model.chunks
            if hasattr(args, "adaptive_softmax_sample_softmax") and args.adaptive_softmax_sample_softmax:
                model_kwargs["sample_softmax"] = True
            # Pass n_negatives from config (or train config as fallback)
            n_neg = getattr(config.model, "n_negatives", None) or getattr(args, "n_negatives", None) or config.train.n_negatives
            model_kwargs["n_negatives"] = n_neg
            # Pass neg_power and neg_floor for sampled softmax proposal distribution
            if hasattr(args, "neg_power") and args.neg_power is not None:
                model_kwargs["neg_power"] = args.neg_power
            elif getattr(config.model, "neg_power", 0.75) != 0.75:
                model_kwargs["neg_power"] = config.model.neg_power
            if hasattr(args, "neg_floor") and args.neg_floor is not None:
                model_kwargs["neg_floor"] = args.neg_floor
            elif getattr(config.model, "neg_floor", 0) > 0:
                model_kwargs["neg_floor"] = config.model.neg_floor
        # AMX v1: imitation loss for composition model
        if hasattr(args, "imitation_lambda") and args.imitation_lambda is not None:
            model_kwargs["imitation_lambda"] = args.imitation_lambda
        if hasattr(args, "imitation_use_hidden_mse") and args.imitation_use_hidden_mse:
            model_kwargs["imitation_use_hidden_mse"] = True
        elif getattr(config.model, "imitation_use_hidden_mse", False):
            model_kwargs["imitation_use_hidden_mse"] = True
        # Token-level unlikelihood loss for repetition suppression
        if hasattr(args, "unlikelihood_alpha") and args.unlikelihood_alpha is not None:
            model_kwargs["unlikelihood_alpha"] = args.unlikelihood_alpha
        if hasattr(args, "unlikelihood_level") and args.unlikelihood_level is not None:
            model_kwargs["unlikelihood_level"] = args.unlikelihood_level
        if hasattr(args, "unlikelihood_window") and args.unlikelihood_window is not None:
            model_kwargs["unlikelihood_window"] = args.unlikelihood_window
        elif getattr(config.model, "unlikelihood_window", None) is not None:
            model_kwargs["unlikelihood_window"] = config.model.unlikelihood_window
        # Normalized sigmoid gating for MoE (DeepSeekMoE, arXiv:2505.10860)
        if hasattr(args, "gating_type") and args.gating_type is not None:
            model_kwargs["gating_type"] = args.gating_type
        elif getattr(config.model, "gating_type", "softmax") != "softmax":
            model_kwargs["gating_type"] = config.model.gating_type
        # Spark Transformer activation sparsity (arXiv:2506.06644)
        spark_d = getattr(config.model, "spark_density", None)
        if spark_d is not None and spark_d < 1.0:
            model_kwargs["spark_density"] = spark_d
        # Hapax loss masking (arXiv:2511.05743)
        if getattr(config.model, "hapax", False):
            model_kwargs["hapax"] = True
            model_kwargs["hapax_window"] = getattr(config.model, "hapax_window", 128)
        # LookupFFN (arXiv:2403.07221)
        if getattr(config.model, "lookup_ffn", False):
            model_kwargs["lookup_ffn"] = True
            model_kwargs["lookup_hash_bits"] = getattr(config.model, "lookup_hash_bits", 8)
            model_kwargs["lookup_n_hashes"] = getattr(config.model, "lookup_n_hashes", 4)
        # Stochastic activations (arXiv:2509.22358)
        if getattr(config.model, "stochastic_act", False):
            model_kwargs["stochastic_act"] = True
            model_kwargs["stochastic_sparsity"] = getattr(config.model, "stochastic_sparsity", 0.9)
        # Venom 2:4 activation sparsity (arXiv:2602.06183)
        venom_s = getattr(config.model, "venom_sparsity", None)
        if venom_s is not None and venom_s > 0.0:
            model_kwargs["venom_sparsity"] = venom_s
        # WASI attention (arXiv:2510.09160)
        wasi_r = getattr(config.model, "wasi_rank", None)
        if wasi_r is not None and wasi_r > 0:
            model_kwargs["wasi_rank"] = wasi_r
        # Shared experts (DeepSeekMoE)
        n_shared = getattr(config.model, "n_shared", None)
        if n_shared is not None and n_shared > 0:
            model_kwargs["n_shared"] = n_shared
        # Mixture of Layers (arXiv:2605.09516)
        if getattr(config.model, "mol_enabled", False):
            model_kwargs["mol_enabled"] = True
            model_kwargs["mol_d_thin"] = getattr(config.model, "mol_d_thin", 256)
            model_kwargs["mol_n_blocks"] = getattr(config.model, "mol_n_blocks", 4)
            model_kwargs["mol_k_active"] = getattr(config.model, "mol_k_active", 1)
            model_kwargs["mol_d_ff"] = getattr(config.model, "mol_d_ff", 512)
            model_kwargs["mol_n_shared"] = getattr(config.model, "mol_n_shared", 1)
            model_kwargs["mol_load_balancing_coef"] = getattr(config.model, "mol_load_balancing_coef", 0.01)
            mol_layers = getattr(config.model, "mol_layers", ())
            if mol_layers:
                model_kwargs["mol_layers"] = mol_layers
        # LoGo attention (arXiv:2608.29539)
        if getattr(config.model, "logo", False):
            model_kwargs["logo"] = True
            model_kwargs["logo_pool_ratio"] = getattr(config.model, "logo_pool_ratio", 4)
            model_kwargs["logo_local_mode"] = getattr(config.model, "logo_local_mode", "swa")
            model_kwargs["logo_gate"] = getattr(config.model, "logo_gate", False)
            model_kwargs["logo_ctx_norm"] = getattr(config.model, "logo_ctx_norm", False)
            model_kwargs["logo_hymba"] = getattr(config.model, "logo_hymba", False)
            model_kwargs["logo_window"] = getattr(config.model, "logo_window", None)
            model_kwargs["logo_local_window"] = getattr(config.model, "logo_local_window", None)
            model_kwargs["logo_local_chunk_size"] = getattr(config.model, "logo_local_chunk_size", None)
            model_kwargs["logo_global_window"] = getattr(config.model, "logo_global_window", None)
            model_kwargs["logo_global_chunk_size"] = getattr(config.model, "logo_global_chunk_size", None)
            model_kwargs["logo_n_state"] = getattr(config.model, "logo_n_state", None)
            model_kwargs["logo_dt_min"] = getattr(config.model, "logo_dt_min", None)
            model_kwargs["logo_dt_max"] = getattr(config.model, "logo_dt_max", None)
            model_kwargs["logo_local_recurrent"] = getattr(config.model, "logo_local_recurrent", False)
            model_kwargs["logo_global_recurrent"] = getattr(config.model, "logo_global_recurrent", False)
            model_kwargs["logo_reinject_chunk_size"] = getattr(config.model, "logo_reinject_chunk_size", 256)
            # Per-layer local mode overrides
            model_kwargs["logo_anchor_local_mode"] = getattr(config.model, "logo_anchor_local_mode", None)
            model_kwargs["logo_looped_local_mode"] = getattr(config.model, "logo_looped_local_mode", None)
    if args.model == "v0-looped-sandwich" and model_kwargs:
        warnings.warn(f"Model kwargs: {model_kwargs}")

    return model_kwargs
