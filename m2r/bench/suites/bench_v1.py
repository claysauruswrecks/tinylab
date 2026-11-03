#!/usr/bin/env python3
"""Benchmark M2R v1 components and verify float equivalence with v0.

Measures forward pass latency for v1 components at seq_lens=[64, 128, 256, 512],
then runs equivalence tests comparing v1 components against v0 counterparts.

Usage:
    PYTHONPATH=. python3 m2r/bench/suites/bench_v1.py --seq-len 64 128 256 512
"""

import argparse
import csv
import time
from pathlib import Path

import torch
import torch.nn as nn

from ...config import ModelConfig
from dataclasses import dataclass


@dataclass
class V1BenchResult:
    """Return value from v1 benchmark functions."""

    benchmark: str
    component: str
    seq_len: int
    mean_ms: float
    min_ms: float
    max_ms: float
    p95_ms: float
    params: int

    def to_dict(self) -> dict:
        """Convert to dict for CSV writing."""
        return {
            "benchmark": self.benchmark,
            "component": self.component,
            "seq_len": self.seq_len,
            "mean_ms": self.mean_ms,
            "min_ms": self.min_ms,
            "max_ms": self.max_ms,
            "p95_ms": self.p95_ms,
            "params": self.params,
        }


@dataclass
class CastedLinearResult:
    """Return value from benchmark_casted_linear."""

    benchmark: str
    component: str
    seq_len: int
    casted_mean_ms: float
    casted_min_ms: float
    casted_max_ms: float
    casted_p95_ms: float
    linear_mean_ms: float
    linear_min_ms: float
    linear_max_ms: float
    linear_p95_ms: float
    params: int

    def to_dict(self) -> dict:
        """Convert to dict for CSV writing."""
        return {
            "benchmark": self.benchmark,
            "component": self.component,
            "seq_len": self.seq_len,
            "casted_mean_ms": self.casted_mean_ms,
            "casted_min_ms": self.casted_min_ms,
            "casted_max_ms": self.casted_max_ms,
            "casted_p95_ms": self.casted_p95_ms,
            "linear_mean_ms": self.linear_mean_ms,
            "linear_min_ms": self.linear_min_ms,
            "linear_max_ms": self.linear_max_ms,
            "linear_p95_ms": self.linear_p95_ms,
            "params": self.params,
        }


@dataclass
class EquivalenceTestResult:
    """Return value from equivalence test functions."""

    test: str
    passed: bool
    threshold: float | None = None
    errors: dict | None = None


def run_times(fn, iters):
    """Run fn iters times, return list of times in ms."""
    times = []
    for _ in range(iters):
        t0 = time.perf_counter()
        fn()
        t1 = time.perf_counter()
        times.append((t1 - t0) * 1000)
    return times


def benchmark_component(config, seq_len, fn, iters=100, compile_model: bool = False):
    """Run warmup + benchmark for a single component."""
    fn()  # warmup
    torch.compiler.reset()
    if compile_model:
        torch.compile(fn)  # trace the closure
    times = run_times(fn, iters)
    return V1BenchResult(
        benchmark="unknown",
        component="unknown",
        seq_len=seq_len,
        mean_ms=sum(times) / len(times),
        min_ms=min(times),
        max_ms=max(times),
        p95_ms=sorted(times)[int(len(times) * 0.95)],
        params=0,
    )


# ── Task 1: Benchmarks ──────────────────────────────────────────────────


def benchmark_banded_swa(config, seq_len, compile_model: bool = False):
    from ...model.v1.banded_swa import BandedSlidingWindowAttention

    model = BandedSlidingWindowAttention(config)
    x = torch.randn(1, seq_len, config.d_model)
    mask = torch.zeros(1, seq_len, dtype=torch.float32)

    def fwd():
        with torch.no_grad():
            model(x, mask)

    res = benchmark_component(config, seq_len, fwd, compile_model=compile_model)
    return V1BenchResult(
        benchmark="v1_banded_swa",
        component="banded_swa",
        seq_len=seq_len,
        mean_ms=res.mean_ms,
        min_ms=res.min_ms,
        max_ms=res.max_ms,
        p95_ms=res.p95_ms,
        params=sum(p.numel() for p in model.parameters()),
    )


