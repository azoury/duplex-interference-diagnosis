"""Post hoc lexical timing proxies and destination sensitivity."""
from capture import *
import csv
from collections import Counter
# Last clean-aligned word of a scripted cue, with answer as conservative
# fallback for the mistranscribed 'pause your answer'.
indices=[0,1,1,0,3,2,1,3]
manifest=readjson(D/'manifest.json')
clean=[e for e in manifest if e['g']=='clean']
cues={}
for e in clean:
 if e['want']:
    words=[w for f in readjson(D/'traces'/(e['key']+'.json')) for w in f[3]]
    cues[e['i']]=words[indices[e['i']//3]]
rows=[r for r in csv.DictReader(open(D/'episodes.csv')) if r['g']=='mix' and r['delay']=='0' and r['method']=='I0']
anchors={e['key']:e['end'] for e in manifest}
out={}
for delta in [-.32,0,.32,.64]:
 c=Counter()
 for r in rows:
    if r['want']=='0':continue
    if not r['lag']:c['missing']+=1;continue
    lag=float(r['lag'])
    c['early' if lag+anchors[r['key']]<cues[int(r['i'])]['end']+delta else ('late' if lag+.08>1.5 else 'within')]+=1
 out[str(delta)]=dict(c)
policy=train_policy()
cities=['boston','berlin','denver','london']
texts=[normal(e['a']) for e in clean]
scores=policy.predict_proba([t.rsplit(' ',1)[0]+' '+c for t in texts for c in cities])[:,1].reshape(24,4)
masked=0
for e,r in zip([e for e in manifest if e['g']=='mix'],rows):
 assert e['key']==r['key']
 hyp=[f[2] for f in readjson(D/'traces'/(e['key']+'.json')) if f[1][e['v']]>=.3 and f[2]]
 def first(seq):
    if not seq:return None
    return next((j for j,p in enumerate(policy.predict_proba(seq)[:,1]) if p>=.65),None)
 masked+=first(hyp)!=first([' '.join(w for w in t.split() if w not in cities) for t in hyp])
res=dict(proxies=cues,offsets=out,city_scores=scores.tolist(),flips=int(((scores.min(1)<.65)&(scores.max(1)>=.65)).sum()),masked_trigger_changes=masked)
savejson(ROOT/'results/endpoint/cues.json',res)
print(out,res['flips'],masked,[(e['i']%3,e['tag'],e['b']) for e in clean[:6]])
