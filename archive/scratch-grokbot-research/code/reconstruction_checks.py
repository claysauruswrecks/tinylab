"""reconstruction_checks.py - cheap numeric checks for the reconstruction section (§11). Illustrative, not drop-in.
Run: python3 reconstruction_checks.py > reconstruction_checks_output.txt   (needs gcc for R1)
"""
import numpy as np, subprocess, os
rng = np.random.default_rng(0)
HERE = os.path.dirname(os.path.abspath(__file__))
def hdr(s): print("\n== " + s, flush=True)

# R1. A tiny PAQ-style context-mixing byte model (cm_tiny.c): how low does bpb get at a ~1.5 MB budget?
hdr("R1 context mixing on War and Peace (3.36 MB, online, no pretraining, no neural net beyond one logistic mixer)")
subprocess.run(["gcc", "-O2", "-o", "/tmp/cm_tiny", os.path.join(HERE, "cm_tiny.c"), "-lm"], check=True)
for budget, match, gen in [(393216, 1, 0), (1572864, 0, 0), (1572864, 1, 400), (6291456, 1, 0), (33554432, 1, 400)]:
    out = subprocess.run(["/tmp/cm_tiny", os.path.join(HERE, "pg2600.txt"), "3400000", str(budget), str(match), str(gen), "0.5", "3", "0.005", "0.1"],
                         capture_output=True, text=True).stdout
    print(out.strip())

# R2. Growth: which operators preserve the function exactly?
hdr("R2 function-preserving growth")
def mlp(x, W1, b1, W2): return np.maximum(x @ W1 + b1, 0) @ W2
x = rng.normal(size=(64, 16)); W1, b1, W2 = rng.normal(size=(16, 32)), rng.normal(size=32), rng.normal(size=(32, 8))
y = mlp(x, W1, b1, W2)
j = rng.integers(0, 32, size=8)                                  # Net2WiderNet: copy 8 hidden units, split their outgoing weights
W1w, b1w = np.concatenate([W1, W1[:, j]], 1), np.concatenate([b1, b1[j]])
cnt = np.ones(32); np.add.at(cnt, j, 1); W2s = W2 / cnt[:, None]
W2w = np.concatenate([W2s, W2s[j]], 0)
print("Net2WiderNet 32->40 hidden, max output change:", np.abs(mlp(x, W1w, b1w, W2w) - y).max())
h = rng.normal(size=(64, 8)); Wa, Wb = rng.normal(size=(8, 16)), np.zeros((16, 8))  # new residual block, zero-init output
print("zero-init residual block inserted, max change:", np.abs((h + np.maximum(h @ Wa, 0) @ Wb) - h).max())
Wl = rng.normal(size=(8, 8)) * 0.3; f = lambda z: z + np.tanh(z @ Wl)
print(f"G_stack-style copy (apply the same block twice) relative change: {np.linalg.norm(f(f(h)) - f(h)) / np.linalg.norm(f(h)):.2f}  (not function-preserving; it is a warm start)")

# R3. Modern Hopfield update = one attention step, and it lowers an energy
hdr("R3 modern Hopfield = attention")
d, Np, beta = 64, 200, 8.0
X = rng.normal(size=(d, Np)); X /= np.linalg.norm(X, axis=0)
def lse(z): m = z.max(); return m + np.log(np.exp(z - m).sum())
def E(xi): return -lse(beta * X.T @ xi) / beta + 0.5 * xi @ xi
xi = X[:, 7] + 0.6 * rng.normal(size=d) / np.sqrt(d)
for it in range(3):
    s = beta * X.T @ xi; p = np.exp(s - s.max()); p /= p.sum(); new = X @ p
    print(f"step {it}: energy {E(xi):+.4f} -> {E(new):+.4f}; cosine to stored pattern 7: {new @ X[:, 7] / np.linalg.norm(new):.4f}")
    xi = new

# R4. Integrators: explicit Euler vs symplectic leapfrog vs Cayley rotation
hdr("R4 energy drift of a harmonic oscillator over 10,000 steps (dt = 0.1)")
dt, n = 0.1, 10000
q, p_ = 1.0, 0.0
for _ in range(n): q, p_ = q + dt * p_, p_ - dt * q
qe = 0.5 * (q * q + p_ * p_)
q, p_ = 1.0, 0.0
for _ in range(n): p_ -= 0.5 * dt * q; q += dt * p_; p_ -= 0.5 * dt * q
ql = 0.5 * (q * q + p_ * p_)
Om = np.array([[0, -1.0], [1.0, 0]]) * dt; Cay = np.linalg.solve(np.eye(2) - Om / 2, np.eye(2) + Om / 2)
z = np.array([1.0, 0.0])
for _ in range(n): z = Cay @ z
print(f"start energy 0.5 | explicit Euler {qe:.3e} | leapfrog {ql:.6f} | Cayley {0.5 * z @ z:.12f}")

# R5. Koopman / DMD: a linear operator fitted to trajectories recovers (omega, gamma)
hdr("R5 DMD recovers per-mode (omega, gamma)")
om_true, ga_true = np.array([0.3, 1.1]), np.array([0.98, 0.9])
A = np.zeros((4, 4))
for k in range(2):
    c, s = np.cos(om_true[k]), np.sin(om_true[k]); A[2*k:2*k+2, 2*k:2*k+2] = ga_true[k] * np.array([[c, -s], [s, c]])
