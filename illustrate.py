from capture import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from scipy.signal import spectrogram
P=ROOT/'paper/figures'
navy='#183652';blue='#235f97';red='#bd502b';teal='#00796f';grey='#657489'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':grey,'text.color':navy,'axes.labelcolor':navy,'pdf.fonttype':42,'axes.linewidth':.55,'xtick.labelsize':7,'ytick.labelsize':7})
def save(f,name):
 f.savefig(P/(name+'.pdf'),dpi=280,bbox_inches='tight',pad_inches=.025)
 f.savefig(P/(name+'.png'),dpi=170,bbox_inches='tight',pad_inches=.025)
 plt.close(f)
def audio(key):return sf.read(D/'audio'/(key+'.wav'))[0]
x=audio('mix_0_0_-0.64');y=audio('clean_0_0_0');y=np.pad(y,(0,len(x)-len(y)))
f,ax=plt.subplots(2,2,figsize=(7.6,1.86),sharex=True,gridspec_kw={'height_ratios':[.7,1.25],'hspace':.04,'wspace':.14})
e=readjson(D/'manifest.json')[3]
for i,(a,c,title) in enumerate([(y,blue,'(a)   Registered talker only'),(x,red,'(b)   Competing request   /   0 dB')]):
 b=ax[0,i];t=np.arange(len(a))/SR
 b.fill_between(t[::8],a[::8],color=c,lw=.2,rasterized=True)
 b.set_ylim(-.48,.48);b.axis('off');b.set_title(title,loc='left',weight='bold',fontsize=9)
 q=ax[1,i];freq,ts,p=spectrogram(a,SR,nperseg=400,noverlap=320,nfft=512)
 q.imshow(10*np.log10(p[:129]+1e-12),origin='lower',extent=[0,len(a)/SR,0,4],aspect='auto',vmin=-95,vmax=-40,cmap='magma',interpolation='nearest')
 q.set(xlim=(0,len(a)/SR-1.18),xlabel='Time (s)',yticks=[0,2,4])
 if not i:q.set_ylabel('kHz')
 else:
    for b in ax[:,i]:b.axvspan(e['start'],e['end'],color='#65e0da',alpha=.24)
    q.axvline(e['start'],c='white',lw=.9,ls='--')
    q.text(e['start']+.08,3.25,'Intruder onset',color='white',fontsize=7,weight='bold')
save(f,'acoustics')
f,a=plt.subplots(figsize=(7.6,2.38));a.axis('off');a.set(xlim=(0,100),ylim=(0,30))
def box(x,y,w,h,t,s,c,fc):
 a.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=.02,rounding_size=.55',ec=c,facecolor=fc,lw=.75))
 a.text(x+w/2,y+h*.67,t,ha='center',va='center',weight='bold',fontsize=8,color=c)
 a.text(x+w/2,y+h*.29,s,ha='center',va='center',fontsize=7.2)
def arr(x,y,z,b):
 a.annotate('',(z,b),(x,y),arrowprops=dict(arrowstyle='-|>',lw=.85,color=navy,shrinkA=0,shrinkB=1))
for l,t in [(0,'01   AUDIO'),(20,'02   STREAMING OBSERVATIONS'),(54,'03   ALIGNMENT'),(78,'04   OUTPUTS')]:a.text(l,28,t,fontsize=7.6,weight='bold')
for j,(v,c,t) in enumerate([(x,blue,'Mixture'),(sf.read(ROOT/'data/enrollment'/(VOICES[2]+'.wav'))[0],teal,'Enrollment')]):
 y0=21-12*j;a.text(0,y0+3,t,fontsize=7.5,color=c)
 a.plot(np.linspace(0,15,len(v[::16])),y0+v[::16]*6,c=c,lw=.3,rasterized=True)
 arr(15.4,y0,20,y0)
a.plot([17,17,19.5],[21,11,11],color=navy,lw=.75);arr(17,11,20,11)
box(20,17,27,8,'Incremental ASR','word span  [s, e]   •   arrival  r',blue,'#eef5fb')
box(20,5,27,8,'Speaker verification','activity × cosine threshold',teal,'#e9f6f1')
box(54,10,18,10,'Word filter','coverage ≥ ½',navy,'#eff2f6')
box(78,17,21.9,8,'Transcript','append kept words',teal,'#e9f6f1')
box(78,5,21.9,8,'Stop decision','segment score ≥ θ',red,'#fff2e9')
for j in [21,9]:
 arr(47,j,54,15+(j-15)*.5);arr(72,15+(j-15)*.5,78,j)
a.text(50,.7,'At arrival r, consult stored speaker evidence over [s, e].  Only the current finalized segment can trigger a new stop.',ha='center',fontsize=7.5)
save(f,'architecture')
