# s13_checks.py - cheap CPU checks for section 13 (illustrative). Run from analysis/.
import numpy as np, time, collections, os
rng = np.random.default_rng(0)
text = open('pg2600.txt','rb').read()
print('C5 entropy patching (costs from s13_cm, 32 MiB tables, whole book; realized cost is an optimistic proxy for predicted entropy)')
c = np.fromfile('costs_base32.f32', dtype=np.float32).astype(np.float64)
N = len(c); tot = c.sum()
for tau in (0.5, 1.0, 2.0, 3.0):
    b = c > tau; nb = b.sum()
    print(f'  tau={tau} bit: boundary bytes {100*nb/N:.1f}%  mean patch {N/max(nb,1):.2f} bytes  bits in boundary bytes {100*c[b].sum()/tot:.1f}%')
print()
print('C6 commutative phase vs non-commutative SU(2) on distinct 4-grams of the book')
grams = set(text[i:i+4] for i in range(len(text)-3)); grams = list(grams)
ms = collections.Counter(tuple(sorted(g)) for g in grams)
shared = sum(1 for g in grams if ms[tuple(sorted(g))] > 1)
print(f'  distinct 4-grams {len(grams)}; sharing a byte multiset with another distinct 4-gram: {shared} ({100*shared/len(grams):.2f}%) -> any pure commutative phase sum merges them')
def qmul(a, b):
    w1,x1,y1,z1 = a; w2,x2,y2,z2 = b
    return np.array([w1*w2-x1*x2-y1*y2-z1*z2, w1*x2+x1*w2+y1*z2-z1*y2, w1*y2-x1*z2+y1*w2+z1*x2, w1*z2+x1*y2-y1*x2+z1*w2])
Q = rng.normal(size=(256,4)); Q /= np.linalg.norm(Q, axis=1, keepdims=True)
G = np.frombuffer(b''.join(grams), dtype=np.uint8).reshape(-1,4)
s = Q[G[:,0]].T
for j in range(1,4): s = qmul(s, Q[G[:,j]].T)
for bits in (8, 6):
    sc = 2**(bits-1)-1
    keys = np.round(s.T*sc).astype(np.int16)
    u = len(np.unique(keys, axis=0))
    print(f'  SU(2) product, components quantized to {bits} bits: {u} distinct states for {len(grams)} 4-grams ({100*(1-u/len(grams)):.3f}% merged); max norm drift {abs(np.linalg.norm(s,axis=0)-1).max():.2e}')
TH = rng.integers(0,256,size=(256,4))
ph = np.zeros((len(grams),4), dtype=np.int64)
for j in range(4): ph = (ph + TH[G[:,j]]) % 256
print(f'  Z256 commutative phase sum, 4 channels (32 bits): {len(np.unique(ph,axis=0))} distinct states ({100*(1-len(np.unique(ph,axis=0))/len(grams)):.3f}% merged)')
ph = np.zeros((len(grams),4), dtype=np.int64)
for j in range(4): ph = (3*ph + TH[G[:,j]]) % 256
print(f'  Z256 with an odd multiplier per step (affine, order-aware), 4 channels: {len(np.unique(ph,axis=0))} distinct ({100*(1-len(np.unique(ph,axis=0))/len(grams)):.3f}% merged)')
print()
print('C9 phase reservoir + online softmax readout (no backprop through time), first 300 KB, bpb on last 30%')
T = 300_000; x = np.frombuffer(text[:T], dtype=np.uint8)
M = 128
om = rng.uniform(0.05, np.pi, M); ga = 1 - np.geomspace(0.5, 0.005, M); th = rng.uniform(0, 2*np.pi, (256, M))
lam = ga*np.exp(1j*om); h = np.zeros(M, complex); P = np.zeros((T, M), np.uint8)
t0 = time.time()
E = np.exp(1j*th)
for t in range(T):
    h = lam*h + E[x[t]]
    P[t] = (np.angle(h)*(128/np.pi)).astype(np.int64) & 255     # Z256 phase, int8 storage
