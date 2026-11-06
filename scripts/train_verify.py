"""Quick training verification — 20 steps on v1, no dataset download needed.

Uses synthetic random tensors to verify the full training loop works:
model init → forward → loss → backward → optimizer step → gradient clipping → W&B log → checkpoint.

Run: cd tinylab && .venv/bin/python -m tinylab.train_verify
"""

from __future__ import annotations

import os
import time
from pathlib import Path

import torch

from tinylab.config import ModelConfig
from tinylab.model.v1.core import V1Model, V1Config
from tinylab.model.swa import swa_mask
from tinylab.training.next_token import align_next_token
from tinylab.train import _load_env, CosineWarmupScheduler, count_params

# Load .env for W&B key
_env = _load_env(Path(__file__).parent.parent / ".env")
for k, v in _env.items():
    if k not in os.environ:
        os.environ[k] = v


def main():
    # ---- Model config ----
    c = ModelConfig(
        d_model=256,
        n_layers=6,
        layer_types=("swa", "lin", "swa", "lin", "swa", "lin"),
        q_heads=2,
        d_head=32,
        kv_heads=1,
        window=256,
        d_state=32,
        d_ff=640,
        vocab_size=16384,
        readout="tied",
        rms_eps=1e-6,
        rope_base=10000.0,
    )
    v1c = V1Config(
        d_model=c.d_model,
        n_layers=c.n_layers,
        layer_types=tuple("banded_swa" if t == "swa" else "vectorized_lin" for t in c.layer_types),
        q_heads=c.q_heads,
        d_head=c.d_head,
        kv_heads=c.kv_heads,
        window=c.window,
        d_state=c.d_state,
        d_ff=c.d_ff,
        vocab_size=c.vocab_size,
        readout=c.readout,
        rms_eps=c.rms_eps,
        rope_base=c.rope_base,
    )

    model = V1Model(v1c)
    stored, trainable = count_params(model)
    print(f"v1 model: {stored:,} stored, {trainable:,} trainable")

    # ---- Data (synthetic) ----
    seq_len = 256
    B = 1
    device = torch.device("cpu")
    model = model.to(device)
    for p in model.parameters():
        p.requires_grad = True

    # ---- Optimizer & scheduler ----
    optimizer = torch.optim.AdamW(model.parameters(), lr=3e-3, weight_decay=0.1, betas=(0.9, 0.95))
    scheduler = CosineWarmupScheduler(warmup_steps=10, total_steps=20, base_lr=3e-3)

    # ---- W&B ----
    key = _env.get("WANDB_API_KEY", "")
    if key:
        import wandb

        wandb.login(key=key, anonymous="allow")
        run = wandb.init(
            project="m2r-verify",
            name="v1-verify-20steps",
            config={
                "model": "v1",
                "stored_params": stored,
                "trainable_params": trainable,
            },
        )
        print("W&B run started")
    else:
        run = None
        print("WARNING: no W&B key — skipping logging")

    # ---- Training loop ----
    print("\n--- Training loop (20 steps) ---")
    t0 = time.time()
    for step in range(20):
        # Synthetic batch
        tokens = torch.randint(0, v1c.vocab_size, (B, seq_len))
        idx, tgt, graded = align_next_token(tokens, tokens, None)
        mask = swa_mask(c, dtype=torch.float32, device=device)

        optimizer.zero_grad()
        loss = model.full_loss(idx, tgt, mask, loss_mask=graded)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)

        lr = scheduler.get_lr(step)
        for pg in optimizer.param_groups:
            pg["lr"] = lr
        optimizer.step()

        grad_norm = torch.nn.utils.clip_grad_norm_(model.parameters(), 1e9).item()

        if step % 5 == 0 or step == 19:
            print(
                f"  Step {step:>3d} | loss={loss.item():.4f} | lr={lr:.2e} | grad_norm={grad_norm:.4f} | time={time.time() - t0:.1f}s"
            )

        if run:
            wandb.log({"loss": loss.item(), "lr": lr, "grad_norm": grad_norm}, step=step)

    total_time = time.time() - t0
    steps_per_sec = 20 / total_time
    print(f"\nDone: {20} steps in {total_time:.1f}s ({steps_per_sec:.1f} steps/sec)")
    print(f"Last loss: {loss.item():.4f}")

    # ---- Checkpoint ----
    ckpt_path = Path(__file__).parent.parent / "checkpoints" / "verify_v1.pt"
    ckpt_path.parent.mkdir(parents=True, exist_ok=True)
    torch.save(
        {
            "step": 20,
            "model_state": model.state_dict(),
            "optimizer_state": optimizer.state_dict(),
            "loss": loss.item(),
        },
        str(ckpt_path),
    )
    print(f"Checkpoint saved: {ckpt_path}")

    if run:
        wandb.finish()
        print("W&B run finished")

    print("\n✓ All checks passed")


if __name__ == "__main__":
    main()
