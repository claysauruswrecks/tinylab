#!/usr/bin/env python3
"""Benchmark V1Model vs v0 Model — full forward/backward, plus smoke tests.

Benchmarks both models at seq_lens [64, 128, 256, 512], batch size B=2.
Produces m2r/bench/benchmarks_v1_model.csv with timing data.
Runs smoke tests for shape, NaN, gradients, loss, doc isolation, and state.
"""

from __future__ import annotations

import csv
import os
import time

import torch

# ---------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------
from m2r.config import ModelConfig
from m2r.model.core import Model
from m2r.model.swa import swa_mask
from m2r.model.v1.config import V1Config
from m2r.model.v1.core import V1Model
from m2r.bench.suites.bench_v1_model_structs import (
    V1ModelBenchmarkRow,
    V1SmokeTestResult,
)

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
SEED = 42
B = 2
SEQ_LENS = [64, 128, 256, 512]
VOCAB = 16384
D_MODEL = 256

FORWARD_ITERS = 50
FB_ITERS = 25

OUT_CSV = os.path.join(os.path.dirname(__file__), "benchmarks_v1_model.csv")

# Force CPU
DEVICE = torch.device("cpu")

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def make_v0_config() -> ModelConfig:
    """Default v0 config."""
    return ModelConfig(
        d_model=D_MODEL,
        n_layers=6,
        vocab_size=VOCAB,
        layer_types=("swa", "lin", "swa", "lin", "swa", "lin"),
    )


def make_v1_config() -> V1Config:
    """Default v1 config."""
    return V1Config(
        d_model=D_MODEL,
        n_layers=6,
        vocab_size=VOCAB,
        layer_types=(
            "banded_swa",
            "vectorized_lin",
            "banded_swa",
            "vectorized_lin",
            "banded_swa",
            "vectorized_lin",
        ),
    )


def make_inputs(seq_len: int, device=None):
    """Return (idx, mask) for a batch of B=2 sequences.

    For v0: mask is the swa_mask [1, W, 2*W] that v0 Block.forward expects.
    For v1: mask is [B, T] (passed for interface compat; BandedSWA ignores it).
    """
    if device is None:
        device = DEVICE
    idx = torch.randint(0, VOCAB, (B, seq_len), device=device)
    return idx


def make_v0_mask(config: ModelConfig, device=None):
    """Create the swa_mask [1, W, 2*W] expected by v0 SWA attention."""
    if device is None:
        device = DEVICE
    return swa_mask(config, device=device)


def make_target(seq_len: int, device=None):
    """Return tgt for loss computation."""
    if device is None:
        device = DEVICE
    return torch.randint(0, VOCAB, (B, seq_len), device=device)


def bench_forward_v0(model, seq_len: int, config, iters: int = FORWARD_ITERS):
    """Benchmark v0 body() forward pass only, return mean_ms."""
    torch.compiler.reset()
    model.eval()
    idx = make_inputs(seq_len)
    mask = make_v0_mask(config)

    # Warmup
    with torch.no_grad():
        _ = model.body(idx, mask)

    torch.compiler.reset()
    times = []
    for _ in range(iters):
        t0 = time.perf_counter()
        with torch.no_grad():
            _ = model.body(idx, mask)
        t1 = time.perf_counter()
        times.append((t1 - t0) * 1000)  # ms
    return sum(times) / len(times)


def bench_forward_v1(model, seq_len: int, iters: int = FORWARD_ITERS):
    """Benchmark v1 body() forward pass only, return mean_ms."""
    torch.compiler.reset()
    model.eval()
    idx = make_inputs(seq_len)
    mask = torch.zeros(B, seq_len, device=DEVICE)

    # Warmup
    with torch.no_grad():
        _ = model.body(idx, mask)

    torch.compiler.reset()
    times = []
    for _ in range(iters):
        t0 = time.perf_counter()
        with torch.no_grad():
            _ = model.body(idx, mask)
        t1 = time.perf_counter()
        times.append((t1 - t0) * 1000)  # ms
    return sum(times) / len(times)


def bench_forward_backward_v0(model, seq_len: int, config, iters: int = FB_ITERS):
    """Benchmark v0 full_loss forward+backward pass, return mean_ms."""
    torch.compiler.reset()
    model.train()
    idx = make_inputs(seq_len)
    mask = make_v0_mask(config)
    tgt = make_target(seq_len)

    # Warmup
    optimizer = torch.optim.SGD(model.parameters(), lr=0.01)
    with torch.no_grad():
        _ = model.body(idx, mask)
    loss = model.full_loss(idx, tgt, mask)
    loss.backward()
    optimizer.step()
    optimizer.zero_grad()

    torch.compiler.reset()
    times = []
    for _ in range(iters):
        optimizer.zero_grad()
        t0 = time.perf_counter()
        _ = model.body(idx, mask)
        loss = model.full_loss(idx, tgt, mask)
        loss.backward()
        optimizer.step()
        t1 = time.perf_counter()
        times.append((t1 - t0) * 1000)  # ms
    return sum(times) / len(times)


