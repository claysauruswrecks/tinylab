# s14_checks.py - cheap CPU checks for section 14 (illustrative). Run from analysis/.
import numpy as np, itertools
rng = np.random.default_rng(14)
def lse(x, axis=-1):
    m = x.max(axis=axis, keepdims=True); return (m + np.log(np.exp(x - m).sum(axis=axis, keepdims=True))).squeeze(axis)

print('M1 multipole bins for long context: exact log-sum-exp per bin vs monopole (mean key + log N) vs + quadrupole (covariance term)')
d, B, nb, nq = 64, 64, 64, 256
beta = 1/np.sqrt(d)
for sig in (0.25, 0.5, 1.0, 2.0):
    C = rng.normal(size=(nb, d)) * 1.0
    K = C[:, None, :] + sig * rng.normal(size=(nb, B, d))
    Q = rng.normal(size=(nq, d)) * 2.0
    S = beta * np.einsum('qd,nbd->qnb', Q, K)
    ex = lse(S, -1)                                   # exact per-bin log mass
    mu = K.mean(1); Kc = K - mu[:, None, :]
    mono = np.log(B) + beta * Q @ mu.T
    quad = mono + 0.5 * beta**2 * np.einsum('qd,nbd,qe,nbe->qn', Q, Kc, Q, Kc, optimize=True) / B
    def binerr(a):
        pa = np.exp(a - lse(a)[:, None]); pe = np.exp(ex - lse(ex)[:, None])
        return np.abs(a - ex).mean(), 0.5 * np.abs(pa - pe).sum(1).mean()
    Rbar = (np.linalg.norm(mu, axis=1) / np.linalg.norm(K, axis=2).mean(1)).mean()
    e1, t1 = binerr(mono); e2, t2 = binerr(quad)
    print(f'  noise {sig:4.2f} (coherence R={Rbar:.2f}): monopole log-mass err {e1:.3f}, bin-mass TV {t1:.3f} | +quadrupole err {e2:.4f}, TV {t2:.4f}')
print('  memory per bin: monopole d+1 floats; quadrupole adds d*d (or a rank-r factor d*r)')
print()

print('Q1 online learning with 4-bit weights and no float master copy (logistic, d=64, 20k steps, step 1/8 grid)')
d = 64; wt = rng.normal(size=d); wt /= np.linalg.norm(wt) / 3
Xte = rng.normal(size=(5000, d)); yte = (Xte @ wt > 0).astype(float)
def run(mode, lr=0.02, steps=20000, seed=1):
    r = np.random.default_rng(seed); step = 1/8
    w = np.zeros(d); res = np.zeros(d); flips = 0
    for t in range(steps):
        x = r.normal(size=d); y = float(x @ wt > 0)
        p = 1/(1+np.exp(-x @ w)); delta = lr * (y - p) * x
        if mode == 'fp32': w = w + delta; continue
        if mode == 'nearest': new = np.round((w + delta)/step)*step
        elif mode == 'stochastic': z = (w + delta)/step; new = (np.floor(z) + (r.random(d) < z - np.floor(z)))*step
        elif mode in ('ef', 'ef4'):
            z = w + delta + res; new = np.round(z/step)*step; res = z - new
            if mode == 'ef4': res = np.round(res/(step/16))*(step/16)   # residual kept in 4 bits
        new = np.clip(new, -1, 1-step); flips += (new != w).sum(); w = new
    acc = ((Xte @ w > 0) == yte).mean(); return acc, flips/(steps*d)
for m in ('fp32', 'nearest', 'stochastic', 'ef', 'ef4'):
    a, f = run(m); print(f'  {m:10s}: test accuracy {a:.3f}   weight-code changes per weight per step {f:.4f}')
print()

print('Q2 writing a new skill into quiet directions (null-space of the old task inputs), linear regression d=64')
d = 64; U = np.linalg.qr(rng.normal(size=(d, d)))[0]
def data(n, w, ev):
    X = (rng.normal(size=(n, d)) * np.sqrt(ev)) @ U.T; return X, X @ w + 0.1*rng.normal(size=n)