def benchmark_vectorized_lin(config, seq_len, compile_model: bool = False):
    from ...model.v1.vectorized_lin import VectorizedLinearAttention

    model = VectorizedLinearAttention(config)
    x = torch.randn(1, seq_len, config.d_model)

    def fwd():
        with torch.no_grad():
            model(x)

    res = benchmark_component(config, seq_len, fwd, compile_model=compile_model)
    return V1BenchResult(
        benchmark="v1_vectorized_lin",
        component="vectorized_lin",
        seq_len=seq_len,
        mean_ms=res.mean_ms,
        min_ms=res.min_ms,
        max_ms=res.max_ms,
        p95_ms=res.p95_ms,
        params=sum(p.numel() for p in model.parameters()),
    )


def benchmark_bottleneck_ffn(config, seq_len, compile_model: bool = False):
    from ...model.v1.config import V1Config
    from ...model.v1.bottleneck_ffn import BottleneckFFN

    v1c = V1Config()
    model = BottleneckFFN(v1c)
    x = torch.randn(1, seq_len, config.d_model)

    def fwd():
        with torch.no_grad():
            model(x)

    res = benchmark_component(config, seq_len, fwd, compile_model=compile_model)
    return V1BenchResult(
        benchmark="v1_bottleneck_ffn",
        component="bottleneck_ffn",
        seq_len=seq_len,
        mean_ms=res.mean_ms,
        min_ms=res.min_ms,
        max_ms=res.max_ms,
        p95_ms=res.p95_ms,
        params=sum(p.numel() for p in model.parameters()),
    )


def benchmark_casted_linear(config, seq_len, compile_model: bool = False):
    from ...model.v1.bottleneck_ffn import CastedLinear

    in_f, out_f = config.d_model, config.d_model
    cl = CastedLinear(in_f, out_f, bias=False)
    lin = nn.Linear(in_f, out_f, bias=False)

    with torch.no_grad():
        lin.weight.copy_(cl.weight)

    x = torch.randn(1, seq_len, config.d_model)

    def fwd_cl():
        with torch.no_grad():
            cl(x)

    def fwd_lin():
        with torch.no_grad():
            lin(x)

    res_cl = benchmark_component(config, seq_len, fwd_cl, compile_model=compile_model)
    res_lin = benchmark_component(config, seq_len, fwd_lin, compile_model=compile_model)

    return CastedLinearResult(
        benchmark="v1_casted_linear",
        component="casted_linear_fp32",
        seq_len=seq_len,
        casted_mean_ms=res_cl.mean_ms,
        casted_min_ms=res_cl.min_ms,
        casted_max_ms=res_cl.max_ms,
        casted_p95_ms=res_cl.p95_ms,
        linear_mean_ms=res_lin.mean_ms,
        linear_min_ms=res_lin.min_ms,
        linear_max_ms=res_lin.max_ms,
        linear_p95_ms=res_lin.p95_ms,
        params=sum(p.numel() for p in cl.parameters()),
    )


# ── Task 2: Equivalence tests ──────────────────────────────────────────


