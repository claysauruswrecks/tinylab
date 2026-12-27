import struct, collections, sys, math
p=sys.argv[1]
f=open(p,'rb'); magic,a,n,rs=struct.unpack('<4I',f.read(16))
print('magic=%08x a=%d n=%d recsize=%d'%(magic,a,n,rs))
emp=collections.Counter(); tag=collections.Counter(); best=[]; nleg=[]
for i in range(n):
    r=f.read(rs)
    my,opp=struct.unpack('<QQ',r[:16]); ms=struct.unpack('<64b',r[16:80]); bs,bsq,ec,st=struct.unpack('<bBBB',r[80:84])
    emp[ec//10*10]+=1; tag[st]+=1; best.append(bs); nleg.append(sum(1 for x in ms if x!=-128))
print('empties(bucket of 10):',sorted(emp.items()))
print('src_tag:',sorted(tag.items()))
print('best_score mean=%.2f absmean=%.2f'%(sum(best)/n, sum(abs(b) for b in best)/n))
print('avg legal moves labeled=%.2f'%(sum(nleg)/n))
