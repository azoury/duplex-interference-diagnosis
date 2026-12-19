from experiment import *
from fetch_field import root
import multiprocessing as mp,random
import sys
pad='--pad' in sys.argv
def init():
 global model
 from vosk import Model,SetLogLevel
 SetLogLevel(-1);model=Model(str(ROOT/'assets/vosk-model-small-en-us-0.15'))
def decode(r):
 from vosk import KaldiRecognizer
 p=root/('sid_'+r['audio']);dest=root/('padded' if pad else 'decode')/(p.stem+'.json')
 if dest.exists() or not p.exists():return
 x,s=sf.read(p,dtype='float32')
 if s!=16000:x=resample_poly(x,16000//math.gcd(s,16000),s//math.gcd(s,16000))
 rec=KaldiRecognizer(model,16000);out=[];prev=[]
 starts=list(range(0,len(x),2560))
 if pad:
    starts+=list(range(len(x),len(x)+15360,2560));x=np.pad(x,(0,15360))
 for l,j in enumerate(starts):
    y=x[j:starts[l+1] if l+1<len(starts) else len(x)]
    done=rec.AcceptWaveform((np.clip(y,-1,1)*32767).astype('<i2').tobytes())
    if done:prev+=json.loads(rec.Result()).get('text','').split();part=[]
    else:part=json.loads(rec.PartialResult()).get('partial','').split()
    out.append([round((j+len(y))/16000,4),round(rms(y),5),' '.join(prev+part),len(prev)])
 savejson(dest,dict(id=r['audio'],frames=out))
if __name__=='__main__':
 rows=[json.loads(l) for l in (root/'labels.jsonl').read_text(encoding='utf8').splitlines()]
 random.Random(71).shuffle(rows)
 if pad:rows=[r for r in rows if r['total_nonbreak']]+[r for r in rows if not r['total_nonbreak']][:128]
 with mp.Pool(4,init) as pool:
    for i,_ in enumerate(pool.imap_unordered(decode,rows)):
        if i%100==0:print(i,flush=True)