def test_swa_equivalence():
    """BandedSWA vs v0 SWA with same weights.

    BandedSWA uses a single SDPA call with a banded mask, while v0 uses
    chunked SDPA. Both apply RoPE, so outputs should be numerically close.
    """
    from ...model.swa import SlidingWindowAttention
    from ...model.v1.banded_swa import BandedSlidingWindowAttention

    config = ModelConfig()
    swa_v0 = SlidingWindowAttention(config)
    swa_v1 = BandedSlidingWindowAttention(config)

    with torch.no_grad():
        swa_v1.wq.weight.copy_(swa_v0.wq.weight)
        swa_v1.wk.weight.copy_(swa_v0.wk.weight)
        swa_v1.wv.weight.copy_(swa_v0.wv.weight)
        swa_v1.wo.weight.copy_(swa_v0.wo.weight)

    results = {}
    for seq_len in [64, 128]:
        x = torch.randn(1, seq_len, config.d_model)
        mask = torch.zeros(1, seq_len, dtype=torch.float32)

        with torch.no_grad():
            out_v0 = swa_v0(x, mask)
            out_v1 = swa_v1(x, mask)

        err = (out_v0 - out_v1).abs().max().item()
        results[seq_len] = err
        print(f"  SWA seq_len={seq_len}: max_abs_err = {err:.2e}")

    passed = all(err < 1e-3 for err in results.values())
    status = "PASS" if passed else "FAIL"
    print(f"  SWA equivalence: {status} (threshold 1e-3)")
    return EquivalenceTestResult(
        test="swa_equivalence",
        passed=passed,
        threshold=1e-3,
        errors=results,
    )


def test_lin_equivalence():
    """VectorizedLIN vs v0 LIN with same weights.

    v1 replicates v0's exact chunk-based formulas (cumsum within chunks,
    intra-chunk attention, block-scan across chunks). Output should be
    byte-identical since the math is the same.
    """
    from ...model.lin_attn import LinearAttention
    from ...model.v1.vectorized_lin import VectorizedLinearAttention

    config = ModelConfig()
    lin_v0 = LinearAttention(config)
    lin_v1 = VectorizedLinearAttention(config)

    with torch.no_grad():
        lin_v1.wq.weight.copy_(lin_v0.wq.weight)
        lin_v1.wk.weight.copy_(lin_v0.wk.weight)
        lin_v1.wv.weight.copy_(lin_v0.wv.weight)
        lin_v1.wg.weight.copy_(lin_v0.wg.weight)
        lin_v1.wo.weight.copy_(lin_v0.wo.weight)
        lin_v1.no_weight.copy_(lin_v0.no_weight)

    results = {}
    for seq_len in [64, 128]:
        x = torch.randn(1, seq_len, config.d_model)

        with torch.no_grad():
            out_v0, state_v0 = lin_v0(x)
            out_v1, state_v1 = lin_v1(x)

        out_err = (out_v0 - out_v1).abs().max().item()
        state_err = (state_v0 - state_v1).abs().max().item()
        results[seq_len] = {"out_err": out_err, "state_err": state_err}
        print(f"  LIN seq_len={seq_len}: out_err={out_err:.2e}, state_err={state_err:.2e}")

    # With identical formulas, error should be near zero
    passed = all(r["out_err"] < 1e-6 for r in results.values())
    status = "PASS" if passed else "FAIL"
    print(f"  LIN equivalence: {status} (output threshold 1e-6)")
    return EquivalenceTestResult(
        test="lin_equivalence",
        passed=passed,
        threshold=1e-6,
        errors=results,
    )


def test_bottleneck_ffn_shape():
    """BottleneckFFN output shape and param reduction check."""
    from ...model.v1.config import V1Config
    from ...model.v1.bottleneck_ffn import BottleneckFFN

    config = ModelConfig()
    v1c = V1Config()
    ffn = BottleneckFFN(v1c)

    x = torch.randn(1, 128, config.d_model)

    with torch.no_grad():
        out = ffn(x)

    shape_ok = out.shape == x.shape
    params = sum(p.numel() for p in ffn.parameters())
    v0_mlp_params = 3 * config.d_model * config.d_ff
    reduction = (1 - params / v0_mlp_params) * 100

    print(f"  BottleneckFFN output shape: {out.shape} (expected {x.shape})")
    print(f"  Params: {params:,} (v0 MLP: {v0_mlp_params:,}, reduction: {reduction:.1f}%)")

    passed = shape_ok and params < v0_mlp_params
    status = "PASS" if passed else "FAIL"
    print(f"  BottleneckFFN: {status}")
    return EquivalenceTestResult(
        test="bottleneck_ffn",
        passed=passed,
        errors={
            "output_shape": str(list(out.shape)),
            "params": params,
            "v0_params": v0_mlp_params,
            "reduction_pct": round(reduction, 1),
        },
    )