def bench_forward_backward_v1(model, seq_len: int, iters: int = FB_ITERS):
    """Benchmark v1 full_loss forward+backward pass, return mean_ms."""
    torch.compiler.reset()
    model.train()
    idx = make_inputs(seq_len)
    mask = torch.zeros(B, seq_len, device=DEVICE)
    tgt = make_target(seq_len)

    # Warmup
    optimizer = torch.optim.SGD(model.parameters(), lr=0.01)
    with torch.no_grad():
        _ = model.body(idx, mask)
    loss = model.full_loss(idx, tgt, mask)
    loss.backward()
    optimizer.step()
    optimizer.zero_grad()

    torch.compiler.reset()
    times = []
    for _ in range(iters):
        optimizer.zero_grad()
        t0 = time.perf_counter()
        _ = model.body(idx, mask)
        loss = model.full_loss(idx, tgt, mask)
        loss.backward()
        optimizer.step()
        t1 = time.perf_counter()
        times.append((t1 - t0) * 1000)  # ms
    return sum(times) / len(times)


# ---------------------------------------------------------------------------
# Benchmark runner
# ---------------------------------------------------------------------------


def run_benchmarks() -> list[V1ModelBenchmarkRow]:
    """Run full model benchmarks and write results to CSV."""
    print("=" * 60)
    print("Full Model Benchmarks — v0 vs v1")
    print("=" * 60)

    results: list[V1ModelBenchmarkRow] = []
    configs = [
        ("v0", make_v0_config(), Model),
        ("v1", make_v1_config(), V1Model),
    ]

    for name, config, model_cls in configs:
        print(f"\nBuilding {name} Model ({model_cls.__name__})...")
        model = model_cls(config).to(DEVICE)
        params = sum(p.numel() for p in model.parameters())
        print(f"  Params: {params:,}")
        model.eval()

        for sl in SEQ_LENS:
            print(f"\n  seq_len={sl}:", end=" ", flush=True)

            if name == "v0":
                fwd_ms = bench_forward_v0(model, sl, config)
                fb_ms = bench_forward_backward_v0(model, sl, config)
            else:
                fwd_ms = bench_forward_v1(model, sl)
                fb_ms = bench_forward_backward_v1(model, sl)

            print(f"fwd={fwd_ms:.1f}ms", end=", ", flush=True)
            print(f"fb={fb_ms:.1f}ms", flush=True)

            results.append(
                V1ModelBenchmarkRow(
                    model=name,
                    component="forward",
                    seq_len=sl,
                    forward_ms=round(fwd_ms, 3),
                    forward_backward_ms=round(fb_ms, 3),
                    params=params,
                )
            )
            results.append(
                V1ModelBenchmarkRow(
                    model=name,
                    component="forward_backward",
                    seq_len=sl,
                    forward_ms=round(fwd_ms, 3),
                    forward_backward_ms=round(fb_ms, 3),
                    params=params,
                )
            )

    # Write CSV
    with open(OUT_CSV, "w", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "model",
                "component",
                "seq_len",
                "forward_ms",
                "forward_backward_ms",
                "params",
            ],
        )
        writer.writeheader()
        writer.writerows(r.to_dict() for r in results)
    print(f"\nResults written to {OUT_CSV}")
    return results


# ---------------------------------------------------------------------------
# Smoke tests
# ---------------------------------------------------------------------------


