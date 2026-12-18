"""Aggregate completed runs, paired clustered intervals, figures, and tables."""
import csv,json,time,collections
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from experiment import ROOT,readjson,savejson,normal

LABELS={('ungated','vad'):'VAD',('ungated','speaker_only'):'Speaker only',('ungated','lexical'):'Lexical only',('speaker','lexical'):'Speaker + lexical',('speaker','learned'):'Speaker + learned',('prefix_reference','lexical'):'Reference text + lexical',('prefix_reference','learned'):'Reference text + learned',('speaker','privileged_action'):'Privileged action ceiling',('prefix_reference','privileged_action'):'Both ceilings'}

def mean(rows,key):return float(np.mean([r[key] for r in rows])) if rows else None
def wer(ref,hyp):
    a=normal(ref).split();b=normal(hyp).split(); prev=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        row=[i]
        for j,y in enumerate(b,1):row.append(min(row[-1]+1,prev[j]+1,prev[j-1]+(x!=y)))
        prev=row
    return prev[-1],len(a)

def ci(rows,key,reps=2000):
    groups=collections.defaultdict(list);strata=collections.defaultdict(set)
    for r in rows:
        groups[r['script_id']].append(float(r[key]))
        stratum='control' if r.get('condition') in ['absent','silence'] else r['kind']
        strata[stratum].add(r['script_id'])
    keys=sorted(groups); rng=np.random.default_rng(20261218)
    vals=[]
    if not keys:return [None,None]
    keyindex={k:i for i,k in enumerate(keys)}
    bins=[np.array([keyindex[k] for k in sorted(ks)]) for _,ks in sorted(strata.items())]
    sums=np.array([sum(groups[k]) for k in keys]);counts=np.array([len(groups[k]) for k in keys])
    for _ in range(reps):
        ids=np.concatenate([rng.choice(ids,size=len(ids),replace=True) for ids in bins]);vals.append(float(sums[ids].sum()/counts[ids].sum()))
    return [float(x) for x in np.quantile(vals,[.025,.975])]