evA = np.r_[np.full(8, 25.0), np.full(56, 0.05)]                 # old task lives on 8 "highway" directions
evB = np.r_[np.full(8, 25.0), np.full(56, 1.0)]                  # new task also uses the quiet directions
wA = rng.normal(size=d); XA, yA = data(4000, wA, evA)
W0 = np.linalg.lstsq(XA, yA, rcond=None)[0]
delta = U @ np.r_[0.3*rng.normal(size=8), rng.normal(size=56)]   # new skill: mostly quiet, a little conflict on highways
wB = W0 + delta; XB, yB = data(4000, wB, evB)
Ca = XA.T @ XA / len(XA); vals, vecs = np.linalg.eigh(Ca); Ptop = vecs[:, -8:]
lB0 = np.mean((XB @ W0 - yB)**2)
for name, P in (('unconstrained', np.eye(d)), ('quiet directions only', np.eye(d) - Ptop @ Ptop.T)):
    w = W0.copy()
    for t_ in range(4000):
        i = rng.integers(0, len(XB), 64); g = XB[i].T @ (XB[i] @ w - yB[i]) / 64
        w -= 0.004 * P @ g
    lA = np.mean((XA @ w - yA)**2); lB = np.mean((XB @ w - yB)**2)
    print(f'  {name:22s}: old-task MSE {lA:.3f} (before {np.mean((XA@W0-yA)**2):.3f})  new-task MSE {lB:.3f} (before {lB0:.3f})')
print()

print('E1 quantising 2D pairs (6 bits per pair) for rotating vectors: MSE and rotation ripple')
N = 64
rq = np.sqrt(-2*np.log(1 - (np.arange(8)+0.5)/8))                 # Rayleigh quantiles (radius of 2D Gaussian)
gq = np.sort(np.sqrt(2)*np.array([-1.534, -0.887, -0.489, -0.157, 0.157, 0.489, 0.887, 1.534])/np.sqrt(2))  # Gaussian 8-level Lloyd-Max
phi = (np.sqrt(5)-1)/2
books = {}
books['square grid 8x8 (Lloyd-Max per axis)'] = np.array([[a, b] for a in gq for b in gq])
books['polar 8 radii x 8 angles'] = np.array([[r*np.cos(2*np.pi*k/8), r*np.sin(2*np.pi*k/8)] for r in rq for k in range(8)])
books['polar, golden twist per ring'] = np.array([[r*np.cos(2*np.pi*(k + j*phi)/8), r*np.sin(2*np.pi*(k + j*phi)/8)] for j, r in enumerate(rq) for k in range(8)])
ii = np.arange(N); rv = np.sqrt(-2*np.log(1-(ii+0.5)/N)); books['Vogel sunflower spiral, 64 points'] = np.c_[rv*np.cos(2*np.pi*ii*phi), rv*np.sin(2*np.pi*ii*phi)]
X = rng.normal(size=(20000, 2)); cb = X[rng.choice(len(X), N, replace=False)].copy()
for it in range(60):
    a = ((X[:, None, :] - cb[None])**2).sum(-1).argmin(1)
    for k in range(N):
        if (a == k).any(): cb[k] = X[a == k].mean(0)
books['k-means (Lloyd) 64, reference'] = cb
radii = np.sqrt(-2*np.log(1 - (np.arange(200)+0.5)/200)); al = np.linspace(0, 2*np.pi, 721)[:-1]
for name, cbk in books.items():
    pts = np.stack([np.outer(radii, np.cos(al)), np.outer(radii, np.sin(al))], -1).reshape(-1, 2)
    e = ((pts[:, None, :] - cbk[None])**2).sum(-1).min(1).reshape(len(radii), len(al))
    rip = (e.std(1) / e.mean(1)).mean()
    print(f'  {name:38s}: MSE {e.mean():.4f}   ripple over rotation (std/mean, avg over radii) {100*rip:.0f}%')
print()

print('E2 key mean-centering before 4-bit quantisation (softmax ignores a constant shift of q.k); 200 trials')
T, d = 512, 64; ratios = []; er_raw = []; er_cen = []
def q4(M):
    s_ = np.abs(M).max(0) / 7; return np.round(M / s_) * s_
