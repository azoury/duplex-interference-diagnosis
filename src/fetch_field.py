from pathlib import Path
import requests,concurrent.futures as cf,json,sys,threading,random
root=Path(__file__).resolve().parents[1]/'assets'/'field'
root.mkdir(exist_ok=True,parents=True)
sid='https://huggingface.co/datasets/kxxia/SID-bench/resolve/6eb13b573ad588646ce0de513d4255e55caf858b/test_wavs/'
ami='https://groups.inf.ed.ac.uk/ami/'
local=threading.local()
def get(item):
 url,name=item;p=root/name
 if p.exists():return True
 if not hasattr(local,'s'):local.s=requests.Session()
 try:
    r=local.s.get(url,timeout=(12,40));r.raise_for_status()
    b=r.content
    if name.endswith('.wav') and not b.startswith(b'RIFF'):raise ValueError('invalid wav')
    if name.endswith('.zip') and not b.startswith(b'PK'):raise ValueError('invalid zip')
    p.write_bytes(b);return True
 except Exception as ex:
    if not name.startswith('sid_'):print(name,type(ex).__name__,getattr(getattr(ex,'response',None),'status_code',None),flush=True)
    return False
if __name__=='__main__':
 jobs=[(sid+'en_test_lines.jsonl','labels.jsonl')]
 if 'sid' in sys.argv:
    names=[json.loads(l)['audio'] for l in (root/'labels.jsonl').read_text(encoding='utf8').splitlines()]
    random.Random(71).shuffle(names)
    jobs=[(sid+'en/'+n,'sid_'+n) for n in names]
 if 'pilot' in sys.argv:jobs=jobs[:5]
 with cf.ThreadPoolExecutor(6) as pool:
    total=0
    for i,ok in enumerate(pool.map(get,jobs)):
        total+=ok
        if i%50==0:print(i,total,flush=True)
    print('downloaded',total,len(jobs))
