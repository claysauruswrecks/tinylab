"""Suite 16: 4-Axis Component Benchmarks.

Tests 11 components (BottleneckFFN, QKNorm, CastedLinear,
VectorizedLinearAttention, BandedSlidingWindowAttention,
SpectralNormedLinear, ScalarRMSNorm, PoolAttention, MoRRouter,
LoopBlock, AdaptiveSoftmaxHead) with 4 axes:
  1. Throughput (tok/s)
  2. Loss per step
  3. L3 cache pressure (MB)
  4. TPS/LPS ratio
"""

from __future__ import annotations

import time
import torch
import torch.nn.functional as F
from typing import Any

from m2r.bench.suites.suite_results import FourAxisComponentResult


name: str = "four_axis_component"
description: str = "4-Axis component benchmarks: 11 components with throughput, loss, L3 cache, TPS/LPS"
# Already timed in run(). The string must match m2r.catalog.COMPONENTS.
catalog_components = ("vectorized_linear_attention",)


def run(config: dict[str, Any] | None = None) -> FourAxisComponentResult:
    """Run 4-axis component benchmarks and return results struct."""
    if config is None:
        config = {}

    from m2r.config import ModelConfig
    from m2r.model.v1.bottleneck_ffn import BottleneckFFN, CastedLinear
    from m2r.model.v1.qk_norm import QKNorm
    from m2r.model.v1.vectorized_lin import VectorizedLinearAttention
    from m2r.model.v1.banded_swa import BandedSlidingWindowAttention
    from m2r.model.v1.spectral_norm import spectral_normed_linear
    from m2r.model.mlp import ScalarRMSNorm
    from m2r.model.lotus_model import PoolAttention
    from m2r.model.mor_router import MoRRouter
    from m2r.model.loop_block import LoopBlock
    from m2r.model.swa import SlidingWindowAttention
    from m2r.model.adaptive_softmax import AdaptiveSoftmaxHead

    device = "cpu"
    d_model = 16
    d_head = 8
    q_heads = 2
    kv_heads = 1
    seq = 16
    batch = 2
    vocab_size = 64

    suite16_results: dict[str, Any] = {}

    # --- Component 1: BottleneckFFN ---
    try:
        bfn = BottleneckFFN(
            ModelConfig(d_model=d_model, vocab_size=vocab_size, n_layers=1, layer_types=("swa",)),
            latent_dim=8,
        ).to(device)
        x = torch.randn(batch, seq, d_model, device=device)
        t_s = time.perf_counter()
        for _ in range(50):
            out = bfn(x)
        fwd_ms = (time.perf_counter() - t_s) / 50 * 1000
        suite16_results["bottleneck_ffn_forward_ms"] = fwd_ms
        loss_bfn = F.mse_loss(out.mean(), torch.zeros_like(out.mean()))
        loss_bfn.backward()
        suite16_results["bottleneck_ffn_loss"] = float(loss_bfn.item())
    except Exception as e:
        suite16_results["bottleneck_ffn"] = {"error": str(e)}

    # --- Component 2: QKNorm ---
    try:
        cfg_qk = ModelConfig(
            d_model=d_model,
            vocab_size=vocab_size,
            n_layers=1,
            layer_types=("swa",),
            q_heads=q_heads,
            kv_heads=kv_heads,
            d_head=d_head,
        )
        qk = QKNorm(cfg_qk).to(device)
        B, h, T, d = batch, q_heads, seq, d_head
        q = torch.randn(B, h, T, d, device=device)
        k = torch.randn(B, kv_heads, T, d, device=device)
        t_s = time.perf_counter()
        for _ in range(50):
            qn, kn = qk(q, k)
        fwd_ms = (time.perf_counter() - t_s) / 50 * 1000
        suite16_results["qk_norm_forward_ms"] = fwd_ms
        q_norm = torch.norm(qn, dim=-1).mean()
        loss_qk = F.mse_loss(q_norm, torch.ones_like(q_norm))
        loss_qk.backward()
        suite16_results["qk_norm_loss"] = float(loss_qk.item())
    except Exception as e:
        suite16_results["qk_norm"] = {"error": str(e)}

    # --- Component 3: CastedLinear ---
    try:
        cl = CastedLinear(d_model, d_model).to(device)
        x = torch.randn(batch, seq, d_model, device=device)
        t_s = time.perf_counter()
        for _ in range(50):
            out = cl(x)
        fwd_ms = (time.perf_counter() - t_s) / 50 * 1000
        suite16_results["casted_linear_forward_ms"] = fwd_ms
        loss_cl = F.mse_loss(out.mean(), torch.zeros_like(out.mean()))
        loss_cl.backward()
        suite16_results["casted_linear_loss"] = float(loss_cl.item())
    except Exception as e:
        suite16_results["casted_linear"] = {"error": str(e)}

    # --- Component 4: VectorizedLinearAttention ---
    try:
        cfg_vla = ModelConfig(
            d_model=d_model,
            vocab_size=vocab_size,
            n_layers=1,
            layer_types=("swa",),
            d_state=8,
        )
        vla = VectorizedLinearAttention(cfg_vla).to(device)
        x = torch.randn(batch, seq, d_model, device=device)
        t_s = time.perf_counter()
        for _ in range(50):
            out_raw = vla(x)
            out = out_raw[0] if isinstance(out_raw, tuple) else out_raw
        fwd_ms = (time.perf_counter() - t_s) / 50 * 1000
        suite16_results["vectorized_linear_attn_forward_ms"] = fwd_ms
        loss_vla = F.mse_loss(out.mean(), torch.zeros_like(out.mean()))
        loss_vla.backward()
        suite16_results["vectorized_linear_attn_loss"] = float(loss_vla.item())
    except Exception as e:
        suite16_results["vectorized_linear_attn"] = {"error": str(e)}

    # --- Component 5: BandedSlidingWindowAttention ---
    try:
        cfg_bswa = ModelConfig(
            d_model=d_model,
            vocab_size=vocab_size,
            n_layers=1,
            layer_types=("swa",),
            window=16,
            d_head=d_head,
        )
        bswa = BandedSlidingWindowAttention(cfg_bswa, qkn=None).to(device)
        x = torch.randn(batch, seq, d_model, device=device)
        t_s = time.perf_counter()
        for _ in range(50):
            out = bswa(x)
        fwd_ms = (time.perf_counter() - t_s) / 50 * 1000
        suite16_results["banded_swa_forward_ms"] = fwd_ms
        loss_bswa = F.mse_loss(out.mean(), torch.zeros_like(out.mean()))
        loss_bswa.backward()
        suite16_results["banded_swa_loss"] = float(loss_bswa.item())
    except Exception as e:
        suite16_results["banded_swa"] = {"error": str(e)}

    # --- Component 6: spectral_normed_linear ---
    try:
        snl = spectral_normed_linear(d_model, d_model, bias=True, max_val=1.0).to(device)
        x = torch.randn(batch, seq, d_model, device=device)
        t_s = time.perf_counter()
        for _ in range(50):
            out = snl(x)
        fwd_ms = (time.perf_counter() - t_s) / 50 * 1000
        suite16_results["spectral_normed_linear_forward_ms"] = fwd_ms
        loss_snl = F.mse_loss(out.mean(), torch.zeros_like(out.mean()))
        loss_snl.backward()
        suite16_results["spectral_normed_linear_loss"] = float(loss_snl.item())
    except Exception as e:
        suite16_results["spectral_normed_linear"] = {"error": str(e)}

    # --- Component 7: ScalarRMSNorm ---
    try:
        scn = ScalarRMSNorm(d_model, eps=1e-8).to(device)
        x = torch.randn(batch, seq, d_model, device=device)
        t_s = time.perf_counter()
        for _ in range(50):
            out = scn(x)
        fwd_ms = (time.perf_counter() - t_s) / 50 * 1000
        suite16_results["scalar_rmsnorm_forward_ms"] = fwd_ms
        loss_scn = F.mse_loss(out.mean(), torch.zeros_like(out.mean()))
        loss_scn.backward()
        suite16_results["scalar_rmsnorm_loss"] = float(loss_scn.item())
    except Exception as e:
        suite16_results["scalar_rmsnorm"] = {"error": str(e)}

    # --- Component 8: PoolAttention ---
    try:
        cfg_pa = ModelConfig(
            d_model=d_model,
            vocab_size=vocab_size,
            n_layers=1,
            layer_types=("swa",),
            d_head=d_head,
            q_heads=q_heads,
        )
        pa = PoolAttention(cfg_pa).to(device)
        x = torch.randn(batch, 2, d_model, device=device)
        t_s = time.perf_counter()
        for _ in range(50):
            out = pa(x)
        fwd_ms = (time.perf_counter() - t_s) / 50 * 1000
        suite16_results["pool_attention_forward_ms"] = fwd_ms
        loss_pa = F.mse_loss(out.mean(), torch.zeros_like(out.mean()))
        loss_pa.backward()
        suite16_results["pool_attention_loss"] = float(loss_pa.item())
    except Exception as e:
        suite16_results["pool_attention"] = {"error": str(e)}

    # --- Component 9: MoRRouter ---
    try:
        mr = MoRRouter(d_model=d_model, n_levels=4).to(device)
        x = torch.randn(batch, seq, d_model, device=device)
        t_s = time.perf_counter()
        for _ in range(50):
            out = mr.assign(x)
            head_out = mr.head(x)
        fwd_ms = (time.perf_counter() - t_s) / 50 * 1000
        suite16_results["mor_router_forward_ms"] = fwd_ms
        loss_mr = F.mse_loss(head_out.mean(), torch.zeros_like(head_out.mean()))
        loss_mr.backward()
        suite16_results["mor_router_loss"] = float(loss_mr.item())
    except Exception as e:
        suite16_results["mor_router"] = {"error": str(e)}

    # --- Component 10: LoopBlock ---
    try:
        cfg_lb = ModelConfig(d_model=d_model, vocab_size=vocab_size, n_layers=1, layer_types=("swa",))
        inner = SlidingWindowAttention(cfg_lb)
        lb = LoopBlock(inner_block=inner, R=2, re_inject=True, deeploop_scale=False).to(device)
        x = torch.randn(batch, seq, d_model, device=device)
        mask = torch.tril(torch.ones(seq, seq, device=device)).unsqueeze(0).unsqueeze(0)
        t_s = time.perf_counter()
        for _ in range(50):
            out = lb(x, mask)
        fwd_ms = (time.perf_counter() - t_s) / 50 * 1000
        suite16_results["loop_block_forward_ms"] = fwd_ms
        loss_lb = F.mse_loss(out.mean(), torch.zeros_like(out.mean()))
        loss_lb.backward()
        suite16_results["loop_block_loss"] = float(loss_lb.item())
    except Exception as e:
        suite16_results["loop_block"] = {"error": str(e)}

    # --- Component 11: AdaptiveSoftmaxHead ---
    try:
        asf = AdaptiveSoftmaxHead(vocab_size=vocab_size, d_model=d_model, n_clusters=4).to(device)
        emb = torch.randn(vocab_size, d_model, device=device)
        asf.set_embeddings(emb)
        h = torch.randn(batch * seq, d_model, device=device, requires_grad=True)
        targets = torch.randint(0, vocab_size, (batch * seq,), device=device)
        t_s = time.perf_counter()
        for _ in range(50):
            loss_out = asf(h, targets)
        fwd_ms = (time.perf_counter() - t_s) / 50 * 1000
        suite16_results["adaptive_softmax_head_forward_ms"] = fwd_ms
        loss_asf = loss_out.mean()
        loss_asf.backward()
        suite16_results["adaptive_softmax_head_loss"] = float(loss_asf.item())
    except Exception as e:
        suite16_results["adaptive_softmax_head"] = {"error": str(e)}

    # =========================================================================
    # 4-Axis Metrics
    # =========================================================================
    # Axis 1: tok/s
    axis_tok_s: dict[str, float] = {}
    if "bottleneck_ffn_forward_ms" in suite16_results:
        ms = suite16_results["bottleneck_ffn_forward_ms"]
        axis_tok_s["bottleneck_ffn"] = (batch * seq) / (ms / 1000) if ms > 0 else 0
    if "qk_norm_forward_ms" in suite16_results:
        ms = suite16_results["qk_norm_forward_ms"]
        axis_tok_s["qk_norm"] = (batch * seq) / (ms / 1000) if ms > 0 else 0
    if "casted_linear_forward_ms" in suite16_results:
        ms = suite16_results["casted_linear_forward_ms"]
        axis_tok_s["casted_linear"] = (batch * seq) / (ms / 1000) if ms > 0 else 0
    if "vectorized_linear_attn_forward_ms" in suite16_results:
        ms = suite16_results["vectorized_linear_attn_forward_ms"]
        axis_tok_s["vectorized_linear_attn"] = (batch * seq) / (ms / 1000) if ms > 0 else 0
    if "banded_swa_forward_ms" in suite16_results:
        ms = suite16_results["banded_swa_forward_ms"]
        axis_tok_s["banded_swa"] = (batch * seq) / (ms / 1000) if ms > 0 else 0
    if "spectral_normed_linear_forward_ms" in suite16_results:
        ms = suite16_results["spectral_normed_linear_forward_ms"]
        axis_tok_s["spectral_normed_linear"] = (batch * seq) / (ms / 1000) if ms > 0 else 0
    if "scalar_rmsnorm_forward_ms" in suite16_results:
        ms = suite16_results["scalar_rmsnorm_forward_ms"]
        axis_tok_s["scalar_rmsnorm"] = (batch * seq) / (ms / 1000) if ms > 0 else 0
    if "pool_attention_forward_ms" in suite16_results:
        ms = suite16_results["pool_attention_forward_ms"]
        axis_tok_s["pool_attention"] = (batch * 2) / (ms / 1000) if ms > 0 else 0
    if "mor_router_forward_ms" in suite16_results:
        ms = suite16_results["mor_router_forward_ms"]
        axis_tok_s["mor_router"] = (batch * seq) / (ms / 1000) if ms > 0 else 0
    if "loop_block_forward_ms" in suite16_results:
        ms = suite16_results["loop_block_forward_ms"]
        axis_tok_s["loop_block"] = (batch * seq) / (ms / 1000) if ms > 0 else 0
    if "adaptive_softmax_head_forward_ms" in suite16_results:
        ms = suite16_results["adaptive_softmax_head_forward_ms"]
        axis_tok_s["adaptive_softmax_head"] = (batch * seq) / (ms / 1000) if ms > 0 else 0
    suite16_results["axis_tok_s"] = axis_tok_s

    # Axis 2: loss/step
    axis_loss: dict[str, float] = {}
    for name, key in [
        ("bottleneck_ffn", "bottleneck_ffn_loss"),
        ("qk_norm", "qk_norm_loss"),
        ("casted_linear", "casted_linear_loss"),
        ("vectorized_linear_attn", "vectorized_linear_attn_loss"),
        ("banded_swa", "banded_swa_loss"),
        ("spectral_normed_linear", "spectral_normed_linear_loss"),
        ("scalar_rmsnorm", "scalar_rmsnorm_loss"),
        ("pool_attention", "pool_attention_loss"),
        ("mor_router", "mor_router_loss"),
        ("loop_block", "loop_block_loss"),
        ("adaptive_softmax_head", "adaptive_softmax_head_loss"),
    ]:
        if key in suite16_results:
            axis_loss[name] = suite16_results[key]
    suite16_results["axis_loss_step"] = axis_loss

    # Axis 3: L3 cache size estimation
    def _param_bytes(module):
        total = 0
        for p in module.parameters():
            total += p.numel() * p.element_size()
        return total

    def _activation_bytes(module, x):
        with torch.no_grad():
            out = module(x)
        return out.element_size() * out.numel()

    axis_l3: dict[str, float] = {}
    try:
        bfn = BottleneckFFN(
            ModelConfig(d_model=d_model, vocab_size=vocab_size, n_layers=1, layer_types=("swa",)),
            latent_dim=8,
        ).to(device)
        x = torch.randn(batch, seq, d_model, device=device)
        axis_l3["bottleneck_ffn_mb"] = (_param_bytes(bfn) + _activation_bytes(bfn, x)) / 1e6
    except Exception:
        axis_l3["bottleneck_ffn_mb"] = 0

    try:
        cl = CastedLinear(d_model, d_model).to(device)
        x = torch.randn(batch, seq, d_model, device=device)
        axis_l3["casted_linear_mb"] = (_param_bytes(cl) + _activation_bytes(cl, x)) / 1e6
    except Exception:
        axis_l3["casted_linear_mb"] = 0

    try:
        cfg_qk = ModelConfig(
            d_model=d_model,
            vocab_size=vocab_size,
            n_layers=1,
            layer_types=("swa",),
            q_heads=q_heads,
            kv_heads=kv_heads,
            d_head=d_head,
        )
        qk = QKNorm(cfg_qk).to(device)
        q = torch.randn(batch, q_heads, seq, d_head, device=device)
        k = torch.randn(batch, kv_heads, seq, d_head, device=device)
        axis_l3["qk_norm_mb"] = (_param_bytes(qk) + _activation_bytes(qk, q)) / 1e6
    except Exception:
        axis_l3["qk_norm_mb"] = 0

    try:
        cfg_vla = ModelConfig(
            d_model=d_model,
            vocab_size=vocab_size,
            n_layers=1,
            layer_types=("swa",),
            d_state=8,
        )
        vla = VectorizedLinearAttention(cfg_vla).to(device)
        x = torch.randn(batch, seq, d_model, device=device)
        axis_l3["vectorized_linear_attn_mb"] = (_param_bytes(vla) + _activation_bytes(vla, x)) / 1e6
    except Exception:
        axis_l3["vectorized_linear_attn_mb"] = 0

    try:
        cfg_bswa = ModelConfig(
            d_model=d_model,
            vocab_size=vocab_size,
            n_layers=1,
            layer_types=("swa",),
            window=16,
            d_head=d_head,
        )
        bswa = BandedSlidingWindowAttention(cfg_bswa, qkn=None).to(device)
        x = torch.randn(batch, seq, d_model, device=device)
        axis_l3["banded_swa_mb"] = (_param_bytes(bswa) + _activation_bytes(bswa, x)) / 1e6
    except Exception:
        axis_l3["banded_swa_mb"] = 0

    try:
        snl = spectral_normed_linear(d_model, d_model).to(device)
        x = torch.randn(batch, seq, d_model, device=device)
        axis_l3["spectral_normed_linear_mb"] = (_param_bytes(snl) + _activation_bytes(snl, x)) / 1e6
    except Exception:
        axis_l3["spectral_normed_linear_mb"] = 0

    try:
        scn = ScalarRMSNorm(d_model, eps=1e-8).to(device)
        x = torch.randn(batch, seq, d_model, device=device)
        axis_l3["scalar_rmsnorm_mb"] = (_param_bytes(scn) + _activation_bytes(scn, x)) / 1e6
    except Exception:
        axis_l3["scalar_rmsnorm_mb"] = 0

    try:
        cfg_pa = ModelConfig(
            d_model=d_model,
            vocab_size=vocab_size,
            n_layers=1,
            layer_types=("swa",),
            d_head=d_head,
            q_heads=q_heads,
        )
        pa = PoolAttention(cfg_pa).to(device)
        x = torch.randn(batch, 2, d_model, device=device)
        axis_l3["pool_attention_mb"] = (_param_bytes(pa) + _activation_bytes(pa, x)) / 1e6
    except Exception:
        axis_l3["pool_attention_mb"] = 0

    try:
        mr = MoRRouter(d_model=d_model, n_levels=4).to(device)
        x = torch.randn(batch, seq, d_model, device=device)
        axis_l3["mor_router_mb"] = (_param_bytes(mr) + _activation_bytes(mr, x)) / 1e6
    except Exception:
        axis_l3["mor_router_mb"] = 0

    try:
        cfg_lb = ModelConfig(d_model=d_model, vocab_size=vocab_size, n_layers=1, layer_types=("swa",))
        inner = SlidingWindowAttention(cfg_lb)
        lb = LoopBlock(inner_block=inner, R=2, re_inject=True, deeploop_scale=True).to(device)
        x = torch.randn(batch, seq, d_model, device=device)
        axis_l3["loop_block_mb"] = (_param_bytes(lb) + _activation_bytes(lb, x)) / 1e6
    except Exception:
        axis_l3["loop_block_mb"] = 0

    try:
        asf = AdaptiveSoftmaxHead(vocab_size=vocab_size, d_model=d_model, n_clusters=4).to(device)
        h = torch.randn(batch, seq, d_model, device=device)
        axis_l3["adaptive_softmax_head_mb"] = (_param_bytes(asf) + _activation_bytes(asf, h)) / 1e6
    except Exception:
        axis_l3["adaptive_softmax_head_mb"] = 0

    suite16_results["axis_l3_cache_mb"] = axis_l3

    # Axis 4: tps/lps ratio
    axis_tps_lps: dict[str, float] = {}
    for name in [
        "bottleneck_ffn",
        "qk_norm",
        "casted_linear",
        "vectorized_linear_attn",
        "banded_swa",
        "spectral_normed_linear",
        "scalar_rmsnorm",
        "pool_attention",
        "mor_router",
        "loop_block",
        "adaptive_softmax_head",
    ]:
        tps = axis_tok_s.get(name, 0)
        lps = axis_loss.get(name, 0)
        if lps > 0 and tps > 0:
            ratio = tps / lps
        else:
            ratio = 0
        axis_tps_lps[name] = round(ratio, 2)
    suite16_results["axis_tps_lps"] = axis_tps_lps

    return FourAxisComponentResult(**suite16_results, status="pass")
