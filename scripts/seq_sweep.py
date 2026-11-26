"""Seq-len throughput sweep for composition model (LoGo-only, mol_enabled=false)."""
import argparse
import time
import torch
import torch.nn.functional as F

from tinylab.config import Config
from tinylab.train.models import build_model


def profile_seq_len(T, compile_flag, n_warmup=3, n_profile=5):
    """Profile throughput at a single sequence length."""
    c = Config()
    for k, v in {
        'd_model': 256, 'n_layers': 3, 'window': 128, 'd_head': 128, 'q_heads': 2,
        'kv_heads': 2, 'd_ff': 512, 'act': 'relu2', 'readout': 'tied', 'n_rounds': 3,
        'n_experts': 3, 're_inject': True, 'route_stat': 'prefix', 'mol_enabled': False,
        'logo': True, 'logo_pool_ratio': 4,
    }.items():
        object.__setattr__(c.model, k, v)

    model = build_model(c, 'composition', d_model=256, n_layers=3, n_rounds=3, n_experts=3,
                         re_inject=True, route_stat='prefix', mol_enabled=False,
                         logo=True, logo_pool_ratio=4)
    model = model.to('cpu')
    model.eval()

    if compile_flag:
        model = torch.compile(model, mode='max-autotune')

    xs = [torch.randint(0, 10000, (4, T), device='cpu') for _ in range(n_warmup + n_profile)]
    masks = [torch.tril(torch.ones(T, T, device='cpu')).unsqueeze(0).unsqueeze(0) for _ in range(n_warmup + n_profile)]
    tgts = [torch.randint(0, 10000, (4, T), device='cpu') for _ in range(n_warmup + n_profile)]

    # Warmup
    for x, m in zip(xs[:n_warmup], masks[:n_warmup]):
        _ = model.body(x, m)

    # Profile
    times = []
    for x, m, tgt in zip(xs[n_warmup:], masks[n_warmup:], tgts[n_warmup:]):
        t0 = time.time()
        h = model.body(x, m)
        logits = model.tied_logits(h[:, -1, :])
        loss = F.cross_entropy(logits, tgt[:, -1].reshape(-1))
        t_fwd = time.time() - t0

        t0 = time.time()
        loss.backward()
        t_bwd = time.time() - t0

        total = t_fwd + t_bwd
        total_tokens = 4 * T  # batch=4
        times.append((t_fwd, t_bwd, total, total_tokens, total_tokens / total))

    avg_fwd = sum(t[0] for t in times) / len(times)
    avg_bwd = sum(t[1] for t in times) / len(times)
    avg_total = sum(t[2] for t in times) / len(times)
    avg_tok_s = sum(t[4] for t in times) / len(times)
    total_tokens = sum(t[3] for t in times) / len(times)

    return {
        'seq_len': T,
        'compile': compile_flag,
        'fwd_s': avg_fwd,
        'bwd_s': avg_bwd,
        'total_s': avg_total,
        'tokens': total_tokens,
        'tok_s': avg_tok_s,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--seq-lens', nargs='+', type=int, default=[512, 1024, 2048, 4096, 8192, 16384, 32768])
    parser.add_argument('--compile', action='store_true')
    parser.add_argument('--uncompiled', action='store_true')
    parser.add_argument('--both', action='store_true', default=True)
    args = parser.parse_args()

    seq_lens = args.seq_lens

    results = []
    for T in seq_lens:
        if args.both or args.compile:
            r = profile_seq_len(T, compile_flag=True)
            results.append(r)
            print(f"  compiled T={T:6d}: {r['tok_s']:10.0f} tok/s "
                  f"(fwd={r['fwd_s']:.3f}s, bwd={r['bwd_s']:.3f}s, total={r['total_s']:.3f}s)")

        if args.both or args.uncompiled:
            r = profile_seq_len(T, compile_flag=False)
            results.append(r)
            print(f"  uncompiled T={T:6d}: {r['tok_s']:10.0f} tok/s "
                  f"(fwd={r['fwd_s']:.3f}s, bwd={r['bwd_s']:.3f}s, total={r['total_s']:.3f}s)")

    # Summary table
    print(f"\n{'SeqLen':>8s} {'Compile':>10s} {'Fwd(s)':>8s} {'Bwd(s)':>8s} {'Total(s)':>10s} {'Tokens':>10s} {'Tok/s':>10s}")
    print("-" * 70)
    for r in results:
        print(f"{r['seq_len']:8d} {'Yes' if r['compile'] else 'No':>10s} "
              f"{r['fwd_s']:8.3f} {r['bwd_s']:8.3f} {r['total_s']:10.3f} "
              f"{r['tokens']:10.0f} {r['tok_s']:10.0f}")


if __name__ == '__main__':
    main()
