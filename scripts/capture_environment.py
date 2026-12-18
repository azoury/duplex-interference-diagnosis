import importlib.metadata,json,os,platform,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
packages=['numpy','scipy','scikit-learn','matplotlib','soundfile','vosk','piper-tts','onnxruntime','torch','torchaudio','requests']
obj=dict(python=sys.version,platform=platform.platform(),processor=platform.processor(),logical_cpus=os.cpu_count(),inference_device='CPU',gpu_observed='NVIDIA RTX 3050 Laptop, 4096 MiB; not used by experimental inference',feature_workers_max=3,onnx_threads_per_worker=2,torch_threads_per_worker=2,packages={p:importlib.metadata.version(p) for p in packages})
(root/'results/environment.json').write_text(json.dumps(obj,indent=2),encoding='utf-8');print(json.dumps(obj,indent=2))
