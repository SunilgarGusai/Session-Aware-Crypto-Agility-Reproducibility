from pathlib import Path
import json,subprocess,sys,shutil,tempfile
root=Path(__file__).resolve().parent
def clean(x):
    if isinstance(x,dict):return {k:clean(v) for k,v in x.items() if k not in ('seconds','elapsed_seconds','runtime_seconds')}
    if isinstance(x,list):return [clean(v) for v in x]
    return x
with tempfile.TemporaryDirectory() as td:
    dst=Path(td)/'companion';shutil.copytree(root,dst)
    for name in ['verify_envelope.py']:
        subprocess.run([sys.executable,str(dst/name)],cwd=dst,check=True,timeout=120)
    for name in ['data/envelope_rows.json', 'data/envelope_summary.json']:
        assert clean(json.loads((root/name).read_text()))==clean(json.loads((dst/name).read_text())),name
print('PASS: documented verification scope reproduced.')
