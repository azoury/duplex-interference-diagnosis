"""Integrity checks for the released scalar observations, no models required."""
import json
from pathlib import Path
def read(name):return json.loads(Path('results/field',name+'.json').read_text(encoding='utf8'))
sid=read('sid')
lookup={k:t for k,t,d,e in sid}
assert len(sid)==len(lookup)==1600 and list(lookup.values()).count(None)==500
for k,t,d,e in sid:
    assert all(0<v[0]<=d for v in e.values())
    if 'stable' in e:
        assert e['any'][0]<=e['wait'][0]<=e['dwell'][0]<=e['stable'][0]
pad=read('padding')
assert len(pad)==628 and sum(t is None for k,t,*_ in pad)==500
for k,t,d,post,pre in pad:
    assert lookup[k]==t
    for r,v in pre.items():assert v[0]==post[r][0]
ps=read('second')
assert sorted(k for k,a,b in ps)==sorted(k for k,t in lookup.items() if t is None)
for k,a,b in ps:
    for r,v in a.items():assert v[0]==b[r][0]
cf=read('crossfit')
assert sorted(k for k,*_ in cf)==sorted(lookup)
seen={}
for k,f,a,b,c in cf:
    g=k.split('_G')[-1].split('_')[0] if '_G' in k else k.split('_')[0][:6]
    assert seen.setdefault(g,f)==f
    if c:
        for u,v in zip(c,b):assert u is None or u==v
assert len(seen)==263
trials=read('joint_events')+read('reverse_events')+read('offset_events')
assert len(trials)==448
ids={r['target'] for r in trials}
assert len(ids)==64
for offset in range(-9600,9601,3200):
    assert sorted(r['target'] for r in trials if r['delay']==offset)==sorted(ids)
for m in ['EN2002a','EN2002b','EN2002d','ES2004b','ES2004c','ES2004d','IS1009a','IS1009d','TS3003c','TS3003d']:
    a=read(m)
    assert len(a['ids'])==4
    times=sorted(e['tick'] for e in a['events'])
    assert all(t+160<=u for t,u in zip(times,times[1:]))
    assert max(max(g) for g in a['enroll'])+120<=times[0]
    for e in a['events']:
        assert e['winner']!=e['foil'] and len(e['scores'])==4
        assert e['dur'][e['winner']]-e['dur'][e['foil']]>=20
print('PASS: identifiers, event order, matched prefix times, fold groups, offsets, AMI windows')
