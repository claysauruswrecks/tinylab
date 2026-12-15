"""Training loop body for M2R.

Contains the core training loop that iterates over batches, computes
losses (standard and reasoning-mode), handles logging, evaluation,
checkpointing, and final metrics output.
"""

from __future__ import annotations

import time
import warnings
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import torch
import wandb

from ..data.dataset import create_dataloader
from .eval import evaluate, icl_probes
from .metrics import _write_metrics
from .metrics_struct import FinalMetrics
from .session import TrainingSession
from .snapshot import full_io_snapshot


def _pad_to_fit(x: torch.Tensor, model) -> tuple[torch.Tensor, int]:
    """Pad sequence length to fit SWA window and chunking constraints.

    Pads so that sequence length T satisfies:
    - T % C == 0 where C = min(64, T // 2)
    - T % swa_window == 0 if model uses SWA layers
    """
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
        return x, T


def _pad_seq(x: torch.Tensor, model) -> torch.Tensor:
    """Pad sequence to fit SWA window and chunking constraints (no dim=1 return)."""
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


def training_loop(session: TrainingSession) -> None:
    """Execute the training loop.

    This function contains the main training loop body, including:
    - Batch processing with padding
    - Standard supervised training
    - Quiet-STaR-Lite reasoning mode
    - Gradient clipping and optimization
    - Logging (W&B + console)
    - Validation and ICL probes
    - Checkpointing
    - Final metrics output
    """
    # macOS only: pin main thread to performance cores via QoS hint.
    # On Apple Silicon the scheduler routes USER_INITIATED threads to P-cores.
    # This is a hint, not a hard pin — macOS may still spill to E-cores
    # under extreme saturation, but it prevents the scheduler from demoting
    # the training loop to E-cores when other system threads are active.
    try:
        import ctypes, ctypes.util
        _libc = ctypes.CDLL(ctypes.util.find_library("c"), use_errno=True)
        _libc.pthread_set_qos_class_self_np.argtypes = [ctypes.c_uint, ctypes.c_int]
        QOS_USER_INITIATED = 0x19  # 25
        _libc.pthread_set_qos_class_self_np(QOS_USER_INITIATED, 0)
    except Exception:
        pass  # non-macOS or ctypes unavailable — no-op

    model = session.model
    optimizer = session.optimizer
    scheduler = session.scheduler
    dataset = session.dataset
    config = session.config
    args = session.args
    device = session.device
    run = session.run
    stored = session.stored
    trainable = session.trainable
    total_steps = session.total_steps
    effective_log_every = session.effective_log_every
    reasoning_mode = session.reasoning_mode
    reasoning_log_every = session.reasoning_log_every
    reinforce_baseline_value = session.reinforce_baseline_value
    reinforce_ema_alpha = session.reinforce_ema_alpha
    use_amp = session.use_amp
    amp_dtype = session.amp_dtype
    use_cp = session.use_cp
    ckpt_slug = session.ckpt_slug
    run_name = session.run_name
    model_kwargs = session.model_kwargs
    model_vocab_entropy = session.model_vocab_entropy
    train_start = session.train_start
    resume_step = session.resume_step
    resume_tokens_seen = session.resume_tokens_seen

    # REINFORCE baseline: mutable container for EMA tracking across batches
    reinforce_baseline = [reinforce_baseline_value or model_vocab_entropy]

    best_val_loss = float("inf")
    step = resume_step
    tokens_seen = resume_tokens_seen
    batch_size = config.data.batch_size

    tk_cache: dict[str, Any] = {}
    loss_history: list[tuple[int, float]] = []
    _beta_grad = 0.99
    _grad_avg: torch.Tensor | None = None

    # Snapshot state
    snap_latency: float | None = None
    snap_tok_s: float | None = None
    snap_actual_gen: int | None = None
    # Cumulative wall time spent on snapshot inference — deducted from
    # throughput calculations so reported tok/s reflects training only.
    snapshot_elapsed_total: float = 0.0

    # Throughput sampling — captures the ramp-over-time trajectory
    # because throughput on CPU ramps over several minutes.
    # Tuple: (step, train_tok_s, elapsed_s)
    throughput_samples: list[tuple[int, float, float]] = []
    sample_every = config.train.throughput_sample_every  # None = disabled, 0 = every step, N = every N steps

    # Cumulative batch-preparation time — includes dataloader iteration,
    # device transfer (`.to(device)`), seq_len_cap truncation, and SWA
    # padding.  This is deducted from the denominator so that the
    # "training_tok_s" metric reflects pure model computation.
    batch_prep_elapsed_total: float = 0.0

    # Running max throughput tracking for early stopping
    max_train_tok_s: float = 0.0
    max_infer_tok_s: float = 0.0

    try:
        print("Starting training loop...", flush=True)
        print(f"  batch_size={batch_size}, seq_length={config.data.sequence_length}", flush=True)
        t0 = time.time()
        dl = create_dataloader(
            dataset,
            batch_size=batch_size,
            num_workers=config.data.num_workers,
            device=device.type,
        )
        if args.debug:
            print(f"  [TIMING] dataloader created in {time.time()-t0:.1f}s, type={type(dl).__name__}", flush=True)
        t0 = time.time()
        batch_iter = iter(dl)
        if args.debug:
            print(f"  [TIMING] batch_iter created in {time.time()-t0:.1f}s", flush=True)
        t0 = time.time()
        batch = next(batch_iter)
        if args.debug:
            print(f"  [TIMING] first batch received in {time.time()-t0:.1f}s, keys={list(batch.keys())}", flush=True)
        # Iterate: first batch already fetched, then continue from iterator
        while True:
            prep_start = time.time()
            t0 = time.time()
            input_ids = batch["input_ids"].to(device)
            if args.debug:
                print(f"  [TIMING] step={step} input_ids .to(device) in {time.time()-t0:.1f}s", flush=True)
            t0 = time.time()
            labels = batch["labels"].to(device)
            if args.debug:
                print(f"  [TIMING] step={step} labels .to(device) in {time.time()-t0:.1f}s", flush=True)
            loss_mask = batch.get("loss_mask", None)
            if loss_mask is not None:
                t0 = time.time()
                loss_mask = loss_mask.to(device)
                if args.debug:
                    print(f"  [TIMING] step={step} loss_mask .to(device) in {time.time()-t0:.1f}s", flush=True)

            # Apply seq_len_cap and padding
            cap = args.seq_len_cap or config.data.sequence_length
            if input_ids.shape[1] > cap:
                input_ids = input_ids[:, :cap]
                labels = labels[:, :cap]
                if loss_mask is not None:
                    loss_mask = loss_mask[:, :cap]

            t0 = time.time()
            input_ids, _ = _pad_to_fit(input_ids, model)
            if args.debug:
                print(f"  [TIMING] step={step} pad input_ids in {time.time()-t0:.1f}s", flush=True)
            t0 = time.time()
            labels, _ = _pad_to_fit(labels, model)
            if args.debug:
                print(f"  [TIMING] step={step} pad labels in {time.time()-t0:.1f}s", flush=True)
            if loss_mask is not None:
                t0 = time.time()
                loss_mask, _ = _pad_to_fit(loss_mask, model)
                if args.debug:
                    print(f"  [TIMING] step={step} pad loss_mask in {time.time()-t0:.1f}s", flush=True)
            batch_prep_elapsed_total += time.time() - prep_start
            prep_elapsed = time.time() - prep_start

            # ------------------------------------------------------------------
            # Quiet-STaR-Lite: thought generation + REINFORCE
            # ------------------------------------------------------------------
            compute_start = time.time()
            if reasoning_mode:
                loss = _run_reasoning_step(
                    model,
                    optimizer,
                    input_ids,
                    labels,
                    loss_mask,
                    args,
                    config,
                    device,
                    amp_dtype,
                    use_cp,
                    use_amp,
                    model_vocab_entropy,
                    step,
                    tk_cache,
                    reinforce_baseline,
                    reinforce_ema_alpha,
                )
            else:
                loss = _run_standard_step(
                    model,
                    optimizer,
                    input_ids,
                    labels,
                    loss_mask,
                    args,
                    config,
                    device,
                    amp_dtype,
                    use_cp,
                    use_amp,
                )
            if args.debug:
                print(f"  [TIMING] step={step} forward+loss in {time.time()-t0:.1f}s", flush=True)

            # Backward pass
            # On MPS (Apple Silicon), PyTorch ops are asynchronous.
            # Synchronize before timing so measurements include actual GPU work.
            if device.type == "mps":
                torch.mps.synchronize()
            t0_fwd = time.time()
            loss.backward()
            if device.type == "mps":
                torch.mps.synchronize()
            backward_s = time.time() - t0_fwd

            # Gradient clipping
            t0_clip = time.time()
            if config.optim.grad_clip > 0:
                torch.nn.utils.clip_grad_norm_(model.parameters(), config.optim.grad_clip)
            clip_s = time.time() - t0_clip

            # Step
            t0_opt = time.time()
            lr = scheduler.get_lr(step)
            for param_group in optimizer.param_groups:
                param_group["lr"] = lr
            optimizer.step()
            if device.type == "mps":
                torch.mps.synchronize()
            optim_s = time.time() - t0_opt
            step_compute_s = time.time() - compute_start
            fwd_s = t0_fwd - compute_start
            print(f"  [TIMING] step={step} fwd={fwd_s:.1f}s bwd={backward_s:.1f}s clip={clip_s:.3f}s optim={optim_s:.1f}s total={step_compute_s:.1f}s", flush=True)
            print(f"  [BATCH] step={step} optimizer step done", flush=True)

            # Gradient-overlap tracking — keep norms as tensors on device,
            # extract scalars once after all GPU work is done.
            grad_norm_sq = 0.0
            grad_dot_avg = 0.0
            has_grad = False
            with torch.no_grad():
                params = [p for p in model.parameters() if p.grad is not None]
                if len(params) > 0:
                    curr_flat = torch.cat([p.grad.flatten() for p in params])
                    grad_norm_sq = curr_flat.norm() ** 2  # stays on device
                    has_grad = True
                    # grad_dot_avg is only valid when _grad_avg already existed
                    _had_prev_avg = _grad_avg is not None
                    if _grad_avg is not None:
                        grad_dot_avg = torch.dot(curr_flat, _grad_avg)  # stays on device
                    if _grad_avg is None:
                        _grad_avg = curr_flat.clone()
                    else:
                        _grad_avg = _beta_grad * _grad_avg + (1 - _beta_grad) * curr_flat

            _avg_norm_sq = _grad_avg.norm() ** 2 if _grad_avg is not None else 0.0

            # Extract scalars once, after all GPU work is done
            if step % effective_log_every == 0:
                grad_norm_sq = grad_norm_sq.item()
                _avg_norm_sq = _avg_norm_sq.item()
                # grad_dot_avg is only set when we had a previous average
                if _had_prev_avg:
                    grad_dot_avg = grad_dot_avg.item()

            _grad_norm_sqrt = grad_norm_sq**0.5 if has_grad else 0.0
            _avg_norm_sqrt = _avg_norm_sq**0.5 if _avg_norm_sq > 0 else 0.0
            if _grad_norm_sqrt > 1e-12 and _avg_norm_sqrt > 1e-12:
                grad_overlap = grad_dot_avg / (_grad_norm_sqrt * _avg_norm_sqrt)
            else:
                grad_overlap = 0.0

            # Logging
            step_metrics = None
            _snap_txt = ""
            if step % effective_log_every == 0:
                step_tokens = batch_size * config.data.sequence_length
                # Extract loss once, before any logging
                _loss_for_log = loss.item() if loss is not None else 0.0
                step_metrics = _log_step(
                    step,
                    tokens_seen,
                    resume_tokens_seen,
                    loss,
                    _loss_for_log,
                    lr,
                    grad_norm_sq,
                    has_grad,
                    config,
                    model,
                    device,
                    args,
                    amp_dtype,
                    effective_log_every,
                    train_start,
                    model_vocab_entropy,
                    loss_history,
                    tk_cache,
                    input_ids,
                    labels,
                    reasoning_mode,
                    reasoning_log_every,
                    stored,
                    grad_overlap,
                    snapshot_elapsed_total,
                    batch_prep_elapsed_total,
                    run=run,
                    step_tokens=step_tokens,
                    prep_elapsed=prep_elapsed,
                    step_compute_s=step_compute_s,
                )
                # Propagate snapshot data to loop scope so it survives
                # when validation never runs (short grid runs).
                if step_metrics is not None:
                    _, _, _, _, _snap_lat, _snap_tok, _snap_gen_elapsed, _snap_gen, _snap_txt, _wall_tok = step_metrics
                    if _snap_lat is not None:
                        snap_latency = _snap_lat
                        snap_tok_s = _snap_tok
                        snap_actual_gen = _snap_gen
                        snapshot_elapsed_total += _snap_lat + (_snap_gen_elapsed or 0)

            # Validation + ICL probes
            if step > 0 and step % config.train.val_every == 0:
                if step_metrics is None:
                    # Compute step metrics if not already logged
                    # (happens when step % effective_log_every != 0 but
                    #  step % val_every == 0). Use the same instantaneous
                    # throughput formula as _log_step so that
                    # validation steps don't show a sawtooth drop —
                    # cumulative wall-time division would include
                    # validation overhead in the denominator.
                    step_tokens = batch_size * config.data.sequence_length
                    elapsed = time.time() - train_start
                    effective_elapsed = elapsed - snapshot_elapsed_total - batch_prep_elapsed_total
                    tokens_added = tokens_seen - resume_tokens_seen
                    # Use step_compute_s if available (instantaneous),
                    # otherwise fall back to cumulative wall time.
                    if step_compute_s > 0:
                        tok_per_sec = step_tokens / step_compute_s
                    else:
                        tok_per_sec = tokens_added / effective_elapsed if effective_elapsed > 0 else 0.0
                    l3_mb = stored * (2 if args.dtype == "bf16" or getattr(args, "bf16", False) else 4) / (1024.0**2)
                    efficiency_ratio = 0.0
                    alpha = 0.0
                    wall_tok_s = tokens_added / elapsed if elapsed > 0 else 0.0
                else:
                    tok_per_sec, l3_mb, efficiency_ratio, alpha, _snap_lat, _snap_tok, _snap_gen_elapsed, _snap_gen, _snap_txt, wall_tok_s = step_metrics
                    if _snap_lat is not None:
                        snap_latency = _snap_lat
                        snap_tok_s = _snap_tok
                        snap_actual_gen = _snap_gen
                best_val_loss, snap_latency, snap_tok_s, snap_actual_gen, snap_text = _run_validation(
                    step,
                    model,
                    dataset,
                    config,
                    device,
                    run,
                    best_val_loss,
                    ckpt_slug,
                    run_name,
                    args,
                    train_start,
                    loss,
                    model_vocab_entropy,
                    tok_per_sec,
                    l3_mb,
                    efficiency_ratio,
                    alpha,
                    snap_latency,
                    snap_tok_s,
                    snap_actual_gen,
                    _snap_txt,
                    stored,
                    optimizer,
                    tokens_seen,
                    input_ids,
                    labels,
                    tk_cache,
                    wall_tok_s=wall_tok_s,
                )

            # ------------------------------------------------------------------
            # Early stopping: throughput-based (checks after 5 min of training)
            # Track the max (peak) throughput seen so far for both training
            # and inference. Stop if either peak is below threshold.
            elapsed = time.time() - train_start
            effective_elapsed = elapsed - snapshot_elapsed_total
            if effective_elapsed > 300:
                tokens_added = tokens_seen - resume_tokens_seen
                effective_elapsed_no_prep = effective_elapsed - batch_prep_elapsed_total
                # Use instantaneous throughput (tokens / compute time)
                step_tokens = batch_size * config.data.sequence_length
                if step_compute_s > 0:
                    train_tok_s = step_tokens / step_compute_s
                else:
                    train_tok_s = tokens_added / effective_elapsed_no_prep if effective_elapsed_no_prep > 0 else 0.0
                # Update running max for training throughput
                max_train_tok_s = max(max_train_tok_s, train_tok_s)
                # Update running max for inference throughput
                if snap_tok_s is not None:
                    max_infer_tok_s = max(max_infer_tok_s, snap_tok_s)
                # Stop if peak training throughput is below threshold
                if max_train_tok_s < config.train.min_tok_s:
                    print(f"Early stop: max training throughput {max_train_tok_s:.1f} tok/s < min {config.train.min_tok_s:.1f} tok/s")
                    break
                # NOTE: inference throughput early stopping removed —
                # on CPU inference snapshots are inherently slow (~0.3 tok/s)
                # and should not cause early exit. Only training throughput
                # matters for detecting a genuine performance regression.

            step += 1
            tokens_seen += batch_size * config.data.sequence_length

            # Periodic throughput sampling — captures ramp-over-time trajectory.
            # Deduct snapshot wall time so tok/s reflects pure model computation.
            if sample_every is not None and (sample_every == 0 or step % sample_every == 0):
                elapsed = time.time() - train_start
                effective_elapsed = elapsed - snapshot_elapsed_total - batch_prep_elapsed_total
                tokens_added = tokens_seen - resume_tokens_seen
                # Use instantaneous throughput (tokens / compute time)
                step_tokens = batch_size * config.data.sequence_length
                if step_compute_s > 0:
                    train_tok_s = step_tokens / step_compute_s
                else:
                    train_tok_s = tokens_added / effective_elapsed if effective_elapsed > 0 else 0.0
                throughput_samples.append((step, train_tok_s, elapsed))
                if sample_every > 0 and step % (sample_every * 5) == 0:
                    print(f"  [SAMPLE] step={step} tok_s={train_tok_s:.1f} elapsed={elapsed:.0f}s", flush=True)

            # Compare tokens added in this stage against the stage target.
            # tokens_seen includes resume_tokens_seen from prior stages, so
            # tokens_added = tokens_seen - resume_tokens_seen.
            tokens_added = tokens_seen - resume_tokens_seen
            if tokens_added >= config.train.total_tokens:
                # Log the final step before exiting so W&B has complete data.
                step_tokens = batch_size * config.data.sequence_length
                if step % effective_log_every != 0:
                    # Extract loss once, before logging
                    _loss_for_log = loss.item() if loss is not None else 0.0
                    _log_step(
                        step,
                        tokens_seen,
                        resume_tokens_seen,
                        loss,
                        _loss_for_log,
                        lr,
                        grad_norm_sq,
                        has_grad,
                        config,
                        model,
                        device,
                        args,
                        amp_dtype,
                        effective_log_every,
                        train_start,
                        model_vocab_entropy,
                        loss_history,
                        tk_cache,
                        input_ids,
                        labels,
                        reasoning_mode,
                        reasoning_log_every,
                        stored,
                        grad_overlap,
                        snapshot_elapsed_total,
                        batch_prep_elapsed_total,
                        run=run,
                        step_tokens=step_tokens,
                        prep_elapsed=prep_elapsed,
                        step_compute_s=step_compute_s,
                    )
                print(f"Reached target tokens ({tokens_added:,} added / {tokens_seen:,} total). Stopping.")
                break

            # Fetch next batch
            batch = next(batch_iter)

    except KeyboardInterrupt:
        print(f"\nInterrupted at step {step}, tokens_seen={tokens_seen:,}")
    except Exception as exc:
        import traceback

        print(
            f"\nFATAL ERROR at step {step}, tokens_seen={tokens_seen:,}: {exc}",
            flush=True,
        )
        traceback.print_exc()
        raise
    finally:
        # Always finish W&B run so logs are flushed, even on exception.
        if run is not None:
            try:
                run.finish()
            except Exception:
                pass

    # ------------------------------------------------------------------
    # Final checkpoint
    # ------------------------------------------------------------------
    final_ckpt = Path(args.ckpt_dir) / f"final_{ckpt_slug}.pt"
    final_ckpt.parent.mkdir(parents=True, exist_ok=True)
    torch.save(
        {
            "step": step,
            "model_state": model.state_dict(),
            "optimizer_state": optimizer.state_dict(),
            "config": config.to_dict(),
            "best_val_loss": best_val_loss,
            "tokens_seen": tokens_seen,
            "run_name": run_name,
        },
        str(final_ckpt),
    )
    print(f"Final checkpoint: {final_ckpt}")

    # ------------------------------------------------------------------
    # W&B: log inference metrics from last snapshot
    # ------------------------------------------------------------------
    if snap_latency is not None:
        snap_actual_gen_tok_s = (snap_actual_gen / snap_latency) if (snap_actual_gen and snap_latency > 0) else None
        if run is not None:
            try:
                wandb.log(
                    {
                        "inference_pp_latency": snap_latency,
                        "inference_pp_tok_s": 1.0 / snap_latency if snap_latency and snap_latency > 0 else None,
                        "inference_gen_tok_s": snap_tok_s,
                        "inference_actual_gen_count": snap_actual_gen,
                    }
                )
            except Exception:
                # wandb.log() may fail if run was already finished or
                # wandb init failed. Skip gracefully.
                pass
        print(
            f"\n  Inference (from snapshot): {snap_latency}s ({snap_tok_s:.1f} tok/s requested, {snap_actual_gen or 0} tokens actually generated)",
            flush=True,
        )

    # run.finish() is now handled in the finally block above to avoid double-call.

    # ------------------------------------------------------------------
    # Metrics JSON
    # ------------------------------------------------------------------
    elapsed_total = time.time() - train_start
    effective_elapsed = elapsed_total - snapshot_elapsed_total - batch_prep_elapsed_total
    tokens_added = tokens_seen - resume_tokens_seen
    # Use instantaneous throughput (tokens / compute time) from last step
    step_tokens = batch_size * config.data.sequence_length
    if step_compute_s > 0:
        tok_per_sec = step_tokens / step_compute_s
    else:
        tok_per_sec = tokens_added / effective_elapsed if effective_elapsed > 0 else 0.0
    _loss_val = 0.0
    try:
        _loss_val = loss.item()
    except Exception as e:
        warnings.warn(f"Could not read loss value at step {step}: {e}. Using best_val_loss as fallback.")
        _loss_val = best_val_loss if best_val_loss < float("inf") else 1.0
    final_loss = _loss_val
    l3_mb = stored * (2 if args.dtype == "bf16" or getattr(args, "bf16", False) else 4) / (1024.0**2)
    efficiency_ratio = tok_per_sec / final_loss if final_loss > 0 else 0.0

    run_slug = args.wandb_run_name or ckpt_slug
    metrics = FinalMetrics(
        run_slug=run_slug,
        status="success",
        throughput_tok_s=round(tok_per_sec, 1),
        loss=round(final_loss, 6),
        params=stored,
        trainable_params=trainable,
        l3_mb=round(l3_mb, 2),
        efficiency_ratio=round(efficiency_ratio, 1),
        duration_s=round(elapsed_total, 1),
        tokens_seen=tokens_seen,
        steps=step,
        best_val_loss=round(best_val_loss, 6) if best_val_loss < float("inf") else None,
        timestamp=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        run_name=run_name,
        ckpt_slug=ckpt_slug,
        model=args.model,
        tokenizer_type=args.tokenizer_type,
        d_model=config.model.d_model,
        n_layers=config.model.n_layers,
        n_rounds=int(getattr(args, "n_rounds", None) or getattr(config.model, "n_rounds", 0) or 0),
        layer_types=list(model.layer_types) if hasattr(model, "layer_types") and isinstance(model.layer_types, (list, tuple)) else list(config.model.layer_types),
        window=config.model.window,
        d_ff=config.model.d_ff,
        d_state=config.model.d_state,
        lr=config.optim.lr,
        warmup=config.optim.warmup_steps,
        weight_decay=config.optim.weight_decay,
        grad_clip=config.optim.grad_clip,
        seq_len=config.data.sequence_length,
        tokens_per_step=config.train.tokens_per_step,
        total_tokens=config.train.total_tokens,
        dtype=args.dtype,
        use_checkpointing=args.use_checkpointing,
        compile=args.compile,
        num_epochs=getattr(args, "num_epochs", None),
        data_source=config.data.data_source,
        data_file=config.data.data_file,
        dataset_name=config.data.dataset_name,
        dataset_config=config.data.dataset_config,
        inference_pp_latency=snap_latency,
        inference_tok_s=snap_tok_s,
        inference_actual_gen_count=snap_actual_gen,
        throughput_samples=[{"step": s, "train_tok_s": t, "elapsed_s": e} for s, t, e in throughput_samples],
        batch_prep_elapsed_total=round(batch_prep_elapsed_total, 2),
        # Composition-specific flags
        mol_enabled=getattr(args, "mol_enabled", False),
        mol_d_thin=int(getattr(args, "mol_d_thin", 0) or 0),
        mol_n_blocks=int(getattr(args, "mol_n_blocks", 0) or 0),
        mol_k_active=int(getattr(args, "mol_k_active", 0) or 0),
        mol_n_shared=int(getattr(args, "mol_n_shared", 0) or 0),
        spark_density=float(getattr(args, "spark_density", 1.0) or 1.0),
        hapax=bool(getattr(args, "hapax", False)),
        hapax_window=int(getattr(args, "hapax_window", 0) or 0),
        lookup_ffn=bool(getattr(args, "lookup_ffn", False)),
        logo=bool(getattr(args, "logo", False)),
        logo_pool_ratio=int(getattr(args, "logo_pool_ratio", 0) or 0),
        venom_sparsity=float(getattr(args, "venom_sparsity", 0.0) or 0.0),
        stochastic_act=bool(getattr(args, "stochastic_act", False)),
        stochastic_sparsity=float(getattr(args, "stochastic_sparsity", 0.0) or 0.0),
        wasi_rank=int(getattr(args, "wasi_rank", 0) or 0),
        n_shared=int(getattr(args, "n_shared", 0) or 0),
        unlikelihood_alpha=float(getattr(args, "unlikelihood_alpha", 0.0) or 0.0),
        unlikelihood_level=str(getattr(args, "unlikelihood_level", "") or ""),
        unlikelihood_window=int(getattr(args, "unlikelihood_window", 0) or 0),
        gating_type=str(getattr(args, "gating_type", "") or ""),
        imitation_lambda=float(getattr(args, "imitation_lambda", 0.0) or 0.0),
        imitation_use_hidden_mse=bool(getattr(args, "imitation_use_hidden_mse", False)),
        sample_softmax=bool(getattr(args, "sample_softmax", False)),
        re_inject=bool(getattr(args, "re_inject", True)),
        adaptive_softmax=bool(getattr(args, "adaptive_softmax", False)),
        depth_scale=float(getattr(args, "depth_scale", 1.0) or 1.0),
    ).to_dict()

    metrics_dir = Path(args.wandb_dir) if args.wandb_dir else Path("wandb-data")
    _write_metrics(metrics, metrics_dir)

    print("\n" + "=" * 80)
    print(f"  EXPERIMENT COMPLETE: {run_slug}")
    print("  Status: SUCCESS")
    print(f"  Steps: {step} | Tokens: {tokens_seen:,} | Best val_loss: {best_val_loss:.4f}")
    print(f"  Throughput: {tok_per_sec:.0f} tok/s | Loss: {final_loss:.4f}")
    print(f"  Params: {stored:,} | L3: {l3_mb:.1f} MB")
    print(f"  Final checkpoint: {final_ckpt}")
    print("=" * 80 + "\n")