for trial in range(200):
    mu = np.zeros(d); mu[:4] = 30.0
    Kk = rng.normal(size=(T, d)) + mu; Vv = rng.normal(size=(T, d)); q = rng.normal(size=d)
    def attn(Kx): z = Kx @ q / 8; p_ = np.exp(z - z.max()); p_ /= p_.sum(); return p_ @ Vv
    ref = attn(Kk); m = Kk.mean(0)
    er_raw.append(np.linalg.norm(attn(q4(Kk)) - ref)); er_cen.append(np.linalg.norm(attn(q4(Kk - m) + m) - ref))
er_raw = np.array(er_raw); er_cen = np.array(er_cen)
print(f'  mean attention-output error: raw 4-bit keys {er_raw.mean():.4f}; centred {er_cen.mean():.4f}; ratio of means {er_raw.mean()/er_cen.mean():.2f}x; median per-trial ratio {np.median(er_raw/er_cen):.2f}x')
print('  (bias of 30 in 4 of 64 dims; per-channel absmax scales)')
print()

print('W1 rigid rotation vs ridge map when the true map has shear (n=32, 256 noisy pairs), test cosine on new keys')
n = 32
for eps in (0.0, 0.1, 0.2, 0.4):
    R = np.linalg.qr(rng.normal(size=(n, n)))[0]; S = rng.normal(size=(n, n)); S = (S + S.T)/2; S -= np.trace(S)/n*np.eye(n); S /= np.linalg.norm(S, 2)
    A = R @ (np.eye(n) + eps*S)
    Kx = rng.normal(size=(256, n)); Vx = Kx @ A.T + 0.05*rng.normal(size=(256, n))
    Rid = np.linalg.solve(Kx.T@Kx + 1e-2*np.eye(n), Kx.T@Vx).T
    U_, _, Vt_ = np.linalg.svd(Vx.T @ Kx); Ro = U_ @ Vt_
    Kt = rng.normal(size=(1000, n)); Vt = Kt @ A.T
    rel = lambda M: np.linalg.norm(Kt@M.T - Vt)/np.linalg.norm(Vt)
    print(f'  shear {eps:.1f}: relative error  ridge {rel(Rid):.3f}   best rotation {rel(Ro):.3f}')
v = rng.normal(size=(3, 16)); v[1] = v[0] + 0.6*v[1]; v[2] = v[0] + 0.6*v[2]; v /= np.linalg.norm(v, axis=1, keepdims=True)
G = v @ v.T; w_, E = np.linalg.eigh(G); L = E @ np.diag(w_**-0.5) @ E.T @ v
Q_, _ = np.linalg.qr(v.T); GS = (Q_.T * np.sign(np.diag(Q_.T @ v.T))[:, None])
print(f'  stacking 3 overlapping directions (mean |cos| {np.abs(G[np.triu_indices(3,1)]).mean():.2f}): change per vector  Gram-Schmidt {np.linalg.norm(GS - v, axis=1).round(3)}  Lowdin {np.linalg.norm(L - v, axis=1).round(3)}')
print()

print('L1 frozen vs living couplings when the world changes (64 +-1 spins, Hebbian bonds, weak field)')
N = 64; A = rng.choice([-1, 1], N); Bp = A.copy(); Bp[rng.choice(N, 24, replace=False)] *= -1
J = np.outer(A, A) / N; np.fill_diagonal(J, 0)
rules = (('frozen bonds', 'none', 0.0), ('self-Hebbian bonds (learn own state)', 'self', 0.1),
         ('decaying bonds (forget only)', 'decay', 0.02), ('living bonds (learn the drive)', 'drive', 0.02))
for name, rule, eta in rules:
    s = A.copy(); Jl = J.copy(); hit = None
    for t_ in range(300):
        s = np.sign(Jl @ s + 0.5 * Bp + 1e-9)
        if rule == 'self': Jl = (1-eta)*Jl + eta*np.outer(s, s)/N
        if rule == 'decay': Jl = (1-eta)*Jl
        if rule == 'drive': Jl = (1-eta)*Jl + eta*np.outer(Bp, Bp)/N
        np.fill_diagonal(Jl, 0)
        if hit is None and (s @ Bp)/N > 0.99: hit = t_+1
    print(f'  {name:38s}: overlap with new pattern after 300 steps {(s@Bp)/N:+.2f}; steps to reach 0.99: {hit}')