def main():
    rows=readjson(ROOT/'results/episodes_results.json');episodes=readjson(ROOT/'data/episodes.json');byid={e['episode_id']:e for e in episodes}
    test=[r for r in rows if r['split']=='test']; primary=[r for r in test if not r['swap'] and r['buffer_ms']==80]
    out=[]
    for (content,policy),label in LABELS.items():
        subset=[r for r in primary if r['content']==content and r['policy']==policy]
        if not subset:continue
        holds=[r for r in subset if not r['expected_yield']];yields=[r for r in subset if r['expected_yield']]
        present=[r for r in subset if r['target_present']]
        err=words=0
        for r in present:
            e=byid[r['episode_id']];ref=e['release'][-1]['text'];a,b=wer(ref,r['admitted_text']);err+=a;words+=b
        late=[r['decision_lag'] for r in yields if r['action_success'] and r['decision_lag'] is not None]
        out.append(dict(system=label,content=content,policy=policy,n=len(subset),n_yield=len(yields),n_hold=len(holds),n_content=len(present),scripts=len(set(r['script_id'] for r in subset)),action=mean(subset,'action_success'),action_ci=ci(subset,'action_success'),yield_success=mean(yields,'action_success'),false_stop=mean(holds,'false_stop'),slot_recovery=mean(present,'slot_correct'),content_wer=err/max(words,1),tokyo_leak=mean(present,'tokyo_leak'),decision_lag_median=float(np.median(late)) if late else None))
    savejson(ROOT/'results/summary.json',out)
    with (ROOT/'results/summary.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(out[0]));w.writeheader();w.writerows(out)

    # Matched rescues, regressions and paired cluster intervals. No subtraction of
    # independent averages and no exclusive causal attribution.
    primary_present=[r for r in primary if r['condition'] not in ['absent','silence']]
    conditions={}
    for pair in LABELS:
        conditions[pair]={r['episode_id']:r for r in primary_present if (r['content'],r['policy'])==pair}
    comparisons=[]
    for pa,pb in [(('speaker','lexical'),('speaker','learned')),(('speaker','lexical'),('prefix_reference','lexical')),(('speaker','learned'),('prefix_reference','learned')),(('ungated','lexical'),('speaker','lexical'))]:
        a,b=conditions[pa],conditions[pb];ids=sorted(a.keys() & b.keys());delta=[]
        for eid in ids:delta.append(dict(script_id=a[eid]['script_id'],kind=a[eid]['kind'],d=int(b[eid]['action_success'])-int(a[eid]['action_success'])))
        comparisons.append(dict(before=LABELS[pa],after=LABELS[pb],n=len(ids),rescued=sum(not a[k]['action_success'] and b[k]['action_success'] for k in ids),regressed=sum(a[k]['action_success'] and not b[k]['action_success'] for k in ids),delta=mean(delta,'d'),delta_ci=ci(delta,'d')))
    savejson(ROOT/'results/paired_comparisons.json',comparisons)
    b=conditions[('speaker','lexical')];a=conditions[('prefix_reference','lexical')]
    p=conditions[('speaker','learned')];ap=conditions[('prefix_reference','learned')]
    common=sorted(b.keys() & a.keys() & p.keys() & ap.keys())
    interactions=[dict(script_id=b[k]['script_id'],kind=b[k]['kind'],d=int(ap[k]['action_success'])-int(a[k]['action_success'])-int(p[k]['action_success'])+int(b[k]['action_success'])) for k in common]
    factorial=dict(n=len(common),baseline_failures=sum(not b[k]['action_success'] for k in common),text_only_rescue=sum(not b[k]['action_success'] and a[k]['action_success'] and not p[k]['action_success'] for k in common),policy_only_rescue=sum(not b[k]['action_success'] and p[k]['action_success'] and not a[k]['action_success'] for k in common),common_rescue=sum(not b[k]['action_success'] and p[k]['action_success'] and a[k]['action_success'] for k in common),combined_only_rescue=sum(not b[k]['action_success'] and not p[k]['action_success'] and not a[k]['action_success'] and ap[k]['action_success'] for k in common),interaction=mean(interactions,'d'),interaction_ci=ci(interactions,'d'))
    savejson(ROOT/'results/factorial.json',factorial)

    grouped=[]
    for cond in ['clean','sir_-5','sir_0','sir_5','absent','silence']:
        for pair in [('ungated','vad'),('speaker','lexical'),('speaker','learned'),('prefix_reference','learned')]:
            sub=[r for r in primary if r['condition']==cond and (r['content'],r['policy'])==pair]
            grouped.append(dict(condition=cond,system=LABELS[pair],n=len(sub),action=mean(sub,'action_success'),false_stop=mean([r for r in sub if not r['expected_yield']],'false_stop'),slot=mean([r for r in sub if r['target_present']],'slot_correct')))
    savejson(ROOT/'results/by_condition.json',grouped)

    swaps=[]
    for pair in [('speaker','lexical'),('speaker','learned'),('prefix_reference','learned')]:
        rr={r['episode_id']:r for r in test if (r['content'],r['policy'])==pair and r['buffer_ms']==80}
        pairs=[(r,rr[r['episode_id']+'_swap']) for r in rr.values() if not r['swap'] and r['episode_id']+'_swap' in rr]
        changed=[(a,b) for a,b in pairs if a['expected_yield']!=b['expected_yield']]
        swaps.append(dict(system=LABELS[pair],all_pairs=len(pairs),all_pair_both_correct_count=sum(a['action_success'] and b['action_success'] for a,b in pairs),all_pair_accuracy=float(np.mean([a['action_success'] and b['action_success'] for a,b in pairs])) if pairs else None,action_change_pairs=len(changed),action_change_both_correct_count=sum(a['action_success'] and b['action_success'] for a,b in changed),action_change_pair_accuracy=float(np.mean([a['action_success'] and b['action_success'] for a,b in changed])) if changed else None))
    savejson(ROOT/'results/reference_swaps.json',swaps)
    buffers=[]
    for pair in [('speaker','learned'),('prefix_reference','learned'),('speaker','privileged_action')]:
        for buf in [0,80,320,640]:
            rr=[r for r in test if not r['swap'] and (r['content'],r['policy'])==pair and r['buffer_ms']==buf]
            buffers.append(dict(system=LABELS[pair],buffer_ms=buf,n=len(rr),action=mean(rr,'action_success'),yield_success=mean([r for r in rr if r['expected_yield']],'action_success'),execution_lag_seconds=buf/1000))
    savejson(ROOT/'results/buffer_sweep.json',buffers)

    # Cost files only for current manifest, excluding stale pilot caches.
    unique={e['audio_key']:e for e in episodes};costs=[readjson(ROOT/'results/features'/(key+'.json')) for key in unique]
    frames=[f for c in costs for f in c['frames']]
    runtime=dict(audio_files=len(costs),audio_seconds=sum(c['seconds'] for c in costs),extraction_seconds=sum(c['wall_seconds'] for c in costs),aggregate_rtf=sum(c['wall_seconds'] for c in costs)/sum(c['seconds'] for c in costs),step_ms_median=float(np.median([f['asr_ms']+f['speaker_ms'] for f in frames])),step_ms_p90=float(np.percentile([f['asr_ms']+f['speaker_ms'] for f in frames],90)),over_320ms_fraction=float(np.mean([f['asr_ms']+f['speaker_ms']>320 for f in frames])))
    savejson(ROOT/'results/runtime.json',runtime)
    from sklearn.metrics import roc_auc_score
    ys=[];scores=[];clean_word_errors=clean_words=0
    for ep in episodes:
        if ep['split']!='test' or ep['condition']!='clean' or ep['swap']:continue
        feat=readjson(ROOT/'results/features'/(ep['audio_key']+'.json'))
        err,nw=wer(ep['release'][-1]['text'],feat['frames'][-1]['text']);clean_word_errors+=err;clean_words+=nw
        for frame in feat['frames']:
            if frame['active']:
                ys.extend([1,0]);scores.extend([frame['sims'][ep['voice']],frame['sims'][ep['other_voice']]])
    savejson(ROOT/'results/component_checks.json',dict(clean_raw_asr_wer=clean_word_errors/max(clean_words,1),speaker_clean_window_auc=float(roc_auc_score(ys,scores)),speaker_windows=len(ys)//2,note='Descriptive correlated-window diagnostic on synthetic held-out voices, not a speaker-population estimate.'))
    inventory=dict(test_episodes=len([e for e in episodes if e['split']=='test' and not e['swap']]),test_swaps=len([e for e in episodes if e['split']=='test' and e['swap']]),dev_episodes=len([e for e in episodes if e['split']=='dev' and not e['swap']]),test_scripts=len(set(e['script_id'] for e in episodes if e['split']=='test' and not e['swap'])),test_voices=sorted(set(e['voice'] for e in episodes if e['split']=='test')),counts=dict(collections.Counter(e['condition'] for e in episodes if e['split']=='test' and not e['swap'])))
    savejson(ROOT/'results/inventory.json',inventory)

    figs=ROOT/'paper/figures';figs.mkdir(parents=True,exist_ok=True)
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42})
    f,ax=plt.subplots(figsize=(6.7,2.6)); selected=out[:7]
    ax.barh([r['system'] for r in selected][::-1],[100*r['action'] for r in selected][::-1],color=[('#da9850' if r['content']=='prefix_reference' else '#315a85') for r in selected][::-1])
    ax.set_xlim(0,100);ax.set_xlabel('Correct action (%)');ax.grid(axis='x',alpha=.2);f.tight_layout();f.savefig(figs/'actions.pdf');f.savefig(figs/'actions.png',dpi=170);plt.close(f)
    f,ax=plt.subplots(figsize=(3.35,2.35))
    for label in ['VAD','Speaker + lexical','Speaker + learned','Reference text + learned']:
        vals=[next(g['action'] for g in grouped if g['system']==label and g['condition']==c) for c in ['sir_-5','sir_0','sir_5','clean']]
        ax.plot(range(4),np.array(vals)*100,'o-',label=label,linewidth=1.5)
    ax.set_xticks(range(4),['-5 dB','0 dB','+5 dB','Clean']);ax.set_ylim(-3,103);ax.set_ylabel('Correct action (%)');ax.legend(fontsize=6.5,ncol=1);ax.grid(alpha=.2);f.tight_layout();f.savefig(figs/'sir.pdf');f.savefig(figs/'sir.png',dpi=170);plt.close(f)
    f,ax=plt.subplots(figsize=(6.7,2.5));pos=np.arange(len(comparisons));ax.bar(pos-.17,[c['rescued'] for c in comparisons],.34,label='Rescued',color='#287b76');ax.bar(pos+.17,[c['regressed'] for c in comparisons],.34,label='Regressed',color='#bc625c');ax.set_xticks(pos,['Policy replacement','Text replacement\n(lexical)','Text replacement\n(learned)','Identity admission']);ax.set_ylabel('Matched episodes');ax.legend();f.tight_layout();f.savefig(figs/'rescues.pdf');f.savefig(figs/'rescues.png',dpi=170);plt.close(f)
    savejson(ROOT/'results/analysis_complete.json',dict(completed_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),files=['summary.json','paired_comparisons.json','by_condition.json','runtime.json','inventory.json','reference_swaps.json']))
    savejson(ROOT/'results/bootstrap_protocol.json',dict(seed=20261218,replicates=2000,generator='numpy.random.default_rng / PCG64',reset='Fresh generator with same seed for every interval',group_order='Sort script IDs lexicographically; each group retains all episode values',strata_order='Sort stratum names lexicographically; condition absent/silence -> control, otherwise original kind',sampling='For each replicate, iterate strata in sorted order; rng.choice(sorted-group-index-array, size=number-of-groups-in-stratum, replace=True); concatenate sampled indices',statistic='Pooled sampled group sums divided by pooled sampled group counts',interval='numpy.quantile(replicate_values, [0.025,0.975]), default linear interpolation',software_numpy='1.26.4',paired_delta='after action_success minus before action_success per episode; only target-present primary episodes'))
    print(json.dumps({'summary':out,'paired':comparisons,'runtime':runtime,'inventory':inventory},indent=2))

if __name__=='__main__':main()