def test_casted_linear_equivalence():
    """CastedLinear vs nn.Linear at fp32 input.

    CastedLinear casts weights to bf16 internally, so there will be
    small rounding error even at fp32 input.
    """
    from ...model.v1.bottleneck_ffn import CastedLinear

    cl = CastedLinear(256, 256, bias=False)
    lin = nn.Linear(256, 256, bias=False)

    with torch.no_grad():
        lin.weight.copy_(cl.weight)

    x = torch.randn(1, 64, 256)

    with torch.no_grad():
        out_cl = cl(x)
        out_lin = lin(x)

    err = (out_cl - out_lin).abs().max().item()
    # bf16 casting introduces ~1e-3 error, use 1e-2 threshold
    passed = err < 1e-2
    status = "PASS" if passed else "FAIL"
    print(f"  CastedLinear vs Linear (fp32): max_abs_err = {err:.2e} [{status}]")
    return EquivalenceTestResult(
        test="casted_linear",
        passed=passed,
        errors={"max_abs_err": err},
    )


def test_qknorm():
    """QKNorm shape and RMS preservation check."""
    from ...model.v1.qk_norm import QKNorm

    config = ModelConfig()
    qkn = QKNorm(config)

    q = torch.randn(2, config.q_heads, 128, config.d_head)
    k = torch.randn(2, config.kv_heads, 128, config.d_head)

    with torch.no_grad():
        q_n, k_n = qkn(q, k)

    shape_ok_q = q_n.shape == q.shape
    shape_ok_k = k_n.shape == k.shape
    q_rms = q_n.pow(2).mean().sqrt().item()
    k_rms = k_n.pow(2).mean().sqrt().item()

    print(f"  QKNorm: q {q.shape}->{q_n.shape} (RMS={q_rms:.3f}), k {k.shape}->{k_n.shape} (RMS={k_rms:.3f})")
    passed = shape_ok_q and shape_ok_k and 0.5 < q_rms < 2.0 and 0.5 < k_rms < 2.0
    status = "PASS" if passed else "FAIL"
    print(f"  QKNorm: {status}")
    return EquivalenceTestResult(test="qknorm", passed=passed)


def test_spectral_norm():
    """SpectralNorm output shape check."""
    from ...model.v1.spectral_norm import spectral_normed_linear

    sn = spectral_normed_linear(256, 256, bias=False)
    x = torch.randn(1, 16, 256)

    with torch.no_grad():
        out = sn(x)

    passed = out.shape == torch.Size([1, 16, 256])
    status = "PASS" if passed else "FAIL"
    print(f"  SpectralNorm: output {out.shape} [{status}]")
    return EquivalenceTestResult(test="spectral_norm", passed=passed)


# ── Main ────────────────────────────────────────────────────────────────


