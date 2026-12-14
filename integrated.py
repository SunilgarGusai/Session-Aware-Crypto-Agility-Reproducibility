from functools import lru_cache
from collections import Counter,defaultdict
from itertools import product
from availability import Iall,A,step
def schedules(T):
 # one delivery fault (drop OR delay by one), and at most one duplicate of a delivered record at same epoch
 for fault in [(-1,0)]+[(i,j) for i in range(T) for j in (1,2)]:
  dest=[i for i in range(T)]
  i,j=fault
  if j:dest[i]=-1 if j==1 else i+1
  for dup in [-1]+[i for i,t in enumerate(dest) if 0<=t<T]:
   yield tuple(tuple(sorted([i for i,k in enumerate(dest) if k==t]+([dup] if dup>=0 and dest[dup]==t else []))) for t in range(T))

def observe(p,delivery,mode):
 seen=set();nxt=0;out=[]
 for t,batch in enumerate(delivery):
  a=[]
  for e in batch:
   if not 0<=t-e<=1:continue
   if mode=="strict":
    if e!=nxt:continue
    nxt+=1
   else:
    if e in seen:continue
    seen.add(e)
   a.append((e,p[e]))
  out.append((len(batch),tuple(a)))
 return tuple(out)

def population(I,mode):
 T=len(I["paths"][0]);return [(tuple(p),observe(p,D,mode)) for p in I["paths"] for D in schedules(T)]

def solve(I,P,E,B,fee,compressed):
 T=len(I["paths"][0]);initial=[(p,o,E,B,1) for p,o in P];out=[];states=0
 def canonical(rows):
  if not compressed:return tuple(rows)
  c=Counter()
  for p,o,e,b,w in rows:c[p,o,e,b]+=w
  return tuple(sorted((*k,w) for k,w in c.items()))
 for h in range(T+1):
  @lru_cache(None)
  def go(t,v,age,rows):
   if t==T:return 0
   stop=0 if t>=h else -1
   # choose to receive BEFORE seeing arrivals; charge even rejected attempts and post-reception stops
   if any(fee*o[0][0]>b for p,o,e,b,w in rows):return stop
   groups=defaultdict(list)
   for p,o,e,b,w in rows:groups[o[0]].append((p,o,e,b-fee*o[0][0],w))
   total=0
   for g in groups.values():
    best=stop
    for a in A:
     nr=[]
     for p,o,e,b,w in g:
      z=step(I,p[0],v,age,a,0)
      if z is None or z[1]>e or z[2]>b:break
      nr.append((p[1:],o[1:],e-z[1],b-z[2],w))
     else:
      q=go(t+1,a[0],z[0],canonical(nr))
      if q>=0:best=max(best,sum(w for p,o,e,b,w in g)+q)
    if best<0:return stop
    total+=best
   return max(stop,total)
  z=go(0,I["initial"],I["age"],canonical(initial));out.append(None if z<0 else z);states+=go.cache_info().currsize
 return out,states
