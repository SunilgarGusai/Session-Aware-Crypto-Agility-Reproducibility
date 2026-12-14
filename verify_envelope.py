from pathlib import Path
import json,sys,time
r=Path(__file__).resolve().parent;p=r
import integrated as m
src=(p/"integrated.py").read_text()
a=src.index("  c=Counter()",src.index(" def canonical"));b=src.index(" for h in range",a)
src=src[:a]+'''  c={}
  for p,o,e,b,w in rows:
   k=(p,o)
   if k in c:
    ee,bb,ww=c[k];c[k]=(min(e,ee),min(b,bb),w+ww)
   else:c[k]=(e,b,w)
  return tuple(sorted((*k,*v) for k,v in c.items()))
'''+src[b:]
ns={"__file__":str(p/"integrated.py"),"__name__":"envelope_model"};exec(src,ns)
old=json.loads((p/"data/baseline_objectives.json").read_text())
out=[];t=time.perf_counter()
for a in old:
 I=m.Iall[a["name"]];P=m.population(I,a["mode"])
 v,s=ns["solve"](I,P,a["E"],a["B"],a["fee"],True)
 assert v==a["values"],a
 out.append(dict(name=a["name"],E=a["E"],B=a["B"],mode=a["mode"],fee=a["fee"],values=v,old_states=a["compressed"],new_states=s))
 if len(out)%100==0:print("verified",len(out),flush=True)
# check both implementations on additional deterministic perturbed budgets
import random
rng=random.Random(1812)
for j in range(60):
 a=rng.choice(old);I=m.Iall[a["name"]];P=m.population(I,a["mode"]);E=max(0,a["E"]+rng.randint(-2,2));B=max(0,a["B"]+rng.randint(-4000,4000))
 v,s=ns["solve"](I,P,E,B,a["fee"],True);w,u=m.solve(I,P,E,B,a["fee"],False);assert v==w
summary=dict(cases=len(out),threshold_entries=sum(len(a["values"]) for a in out),old_states=sum(a["old_states"] for a in out),new_states=sum(a["new_states"] for a in out),strict_state_reduction=sum(a["new_states"]<a["old_states"] for a in out),additional_cases=60,seconds=time.perf_counter()-t)
(r/"data/envelope_rows.json").write_text(json.dumps(out,indent=2));(r/"data/envelope_summary.json").write_text(json.dumps(summary,indent=2))
print("PASS",summary,flush=True)
