from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1];out=ROOT/'paper/tables';out.mkdir(parents=True,exist_ok=True)
def read(name):return json.loads((ROOT/'results'/name).read_text(encoding='utf-8'))
def pct(x):return '--' if x is None else f'{100*x:.1f}'
short={'VAD':'VAD','Speaker only':'SV only','Lexical only':'Lexical','Speaker + lexical':'SV + lexical','Speaker + learned':'SV + learned','Reference text + lexical':'Reference text + lexical','Reference text + learned':'Reference text + learned','Privileged action ceiling':'Privileged action','Both ceilings':'Both reference interfaces'}
s=read('summary.json');lines=[]
for i,r in enumerate(s):
    if i in [5,7]:lines.append(r'\midrule')
    interval=f"[{pct(r['action_ci'][0])}, {pct(r['action_ci'][1])}]"
    lines.append(' & '.join([short[r['system']],pct(r['action']),interval,pct(r['yield_success']),pct(r['false_stop']),pct(r['slot_recovery']),pct(r['content_wer'])])+r' \\')
(out/'primary.tex').write_text('\n'.join(lines),encoding='utf-8')
names=['Learned vs lexical, same text','Reference text, lexical policy','Reference text, learned policy','SV admission vs no admission']
lines=[]
for label,r in zip(names,read('paired_comparisons.json')):
    lines.append(' & '.join([label,str(r['rescued']),str(r['regressed']),f"{100*r['delta']:+.2f}",f"[{100*r['delta_ci'][0]:+.2f}, {100*r['delta_ci'][1]:+.2f}]"])+r' \\')
(out/'paired.tex').write_text('\n'.join(lines),encoding='utf-8')
if (ROOT/'results/external_summary.json').exists():
    lines=[]
    for r in read('external_summary.json'):
        lines.append(' & '.join([short[r['system']].replace('Reference text','Ref. text'),pct(r['action']),pct(r['yield_success']),pct(r['false_stop']),pct(r['slot'])])+r' \\')
    (out/'external.tex').write_text('\n'.join(lines),encoding='utf-8')
if (ROOT/'results/hangover_summary.json').exists():
    lines=[]
    for r in read('hangover_summary.json'):
        if r['policy']!='learned':continue
        label='Synthetic' if r['split']=='test' else 'Human-read'
        lines.append(' & '.join([label,str(r['horizon_ms']),pct(r['action']),pct(r['false_stop']),pct(r['slot']),f"{100*r['slot_delta']:+.2f}"])+r' \\')
    (out/'hangover.tex').write_text('\n'.join(lines),encoding='utf-8')
lines=[]
for r in read('buffer_sweep.json'):
    if r['system']=='Speaker + learned':lines.append(' & '.join([str(r['buffer_ms']),pct(r['action']),pct(r['yield_success'])])+r' \\')
(out/'buffers.tex').write_text('\n'.join(lines),encoding='utf-8')
rows=read('episodes_results.json');ids={}
for r in rows:
    if r['split']=='test' and not r['swap'] and r['buffer_ms']==80 and r['policy']=='lexical':ids.setdefault(r['episode_id'],{})[r['content']]=r
examples=[]
for outcome in ['rescued','regressed']:
    for eid,conditions in sorted(ids.items()):
        a=conditions.get('speaker');b=conditions.get('prefix_reference')
        if not a or not b or a['condition'] in ['absent','silence']:continue
        match=(not a['action_success'] and b['action_success']) if outcome=='rescued' else (a['action_success'] and not b['action_success'])
        if match:
            examples.append(dict(outcome=outcome,episode=eid,kind=a['kind'],admitted=a['admitted_text'],reference=b['admitted_text'],before_command=a['command'],after_command=b['command']));break
(ROOT/'results/evidence_examples.json').write_text(json.dumps(examples,indent=2),encoding='utf-8')
specs={
 'primary':('lrrrrrr',r'Controller / interface & Action $\uparrow$ & 95\% interval & Yield $\uparrow$ & False stop $\downarrow$ & Slot $\uparrow$ & WER $\downarrow$'),
 'paired':('lrrrr',r'Matched change & Rescued & Regressed & $\Delta$ (pp) & 95\% interval (pp)'),
 'external':('lrrrr',r'Controller & Action & Yield & False stop & Slot'),
 'hangover':('lrrrrr',r'Interferer & Horizon (ms) & Action (\%) & False stop (\%) & Slot (\%) & Slot $\Delta$ (pp)'),
 'buffers':('rrr',r'Tail (ms) & Action (\%) & Yield success (\%)')}
for name,(cols,head) in specs.items():
    path=out/(name+'.tex')
    if path.exists():path.write_text('\\begin{tabular}{'+cols+'}\n\\toprule\n'+head+'\\\\\n\\midrule\n'+path.read_text(encoding='utf-8')+'\n\\bottomrule\n\\end{tabular}\n',encoding='utf-8')
print('TABLES',len(list(out.glob('*.tex'))));print(json.dumps(examples,indent=2))
