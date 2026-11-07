"""Suite 16: Component Benchmarks.

Tests 18 components (BottleneckFFN, QKNorm, CastedLinear,
VectorizedLinearAttention, BandedSlidingWindowAttention,
SpectralNormedLinear, ScalarRMSNorm, PoolAttention, MoRRouter,
LoopBlock, AdaptiveSoftmaxHead, LinearAttentionBlock, RMSNorm,
YaRN RoPE, rope_window, NoPEAttention, GLU-MLP, MoE-MLP) and scores
each with the canonical 6-axis pareto_score.
"""

from __future__ import annotations

import time
import torch
import torch.nn.functional as F
from typing import Any

from .suite_results import ComponentResult
from ..utils.score import pareto_score


name: str = "component"
description: str = "Component benchmarks: 18 components scored with canonical pareto_score"
catalog_components = (
    "vectorized_linear_attention",
    "bottleneck_ffn",
    "qk_norm",
    "casted_linear",
    "banded_swa",
    "spectral_normed_linear",
    "scalar_rmsnorm",
    "pool_attention",
    "mor_router",
    "loop_block",
    "adaptive_softmax_head",
    "linear_attention_block",
    "rmsnorm",
    "yarn_rope",
    "rope_window",
    "nope_attention",
    "glu_mlp",
    "moe_mlp",
)


