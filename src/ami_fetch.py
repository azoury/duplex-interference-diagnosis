from fetch_field import *
import subprocess
meetings=[p+l for p in ['ES2004','EN2002','IS1009','TS3003'] for l in 'abcd']
def fetch(m):
 name=m+'.Mix-Headset.wav'
 p=root/name
 for base in ['https://huggingface.co/datasets/FluidInference/ami-corpus-mirror/resolve/main/sdm/',ami+'AMICorpusMirror/amicorpus/'+m+'/audio/']:
    if p.exists() and p.stat().st_size>1000000 and int.from_bytes(p.open('rb').read(8)[4:8],'little')+8==p.stat().st_size:return
    r=subprocess.run(['curl.exe' if sys.platform=='win32' else 'curl','-fsSL','--max-time','150',base+name,'-o',str(p)])
    print(m,r.returncode,flush=True)
if __name__=='__main__':
 if not (root/'ami_manual.zip').exists():subprocess.run(['curl','-fsSL',ami+'AMICorpusAnnotations/ami_public_manual_1.6.2.zip','-o',str(root/'ami_manual.zip')],check=True)
 with cf.ThreadPoolExecutor(4) as pool:list(pool.map(fetch,meetings))
