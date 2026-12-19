"""Regenerate the study tables and figure solely from released measurements."""
import json,numpy as np
from pathlib import Path
F=Path('results/field')
def ami():
    rec=[json.loads(p.read_text()) for p in sorted(F.glob('??[0-9][0-9][0-9][0-9][abcd].json'))]
    people=lambda r:set(r['ids'].values())
    dev=[r for r in rec if r['meeting'].startswith('ES')]
    test=[r for r in rec if r not in dev]
    assert not set.union(*map(people,dev))&set.union(*map(people,test))
    print('meetings',[(r['meeting'],len(r['events'])) for r in rec])
    assert len(rec)==10
    def pairs(rs):
        return [(r['meeting'][:-1],e) for r in rs for e in r['events']]
    def scores(rows,mode):
        y=[]
        for g,e in rows:
            s=np.array(e['scores'])
            if mode=='shift':s=np.roll(s,1)
            if mode!='raw':s=np.array([v-max(np.delete(s,i)) for i,v in enumerate(s)])
            y.append([s[e['winner']],s[e['foil']]])
        return np.array(y)
    def stats(x,t):
        a,b=(x>=t).T
        return [int(z.sum()) for z in [a,b,a&~b,~a&b]]
    D=pairs(dev);T=pairs(test)
    print('N dev/test, unique test participants',len(D),len(T),len(set.union(*map(people,test))))
    thresholds={}
    for mode in ['raw','margin']:
        x=scores(D,mode)
        thresholds[mode]=max((j for j in np.arange(-100,101)/100 if stats(x,j)[1]<=.1*len(D)),key=lambda j:(stats(x,j)[2],-stats(x,j)[1],j))
        print(mode,thresholds[mode],stats(x,thresholds[mode]))
    thresholds.update(shift=thresholds['margin'],rank=0.)
    result={}
    for key in ['all','alone','transition','overlap','EN2002','IS1009','TS3003']:
        rows=[(g,e) for g,e in T if key in ['all',g,e['kind']]]
        if not rows:continue
        result[key]=dict(n=len(rows),**{k:stats(scores(rows,k),v) for k,v in thresholds.items()})
        print(key,result[key])
    raw,margin=[scores(T,k)>=thresholds[k] for k in ['raw','margin']]
    u,v=[x[:,0]&~x[:,1] for x in [raw,margin]]
    print('margin gains/losses',sum(v&~u),sum(u&~v),'rescues double accepts',sum(v&raw.all(1)))
    for k in ['raw','margin']:
        x=scores(T,k)
        print('descriptive test frontier at 5/10/15% FA',k,[max(stats(x,j)[2] for j in np.arange(-100,101)/100 if stats(x,j)[1]<=q*len(T)) for q in [.05,.1,.15]])
    return result
def sid():
    rows=json.loads((F/'sid.json').read_text())
    y=np.array([t if t!=None else -1 for _,t,d,e in rows])
    pos=y>=0;dur=np.array([d for _,t,d,e in rows])
    print('positive negative',pos.sum(),(~pos).sum(),'durations',np.median(dur[pos]),np.median(dur[~pos]))
    groups=np.array([k.split('_G')[-1].split('_')[0] if '_G' in k else k.split('_')[0][:6] for k,*_ in rows])
    _,idx=np.unique(groups,return_inverse=True)
    print('clusters',idx.max()+1)
    out={};hits={};fire={}
    for rule in 'level clock final any wait carry dwell stable two word confirmed'.split():
        if rule=='carry':
            a=np.array([e.get('wait',[e.get('any',[np.inf])[0]+.16,e.get('any',[0,0])[1]]) for *_,e in rows])
        else:
            a=np.array([e.get(rule,[np.inf,0]) for *_,e in rows])
        t=a[:,0];lag=t-y
        fire[rule]=np.isfinite(t)
        early=pos&(lag<-.05);hit=pos&~early&(lag<=1.5);hits[rule]=hit
        print(rule,'early hit late missing FA revised issued',*[int(v.sum()) for v in [early,hit,pos&(lag>1.5)&fire[rule],pos&~fire[rule],~pos&fire[rule],a[:,1],fire[rule]]])
        out[rule]=[float(np.mean((lag[pos]>=-.05)&(lag[pos]<=l))) for l in [.5,1.,1.5,2.]]
    def diff(u,v,mask):
        m=np.bincount(idx,weights=mask*1.)
        delta=np.bincount(idx,weights=(u.astype(float)-v)*mask)
        rng=np.random.default_rng(38)
        samples=rng.integers(0,len(m),(4000,len(m)))
        ci=np.quantile(delta[samples].sum(1)/m[samples].sum(1),[.025,.975])
        return [int((u&~v&mask).sum()),int((~u&v&mask).sum()),*np.round(ci*100,2)]
    for u,v in [('stable','any'),('stable','wait'),('stable','dwell'),('confirmed','word'),('stable','clock')]:
        print(u,v,diff(hits[u],hits[v],pos),diff(fire[u],fire[v],~pos))
    for m in [dur>=1.6,dur>=2.0]:
        print('long',sum(m&pos),sum(m&~pos),[(k,int(sum(m&hits[k])),int(sum(m&~pos&fire[k]))) for k in ['any','wait','stable','confirmed','two']])
    print(out)
    return out
