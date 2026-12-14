from pathlib import Path
from itertools import product
import json
r=Path(__file__).resolve().parent
Iall={I['name']:I for I in json.loads((r/'data/workload_instances.json').read_text())}
A=tuple(product(range(2),range(2)));sizes=[7533,10355]
def step(I,x,v,age,a,fee):
 m,q=a;c=I["cs"][x];sw=I["trans"][v][m] if v>=0 and v!=m else 0
 if m not in c["allow"] or (v!=m and not q) or (q and m not in c["renew"]) or (not q and age>=I["life"]) or c["l"][m]+3*q+sw>c["d"]:return None
 return (1 if q else age+1,c["e"][m]+2*q+sw,c["traffic"]+q*sizes[m]+fee,c["c"][m]+3*q+sw)
