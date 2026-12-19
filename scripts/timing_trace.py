"""Plot a deterministic example selected from actual per-chunk observations."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from experiment import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

eps=readjson(ROOT/'data/episodes.json');rows=readjson(ROOT/'results/hangover_results.json')
base={r['episode_id']:r for r in rows if r['policy']=='learned' and r['horizon_ms']==0 and r['split']=='test'}
changed={r['episode_id']:r for r in rows if r['policy']=='learned' and r['horizon_ms']==320 and r['split']=='test'}
candidates=sorted(e['episode_id'] for e in eps if e['split']=='test' and e['condition']=='clean' and not e['swap'] and not base[e['episode_id']]['slot_correct'] and changed[e['episode_id']]['slot_correct'])
eid=candidates[0];e=next(e for e in eps if e['episode_id']==eid);frames=readjson(ROOT/'results/features'/(e['audio_key']+'.json'))['frames'];tau=readjson(ROOT/'results/config.json')['thresholds']['speaker_threshold']
raw=[float(e['slot'] in normal(f['text']).split()) for f in frames]
admitted=admitted_trace(e,frames,tau,'speaker');retained=admitted_trace(e,frames,tau,'hangover_320')
tt=np.array([f['t'] for f in frames])
fig,axs=plt.subplots(2,1,figsize=(3.35,2.9),sharex=True,gridspec_kw={'height_ratios':[1,1.2]})
axs[0].plot(tt,[f['sims'][e['voice']] if f['active'] else np.nan for f in frames],'o-',ms=2,lw=1,label='Active-window similarity');axs[0].axhline(tau,color='#ab6e3d',ls='--',lw=1,label='Admission threshold');axs[0].set_ylabel('Cosine',fontsize=8);axs[0].legend(fontsize=6.5,loc='lower left');axs[0].set_ylim(-.1,1)
for values,label,color,off in [(raw,'Raw ASR','#777777',0),([float(e['slot'] in x.split()) for x in admitted],'Immediate gate','#315a85',.03),([float(e['slot'] in x.split()) for x in retained],'320-ms hangover','#d18b42',-.03)]:axs[1].step(tt,np.array(values)+off,where='post',label=label,color=color,lw=1.5)
axs[1].set_ylabel('Target tag present',fontsize=8);axs[1].set_xlabel('Input sample time (s)',fontsize=8);axs[1].set_ylim(-.13,1.15);axs[1].set_yticks([0,1]);axs[1].legend(fontsize=6.5,loc='center left')
for ax in axs:ax.axvline(e['target_end'],color='#408878',ls=':',lw=1);ax.spines[['top','right']].set_visible(False);ax.tick_params(labelsize=7)
fig.tight_layout();fig.savefig(ROOT/'paper/figures/timing_trace.pdf');fig.savefig(ROOT/'paper/figures/timing_trace.png',dpi=180)
savejson(ROOT/'results/timing_trace_example.json',dict(episode=eid,target_end=e['target_end'],slot=e['slot'],selection='first lexicographic clean episode with failed baseline content and recovered 320ms content',raw_tag=raw,gate_tag=[int(e['slot'] in x.split()) for x in admitted],hangover_tag=[int(e['slot'] in x.split()) for x in retained],times=tt.tolist()))
print(eid)
