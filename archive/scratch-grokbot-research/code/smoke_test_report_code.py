import numpy as np
REC = np.dtype([('my','<u8'),('opp','<u8'),('ms','i1',64),('best','i1'),
                ('bsq','u1'),('emp','u1'),('tag','u1'),('pad','u1',4)])
assert REC.itemsize == 88                        # matches static_assert in marsv4_train.cu
def load_egd4(path):
    hdr = np.fromfile(path, '<u4', 4)
    assert hdr[0] == 0x34444745 and hdr[3] == 88  # "EGD4"
    return np.fromfile(path, REC, count=int(hdr[2]), offset=16)
data = load_egd4('data/eg_master_v4_clean_v4.egd4')
train, val4k = data[:-4000], data[-4000:]        # README: last 4,000 = Val-4K
# square index sq = bit position; row = sq >> 3, col = sq & 7

U = np.uint64
NOT_C0, NOT_C7 = U(~0x0101010101010101 & (2**64-1)), U(~0x8080808080808080 & (2**64-1))
def sh(b, d):
    if d == 1:  return (b << U(1)) & NOT_C0
    if d == -1: return (b >> U(1)) & NOT_C7
    if d == 8:  return b << U(8)
    if d == -8: return b >> U(8)
    if d == 9:  return (b << U(9)) & NOT_C0
    if d == 7:  return (b << U(7)) & NOT_C7
    if d == -7: return (b >> U(7)) & NOT_C0
    if d == -9: return (b >> U(9)) & NOT_C7
def legal(my, opp):
    empty, moves = ~(my | opp), np.zeros_like(my)
    for d in (1, -1, 8, -8, 9, 7, -7, -9):
        x = sh(my, d) & opp
        for _ in range(5): x |= sh(x, d) & opp
        moves |= sh(x, d) & empty
    return moves
def bits(b):                      # uint64 array [N] -> float array [N,64]
    return ((b[:, None] >> np.arange(64, dtype=np.uint64)) & U(1)).astype(np.float32)
def d4_perm(sym):                 # same convention as d4_map in marsv4_cpu_ref.h
    p = np.empty(64, int)
    for sq in range(64):
        r, c = sq >> 3, sq & 7
        if sym & 4: r, c = c, r
        if sym & 1: r = 7 - r
        if sym & 2: c = 7 - c
        p[sq] = (r << 3) | c
    return p
ORBIT = np.array([min(d4_perm(s)[sq] for s in range(8)) for sq in range(64)])
_, ORBIT = np.unique(ORBIT, return_inverse=True)   # 10 orbits on 8x8

def analytic_ops():
    I = np.eye(64); Ao, Ad, D02, D22, Akn = (np.zeros((64,64)) for _ in range(5))
    for i in range(64):
        for j in range(64):
            dr, dc = abs((i>>3)-(j>>3)), abs((i&7)-(j&7))
            if dr+dc == 1: Ao[i,j] = 1
            elif dr == 1 and dc == 1: Ad[i,j] = 1
            elif (dr, dc) in ((2,0),(0,2)): D02[i,j] = 1
            elif dr == 2 and dc == 2: D22[i,j] = 1
            elif (dr, dc) in ((2,1),(1,2)): Akn[i,j] = 1
    LoN, LdN = np.diag(Ao.sum(1)) - Ao, np.diag(Ad.sum(1)) - Ad
    LoD, LdD = 4*I - Ao, 4*I - Ad
    inv = np.linalg.inv
    Mmix = 0.25*I + LoN - 0.5*LdN; w = 0.0625
    ops = [I, Ao, Ad, D02, D22, Akn,
           inv(0.5*I + LoN + 0.25*LdN), inv(0.5*I + LoD + 0.25*LdD),
           inv(Mmix @ Mmix + w*w*I) @ Mmix,          # Re[(Mmix + i w I)^-1]
           inv(I + 0.25*Ao), inv(I + 0.25*Ad)]
    ops = [o - o.mean(1, keepdims=True) for o in ops]          # row-center (softmax-invariant)
    ops = np.stack([o / np.sqrt((o**2).mean()) for o in ops])  # unit RMS
    F = ops.reshape(11, -1); S = F @ F.T / 4096
    ev, V = np.linalg.eigh(S); Sinv_half = V @ np.diag(ev**-0.5) @ V.T
    return (Sinv_half @ F).reshape(11, 64, 64)                  # Lowdin-orthonormal

import torch, torch.nn as nn, torch.nn.functional as F
def cayley_rot(v, s):                 # rotate unit s by Cayley vector v (both [...,3])
    d = 1.0 / (1.0 + (v*v).sum(-1, keepdim=True))
    a = torch.cross(v.expand_as(s), s, dim=-1); b = torch.cross(v.expand_as(s), a, dim=-1)
    return s + 2*d*(a + b)