print('  (old and new patterns overlap 0.25; field 0.5 is too weak to beat the frozen bonds)')
print()

print('Z1 exact Z8 accumulator vs count features for running sums mod 8 (train on length <= 3, test on length 8)')
def sample(L, n): X = rng.integers(0, 8, (n, L)); return X, X.sum(1) % 8
from collections import Counter
Xs, ys = [], []
for L in (1, 2, 3): X, y = sample(L, 3000); Xs += list(X); ys += list(y)
phase = np.zeros(8, int)
for tok in range(8):
    c = Counter(y for x, y in zip(Xs, ys) if len(x) == 1 and x[0] == tok); phase[tok] = c.most_common(1)[0][0]
Xt, yt = sample(8, 3000)
acc_z8 = ((phase[Xt].sum(1) % 8) == yt).mean()
F = np.array([np.bincount(x, minlength=8) for x in Xs]); Y = np.array(ys)
W = np.zeros((9, 8))
for ep in range(300):
    Z = np.c_[F, np.ones(len(F))] @ W; P = np.exp(Z - Z.max(1, keepdims=True)); P /= P.sum(1, keepdims=True); P[np.arange(len(Y)), Y] -= 1
    W -= 0.05 * np.c_[F, np.ones(len(F))].T @ P / len(Y)
Ft = np.array([np.bincount(x, minlength=8) for x in Xt])
acc_lin = ((np.c_[Ft, np.ones(len(Ft))] @ W).argmax(1) == yt).mean()
tr_lin = ((np.c_[F, np.ones(len(F))] @ W).argmax(1) == Y).mean()
print(f'  Z8 phase accumulator (token phases learned from length-1 examples): length-8 accuracy {acc_z8:.3f}')
print(f'  linear softmax on token counts: train (L<=3) accuracy {tr_lin:.3f}, length-8 accuracy {acc_lin:.3f} (chance 0.125)')
print()

print('T1 tensor-geometry arithmetic (mmaaz post): M(n) tensor computes matmul; Strassen rank-7 decomposition of M(2); the 3-variable bound')
def M(n):
    T = np.zeros((n*n, n*n, n*n), int)
    for i in range(n):
        for j in range(n):
            for k in range(n): T[i*n+j, j*n+k, i*n+k] = 1
    return T
for n in (2, 3):
    A_ = rng.integers(-5, 5, (n, n)); B_ = rng.integers(-5, 5, (n, n))
    print(f'  n={n}: einsum with M(n) equals A@B: {np.array_equal(np.einsum("ijk,i,j->k", M(n), A_.ravel(), B_.ravel()).reshape(n, n), A_@B_)}')
u = [[1,0,0,1],[0,0,1,1],[1,0,0,0],[0,0,0,1],[1,1,0,0],[-1,0,1,0],[0,1,0,-1]]
v = [[1,0,0,1],[1,0,0,0],[0,1,0,-1],[-1,0,1,0],[0,0,0,1],[1,1,0,0],[0,0,1,1]]
w = [[1,0,0,1],[0,0,1,-1],[0,1,0,1],[1,0,1,0],[-1,1,0,0],[0,0,0,1],[1,0,0,0]]
T7 = sum(np.einsum('i,j,k->ijk', np.array(a), np.array(b), np.array(c)) for a, b, c in zip(u, v, w))
print(f'  Strassen: 7 rank-one terms reproduce M(2) exactly: {np.array_equal(T7, M(2))}  -> omega <= log2(7) = {np.log2(7):.4f}')
best = 0
for a in np.linspace(0.05, 0.6, 111):
    for b in np.linspace(0.05, 0.6, 111):
        if a + b - 1/(1/a+1/b+1e9) > 1: continue
        lo, hi = 1e-9, 2.0
        for _ in range(50):
            c = (lo+hi)/2
            if c > 0 and a+b+c - 1/(1/a+1/b+1/c) <= 1: lo = c
            else: hi = c
        best = max(best, 2*(a+b+lo))
print(f'  max 2(a+b+c) s.t. a+b+c - (1/a+1/b+1/c)^-1 <= 1 by grid search: {best:.4f} (post: 9/4 = 2.25 at a=b=c=3/8)')