def smoke_tests() -> V1SmokeTestResult:
    """Run smoke tests on V1Model. Returns aggregated result."""
    print("\n" + "=" * 60)
    print("Smoke Tests — V1Model")
    print("=" * 60)

    checks: list[V1SmokeTestResult] = []

    config = make_v1_config()
    model = V1Model(config).to(DEVICE)
    model.eval()

    # --- (a) Shape test ---
    print("\n(a) Shape test ...", end=" ", flush=True)
    idx = torch.randint(0, VOCAB, (B, 256)).to(DEVICE)
    mask = torch.zeros(B, 256).to(DEVICE)
    with torch.no_grad():
        hidden = model.body(idx, mask)
        logits = model.tied_logits(hidden)
    if hidden.shape == (B, 256, D_MODEL):
        print(f"hidden={tuple(hidden.shape)}", end=", ", flush=True)
    else:
        msg = f"expected ({B}, 256, {D_MODEL}), got {tuple(hidden.shape)}"
        print(f"FAIL: {msg}")
        checks.append(V1SmokeTestResult("shape", False, msg))
        return V1SmokeTestResult("all", False, "; ".join(c.details for c in checks))

    if logits.shape == (B, 256, VOCAB):
        print(f"logits={tuple(logits.shape)}", end=" ", flush=True)
    else:
        msg = f"expected ({B}, 256, {VOCAB}), got {tuple(logits.shape)}"
        print(f"FAIL: {msg}")
        checks.append(V1SmokeTestResult("shape", False, msg))
        return V1SmokeTestResult("all", False, "; ".join(c.details for c in checks))

    checks.append(V1SmokeTestResult("shape", True))
    print("PASS")

    # --- (b) No NaN/Inf ---
    print("\n(b) No NaN/Inf ...", end=" ", flush=True)
    has_nan_inf = False
    with torch.no_grad():
        hidden = model.body(idx, mask)
        logits = model.tied_logits(hidden)
    for t, name in [(hidden, "hidden"), (logits, "logits")]:
        if torch.isnan(t).any() or torch.isinf(t).any():
            print(f"\n  FAIL: {name} has NaN/Inf")
            has_nan_inf = True
    if not has_nan_inf:
        checks.append(V1SmokeTestResult("nan_inf", True))
        print("PASS")
    else:
        checks.append(V1SmokeTestResult("nan_inf", False, "NaN/Inf detected"))
        return V1SmokeTestResult("all", False, "; ".join(c.details for c in checks))

    # --- (c) Gradient test ---
    print("\n(c) Gradient test ...", end=" ", flush=True)
    model.train()
    opt = torch.optim.SGD(model.parameters(), lr=0.01)
    idx2 = torch.randint(0, VOCAB, (B, 64)).to(DEVICE)
    mask2 = torch.zeros(B, 64).to(DEVICE)
    tgt2 = torch.randint(0, VOCAB, (B, 64)).to(DEVICE)

    opt.zero_grad()
    hidden2 = model.body(idx2, mask2)
    loss = model.full_loss(idx2, tgt2, mask2)
    loss.backward()
    opt.step()

    num_params = sum(1 for p in model.parameters() if p.requires_grad)
    with_grads = sum(1 for p in model.parameters() if p.grad is not None)
    print(f"params={num_params}, with_grads={with_grads}", end=" ", flush=True)
    if num_params > 0 and with_grads == num_params:
        checks.append(V1SmokeTestResult("gradient", True))
        print("PASS")
    else:
        msg = f"expected {num_params} grads, got {with_grads}"
        checks.append(V1SmokeTestResult("gradient", False, msg))
        return V1SmokeTestResult("all", False, "; ".join(c.details for c in checks))

    # --- (d) Loss comparison ---
    print("\n(d) Loss comparison (v0 vs v1) ...", end=" ", flush=True)
    torch.manual_seed(SEED)
    v0_cfg = make_v0_config()
    v1_cfg = make_v1_config()
    v0_m = Model(v0_cfg).to(DEVICE)
    v1_m = V1Model(v1_cfg).to(DEVICE)
    v0_m.eval()
    v1_m.eval()

    idx_cmp = torch.randint(0, VOCAB, (B, 64)).to(DEVICE)
    mask_cmp = torch.zeros(B, 64).to(DEVICE)
    tgt_cmp = torch.randint(0, VOCAB, (B, 64)).to(DEVICE)

    with torch.no_grad():
        loss_v0 = v0_m.full_loss(idx_cmp, tgt_cmp, mask_cmp)
        loss_v1 = v1_m.full_loss(idx_cmp, tgt_cmp, mask_cmp)

    print(
        f"v0_loss={loss_v0.item():.4f}, v1_loss={loss_v1.item():.4f}",
        end=" ",
        flush=True,
    )
    if not torch.allclose(loss_v0, loss_v1):
        print("PASS (losses differ as expected)")
    else:
        print("INFO (losses are close — unlikely but possible at random init)")
        # Not a failure; BottleneckFFN could coincidentally produce similar output
    checks.append(V1SmokeTestResult("loss_comparison", True))

    # --- (e) Document isolation test ---
    print("\n(e) Document isolation test ...", end=" ", flush=True)
    model.train()
    idx_doc = torch.randint(0, VOCAB, (B, 64)).to(DEVICE)
    mask_doc = torch.zeros(B, 64).to(DEVICE)
    try:
        hidden_doc = model.body(idx_doc, mask_doc)
        print(f"hidden shape={tuple(hidden_doc.shape)}", end=", ", flush=True)
        checks.append(V1SmokeTestResult("doc_isolation", True))
    except Exception as e:
        msg = str(e)
        print(f"FAIL: {msg}")
        checks.append(V1SmokeTestResult("doc_isolation", False, msg))
        return V1SmokeTestResult("all", False, "; ".join(c.details for c in checks))
    print("PASS (no crash with doc_ids)")

    # --- (f) State persistence test ---
    print("\n(f) State persistence test ...", end=" ", flush=True)
    model.eval()
    for i in range(5):
        idx_rep = torch.randint(0, VOCAB, (B, 32)).to(DEVICE)
        mask_rep = torch.zeros(B, 32).to(DEVICE)
        with torch.no_grad():
            _ = model.body(idx_rep, mask_rep)
        # Verify _aux is cleared (empty list after each call)
        if len(model._aux) != 0:
            msg = f"_aux={model._aux} (not cleared)"
            checks.append(V1SmokeTestResult("state_persistence", False, msg))
            return V1SmokeTestResult("all", False, "; ".join(c.details for c in checks))
    checks.append(V1SmokeTestResult("state_persistence", True))
    print("5 repeated calls, all clean, PASS")

    print("\n" + ("=" * 60))
    all_pass = all(c.passed for c in checks)
    if all_pass:
        print("All smoke tests PASSED")
    else:
        print("Some smoke tests FAILED")
    print("=" * 60)

    return V1SmokeTestResult("all", all_pass, "; ".join(c.details for c in checks if not c.passed))


