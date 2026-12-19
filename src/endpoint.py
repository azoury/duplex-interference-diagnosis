"""Cross-decoder endpoint perturbation, CPU. No forced flush."""
from capture import *
import zipfile,io,shutil
E=ROOT/'results/endpoint'
def make():
 E.mkdir(exist_ok=True)
 path=ROOT/'assets/commands.zip'
 with zipfile.ZipFile(path) as z:
    def clips(w):return sorted(n for n in z.namelist() if n.startswith('mini_speech_commands/'+w+'/') and n.endswith('.wav') and '_nohash_' in n)
    def reader(n):return Path(n).name.split('_')[0]
    def load(n):
        x,s=sf.read(io.BytesIO(z.read(n)),dtype='float32');assert s==SR
        nz=np.where(abs(x)>.05*max(abs(x)))[0]
        x=x[nz[0]:nz[-1]+1]
        return x*.055/rms(x)
    stops=list({reader(n):n for n in clips('stop')}.values())[:32]
    assert len(stops)==32
    others=[[n for n in clips(w) if reader(n) not in set(map(reader,stops))] for w in ['go','right','yes']]
    cases=[]
    for i,n in enumerate(stops):
        a=load(n);names=[ls[i] for ls in others]
        b=np.concatenate([np.r_[load(f),np.zeros(800)] for f in names])
        for g in [None,-.16,0,.32,.8]:
            start=len(a)+int(SR*(g or 0))
            assert start>0
            x=np.zeros(10240+max(len(a),start+len(b))+32000)
            x[10240:10240+len(a)]=a
            if g!=None:x[10240+start:10240+start+len(b)]+=b
            cases.append((dict(id=i,source=n,other=names,gap=g,end=.64+len(a)/SR,word='stop',group='human'),x*.97/max(.97,max(abs(x)))))
 for e in readjson(D/'manifest.json'):
    if e['want'] and e['g'] in ['mix','clean'] and e['s']==0:
        cases.append((dict(id=e['i'],group='synthetic',gap=None if e['g']=='clean' else e['o'],end=e['end'],word=e['tag'],source=e['key']),sf.read(D/'audio'/(e['key']+'.wav'))[0]))
 for name,sec in [('short',.2),('long',1.1)]:
    src=ROOT/'assets/vosk-model-small-en-us-0.15'
    dest=ROOT/'assets'/('ep_'+name)
    shutil.copytree(src,dest,dirs_exist_ok=True)
    p=dest/'conf/model.conf'
    p.write_text(re.sub(r'min-trailing-silence=[.0-9]+','min-trailing-silence='+str(sec),p.read_text()))
 savejson(E/'inputs.json',dict(sha256=hashlib.sha256(path.read_bytes()).hexdigest(),cases=[e for e,x in cases]))
 return cases
def worker(args):
 name,cases=args
 from vosk import Model,KaldiRecognizer,SetLogLevel
 from pocketsphinx import Decoder,Endpointer
 SetLogLevel(-1)
 if name=='ps':dec=Decoder(loglevel='ERROR')
 else:model=Model(str(ROOT/'assets'/('vosk-model-small-en-us-0.15' if name=='default' else 'ep_'+name)))
 rows=[]
 for e,x in cases:
    raw=(np.clip(x,-1,1)*32767).astype('<i2').tobytes()
    finals=[];partial=None
    if name=='ps':
        ep=Endpointer();n=ep.frame_bytes;active=False
        for j in range(0,len(raw)-n+1,n):
            chunk=ep.process(raw[j:j+n])
            if chunk:
                if not active:dec.start_utt();active=True
                dec.process_raw(chunk,False,False)
            if active and not ep.in_speech:
                dec.end_utt();active=False
                hyp=dec.hyp()
                if hyp and hyp.hypstr.strip():finals.append([math.ceil((j+n)/10240)*.32,hyp.hypstr.strip()])
        if active:dec.end_utt()
    else:
        rec=KaldiRecognizer(model,SR)
        for j in range(0,len(raw),10240):
            t=min(j+10240,len(raw))/32000
            if rec.AcceptWaveform(raw[j:j+10240]):
                h=json.loads(rec.Result()).get('text','')
                if h:finals.append([t,h])
            else:h=json.loads(rec.PartialResult()).get('partial','')
            if partial==None and e['word'] in h.split():partial=t
    rows.append(dict(**e,finals=finals,partial=partial))
    if len(rows)%20==0:print(name,len(rows),flush=True)
 savejson(E/(name+'.json'),rows)
if __name__=='__main__':
 import multiprocessing as mp
 cases=make()
 with mp.Pool(4) as pool:pool.map(worker,[(m,cases) for m in ['default','short','long','ps']])

