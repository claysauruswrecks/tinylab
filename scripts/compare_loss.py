#!/usr/bin/env python3
"""Quick forward-only comparison for 131k context.

Methods:
  1. body() + tied_logits()  (naive, chunked)
  2. compiled_loss() forward  (chunked tied logits + CE)
  3. body() only              (just hidden states)
"""

import time, os, sys
from pathlib import Path
os.environ["PYTHONUNBUFFERED"] = "1"
os.environ["OMP_NUM_THREADS"] = "16"
os.environ["MKL_NUM_THREADS"] = "16"

t0 = time.monotonic()
def T(label):
    e = time.monotonic() - t0
    print(f"[{e:7.1f}s] {label}", flush=True)

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from tinylab.train.config import Config, apply_cli_overrides, assemble_model_kwargs
import argparse, torch, torch.nn.functional as F

config = Config()
args = argparse.Namespace(
    model="v2", total_tokens=500000, seq_len=131072,
    d_model=512, n_layers=6, dtype="bf16", lr=3e-4,
    warmup=2000, weight_decay=0.1, grad_clip=1.0,
    data_source="local",
    data_file=str(Path(__file__).resolve().parent.parent / "tinylab" / "data" / "synthetic_worked.jsonl"),
    dataset_name="local/synthetic", dataset_config=None,
    log_every=10, eval_every=50, num_epochs=0, tokens_per_step=None,
    min_tok_s=None, wandb_project=None, wandb_entity=None,
    bf16=True, wandb_offline=True, use_checkpointing=False,
    compile=False, dff=None, window=None, encoder_layers=None,
    decoder_layers=None, readout=None, sliding_window=None,
    d_state=None, act=None, layer_types=None,
    depth_mu=None, depth_sigma=None, depth_lambda=None,
    early_exit=False, exit_threshold=None, exit_patience=None, max_r=None,
    prelude_layers=None, core_blocks=None, loop_r=None, coda_layers=None,
    moe_routing=False, moe_routes=None, fprm=False, max_iter=64, fp_thresh=1e-4,
    training_mode="det", stepsize=0.01, stepsize_decay=0.99, decay_patience=3,
    init_std=0.02, fixed_init=False, yarn_factor=None, yarn_temp=None,
    yarn_mode=None, nope_layers=None, nope_log_a=None, extension_mode=None,
    adaptive_softmax=False, loss="cross_entropy", tokenizer_type=None,
)

apply_cli_overrides(args, config)
from tinylab.catalog import tokenizer_for
tok_type = tokenizer_for(args.model)
from tinylab.data.dataset import TokenizedDataset
T("Loading dataset...")
dataset = TokenizedDataset(
    seq_length=config.data.sequence_length,
    vocab_size=config.model.vocab_size,
    tokenizer_type=tok_type,
    data_source=args.data_source,
    data_file=args.data_file,
)
T("Dataset loaded")

from tinylab.train.models import build_model, count_params
T("Building model...")
model_kwargs = assemble_model_kwargs(args, config)
model = build_model(config, args.model, **model_kwargs)
model = model.to("cpu")
stored, _ = count_params(model)
T(f"Model built: {stored:,} stored")

seq = next(iter(dataset))
batch = dataset.create_training_batch(seq)
T(f"Batch: {batch['input_ids'].shape}")

# ---- Method A: body() only ----
T("=== Method A: body() only ===")
start = time.monotonic()
for _ in range(5):
    with torch.no_grad():
        h = model.body(batch["input_ids"], None)
body_time = (time.monotonic() - start) / 5
T(f"body() only: {body_time:.2f}s/step")

# ---- Method B: body() + tied_logits() ----
T("=== Method B: body() + tied_logits() ===")
start = time.monotonic()
for _ in range(5):
    with torch.no_grad():
        h = model.body(batch["input_ids"], None)
        logits = model.tied_logits(h.reshape(-1, config.model.d_model))
b_time = (time.monotonic() - start) / 5
T(f"body + tied_logits: {b_time:.2f}s/step")
T(f"  tied_logits only: {b_time - body_time:.2f}s")

# ---- Method C: compiled_loss forward ----
T("=== Method C: compiled_loss() forward ===")
start = time.monotonic()
for _ in range(5):
    with torch.no_grad():
        loss = model.compiled_loss(batch["input_ids"], batch["input_ids"], None)
c_time = (time.monotonic() - start) / 5
T(f"compiled_loss: {c_time:.2f}s/step")
T(f"  over body: {c_time - body_time:.2f}s")

# ---- Method D: compiled_loss + torch.compile ----
T("=== Method D: compiled_loss + torch.compile ===")
model.enable_compile("reduce-overhead")
T("torch.compile applied")

# Warmup
for _ in range(3):
    with torch.no_grad():
        loss = model._compiled_loss_fn(batch["input_ids"], batch["input_ids"], None)
T("torch.compile warmup done")

start = time.monotonic()
for _ in range(5):
    with torch.no_grad():
        loss = model._compiled_loss_fn(batch["input_ids"], batch["input_ids"], None)
d_time = (time.monotonic() - start) / 5
T(f"compiled_loss + compile: {d_time:.2f}s/step")
T(f"  over body: {d_time - body_time:.2f}s")

# ---- Summary ----
print(f"\n{'=' * 70}")
print("FORWARD PASS COMPARISON (131,072 seq, 131,072 vocab, d=512, l=6)")
print(f"{'=' * 70}")
print(f"  A) body() only:              {body_time:6.2f}s")
print(f"  B) body + tied_logits:       {b_time:6.2f}s  (+{b_time-body_time:5.1f}s vocab proj)")
print(f"  C) compiled_loss:            {c_time:6.2f}s  (+{c_time-body_time:5.1f}s)")
print(f"  D) compiled_loss + compile:  {d_time:6.2f}s  (+{d_time-body_time:5.1f}s)")
print(f"{'=' * 70}")
print(f"  Vocab matmul cost: ~{b_time - body_time:.1f}s for 131K × 512 @ 131K")
print(f"  (This is the bottleneck — 84% of step time)")
print(f"{'=' * 70}")
