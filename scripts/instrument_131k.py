#!/usr/bin/env python3
"""Quick per-step timing for 131k context training components.

Usage:
    python scripts/instrument_131k.py

Times: tokenizer, data loading, model build, forward, backward.
"""

import time
import os
import sys
from pathlib import Path

os.environ["PYTHONUNBUFFERED"] = "1"
os.environ["OMP_NUM_THREADS"] = "16"
os.environ["MKL_NUM_THREADS"] = "16"

t0 = time.monotonic()

def T(label):
    e = time.monotonic() - t0
    print(f"[{e:7.1f}s] {label}", flush=True)

# 1. Config
T("Loading config...")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from tinylab.train.config import Config, apply_cli_overrides
from tinylab.config import Config as AppConfig

config = Config()
T("Config loaded")

# 2. Apply overrides for v2 at 131k context
import argparse
args = argparse.Namespace(
    model="v2",
    total_tokens=500000,
    seq_len=131072,
    d_model=512,
    n_layers=6,
    dtype="bf16",
    lr=3e-4,
    warmup=2000,
    weight_decay=0.1,
    grad_clip=1.0,
    data_source="local",
    data_file=str(Path(__file__).resolve().parent.parent / "tinylab" / "data" / "synthetic_worked.jsonl"),
    dataset_name="local/synthetic",
    dataset_config=None,
    log_every=10,
    eval_every=50,
    num_epochs=0,
    tokens_per_step=None,
    min_tok_s=None,
    wandb_project=None,
    wandb_entity=None,
    bf16=True,
    wandb_offline=True,
    use_checkpointing=False,
    compile=False,
    dff=None,
    window=None,
    encoder_layers=None,
    decoder_layers=None,
    readout=None,
    sliding_window=None,
    d_state=None,
    act=None,
    layer_types=None,
    depth_mu=None, depth_sigma=None, depth_lambda=None,
    early_exit=False,
    exit_threshold=None, exit_patience=None, max_r=None,
    prelude_layers=None, core_blocks=None, loop_r=None, coda_layers=None,
    moe_routing=False, moe_routes=None,
    fprm=False, max_iter=64, fp_thresh=1e-4,
    training_mode="det", stepsize=0.01, stepsize_decay=0.99,
    decay_patience=3, init_std=0.02, fixed_init=False,
    yarn_factor=None, yarn_temp=None, yarn_mode=None,
    nope_layers=None, nope_log_a=None, extension_mode=None,
    adaptive_softmax=False, loss="cross_entropy",
    tokenizer_type=None,
)

T("Applying overrides...")
apply_cli_overrides(args, config)
T("Overrides applied")

# 3. Model kwargs
from tinylab.train.config import assemble_model_kwargs
T("Assembling model kwargs...")
model_kwargs = assemble_model_kwargs(args, config)
T("Model kwargs assembled")

# 4. Tokenizer
from tinylab.catalog import tokenizer_for, trainable_names
assert args.model in trainable_names()
tok_type = args.tokenizer_type or tokenizer_for(args.model)
T(f"Tokenizer: {tok_type}")

# 5. Dataset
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

# 6. Build model
from tinylab.train.models import build_model, count_params
T("Building model...")
model = build_model(config, args.model, **model_kwargs)
model = model.to("cpu")
stored, trainable = count_params(model)
T(f"Model built: {stored:,} stored, {trainable:,} trainable")

# 7. Get one batch
T("Fetching first batch...")
seq = next(iter(dataset))
batch = dataset.create_training_batch(seq)
T(f"First batch: input_ids shape={batch['input_ids'].shape}")

# 8. Warmup forward (use body() + loss, not model())
T("Warmup forward pass...")
import torch
with torch.no_grad():
    mask = None  # V2Model has no attention mask
    out = model.body(batch["input_ids"], mask)
T(f"Forward done: hidden shape={out.shape}")

# 9. Loss + backward (use tied_logits for vocab projection)
T("Computing loss...")
import torch.nn.functional as F
h = out.reshape(-1, config.model.d_model)
logits = model.tied_logits(h)  # [T, vocab]
loss = F.cross_entropy(logits, batch["input_ids"].view(-1))
T(f"Loss: {loss.item():.4f}")

T("Running backward...")
loss.backward()
T("Backward done ✅")

# 10. Measure step throughput
T("Measuring step throughput...")
start = time.monotonic()
with torch.no_grad():
    out = model.body(batch["input_ids"], None)
loss = F.cross_entropy(
    model.tied_logits(out.reshape(-1, config.model.d_model)),
    batch["input_ids"].view(-1),
)
loss.backward()
step_time = time.monotonic() - start
tok_s = config.data.sequence_length / step_time
T(f"Step time: {step_time:.2f}s ({tok_s:.0f} tok/s)")

print(f"\n{'=' * 70}")
print("TIMING SUMMARY")
print(f"{'=' * 70}")
print(f"  Seq len:     {config.data.sequence_length:,}")
print(f"  D model:     {config.model.d_model}")
print(f"  N layers:    {config.model.n_layers}")
print(f"  Model params: {stored:,} stored / {trainable:,} trainable")
print(f"  Step time:   {step_time:.2f}s ({tok_s:.0f} tok/s)")
print(f"  Backward:    ✅ done (no hang)")
print(f"{'=' * 70}")
