"""Exploratory same-ASR timing intervention, declared after main results.

All horizons are reported; no test-based winner selection. Frozen primary
thresholds and scripts. Human-read subset is analysed separately.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from experiment import *
from analyze import mean,ci

config=readjson(ROOT/'results/config.json');tau=config['thresholds']['speaker_threshold'];pt=config['thresholds']['policy_threshold'];model=train_policy()
episodes=[e for e in readjson(ROOT/'data/episodes.json') if e['split']=='test' and not e['swap']]
external=ROOT/'data/external_episodes.json'
if external.exists():episodes+=readjson(external)
rows=[]
for e in episodes:
    feat=readjson(ROOT/'results/features'/(e['audio_key']+'.json'))
    if feat.get('audio_sha256')!=hashlib.sha256((ROOT/e['audio']).read_bytes()).hexdigest():raise ValueError('Stale feature '+e['audio_key'])
    frames=feat['frames']
    for horizon in [0,320,640,1280]:
        content='speaker' if horizon==0 else 'hangover_'+str(horizon)
        for policy in ['lexical','learned']:
            r=simulate(e,frames,tau,content,policy,model,pt)
            r['horizon_ms']=horizon;rows.append(r)
savejson(ROOT/'results/hangover_results.json',rows)
summary=[]
for split in ['test','external']:
    for policy in ['lexical','learned']:
        for horizon in [0,320,640,1280]:
            rr=[r for r in rows if r['split']==split and r['policy']==policy and r['horizon_ms']==horizon]
            present=[r for r in rr if r['target_present']]
            if not rr:continue
            base={r['episode_id']:r for r in rows if r['split']==split and r['policy']==policy and r['horizon_ms']==0}
            delta=[dict(script_id=r['script_id'],kind=r['kind'],condition=r['condition'],d=int(r['slot_correct'])-int(base[r['episode_id']]['slot_correct'])) for r in present]
            summary.append(dict(split=split,policy=policy,horizon_ms=horizon,n=len(rr),n_content=len(present),action=mean(rr,'action_success'),false_stop=mean([r for r in rr if not r['expected_yield']],'false_stop'),slot=mean(present,'slot_correct'),slot_delta=mean(delta,'d'),slot_delta_ci=ci(delta,'d')))
savejson(ROOT/'results/hangover_summary.json',summary)
print(json.dumps(summary,indent=2))
