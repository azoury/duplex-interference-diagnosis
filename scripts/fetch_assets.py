"""Download the small pretrained assets used in the actual experiment."""
from pathlib import Path
import hashlib, json, time, zipfile
import requests

ROOT=Path(__file__).resolve().parents[1]
DEST=ROOT/'assets'
DEST.mkdir(exist_ok=True)
session=requests.Session()
manifest=[]

def download(url, path):
    path=DEST/path
    path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists() and path.stat().st_size>1000:
        print('EXISTS',path.name,flush=True)
        return path
    for attempt in range(3):
        try:
            with session.get(url,stream=True,timeout=(20,90)) as r:
                r.raise_for_status()
                temp=path.with_suffix(path.suffix+'.part')
                with temp.open('wb') as f:
                    for b in r.iter_content(1024*1024): f.write(b)
            temp.replace(path)
            manifest.append(dict(url=url,file=path.relative_to(ROOT).as_posix(),bytes=path.stat().st_size,sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
            print('DOWNLOADED',path.name,path.stat().st_size,flush=True)
            return path
        except requests.RequestException as e:
            print('RETRY',attempt,type(e).__name__,path.name,flush=True)
            if attempt==2: raise
            time.sleep(2)

vosk=download('https://alphacephei.com/vosk/models/vosk-model-small-en-us-0.15.zip',Path('vosk.zip'))
if not (DEST/'vosk-model-small-en-us-0.15').is_dir():
    with zipfile.ZipFile(vosk) as z:
        for n in z.namelist():
            if not (DEST/n).resolve().is_relative_to(DEST.resolve()): raise ValueError(n)
        z.extractall(DEST)

voices=['en_US-lessac-medium','en_US-amy-medium','en_US-ryan-medium','en_GB-alba-medium','en_GB-cori-medium','en_GB-jenny_dioco-medium']
for voice in voices:
    language,speaker,quality=voice.split('-')
    relative=f'en/{language}/{speaker}/{quality}/{voice}.onnx'
    for suffix in ['', '.json']:
        download('https://huggingface.co/rhasspy/piper-voices/resolve/main/'+relative+suffix,Path('piper')/(voice+'.onnx'+suffix))

try:
    api=session.get('https://huggingface.co/api/models/Wespeaker/wespeaker-voxceleb-resnet34',timeout=30)
    api.raise_for_status()
    (DEST/'wespeaker_model_info.json').write_text(api.text,encoding='utf-8')
    files=[x['rfilename'] for x in api.json().get('siblings',[]) if x['rfilename'].endswith('.onnx')]
    if files:
        download('https://huggingface.co/Wespeaker/wespeaker-voxceleb-resnet34/resolve/main/'+files[0],Path('speaker.onnx'))
except Exception as e:
    print('SPEAKER_DOWNLOAD_UNAVAILABLE',type(e).__name__,str(e)[:150],flush=True)

old=DEST/'manifest.json'
records=json.loads(old.read_text()) if old.exists() else []
old.write_text(json.dumps(records+manifest,indent=2),encoding='utf-8')
