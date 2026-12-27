# Sanity checks for the illustrative snippets in tinylab_llm_mechanisms.md (CPU, float64).
import torch, math
torch.manual_seed(0); torch.set_default_dtype(torch.float64)
R = {}

# ---- S2 state: split d_model into H unit 3-vectors ----
def to_s2(x, H):                      # x: [..., 3H]
    s = x.view(*x.shape[:-1], H, 3)
    return s / (s.norm(dim=-1, keepdim=True) + 1e-8)

# ---- Cayley rotation + Mobius damping (port of S2Llg64 in marsv4_cpu_ref.h) ----
def cayley_rot(v, s):                 # rotate s by Cayley(v); exact rotation, no sin/cos
    d = 1.0 / (1.0 + (v*v).sum(-1, keepdim=True))
    a = torch.cross(v, s, dim=-1); b = torch.cross(v, a, dim=-1)
    return s + 2*d*(a + b)
def llg_step(s, B, c_om, gam, umax=1.25):
    B2 = (B*B).sum(-1, keepdim=True)
    alpha = c_om / torch.sqrt(1 + c_om**2 * B2 / umax**2)
    sr = cayley_rot(alpha*B, s)                       # precession about B
    sig = 0.5*gam / torch.sqrt(1 + B2); p = sig*B      # damping strength
    p2 = (p*p).sum(-1, keepdim=True); p0 = 1 + 0.25*p2
    ps = (p*sr).sum(-1, keepdim=True)
    return ((p0**2 - p2)*sr + 2*(ps + p0)*p) / ((p0**2 + p2) + 2*p0*ps)

s = to_s2(torch.randn(4, 64, 24*3), 24); B = torch.randn_like(s)
out = s
for _ in range(128): out = llg_step(out, B, torch.tensor(0.7), torch.tensor(0.5))
R['llg_norm_err_128'] = (out.norm(dim=-1) - 1).abs().max().item()
# damping moves s toward B; gam=0 is pure rotation (cos to B unchanged)
cos = lambda a,b: (a*b).sum(-1) / (a.norm(dim=-1)*b.norm(dim=-1))
R['cos_toB_before'] = cos(s,B).mean().item()
R['cos_toB_after_1step_gam0.5'] = cos(llg_step(s,B,torch.tensor(0.7),torch.tensor(0.5)),B).mean().item()
R['cos_toB_change_gam0'] = (cos(llg_step(s,B,torch.tensor(0.7),torch.tensor(0.0)),B)-cos(s,B)).abs().max().item()
# Newton renormalisation used after Q1.15 rounding: s *= 0.5*(3-|s|^2)
q = torch.round(s*32767)/32767; q2 = q*0.5*(3-(q*q).sum(-1,keepdim=True))
R['q115_norm_err_after_newton'] = (q2.norm(dim=-1)-1).abs().max().item()

# ---- sqrt(3) bound: max|x|/RMS(x) for unit 3-vectors ----
R['max_over_rms_3vec'] = (s.abs().amax(-1) / s.pow(2).mean(-1).sqrt()).max().item()
R['sqrt3'] = math.sqrt(3)
# per-tensor symmetric INT8 round-trip error for a concatenated S2 state vs a heavy-tailed vector
def int8_rt(x):
    sc = x.abs().max()/127; return (torch.round(x/sc).clamp(-127,127)*sc)
flat = s.reshape(-1, 72)
heavy = torch.randn(256, 72); heavy[:, 0] *= 40            # one outlier channel
rel = lambda a: ((int8_rt(a)-a).norm()/a.norm()).item()
R['int8_relerr_s2'] = rel(flat); R['int8_relerr_outlier'] = rel(heavy)

# ---- bra-ket / linear attention associativity ----
T, dk, dv = 50, 16, 16
q = torch.randn(T, dk); k = torch.randn(T, dk); v = torch.randn(T, dv)
lhs = torch.stack([(v[:t+1] * (k[:t+1] @ q[t])[:, None]).sum(0) for t in range(T)])
S = torch.zeros(dv, dk); rhs = []
for t in range(T): S = S + torch.outer(v[t], k[t]); rhs.append(S @ q[t])
R['linear_attn_assoc_err'] = (lhs - torch.stack(rhs)).abs().max().item()

