"""Secondary paired endpoint and serial service replay using archived costs."""
from capture import *
import csv
rr=list(csv.DictReader(open(D/'episodes.csv')))
idx={(r['key'],r['method'],int(r['delay'])):r for r in rr}
eps=[e for e in readjson(D/'manifest.json') if e['g']=='mix']
data={}
for d in [0,640]:
 for overlap in [False,True]:
    sample=[e for e in eps if not overlap or e['o']==-.64]
    def safe(m):
        return np.array([int(idx[e['key'],m,d]['joint'])*(1-int(idx[e['key'],m,d]['leak'])) for e in sample])
    result={}
    for m in ['I0','I640','Dual','Dual5']:
        diff=safe('Dual')-safe(m)
        result[m]=[int(safe(m).sum()),int((diff>0).sum()),int((diff<0).sum())]
    data[str(d)+'_'+str(overlap)]=result
costs=[]
for e in eps:
 if not e['want']:continue
 r=idx[e['key'],'I0',0]
 if not r['lag']:costs.append([0,0,0]);continue
 tick=e['end']+float(r['lag'])
 t=0
 for at,_,_,_,cost in readjson(D/'traces'/(e['key']+'.json')):
    t=max(t,at)+cost
    if abs(at-tick)<.0001:break
 else:raise ValueError(e['key'])
 costs.append([int(r['ok']),int(t+.08<=e['end']+1.5),t-tick])
data['queue']=np.sum(costs,axis=0)[:2].tolist()
data['median_extra']=float(np.median([v for _,_,v in costs if v]))
print(data)
savejson(D/'stress.json',data)
