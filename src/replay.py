"""Offline causal replay. No episode annotations enter decode except enrollment."""
from capture import *
from functools import lru_cache
import csv
model=train_policy()
@lru_cache(None)
def prob(t):return float(model.predict_proba([t])[0,1])
def decode(fr,v,m,d):
    if m.startswith('Dual'):
        return decode(fr,v,'T'+m[4:],d)[0],decode(fr,v,'I0',d)[1]
    # I = incremental, F = final, T = time-aligned, E = per ASR segment
    hist=[];text=[];events=[];trusted=-99
    for j,(t,sc,raw,words,_) in enumerate(fr):
        hist.append((t,sc[v]))
        if sc[v]>=.3:trusted=t
        if j<d:continue
        _,_,raw,words,_=fr[j-d]
        if m.startswith('I'):
            if t-trusted>int(m[1:])/1000+1e-6:continue
            text=raw.split();cue=text
        else:
            if not words:continue
            new=[]
            for w in words:
                score=1 if m=='All' else sc[v]
                if m=='Grace':score=float(t-trusted<=1.280001)
                if m.startswith('T'):
                    # Time-weighted fraction of the word with trusted chunk endpoints
                    span=max(1e-6,w['end']-w['start'])
                    cutoff={'T4':.4,'T5':.5,'T6':.6}.get(m,.3)
                    cover=sum(max(0,min(b,w['end'])-max(a,w['start'])) for (a,_),(b,s) in zip([(0,0)]+hist,hist) if s>=cutoff)
                    score=1 if cover/span>=.5 else 0
                if score>=.3:new.append(w['word'])
            text.extend(new);cue=new if m.endswith('E') else text
        if cue:events.append((t,prob(' '.join(cue))))
    return text,events
def dist(a,b):
    row=list(range(len(b)+1))
    for u in a:
        r=[row[0]+1]
        for j,v in enumerate(b):r.append(min(r[-1]+1,row[j+1]+1,row[j]+(u!=v)))
        row=r
    return row[-1]
methods=['I0','I320','I640','I1280','All','F','Grace','FE','T','TE','Dual','Dual4','Dual5','Dual6']
grid=[.2,.35,.5,.65]
def run(e,m,d,p,swap=False):
    tag,want,end,start=('tokyo',e['alt'],e['other'],e['start']) if swap else (e['tag'],e['want'],e['end'],.64)
    txt,ev=cache(e['key'],e['u' if swap else 'v'],m,d)
    cmd=next((t for t,q in ev if q>=p),None)
    ok=int(cmd is not None and cmd>=start and cmd+.08<=end+1.5) if want else int(cmd is None)
    hit=int(tag in txt)
    return dict(key=e['key'],i=e['i'],g=e['g'],s=e['s'],o=e['o'],method=m,delay=d*320,p=p,want=int(want),ok=ok,hit=hit,leak=int('tokyo' in txt),joint=hit*ok,lag=None if cmd is None else round(cmd-end,4),ed=dist(normal(e['a']).split(),txt),n=len(normal(e['a']).split()),text=' '.join(txt))
@lru_cache(None)
def cache(key,v,m,d):return decode(frames[key],v,m,d)
def bal(rr):return sum(np.mean([r['ok'] for r in rr if r['want']==w]) for w in (0,1))/2
eps=readjson(D/'manifest.json')
frames={e['key']:readjson(D/'traces'/(e['key']+'.json')) for e in eps}
# One common flush interval for all delays. No ASR forced finalization.
for fr in frames.values():
    for _ in range(2):fr.append([fr[-1][0]+.32,[-1]*6,fr[-1][2],[],0])
dev=[e for e in eps if e['g']=='dev']
scores={m:[bal([run(e,m,0,p) for e in dev]) for p in grid] for m in methods}
pick={m:grid[np.argmax(scores[m])] for m in methods}
best=max(methods[:4],key=lambda m:max(scores[m]))
savejson(D/'selection.json',dict(grid=grid,scores=scores,pick=pick,best=best))
rows=[]
for e in eps:
    if e['g']=='dev':continue
    for m in methods:
        for d in ([0,1,2] if e['g']=='mix' else [0]):
            r=run(e,m,d,pick[m]);r['pair']=None
            if e['g']=='mix' and e['alt']!=e['want']:
                r['pair']=r['ok']*run(e,m,d,pick[m],True)['ok']
            rows.append(r)
with open(D/'episodes.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
def stats(rr):
    for r in rr:r.setdefault('pair',None)
    def avg(k,x):return round(100*np.mean([r[k] for r in x]),2) if x else None
    yes=[r for r in rr if r['want']];no=[r for r in rr if not r['want']]
    lag=[r['lag'] for r in yes if r['lag'] is not None]
    return dict(n=len(rr),action=avg('ok',rr),timely=avg('ok',yes),false=round(100-avg('ok',no),2),slot=avg('hit',rr),leak=avg('leak',rr),joint=avg('joint',rr),pair=avg('pair',[r for r in rr if r['pair']!=None]),wer=round(100*sum(r['ed'] for r in rr)/sum(r['n'] for r in rr),2),lag=round(float(np.median(lag)),3) if lag else None)
out={}
for name,cond in [('mix',{}),('clean',{'g':'clean'}),('read',{'g':'read'})]+[(k+str(v),{k:v}) for k,vs in [('o',[-.64,0,.32]),('s',[-5,0,5]),('delay',[320,640])] for v in vs]:
    filt={'g':'mix','delay':0,**cond}
    sub=[r for r in rows if all(r[k]==v for k,v in filt.items())]
    out[name]={m:stats([r for r in sub if r['method']==m]) for m in methods}
savejson(D/'summary.json',out)
print(best,pick,out['mix'])
rng=np.random.default_rng(SEED)
ix=np.concatenate([rng.choice(np.arange(k,24,3),(5000,8)) for k in range(3)],axis=1)
paired={}
for a,b in [('F','T'),('FE','TE'),('T','TE'),(best,'TE'),(best,'T'),(best,'Dual'),('I0','Dual'),('Grace','T'),('All','T')]:
 for k in ['ok','joint','leak','hit']:
    def arr(m):return np.array([r[k] for r in rows if r['g']=='mix' and r['delay']==0 and r['method']==m]).reshape(24,9)
    diff=arr(b)-arr(a)
    paired[a+'_'+b+'_'+k]=[int((diff>0).sum()),int((diff<0).sum()),round(100*diff.mean(),2),*np.round(np.percentile(diff.mean(1)[ix].mean(1)*100,[2.5,97.5]),2)]
savejson(D/'paired.json',paired)
savejson(D/'sweep.json',{m:[stats([run(e,m,0,p) for e in eps if e['g']=='mix']) for p in grid] for m in methods})
cost=[f[-1] for fr in frames.values() for f in fr[:-2]]
savejson(D/'cost.json',dict(steps=len(cost),p50=np.median(cost),p90=np.quantile(cost,.9),over=np.mean(np.array(cost)>.32)))
