"""batch3_checks.py - numerical checks for the batch-3 posts (illustrative, not drop-in code).
Run: python3 batch3_checks.py > batch3_checks_output.txt
"""
import numpy as np
rng = np.random.default_rng(0)
np.set_printoptions(precision=4, suppress=True)
def hdr(s): print("\n== " + s)

# 1. Dyadic (binary-counter) folding: bins = popcount(M) <= floor(log2 M)+1, merges are exact for sums
hdr("1 dyadic folding")
def dyadic_bins(M):
    bins, r = [], 0
    while M:
        if M & 1: bins.append(1 << r)
        M >>= 1; r += 1
    return bins
for M in [1, 7, 1000, 2**20 - 1, 2**20, 1_048_576 // 32]:
    b = dyadic_bins(M)
    print(f"M={M:>8}  bins={len(b):>2}  floor(log2 M)+1={int(np.floor(np.log2(M)))+1:>2}  sizes sum ok={sum(b)==M}")
X = rng.normal(size=(1000, 8))
S1 = X[:512].sum(0) + X[512:768].sum(0) + X[768:].sum(0)
print("monoid sum merge exact:", np.allclose(S1, X.sum(0)))

# 2. Chan/Welford merge and downdate (ChezRD v2 operators)
hdr("2 Chan merge / downdate")
def stats(x): return len(x), x.mean(0), ((x - x.mean(0))**2).sum(0)
def merge(a, b):
    m1, x1, M1 = a; m2, x2, M2 = b; m = m1 + m2; d = x2 - x1
    return m, x1 + d * m2 / m, M1 + M2 + m1 * m2 / m * d**2
def downdate(a, b):  # remove sub-block b from a
    m1, x1, M1 = a; m2, x2, M2 = b; mp = m1 - m2
    xp = (m1 * x1 - m2 * x2) / mp; d = x2 - xp
    return mp, xp, M1 - M2 - mp * m2 / m1 * d**2
A_, B_ = rng.normal(size=(40, 4)) * 3 + 1, rng.normal(size=(24, 4))
full = stats(np.vstack([A_, B_])); mg = merge(stats(A_), stats(B_)); dd = downdate(full, stats(B_))
print("merge  max err mean, M2:", np.abs(mg[1]-full[1]).max(), np.abs(mg[2]-full[2]).max())
print("downdate max err mean, M2:", np.abs(dd[1]-stats(A_)[1]).max(), np.abs(dd[2]-stats(A_)[2]).max())

# 3. How good is a block summary (mean key, + diagonal variance) for a 32-key block?
hdr("3 block log-partition: exact vs 1st-order (Jensen) vs 2nd-order cumulant")
d, N = 64, 32
for scale in [0.5, 1.0, 3.0]:
    errs1, errs2, verr1, verr2 = [], [], [], []
    for _ in range(500):
        K = rng.normal(size=(N, d)) / np.sqrt(d); V = rng.normal(size=(N, d)); q = rng.normal(size=d) * scale
        z = K @ q; lz = np.log(np.exp(z - z.max()).sum()) + z.max()
        kb = K.mean(0); var = K.var(0)
        l1 = np.log(N) + q @ kb                    # MonoidFold floor (exact lower bound by Jensen)
        l2 = l1 + 0.5 * (q**2) @ var               # + 1/2 q^T diag(Sigma) q   (Delta_b)
        errs1.append(lz - l1); errs2.append(lz - l2)
        p = np.exp(z - lz); y = p @ V; yb = V.mean(0)
        verr1.append(np.linalg.norm(y - yb) / np.linalg.norm(y))
    e1, e2 = np.array(errs1), np.array(errs2)
    print(f"logit std~{scale:.1f}: logZ - 1st order: mean {e1.mean():.3f} (min {e1.min():.3f} >= 0 by Jensen)   logZ - 2nd order: mean {e2.mean():+.3f} |max| {np.abs(e2).max():.3f}   rel. error of mean-value readout {np.mean(verr1):.2f}")
# a sharp needle inside the block
K = rng.normal(size=(N, d)) / np.sqrt(d); q = rng.normal(size=d); K[7] = 4 * q / np.linalg.norm(q)
z = K @ q; lz = np.log(np.exp(z).sum()); kb = K.mean(0)
print(f"needle block: exact logZ {lz:.2f}  1st-order {np.log(N)+q@kb:.2f}  2nd-order {np.log(N)+q@kb+0.5*(q**2)@K.var(0):.2f}  needle weight in block {np.exp(z[7]-lz):.2f}")

# 4. RoPE block coherence = Kuramoto order parameter of the phases inside a block
hdr("4 RoPE coherence |mean_j e^{i theta j}| over a block of B positions")
B = 32; dmod = 128
theta = 10000 ** (-np.arange(dmod // 2) * 2 / dmod)
R = np.abs(np.exp(1j * np.outer(np.arange(B), theta)).mean(0))
keep = theta * (B - 1) < np.pi / 2
print(f"B={B}: channels kept by Pi_B (theta(B-1)<pi/2): {keep.sum()}/{len(theta)};  R_b of kept min {R[keep].min():.3f};  R_b of dropped max {R[~keep].max():.3f}, median {np.median(R[~keep]):.3f}")
print("closed form |sin(B th/2)/(B sin(th/2))| matches:", np.allclose(R, np.abs(np.sin(B*theta/2)/(B*np.sin(theta/2)))))
p_big = 1_000_003; th = theta[1]
a32 = float(np.float32(p_big) * np.float32(th)); a64 = p_big * th
wrapped = np.float32(2*np.pi) * np.float32((p_big * th / (2*np.pi)) % 1.0)   # wrap in high precision, then cast
print(f"phase wrap (flowerornament): channel theta={th:.4f}, p=1e6: float32 naive angle error {abs(a32-a64):.3f} rad, cos error {abs(np.cos(a32)-np.cos(a64)):.3f}; wrapped-then-float32 cos error {abs(float(np.cos(wrapped))-np.cos(a64)):.1e}")

# 5. Box (interval) upper bound on q.k: how loose as d grows
hdr("5 box bound u_A(q) = sum_c max(q_c lo_c, q_c hi_c) vs true max_j q.k_j")
for dd_ in [2, 16, 128]:
    gaps = []
    for _ in range(300):
        K = rng.normal(size=(32, dd_)) / np.sqrt(dd_); q = rng.normal(size=dd_)
        lo, hi = K.min(0), K.max(0); ub = np.maximum(q * lo, q * hi).sum(); tm = (K @ q).max()
        gaps.append(ub - tm)
    print(f"d={dd_:>3}: mean (upper bound - true max) = {np.mean(gaps):.2f} logits  (true max ~ {tm:.2f})")

# 6. TV bounds used in SFourdrinier's error bound
hdr("6 TV <= Pinsker sqrt(KL/2), Bretagnolle-Huber sqrt(1-e^-KL), tanh(delta/2) for logit shifts <= delta/2")
viol = 0
for _ in range(20000):
    n = rng.integers(2, 50); z = rng.normal(size=n) * rng.uniform(0.1, 5); dl = rng.uniform(0, 2)
    z2 = z + rng.uniform(-dl/2, dl/2, size=n)
    p = np.exp(z - z.max()); p /= p.sum(); q_ = np.exp(z2 - z2.max()); q_ /= q_.sum()
    tv = 0.5 * np.abs(p - q_).sum(); kl = (p * np.log(p / q_)).sum()
    viol += tv > min(np.sqrt(kl/2), np.sqrt(1 - np.exp(-kl))) + 1e-12
    viol += tv > np.tanh(dl/2) + 1e-12
print("violations in 20000 random trials:", viol)
dl = 1.0; p = np.array([1., 0.]); print(f"tanh bound is tight: two-point case delta=1 -> max TV {np.tanh(0.5):.4f}")
V = rng.normal(size=(30, 8)); p = rng.dirichlet(np.ones(30)); q_ = rng.dirichlet(np.ones(30))
print("||sum (p-q) v|| <= 2 TV max||v||:", np.linalg.norm((p-q_)@V) <= np.abs(p-q_).sum()*np.linalg.norm(V,axis=1).max())

# 7. designerofevery Othello numbers and the 9-point Laplacian
hdr("7 Othello screenshot arithmetic")
print(f"param ratio 108418/1282 = {108418/1282:.1f}x ; residual decay 0.2206/0.0015 = {0.2206/0.0015:.0f}x ; precession vs gamma=0 on 8x8 oracle: {77.5-63.3:.1f} pp")
def welch(m1, s1, m2, s2, n=3): return (m1 - m2) / np.sqrt(s1**2/n + s2**2/n)
print(f"6x6 acc 62.2+-0.9 vs ResNet 61.0+-1.2: t={welch(62.2,.9,61.0,1.2):.2f} ; 8x8 zero-shot 45.0+-1.0 vs 37.0+-0.8: t={welch(45.0,1.0,37.0,.8):.1f} ; gamma=0 vs full on 8x8 acc: t={welch(45.9,2.0,45.0,1.0):.2f}")
L9 = np.array([[1, 4, 1], [4, -20, 4], [1, 4, 1]]) / 6.0
def conv2(x, k):
    xp = np.pad(x, 1); return sum(k[i, j] * xp[i:i+x.shape[0], j:j+x.shape[1]] for i in range(3) for j in range(3))
x = rng.normal(size=(8, 8)); errs = []
for g in [lambda a: np.rot90(a, 1), lambda a: np.rot90(a, 2), lambda a: np.rot90(a, 3), np.fliplr, np.flipud, np.transpose, lambda a: np.rot90(a.T, 2)]:
    errs.append(np.abs(conv2(g(x), L9) - g(conv2(x, L9))).max())
print("9-point Laplacian D4-equivariance max err:", max(errs), "| same stencil works on 6x6 and 8x8: size-agnostic by construction")

# 8. Surprise-gated delta rule (Revedelune9 gate / Dory2.0 adaptive delta)
hdr("8 delta rule with fixed beta vs surprise-gated beta_t = b0*sigmoid(a*surprise - theta)")
dk, T = 16, 1200
Kd = rng.normal(size=(T, dk)); Kd /= np.linalg.norm(Kd, axis=1, keepdims=True)
W1, W2 = rng.normal(size=(dk, dk)), rng.normal(size=(dk, dk))
Vt = np.array([(W1 if t < T//2 else W2) @ Kd[t] for t in range(T)]) + 0.3 * rng.normal(size=(T, dk))
def run(gated, b_fixed=0.1, b0=1.0, a=1.5, th=4.0):
    S = np.zeros((dk, dk)); err = []
    for t in range(T):
        e = Vt[t] - S @ Kd[t]; s = np.linalg.norm(e)
        beta = b0 / (1 + np.exp(-(a * s - th))) if gated else b_fixed
        err.append(s); S += beta * np.outer(e, Kd[t])
    err = np.array(err); return err[T//2:T//2+100].mean(), err[-200:].mean()
for name, g in [("fixed beta=0.1", False), ("surprise-gated", True)]:
    r1, r2 = run(g); print(f"{name:>15}: error in 100 steps after the switch {r1:.2f}; steady-state error {r2:.2f}")

# 9. legallydav1dpro: same visible reading, different hidden phase -> different response
hdr("9 minimal state between pulses: a complex amplitude, not a real reading")
lam = 0.97 * np.exp(1j * 0.4)
hA = 0.5 + 0.0j; hB = 0.5 + 0.6j                        # same real part (the 'reading'), different phase
for name, h in [("A", hA), ("B", hB)]:
    nxt = lam * h + 0.6                                  # same test pulse
    print(f"run {name}: visible Re(h)={h.real:.2f} -> after pulse Re(h)={nxt.real:.3f}  spike(>0.9)={nxt.real > 0.9}")
print("=> the state that must survive is (Re h, Im h) per oscillator (amplitude and phase): 2 reals, i.e. one complex number per (omega, gamma) mode")

# 10. Size arithmetic for AndreBuckingham / joaopissad claims
hdr("10 size arithmetic")
q8 = 34 / 32   # Q8_0 bytes per weight (32 int8 + one fp16 scale per block)
for nm, mib in [("wernicke-v1", 3.7), ("broca-32m-v1", 48.1)]:
    print(f"{nm}: {mib} MiB Q8_0 -> ~{mib*2**20/q8/1e6:.1f}M weights")
D, L, F, Vv = 512, 8, 1536, 30656
att = D*D + 2*D*128 + D*D; mlp = 3*D*F
print(f"broca config estimate: {L}x(attn {att/1e6:.2f}M + SwiGLU {mlp/1e6:.2f}M) + tied emb {Vv*D/1e6:.1f}M = {(L*(att+mlp)+Vv*D)/1e6:.1f}M (before FiD cross-attn)")
print(f"wernicke SwiGLU 1216->512->1024->512 approx {(1216*512 + 2*512*1024 + 1024*512)/1e6:.2f}M weights")
print(f"CarbonVision: 472114 params INT8 = {472114/2**20:.2f} MiB ; 11.17M/0.472M = {11.17/0.472114:.1f}x  (ResNet-20, 0.27M params, reports 91.25% on CIFAR-10)")
print(f"Dory2.0 layers at K=2: 14+24*2+14 = {14+24*2+14}; Fold-KV speed ratio 40.1/15.1 = {40.1/15.1:.2f}x but measured at 1M vs 64K context")

# 11. roydherbert: diffusive vs telegraph (Maxwell-Cattaneo) branch in the (omega, gamma) lens
hdr("11 telegraph modes tau*u_tt + u_t = D*u_xx  ->  tau*lam^2 + lam + D*k^2 = 0")
tau, Dc = 0.05, 1.0
for k in [0.5, 2.0, 4.0]:
    lam_ = np.roots([tau, 1.0, Dc * k**2])
    print(f"k={k}: eigenvalues {lam_}  oscillatory={np.iscomplexobj(lam_) and abs(lam_[0].imag)>0}  (threshold k > 1/(2 sqrt(tau D)) = {1/(2*np.sqrt(tau*Dc)):.2f})")
print("tau=0 (pure diffusion): lam = -D k^2, real -> pure gamma, no omega")
