# omega_gamma_checks.py -- numerical checks for the "(omega, gamma) complex-oscillator" section.
# float64 / complex128 on CPU. Every number quoted in the report comes from the printed output.
import numpy as np, torch, math
rng = np.random.default_rng(0)
P = lambda *a: print(*a, flush=True)
def maxerr(a, b): return float(np.max(np.abs(np.asarray(a) - np.asarray(b))))

P("== C1 RoPE is a complex multiply; score depends only on n-m ==")
d = 8; theta = 10000.0 ** (-np.arange(d // 2) * 2 / d)
def rope_real(x, pos):                       # pairwise 2x2 rotation, as in RoFormer eq. (13)
    x = x.reshape(-1, 2); c, s = np.cos(pos * theta), np.sin(pos * theta)
    return np.stack([c * x[:, 0] - s * x[:, 1], s * x[:, 0] + c * x[:, 1]], 1).reshape(-1)
def rope_cplx(x, pos):                       # same thing: (x0 + i x1) * e^{i pos theta}
    z = x[0::2] + 1j * x[1::2]; z = z * np.exp(1j * pos * theta)
    return np.stack([z.real, z.imag], 1).reshape(-1)
q, k = rng.standard_normal(d), rng.standard_normal(d)
P("real-rotation vs complex-multiply max err:", maxerr(rope_real(q, 7), rope_cplx(q, 7)))
s1 = rope_real(q, 17) @ rope_real(k, 10); s2 = rope_real(q, 107) @ rope_real(k, 100)
P("score(17,10) - score(107,100):", abs(s1 - s2))
P("2x2 block [[g cos w, -g sin w],[g sin w, g cos w]] == complex scalar g e^{iw}:",
  maxerr(np.array([[0.9*np.cos(.3), -0.9*np.sin(.3)], [0.9*np.sin(.3), 0.9*np.cos(.3)]]) @ np.array([1., 2.]),
         (lambda z: [z.real, z.imag])(0.9 * np.exp(.3j) * (1 + 2j))))

P("\n== C2 diagonal complex recurrence h_t = lam h_{t-1} + b x_t  ==  causal convolution with kernel lam^k ==")
T, N = 200, 16
gam = rng.uniform(0.8, 0.999, N); om = rng.uniform(0, np.pi, N); lam = gam * np.exp(1j * om)
b = rng.standard_normal(N) + 1j * rng.standard_normal(N); x = rng.standard_normal(T)
h = np.zeros(N, complex); H = []
for t in range(T): h = lam * h + b * x[t]; H.append(h.copy())
H = np.array(H)
K = lam[None, :] ** np.arange(T)[:, None] * b[None, :]       # kernel K_k = lam^k b
Hc = np.array([np.sum(K[:t + 1][::-1] * x[:t + 1, None], 0) for t in range(T)])
P("recurrent vs convolution max err:", maxerr(H, Hc))
P("Re(lam^k) = gam^k cos(om k)  (damped-oscillator impulse response); memory horizon 1/(1-gam) for gam=0.99:", 1 / (1 - 0.99))

P("\n== C3 RetNet retention: parallel == recurrent == chunkwise (complex gamma e^{i theta}) ==")
T, dk, dv, g = 64, 8, 4, 0.95
th = rng.uniform(0, 1, dk)
Q, Kk, V = (rng.standard_normal((T, dk)) for _ in range(2)), None, None
Q = rng.standard_normal((T, dk)); Kk = rng.standard_normal((T, dk)); V = rng.standard_normal((T, dv))
n = np.arange(T)
Qr = Q * np.exp(1j * n[:, None] * th); Kr = Kk * np.exp(1j * n[:, None] * th)   # xPos/RoPE-style rotation
D = np.where(n[:, None] >= n[None, :], g ** (n[:, None] - n[None, :]).clip(0), 0.0)
O_par = ((Qr @ Kr.conj().T) * D) @ V                                            # RetNet eq. (5)
S = np.zeros((dk, dv), complex); O_rec = []
for t in range(T):
    S = g * S + np.outer(Kr[t].conj(), V[t]); O_rec.append(Qr[t] @ S)           # RetNet eq. (6)
O_rec = np.array(O_rec)
B = 16; S = np.zeros((dk, dv), complex); O_ch = []
for c0 in range(0, T, B):
    q_, k_, v_ = Qr[c0:c0+B], Kr[c0:c0+B], V[c0:c0+B]; j = np.arange(B)
    Dl = np.where(j[:, None] >= j[None, :], g ** (j[:, None] - j[None, :]).clip(0), 0.0)
    inner = ((q_ @ k_.conj().T) * Dl) @ v_
    cross = (q_ @ S) * (g ** (j + 1))[:, None]
    O_ch.append(inner + cross)
    S = g ** B * S + (k_.conj() * (g ** (B - j - 1))[:, None]).T @ v_           # RetNet eq. (7)
O_ch = np.concatenate(O_ch)
P("parallel vs recurrent:", maxerr(O_par, O_rec), " parallel vs chunkwise:", maxerr(O_par, O_ch))
P("per-channel view: weight on (n,m) = sum_d q_nd conj(k_md) (g e^{i th_d})^(n-m)  -> one lam_d = g e^{i th_d} per channel")

P("\n== C4 ALiBi == softmax with a multiplicative decay gamma^(n-m), gamma = e^{-slope} ==")
T, slope = 12, 0.3
s = rng.standard_normal((T, T)); n = np.arange(T)
mask = n[:, None] >= n[None, :]
def softmax_masked(z): z = np.where(mask, z, -np.inf); z = z - z.max(1, keepdims=True); e = np.exp(z); return e / e.sum(1, keepdims=True)
A1 = softmax_masked(s - slope * (n[:, None] - n[None, :]))
W = np.where(mask, np.exp(s) * np.exp(-slope) ** (n[:, None] - n[None, :]).clip(0), 0); A2 = W / W.sum(1, keepdims=True)
P("ALiBi bias vs normalised exp(s)*gamma^(n-m):", maxerr(A1, A2))
zeta = 0.98   # xPos: q scaled by zeta^n, k by zeta^-m, plus RoPE rotation -> score ~ zeta^(n-m) * rotation(n-m)
xq = lambda v, p: rope_real(v, p) * zeta ** p; xk = lambda v, p: rope_real(v, p) * zeta ** (-p)
P("xPos score(17,10) - score(107,100):", abs(xq(q, 17) @ xk(k, 10) - xq(q, 107) @ xk(k, 100)))

P("\n== C5 small-angle LLG is the complex oscillator: u = m_x + i m_y obeys du/dt = (i w - a w m_z) u ==")
def llg_rhs(m, w, a):     # Landau-Lifshitz form, field along z
    z = np.array([0, 0, 1.0]); return -w * np.cross(m, z) - a * w * np.cross(m, np.cross(m, z))
w, a, dt, steps = 1.0, 0.05, 1e-3, 20000
for th0 in (0.01, 0.3):
    m = np.array([np.sin(th0), 0, np.cos(th0)]); u0 = m[0] + 1j * m[1]
    for _ in range(steps):    # RK4
        k1 = llg_rhs(m, w, a); k2 = llg_rhs(m + dt/2*k1, w, a); k3 = llg_rhs(m + dt/2*k2, w, a); k4 = llg_rhs(m + dt*k3, w, a)
        m = m + dt/6*(k1 + 2*k2 + 2*k3 + k4)
    t = steps * dt; u = m[0] + 1j * m[1]; u_lin = u0 * np.exp((1j * w - a * w) * t)
    P(f"theta0={th0}: |m|-1={abs(np.linalg.norm(m)-1):.1e}  |u - u0 e^((i-a)wt)|/|u0| = {abs(u-u_lin)/abs(u0):.2e}")
P("=> per unit time lam = gamma e^{i omega} with omega = w, gamma = e^{-a w}  (exact to O(theta^2))")
# discrete MarsMV4-style step: Cayley precession then damping toward the field direction
def cayley_rot(m, Bv, h):
    Bx = np.array([[0, -Bv[2], Bv[1]], [Bv[2], 0, -Bv[0]], [-Bv[1], Bv[0], 0]])
    I = np.eye(3); return np.linalg.solve(I - h/2*Bx, (I + h/2*Bx) @ m)
m = rng.standard_normal(3); m /= np.linalg.norm(m)
for _ in range(10000): m = cayley_rot(m, np.array([0.3, -0.2, 0.9]), 0.7)
P("Cayley precession, 10k steps: |m|-1 =", abs(np.linalg.norm(m) - 1))

P("\n== C6 nGPT step h <- Norm(h + alpha (h_A - h)) is a retraction on the sphere ==")
dd = 64; hh = rng.standard_normal(dd); hh /= np.linalg.norm(hh); hA = rng.standard_normal(dd); hA /= np.linalg.norm(hA)
ang = np.arccos(hh @ hA)
for al in (0.01, 0.1, 0.5):
    hn = hh + al * (hA - hh); hn /= np.linalg.norm(hn)
    P(f"alpha={al}: |h|={np.linalg.norm(hn):.15f}  moved {np.arccos(np.clip(hh@hn,-1,1))/ang:.4f} of the geodesic (slerp would move {al})")

P("\n== C7 Kuramoto / AKOrN: rotate (omega) + coupling projected to the tangent space ==")
Nn = 64; Om = 0.2 * rng.standard_normal(Nn)
X = rng.standard_normal((Nn, 2)); X /= np.linalg.norm(X, axis=1, keepdims=True)
def akorn_step(X, J, h=0.05):
    rot = np.stack([-X[:, 1], X[:, 0]], 1) * Om[:, None]          # Omega x  (pure precession, the omega part)
    F = J * X.mean(0, keepdims=True).repeat(Nn, 0)                 # mean-field coupling
    tang = F - (F * X).sum(1, keepdims=True) * X                   # P_x F  (tangent projection)
    Xn = X + h * (rot + tang); return Xn / np.linalg.norm(Xn, axis=1, keepdims=True)
for J in (0.0, 2.0):
    Y = X.copy()
    for _ in range(2000): Y = akorn_step(Y, J)
    P(f"coupling J={J}: order parameter r = |mean unit vector| = {np.linalg.norm(Y.mean(0)):.3f}")
i0 = lambda z: float(torch.special.i0(torch.tensor(z, dtype=torch.float64))); i1 = lambda z: float(torch.special.i1(torch.tensor(z, dtype=torch.float64)))
for Kc in (1.5, 2.0, 3.0, 5.0):
    r = 0.9
    for _ in range(5000): r = i1(Kc * r) / i0(Kc * r)
    P(f"noisy-Kuramoto self-consistency r = I1(Kr)/I0(Kr): K={Kc} -> r*={r:.4f}  (onset at K=2)")

P("\n== C8 Householder / delta-rule eigenvalues and parity ==")
kv = rng.standard_normal(6); kv /= np.linalg.norm(kv)
for beta in (0.5, 1.0, 2.0):
    ev = np.linalg.eigvalsh(np.eye(6) - beta * np.outer(kv, kv)); P(f"beta={beta}: eig(I - beta k k^T) min={ev.min():+.3f} max={ev.max():+.3f} det={np.prod(ev):+.3f}")
bits = rng.integers(0, 2, 10000)
hs = 1.0
for bt in bits: hs = (1 - 2 * bt) * hs                     # lam_t = e^{i pi x_t}: omega = pi, gamma = 1
P("parity via lam_t = e^{i pi x_t} over 10,000 bits: correct =", (hs < 0) == (bits.sum() % 2 == 1))
P("with lam_t in [0,1] the sign of h can never flip, so a sign readout cannot encode parity (Grazzi et al. 2024)")

P("\n== C9 associative recall: linear (outer-product) state vs delta rule vs softmax ==")
dk = 64
for Np in (16, 64, 256):
    Kx = rng.standard_normal((Np, dk)); Kx /= np.linalg.norm(Kx, axis=1, keepdims=True); Vx = rng.standard_normal((Np, dk))
    S_lin = Vx.T @ Kx                                            # S = sum v k^T
    S_del = np.zeros((dk, dk))
    for i in range(Np): S_del = S_del + np.outer(Vx[i] - S_del @ Kx[i], Kx[i])   # beta = 1
    def cos(Y): return float(np.mean(np.sum(Y * Vx, 1) / np.linalg.norm(Y, axis=1) / np.linalg.norm(Vx, axis=1)))
    att = np.exp(50 * (Kx @ Kx.T)); att /= att.sum(1, keepdims=True)
    P(f"N={Np:3d} pairs, d={dk}: cos(recall, target)  linear={cos(Kx @ S_lin.T):.3f}  delta={cos(Kx @ S_del.T):.3f}  softmax(beta=50)={cos(att @ Vx):.3f}")

P("\n== C10 whyarethis/'Clue_004' double-sided update keeps ||A||_op <= 1, and its many-to-one failure ==")
Dm = 16; A = np.zeros((Dm, Dm)); worst = 0
for _ in range(2000):
    kk = rng.standard_normal(Dm); kk /= np.linalg.norm(kk); vv = rng.standard_normal(Dm); vv /= np.linalg.norm(vv); st = rng.uniform()
    A = (1 - st) * A + st * (np.outer(vv, kk) + (np.eye(Dm) - np.outer(vv, vv)) @ A @ (np.eye(Dm) - np.outer(kk, kk)))
    worst = max(worst, np.linalg.norm(A, 2))
P("max ||A||_op over 2000 random writes:", worst)
k1, k2 = np.eye(Dm)[0], np.eye(Dm)[1]; vv = rng.standard_normal(Dm); vv /= np.linalg.norm(vv)
step = lambda A, k, v: np.outer(v, k) + (np.eye(Dm) - np.outer(v, v)) @ A @ (np.eye(Dm) - np.outer(k, k))
A = step(np.zeros((Dm, Dm)), k1, vv); P("after write k1->v (s=1): |A k1 - v| =", np.linalg.norm(A @ k1 - vv))
A = step(A, k2, vv);                P("after write k2->v (same v): |A k1 - v| =", np.linalg.norm(A @ k1 - vv), "(k1's memory erased: many-to-one failure)")
Sd = np.zeros((Dm, Dm))
for kk in (k1, k2): Sd = Sd + np.outer(vv - Sd @ kk, kk)
P("plain delta rule, same two writes: |S k1 - v| =", np.linalg.norm(Sd @ k1 - vv), " |S k2 - v| =", np.linalg.norm(Sd @ k2 - vv))

P("\n== C11 WalkureAlice's 'phase circle' is Z4 = {1, i, -1, -i}: d/dx e^{ikx} = i k e^{ikx} ==")
names = {0: "+sin", 1: "+cos", 2: "-sin", 3: "-cos"}; idx = {v: k for k, v in names.items()}
def f(p, kx, x): return [np.sin, np.cos, lambda y: -np.sin(y), lambda y: -np.cos(y)][p](kx * x)
xs = np.linspace(-1, 1, 7); hstep = 1e-4
ok = all(abs((f(p, 3, xs + hstep) - f(p, 3, xs - hstep)) / (2 * hstep) / 3 - f((p + 1) % 4, 3, xs)).max() < 1e-6 for p in range(4))
P("derivative advances phase index by +1 (amplitude x k) for all 4 phases:", ok)
def D(n, p): return names[(p + n) % 4]
def I(p): return names[(p - 1) % 4]
def Tay(n, p): return {0: "0", 1: "+", 2: "0", 3: "-"}[(p + n) % 4]
def O(n, p): q = (p + n) % 4; return "-" if q == p else ("+" if q == (p + 2) % 4 else "n/a")
cases = [  # (query, answer printed in the R8 screenshot, function to check it)
 ("D(2,-sin)", "+sin", D(2, idx["-sin"])), ("D(3,+cos)", "+sin", D(3, idx["+cos"])), ("D(4,-sin)", "-sin", D(4, idx["-sin"])),
 ("I(-cos)", "-sin", I(idx["-cos"])), ("I(+sin)", "-cos", I(idx["+sin"])),
 ("T(2,+sin)", "0", Tay(2, idx["+sin"])), ("T(3,-cos)", "0", Tay(3, idx["-cos"])), ("T(4,+cos)", "+", Tay(4, idx["+cos"])),
 ("O(2,+sin)", "+", O(2, idx["+sin"])), ("O(4,-cos)", "-", O(4, idx["-cos"])), ("O(6,-cos)", "+", O(6, idx["-cos"]))]
for qn, ans, truth in cases: P(f"  {qn:10s} model={ans:5s} truth={truth:5s} {'OK' if ans == truth else 'WRONG'}")
P("integral = 3 forward steps:", all(I(p) == D(3, p) for p in range(4)), " (the '-1 == +3 mod 4' 'discovery')")

P("\n== C12 Neoxah's identity tr(P0 P1 ... Pt) = <q0|q1>...<qt|q0> (Bargmann invariant) ==")
qs = rng.standard_normal((5, 6)) + 1j * rng.standard_normal((5, 6)); qs /= np.linalg.norm(qs, axis=1, keepdims=True)
Pm = np.eye(6, dtype=complex)
for qv in qs: Pm = Pm @ np.outer(qv, qv.conj())
rhs = np.prod([np.vdot(qs[i], qs[(i + 1) % 5]) for i in range(5)])
P("|lhs - rhs| =", abs(np.trace(Pm) - rhs), "  geometric phase arg =", float(np.angle(rhs)))

P("\n== C13 designerofevery table: PPL vs bpb imply bytes/token ==")
for name, ppl, bpb in (("Pairwise val 1x", 9.34, 0.823), ("Pairwise val 4x", 8.56, 0.790), ("HH-WY val 1x", 9.18, 0.816), ("HH-WY val 4x", 8.39, 0.783)):
    P(f"  {name}: log2(PPL)/bpb = {math.log2(ppl)/bpb:.3f} bytes per token")
P("  tokens = 20,000 steps x 32 x 128 =", 20000 * 32 * 128)