def padding():
    base={k:(t,e) for k,t,d,e in json.loads((F/'sid.json').read_text())}
    pad={k:(None,e,pre) for k,t,d,e,pre in json.loads((F/'padding.json').read_text())}
    pred={k:(raw,ext,pre) for k,f,raw,ext,pre in json.loads((F/'crossfit.json').read_text())}
    assert len(base)==len(pred)==1600 and len(pad)==628
    def contrast(keys,pre,post):
        groups=[k.split('_G')[-1].split('_')[0] if '_G' in k else k.split('_')[0][:6] for k in keys]
        _,idx=np.unique(groups,return_inverse=True)
        n=np.bincount(idx)
        diff=np.bincount(idx,weights=np.array(pre,dtype=float)-post)
        draw=np.random.default_rng(38).integers(0,len(n),(4000,len(n)))
        print('groups and reduction pp',len(n),sum(diff)/sum(n)*100,np.quantile(diff[draw].sum(1)/n[draw].sum(1)*100,[.025,.975]))
    neg=[k for k in pad if base[k][0] is None]
    assert len(neg)==500
    contrast(neg,*[[int('any' in pad[k][j])-int('stable' in pad[k][j]) for k in neg] for j in [2,1]])
    for r in ['any','wait','stable']:
        print('rerun',r,sum((r in base[k][1])!=(r in pad[k][2]) for k in neg))
    if (F/'second.json').exists():
        ps=json.loads((F/'second.json').read_text())
        assert sorted(r[0] for r in ps)==sorted(neg)
        for r in ['any','wait','dwell','stable','two','confirmed']:
            print('PS',r,*[sum(r in x[j] for x in ps) for j in [1,2]])
        contrast([x[0] for x in ps],*[[int('any' in x[j])-int('stable' in x[j]) for x in ps] for j in [1,2]])
    def counts(pairs):
        return [sum(t is not None and p is not None and -.05<=p-t<=1.5 for t,p in pairs),sum(t is None and p is not None for t,p in pairs)]
    for rule in ['clock','final','any','wait','dwell','stable','two','word','confirmed',0,1,2]:
        def time(k,j):
            if isinstance(rule,int):return pred[k][j][rule]
            return (pad[k][j] if j else base[k][1]).get(rule,[None])[0]
        print('pad',rule,counts([(base[k][0],time(k,0)) for k in base]),*[counts([(base[k][0],time(k,j)) for k in pad]) for j in [2,1]])
def joint():
    data=json.loads((F/'joint_events.json').read_text())
    assert len(data)==128 and len(set(d['target'] for d in data))==64
    data+=json.loads((F/'reverse_events.json').read_text())
    assert len(data)==192
    tails={(x['target'],x['delay']):x['tail'] for x in json.loads((F/'tail_events.json').read_text())}
    effects={}
    for delay in [0,6400,-6400]:
        rows=[d for d in data if d['delay']==delay]
        valid=[d for d in rows if d['time'] and max(-delay,0)<=d['time']<=d['end']+24000]
        eff=np.array([sum(int(d['first']>0)-int(d['whole']>0) for d in valid if d['pair']==p)/2 for p in range(32)])
        print('paired effect pp/interval',eff.mean()*100,np.quantile(np.random.default_rng(911).choice(eff,(10000,32)).mean(1)*100,[.025,.975]))
        effects[delay]=eff
        print('trailing',delay,[sum(tails[d['target'],delay][i]>0 for d in valid) for i in range(3)])
        print('joint delay N timely late',delay,len(rows),len(valid),sum(bool(d['time']) for d in rows)-len(valid))
        for k in ['whole','first','oracle','clean']:
            wins=[d['pair'] for d in valid if d[k]>0]
            print(k,len(wins),sum(wins.count(i)==2 for i in range(32)))
        print('first only vs whole only',sum(d['first']>0>=d['whole'] for d in valid),sum(d['whole']>0>=d['first'] for d in valid))
    delta=effects[6400]-effects[-6400]
    print('interaction',delta.mean()*100,np.quantile(np.random.default_rng(911).choice(delta,(10000,32)).mean(1)*100,[.025,.975]))
    more=json.loads((F/'offset_events.json').read_text())
    assert len(more)==256
    for delay in [-9600,-3200,3200,9600]:
        valid=[d for d in more if d['delay']==delay and d['time'] and max(-delay,0)<=d['time']<=d['end']+24000]
        print('offset',delay,len(valid),*[sum(d[k]>0 for d in valid) for k in ['whole','first','tail']])
