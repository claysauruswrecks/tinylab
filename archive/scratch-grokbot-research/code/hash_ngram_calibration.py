# Calibration: a pure byte n-gram model (no neural net), exact 64-bit-hashed counts in sorted arrays.
import numpy as np, time, os, urllib.request, warnings
warnings.filterwarnings("ignore")
p = "/workspace/reports/marsmv4/analysis/pg2600.txt"
if not os.path.exists(p): urllib.request.urlretrieve("https://www.gutenberg.org/cache/epub/2600/pg2600.txt", p)
raw = open(p, "rb").read(); raw = raw[raw.find(b"BOOK ONE"):raw.find(b"*** END")]
data = np.frombuffer(raw, dtype=np.uint8); n_test = 100_000
train, test = data[:-n_test], data[-n_test:]
ORD = 5; P1 = np.uint64(0x9E3779B97F4A7C15); P2 = np.uint64(0xC2B2AE3D27D4EB4F)
def ctx_hash(arr, t, o):
    h = np.full(t.shape, np.uint64(o + 1) * P2, dtype=np.uint64)
    for j in range(1, o + 1): h = (h ^ arr[t - j].astype(np.uint64)) * P1
    return h
def pair(h, nxt): return (h ^ (nxt.astype(np.uint64) + np.uint64(1)) * P2) * P1
t0 = time.time(); idx = np.arange(ORD, len(train)); tables = []
for o in range(ORD + 1):
    h = ctx_hash(train, idx, o)
    kp, cp = np.unique(pair(h, train[idx]), return_counts=True)
    kc, cc = np.unique(h, return_counts=True)
    tables.append((kp, cp, kc, cc))
mem = sum(a.nbytes + b.nbytes + c.nbytes + d.nbytes for a, b, c, d in tables)
def look(keys, vals, q):
    i = np.searchsorted(keys, q); i = np.minimum(i, len(keys) - 1)
    return np.where(keys[i] == q, vals[i], 0).astype(np.float64)
nxt = np.arange(256, dtype=np.uint8)
def probs(hist, T=1.0):
    buf = np.concatenate([hist[-ORD:], np.zeros(1, np.uint8)]).astype(np.uint8); p = np.full(256, 1 / 256)
    for o, (kp, cp, kc, cc) in enumerate(tables):
        h = ctx_hash(buf, np.array([len(buf) - 1]), o)[0]
        n = look(kc, cc, np.array([h]))[0]
        if n == 0: continue
        c = look(kp, cp, pair(np.full(256, h, dtype=np.uint64), nxt))
        w = n / (n + 2.0); p = (1 - w) * p + w * (c + 0.01) / (n + 0.01 * 256)
    p = p ** (1 / T); return p / p.sum()
fill = time.time() - t0
m = 20000; bits = 0.0; full = np.concatenate([train, test])
for t in range(len(full) - m, len(full)):
    bits -= np.log2(probs(full[t - ORD:t])[full[t]])
print(f"train bytes {len(train):,} | orders 0..{ORD} | exact count tables {mem/2**20:.1f} MiB | build {fill:.1f}s")
print(f"held-out bpb on last {m:,} bytes: {bits/m:.3f}")
for seed in (0, 1):
    rng = np.random.default_rng(seed); out = bytearray(b'Say "hello world" is a ')
    for _ in range(300): out.append(rng.choice(256, p=probs(np.frombuffer(bytes(out), dtype=np.uint8), T=0.65)))
    print(f"SAMPLE seed {seed}:", out.decode("utf-8", "replace").replace("\r", "").replace("\n", " "))