COS = np.cos(np.arange(256)*np.pi/128); SIN = np.sin(np.arange(256)*np.pi/128)
print(f'  reservoir pass {time.time()-t0:.1f}s')
def readout(use_res, use_last, lr=0.5, B=32):
    D = (2*M if use_res else 0) + (256 if use_last else 0) + 1
    W = np.zeros((D, 256)); bits = []
    for s0 in range(0, T-1, B):
        idx = np.arange(s0, min(s0+B, T-1))
        feats = [np.ones((len(idx),1))]
        if use_res: feats += [COS[P[idx]]/np.sqrt(M), SIN[P[idx]]/np.sqrt(M)]
        if use_last: oh = np.zeros((len(idx),256)); oh[np.arange(len(idx)), x[idx]] = 1; feats.append(oh)
        F = np.hstack(feats); z = F@W; z -= z.max(1, keepdims=True); p = np.exp(z); p /= p.sum(1, keepdims=True)
        y = x[idx+1]; bits.append(-np.log2(p[np.arange(len(idx)), y] + 1e-12))
        p[np.arange(len(idx)), y] -= 1; W -= lr*F.T@p/len(idx)
    bits = np.concatenate(bits); return bits[int(0.7*len(bits)):].mean()
def counts(order):
    from collections import defaultdict
    tab = defaultdict(lambda: np.full(256, 0.4)); out = []
    for t in range(order, T-1):
        k = bytes(x[t-order+1:t+1]) if order else b''; v = tab[k]
        out.append(-np.log2(v[x[t+1]]/v.sum())); v[x[t+1]] += 1
    out = np.array(out); return out[int(0.7*len(out)):].mean()
for o in (0,1,2): print(f'  adaptive counts order-{o}: {counts(o):.3f} bpb')
t0=time.time()
print(f'  readout on last byte only: {readout(False, True):.3f} bpb')
print(f'  readout on reservoir phases only: {readout(True, False):.3f} bpb')
print(f'  readout on last byte + reservoir phases: {readout(True, True):.3f} bpb   ({time.time()-t0:.0f}s for three readouts)')
print()
print('C10 rotation memory vs linear memories: store K random key->value pairs in a 64x64 matrix, mean recall cosine')
n = 64
for K in (8, 16, 32, 64, 128):
    Kk = rng.normal(size=(K,n)); Kk /= np.linalg.norm(Kk,axis=1,keepdims=True); V = rng.normal(size=(K,n)); V /= np.linalg.norm(V,axis=1,keepdims=True)
    def cos(Mx): R = Kk@Mx.T; return np.mean(np.sum(R*V,1)/np.linalg.norm(R,axis=1))
    Hb = V.T@Kk; Ls = V.T@np.linalg.pinv(Kk.T); U,_,Vt = np.linalg.svd(V.T@Kk); Ro = U@Vt
    print(f'  K={K:3d}: Hebbian {cos(Hb):.3f}  least-squares(delta) {cos(Ls):.3f}  best rotation {cos(Ro):.3f}')
Rt = np.linalg.qr(rng.normal(size=(n,n)))[0]
for K in (32, 128):
    Kk = rng.normal(size=(K,n)); Kk /= np.linalg.norm(Kk,axis=1,keepdims=True); V = Kk@Rt.T + 0.1*rng.normal(size=(K,n))/np.sqrt(n)
    Kt = rng.normal(size=(500,n)); Kt /= np.linalg.norm(Kt,axis=1,keepdims=True); Vt_ = Kt@Rt.T
    Ls = V.T@np.linalg.pinv(Kk.T); U,_,W2 = np.linalg.svd(V.T@Kk); Ro = U@W2
    g = lambda Mx: np.mean(np.sum((Kt@Mx.T)*Vt_,1)/np.linalg.norm(Kt@Mx.T,axis=1))
    print(f'  structured (true map is a rotation), K={K}: generalisation to 500 new keys: least-squares {g(Ls):.3f}  rotation {g(Ro):.3f}')
