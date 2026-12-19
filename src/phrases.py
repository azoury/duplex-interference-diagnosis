from endpoint import *
import multiprocessing as mp
def prepare_phrases():
 used={Path(p).name.split('_')[0] for e in readjson(E/'inputs.json')['cases'] if e['group']=='human' for p in [e['source'],*e['other']]}
 with zipfile.ZipFile(ROOT/'assets/commands.zip') as z:
    words=['go','right','stop','yes']
    clips={w:{Path(n).name.split('_')[0]:n for n in sorted(z.namelist()) if n.startswith('mini_speech_commands/'+w+'/') and n.endswith('.wav')} for w in words}
    ids=sorted(set.intersection(*(set(v) for v in clips.values()))-used)[:20]
    assert len(ids)==20
    def load(n):
        x,s=sf.read(io.BytesIO(z.read(n)),dtype='float32');assert s==SR
        nz=np.where(abs(x)>.05*max(abs(x)))[0];x=x[nz[0]:nz[-1]+1]
        return x*.055/rms(x)
    cases=[]
    for i,k in enumerate(ids):
        for gap in [.1,.55]:
            for tail in ['stop','yes']:
                paths=[clips[w][k] for w in ['go','right',tail]]
                a,b,c=map(load,paths)
                pre=np.r_[np.zeros(10240),a,np.zeros(1280),b,np.zeros(round(gap*SR))]
                x=np.r_[pre,c,np.zeros(32000)]
                cases.append((dict(id=k,source=paths,group='phrase',gap=gap,word='stop',tail=tail,start=len(pre)/SR,end=(len(pre)+len(c))/SR),x*.97/max(.97,max(abs(x)))))
 return cases
def run(args):
 name,cases=args
 from vosk import SetLogLevel,Model,KaldiRecognizer
 SetLogLevel(-1)
 model=Model(str(ROOT/'assets'/('vosk-model-small-en-us-0.15' if name=='default' else 'ep_short')))
 rows=[]
 for e,x in cases:
    rec=KaldiRecognizer(model,SR);out=[]
    for j in range(0,len(x),5120):
        y=x[j:j+5120];done=rec.AcceptWaveform((y*32767).astype('<i2').tobytes())
        r=json.loads(rec.Result() if done else rec.PartialResult())
        out.append([(j+len(y))/SR,bool(done),r.get('text',r.get('partial',''))])
    rows.append(dict(**e,trace=out))
 savejson(E/('phrases_'+name+'.json'),rows)
if __name__=='__main__':
 cases=prepare_phrases()
 with mp.Pool(4) as pool:pool.map(run,[(n,cases) for n in ['default','short']])

