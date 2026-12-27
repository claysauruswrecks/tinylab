import importlib.util,sys
sys.argv=['x']
src=open('analysis/leak_check.py').read().split("def load_egd4")[0]
exec(src)
ok=True
for r in range(8):
  for c in range(8):
    b=1<<(r*8+c)
    if flipv(b)!=1<<((7-r)*8+c): ok=False
    if mirh(b)!=1<<(r*8+7-c): ok=False
    fd=fdiag(b)
    if fd not in (1<<(c*8+r), 1<<((7-c)*8+7-r)): ok=False
print('symmetry maps correct:',ok)