def run(config: dict[str, Any] | None = None) -> ComponentResult:
    """Run component benchmarks and score each with canonical pareto_score."""
    if config is None:
        config = {}

    from ...config import ModelConfig
    from ...model.v1.bottleneck_ffn import BottleneckFFN, CastedLinear
    from ...model.v1.qk_norm import QKNorm
    from ...model.v1.vectorized_lin import VectorizedLinearAttention
    from ...model.v1.banded_swa import BandedSlidingWindowAttention
    from ...model.v1.spectral_norm import spectral_normed_linear
    from ...model.mlp import ScalarRMSNorm
    from ...model.lotus_model import PoolAttention
    from ...model.mor_router import MoRRouter
    from ...model.loop_block import LoopBlock
    from ...model.swa import SlidingWindowAttention
    from ...model.adaptive_softmax import AdaptiveSoftmaxHead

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
        suite16_results["bottleneck_ffn_error"] = str(e)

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
        suite16_results["qk_norm_error"] = str(e)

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
        suite16_results["casted_linear_error"] = str(e)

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
        suite16_results["vectorized_linear_attn_error"] = str(e)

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
        suite16_results["banded_swa_error"] = str(e)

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
        suite16_results["spectral_normed_linear_error"] = str(e)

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
        suite16_results["scalar_rmsnorm_error"] = str(e)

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
        suite16_results["pool_attention_error"] = str(e)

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
        suite16_results["mor_router_error"] = str(e)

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
        suite16_results["loop_block_error"] = str(e)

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
        suite16_results["adaptive_softmax_head_error"] = str(e)

    # --- Component 12: LinearAttentionBlock ---
    try:
        from ...model.core import LinearAttentionBlock
        cfg_la = ModelConfig(
            d_model=d_model,
            vocab_size=vocab_size,
            n_layers=1,
            layer_types=("swa",),
            d_state=8,
        )
        la = LinearAttentionBlock(cfg_la).to(device)
        x = torch.randn(batch, seq, d_model, device=device)
        t_s = time.perf_counter()
        for _ in range(50):
            out = la(x)
        fwd_ms = (time.perf_counter() - t_s) / 50 * 1000
        suite16_results["linear_attention_block_forward_ms"] = fwd_ms
        loss_la = F.mse_loss(out.mean(), torch.zeros_like(out.mean()))
        loss_la.backward()
        suite16_results["linear_attention_block_loss"] = float(loss_la.item())
    except Exception as e:
        suite16_results["linear_attention_block_error"] = str(e)

    # --- Component 13: RMSNorm (plain, not ScalarRMSNorm) ---
    try:
        rms = torch.nn.RMSNorm(d_model, eps=1e-8).to(device)
        x = torch.randn(batch, seq, d_model, device=device)
        t_s = time.perf_counter()
        for _ in range(50):
            out = rms(x)
        fwd_ms = (time.perf_counter() - t_s) / 50 * 1000
        suite16_results["rmsnorm_forward_ms"] = fwd_ms
        loss_rms = F.mse_loss(out.mean(), torch.zeros_like(out.mean()))
        loss_rms.backward()
        suite16_results["rmsnorm_loss"] = float(loss_rms.item())
    except Exception as e:
        suite16_results["rmsnorm_error"] = str(e)

    # --- Component 14: YaRN RoPE (rope_with_ntk function) ---
    try:
        from ...model.rope import rope_with_ntk
        # rope expects [..., d] input. q_flat is [B*H, seq, d_head].
        # pos matches the sequence dimension of x (like swa.py usage).
        q = torch.randn(batch, q_heads, seq, d_head, device=device)
        k = torch.randn(batch, kv_heads, seq, d_head, device=device)
        q_flat = q.reshape(-1, seq, d_head)
        k_flat = k.reshape(-1, seq, d_head)
        pos = torch.arange(seq, device=device)  # [seq] — matches x's seq dim
        t_s = time.perf_counter()
        for _ in range(50):
            q_out = rope_with_ntk(q_flat, pos, base=10000.0, rope_window=None, ntk_factor=8.0)
            k_out = rope_with_ntk(k_flat, pos, base=10000.0, rope_window=None, ntk_factor=8.0)
        q_out = q_out.reshape(batch, q_heads, seq, d_head)
        k_out = k_out.reshape(batch, kv_heads, seq, d_head)
        fwd_ms = (time.perf_counter() - t_s) / 50 * 1000
        suite16_results["yarn_rope_forward_ms"] = fwd_ms
        loss_yarn = F.mse_loss(q_out.mean(), torch.zeros_like(q_out.mean()))
        loss_yarn.backward()
        suite16_results["yarn_rope_loss"] = float(loss_yarn.item())
    except Exception as e:
        suite16_results["yarn_rope_error"] = str(e)

    # --- Component 14b: rope_window (cyclic RoPE) ---
    try:
        from ...model.rope import rope as rope_fn
        q_win = torch.randn(batch, q_heads, seq, d_head, device=device)
        k_win = torch.randn(batch, kv_heads, seq, d_head, device=device)
        q_flat = q_win.reshape(-1, seq, d_head)
        k_flat = k_win.reshape(-1, seq, d_head)
        pos = torch.arange(seq, device=device)  # [seq]
        t_s = time.perf_counter()
        for _ in range(50):
            q_out = rope_fn(q_flat, pos, base=10000.0, rope_window=512)
            k_out = rope_fn(k_flat, pos, base=10000.0, rope_window=512)
        q_out = q_out.reshape(batch, q_heads, seq, d_head)
        k_out = k_out.reshape(batch, kv_heads, seq, d_head)
        fwd_ms = (time.perf_counter() - t_s) / 50 * 1000
        suite16_results["rope_window_forward_ms"] = fwd_ms
        loss_rw = F.mse_loss(q_out.mean(), torch.zeros_like(q_out.mean()))
        loss_rw.backward()
        suite16_results["rope_window_loss"] = float(loss_rw.item())
    except Exception as e:
        suite16_results["rope_window_error"] = str(e)

    # --- Component 15: NoPEAttention ---
    try:
        from ...model.nope_attention import NoPEAttention
        cfg_nope = ModelConfig(
            d_model=d_model,
            vocab_size=vocab_size,
            n_layers=1,
            layer_types=("swa",),
            d_head=d_head,
            q_heads=q_heads,
            kv_heads=kv_heads,
        )
        nope = NoPEAttention(cfg_nope).to(device)
        # NoPEAttention.forward takes (x, mask, doc), not (q, k, v)
        x = torch.randn(batch, seq, d_model, device=device)
        t_s = time.perf_counter()
        for _ in range(50):
            out = nope(x)
        fwd_ms = (time.perf_counter() - t_s) / 50 * 1000
        suite16_results["nope_attention_forward_ms"] = fwd_ms
        loss_nope = F.mse_loss(out.mean(), torch.zeros_like(out.mean()))
        loss_nope.backward()
        suite16_results["nope_attention_loss"] = float(loss_nope.item())
    except Exception as e:
        suite16_results["nope_attention_error"] = str(e)

    # --- Component 16: GLU-MLP ---
    try:
        from ...model.glu_mlp import GLUMLP
        glu = GLUMLP(d_model=d_model).to(device)
        x = torch.randn(batch, seq, d_model, device=device)
        t_s = time.perf_counter()
        for _ in range(50):
            out = glu(x)
        fwd_ms = (time.perf_counter() - t_s) / 50 * 1000
        suite16_results["glu_mlp_forward_ms"] = fwd_ms
        loss_glu = F.mse_loss(out.mean(), torch.zeros_like(out.mean()))
        loss_glu.backward()
        suite16_results["glu_mlp_loss"] = float(loss_glu.item())
    except Exception as e:
        suite16_results["glu_mlp_error"] = str(e)

    # --- Component 17: MoE-MLP ---
    try:
        from ...model.moe import MoEMLP
        # MoEMLP takes a ModelConfig, not d_model + n_experts kwargs
        cfg_moe = ModelConfig(
            d_model=d_model,
            vocab_size=vocab_size,
            n_layers=1,
            layer_types=("swa",),
            n_experts=4,
            k_experts=2,
            d_ff_e=32,
            d_ff=64,  # k_experts * d_ff_e = 64
            route_block=4,
        )
        moe = MoEMLP(cfg_moe).to(device)
        x = torch.randn(batch, seq, d_model, device=device)
        t_s = time.perf_counter()
        for _ in range(50):
            out, aux = moe(x)
        fwd_ms = (time.perf_counter() - t_s) / 50 * 1000
        suite16_results["moe_mlp_forward_ms"] = fwd_ms
        loss_moe = F.mse_loss(out.mean(), torch.zeros_like(out.mean()))
        loss_moe.backward()
        suite16_results["moe_mlp_loss"] = float(loss_moe.item())
    except Exception as e:
        suite16_results["moe_mlp_error"] = str(e)

    # =========================================================================
    # Canonical 6-axis pareto_score for each component
    # =========================================================================
    # Axes (higher is better):
    #   1. throughput      — tok/s
    #   2. inference       — tok/s on inference hardware
    #   3. loss            — 1 / loss_per_step (lower loss is better)
    #   4. L3_cache        — 1 / mb (lower cache pressure is better)
    #   5. params          — 1 / num_params (fewer params is better)
    #   6. tps_lps         — tps / lps (higher ratio is better)
    # =========================================================================

    component_metrics: dict[str, dict[str, float]] = {}
    component_count = 0

    for comp_name, fwd_key, loss_key in [
        ("bottleneck_ffn", "bottleneck_ffn_forward_ms", "bottleneck_ffn_loss"),
        ("qk_norm", "qk_norm_forward_ms", "qk_norm_loss"),
        ("casted_linear", "casted_linear_forward_ms", "casted_linear_loss"),
        ("vectorized_linear_attn", "vectorized_linear_attn_forward_ms", "vectorized_linear_attn_loss"),
        ("banded_swa", "banded_swa_forward_ms", "banded_swa_loss"),
        ("spectral_normed_linear", "spectral_normed_linear_forward_ms", "spectral_normed_linear_loss"),
        ("scalar_rmsnorm", "scalar_rmsnorm_forward_ms", "scalar_rmsnorm_loss"),
        ("pool_attention", "pool_attention_forward_ms", "pool_attention_loss"),
        ("mor_router", "mor_router_forward_ms", "mor_router_loss"),
        ("loop_block", "loop_block_forward_ms", "loop_block_loss"),
        ("adaptive_softmax_head", "adaptive_softmax_head_forward_ms", "adaptive_softmax_head_loss"),
        ("linear_attention_block", "linear_attention_block_forward_ms", "linear_attention_block_loss"),
        ("rmsnorm", "rmsnorm_forward_ms", "rmsnorm_loss"),
        ("yarn_rope", "yarn_rope_forward_ms", "yarn_rope_loss"),
        ("rope_window", "rope_window_forward_ms", "rope_window_loss"),
        ("nope_attention", "nope_attention_forward_ms", "nope_attention_loss"),
        ("glu_mlp", "glu_mlp_forward_ms", "glu_mlp_loss"),
        ("moe_mlp", "moe_mlp_forward_ms", "moe_mlp_loss"),
    ]:
        if fwd_key not in suite16_results or loss_key not in suite16_results:
            continue

        ms = suite16_results[fwd_key]
        loss = suite16_results[loss_key]

        # Throughput (tok/s) — batch * seq for most, batch * 2 for pool_attention
        is_pool = comp_name == "pool_attention"
        bs = batch * 2 if is_pool else batch * seq
        throughput = bs / (ms / 1000) if ms > 0 else 0

        # L3 cache (MB) — estimate from d_model * batch
        cache_mb_key = f"{comp_name}_mb"
        cache_mb = suite16_results.get(cache_mb_key, 0)
        if cache_mb == 0:
            # Estimate L3 cache from model size: d_model^2 * 4 bytes / 1e6
            cache_mb = (d_model * d_model * 4) / 1e6

        # TPS/LPS ratio
        lps = loss
        tps_lps = throughput / lps if lps > 0 and throughput > 0 else 0

        component_metrics[comp_name] = {
            "throughput": throughput,
            "inference": throughput,  # proxy: same throughput for now
            "loss": 1.0 / loss if loss > 0 else 0,
            "L3_cache": 1.0 / cache_mb if cache_mb > 0 else 0,
            "params": 1.0,  # placeholder — same order of magnitude
            "tps_lps": tps_lps,
        }
        component_count += 1

    # Compute pareto_score for each component that has all axes
    pareto_scores: dict[str, float] = {}
    for comp_name, metrics in component_metrics.items():
        if all(v > 0 for v in metrics.values()):
            # pareto_score expects a dict with specific field names
            score_input = {
                "throughput_tok_s": metrics["throughput"],
                "inference_tok_s": metrics["inference"],
                "loss": 1.0 / metrics["loss"] if metrics["loss"] > 0 else None,
                "l3_mb": 1.0 / metrics["L3_cache"] if metrics["L3_cache"] > 0 else None,
                "params": 1.0 / metrics["params"] if metrics["params"] > 0 else None,
                "efficiency_ratio": metrics["tps_lps"],
            }
            pareto_scores[comp_name] = round(pareto_score(score_input), 4)

    suite16_results["pareto_scores"] = pareto_scores
    suite16_results["component_count"] = component_count

    return ComponentResult(**suite16_results, status="pass")