def s2_llg(s, B, omega, gamma, umax=1.25):
    c_om = 0.5*F.softplus(omega)[..., None]; gam = 0.8*torch.sigmoid(gamma)[..., None]
    b2 = (B*B).sum(-1, keepdim=True)
    r = c_om / torch.sqrt(1 + c_om**2 * b2 / umax**2) * B
    sr = cayley_rot(r, s)                                   # precession
    p = 0.5*gam / torch.sqrt(1 + b2) * B                    # damping (Mobius)
    p2 = (p*p).sum(-1, keepdim=True); p0 = 1 + 0.25*p2; ps = (p*sr).sum(-1, keepdim=True)
    return ((p0*p0 - p2)*sr + 2*(ps + p0)*p) / ((p0*p0 + p2) + 2*p0*ps)

class SpinorStage(nn.Module):
    def __init__(s, ops, orbit, H=24, R=16, hid=48, mode='llg'):
        super().__init__(); s.H, s.mode = H, mode
        s.register_buffer('ops', torch.tensor(ops, dtype=torch.float32))      # [11,64,64]
        s.register_buffer('orb', torch.tensor(orbit))
        s.abw = nn.Parameter(torch.randn(H, 5)*0.1)      # a, b, w_x, w_y, w_z
        s.ang = nn.Parameter(torch.rand(H, 2))           # theta, phi of axis n
        s.beta = nn.Parameter(torch.zeros(H)); s.vsc = nn.Parameter(torch.ones(H))
        s.rv = nn.Parameter(torch.zeros(H, 3)); s.ue = nn.Parameter(torch.zeros(H, 11))
        s.eorb = nn.Parameter(torch.zeros(H, 10, 10))
        s.om, s.ga = nn.Parameter(torch.zeros(H)), nn.Parameter(torch.zeros(H))
        s.om2, s.ga2 = nn.Parameter(torch.zeros(H)), nn.Parameter(torch.zeros(H))
        s.pin = nn.Linear(6*H, R, bias=False); s.up = nn.Linear(R, hid); s.dn = nn.Linear(hid, R)
        s.out = nn.Linear(R, 3*H)
    def M(s):
        a, b, wx, wy, wz = s.abw.unbind(-1); th, ph = s.ang.unbind(-1)
        n = torch.stack([th.sin()*ph.cos(), th.sin()*ph.sin(), th.cos()], -1)
        W = torch.zeros(s.H, 3, 3, device=n.device)
        W[:,0,1], W[:,0,2], W[:,1,2] = -wz, wy, -wx; W = W - W.transpose(1, 2)
        return a[:,None,None]*torch.eye(3, device=n.device) + b[:,None,None]*n[:,:,None]*n[:,None,:] + W
    def forward(s, S, S0):                               # S, S0: [B,64,H,3]
        Q = torch.einsum('hac,bnhc->bnha', s.M(), S)
        beta = 0.1 + 9.9*torch.sigmoid(s.beta)
        z = beta[None,:,None,None]*torch.einsum('biha,bjha->bhij', Q, S)
        z = z + torch.einsum('hr,rij->hij', s.ue, s.ops)[None] + s.eorb[:, s.orb][:, :, s.orb][None]
        u = torch.einsum('bhij,bjha->biha', z.softmax(-1), S)
        Bf = s.vsc[None,None,:,None]*cayley_rot(s.rv[None,None], u)
        Smid = s2_llg(S, Bf, s.om, s.ga) if s.mode == 'llg' else F.normalize(S + Bf, dim=-1)
        ax = s.pin(torch.cat([Smid.flatten(2), S0.flatten(2)], -1))
        dn = ax + s.dn(F.silu(s.up(ax)))
        Bm = s.out(dn).view_as(S)
        return s2_llg(Smid, Bm, s.om2, s.ga2) if s.mode == 'llg' else F.normalize(Smid + Bm, dim=-1)

class MiniMars(nn.Module):
    def __init__(s, ops, orbit, H=24, nfeat=8, K1=3, K2=6, mode='llg'):
        super().__init__(); s.H, s.K1, s.K2 = H, K1, K2
        s.emb = nn.Linear(nfeat, 3*H); s.orbemb = nn.Parameter(torch.randn(10, 3*H)*0.1)
        s.register_buffer('orb', torch.tensor(orbit))
        s.st0, s.st1 = SpinorStage(ops, orbit, H, mode=mode), SpinorStage(ops, orbit, H, mode=mode)
        s.pol = nn.Linear(3*H, 1); s.leg = nn.Linear(3*H, 1); s.pas = nn.Linear(6*H, 1)
        s.val = nn.Linear(6*H, 2)                       # value, margin
    def forward(s, x, K1=None, K2=None):             # x: [B,64,nfeat]
        e = (s.emb(x) + s.orbemb[s.orb]).view(x.shape[0], 64, s.H, 3)
        S0 = S = F.normalize(e, dim=-1)
        for _ in range(K1 or s.K1): S = s.st0(S, S0)
        for _ in range(K2 or s.K2): S = s.st1(S, S0)
        f = S.flatten(2); g = torch.cat([f.mean(1), f.std(1)], -1)
        logits = torch.cat([s.pol(f).squeeze(-1), s.pas(g)], -1)  # 64 squares + pass
        v, m = torch.tanh(s.val(g)).unbind(-1)
        return logits, s.leg(f).squeeze(-1), v, m

