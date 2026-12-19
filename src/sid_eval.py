"""Extract numeric event times only. No transcript or signal export."""
from fetch_field import root
import json
import sys
from pathlib import Path
def events(fr):
    tok=[s.split() for t,r,s,n in fr]
    first=next((j for j,w in enumerate(tok) if w),len(fr))
    out={}
    feedback=set('uh um hmm mm mhm yeah yes right okay ok oh ah huh yep sure mmm hm'.split())
    for j,(t,r,s,n) in enumerate(fr):
        def add(k,test,word=None):
            if test and k not in out:
                out[k]=[t,int(bool(word) and (not tok[-1] or word!=tok[-1][0]))]
        a=tok[j];b=tok[j-1] if j else []
        add('level',r>.008)
        add('clock',t>=1.12)
        add('final',n)
        if j==first+1:add('wait',True,tok[first][0])
        if not a:continue
        add('any',True,a[0])
        add('dwell',b,a[0])
        add('stable',b and b[0]==a[0],a[0])
        add('two',len(a)>=2,a[0])
        add('word',any(w not in feedback for w in a),a[0])
        add('confirmed',any(x==y and x not in feedback and a[:i]==b[:i] for i,(x,y) in enumerate(zip(a,b))),a[0])
    return out
if __name__=='__main__':
    pad='--pad' in sys.argv
    rows=[]
    for line in (root/'labels.jsonl').read_text(encoding='utf8').splitlines():
        d=json.loads(line);p=root/('padded' if pad else 'decode')/('sid_'+d['audio'][:-4]+'.json')
        if not p.exists():continue
        x=json.loads(p.read_text(encoding='utf8'));assert x['id']==d['audio']
        fr=x['frames']
        rows.append([d['audio'],None if d['total_nonbreak'] else d['break_time'],fr[-1][0],events(fr)])
        if pad:rows[-1].append(events(fr[:-6]))
    print(len(rows))
    assert len(rows)==len(set(x[0] for x in rows))==(628 if pad else 1600)
    Path('results/field').mkdir(exist_ok=True)
    Path('results/field/padding.json' if pad else 'results/field/sid.json').write_text(json.dumps(rows,separators=(',',':')),encoding='utf8')
