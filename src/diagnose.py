"""Post-review probes on saved observations. Run after replay.py."""
from replay import *
from collections import Counter
report={}
for group,off in [('clean',None),('mix',-.64),('mix',0),('mix',.32),('read',None)]:
 sample=[e for e in eps if e['g']==group and (off is None or e['o']==off)]
 req=[e for e in sample if e['want']]
 first=[next((t-e['end'] for t,_,_,w,_ in frames[e['key']] if w),float('inf')) for e in req]
 r={'requests':len(req),'available':[sum(t+.08<=h for t in first) for h in [1,1.5,2,3,4,5]],'missing':sum(math.isinf(t) for t in first)}
 for m in ['I0','Dual','All','I640','T']:
    rr=[run(e,m,0,pick[m]) for e in sample]
    r[m]=dict(stats(rr),cities=sum(x['hit'] for x in rr),joint_n=sum(x['joint'] for x in rr))
 report[group+str(off)]=r
pairs=[e for e in eps if e['g']=='mix' and e['alt']!=e['want']]
report['swap']={}
report['directions']={}
for m in methods[:11]:
 sub=[]
 for e in pairs:
    a,b=[run(e,m,0,pick[m],v) for v in [False,True]]
    sub.append([a['ok'],b['ok'],(a['lag']==None)!=(b['lag']==None),a['ok']*b['ok']])
 report['swap'][m]=np.sum(sub,axis=0).tolist()
 report['directions'][m]={str(w):np.sum([z for z,e in zip(sub,pairs) if e['want']==w],axis=0).tolist() for w in (False,True)}
report['gold']={e['b']:[e['alt'],prob(normal(e['b'])),prob(normal(e['b']+' The destination is Tokyo.'))] for e in pairs}
for m in ['I0','Dual','I640','I1280']:
 for d in [0,2]:
    rr=[run(e,m,d,pick[m]) for e in eps if e['g']=='mix']
    report[m+str(d)]=stats(rr)
report['delay_ci']={}
for m in ['I0','I640','I1280']:
 for k in ['hit','joint','leak']:
    x=np.array([run(e,'Dual',2,.65)[k]-run(e,m,2,.65)[k] for e in eps if e['g']=='mix']).reshape(24,9)
    report['delay_ci'][m+k]=np.round(np.percentile(x.mean(1)[ix].mean(1)*100,[2.5,97.5]),2).tolist()
savejson(D/'diagnostics.json',report)
print(report['swap'],report['gold'],report['delay_ci'])
for g,r in list(report.items())[:5]:print(g,r['requests'],r['available'],r['missing'],[(m,r[m]['cities'],r[m]['joint_n']) for m in ['I0','Dual','All']])
