"""AMI identity swap probe. No dialogue intent inferred from speaking time."""
from experiment import *
from ami_fetch import meetings,root
import zipfile,xml.etree.ElementTree as ET,sys
F=ROOT/'results/field';F.mkdir(exist_ok=True)
def samples(m):
 p=root/(m+'.Mix-Headset.wav')
 assert int.from_bytes(p.open('rb').read(8)[4:8],'little')+8<=p.stat().st_size
 x,s=sf.read(root/(m+'.Mix-Headset.wav'),dtype='float32')
 assert s==16000 and x.ndim==1
 z=zipfile.ZipFile(root/'ami_manual.zip')
 speakers=next(e for e in ET.fromstring(z.read('corpusResources/meetings.xml')) if e.get('observation')==m)
 ids={e.get('nxt_agent'):e.get('global_name') for e in speakers}
 if set(ids)!=set('ABCD'):
    print(m,'incompatible roster',sorted(ids));return
 mask=np.zeros((4,len(x)//160),bool)
 for i,k in enumerate('ABCD'):
    for w in ET.fromstring(z.read('words/'+m+'.'+k+'.words.xml')):
        if w.tag=='w' and w.get('starttime') and w.get('endtime') and not w.get('punc'):
            mask[i,round(float(w.get('starttime'))*100):round(float(w.get('endtime'))*100)]=True
 assert np.where(mask.any(0))[0][-1]>.75*mask.shape[1]
 cut=mask.shape[1]//3
 rng=np.random.default_rng(738)
 reg=[]
 for i in range(4):
    a=[j for j in range(0,cut-120,120) if mask[i,j:j+120].sum()>=65 and mask[:,j:j+120].sum()==mask[i,j:j+120].sum()]
    reg.append(a[:5])
 print(m,[len(a) for a in reg],flush=True)
 if min(map(len,reg))<1:return
 bins={'alone':[],'transition':[],'overlap':[]}
 for j in range(cut+160,mask.shape[1]-160,160):
    seg=mask[:,j:j+160];dur=seg.sum(1);i,k=dur.argsort()[::-1][:2]
    if dur[i]<70 or dur[i]-dur[k]<20:continue
    if dur[k]==0:k=rng.choice([v for v in range(4) if v!=i]);kind='alone'
    elif dur[k]>=15:kind='overlap' if (seg[i]&seg[k]).sum()>=10 else 'transition'
    else:continue
    bins[kind].append(dict(tick=j,kind=kind,winner=int(i),foil=int(k),dur=dur.tolist()))
 events=[]
 for b in bins.values():
    rng.shuffle(b);events+=b[:40]
 return x,dict(meeting=m,ids=ids,enroll=reg,events=events)
if __name__=='__main__':
 sp=Speaker()
 for m in meetings:
    path=F/(m+'.json')
    if path.exists() and '--refresh' not in sys.argv:continue
    d=samples(m)
    if not d:continue
    x,r=d
    refs=np.stack([unit(np.mean([sp.embed(x[j*160:(j+120)*160]) for j in a],axis=0)) for a in r['enroll']])
    for e in r['events']:
        j=e['tick']*160;e['scores']=(refs@sp.embed(x[j:j+25600])).tolist()
    savejson(path,r);print('saved',m,len(r['events']),flush=True)
