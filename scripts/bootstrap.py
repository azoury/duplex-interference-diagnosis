"""Download upstream research workflows and the requested paper template."""
from pathlib import Path
import hashlib, io, json, time, zipfile
import requests

ROOT = Path(__file__).resolve().parents[1]
assets = ROOT / "vendor"
assets.mkdir(parents=True, exist_ok=True)
items = [
    ("aris", "https://codeload.github.com/wanshuiyin/Auto-claude-code-research-in-sleep/zip/refs/heads/main"),
    ("cvpr2026", "https://codeload.github.com/cvpr-org/author-kit/zip/refs/tags/CVPR2026-v1(latex)"),
]
records = []
for name, url in items:
    destination = assets / name
    if destination.is_dir():
        print("EXISTS", name, flush=True)
        continue
    response = requests.get(url, timeout=(20, 120))
    response.raise_for_status()
    blob = response.content
    archive = zipfile.ZipFile(io.BytesIO(blob))
    for member in archive.infolist():
        relative = Path(*Path(member.filename).parts[1:])
        if not relative.parts or member.is_dir():
            continue
        target = (destination / relative).resolve()
        if not target.is_relative_to(destination.resolve()):
            raise ValueError("Unsafe archive path")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(archive.read(member))
    records.append(dict(name=name,url=url,sha256=hashlib.sha256(blob).hexdigest(),bytes=len(blob),downloaded_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())))
    print("DOWNLOADED", name, len(blob), flush=True)
(assets / "downloads.json").write_text(json.dumps(records,indent=2),encoding="utf-8")
