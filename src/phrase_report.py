from endpoint import *
out={}
for m in ['default','short']:
 rows=readjson(E/('phrases_'+m+'.json'))
 assert len(rows)==80
 for g in [.1,.55]:
    sample=[e for e in rows if e['gap']==g]
    for only in [False,True]:
        res=dict(hit=0,early=0,late=0,missing=0,false=0,split=0)
        for e in sample:
            if any(done and h and t<e['start'] for t,done,h in e['trace']):res['split']+=1
            cmd=next((t for t,done,h in e['trace'] if (done or not only) and 'stop' in h.split()),None)
            if e['tail']=='yes':res['false']+=cmd!=None
            else:res['missing' if cmd==None else 'early' if cmd<e['start'] else 'late' if cmd+.08>e['end']+1.5 else 'hit']+=1
        assert sum(res[k] for k in ['hit','early','late','missing'])==20
        out[m+str(g)+str(only)]=res
es=[e for e in readjson(D/'manifest.json') if e['g']=='mix' and not e['want'] and e['b']=='Stop talking please.']
fr=[readjson(D/'traces'/(e['key']+'.json')) for e in es]
out['competing']=[len(fr),sum(any('stop' in f[2].split() for f in fs) for fs in fr),sum(any(w['word']=='stop' for f in fs for w in f[3]) for fs in fr)]
print(out)
savejson(E/'phrase_summary.json',out)
