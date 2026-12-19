"""Predeclared supplementary human-read interference check; no retuning."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from experiment import *

main=readjson(ROOT/'data/episodes.json');byid={e['episode_id']:e for e in main}
sources=readjson(ROOT/'assets/read_speech/manifest.json');episodes=[]
selected=[e for e in main if e['split']=='test' and e['condition']=='sir_0' and not e['swap'] and e['script_id'].endswith('_0')]
for i,e in enumerate(selected):
    clean=byid[e['episode_id'].removesuffix('sir_0')+'clean']
    target=sf.read(ROOT/clean['audio'],dtype='float32')[0]
    source=sources[i%len(sources)];noise,rate=sf.read(ROOT/source['file'],dtype='float32')
    if rate!=SR:noise=resample_poly(noise,SR//math.gcd(rate,SR),rate//math.gcd(rate,SR))
    other_onset=byid[e['episode_id']+'_swap']['onset']
    onset_sample=int(other_onset*SR)
    noise=noise[:max(1,len(target)-onset_sample-int(.32*SR))]
    noise=noise*.055/max(rms(noise),1e-6)
    for sir in [-5,0,5]:
        other=np.zeros_like(target);other[onset_sample:onset_sample+len(noise)]=noise*10**(-sir/20)
        mixture=target+other; mixture*=min(1.,.97/max(np.max(np.abs(mixture)),1e-6))
        eid=e['episode_id']+'_human_'+str(sir);path=ROOT/'data/mixtures'/(eid+'.wav');sf.write(path,mixture,SR,subtype='PCM_16')
        ep=dict(e);ep.update(episode_id=eid,audio_key=eid,audio=path.relative_to(ROOT).as_posix(),split='external',condition='human_'+str(sir),human_reader=source['reader'],human_utterance=source['utterance'],duration=len(mixture)/SR)
        episodes.append(ep)
savejson(ROOT/'data/external_episodes.json',episodes)
print('EXTERNAL_PREPARED',len(episodes),flush=True)
features(manifest='data/external_episodes.json')
config=readjson(ROOT/'results/config.json');tau=config['thresholds']['speaker_threshold'];pt=config['thresholds']['policy_threshold'];policy=train_policy();rows=[]
for ep in episodes:
    frames=readjson(ROOT/'results/features'/(ep['audio_key']+'.json'))['frames']
    for content,name in [('ungated','vad'),('ungated','lexical'),('speaker','lexical'),('speaker','learned'),('prefix_reference','learned')]:
        rows.append(simulate(ep,frames,tau,content,name,policy,pt))
savejson(ROOT/'results/external_results.json',rows)
from analyze import LABELS,mean,ci
summary=[]
for pair in [('ungated','vad'),('ungated','lexical'),('speaker','lexical'),('speaker','learned'),('prefix_reference','learned')]:
    rr=[r for r in rows if (r['content'],r['policy'])==pair]
    summary.append(dict(system=LABELS[pair],n=len(rr),scripts=len(set(r['script_id'] for r in rr)),action=mean(rr,'action_success'),action_ci=ci(rr,'action_success'),yield_success=mean([r for r in rr if r['expected_yield']],'action_success'),false_stop=mean([r for r in rr if not r['expected_yield']],'false_stop'),slot=mean(rr,'slot_correct')))
savejson(ROOT/'results/external_summary.json',summary)
print(json.dumps(summary,indent=2),flush=True)
