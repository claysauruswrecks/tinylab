"""Checks and illustrations for the 'Relativistic Soliton Mechanics' section.
Illustrative only (not drop-in modules). numpy, float64, CPU.
Paper: Korobochka, Zenodo 10.5281/zenodo.18109461 (sources/zenodo_18109461_draft.pdf)."""
import numpy as np
np.random.seed(0)
P = lambda *a: print(*a)

P("== S1. Spinor -> S^2 via the Hopf map (paper p.30: phase S^1, polarization S^2, S^3/SU(2), spinors)")
z = np.random.randn(5, 2) + 1j*np.random.randn(5, 2)
z /= np.linalg.norm(z, axis=1, keepdims=True)              # point on S^3 (a normalized 2-spinor)
def hopf(z):
    z1, z2 = z[:, 0], z[:, 1]
    return np.stack([2*np.real(np.conj(z1)*z2), 2*np.imag(np.conj(z1)*z2), abs(z1)**2-abs(z2)**2], 1)
n = hopf(z)
P(" |n| =", np.round(np.linalg.norm(n, axis=1), 12))
P(" global phase e^{i a} changes n by", np.abs(hopf(z*np.exp(1j*0.7)) - n).max(), "(the U(1) fibre = the paper's phase theta)")

P("== S2. Cayley step = Crank-Nicolson: norm-preserving for any step size")
N, dt, chi, m = 64, 0.5, 1.0, 1.0
L = -2*np.eye(N) + np.eye(N, k=1) + np.eye(N, k=-1); L[0, -1] = L[-1, 0] = 1   # ring Laplacian
H = -(chi**2/(2*m))*L                                           # free Schrodinger Hamiltonian, eq.(62)
I = np.eye(N)
U_cay = np.linalg.solve(I + 0.5j*dt*H/chi, I - 0.5j*dt*H/chi)
U_eul = I - 1j*dt*H/chi
x = np.exp(-((np.arange(N)-20.0)**2)/20)*np.exp(1j*0.8*np.arange(N)); x /= np.linalg.norm(x)
a, b = x.copy(), x.copy()
for _ in range(200): a = U_cay @ a; b = U_eul @ b
P(" after 200 weight-tied loops: |psi| Cayley =", round(np.linalg.norm(a), 12), "  explicit Euler =", f"{np.linalg.norm(b):.3e}")
# same map on a 3-vector (MarsMV4 precession part): s' = (I - h/2[B]x)^-1 (I + h/2[B]x) s
def cross_mat(B): return np.array([[0, -B[2], B[1]], [B[2], 0, -B[0]], [-B[1], B[0], 0]])
B = np.array([0.3, -1.2, 0.5]); s = np.array([1.0, 0, 0]); h = 0.9
R = np.linalg.solve(np.eye(3) - 0.5*h*cross_mat(B), np.eye(3) + 0.5*h*cross_mat(B))
P(" 3-vector Cayley: |s'| =", round(np.linalg.norm(R@s), 12), " R orthogonal:", np.allclose(R.T@R, np.eye(3)))

P("== S3. Looping as time-stepping: the per-loop phase of a plane wave")
k = 0.8; w_exact = chi*(2-2*np.cos(k))/(2*m)       # discrete-lattice dispersion (-> chi k^2/2m, eq.(54), for small k)
w_cay = (2/dt)*np.arctan(0.5*dt*w_exact)            # phase per loop of the Cayley propagator
P(f" k={k}: exact omega={w_exact:.6f}, Cayley omega={w_cay:.6f}, continuum chi k^2/2m={chi*k*k/(2*m):.6f}")

P("== S4. Fundamental vs breather (paper p.17): two frequencies beat at |w1-w0|; one frequency does not")
t = np.linspace(0, 20, 2001); w0, w1 = 5.0, 5.6
single = np.abs(np.exp(-1j*w0*t))**2
breather = np.abs((np.exp(-1j*w0*t)+0.3*np.exp(-1j*w1*t))/np.sqrt(1.09))**2
P(f" single-frequency |psi|^2 range: {np.ptp(single):.2e};  breather |psi|^2 range: {np.ptp(breather):.3f} (beat period {2*np.pi/abs(w1-w0):.2f})")

P("== S5. 'Field decomposition' as a spectral split of a weight (ML reading of eqs.(75)-(76), my inference)")
n_ = 128
c = np.exp(-np.arange(n_)/6.0); c[n_//2:] = c[1:n_//2+1][::-1]    # a translation-invariant (circulant) kernel
C = np.array([np.roll(c, i) for i in range(n_)])
W = C + 0.05*np.random.randn(n_, n_)                               # 'trained' = analytic part + residual
idx = (np.arange(n_)[None, :] - np.arange(n_)[:, None]) % n_
c_hat = np.array([W[idx == d].mean() for d in range(n_)])           # project onto circulants (n params)
W_an = c_hat[idx]
F = np.fft.fft(np.eye(n_))/np.sqrt(n_)
off = F @ W_an @ F.conj().T; off_energy = np.linalg.norm(off - np.diag(np.diag(off)))/np.linalg.norm(off)
P(f" energy kept by circulant part: {1-np.linalg.norm(W-W_an)**2/np.linalg.norm(W)**2:.3f}; params {n_} vs {n_*n_};"
  f" Fourier diagonalises it (off-diag fraction {off_energy:.1e})")

P("== S6. Paper's Compton table (p.85, eq.236) and CODATA f0 = m c^2 / h")
rows = [(160.07, 69.28, 90), (160.07, 55.73, 120), (632.06, 55.13, 180)]
f0s = [(1-np.cos(np.radians(th)))/(1/fp - 1/f) for f, fp, th in rows]
me, c0, hbar = 9.1093837139e-31, 299792458.0, 1.054571817e-34
P(" per-row f0 (EHz):", np.round(f0s, 1), " mean", round(np.mean(f0s), 1), "+/-", round(np.std(f0s, ddof=1), 1),
  "  CODATA:", round(me*c0**2/(2*np.pi*hbar)/1e18, 3))

P("== S7. Eq.(198) with chi=hbar, g1=2e/hbar reproduces R_inf")
e, eps0 = 1.602176634e-19, 8.8541878188e-12
g1 = 2*e/hbar
R = me*e**2*g1**2/(256*np.pi**3*eps0**2*c0*hbar)
P(f" R from eq.(198) = {R:.6f} 1/m  (CODATA R_inf = 10973731.568157 1/m)")

P("== S8. London depth: eq.(184) with kappa*g1^2 = 2q^2/m (eq.188) equals the textbook m/(mu0 n q^2)")
mu0, ns = 1.25663706127e-6, 1e28
kg1sq = 2*e**2/me
lamA = 1/np.sqrt(0.5*mu0*kg1sq*ns); lamB = np.sqrt(me/(mu0*ns*e**2))
P(f" lambda_L = {lamA*1e9:.3f} nm vs {lamB*1e9:.3f} nm")
