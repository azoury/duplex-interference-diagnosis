"""Causal FIFO jitter replay, paired across controllers; fit only on dev."""
from capture import *
from functools import lru_cache
model=train_policy()
@lru_cache(None)
def probability(t):return float(model.predict_proba([t])[0,1])
def replay(e,fr,rng):
    out=[];last=-1
    for j,(t,s,txt,w,_) in enumerate(fr):
        last=max(last,j+int(rng.integers(4)))
        out.append((j,last,txt,w))
    return out
def score(e,fr,events,m,tau):
    v=e['v'];text=[];cmd=None;last=-100;cursor=-1
    for j,a,raw,words in events:
        while cursor<a:
            cursor+=1
            if cursor<len(fr) and fr[cursor][1][v]>=.30:last=cursor
        if a==last and raw and cmd is None and probability(raw)>=.65:cmd=(a+1)*.32
        if m in ('span','mid'):
            for w in words:
                st,en=w['start'],w['end']
                if m=='mid':ok=fr[min(j,int((st+en)/.64))][1][v]>=tau
                else:
                    support=sum(max(0,min(en,x[0])-max(st,k*.32)) for k,x in enumerate(fr[:j+1]) if x[1][v]>=tau)
                    ok=support>=.5*max(1e-6,en-st)
                if ok:text.append(w['word'])
        elif a-last<=(a-j if m=='adaptive' else int(m)):text=raw.split()
    ok=(cmd!=None and cmd>=.64 and cmd+.08<=e['end']+1.5) if e['want'] else cmd==None
    hit=e['tag'] in text;leak='tokyo' in text
    return [ok,hit,leak,ok and hit and not leak]
def measure(group,seed,methods):
    rng=np.random.default_rng(seed);data={k:[] for k in methods}
    for e in readjson(D/'manifest.json'):
        if e['g']!=group:continue
        fr=readjson(D/'traces'/(e['key']+'.json'))
        ev=[replay(e,fr,rng) for _ in range(10)]
        for k,(m,tau) in methods.items():data[k].append([score(e,fr,x,m,tau) for x in ev])
    return {k:np.array(v,dtype=float) for k,v in data.items()}
options={m:(m,.3) for m in ['0','1','2','4','adaptive']}
for m in ['mid','span']:
    for t in [.3,.4,.5,.6]:options[m+str(t)]=(m,t)
def summary(x):return np.round(x.mean((0,1))*100,2).tolist()
dev=measure('dev',103,options)
pick={}
for group,keys in [('fixed',['0','1','2','4']),('mid',[k for k in options if k.startswith('mid')]),('span',[k for k in options if k.startswith('span')])]:
    pick[group]=max(keys,key=lambda k:(dev[k][:,:,3].mean(),-dev[k][:,:,2].mean()))
savejson(ROOT/'results/endpoint/jitter_dev.json',dict(pick=pick,scores={k:summary(v) for k,v in dev.items()}))
test=measure('mix',107,{k:options[v] for k,v in dict(pick,adaptive='adaptive',immediate='0',strict='span0.5',middle5='mid0.5').items()})
rng=np.random.default_rng(109)
ix=np.concatenate([rng.choice(np.arange(k,24,3),(5000,8)) for k in range(3)],axis=1)
result={}
for k,x in test.items():
    assert np.array_equal(x[:,:,0],test['fixed'][:,:,0])
    delta=(x-test['adaptive'])[:,:,3].reshape(24,-1).mean(1)
    result[k]=[summary(x),summary(x[::3]),np.round(np.percentile(delta[ix].mean(1)*100,[2.5,97.5]),2).tolist()]
print(pick,result)
savejson(ROOT/'results/endpoint/jitter.json',result)
savejson(ROOT/'results/endpoint/jitter_counts.json',{k:x.sum(1).astype(int).tolist() for k,x in test.items()})
