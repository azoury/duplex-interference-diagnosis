"""Export only reviewed public project artefacts for the GitHub connector."""
from pathlib import Path
import argparse,base64,json
ROOT=Path(__file__).resolve().parents[1]
ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['text','binary']);args=ap.parse_args()
items=[]
if args.mode=='text':
    files=[ROOT/x for x in ['README.md','LICENSE','.gitignore','requirements.txt','experiment.py','analyze.py','ARIS_REPORT.md','RESEARCH_BRIEF.md','PAPER_PLAN.md','PAPER_ACCEPTANCE_CONTRACT.md','NARRATIVE_REPORT.md','提交说明.md']]
    for folder,exts in [('scripts',{'.py'}),('idea-stage',{'.md'}),('refine-logs',{'.md'}),('review-stage',{'.md'}),('paper',{'.tex','.bib','.sty','.bst'}),('data',{'.json'})]:
        files += [p for p in (ROOT/folder).rglob('*') if p.is_file() and p.suffix in exts and not p.name.startswith('probe')]
    files += [p for p in (ROOT/'results').glob('*.json') if p.name not in ['episodes_results.json','hangover_results.json','external_results.json','analysis_console.json']]
    files += [ROOT/'literature/verified_metadata.json',ROOT/'vendor/downloads.json',ROOT/'assets/manifest.json',ROOT/'assets/read_speech/manifest.json']
    for p in sorted(set(files)):items.append(dict(path=p.relative_to(ROOT).as_posix(),mode='100644',type='blob',content=p.read_text(encoding='utf-8')))
else:
    files=[ROOT/'paper/main.pdf']+sorted((ROOT/'paper/figures').glob('*.pdf'))
    for p in files:items.append(dict(path=p.relative_to(ROOT).as_posix(),content=base64.b64encode(p.read_bytes()).decode('ascii')))
print(json.dumps(items,ensure_ascii=True))
