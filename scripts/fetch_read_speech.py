"""Stream a small, explicitly identified human-read interference subset.

The archive download is intentionally stopped after four readers are obtained;
this is a provenance-recorded convenience subset, not the full LibriSpeech test.
"""
from pathlib import Path
import hashlib,io,json,tarfile,time
import requests
import soundfile as sf
ROOT=Path(__file__).resolve().parents[1];dest=ROOT/'assets/read_speech';dest.mkdir(parents=True,exist_ok=True)
url='https://www.openslr.org/resources/12/test-clean.tar.gz'
manifest=dest/'manifest.json'
if manifest.exists():
    print('EXISTS human-read subset',flush=True);raise SystemExit(0)
records=[];readers=set()
with requests.get(url,stream=True,timeout=(20,90)) as response:
    response.raise_for_status()
    with tarfile.open(fileobj=response.raw,mode='r|gz') as archive:
        for member in archive:
            if not member.name.endswith('.flac'):continue
            utterance=Path(member.name).stem;reader=utterance.split('-')[0]
            if reader in readers:continue
            blob=archive.extractfile(member).read()
            audio,rate=sf.read(io.BytesIO(blob),dtype='float32')
            if len(audio)/rate<5:continue
            path=dest/(utterance+'.flac');path.write_bytes(blob)
            records.append(dict(reader=reader,utterance=utterance,file=path.relative_to(ROOT).as_posix(),archive_path=member.name,source=url,seconds=len(audio)/rate,sample_rate=rate,sha256=hashlib.sha256(blob).hexdigest(),license='CC BY 4.0',role='supplementary non-target interference only'))
            readers.add(reader);print('HUMAN_READER',reader,round(len(audio)/rate,2),flush=True)
            if len(readers)>=4:break
manifest.write_text(json.dumps(records,indent=2),encoding='utf-8')
print('HUMAN_SUBSET_COMPLETE',len(records),flush=True)
