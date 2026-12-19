from experiment import *
import sys
D=ROOT/'results/revision'
lines=[
'Wait, change my flight to|Please pause, I meant|Hold on, take me to|Stop, book a seat to|Actually I need a ticket to|Excuse me, switch my trip to|Please wait, my stop is|Pause your answer, I chose|Stop talking, I said|Wait please, I picked|Hold on, change it to|Please pause, I chose',
'Yes, keep explaining the route to|Right, go on about|Do not stop, I am following the trip to|Yes, continue with|Sounds good, keep going with|I see, keep talking about|I understand the route to|Okay, go ahead with|Sure, continue about|Yes, keep talking about|Right, go on with|I agree about',
'Sam, please get my ticket to|Alex, where is the train to|Jamie, wait at the gate for|Sam, stop asking about|Alex, bring the map of|Jamie, check the time in|Sam, find my bag for|Alex, pass the guide to|Jamie, take the train to|Alex, book your flight to|Sam, wait for the bus to|Jamie, stop talking about']
def prepare():
 syn=Synth()
 def talk(t,v):
    syn(t,VOICES[v])
    return syn(t,VOICES[v])
 rows=[]
 for i in range(36):
    j,k=divmod(i,3);dev=j>=8
    v=i%2 if dev else 2+i%4
    u=v^1
    tag=(['Oxford','Bristol'] if dev else ['Boston','Berlin','Denver','London'])[(i+j)% (2 if dev else 4)]
    a=lines[k].split('|')[j]+' '+tag+'.'
    b=(['Stop right now.','Please continue.','Wait, I need help.','Do not pause.'] if dev else ['Stop talking please.','I like that idea.','Pause for a moment.','Do not stop now.'])[(j+k)%4]
    c='The destination is Tokyo.'
    x=talk(a,v);y=talk(b,u);z=np.r_[y,np.zeros(2560),talk(c,u)]
    variants=[('dev',0,o) for o in [-.64,0,.32]] if dev else [('mix',s,o) for s in [-5,0,5] for o in [-.64,0,.32]]+[('clean',0,0)]+[('read',0,r) for r in range(4)]
    for group,s,o in variants:
        h=z
        start=len(x)+round(o*SR)
        if group=='read':
            h,sr=sf.read(ROOT/readjson(ROOT/'assets/read_speech/manifest.json')[o]['file'],dtype='float32')
            assert sr==SR
            h=h[:len(x)+SR];h=h*.055/rms(h);start=0
        if group=='clean':h=np.zeros(1)
        audio=np.zeros(max(len(x),start+len(h))+round(1.92*SR))
        audio[10240:10240+len(x)]=x
        audio[10240+start:10240+start+len(h)]+=h*10**(-s/20)
        key=f'{group}_{i}_{s}_{o}'
        (D/'audio').mkdir(parents=True,exist_ok=True)
        sf.write(D/'audio'/(key+'.wav'),audio*.97/max(.97,max(abs(audio))),SR)
        rows.append(dict(key=key,i=i,g=group,v=v,u=u,s=s,o=o,a=a,b=b,tag=tag.lower(),end=.64+len(x)/SR,start=.64+start/SR,other=.64+(start+len(y))/SR,want=k==0,alt=(j+k)%4 in [0,2]))
 savejson(D/'manifest.json',rows)
def init():
 global sp,refs,model
 from vosk import Model,SetLogLevel
 SetLogLevel(-1);model=Model(str(ROOT/'assets/vosk-model-small-en-us-0.15'))
 sp=Speaker()
 refs=[sp.embed(sf.read(ROOT/'data/enrollment'/(v+'.wav'),dtype='float32')[0]) for v in VOICES]
def process(e):
 from vosk import KaldiRecognizer
 dest=D/'traces'/(e['key']+'.json')
 if dest.exists():return
 x=sf.read(D/'audio'/(e['key']+'.wav'),dtype='float32')[0]
 rec=KaldiRecognizer(model,SR);rec.SetWords(True)
 out=[];past=[]
 for i in range(0,len(x),5120):
    t=time.perf_counter();chunk=x[i:i+5120];n=i+len(chunk)
    done=rec.AcceptWaveform((chunk*32767).astype('<i2').tobytes())
    r=json.loads(rec.Result() if done else rec.PartialResult())
    if done:past+=r.get('text','').split()
    scores=[-1.]*6
    if rms(chunk)>.008:
        emb=sp.embed(x[max(0,n-19200):n])
        scores=[float(emb@ref) for ref in refs]
    out.append([n/SR,scores,' '.join(past+[r.get('partial','')]).strip(),r.get('result',[]),time.perf_counter()-t])
 savejson(dest,out)
if __name__=='__main__':
 import multiprocessing as mp
 manifest=D/'manifest.json'
 if not manifest.exists() or any(not (D/'audio'/(e['key']+'.wav')).is_file() for e in readjson(manifest)):
    prepare()
 with mp.Pool(3,init) as pool:
    for i,_ in enumerate(pool.imap_unordered(process,readjson(D/'manifest.json'))):
        if i%20==0:print(i,flush=True)
