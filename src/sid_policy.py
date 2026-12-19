"""Exploratory source-group cross-fitting, never a blind test score."""
from pathlib import Path
from fetch_field import root
from sklearn.model_selection import GroupKFold
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
import numpy as np,json
def load(which,k):
 return json.loads((root/which/('sid_'+k[:-4]+'.json')).read_text(encoding='utf8'))['frames']
def score(model,vec,frames):
 times=[t for t,r,w,c in frames]
 pred=model.predict_proba(vec.transform([w for t,r,w,c in frames]))[:,1]
 gate=[bool(w) and z>=.5 for (_,_,w,_),z in zip(frames,pred)]
 def first(flags):return next((t for t,x in zip(times,flags) if x),None)
 return [first(gate),first([False]+gate),first([False]+[a and b for a,b in zip(gate,gate[1:])])]
rows=json.loads(Path('results/field/sid.json').read_text())
y=np.array([int(r[1]!=None) for r in rows])
groups=[k.split('_G')[-1].split('_')[0] if '_G' in k else k.split('_')[0][:6] for k,*_ in rows]
frames=[load('decode',k) for k,*_ in rows]
padded={i:load('padded',k) for i,(k,*_) in enumerate(rows) if (root/'padded'/('sid_'+k[:-4]+'.json')).exists()}
assert len(padded)==628
out=[]
for f,(tr,te) in enumerate(GroupKFold(5).split(rows,y,groups)):
 x=[];labels=[];weights=[]
 assert not set(np.array(groups)[tr])&set(np.array(groups)[te])
 for i in tr:
    a=list(dict.fromkeys(w for _,_,w,_ in frames[i] if w))
    if a:
        x+=a;labels+=[y[i]]*len(a);weights+=[1/len(a)]*len(a)
 vec=TfidfVectorizer(ngram_range=(1,2),token_pattern=r'(?u)\b\w+\b')
 model=LogisticRegression(C=1,max_iter=500).fit(vec.fit_transform(x),labels,sample_weight=weights)
 for i in te:
    out.append([rows[i][0],f,score(model,vec,frames[i]),score(model,vec,padded[i]) if i in padded else None,score(model,vec,padded[i][:-6]) if i in padded else None])
Path('results/field/crossfit.json').write_text(json.dumps(out,separators=(',',':')))