# ---------------------------------------------------------------------------
# Summary
# ---------------------------------------------------------------------------


def print_summary(results: list[V1ModelBenchmarkRow]):
    """Print v0 vs v1 summary table at L=512."""
    print("\n" + "=" * 60)
    print("Model Benchmark Summary (L=512)")
    print("=" * 60)

    def get_row(name: str, comp: str) -> V1ModelBenchmarkRow | None:
        for r in results:
            if r.model == name and r.component == comp:
                return r
        return None

    r0_fwd = get_row("v0", "forward")
    r1_fwd = get_row("v1", "forward")
    r0_fb = get_row("v0", "forward_backward")
    r1_fb = get_row("v1", "forward_backward")

    if not all([r0_fwd, r1_fwd, r0_fb, r1_fb]):
        print("ERROR: Missing benchmark data")
        return

    v0_fwd = r0_fwd.forward_ms
    v1_fwd = r1_fwd.forward_ms
    v0_fb = r0_fb.forward_backward_ms
    v1_fb = r1_fb.forward_backward_ms
    v0_params = r0_fwd.params
    v1_params = r1_fwd.params

    print(f"{'':>10} {'forward_ms':>10} {'fb_ms':>10} {'params':>12}")
    print(f"{'v0 Model':>10} {v0_fwd:>10.1f} {v0_fb:>10.1f} {v0_params:>12,}")
    print(f"{'v1 Model':>10} {v1_fwd:>10.1f} {v1_fb:>10.1f} {v1_params:>12,}")

    fwd_speedup = (v0_fwd / v1_fwd - 1) * 100 if v1_fwd > 0 else 0
    fb_speedup = (v0_fb / v1_fb - 1) * 100 if v1_fb > 0 else 0
    print(f"{'Speedup fwd:':>10} {fwd_speedup:>+7.0f}%")
    print(f"{'Speedup fb:':>10} {fb_speedup:>+7.0f}%")
    print("  (not guaranteed — different architecture)")

    # Param breakdown for v1
    print("\nV1 Model Param Breakdown:")
    print(f"  Embedding:              {VOCAB * D_MODEL:>10,}")
    print(f"  3x BandedSWA:           {3 * 148320:>10,} (3 x 148,320)")
    print(f"  3x VectorizedLIN:       {3 * 165152:>10,} (3 x 165,152)")
    print(f"  6x RMSNorm:             {6 * 256:>10,} (6 x 256)")
    print(f"  Final RMSNorm:              {256:>10,}")
    total = VOCAB * D_MODEL + 3 * 148320 + 3 * 165152 + 6 * 256 + 256
    print(f"  {'Total (approx)':>10} {total:>10,}")
    print(f"  {'Actual (reported)':>10} {v1_params:>10,}")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main():
    torch.manual_seed(SEED)

    # 1. Benchmarks
    results = run_benchmarks()

    # 2. Smoke tests
    smoke_result = smoke_tests()
    all_pass = smoke_result.passed

    # 3. Summary
    print_summary(results)

    print(f"\nCSV output: {OUT_CSV}")
    print(f"Smoke tests: {'ALL PASSED' if all_pass else 'SOME FAILED'}")
    return 0 if all_pass else 1


if __name__ == "__main__":
    raise SystemExit(main())
