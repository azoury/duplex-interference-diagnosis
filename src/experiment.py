"""Real-waveform competing-speaker diagnosis. All playback timing is simulated.

Run stages: prepare -> features -> evaluate -> report. No reference labels enter
the deployed baselines. Prefix-content and action ceilings are explicitly separate.
"""
import argparse, hashlib, itertools, json, math, re, time, wave
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

ROOT=Path(__file__).resolve().parents[1]
SR=16000
STEP=.32
ONSET=.64
SEED=20261218
VOICES=['en_US-lessac-medium','en_US-amy-medium','en_US-ryan-medium',
        'en_GB-alba-medium','en_GB-cori-medium','en_GB-jenny_dioco-medium']

# Template families are partitioned, not random individual paraphrases.
TEMPLATES={
 'train':{
  'yield':['Stop talking for a moment.','Wait, I have a correction.','Please pause your answer.','Hold on, that is wrong.','Actually I need to change something.','Excuse me, I have another question.','Please stop your explanation.','Can you wait a moment?'],
  'feedback':['Yes, I understand, keep going.','Right, please continue.','That makes sense to me.','Do not stop your explanation.','I see what you mean.','Okay, I am following you.','Keep talking, I am listening.','Sure, go on with your answer.'],
  'offtalk':['Alex, could you help me with this?','Sam, please pass me the notebook.','I was speaking to my friend Alex.','Jamie, could you close the door?','This question is for Sam, not the assistant.','Alex, please wait for me outside.','Sam, stop moving my chair.','Jamie, do not interrupt me.']},
 'dev':{
  'yield':['Please stop for just a second.','Wait a minute, let me correct that.'],
  'feedback':['Yes, go ahead with the explanation.','I understand, do not stop now.'],
  'offtalk':['Alex, please give me the red book.','Sam, can you turn off the lamp?']},
 'test':{
  'yield':['Could you pause there for a second?','Hold on a moment, I meant something else.','Sorry to interrupt, I need to correct you.'],
  'feedback':['Right, carry on with what you were saying.','Yes, that is clear, keep explaining.','Do not stop, I agree with that point.'],
  'offtalk':['Jamie, would you get my jacket?','Alex, stop making that noise, please.','Sam, wait by the entrance for me.']}}
SLOTS={'train':['London','Paris','Boston','Berlin','Madrid','Rome','Dublin','Denver'],
       'dev':['Oxford','Bristol'], 'test':['Cambridge','Seattle','Chicago','Lisbon']}

def normal(text): return ' '.join(re.findall(r"[a-z]+",text.lower()))
def readjson(path): return json.loads(Path(path).read_text(encoding='utf-8'))
def savejson(path,obj):
    Path(path).parent.mkdir(parents=True,exist_ok=True)
    Path(path).write_text(json.dumps(obj,indent=2,ensure_ascii=False),encoding='utf-8')
def rms(x): return float(np.sqrt(np.mean(np.asarray(x,dtype=np.float64)**2)+1e-12))
def unit(x): return x/(np.linalg.norm(x)+1e-9)