def _run_reasoning_step(
    model,
    optimizer,
    input_ids,
    labels,
    loss_mask,
    args,
    config,
    device,
    amp_dtype,
    use_cp,
    use_amp,
    model_vocab_entropy,
    step,
    tk_cache,
    reinforce_baseline: list[float],
    reinforce_ema_alpha: float,
) -> torch.Tensor:
    """Execute one Quiet-STaR-Lite reasoning step."""

    # Build thought+answer sequence using paired start/end markers
    think_min = args.think_min_len
    think_max = args.think_max_len
    think_temp = args.think_temperature
    think_top_p = args.think_top_p

    tokenizer = None

    # Get token IDs from PUA registry (never AMX vendor).
    from ..data.special_tokens import SPECIAL_TOKEN_PUA

    think_start_id = SPECIAL_TOKEN_PUA["<|atom:tinylab:v0:turn:assistant:reasoning:start|>"] - 0xF0000
    think_end_id = SPECIAL_TOKEN_PUA["<|atom:tinylab:v0:turn:assistant:reasoning:end|>"] - 0xF0000
    answer_start_id = SPECIAL_TOKEN_PUA["<|atom:tinylab:v0:turn:assistant:answer:start|>"] - 0xF0000
    answer_end_id = SPECIAL_TOKEN_PUA["<|atom:tinylab:v0:turn:assistant:answer:end|>"] - 0xF0000

    if any(
        x is None
        for x in [
            think_start_id,
            think_end_id,
            answer_start_id,
            answer_end_id,
        ]
    ):
        # Reasoning tokens not found in tokenizer. Fall back to standard
        # supervised training so the run does not crash.
        print(
            f"WARNING: reasoning tokens not found in tokenizer at step {step}. "
            f"Skipping Quiet-STaR-Lite reasoning and using standard supervised loss.",
            flush=True,
        )
        return _run_standard_step(
            model,
            optimizer,
            input_ids,
            labels,
            loss_mask,
            args,
            config,
            device,
            amp_dtype,
            use_cp,
            use_amp,
        )

    with torch.no_grad():
        generated_ids = input_ids.clone()

        # Use compiled body if available (torch.compile)
        use_compiled_body = args.compile and hasattr(model, "_compiled_body_fn")

        # Generate thought tokens
        think_tokens = [think_start_id]
        for _ in range(think_max):
            cap = args.seq_len_cap or config.data.sequence_length
            if generated_ids.shape[1] >= cap:
                break
            if use_compiled_body:
                hidden = model._compiled_body_fn(generated_ids, None)
            else:
                hidden = model.body(generated_ids, None)
            logits = model.tied_logits(hidden)
            last_logits = logits[0, -1, :] / think_temp

            probs = torch.softmax(last_logits, dim=-1)
            sorted_probs, sorted_indices = torch.sort(probs, descending=True)
            cum_probs = torch.cumsum(sorted_probs, dim=-1)
            cutoff_idx = torch.searchsorted(cum_probs, think_top_p, right=True)
            top_p_indices = sorted_indices[: cutoff_idx + 1]
            top_p_probs = probs[top_p_indices]
            top_p_sum = top_p_probs.sum()
            if top_p_sum > 0:
                top_p_probs = top_p_probs / top_p_sum
            else:
                # Fallback to uniform distribution if all probs are zero
                top_p_probs = torch.ones_like(top_p_probs) / len(top_p_probs)

            next_token = torch.multinomial(top_p_probs, 1).item()
            think_tokens.append(next_token)

            if next_token == think_end_id:
                break
            if len(think_tokens) >= think_max:
                break

        think_tensor = torch.tensor([think_tokens], dtype=torch.long, device=device)
        generated_ids = torch.cat([generated_ids, think_tensor], dim=1)

        # Append answer token
        answer_start = torch.tensor([[answer_start_id]], dtype=torch.long, device=device)
        generated_ids = torch.cat([generated_ids, answer_start], dim=1)

        # Generate answer tokens
        max_total_len = input_ids.shape[1] + think_max + 1 + 64
        while generated_ids.shape[1] < max_total_len:
            cap = args.seq_len_cap or config.data.sequence_length
            if generated_ids.shape[1] >= cap:
                break
            if use_compiled_body:
                hidden = model._compiled_body_fn(generated_ids, None)
            else:
                hidden = model.body(generated_ids, None)
            logits = model.tied_logits(hidden)
            last_logits = logits[0, -1, :]
            next_token = last_logits.argmax(dim=-1).item()
            if next_token == answer_end_id:
                break

            next_tok_tensor = torch.tensor([[next_token]], dtype=torch.long, device=device)
            generated_ids = torch.cat([generated_ids, next_tok_tensor], dim=1)

            if generated_ids.shape[1] >= max_total_len - 1:
                break

        # Append answer-end token
        answer_end_tensor = torch.tensor([[answer_end_id]], dtype=torch.long, device=device)
        generated_ids = torch.cat([generated_ids, answer_end_tensor], dim=1)

        # Apply seq_len_cap
        cap = args.seq_len_cap or config.data.sequence_length
        if generated_ids.shape[1] > cap:
            generated_ids = generated_ids[:, :cap]

        # Pad
        generated_ids = _pad_seq(generated_ids, model)

    # Find token positions
    think_start_pos = input_ids.shape[1]
    think_end_pos = think_start_pos + len(think_tokens)
    answer_start_pos = think_end_pos
    answer_end_pos = generated_ids.shape[1] - 1

    # Prepare inputs and labels
    augmented_input = generated_ids[:, :-1].contiguous()
    augmented_labels = generated_ids[:, 1:].contiguous()
    augmented_input = _pad_seq(augmented_input, model)
    augmented_labels = _pad_seq(augmented_labels, model)

    # Build graded mask
    graded = torch.zeros(1, generated_ids.shape[1], device=device)
    graded[0, think_start_pos:answer_end_pos] = 1.0
    graded = graded.flatten()

    optimizer.zero_grad()

    if use_amp:
        with torch.autocast(device_type="cpu", dtype=amp_dtype):
            orig_len = generated_ids.shape[1] - 1
            full_mask = torch.cat(
                [
                    graded[:orig_len],
                    torch.zeros(augmented_input.shape[1] - orig_len, device=device),
                ]
            ).contiguous()
            loss = model.loss(
                augmented_input,
                augmented_labels,
                None,
                loss_mask=full_mask,
                use_checkpointing=use_cp,
            )

            answer_input = generated_ids[:, answer_start_pos:answer_end_pos].contiguous()
            answer_label = generated_ids[:, answer_start_pos + 1 : answer_end_pos + 1].contiguous()
            if answer_input.shape[1] > 0:
                graded_answer = graded[answer_start_pos + 1 : answer_end_pos + 1].contiguous()
                answer_loss = model.loss(
                    answer_input,
                    answer_label,
                    None,
                    loss_mask=graded_answer,
                    use_checkpointing=use_cp,
                )
            else:
                answer_loss = torch.tensor(0.0, device=device)
    else:
        orig_len = generated_ids.shape[1] - 1
        full_mask = torch.cat(
            [
                graded[:orig_len],
                torch.zeros(augmented_input.shape[1] - orig_len, device=device),
            ]
        ).contiguous()
        loss = model.loss(
            augmented_input,
            augmented_labels,
            None,
            loss_mask=full_mask,
            use_checkpointing=use_cp,
        )

        answer_input = generated_ids[:, answer_start_pos:answer_end_pos].contiguous()
        answer_label = generated_ids[:, answer_start_pos + 1 : answer_end_pos + 1].contiguous()
        if answer_input.shape[1] > 0:
            graded_answer = graded[answer_start_pos + 1 : answer_end_pos + 1].contiguous()
            answer_loss = model.loss(
                answer_input,
                answer_label,
                None,
                loss_mask=graded_answer,
                use_checkpointing=use_cp,
            )
        else:
            answer_loss = torch.tensor(0.0, device=device)

    # Compute REINFORCE advantage: zero-centered using EMA baseline.
    # advantage = -(answer_loss - baseline) so lower answer loss gives
    # positive advantage → reinforce good thoughts.
    # EMA baseline tracks running average of past answer_loss values.
    answer_loss_val = answer_loss.item()
    alpha = reinforce_ema_alpha
    baseline_val = reinforce_baseline[0]
    baseline_val = alpha * baseline_val + (1 - alpha) * answer_loss_val
    reinforce_baseline[0] = baseline_val
    advantage = -(answer_loss_val - baseline_val)

    # Clip advantage to prevent large updates (wiki: "advantage_clipping")
    clip_val = getattr(args, "reinforce_advantage_clip", 5.0)
    advantage = max(-clip_val, min(clip_val, advantage))

    # Apply REINFORCE bonus to the base sequence loss so the model learns
    # to generate useful thoughts, not just copy the base CE signal.
    return loss + advantage