# ---- delta rule (fast weights) and chunked WY form ----
kn = k / k.norm(dim=-1, keepdim=True); beta = torch.sigmoid(torch.randn(T))
S = torch.zeros(dv, dk); o_rec = []
for t in range(T):
    S = S - beta[t]*torch.outer(S @ kn[t] - v[t], kn[t])   # S(I - b k k^T) + b v k^T
    o_rec.append(S @ q[t])
o_rec = torch.stack(o_rec)
def delta_chunk(q, k, v, beta, C=10):
    S = torch.zeros(v.shape[1], k.shape[1]); outs = []
    for c0 in range(0, q.shape[0], C):
        K, V, Q, b = k[c0:c0+C], v[c0:c0+C], q[c0:c0+C], beta[c0:c0+C]
        A = torch.tril(b[:, None]*(K @ K.T), -1)           # strictly lower
        Tm = torch.linalg.inv(torch.eye(len(b)) + A)       # (I + A)^-1, the WY "T" matrix
        W = Tm @ (b[:, None]*K)                            # WY: prod(I - b k k^T) = I - W^T K
        U = Tm @ (b[:, None]*V)
        Unew = U - W @ S.T                                 # pseudo-values corrected by old state
        attn = torch.tril(Q @ K.T)
        outs.append(Q @ S.T + attn @ Unew)
        S = S + Unew.T @ K
    return torch.cat(outs)
R['delta_WY_chunk_vs_recurrent_err'] = (delta_chunk(q, kn, v, beta) - o_rec).abs().max().item()
# retrieval property: after writing (k,v) with beta=1, S k = v exactly
S = torch.randn(dv, dk); S = S - torch.outer(S@kn[0]-v[0], kn[0])
R['delta_exact_recall_err'] = (S@kn[0]-v[0]).abs().max().item()

# ---- SVD stripping: keep energy fraction, count params ----
W = torch.randn(256, 16) @ torch.randn(16, 256) + 0.05*torch.randn(256, 256)
U_, Sg, Vh = torch.linalg.svd(W)
e = Sg.pow(2).cumsum(0)/Sg.pow(2).sum(); r = int((e < 0.99).sum()) + 1
Wr = (U_[:, :r]*Sg[:r]) @ Vh[:r]
R['svd_rank_99pct'] = r; R['svd_relerr'] = ((W-Wr).norm()/W.norm()).item(); R['svd_param_ratio'] = r*(512)/(256*256)

# ---- fit a learned bias onto a whitened fixed-operator basis (Lowdin) ----
n = 64; idx = torch.arange(n); r_, c_ = idx//8, idx%8
dist = (r_[:, None]-r_[None]).abs() + (c_[:, None]-c_[None]).abs()
A1 = (dist == 1).double(); Lap = torch.diag(A1.sum(1)) - A1
ops = [torch.eye(n), A1, torch.linalg.inv(0.5*torch.eye(n) + Lap), (dist == 2).double()]
ops = [o - o.mean(1, keepdim=True) for o in ops]                 # softmax-invariant row centring
ops = [o / o.pow(2).mean().sqrt() for o in ops]
Gm = torch.tensor([[ (a*b).mean().item() for b in ops] for a in ops])
ev, evec = torch.linalg.eigh(Gm); Wh = evec @ torch.diag(ev.rsqrt()) @ evec.T    # Gram^-1/2
basis = [sum(Wh[i, j]*ops[j] for j in range(len(ops))) for i in range(len(ops))]
Gb = torch.tensor([[ (a*b).mean().item() for b in basis] for a in basis])
R['lowdin_orthonormal_err'] = (Gb - torch.eye(len(ops))).abs().max().item()
true = 0.8*basis[1] - 0.3*basis[2]; learned = true + 0.05*torch.randn(n, n)
coef = torch.tensor([(learned*b).mean().item() for b in basis])
R['fixed_op_coefs'] = [round(x, 3) for x in coef.tolist()]

