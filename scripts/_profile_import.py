
import time
import sys
sys.path.insert(0, "/Users/couchetard/openagent-workspace/private/tinylab")

# Simulate what _format_lc_row does
def name_to_str(name):
    from tinylab.data.special_tokens import name_to_pua, pua_to_str
    return pua_to_str(name_to_pua(name))

t0 = time.time()
for _ in range(100):
    result = name_to_str("<|atom:tinylab:v0:turn:user:start|>")
t1 = time.time()
print(f"100 name_to_str calls (with import each time): {(t1 - t0) * 1000:.1f}ms")

# Now with pre-imported function
from tinylab.data.special_tokens import name_to_pua, pua_to_str
def name_to_str_fast(name):
    return pua_to_str(name_to_pua(name))

t0 = time.time()
for _ in range(100):
    result = name_to_str_fast("turn:user:start")
t1 = time.time()
print(f"100 name_to_str calls (pre-imported): {(t1 - t0) * 1000:.1f}ms")