Q = np.linalg.qr(rng.normal(size=(4, 4)))[0]; A = Q @ A @ Q.T
Z = [rng.normal(size=4)]
for _ in range(200): Z.append(A @ Z[-1] + 1e-3 * rng.normal(size=4))
Z = np.array(Z).T; K = Z[:, 1:] @ np.linalg.pinv(Z[:, :-1]); ev = np.linalg.eigvals(K)
print("DMD eigenvalues -> (omega, gamma):", sorted({(round(abs(np.angle(e)), 3), round(abs(e), 3)) for e in ev}), " true:", list(zip(om_true, ga_true)))
th = [0.5, 0.0]                                                   # nonlinear pendulum, lifted with a small dictionary
traj = []
for _ in range(400):
    traj.append(th[:]); th[1] -= 0.05 * np.sin(th[0]); th[0] += 0.05 * th[1]
traj = np.array(traj)
def lift(t): return np.stack([t[:, 0], t[:, 1], np.sin(t[:, 0]), np.cos(t[:, 0]) * t[:, 1], t[:, 0]**3], 1).T
L = lift(traj); Kp = L[:, 1:] @ np.linalg.pinv(L[:, :-1])
pred = [L[:, 0]]
for _ in range(399): pred.append(Kp @ pred[-1])
err = np.abs(np.array(pred)[:, 0] - traj[:, 0]).max()
print(f"pendulum (amplitude 0.5 rad), 5-function lifted linear model, 400-step rollout max angle error {err:.4f} rad")

# R6. FHRR / VSA binding with unit phasors: binding = adding phases (a RoPE-like rotation)
hdr("R6 FHRR binding capacity (d = 512 phasors, 1,000-item codebook)")
dv, M = 512, 1000
keys = np.exp(1j * rng.uniform(0, 2*np.pi, (M, dv))); vals = np.exp(1j * rng.uniform(0, 2*np.pi, (M, dv)))
for Kp_ in [5, 20, 50, 100, 200]:
    ids_ = rng.choice(M, Kp_, replace=False); mem = (keys[ids_] * vals[ids_]).sum(0)       # bind = multiply phasors, bundle = add
    rec = mem[None, :] * np.conj(keys[ids_])                                              # unbind = multiply by conjugate
    acc = np.mean(np.argmax((rec @ np.conj(vals).T).real, 1) == ids_)
    print(f"{Kp_:>4} bound pairs in one {dv}-dim vector: recall accuracy {acc:.3f}")

# R7. What "1.55 MB" means at different precisions, and ternary error
hdr("R7 size arithmetic and ternary (absmean) quantisation")
P = 1.55e6
print(f"1.55M params: fp32 {P*4/1e6:.2f} MB, fp16 {P*2/1e6:.2f} MB, int8 {P/1e6:.2f} MB, ternary 1.58-bit {P*1.58/8/1e6:.2f} MB")
Wt = rng.normal(size=(512, 512)); s = np.abs(Wt).mean(); Wq = np.clip(np.round(Wt / s), -1, 1) * s
print(f"ternary absmean: relative weight error {np.linalg.norm(Wt - Wq) / np.linalg.norm(Wt):.3f}; output cosine on random inputs {np.mean([(Wt@v)@(Wq@v)/np.linalg.norm(Wt@v)/np.linalg.norm(Wq@v) for v in rng.normal(size=(50,512))]):.3f}")

# R8. Kuramoto binding: two groups lock internally but not to each other
hdr("R8 Kuramoto binding (two groups of 20 oscillators)")
nK = 40; g = np.array([0]*20 + [1]*20); omg = np.where(g == 0, 1.0, 1.6) + 0.05 * rng.normal(size=nK)
Kc = np.where(g[:, None] == g[None, :], 2.0, 0.05)
phs = rng.uniform(0, 2*np.pi, nK)
r = lambda a: abs(np.exp(1j * a).mean()); rs = []
for t_ in range(8000):
    phs += 0.01 * (omg + (Kc * np.sin(phs[None, :] - phs[:, None])).mean(1))
    if t_ >= 4000: rs.append((r(phs[g==0]), r(phs[g==1]), r(phs)))
rs = np.array(rs)
print(f"time-averaged order parameter: group A {rs[:,0].mean():.3f}, group B {rs[:,1].mean():.3f}, all 40 {rs[:,2].mean():.3f} (min {rs[:,2].min():.3f}, max {rs[:,2].max():.3f})")

# R9. "Spectroscopy": a weight matrix with a hidden analytic part
hdr("R9 spectroscopy: recover a circulant (convolution) operator hidden in a 'trained' matrix")
nS = 256; kern = np.exp(-np.arange(nS) / 6.0) * np.cos(0.7 * np.arange(nS))                  # an analytic damped-oscillation kernel
C = np.array([np.roll(kern, i) for i in range(nS)]); Wtr = C + 0.05 * rng.normal(size=(nS, nS)) / np.sqrt(nS) + 10.0 * np.outer(rng.normal(size=nS), rng.normal(size=nS)) / nS
kh = np.array([np.mean([Wtr[i, (i + k) % nS] for i in range(nS)]) for k in range(nS)])     # average along wrapped diagonals
Ch = np.array([np.roll(kh, i) for i in range(nS)]); R_ = Wtr - Ch
U, S_, Vt = np.linalg.svd(R_); R1 = S_[0] * np.outer(U[:, 0], Vt[0])
rel = lambda M_: np.linalg.norm(Wtr - M_) / np.linalg.norm(Wtr)
print(f"params dense {nS*nS}; circulant {nS} (+ rank-1 {2*nS}); relative error: circulant only {rel(Ch):.3f}, circulant + rank-1 {rel(Ch + R1):.3f}; fitted kernel matches analytic one: corr {np.corrcoef(kh, kern)[0,1]:.4f}")
print("fitted kernel's dominant frequency (rad/sample):", round(float(np.argmax(np.abs(np.fft.rfft(kh))) * 2 * np.pi / nS), 3), "(true 0.7)")