# ---- MP-2S step (dense eigh version for clarity) ----
def inv_root4(C):
    ev, V = torch.linalg.eigh(C); return V @ torch.diag(ev.clamp_min(1e-12)**-0.25) @ V.T
def ns5(X, steps=5):
    a, b, c = 3.4445, -4.7750, 2.0315
    X = X / (X.norm() + 1e-7); tr = X.shape[0] > X.shape[1]
    if tr: X = X.T
    for _ in range(steps):
        A = X @ X.T; X = a*X + (b*A + c*A@A) @ X
    return X.T if tr else X
class MP2S:
    def __init__(s, shape, mu=0.95, beta_cov=0.95, rms_mult=0.2, lam_min=0.02):
        m, n = shape; s.M = torch.zeros(shape); s.L = torch.eye(m); s.Rc = torch.eye(n)
        s.mu, s.bc, s.rms, s.lmin, s.t = mu, beta_cov, rms_mult, lam_min, 0
    def step(s, W, G, lr, wd=0.0):
        s.t += 1; m, n = G.shape
        s.M = s.mu*s.M + (1-s.mu)*G; Mn = s.mu*s.M + (1-s.mu)*G          # Nesterov
        g2 = G.pow(2).sum(); bc = 0.0 if s.t == 1 else s.bc
        s.L = bc*s.L + (1-bc)*(G@G.T)*(m/g2); s.Rc = bc*s.Rc + (1-bc)*(G.T@G)*(n/g2)
        neff = min(s.t, 1/(1-s.bc))*max(m, n)
        def P(C, d):
            lam = min(max(math.sqrt(d/neff), s.lmin), 0.5)
            Ch = (1-lam)*0.5*(C+C.T)*(d/torch.trace(C)) + lam*torch.eye(d)
            return inv_root4(Ch)
        PL, PR = P(s.L, m), P(s.Rc, n)
        U = ns5(PL.T @ Mn @ PR)                                            # whiten + polar
        Ump = PL @ U @ PR.T                                                # unwhiten
        scale = lr*s.rms*math.sqrt(max(m, n))*U.norm()/Ump.norm()          # RMS graft
        return W*(1-lr*wd) - scale*Ump
# toy least squares: compare MP2S vs plain SGD-ish gradient steps on an ill-conditioned problem
X = torch.randn(512, 32) @ torch.diag(torch.logspace(0, 2, 32)); Wt = torch.randn(32, 16); Y = X@Wt
def loss(W): return ((X@W-Y)**2).mean()
W = torch.zeros(32, 16); opt = MP2S(W.shape)
for it in range(200):
    G = 2*X.T@(X@W-Y)/X.shape[0]; G = G/ (G.norm()+1e-12)
    W = opt.step(W, G, lr=0.05*(1 - it/200))
R['mp2s_toy_final_rel_loss'] = (loss(W)/loss(torch.zeros(32,16))).item()

# ---- WSD with 1-sqrt cooldown ----
def wsd(t, T, lr_max=3e-3, lr_min=1.5e-5, warm=0.05, quench=0.80):
    if t < warm*T: return lr_max*t/(warm*T)
    if t < quench*T: return lr_max
    qf = (t-quench*T)/((1-quench)*T); return lr_min + (lr_max-lr_min)*(1-math.sqrt(qf))
R['wsd_samples'] = [round(wsd(t, 1000), 6) for t in (0, 25, 50, 500, 800, 900, 999)]

# ---- distillation target: softmax over teacher scores with temperature ----
scores = torch.tensor([12., 10., 4., -128, -128]); legal = scores > -128
Tt = 1.3; logits_t = torch.where(legal, (scores - scores[legal].max())/Tt, torch.tensor(-1e9))
R['policy_target'] = [round(x, 4) for x in torch.softmax(logits_t, 0).tolist()]

for k_, v_ in R.items(): print(f"{k_}: {v_}")
