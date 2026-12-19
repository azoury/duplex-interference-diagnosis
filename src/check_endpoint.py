"""Independent checks of release counts and replay summaries."""
from capture import *
E=ROOT/'results/endpoint'
data=readjson(E/'endpoint_summary.json')
for m,report in data.items():
 rows=readjson(E/(m+'.json'))
 assert len(rows)==192
 for group,gaps in [('human',[None,-.16,0,.32,.8]),('synthetic',[None,-.64,0,.32])]:
    for i,g in enumerate(gaps):
        subset=[r for r in rows if r['group']==group and r['gap']==g]
        assert len(set(r['id'] for r in subset))==len(subset)
        assert all(t>=.64 for r in subset for t,_ in r['finals'])
        a=sum(any(t<=r['end']+1.42 for t,h in r['finals']) for r in subset)
        b=sum(any(t<=r['end']+1.42 and r['word'] in h.split() for t,h in r['finals']) for r in subset)
        assert [a,b]==report[group][i][:2]
x=readjson(E/'jitter_counts.json');y=readjson(E/'jitter.json')
for m,rr in x.items():
 a=np.array(rr);assert a.shape==(216,4)
 assert (a[:,3]<=a[:,1]).all() and (a[:,3]<=a[:,0]).all()
 assert (a[:,3]+a[:,2]<=10).all()
 assert np.allclose(a.mean(0)*10,y[m][0],atol=.0051)
 assert np.allclose(a[::3].mean(0)*10,y[m][1],atol=.0051)
print('PASS: 768 decoder cases and',216*10*len(x),'policy-schedule cases')
