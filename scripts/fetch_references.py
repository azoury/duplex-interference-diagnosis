"""Fetch official metadata rather than inventing bibliographic fields."""
from pathlib import Path
import concurrent.futures, hashlib,json,re,time
from html.parser import HTMLParser
import requests
ROOT=Path(__file__).resolve().parents[1]
DEST=ROOT/'literature';DEST.mkdir(exist_ok=True)
IDS={'moshi':'2410.00037','iraf':'2606.06559','sid':'2603.24144','hithink':'2609.34096','uaf':'2604.19221','speakerturn':'2610.39828','duplexcue':'2609.13117','echo':'2609.17360','bridge':'2612.07578','wespeaker':'2210.17016','fdb':'2507.23159'}
class Meta(HTMLParser):
    def __init__(self):super().__init__();self.values={}
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='meta' and a.get('name','').startswith('citation_'):
            self.values.setdefault(a['name'],[]).append(a.get('content',''))
def fetch(item):
    key,aid=item;path=DEST/(key+'.html')
    try:
        if path.exists():html=path.read_text(encoding='utf-8')
        else:
            r=requests.get('https://arxiv.org/abs/'+aid,timeout=(15,40));r.raise_for_status();html=r.text;path.write_text(html,encoding='utf-8')
        p=Meta();p.feed(html);m=p.values
        if not m.get('citation_title'):raise ValueError('Missing official title')
        return key,dict(arxiv=aid,title=m['citation_title'][0],authors=m.get('citation_author',[]),date=m.get('citation_date',[''])[0],url='https://arxiv.org/abs/'+aid)
    except Exception as e:return key,dict(arxiv=aid,error=str(e))
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:records=dict(ex.map(fetch,IDS.items()))
(DEST/'verified_metadata.json').write_text(json.dumps(records,indent=2,ensure_ascii=False),encoding='utf-8')
def esc(s):return s.replace('&',r'\&').replace('_',r'\_').replace('%',r'\%')
entries=[]
for key,m in records.items():
    if 'error' in m: print('UNVERIFIED',key,m['error'],flush=True);continue
    year=m['arxiv'][:2]
    entries.append('@article{'+key+',\n  title={'+esc(m['title'])+'},\n  author={'+esc(' and '.join(m['authors']))+'},\n  journal={arXiv preprint arXiv:'+m['arxiv']+'},\n  year={20'+year+'},\n  url={'+m['url']+'}\n}')
    print('VERIFIED',key,m['title'],flush=True)
paper=ROOT/'paper';paper.mkdir(exist_ok=True);(paper/'references.bib').write_text('\n\n'.join(entries),encoding='utf-8')
for voice in ['en_US-lessac-medium','en_US-amy-medium','en_US-ryan-medium','en_GB-alba-medium','en_GB-cori-medium','en_GB-jenny_dioco-medium']:
    language,speaker,quality=voice.split('-')
    url=f'https://huggingface.co/rhasspy/piper-voices/raw/main/en/{language}/{speaker}/{quality}/MODEL_CARD'
    try:
        r=requests.get(url,timeout=20);r.raise_for_status();(DEST/(voice+'_MODEL_CARD.txt')).write_text(r.text,encoding='utf-8');print('MODEL_CARD',voice,flush=True)
    except Exception as e: print('MODEL_CARD_UNAVAILABLE',voice,type(e).__name__,flush=True)
