from capture import *
import csv
from collections import Counter
eps=readjson(D/'manifest.json')
assert Counter(e['g'] for e in eps)==dict(dev=36,mix=216,clean=24,read=96)
assert len({e['key'] for e in eps})==372
rows=list(csv.DictReader(open(D/'episodes.csv')))
assert sum(any(f[3] and f[0]+.08<=e['end']+1.5 for f in readjson(D/'traces'/(e['key']+'.json'))) for e in eps if e['g']=='mix' and e['want'])==0
assert len(rows)==14*(216*3+120)
index={(r['key'],r['method'],r['delay']):r for r in rows}
assert len(index)==len(rows)
for e in eps:
    frames=readjson(D/'traces'/(e['key']+'.json'))
    assert all(0<=w['start']<=w['end']<=t+.001 for t,_,_,words,_ in frames for w in words)
    if e['g']=='dev':continue
    for d in (['0','320','640'] if e['g']=='mix' else ['0']):
        a,b,c=[index[e['key'],m,d] for m in ('I0','Dual','T')]
        assert (a['ok'],a['lag'],a['pair'])==(b['ok'],b['lag'],b['pair'])
        assert b['text']==c['text']==index[e['key'],'T','0']['text']
        assert int(b['joint'])==int(a['ok'])*int(c['hit'])
for m,s in readjson(D/'summary.json')['mix'].items():
    sub=[r for r in rows if r['method']==m and r['delay']=='0' and r['g']=='mix']
    for name,k in [('action','ok'),('joint','joint'),('slot','hit'),('leak','leak')]:
        assert abs(100*sum(int(r[k]) for r in sub)/216-s[name])<.0051
print('PASS',len(rows),sum(r['pair']!='' and r['method']=='Dual' and r['delay']=='0' for r in rows))
