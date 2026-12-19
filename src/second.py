"""Independent decoder stress test on the 500 non-break clips."""
from fetch_field import root,json,Path
import multiprocessing as mp
import numpy as np,soundfile as sf
from sid_eval import events
def run(k):
 from pocketsphinx import Decoder
 x,s=sf.read(root/('sid_'+k),dtype='float32')
 if s!=16000:
    from scipy.signal import resample_poly
    import math
    x=resample_poly(x,16000//math.gcd(s,16000),s//math.gcd(s,16000))
 d=Decoder(loglevel='ERROR');d.start_utt()
 fr=[]
 for y in [x[j:j+2560] for j in range(0,len(x),2560)]+[np.zeros(2560)]*6:
    d.process_raw((np.clip(y,-1,1)*32767).astype('<i2').tobytes(),False,False)
    h=d.hyp()
    fr.append([round((fr[-1][0] if fr else 0)+len(y)/16000,5),0,h.hypstr.strip() if h else '',0])
 d.end_utt()
 return k,events(fr[:-6]),events(fr)
if __name__=='__main__':
 keys=[k for k,t,*_ in json.loads(Path('results/field/sid.json').read_text()) if t is None]
 assert len(keys)==500
 data=[]
 with mp.Pool(4) as pool:
    for i,r in enumerate(pool.imap(run,keys)):
        data.append(r)
        if i%50==0:print(i,flush=True)
 Path('results/field/second.json').write_text(json.dumps(data,separators=(',',':')))