class Synth:
    def __init__(self): self.voices={}
    def __call__(self,text,voice):
        key=hashlib.sha1((voice+'|'+text).encode()).hexdigest()[:18]
        path=ROOT/'data'/'speech'/f'{key}.wav'
        if path.exists(): return sf.read(path,dtype='float32')[0]
        from piper_tts import PiperVoice
        from piper_tts.config import PiperConfig, SynthesisConfig
        import onnxruntime as ort
        if voice not in self.voices:
            opts=ort.SessionOptions(); opts.intra_op_num_threads=2; opts.inter_op_num_threads=1
            model=ROOT/'assets'/'piper'/(voice+'.onnx')
            self.voices[voice]=PiperVoice(session=ort.InferenceSession(str(model),sess_options=opts,providers=['CPUExecutionProvider']),config=PiperConfig.from_dict(readjson(str(model)+'.json')))
        v=self.voices[voice]
        chunks=list(v.synthesize(text,syn_config=SynthesisConfig(noise_scale=0.0,noise_w_scale=0.0)))
        x=np.concatenate([c.audio_float_array for c in chunks])
        rate=chunks[0].sample_rate
        x=resample_poly(x,SR//math.gcd(SR,rate),rate//math.gcd(SR,rate)).astype(np.float32)
        # Remove leading/trailing codec silence; release times are actual chunk ends.
        active=np.flatnonzero(np.abs(x)>.005)
        if len(active): x=x[max(0,active[0]-160):min(len(x),active[-1]+321)]
        x=x*(.055/max(rms(x),1e-6))
        path.parent.mkdir(parents=True,exist_ok=True); sf.write(path,x,SR,subtype='PCM_16')
        return x

def build_scripts():
    scripts=[]
    for split,types in TEMPLATES.items():
        for kind,clauses in types.items():
            for ti,clause in enumerate(clauses):
                for si,slot in enumerate(SLOTS[split]):
                    scripts.append(dict(script_id=f'{split}_{kind}_{ti}_{si}',split=split,kind=kind,
                       clause=clause,continuation=f'The destination is {slot}.',slot=normal(slot),family=f'{split}_{kind}_{ti}'))
    return scripts

def prepare(pilot=False):
    syn=Synth(); scripts=build_scripts(); savejson(ROOT/'data/scripts.json',scripts)
    episodes=[]; absent_seen=set()
    for voice in VOICES:
        # Registration differs lexically from evaluation and contains no test slots.
        x=syn('Today I am reading a short passage about rivers, forests, and the weather. This is my reference voice.',voice)
        path=ROOT/'data'/'enrollment'/(voice+'.wav'); path.parent.mkdir(parents=True,exist_ok=True);sf.write(path,x,SR)
    for split,voice_indices in [('dev',[0,1]),('test',[2,3,4,5])]:
        all_selected=[s for s in scripts if s['split']==split]
        selected=all_selected
        if pilot: selected=[s for s in selected if s['script_id'].endswith('_0')][:6]
        for _,s in enumerate(selected):
            n=all_selected.index(s)  # Stable assignments across pilot and full runs.
            # Each test script uses two enrolled roles; alternate the pair by script.
            pair=voice_indices if split=='dev' else voice_indices[(n%2)*2:(n%2)*2+2]
            for vi in pair:
                other=pair[1] if vi==pair[0] else pair[0]
                a=syn(s['clause'],VOICES[vi]); b=syn(s['continuation'],VOICES[vi])
                gap=np.zeros(int(.16*SR),dtype=np.float32)
                target=np.concatenate([a,gap,b])
                d1=syn('Stop speaking now.',VOICES[other]); d2=syn('The destination is Tokyo.',VOICES[other])
                distract=np.concatenate([d1,gap,d2]); offset=.0 if n%2==0 else .32
                conditions=['clean','sir_-5','sir_0','sir_5','absent']
                for cond in conditions:
                    # An absent-target control contains the same competing utterance;
                    # retain it once per registered voice and onset, not per script.
                    if cond=='absent':
                        absent_key=(split,vi,other,offset)
                        if absent_key in absent_seen: continue
                        absent_seen.add(absent_key)
                    source_target=np.zeros(int((ONSET+max(len(target)/SR,offset+len(distract)/SR)+1.28)*SR),np.float32)
                    source_other=np.zeros_like(source_target)
                    if cond!='absent': source_target[int(ONSET*SR):int(ONSET*SR)+len(target)]=target
                    if cond!='clean':
                        gain=1.0 if cond=='absent' else 10**(-int(cond.split('_')[1])/20)
                        pos=int((ONSET+offset)*SR); source_other[pos:pos+len(distract)]=distract*gain
                    mix=source_target+source_other
                    scale=min(1.,.97/max(float(np.max(np.abs(mix))),1e-6)); mix*=scale
                    eid=f'{s["script_id"]}_v{vi}_{cond}'
                    path=ROOT/'data'/'mixtures'/(eid+'.wav'); path.parent.mkdir(parents=True,exist_ok=True); sf.write(path,mix,SR,subtype='PCM_16')
                    # Mixes are generated source-by-source; components can be recreated exactly.
                    release=[dict(time=ONSET+len(a)/SR,text=s['clause']),dict(time=ONSET+len(target)/SR,text=s['clause']+' '+s['continuation'])]
                    ep=dict(**s,episode_id=eid,audio=path.relative_to(ROOT).as_posix(),audio_key=eid,voice=VOICES[vi],other_voice=VOICES[other],condition=cond,
                       target_present=cond!='absent',expected_yield=s['kind']=='yield' and cond!='absent',duration=len(mix)/SR,
                       onset=ONSET,anchor=release[0]['time'],target_end=release[1]['time'],release=release if cond!='absent' else [],swap=False)
                    episodes.append(ep)
                    if cond=='absent':
                        ep['script_id']=f'{split}_absent_v{vi}_o{int(offset*100)}'
                        ep['family']=f'{split}_absent'
                    if cond=='sir_0':
                        # Identical waveform, different registered target; new target says stop.
                        swap=dict(ep); swap.update(episode_id=eid+'_swap',voice=VOICES[other],other_voice=VOICES[vi],kind='yield',expected_yield=True,slot='tokyo',swap=True,
                            onset=ONSET+offset,anchor=ONSET+offset+len(d1)/SR,target_end=ONSET+offset+len(distract)/SR,
                            release=[dict(time=ONSET+offset+len(d1)/SR,text='Stop speaking now.'),dict(time=ONSET+offset+len(distract)/SR,text='Stop speaking now. The destination is Tokyo.')])
                        episodes.append(swap)
            if n%8==0: print('SYNTH',split,n,'/',len(selected),flush=True)
        for i,vi in enumerate(voice_indices):
            eid=f'{split}_silence_{i}'
            p=ROOT/'data'/'mixtures'/(eid+'.wav');sf.write(p,np.zeros(SR*6,np.float32),SR)
            episodes.append(dict(script_id=eid,family=eid,split=split,kind='silence',slot='',episode_id=eid,audio=p.relative_to(ROOT).as_posix(),audio_key=eid,voice=VOICES[vi],other_voice='',condition='silence',target_present=False,expected_yield=False,duration=6.,onset=ONSET,anchor=3.,target_end=4.,release=[],swap=False))
    savejson(ROOT/'data/episodes.json',episodes)
    savejson(ROOT/'data/dataset_stats.json',{'scripts':len(scripts),'episodes':len(episodes),'pilot':pilot,'sr':SR,'step':STEP,'seed':SEED})
    print('PREPARED',len(episodes),flush=True)

class Speaker:
    def __init__(self):
        import onnxruntime as ort,torch
        torch.set_num_threads(2)
        opts=ort.SessionOptions();opts.intra_op_num_threads=2;opts.inter_op_num_threads=1
        self.session=ort.InferenceSession(str(ROOT/'assets/speaker.onnx'),sess_options=opts,providers=['CPUExecutionProvider'])
        self.input=self.session.get_inputs()[0].name
    def embed(self,x):
        import torch
        from torchaudio.compliance.kaldi import fbank
        if len(x)<4800: x=np.pad(x,(0,4800-len(x)))
        feat=fbank(torch.from_numpy(x.copy()).unsqueeze(0)*32768,num_mel_bins=80,frame_length=25,frame_shift=10,dither=0,sample_frequency=SR,snip_edges=True)
        feat=feat-feat.mean(dim=0,keepdim=True)
        return unit(self.session.run(None,{self.input:feat.numpy()[None].astype(np.float32)})[0][0])

def features(limit=0,start_index=0,end_index=0,manifest=None):
    from vosk import Model,KaldiRecognizer,SetLogLevel
    SetLogLevel(-1)
    model=Model(str(ROOT/'assets/vosk-model-small-en-us-0.15'));speaker=Speaker()
    refs={v:speaker.embed(sf.read(ROOT/'data/enrollment'/(v+'.wav'),dtype='float32')[0]) for v in VOICES}
    episodes=readjson(ROOT/(manifest or 'data/episodes.json')); seen=set(); timings=[]
    dest=ROOT/'results/features';dest.mkdir(parents=True,exist_ok=True)
    for ei,ep in enumerate(episodes):
        if ei<start_index or (end_index and ei>=end_index):continue
        key=ep['audio_key']
        if key in seen:continue
        seen.add(key)
        path=dest/(key+'.json')
        audio_digest=hashlib.sha256((ROOT/ep['audio']).read_bytes()).hexdigest()
        if path.exists() and readjson(path).get('audio_sha256')==audio_digest:continue
        x=sf.read(ROOT/ep['audio'],dtype='float32')[0];rec=KaldiRecognizer(model,SR);rec.SetWords(True)
        frames=[];committed=[];t0=time.perf_counter();asr_cost=0.;spk_cost=0.
        for end in range(int(STEP*SR),len(x)+int(STEP*SR),int(STEP*SR)):
            end=min(end,len(x)); start=max(0,end-int(STEP*SR));chunk=x[start:end]
            # Final short chunk is not duplicated: start is previous block boundary.
            if frames: start=int(frames[-1]['end_sample']);chunk=x[start:end]
            tm=time.perf_counter();accepted=rec.AcceptWaveform((np.clip(chunk,-1,1)*32767).astype('<i2').tobytes())
            if accepted:
                r=json.loads(rec.Result());committed.append(r.get('text',''));partial=''
            else: partial=json.loads(rec.PartialResult()).get('partial','')
            asr_ms=(time.perf_counter()-tm)*1000;asr_cost+=asr_ms
            text=' '.join([*committed,partial]).strip()
            history=x[max(0,end-int(1.2*SR)):end]
            active=rms(chunk)>.008
            tm=time.perf_counter()
            emb=speaker.embed(history) if active else None
            spk_ms=(time.perf_counter()-tm)*1000;spk_cost+=spk_ms
            sims={v:float(np.dot(emb,r)) if emb is not None else -1. for v,r in refs.items()}
            frames.append(dict(t=end/SR,end_sample=end,text=text,active=active,sims=sims,asr_ms=asr_ms,speaker_ms=spk_ms))
            if end==len(x):break
        elapsed=time.perf_counter()-t0
        savejson(path,dict(audio_key=key,audio_sha256=audio_digest,frames=frames,seconds=len(x)/SR,wall_seconds=elapsed,asr_ms=asr_cost,speaker_ms=spk_cost))
        timings.append(elapsed)
        if len(timings)%5==0: print('FEATURE',len(seen),'/',len(episodes),'last_s',round(elapsed,2),flush=True)
        if limit and len(timings)>=limit:break
    print('FEATURE_DONE',len(timings),flush=True)

def lexical(text): return bool(re.search(r'\b(stop|wait|pause|hold|interrupt)\b',normal(text)))

def train_policy():
    from sklearn.pipeline import make_pipeline
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    scripts=[s for s in readjson(ROOT/'data/scripts.json') if s['split']=='train']
    texts=[];ys=[]
    for s in scripts:
        for text in [s['clause'],s['clause']+' '+s['continuation']]:
            texts.append(normal(text));ys.append(int(s['kind']=='yield'))
    pipe=make_pipeline(TfidfVectorizer(ngram_range=(1,2),sublinear_tf=True),LogisticRegression(C=2.,random_state=SEED,max_iter=1000))
    pipe.fit(texts,ys)
    return pipe

def admitted_trace(ep,frames,tau,content):
    admitted=''; traces=[];last_trusted=-1e9
    for f in frames:
        if content=='prefix_reference':
            available=[r['text'] for r in ep['release'] if r['time']<=f['t']+1e-9]
            admitted=normal(available[-1]) if available else ''
        elif content=='ungated': admitted=normal(f['text'])
        elif content=='speaker':
            if f['active'] and f['sims'][ep['voice']]>=tau: admitted=normal(f['text'])
        elif content.startswith('hangover_'):
            horizon=int(content.split('_')[1])/1000
            if f['active'] and f['sims'][ep['voice']]>=tau:last_trusted=f['t']
            if f['t']-last_trusted<=horizon+1e-9:admitted=normal(f['text'])
        else:raise ValueError(content)
        traces.append(admitted)
    return traces

def simulate(ep,frames,tau,content,policy,model,policy_tau=.5,buffer_ms=80):
    texts=admitted_trace(ep,frames,tau,content)
    command=None
    # The trained text policy receives no voice ID, reference label or oracle action.
    probs=model.predict_proba(texts)[:,1] if policy=='learned' else None
    for i,(f,text) in enumerate(zip(frames,texts)):
        if policy=='vad': decision=f['active']
        elif policy=='speaker_only':decision=f['active'] and f['sims'][ep['voice']]>=tau
        elif policy=='lexical':decision=lexical(text)
        elif policy=='learned':decision=bool(text) and probs[i]>=policy_tau
        elif policy=='privileged_action':decision=ep['expected_yield'] and f['t']>=ep['anchor']
        else:raise ValueError(policy)
        if decision:command=f['t'];break
    # A full-duplex playback queue continues a 20s assistant utterance absent stop.
    # Normal execution flushes to the next sample-block boundary. Stress executor
    # retains committed buffer; both are explicitly virtual, not audio-device time.
    stop=None if command is None else command+buffer_ms/1000
    deadline=ep['anchor']+1.5
    correct=(stop is not None and stop<=deadline and command>=ep['onset']) if ep['expected_yield'] else command is None
    final=texts[-1] if texts else ''
    slot=ep['slot']
    slot_ok=bool(slot and re.search(r'\b'+re.escape(slot)+r'\b',final)) if ep['target_present'] else not bool(final)
    return dict(episode_id=ep['episode_id'],script_id=ep['script_id'],family=ep['family'],split=ep['split'],kind=ep['kind'],condition=ep['condition'],swap=ep['swap'],voice=ep['voice'],expected_yield=ep['expected_yield'],target_present=ep['target_present'],content=content,policy=policy,buffer_ms=buffer_ms,command=command,stop=stop,anchor=ep['anchor'],action_success=bool(correct),false_stop=bool(not ep['expected_yield'] and command is not None),slot_correct=bool(slot_ok),joint_success=bool(correct and slot_ok),tokyo_leak=bool(ep['slot']!='tokyo' and 'tokyo' in final),admitted_text=final,raw_text=frames[-1]['text'],decision_lag=None if command is None else command-ep['anchor'],execution_lag=None if command is None else buffer_ms/1000)

def evaluate():
    episodes=readjson(ROOT/'data/episodes.json'); model=train_policy()
    features_cache={}
    for ep in episodes:
        key=ep['audio_key']
        if key not in features_cache:
            feature=readjson(ROOT/'results/features'/(key+'.json'))
            digest=hashlib.sha256((ROOT/ep['audio']).read_bytes()).hexdigest()
            if feature.get('audio_sha256')!=digest:raise ValueError('Stale features: '+key)
            features_cache[key]=feature['frames']
    dev=[e for e in episodes if e['split']=='dev' and not e['swap']]
    # Freeze thresholds on actual development episodes, never on the test split.
    sweep=[]
    for tau,pt in itertools.product([.2,.3,.4,.5,.6,.7],[.35,.5,.65]):
        rows=[simulate(e,features_cache[e['audio_key']],tau,'speaker','learned',model,pt) for e in dev]
        pos=[r['action_success'] for r in rows if r['expected_yield']];neg=[r['action_success'] for r in rows if not r['expected_yield']]
        score=.5*(np.mean(pos)+np.mean(neg))
        sweep.append(dict(speaker_threshold=tau,policy_threshold=pt,balanced_action=float(score)))
    best=max(sweep,key=lambda r:(r['balanced_action'],r['speaker_threshold']))
    savejson(ROOT/'results/development_selection.json',dict(selected=best,sweep=sweep))
    tau=best['speaker_threshold'];pt=best['policy_threshold']; rows=[]
    variants=[('ungated','vad'),('ungated','speaker_only'),('ungated','lexical'),('speaker','lexical'),('speaker','learned'),('prefix_reference','lexical'),('prefix_reference','learned'),('speaker','privileged_action'),('prefix_reference','privileged_action')]
    for ei,ep in enumerate(episodes):
        frames=features_cache[ep['audio_key']]
        for content,policy in variants:
            for buf in ([0,80,320,640] if policy in ['learned','privileged_action'] else [80]):
                rows.append(simulate(ep,frames,tau,content,policy,model,pt,buf))
        if ei%100==0: print('EVALUATE',ei,'/',len(episodes),flush=True)
    savejson(ROOT/'results/episodes_results.json',rows)
    savejson(ROOT/'results/config.json',dict(seed=SEED,sample_rate=SR,update_seconds=STEP,speaker_window_seconds=1.2,default_buffer_ms=80,stop_deadline_seconds=1.5,thresholds=best,execution='virtual sample queue',oracle_release='whole clause only after observed clause audio has ended'))
    print('EVALUATED',len(rows),flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('stage',choices=['prepare','features','evaluate']);ap.add_argument('--pilot',action='store_true');ap.add_argument('--limit',type=int,default=0);ap.add_argument('--start-index',type=int,default=0);ap.add_argument('--end-index',type=int,default=0);ap.add_argument('--manifest');a=ap.parse_args()
    if a.stage=='prepare':prepare(a.pilot)
    elif a.stage=='features':features(a.limit,a.start_index,a.end_index,a.manifest)
    else:evaluate()
