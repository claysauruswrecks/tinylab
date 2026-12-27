"""s12_checks.py - cheap numeric checks for section 12 (illustrative, not drop-in).
Run: python3 s12_checks.py > s12_checks_output.txt   (needs gcc; uses pg2600.txt and s12_cm.c)
"""
import numpy as np, subprocess, os, collections, math
rng = np.random.default_rng(0); HERE = os.path.dirname(os.path.abspath(__file__))
def hdr(s): print("\n== " + s, flush=True)

hdr("S1 growing hash memory (copy-on-miss doubling) vs fixed tables, plus APM and easy-byte stats (s12_cm.c)")
subprocess.run(["gcc", "-O2", "-o", "/tmp/s12", os.path.join(HERE, "s12_cm.c"), "-lm"], check=True)
T = os.path.join(HERE, "pg2600.txt")
for args in [("33554432","0","0","0"), ("33554432","1","393216","0"), ("33554432","1","1572864","0"), ("4194304","0","0","0"), ("1572864","0","0","0"), ("1572864","0","0","1"), ("33554432","0","0","1")]:
    print(subprocess.run(["/tmp/s12", T, "3400000", args[0], args[1], args[2], args[3], "0.1"], capture_output=True, text=True).stdout.strip(), flush=True)

hdr("S2 integer phase algebra (Z_256) vs float32 complex rotation over 1,000,000 steps")
steps = 1_000_000; dphi = 37                      # rotation by 37/256 of a turn per step
ph = (dphi * steps) % 256                         # exact integer phase after all steps
z = np.complex64(1.0); r = np.complex64(np.exp(2j * np.pi * dphi / 256))
for _ in range(steps): z = z * r
exact = np.exp(2j * np.pi * ph / 256)
print(f"Z_256 phase: exact, |state| = 1 by construction | float32 complex: |state| = {abs(z):.6f}, angle error = {abs(np.angle(z / exact)):.4f} rad")

hdr("S3 rotational fast weights: learn an unknown rotation online with Cayley-Hebbian steps")
n = 16; Rt = np.linalg.qr(rng.normal(size=(n, n)))[0]
if np.linalg.det(Rt) < 0: Rt[:, 0] *= -1
R = np.eye(n); I = np.eye(n); eta = 0.2
for t in range(3000):
    k = rng.normal(size=n); k /= np.linalg.norm(k); v = Rt @ k + 0.05 * rng.normal(size=n)
    y = R @ k; A = 0.5 * (np.outer(v, y) - np.outer(y, v))          # skew-symmetric Hebbian term
    R = np.linalg.solve(I - eta * A / 2, I + eta * A / 2) @ R        # Cayley step: R stays exactly orthogonal
    if t in (0, 100, 1000, 2999):
        print(f"step {t:>4}: ||R - R_true||_F = {np.linalg.norm(R - Rt):.4f}, ||R^T R - I|| = {np.linalg.norm(R.T @ R - I):.1e}")
S = np.zeros((n, n))                               # delta-rule baseline with the same data stream
for t in range(3000):
    k = rng.normal(size=n); k /= np.linalg.norm(k); v = Rt @ k + 0.05 * rng.normal(size=n); S += 0.2 * np.outer(v - S @ k, k)
print(f"delta rule after 3000 steps: ||S - R_true||_F = {np.linalg.norm(S - Rt):.4f}, ||S^T S - I|| = {np.linalg.norm(S.T @ S - I):.2e}")

hdr("S4 'sleep' consolidation: how many order-3 contexts add < 0.05 bit over their order-2 backoff?")
data = open(T, "rb").read()[:1_000_000]
c3 = collections.defaultdict(collections.Counter); c2 = collections.defaultdict(collections.Counter)
for i in range(3, len(data)):
    c3[data[i-3:i]][data[i]] += 1; c2[data[i-2:i]][data[i]] += 1
red_ctx = red_occ = tot_occ = 0; tot_ctx = 0
for ctx, cnt in c3.items():
    n3 = sum(cnt.values())
    if n3 < 8: continue
    tot_ctx += 1; tot_occ += n3
    b = c2[ctx[1:]]; n2 = sum(b.values())
    kl = sum((m / n3) * math.log2((m / n3) / ((b[s] + 0.5) / (n2 + 128))) for s, m in cnt.items())
    if kl < 0.05: red_ctx += 1; red_occ += n3
print(f"order-3 contexts seen >= 8 times: {tot_ctx}; redundant (KL to order-2 < 0.05 bit): {red_ctx} ({100*red_ctx/tot_ctx:.1f}%), covering {100*red_occ/tot_occ:.1f}% of their occurrences")

hdr("S5 Kerr / self-phase-modulation oscillator: amplitude becomes phase (a bounded nonlinearity)")
def run(x, kappa, om=0.3, gam=0.95):
    h = 0j; out = []
    for xt in x: h = gam * np.exp(1j * (om + kappa * abs(h)**2)) * h + xt; out.append(h)
    return np.array(out)
x = rng.normal(size=200)
for kappa in [0.0, 0.05, 0.2]:
    a, b = run(x, kappa), run(2 * x, kappa)
    cos = abs(np.vdot(a, b)) / np.linalg.norm(a) / np.linalg.norm(b)
    print(f"kappa={kappa:<4}: response to x vs 2x, cosine {cos:.3f}; max |h| {abs(b).max():.2f} (bound sum|x|/(1-gamma) = {2*abs(x).max()/(1-0.95):.1f})")

hdr("S6 breather: two near-equal frequencies give a slow beat (long timescale without gamma -> 1)")
om1, d = 1.0, 0.02; t = np.arange(4000)
env = np.abs(np.exp(1j * om1 * t) + np.exp(1j * (om1 + d) * t))
mins = t[1:-1][(env[1:-1] < env[:-2]) & (env[1:-1] < env[2:]) & (env[1:-1] < 0.2)]
print(f"predicted beat period 2*pi/delta = {2*np.pi/d:.1f} steps; measured gap between envelope minima = {np.diff(mins).mean():.1f} steps")
