import math
rows=[('L16 SchemeA',57,18,53),('L20 SchemeA official',120,32,104),('L20 SchemeB',60,17,51),('L22',46,19,63),('L24',22,11,31),('L25',19,14,31),('L26',25,8,31),('M4 L20 equal',13,2,17),('M4 L22',6,2,8),('Reve v3 vs Mars 50ms',13,7,12),('Reve v3 vs Mars 100ms',12,3,9)]
def elo(s): s=min(max(s,1e-6),1-1e-6); return -400*math.log10(1/s-1)
for name,w,d,l in rows:
    n=w+d+l; s=(w+0.5*d)/n
    var=(w*(1-s)**2+d*(0.5-s)**2+l*(0-s)**2)/n; se=math.sqrt(var/n)
    lo,hi=s-1.96*se,s+1.96*se
    print('%-24s n=%3d score=%.4f 95%%CI=[%.3f,%.3f] Elo=%+.1f [%+.0f,%+.0f]'%(name,n,s,lo,hi,elo(s),elo(lo),elo(hi)))
