"""Record or verify the exact upstream files used for acoustic extraction."""
from pathlib import Path
import hashlib,json,sys
base=Path('assets/field')
files=[base/'labels.jsonl',base/'ami_manual.zip']+sorted(base.glob('*.wav'))
assert len(files)==1618
def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for buff in iter(lambda:f.read(1024*1024),b''):h.update(buff)
    return h.hexdigest()
records={p.name:digest(p) for p in files}
out=Path('results/field/inputs_sha256.json')
if '--record' in sys.argv:
    out.write_text(json.dumps(records,indent=1),encoding='utf8')
else:
    ref=json.loads(out.read_text(encoding='utf8'))
    assert records==ref,[k for k in records if records[k]!=ref.get(k)]
print('Verified file count',len(records))