def _run_standard_step(
    model,
    optimizer,
    input_ids,
    labels,
    loss_mask,
    args,
    config,
    device,
    amp_dtype,
    use_cp,
    use_amp,
) -> torch.Tensor:
    """Execute one standard supervised training step."""
    from ..training.next_token import align_next_token, scores_last_position

    optimizer.zero_grad()
    idx, tgt, graded = align_next_token(
        input_ids,
        labels,
        loss_mask,
        last_position_only=scores_last_position(model),
    )

    def _compiled_next_token_loss():
        loss_fn = model._compiled_loss_fn
        return loss_fn(idx, tgt, None, loss_mask=graded)

    # compiled_loss chunks the vocab projection at 512 tokens.
    # enable_compile() in main.py wraps it with torch.compile so the full
    # forward+backward graph runs compiled. use_compiled is True when
    # --compile is set and the model has _compiled_loss_fn.
    use_compiled = args.compile and hasattr(model, "_compiled_loss_fn")

    if use_amp:
        with torch.autocast(device_type="cpu", dtype=amp_dtype):
            if use_compiled:
                loss = _compiled_next_token_loss()
            elif (
                hasattr(model, "imitation_loss")
                and (getattr(args, "imitation_lambda", 0) or 0) > 0
            ):
                loss = model.imitation_loss(
                    idx,
                    tgt,
                    None,
                    loss_mask=graded,
                    use_checkpointing=use_cp,
                    imitation_lambda=getattr(args, "imitation_lambda", 0.5) or 0.5,
                    use_hidden_mse=getattr(args, "imitation_use_hidden_mse", False),
                )
            elif (
                hasattr(model, "unlikelihood_loss")
                and (getattr(args, "unlikelihood_alpha", 0) or 0) > 0
            ):
                loss = model.unlikelihood_loss(
                    idx,
                    tgt,
                    None,
                    loss_mask=graded,
                    use_checkpointing=use_cp,
                    unlikelihood_alpha=getattr(args, "unlikelihood_alpha", 0.1) or 0.1,
                    unlikelihood_level=getattr(args, "unlikelihood_level", "token"),
                    unlikelihood_window=getattr(args, "unlikelihood_window", 128),
                )
            elif getattr(args, "loss", "cross_entropy") == "bce" and hasattr(model, "bce_loss"):
                loss = model.bce_loss(
                    idx,
                    tgt,
                    None,
                    loss_mask=graded,
                    use_checkpointing=use_cp,
                )
            else:
                loss = model.loss(
                    idx,
                    tgt,
                    None,
                    loss_mask=graded,
                    use_checkpointing=use_cp,
                )
    else:
        if use_compiled:
            loss = _compiled_next_token_loss()
        elif (
            hasattr(model, "imitation_loss")
            and (getattr(args, "imitation_lambda", 0) or 0) > 0
        ):
            loss = model.imitation_loss(
                idx,
                tgt,
                None,
                loss_mask=graded,
                use_checkpointing=use_cp,
                imitation_lambda=getattr(args, "imitation_lambda", 0.5) or 0.5,
                use_hidden_mse=getattr(args, "imitation_use_hidden_mse", False),
            )
        elif (
            hasattr(model, "unlikelihood_loss")
            and (getattr(args, "unlikelihood_alpha", 0) or 0) > 0
        ):
            loss = model.unlikelihood_loss(
                idx,
                tgt,
                None,
                loss_mask=graded,
                use_checkpointing=use_cp,
                unlikelihood_alpha=getattr(args, "unlikelihood_alpha", 0.1) or 0.1,
                unlikelihood_level=getattr(args, "unlikelihood_level", "token"),
                unlikelihood_window=getattr(args, "unlikelihood_window", 128),
            )
        elif getattr(args, "loss", "cross_entropy") == "bce" and hasattr(model, "bce_loss"):
            loss = model.bce_loss(
                idx,
                tgt,
                None,
                loss_mask=graded,
                use_checkpointing=use_cp,
            )
        else:
            loss = model.loss(
                idx,
                tgt,
                None,
                loss_mask=graded,
                use_checkpointing=use_cp,
            )

    return loss


