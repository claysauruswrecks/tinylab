import struct, sys
M=(1<<64)-1
def flipv(x): return int.from_bytes(x.to_bytes(8,'little'),'big')
def mirh(x):
    k1,k2,k4=0x5555555555555555,0x3333333333333333,0x0f0f0f0f0f0f0f0f
    x=((x>>1)&k1)|((x&k1)<<1); x=((x>>2)&k2)|((x&k2)<<2); x=((x>>4)&k4)|((x&k4)<<4); return x&M
def fdiag(x):
    k1,k2,k4=0x5500550055005500,0x3333000033330000,0x0f0f0f0f00000000
    t=k4&(x^(x<<28)); x^=t^(t>>28); x&=M
    t=k2&(x^(x<<14)); x^=t^(t>>14); x&=M
    t=k1&(x^(x<<7)); x^=t^(t>>7); return x&M
def syms(x):
    out=[]; a=x
    for t in range(2):
        b=a
        for _ in range(4):
            out.append(b); b=flipv(b) if len(out)%2 else mirh(b)
        a=fdiag(x)
    return out
def canon(my,opp):
    A=[x for x in (my,)]; 
    def all8(v):
        r=[v,flipv(v),mirh(v),mirh(flipv(v))]; d=fdiag(v); r+= [d,flipv(d),mirh(d),mirh(flipv(d))]; return r
    a=all8(my); b=all8(opp); return min(zip(a,b))
def load_egd4(p):
    f=open(p,'rb'); _,_,n,rs=struct.unpack('<4I',f.read(16)); out=[]
    for i in range(n):
        r=f.read(rs); out.append(struct.unpack('<QQ',r[:16]))
    return out
def load_t1(p):
    f=open(p,'rb'); _,_,n,_=struct.unpack('<4I',f.read(16)); out=[]
    for i in range(n):
        r=f.read(304); out.append(struct.unpack('<QQ',r[:16]))
    return out
d='sources/MarsMV4/data/'
tr=load_egd4(d+'eg_master_v4_clean_v4.egd4')
train=tr[:-4000]; val4k=tr[-4000:]
S=set(canon(*x) for x in train)
print('train unique canonical (D4) positions:',len(S),'of',len(train))
for name,pos in [('Val-4K tail',val4k),('val_l22_clean',load_egd4(d+'val_l22_clean.egd4')),('val_l22_dagger_1k',load_egd4(d+'val_l22_dagger_1k.egd4')),('probe_400',load_t1(d+'othello8_val_probe_400.bin'))]:
    hit=sum(1 for x in pos if canon(*x) in S)
    print('%-18s n=%d  found in train (up to D4 symmetry)=%d (%.2f%%)'%(name,len(pos),hit,100*hit/len(pos)))