def targets(rec, legal_mask, T):                 # one record -> (pi[65], lm[65], tv, tm)
    ms = rec['ms'].astype(np.float32); ok = (legal_mask > 0) & (ms > -120)
    pi = np.zeros(65, np.float32); lm = np.zeros(65, np.float32); lm[:64] = legal_mask
    if legal_mask.sum() == 0: pi[64] = lm[64] = 1
    elif ok.any():
        e = np.where(ok, np.exp((ms - ms[ok].max()) / T), 0); pi[:64] = e / e.sum()
    return pi, lm, np.tanh(rec['best']/8.5), np.clip(rec['best']/64, -1, 1)

def loss_fn(logits, zleg, v, m, pi, lm, tv, tm):
    kl = (pi * (torch.log(pi.clamp_min(1e-12)) - logits.log_softmax(-1))).sum(-1)
    bce = F.binary_cross_entropy_with_logits(zleg, lm[:, :64], reduction='none').mean(-1)
    return (kl + 0.10*bce + 1.5*(v - tv)**2 + 1.5*(m - tm)**2).mean()
# Features (nfeat=8, a reduced Layer 0): my, opp, empty, legal, flips/10, and [1,u,u^2] of empties
# broadcast to all squares. Apply a random d4_perm to board and targets each step.
# Optimizer: AdamW lr 3e-3, wd 1e-2, batch 1024, 5% warmup, flat to 80%, then 1-sqrt cooldown to 1.5e-5.
# Policy temperature T: cosine from 1.30 to 0.90 over epochs.

import numpy as np, torch
ops = analytic_ops()
F_ = ops.reshape(11,-1); G = F_ @ F_.T / 4096
print('ops orthonormal err', np.abs(G - np.eye(11)).max())
# D4 invariance of ops
err=0
for s in range(8):
    p=d4_perm(s); err=max(err, np.abs(ops[:,p][:,:,p]-ops).max())
print('ops D4 err', err, 'orbits', ORBIT.max()+1)
# compare with C++ op 6 style? check s2_llg norm
torch.manual_seed(0)
s = torch.nn.functional.normalize(torch.randn(1000,3,dtype=torch.float64),dim=-1)
for _ in range(128): s = s2_llg(s, torch.randn(1000,3,dtype=torch.float64)*3, torch.randn(1,dtype=torch.float64).expand(1000), torch.randn(1,dtype=torch.float64).expand(1000))
print('llg norm drift', (s.norm(dim=-1)-1).abs().max().item())
# model forward/backward on real data
my, opp = train['my'][:64], train['opp'][:64]
leg = legal(my, opp)
B = len(my)
emp = (~(my|opp))
u = bits(emp).sum(1,keepdims=True)/60.0
x = np.stack([bits(my), bits(opp), bits(emp), bits(leg), np.zeros((B,64),np.float32),
              np.ones((B,64),np.float32), np.repeat(u,64,1), np.repeat(u**2,64,1)], -1).astype(np.float32)
model = MiniMars(ops, ORBIT)
print('params', sum(p.numel() for p in model.parameters()))
pis,lms,tvs,tms=[],[],[],[]
for i in range(B):
    pi,lm,tv,tm = targets(train[i], bits(leg[i:i+1])[0], 1.3); pis.append(pi); lms.append(lm); tvs.append(tv); tms.append(tm)
xt = torch.tensor(x)
logits, zl, v, m = model(xt)
L = loss_fn(logits, zl, v, m, torch.tensor(np.array(pis)), torch.tensor(np.array(lms)), torch.tensor(np.array(tvs),dtype=torch.float32), torch.tensor(np.array(tms),dtype=torch.float32))
L.backward(); print('loss', L.item(), 'grad ok', all(p.grad is not None for p in model.parameters() if p.requires_grad))
# equivariance check of the model under a D4 permutation
p = d4_perm(5); inv = np.argsort(p)
with torch.no_grad():
    a = model(xt)
    xp = xt.clone(); xp[:, p] = xt
    b = model(xp)
print('value equiv err', (a[2]-b[2]).abs().max().item(), 'policy equiv err', (a[0][:,:64][:, :] - b[0][:,:64][:, p]).abs().max().item())
# legal-move sanity vs stored labels: legal squares should have ms != -128 mostly
ms = train['ms'][:2000]; lg = bits(legal(train['my'][:2000], train['opp'][:2000]))
lab = (ms != -128)
print('labeled squares that are legal:', (lg[lab]>0).mean(), ' legal squares labeled:', lab[lg>0].mean())
