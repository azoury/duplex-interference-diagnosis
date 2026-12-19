"""Two known users, reciprocal roles, no training on these clips."""
from experiment import *
import zipfile,io,collections
from vosk import Model,KaldiRecognizer,SetLogLevel
SetLogLevel(-1)
z=zipfile.ZipFile('assets/commands.zip')
d=collections.defaultdict(dict)
for n in sorted(z.namelist()):
 if n.startswith('mini_speech_commands/') and n.endswith('.wav'):
    d[n.split('/')[2].split('_')[0]][n.split('/')[1]]=n
def wav(n):
 x,s=sf.read(io.BytesIO(z.read(n)),dtype='float32');assert s==16000
 a=np.where(abs(x)>.05*max(abs(x)))[0]
 x=x[a[0]:a[-1]+1]
 return x*.055/rms(x)
sp=Speaker();model=Model('assets/vosk-model-small-en-us-0.15')
ids=sorted(i for i in d if len(d[i])==8)[:64];assert len(ids)==64
reg={i:sp.embed(np.concatenate([wav(d[i][w]) for w in ['left','right','yes','no','up','down']])) for i in ids}
import sys
extra='--go-first' in sys.argv
tail='--tail' in sys.argv
offset='--offset' in sys.argv
if tail:
    original=readjson('results/field/joint_events.json')+readjson('results/field/reverse_events.json')
out=[]
for k in range(32):
 for i,j in [ids[2*k:2*k+2],ids[2*k:2*k+2][::-1]]:
    a=wav(d[i]['stop']);b=wav(d[j]['go'])
    for delay in ([-3200,3200,-9600,9600] if offset else [-6400,0,6400] if tail else [-6400] if extra else [0,6400]):
        u=max(0,-delay);v=max(0,delay)
        x=np.zeros(max(u+len(a),len(b)+v)+32000,np.float32)
        x[u:u+len(a)]+=a;x[v:v+len(b)]+=b
        x*=.97/max(.97,max(abs(x)))
        if tail:
            r=next(e for e in original if e['target']==i and e['delay']==delay)
            t=r['time']
            if t:
                out.append(dict(target=i,delay=delay,tail=[float(sp.embed(x[max(0,t-l):t])@(reg[i]-reg[j])) for l in (6400,10240,12800)]))
            continue
        rec=KaldiRecognizer(model,16000)
        t=None
        for l in range(0,len(x),2560):
            y=x[l:l+2560]
            done=rec.AcceptWaveform((y*32767).astype('<i2').tobytes())
            if 'stop' in (json.loads(rec.Result()).get('text','') if done else json.loads(rec.PartialResult()).get('partial','')).split():
                t=l+len(y);break
        def score(seg):return float(sp.embed(seg)@(reg[i]-reg[j]))
        if offset:
            out.append(dict(pair=k,target=i,delay=delay,end=u+len(a),time=t,whole=score(x[:t]) if t else None,first=score(x[:min(6400,t)]) if t else None,tail=score(x[max(0,t-10240):t]) if t else None))
            continue
        out.append(dict(pair=k,target=i,foil=j,delay=delay,end=u+len(a),time=t,whole=score(x[:t]) if t else None,first=score(x[:min(6400,t)]) if t else None,oracle=score(x[u:u+len(a)]),clean=score(a)))
 print(k,flush=True)
savejson('results/field/offset_events.json' if offset else 'results/field/tail_events.json' if tail else 'results/field/reverse_events.json' if extra else 'results/field/joint_events.json',out)
