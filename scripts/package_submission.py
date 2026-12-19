"""Package verified artefacts, excluding environments and pretrained weights."""
from pathlib import Path
import hashlib,json,shutil,time,zipfile
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT.parent/'output';OUT.mkdir(exist_ok=True)
def read(p):return json.loads((ROOT/p).read_text(encoding='utf-8'))
assert read('results/integrity_check.json')['status']=='PASS'
pdf=ROOT/'paper/main.pdf';assert pdf.exists()
target=OUT/'duplex_interference_diagnosis_zhou_liuxu.pdf';shutil.copy2(pdf,target)

# Keep only text/helper sources of the actual ARIS snapshot in the small code
# archive. Full upstream source can be fetched with scripts/bootstrap.py.
selected={ROOT/n for n in ['fetch_field.py','ami_fetch.py','ami_field.py','sid_decode.py','sid_eval.py','joint.py','field_report.py']}
selected.update((ROOT/'field').glob('*.json'))
selected.add(ROOT/'sid_policy.py')
selected.add(ROOT/'second.py')
selected.add(ROOT/'check_field.py')
for name in ['experiment.py','analyze.py','requirements.txt','README.md','.gitignore','LICENSE','ARIS_REPORT.md','RESEARCH_BRIEF.md','PAPER_PLAN.md','PAPER_ACCEPTANCE_CONTRACT.md','NARRATIVE_REPORT.md','提交说明.md']:
    selected.add(ROOT/name)
for folder,extensions in [('scripts',{'.py'}),('idea-stage',{'.md'}),('refine-logs',{'.md'}),('review-stage',{'.md'}),('literature',{'.json','.html','.txt'}),('results',{'.json','.csv'}),('data',{'.json'}),('.aris',{'.json','.md'})]:
    for p in (ROOT/folder).rglob('*'):
        if p.is_file() and p.suffix in extensions and p.name!='analysis_console.json':selected.add(p)
for p in (ROOT/'paper').rglob('*'):
    if p.is_file() and 'render' not in p.parts and not p.name.startswith('probe') and p.suffix in {'.tex','.bib','.bst','.sty','.pdf','.png','.json','.txt'}:selected.add(p)
selected.add(ROOT/'vendor/downloads.json')
for p in (ROOT/'vendor/aris').rglob('*'):
    rel=p.relative_to(ROOT/'vendor/aris')
    if p.is_file() and (rel.parts[0] in ['skills','tools','templates'] or p.name in ['LICENSE','AGENT_GUIDE.md']) and p.suffix in {'.md','.py','.sh','.json','.txt',''}:selected.add(p)
for p in [ROOT/'assets/manifest.json',ROOT/'assets/read_speech/manifest.json']:
    if p.exists():selected.add(p)

def archive(path,files):
    with zipfile.ZipFile(path,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for p in sorted(files):z.write(p,'duplex-interference-diagnosis/'+p.relative_to(ROOT).as_posix())
    with zipfile.ZipFile(path) as z:assert z.testzip() is None
    print('PACKAGED',path.name,path.stat().st_size,len(files),flush=True)

selected.update(ROOT/n for n in ['capture.py','replay.py','illustrate.py','results_plot.py','audit_revision.py'])
selected.add(ROOT/'diagnose.py')
selected.add(ROOT/'stress.py')
selected.update(ROOT/n for n in ['endpoint.py','endpoint_report.py','cues.py','jitter.py','check_endpoint.py'])
selected.update((ROOT/'endpoint').glob('*.json'))
selected.update(ROOT/n for n in ['phrases.py','phrase_report.py'])
selected.update((ROOT/'revision').rglob('*.json'))
selected.add(ROOT/'revision/episodes.csv')
archive(OUT/'duplex_interference_diagnosis_code.zip',selected)
evidence=set(selected)
evidence.update((ROOT/'revision/audio').glob('*.wav'))
for ep in read('data/episodes.json')+read('data/external_episodes.json'):evidence.add(ROOT/ep['audio'])
for p in (ROOT/'data/enrollment').glob('*.wav'):evidence.add(p)
for item in read('assets/read_speech/manifest.json'):evidence.add(ROOT/item['file'])
archive(OUT/'duplex_interference_diagnosis_evidence.zip',evidence)
shutil.copy2(ROOT/'提交说明.md',OUT/'duplex_interference_diagnosis_提交说明.md')
records=[]
for p in [target,OUT/'duplex_interference_diagnosis_code.zip',OUT/'duplex_interference_diagnosis_evidence.zip']:
    records.append(dict(file=p.name,bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
(OUT/'duplex_interference_diagnosis_manifest.json').write_text(json.dumps(records,indent=2),encoding='utf-8')