if __name__=='__main__':
    padding()
    joint()
    a=ami()
    b=sid()
    import matplotlib.pyplot as plt
    plt.rcParams.update({'font.size':8,'pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False})
    fig,(x,z)=plt.subplots(1,2,figsize=(7,2.45),layout='constrained')
    colors=['#16517C','#BF531C','#008575','#6A5680']
    for i,k in enumerate(['any','wait','stable','final']):
        x.plot([.5,1,1.5,2],100*np.array(b[k]),['o-','s--','^:','D-.'][i],color=colors[i],ms=4,label=['First','Wait','Stable','Final'][i])
    x.set(xlabel='Deadline after annotation (s)',ylabel='Timely positives (%)',ylim=(0,102),xticks=[.5,1,1.5,2])
    x.legend(frameon=False,ncol=2,fontsize=7,loc='upper left')
    for i,k in enumerate(['raw','margin','shift']):
        z.bar(np.arange(3)+.24*(i-1),[100*a[j][k][2]/a[j]['n'] for j in ['alone','transition','overlap']],width=.23,color=colors[i],label=['Cosine','Margin','Rotated'][i])
    z.set(xticks=[0,1,2],xticklabels=['Solo','Transition','Overlap'],ylabel='Both decisions correct (%)',ylim=(0,110))
    z.legend(frameon=False,ncol=3,fontsize=7,loc='upper center')
    for ax,t in zip([x,z],['(a) SID-Bench  /  Evidence timing','(b) AMI  /  Identity swaps']):
        ax.set_title(t,loc='left',fontsize=9,fontweight='bold');ax.grid(axis='y',alpha=.18);ax.set_axisbelow(True)
    fig.savefig('paper/figures/field.pdf',metadata={'CreationDate':None})
    plt.close(fig)
    # Two contrasts from the paired reruns. Equal denominators within each panel.
    ext=json.loads((F/'padding.json').read_text())
    neg=[(pre,post) for k,t,d,post,pre in ext if t is None]
    ps=[(pre,post) for k,pre,post in json.loads((F/'second.json').read_text())]
    lr=[(pre,post) for k,f,raw,post,pre in json.loads((F/'crossfit.json').read_text()) if pre and any(k==s and t is None for s,t,*_ in ext)]
    fig,(x,z)=plt.subplots(1,2,figsize=(7,2.32),layout='constrained')
    for i,(data,name) in enumerate([(neg,'Vosk'),(ps,'PocketSphinx'),(lr,'Vosk + LR')]):
        assert len(data)==500
        diff=[sum(('any' in r[j])-('stable' in r[j]) if i!=2 else (r[j][0]!=None)-(r[j][2]!=None) for r in data)/5 for j in range(2)]
        x.plot(diff,[2-i,2-i],color='#95a2b0',lw=2,zorder=1)
        for k in range(2):
            x.scatter(diff[k],2-i,s=32,color=colors[k],marker=['o','s'][k],label=['Cut','Extended'][k] if not i else None,zorder=2)
    x.set(yticks=[2,1,0],yticklabels=['Vosk','PocketSphinx','Vosk + LR'],ylim=(-.45,2.9),xlabel='False-trigger reduction (percentage points)')
    x.legend(loc='upper center',ncol=2,frameon=False,fontsize=7)
    rows=sum([json.loads((F/f).read_text()) for f in ['joint_events.json','reverse_events.json','offset_events.json']],[])
    for i,rule in enumerate(['whole','first']):
        xs=np.arange(-600,601,200)
        counts=[sum(d['delay']==v*16 and bool(d['time']) and max(0,-d['delay'])<=d['time']<=d['end']+24000 and d[rule]>0 for d in rows) for v in xs]
        z.plot(xs,counts,['o-','s--'][i],ms=3.5,color=colors[i],label=['Whole','Front'][i])
    z.set(xticks=xs,ylim=(0,52),xlabel='Go onset minus stop onset (ms)',ylabel='Passes per 64 trials')
    z.legend(frameon=False,fontsize=7,ncol=2,loc='upper center')
    for ax,t,axis in [(x,'(a) Confirmation benefit','x'),(z,'(b) Speaker attribution','y')]:
        ax.set_title(t,loc='left',fontsize=9,fontweight='bold');ax.grid(axis=axis,alpha=.18);ax.set_axisbelow(True)
    fig.savefig('paper/figures/contrasts.pdf',metadata={'CreationDate':None})