def _log_step(
    step,
    tokens_seen,
    resume_tokens_seen,
    loss,
    loss_val,
    lr,
    grad_norm_sq,
    has_grad,
    config,
    model,
    device,
    args,
    amp_dtype,
    effective_log_every,
    train_start,
    model_vocab_entropy,
    loss_history,
    tk_cache,
    input_ids,
    labels,
    reasoning_mode,
    reasoning_log_every,
    stored,
    grad_overlap,
    snapshot_elapsed_total: float = 0.0,
    batch_prep_elapsed_total: float = 0.0,
    run=None,
    step_tokens: int = 0,
    prep_elapsed: float = 0.0,
    step_compute_s: float = 0.0,
) -> tuple[float, float, float, float, float, float, float, int]:
    """Log per-step metrics to W&B and console.

    Returns (tok_per_sec, l3_mb, efficiency_ratio, alpha,
    prompt_latency_s, gen_elapsed, gen_tok_s, gen_count, wall_tok_s).
    """
    from .scheduler import compute_alpha

    elapsed = time.time() - train_start
    effective_elapsed = elapsed - snapshot_elapsed_total - batch_prep_elapsed_total
    tokens_added = tokens_seen - resume_tokens_seen

    # Instantaneous throughput: tokens in this step / compute time for this step.
    if step_compute_s > 0 and step_tokens > 0:
        tok_per_sec = step_tokens / step_compute_s
    else:
        tok_per_sec = tokens_added / effective_elapsed if effective_elapsed > 0 else 0

    # Wall-clock average throughput: total tokens added / total elapsed since training start.
    wall_tok_s = tokens_added / elapsed if elapsed > 0 else 0

    # Per-step gradient stats — accumulate on device, extract once
    grad_norm_sq_tensor = None
    for p in model.parameters():
        if p.grad is not None:
            if grad_norm_sq_tensor is None:
                grad_norm_sq_tensor = p.grad.norm() ** 2
            else:
                grad_norm_sq_tensor = grad_norm_sq_tensor + p.grad.norm() ** 2
    grad_norm = grad_norm_sq_tensor.sqrt().item() if grad_norm_sq_tensor is not None else 0.0

    loss_val = float(loss_val)  # ensure scalar
    normalized_loss = loss_val / model_vocab_entropy

    # Pareto metrics
    l3_mb = stored * (2 if args.dtype == "bf16" or getattr(args, "bf16", False) else 4) / (1024.0**2)
    efficiency_ratio = tok_per_sec / loss_val if loss_val > 0 else 0.0

    loss_history.append((tokens_seen, loss_val))
    alpha = compute_alpha(loss_history, window=50)

    if run is not None:
        wandb.log({
            "loss": loss_val,
            "normalized_loss": normalized_loss,
            "lr": lr,
            "tokens_seen": tokens_seen,
            "step": step,
            "throughput_tok_s": tok_per_sec,
            "wall_tok_s": wall_tok_s,
            "grad_norm": grad_norm,
            "grad_overlap": grad_overlap,
            "elapsed_s": elapsed,
            "alpha": alpha,
            "l3_mb": l3_mb,
            "efficiency_ratio": efficiency_ratio,
            # Timing breakdown
            "prep_elapsed_s": prep_elapsed,
            "batch_prep_elapsed_total": batch_prep_elapsed_total,
            # Pareto metrics (logged every step)
            "pareto_throughput": tok_per_sec,
            "pareto_intelligence": 1.0 / max(loss_val, 1e-10),
            "pareto_memory_efficiency": 1.0 / max(l3_mb, 1e-10),
            "pareto_compute_efficiency": 1.0 / max(stored, 1),
            "pareto_tps_lps": efficiency_ratio,
        }, step=step)

    print(
        f"Step {step:>8d} | "
        f"Loss {loss_val:.4f} ({normalized_loss:.3f} norm) | "
        f"LR {lr:.6e} | "
        f"Toks {tokens_seen:>12d} | "
        f"{tok_per_sec:.0f} tok/s ({wall_tok_s:.0f} wt/s) | "
        f"Gnorm {grad_norm:.4f} | "
        f"Compute {step_compute_s:.1f}s | "
        f"Prep {prep_elapsed:.2f}s | "
        f"Elapsed {elapsed:.0f}s",
        flush=True,
    )

    # Model I/O snapshots — disabled by default (snapshot_every=0) because
    # text generation on CPU is slow and adds significant overhead during
    # training.  Set snapshot_every > 0 in the config to enable for debugging.
    snap_latency: float | None = None
    snap_tok_s: float | None = None
    snap_gen_elapsed: float | None = None
    snap_actual_gen: int | None = None
    snap_text: str = ""
    if config.train.snapshot_every > 0 and step % config.train.snapshot_every == 0 and step > 0:
        _name = type(model).__name__
        _is_slow = any(
            _k in _name
            for _k in [
                "RLTModel",
                "CoconutModel",
                "FPRMModel",
                "LotusModel",
                "CodiModel",
                "SimCoTModel",
                "CompositionModel",
                "SandwichModel",
            ]
        )
        _snap_tokens = 16 if _is_slow else 64
        _snap_result = full_io_snapshot(
            model,
            input_ids,
            labels,
            tk_cache.get("tokenizer") if tk_cache else None,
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
            snap_text, snap_latency, snap_gen_elapsed, snap_tok_s, snap_actual_gen = (
                _snap_result[0],  # full text block
                _snap_result[1],  # prompt_latency (snap_latency)
                _snap_result[2],  # gen_elapsed
                _snap_result[3],  # gen_tok_s
                _snap_result[4],  # gen_count
            )
        else:
            snap_text = ""
            snap_latency = None
            snap_gen_elapsed = None
            snap_tok_s = None
            snap_actual_gen = None

        if step % max(1, effective_log_every * 2) == 0:
            print(f"\n  {'─' * 76}", flush=True)
            print(
                f"  I/O SNAPSHOT — step {step}  |  tokens_seen={tokens_seen:,}",
                flush=True,
            )
            print(f"  {'─' * 76}", flush=True)
            print(
                _snap_result if isinstance(_snap_result, str) else _snap_result[0],
                flush=True,
            )
            print(f"  {'─' * 76}", flush=True)
            print(flush=True)

    return (
        tok_per_sec,
        l3_mb,
        efficiency_ratio,
        alpha,
        snap_latency,  # prompt_latency_s
        snap_tok_s,    # gen_tok_s
        snap_gen_elapsed or 0.0,  # gen_elapsed
        snap_actual_gen,
        snap_text,
        wall_tok_s,
    )


def _run_validation(
    step,
    model,
    dataset,
    config,
    device,
    run,
    best_val_loss,
    ckpt_slug,
    run_name,
    args,
    train_start,
    loss,
    model_vocab_entropy,
    tok_per_sec,
    l3_mb,
    efficiency_ratio,
    alpha,
    snap_latency,
    snap_tok_s,
    snap_actual_gen,
    snap_text,
    stored,
    optimizer,
    tokens_seen,
    input_ids,
    labels,
    tk_cache,
    wall_tok_s: float = 0.0,
) -> tuple:
    """Run validation, ICL probes, checkpointing, and Pareto scoring.

    Returns updated (best_val_loss, snap_latency, snap_tok_s, snap_actual_gen, snap_text).
    """
    val_loss = evaluate(
        model,
        dataset,
        config,
        config.train.val_tokens,
        device,
    )

    # Per-layer gradient mean (logged at validation steps only).
    # evaluate() runs forward+backward so gradients are fresh.
    if run is not None and hasattr(model, "blocks"):
        layer_grads = {}
        for i, block in enumerate(model.blocks):
            grad_vals = []
            for p in block.parameters():
                if p.grad is not None:
                    grad_vals.append(p.grad.abs().mean())  # stays on device
            if grad_vals:
                # Stack on device, extract once
                layer_grads[f"grad_mean/block_{i}"] = torch.stack(grad_vals).mean().item()
        wandb.log(layer_grads, step=step)

    if run is not None:
        wandb.log({"val_loss": val_loss}, step=step)
    print(f"  Val loss: {val_loss:.4f} (best: {best_val_loss:.4f})")

    icl_results = icl_probes(model, config, device)
    if run is not None and icl_results:
        wandb.log(icl_results, step=step)
    acc = icl_results.get("icl_accuracy", 0.0)
    sacc = icl_results.get("icl_sum_accuracy", 0.0)
    print(f"  ICL probes: reverse_acc={acc:.3f}, sum_acc={sacc:.3f}")

    # Inference metrics to W&B — only run when snapshot_every > 0
    if config.train.snapshot_every > 0:
        _is_slow = any(
            _k in type(model).__name__
            for _k in [
                "RLTModel",
                "CoconutModel",
                "FPRMModel",
                "LotusModel",
                "CodiModel",
                "SimCoTModel",
                "CompositionModel",
                "SandwichModel",
            ]
        )
        _wbtoks = 16 if _is_slow else 64
        _wb_snap = full_io_snapshot(
            model,
            input_ids,
            labels,
            tk_cache.get("tokenizer") if tk_cache else None,
            device=device,
            max_new_tokens=_wbtoks,
            tokenizer_type=args.tokenizer_type,
            tokenizer_cache=tk_cache,
            reasoning_mode=False,
            think_temp=getattr(args, "think_temperature", 0.7),
            think_top_p=getattr(args, "think_top_p", 0.95),
            return_latency=True,
        )
        if isinstance(_wb_snap, tuple):
            _slat, _stoks, _sagen = _wb_snap[1], _wb_snap[3], _wb_snap[4]
            snap_latency = _slat
            snap_tok_s = _stoks
            snap_actual_gen = _sagen
        else:
            snap_latency = None
            snap_tok_s = None
            snap_actual_gen = None

    _train_tok_s = max(1, tok_per_sec)
    _infer_tok_s = snap_tok_s if snap_tok_s else 1
    # Extract loss once, reuse for both Pareto and W&B logging
    _train_loss = loss.item() if loss is not None else 0
    _l3 = l3_mb
    _params = stored
    _tps_lps = efficiency_ratio

    # 6-axis Pareto score (using training loss, not validation loss)
    try:
        from ..bench.utils.score import pareto_score as _pareto_fn
        _pareto = _pareto_fn({
            "throughput_tok_s": _train_tok_s,
            "inference_tok_s": _infer_tok_s,
            "loss": _train_loss,
            "l3_mb": _l3,
            "params": _params,
            "efficiency_ratio": _tps_lps,
        })
    except Exception:
        _pareto = 0.0

    if run is not None:
        wandb.log(
            {
                "throughput_tok_s": tok_per_sec,
                "wall_tok_s": wall_tok_s,
                "loss": _train_loss,
                "l3_mb": l3_mb,
                "efficiency_ratio": efficiency_ratio,
                "inference_pp_latency": snap_latency,
                "inference_pp_tok_s": 1.0 / snap_latency if snap_latency and snap_latency > 0 else None,
                "inference_gen_tok_s": snap_tok_s,
                "inference_actual_gen_count": snap_actual_gen,
                "pareto_score": _pareto,
                "pareto_throughput": _train_tok_s,
                "pareto_inference": _infer_tok_s,
                "pareto_intelligence": 1.0 / max(_train_loss, 1e-10),
                "pareto_memory_efficiency": 1.0 / max(_l3, 1e-10),
                "pareto_compute_efficiency": 1.0 / max(_params, 1),
                "pareto_tps_lps": 1.0 / max(_tps_lps, 1e-10),
                "alpha": alpha,
            },
            step=step,
        )
    if snap_latency:
        # Extract just the generation text from the snapshot block
        gen_text = ""
        if snap_text:
            lines_list = snap_text.split("\n")
            in_gen = False
            for ln in lines_list:
                if "[GENERATION" in ln:
                    in_gen = True
                    continue
                if in_gen and ln.strip():
                    gen_text = ln.strip()
                    break
        if gen_text:
            print(f"  Inference: {snap_latency:.3f}s ({snap_tok_s:.1f} tok/s, {snap_actual_gen or 0} gen) → {gen_text}")
        else:
            print(f"  Inference: {snap_latency:.3f}s ({snap_tok_s:.1f} tok/s, {snap_actual_gen or 0} gen)")
        print(f"  Pareto score: {_pareto:.4f}")

    if val_loss < best_val_loss:
        best_val_loss = val_loss
        ckpt_path = Path(args.ckpt_dir) / f"best_{ckpt_slug}.pt"
        ckpt_path.parent.mkdir(parents=True, exist_ok=True)
        torch.save(
            {
                "step": step,
                "model_state": model.state_dict(),
                "optimizer_state": optimizer.state_dict(),
                "config": config.to_dict(),
                "best_val_loss": best_val_loss,
                "tokens_seen": tokens_seen,
                "run_name": run_name,
            },
            str(ckpt_path),
        )
        print(f"  New best checkpoint saved to {ckpt_path}")

    if step > 0 and step % config.train.ckpt_every == 0:
        ckpt_path = Path(args.ckpt_dir) / f"ckpt_{ckpt_slug}__step{step:07d}.pt"
        ckpt_path.parent.mkdir(parents=True, exist_ok=True)
        torch.save(
            {
                "step": step,
                "model_state": model.state_dict(),
                "optimizer_state": optimizer.state_dict(),
                "config": config.to_dict(),
                "best_val_loss": best_val_loss,
                "tokens_seen": tokens_seen,
                "run_name": run_name,
            },
            str(ckpt_path),
        )
        print(f"  Checkpoint saved: {ckpt_path}")

    return best_val_loss, snap_latency, snap_tok_s, snap_actual_gen, snap_text