def run_all_benchmarks(config, seq_lens, output_dir, compile_model: bool = False):
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    compile_label = " (torch.compile)" if compile_model else ""
    print("=" * 60)
    print(f"M2R v1 Component Benchmarks & Equivalence Tests{compile_label}")
    print("=" * 60)
    print(f"Config: d={config.d_model}, layers={config.n_layers}")
    print(f"Seq lengths: {seq_lens}")
    print(f"Device: CPU (torch {torch.__version__})")
    print(f"Compile: {'ON' if compile_model else 'OFF'}")
    print("Iterations per measurement: 100")
    print("=" * 60)

    results = []

    # ── Task 1: Benchmarks ──────────────────────────────────────────
    print("\n[1/4] BandedSlidingWindowAttention")
    for sl in seq_lens:
        r = benchmark_banded_swa(config, sl, compile_model=compile_model)
        results.append(r)
        print(
            f"  L={sl}: mean={r['mean_ms']:.2f}ms, min={r['min_ms']:.2f}ms, "
            f"p95={r['p95_ms']:.2f}ms, params={r['params']:,}"
        )

    print("\n[2/4] VectorizedLinearAttention")
    for sl in seq_lens:
        r = benchmark_vectorized_lin(config, sl, compile_model=compile_model)
        results.append(r)
        print(
            f"  L={sl}: mean={r['mean_ms']:.2f}ms, min={r['min_ms']:.2f}ms, "
            f"p95={r['p95_ms']:.2f}ms, params={r['params']:,}"
        )

    print("\n[3/4] BottleneckFFN")
    for sl in seq_lens:
        r = benchmark_bottleneck_ffn(config, sl, compile_model=compile_model)
        results.append(r)
        print(
            f"  L={sl}: mean={r['mean_ms']:.2f}ms, min={r['min_ms']:.2f}ms, "
            f"p95={r['p95_ms']:.2f}ms, params={r['params']:,}"
        )

    print("\n[4/4] CastedLinear vs nn.Linear")
    for sl in seq_lens:
        r = benchmark_casted_linear(config, sl, compile_model=compile_model)
        results.append(r)
        print(
            f"  L={sl}: casted={r['casted_mean_ms']:.2f}ms, linear={r['linear_mean_ms']:.2f}ms, params={r['params']:,}"
        )

    # ── Task 2: Equivalence tests ───────────────────────────────────
    print("\n" + "=" * 60)
    print("Equivalence Tests")
    print("=" * 60)

    test_results = []
    test_results.append(test_swa_equivalence())
    test_results.append(test_lin_equivalence())
    test_results.append(test_bottleneck_ffn_shape())
    test_results.append(test_casted_linear_equivalence())
    test_results.append(test_qknorm())
    test_results.append(test_spectral_norm())

    # Write CSV
    csv_path = output_path / "benchmarks_v1.csv"
    headers = [
        "benchmark",
        "component",
        "seq_len",
        "mean_ms",
        "min_ms",
        "max_ms",
        "p95_ms",
        "params",
        "casted_mean_ms",
        "linear_mean_ms",
        "casted_min_ms",
        "linear_min_ms",
        "casted_max_ms",
        "linear_max_ms",
        "casted_p95_ms",
        "linear_p95_ms",
    ]

    with open(csv_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=headers, extrasaction="ignore")
        writer.writeheader()
        for r in results:
            writer.writerow(r.to_dict())

    print(f"\nBenchmark results written to {csv_path}")

    all_passed = all(t.passed for t in test_results)
    status = "ALL PASSED" if all_passed else "SOME FAILED"
    print(f"\nEquivalence tests: {status}")
    for t in test_results:
        p = "PASS" if t.passed else "FAIL"
        print(f"  {t.test}: {p}")

    # Print param count summary
    print("\n" + "=" * 60)
    print("Parameter Count Summary")
    print("=" * 60)
    bswa_result = [r for r in results if r.component == "banded_swa"][0]
    vlin_result = [r for r in results if r.component == "vectorized_lin"][0]
    bffn_result = [r for r in results if r.component == "bottleneck_ffn"][0]
    print(f"  BandedSlidingWindowAttention: {bswa_result.params:,} (expected: 49,152)")
    print(f"  VectorizedLinearAttention:    {vlin_result.params:,} (expected: 66,080)")
    print(f"  BottleneckFFN:                {bffn_result.params:,} (expected: 98,560)")
    print(f"\n  v0 MLP (GLU-MLP):             {3 * config.d_model * config.d_ff:,}")
    print(f"  Reduction: {3 * config.d_model * config.d_ff / max(bffn_result.params, 1):.1f}x fewer params")
    print("\n" + "=" * 60)
    print("Done.")
    print("=" * 60)

    return results, test_results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Benchmark M2R v1 components")
    parser.add_argument("--seq-len", nargs="+", type=int, default=[64, 128, 256, 512])
    parser.add_argument("--output-dir", default="m2r/bench")
    parser.add_argument("--compile", action="store_true", help="Enable torch.compile")
    args = parser.parse_args()

    config = ModelConfig()
    run_all_benchmarks(config, seq_lens=args.seq_len, output_dir=args.output_dir, compile_model=args.compile)
